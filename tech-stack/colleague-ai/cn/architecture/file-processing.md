# 文件处理管线

## 概述

Colleague AI 的文件处理管线覆盖了从上传到解析再到生成的完整链路：通过 Multer 接收文件上传并存入本地磁盘，经 Sharp 图片压缩后上传至 AWS S3，使用 officeparser 解析 PPTX/DOCX/PDF 等办公文档提取文本内容，并通过 pptxgenjs 从 AI 生成的课程内容反向生成演示文稿。这条管线是教师上传教材、AI 分析内容、导出课件的核心基础设施。

## 架构设计

```mermaid
flowchart LR
    subgraph Upload["上传阶段"]
        Client["客户端"]
        Multer["Multer<br/>磁盘存储"]
        Remote["远程 URL<br/>/ Data URL"]
    end

    subgraph Process["处理阶段"]
        Sharp["Sharp<br/>图片压缩"]
        Office["officeparser<br/>文档解析"]
        FileType["file-type<br/>类型检测"]
    end

    subgraph Storage["存储阶段"]
        S3["AWS S3<br/>公开读取"]
        Local["本地 uploads/"]
    end

    subgraph Generate["生成阶段"]
        PPTX["pptxgenjs<br/>PPTX 生成"]
        Export["S3 上传<br/>PPTX 文件"]
    end

    Client -->|multipart/form-data| Multer
    Client -->|remoteFileUrl| Remote
    Multer --> Local
    Local -->|fs.readFile| Process
    Remote -->|axios.get| Process
    Sharp -->|压缩后 Buffer| S3
    Office -->|提取文本| S3
    FileType -->|MIME 检测| S3

    PPTX -->|生成 Buffer| Export
    Export --> S3
```

## 技术组成

| 技术 | 角色 | 版本 |
|------|------|------|
| Multer | HTTP 文件上传中间件 | ^2.0.2 |
| Sharp | 图片压缩/缩放/格式转换 | ^0.34.5 |
| officeparser | PPTX/DOCX/XLSX/PDF 文本提取 | ^5.1.1 |
| pptxgenjs | PPTX 演示文稿生成 | ^4.0.1 |
| @aws-sdk/client-s3 | S3 对象存储客户端 | ^3.614.0 |
| @aws-sdk/lib-storage | S3 分块上传 | ^3.614.0 |
| file-type | 文件 MIME 类型检测 | ^16.5.4 |
| mime-types | MIME 类型查找 | ^2.1.35 |
| @img/sharp-libvips-darwin-arm64 | Sharp Apple Silicon 支持 | ^1.2.4 |

## 实现细节

### 细节 1：Multer 磁盘存储配置

文件首先通过 Multer 保存到本地 `uploads/` 目录，使用 nanoid 生成唯一文件名防止冲突。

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
    callback(null, true)  // 接受所有文件类型
  }
}).single('file')
```

### 细节 2：Sharp 智能图片压缩

图片超过 5MB 时自动压缩，最长边限制为 2048px，保持原始宽高比，根据格式选择不同的压缩策略。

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
      .pipelineColourspace('srgb')  // 避免色彩空间错误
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

### 细节 3：文档解析管线

支持 Office 文档（PPTX/DOCX/XLSX/ODP/ODS/ODT）和 PDF 的文本提取，纯文本文件直接按 UTF-8 解码。

```typescript
// colleague-be/src/controllers/file/getFile.ts
export async function parseBufferToText(
  buffer: Buffer, fileExtension?: string
): Promise<string> {
  const ext = fileExtension?.startsWith('.') ? fileExtension : `.${fileExtension}`

  if (isOfficeFile(ext) || ext === '.pdf') {
    return officeParser.parseOfficeAsync(buffer)  // Office/PDF 解析
  }
  if (supportFileExtension.includes(ext)) {
    return buffer.toString('utf-8')  // 纯文本文件
  }
  return buffer.toString('utf-8')  // 兜底方案
}

// 从 URL 直接下载并解析
export async function getFileTextContent(
  url: string, fileExtension?: string
): Promise<string> {
  const response = await axios.get(url, { responseType: 'arraybuffer' })
  const buffer = Buffer.from(response.data)
  return parseBufferToText(buffer, fileExtension)
}
```

### 细节 4：S3 上传与 AWS4 签名

文件上传到 S3 使用 AWS4-HMAC-SHA256 签名策略，文件路径按用户 ID 组织。

```typescript
// colleague-be/src/controllers/file/uploadFile.ts
const uploadFile = async (oriReq: Request, res: Response) => {
  const { id: uid } = req.user ?? {}
  const baseFilePath = `${AWS_S3.folder}/colleague/${uid}/documents/`
  // ...构建 AWS4 签名
  const params = {
    Bucket: AWS_S3.bucket,
    Key: fullPath,
    Body: imageData,
    ACL: 'public-read',
    ContentType: decodeURIComponent(contentType)
  }
  const upload = new Upload({ client: s3Client, params })
  const data = await upload.done()

  // 可选：同时解析文档内容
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

### 细节 5：PPTX 生成服务

通过 pptxgenjs 将课程幻灯片图片组装为标准 PPTX 文件，支持 16:9 布局并上传至 S3。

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
  // 生成 Buffer 并上传到 S3
}
```

## 关键概念

1. **三来源文件加载**：系统支持本地上传（Multer）、远程 URL（axios 下载）、Data URL（Base64 解码）三种文件输入方式，通过 `loadFile()` 统一抽象
2. **上传即解析**：上传接口通过 `parse` 查询参数控制是否同时解析文档内容，一次请求完成存储+文本提取
3. **色彩空间安全**：Sharp 处理时强制使用 `pipelineColourspace('srgb')`，避免 CMYK/Lab 等非标准色彩空间导致的崩溃
4. **S3 路径组织**：文件按 `{folder}/colleague/{userId}/documents/{customPath}/` 的层次结构存储，支持自定义子路径
5. **临时文件清理**：`finally` 块中始终清理 Multer 创建的临时文件，防止磁盘空间泄漏

## 踩坑与经验

- **Sharp 原生依赖**：Sharp 使用 libvips C 库，在 Apple Silicon 上需要显式安装 `@img/sharp-libvips-darwin-arm64`，项目通过 `postinstall` 脚本 `scripts/fix-sharp-deps.js` 自动处理
- **文件名哈希化**：上传的文件名通过 `generateHashCode()` 转为哈希值，既避免特殊字符问题又防止文件名泄露原始信息
- **Content-Type 编码**：纯文本文件的 Content-Type 需要显式附加 `charset=utf-8`（`text/plain; charset=utf-8`），否则浏览器下载时可能出现乱码
- **S3 批量拷贝限流**：`batchCopy` 操作每批最多 100 个文件，避免触发 AWS S3 的速率限制
- **failOnError: false**：Sharp 初始化时设置 `failOnError: false`，对损坏的图片进行容错处理而不是直接抛出异常

## 延伸学习

- [Multer 文档](https://github.com/expressjs/multer)
- [Sharp 图片处理文档](https://sharp.pixelplumbing.com/)
- [officeparser 文档](https://github.com/nicktomlin/officeparser)
- [pptxgenjs API 文档](https://gitbrent.github.io/PptxGenJS/)
- [AWS S3 SDK v3 文档](https://docs.aws.amazon.com/AWSJavaScriptSDK/v3/latest/)

## 关联技术

- [Express 后端](../backend/express.md) - 文件上传路由和中间件
- [AWS 服务](../devops/aws-services.md) - S3 对象存储
- [Vue.js 前端](../frontend/vue.md) - PPTist 演示文稿编辑器（前端渲染）
