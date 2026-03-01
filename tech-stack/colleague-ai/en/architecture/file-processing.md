# File Processing Pipeline

## Overview

Colleague AI's file processing pipeline covers the complete chain from upload to parsing to generation: files are received via Multer and stored on local disk, compressed through Sharp for images before uploading to AWS S3, parsed using officeparser to extract text content from PPTX/DOCX/PDF office documents, and reverse-generated into presentations from AI-generated lesson content via pptxgenjs. This pipeline serves as the core infrastructure for teachers uploading materials, AI analyzing content, and exporting courseware.

## Architecture Design

```mermaid
flowchart LR
    subgraph Upload["Upload Phase"]
        Client["Client"]
        Multer["Multer<br/>Disk Storage"]
        Remote["Remote URL<br/>/ Data URL"]
    end

    subgraph Process["Processing Phase"]
        Sharp["Sharp<br/>Image Compression"]
        Office["officeparser<br/>Document Parsing"]
        FileType["file-type<br/>Type Detection"]
    end

    subgraph Storage["Storage Phase"]
        S3["AWS S3<br/>Public Read"]
        Local["Local uploads/"]
    end

    subgraph Generate["Generation Phase"]
        PPTX["pptxgenjs<br/>PPTX Generation"]
        Export["S3 Upload<br/>PPTX File"]
    end

    Client -->|multipart/form-data| Multer
    Client -->|remoteFileUrl| Remote
    Multer --> Local
    Local -->|fs.readFile| Process
    Remote -->|axios.get| Process
    Sharp -->|Compressed Buffer| S3
    Office -->|Extracted Text| S3
    FileType -->|MIME Detection| S3

    PPTX -->|Generated Buffer| Export
    Export --> S3
```

## Technology Components

| Technology | Role | Version |
|------------|------|---------|
| Multer | HTTP file upload middleware | ^2.0.2 |
| Sharp | Image compression/resizing/format conversion | ^0.34.5 |
| officeparser | PPTX/DOCX/XLSX/PDF text extraction | ^5.1.1 |
| pptxgenjs | PPTX presentation generation | ^4.0.1 |
| @aws-sdk/client-s3 | S3 object storage client | ^3.614.0 |
| @aws-sdk/lib-storage | S3 multipart upload | ^3.614.0 |
| file-type | File MIME type detection | ^16.5.4 |
| mime-types | MIME type lookup | ^2.1.35 |
| @img/sharp-libvips-darwin-arm64 | Sharp Apple Silicon support | ^1.2.4 |

## Implementation Details

### Detail 1: Multer Disk Storage Configuration

Files are first saved to the local `uploads/` directory via Multer, using nanoid to generate unique filenames to prevent conflicts.

```typescript
// colleague-be/src/controllers/file/fileStorge.ts
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    cb(null, path.resolve(__dirname, '../../uploads/'))
  },
  filename: (req, file, cb) => {
    const uniqueSuffix = nanoid(10)
    const fileExtension = file.originalname.split('.').pop() || 'unknown'
    const filename = `${file.fieldname}-${uniqueSuffix}.${fileExtension}`
    cb(null, filename)
  }
})

export const uploadImageData = multer({
  storage,
  fileFilter: function (req, file, callback) {
    callback(null, true)  // Accept all file types
  }
}).single('file')
```

### Detail 2: Sharp Smart Image Compression

Images exceeding 5MB are automatically compressed, with the longest dimension capped at 2048px while maintaining the original aspect ratio. Different compression strategies are applied based on the format.

```typescript
// colleague-be/src/controllers/file/uploadFile.ts
const MAX_IMAGE_DIMENSION = 2048
const MAX_IMAGE_SIZE = 5 * 1024 * 1024  // 5MB

function getResizeOptions(metadata: sharp.Metadata) {
  if (metadata.width && metadata.height) {
    if (metadata.width > metadata.height && metadata.width > MAX_IMAGE_DIMENSION) {
      return { width: MAX_IMAGE_DIMENSION }
    } else if (metadata.height > MAX_IMAGE_DIMENSION) {
      return { height: MAX_IMAGE_DIMENSION }
    }
  }
  return {}
}

async function compressBuffer(fileName: string, data) {
  const buffer = Buffer.from(data.data, 'binary')
  if (buffer.length > MAX_IMAGE_SIZE) {
    const sharpInstance = sharp(buffer, { failOnError: false })
      .pipelineColourspace('srgb')  // Avoid color space errors
    const metadata = await sharpInstance.metadata()
    const resizeOptions = getResizeOptions(metadata)
    const ext = path.extname(fileName).toLowerCase().replace('.', '')

    if (ext === 'png') {
      return sharpInstance.resize(resizeOptions)
        .png({ quality: 80, compressionLevel: 9 }).toBuffer()
    } else if (ext === 'webp') {
      return sharpInstance.resize(resizeOptions)
        .webp({ quality: 80 }).toBuffer()
    } else {
      return sharpInstance.resize(resizeOptions)
        .jpeg({ quality: 80 }).toBuffer()
    }
  }
  return buffer
}
```

### Detail 3: Document Parsing Pipeline

Supports text extraction from Office documents (PPTX/DOCX/XLSX/ODP/ODS/ODT) and PDFs, while plain text files are decoded directly as UTF-8.

```typescript
// colleague-be/src/controllers/file/getFile.ts
export async function parseBufferToText(
  buffer: Buffer, fileExtension?: string
): Promise<string> {
  const ext = fileExtension?.startsWith('.') ? fileExtension : `.${fileExtension}`

  if (isOfficeFile(ext) || ext === '.pdf') {
    return officeParser.parseOfficeAsync(buffer)  // Office/PDF parsing
  }
  if (supportFileExtension.includes(ext)) {
    return buffer.toString('utf-8')  // Plain text files
  }
  return buffer.toString('utf-8')  // Fallback
}

// Download from URL and parse directly
export async function getFileTextContent(
  url: string, fileExtension?: string
): Promise<string> {
  const response = await axios.get(url, { responseType: 'arraybuffer' })
  const buffer = Buffer.from(response.data)
  return parseBufferToText(buffer, fileExtension)
}
```

### Detail 4: S3 Upload with AWS4 Signing

File uploads to S3 use the AWS4-HMAC-SHA256 signing strategy, with file paths organized by user ID.

```typescript
// colleague-be/src/controllers/file/uploadFile.ts
const uploadFile = async (oriReq: Request, res: Response) => {
  const { id: uid } = req.user ?? {}
  const baseFilePath = `${AWS_S3.folder}/colleague/${uid}/documents/`
  // ...build AWS4 signature
  const params = {
    Bucket: AWS_S3.bucket,
    Key: fullPath,
    Body: imageData,
    ACL: 'public-read',
    ContentType: decodeURIComponent(contentType)
  }
  const upload = new Upload({ client: s3Client, params })
  const data = await upload.done()

  // Optional: also parse document content
  let text = ''
  if (parse && supportFileExtension.includes(fileExtension)) {
    if (isOfficeFile(fileExtension)) {
      text = await officeParser.parseOfficeAsync(imageData)
    } else {
      text = imageData.toString('utf-8')
    }
  }
  res.json({ code: 0, data: { url: data.Location, content: text } })
}
```

### Detail 5: PPTX Generation Service

Uses pptxgenjs to assemble lesson slide images into a standard PPTX file with 16:9 layout and uploads it to S3.

```typescript
// colleague-be/src/services/slides/PptxExportService.ts
async generateAndUploadPptx(
  lessonPlanId: string, userId: string, pages: SlidePageData[]
): Promise<string> {
  const pptx = new PptxGenJS()
  pptx.defineLayout({ name: 'CUSTOM_16_9', width: 10, height: 5.625 })
  pptx.layout = 'CUSTOM_16_9'

  for (const imageUrl of imageUrls) {
    const imageData = await syncService.downloadImageAsBase64(imageUrl)
    const slide = pptx.addSlide()
    slide.addImage({ data: imageData, x: 0, y: 0, w: 10, h: 5.625 })
  }
  // Generate Buffer and upload to S3
}
```

## Key Concepts

1. **Three-Source File Loading**: The system supports local upload (Multer), remote URL (axios download), and Data URL (Base64 decoding) as three file input methods, unified through the `loadFile()` abstraction
2. **Upload-and-Parse**: The upload endpoint uses the `parse` query parameter to control whether document content is simultaneously extracted, completing both storage and text extraction in a single request
3. **Color Space Safety**: Sharp processing enforces `pipelineColourspace('srgb')` to prevent crashes caused by non-standard color spaces like CMYK/Lab
4. **S3 Path Organization**: Files are stored in a hierarchical structure of `{folder}/colleague/{userId}/documents/{customPath}/`, supporting custom sub-paths
5. **Temporary File Cleanup**: The `finally` block always cleans up temporary files created by Multer, preventing disk space leaks

## Pitfalls & Lessons Learned

- **Sharp Native Dependencies**: Sharp uses the libvips C library, which requires explicit installation of `@img/sharp-libvips-darwin-arm64` on Apple Silicon. The project handles this automatically through a `postinstall` script `scripts/fix-sharp-deps.js`
- **Filename Hashing**: Uploaded filenames are converted to hash values via `generateHashCode()`, avoiding special character issues and preventing the original filename from leaking information
- **Content-Type Encoding**: Plain text files require explicitly appending `charset=utf-8` to the Content-Type (`text/plain; charset=utf-8`), otherwise browsers may display garbled text when downloading
- **S3 Batch Copy Throttling**: `batchCopy` operations are limited to a maximum of 100 files per batch to avoid triggering AWS S3 rate limits
- **failOnError: false**: Sharp is initialized with `failOnError: false` to gracefully handle corrupted images instead of throwing exceptions

## Further Learning

- [Multer Documentation](https://github.com/expressjs/multer)
- [Sharp Image Processing Documentation](https://sharp.pixelplumbing.com/)
- [officeparser Documentation](https://github.com/nicktomlin/officeparser)
- [pptxgenjs API Documentation](https://gitbrent.github.io/PptxGenJS/)
- [AWS S3 SDK v3 Documentation](https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/)

## Related Technologies

- [Express Backend](../backend/express.md) - File upload routes and middleware
- [AWS Services](../devops/aws-services.md) - S3 object storage
- [Vue.js Frontend](../frontend/vue.md) - PPTist presentation editor (frontend rendering)
