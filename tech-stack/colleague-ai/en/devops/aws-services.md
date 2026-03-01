# AWS Services (S3 / SES / Secrets Manager)

## Basic Information
| Property | Value |
|------|-----|
| Official Website | https://aws.amazon.com/ |
| Documentation | https://docs.aws.amazon.com/ |
| GitHub | https://github.com/aws/aws-sdk-js-v3 |
| Version in Project | colleague-be: `@aws-sdk/client-s3` ^3.614.0, `@aws-sdk/client-ses` ^3.614.0, `@aws-sdk/client-secrets-manager` ^3.614.0, `@aws-sdk/lib-storage` ^3.614.0; colleague-agent: `@aws-sdk/client-s3` ^3.968.0, `@aws-sdk/lib-storage` ^3.968.0 |
| Layer | DevOps / Backend Infrastructure |
| License | Apache-2.0 |

## What Is It?

AWS (Amazon Web Services) is the world's leading cloud computing platform. This document focuses on the three core AWS services used in the Colleague AI project:

- **S3 (Simple Storage Service)**: Object storage service for storing and retrieving any amount of data
- **SES (Simple Email Service)**: Cloud email sending service for transactional emails and notifications
- **Secrets Manager**: Secret management service for securely storing and rotating application secrets [Inferred: dependency exists in package.json but secrets are managed via environment variables in code]

> Note: AWS Bedrock (AI model service) is covered separately in [ai-integration/aws-bedrock.md](../ai-integration/aws-bedrock.md).

## Why Was It Chosen?

The project runs on AWS EKS, and using the full AWS suite provides the best integration experience and network performance.

| Feature | AWS | GCP | Azure |
|------|-----|-----|-------|
| Object Storage | S3 (most mature) | Cloud Storage | Blob Storage |
| Email Service | SES | No native service | Communication Services |
| Secret Management | Secrets Manager | Secret Manager | Key Vault |
| Container Orchestration | EKS | GKE | AKS |
| SDK Maturity | v3 modular SDK | Mature | Mature |
| Project Suitability | Full-stack AWS architecture, native integration | Requires migration | Requires migration |

## How Is It Used in the Project?

### Use Case 1: S3 File Storage

S3 is the most widely used AWS service in the project, storing user-uploaded files, AI-generated content, documents, fonts, and more.

**Centralized Configuration** (`colleague-be/src/constant/constant.ts`):
```typescript
export const AWS_REGION = process.env.AWS_REGION || 'us-east-1'
export const AWS_S3 = {
  bucket: process.env.S3_BUCKET,
  folder: process.env.S3_FOLDER,
  AccessKeyID: process.env.S3_ACCESS_KEY_ID,
  SecretAccessKey: process.env.S3_SECRET_ACCESS_KEY,
  Region: AWS_REGION
}
```

**File Upload** (using the Upload class from `@aws-sdk/lib-storage` for streaming large file uploads):
```typescript
// colleague-be/src/controllers/file/uploadFile.ts
import { CopyObjectCommand, S3Client as S3 } from '@aws-sdk/client-s3'
import { Upload } from '@aws-sdk/lib-storage'

export const s3Client = new S3([
  { region: AWS_S3.Region, credentials: { accessKeyId: AWS_S3.AccessKeyID, secretAccessKey: AWS_S3.SecretAccessKey } }
])
```

**Agent Artifact Upload** (colleague-agent uploads AI-generated files to S3):
```typescript
// colleague-agent/src/service/outputChecker.ts
const s3Client = new S3Client({
  region: process.env.AWS_REGION || 'us-east-1',
  credentials: { ... }
})

// Upload AI-generated documents and slide images to S3
const upload = new Upload({
  client: s3Client,
  params: {
    Bucket: bucket,
    Key: s3Key,
    Body: buffer,
    ACL: 'public-read',
    ContentType: mimeType
  }
})
```

**BE's uploadArtifactsToS3 Service**:
```typescript
// colleague-be/src/services/uploadArtifactsToS3.ts
// Reads artifacts from Agent workspace and batch uploads to S3
// Path format: {S3_FOLDER}/colleague/{userId}/documents/{aiGradingId}/output/{filename}
export async function uploadArtifactsToS3(
  conversationId: string, userId: string, aiGradingId: string,
  filterFileNames?: string[]
): Promise<ArtifactOutput[]> {
  // ... reads workspace files and uploads them to S3 one by one
}
```

S3 usage is widespread across the backend:
- `controllers/file/uploadFile.ts` - General file uploads
- `controllers/file/convertFont.ts` - Font file storage
- `controllers/FontsController.ts` - Font management
- `controllers/CoreDocsController.ts` - Core document storage
- `controllers/ResearchController.ts` - Research material storage
- `controllers/UploadController.ts` - Upload controller
- `services/slides/PptxExportService.ts` - PPT export storage
- `services/slides/SlideDataSyncService.ts` - Slide data synchronization

### Use Case 2: SES Email Sending

The project uses Nodemailer + AWS SES as the transport layer for sending transactional emails:

```typescript
// colleague-be/src/controllers/EmailServices.ts
const nodemailer = require('nodemailer')
let aws = require('@aws-sdk/client-ses')

// SES configuration
export const AWS_SES = {
  accessKeyId: process.env.SES_ACCESS_KEY_ID,
  secretAccessKey: process.env.SES_SECRET_ACCESS_KEY,
  region: AWS_REGION
}

const ses = new aws.SES(AWS_SES)

// Using Nodemailer + SES transport layer
transport = nodemailer.createTransport({
  SES: { ses, aws }
})
transport.use('compile', inlineBase64({ cidPrefix: 'colleague_' }))
```

Email templates are rendered using the Swig template engine for HTML emails, with support for inline Base64 images (via the `nodemailer-plugin-inline-base64` plugin).

### Use Case 3: Secrets Manager for Secret Management

The project declares a `@aws-sdk/client-secrets-manager` ^3.614.0 dependency in `package.json`. Based on code analysis, current environment variable management is primarily handled through `.env` files and Jenkins Credentials. Secrets Manager is likely used in production to dynamically retrieve database passwords, API keys, and other sensitive information [Inferred].

## Key Concepts

1. **AWS SDK v3 Modular Architecture**: Each service is an independent npm package (e.g., `@aws-sdk/client-s3`), imported on demand to avoid bundling all AWS service code
2. **Upload Class (lib-storage)**: The Upload class from `@aws-sdk/lib-storage` automatically handles multipart uploads, suitable for large file scenarios
3. **ACL Permission Control**: Uploaded files are set with `ACL: 'public-read'`, making them publicly accessible via URL
4. **SES + Nodemailer Integration**: Nodemailer serves as the email sending abstraction layer with SES as the underlying transport -- this allows easy switching to SMTP during local development
5. **Region Configuration**: All AWS services uniformly use `process.env.AWS_REGION || 'us-east-1'` as the default region

## Pitfalls & Lessons Learned

- **SDK Version Discrepancy**: BE uses ^3.614.0 while Agent uses ^3.968.0, because the two modules manage dependencies independently. In a monorepo, SDK version consistency should be maintained
- **SES require Style**: EmailServices.ts uses `require('@aws-sdk/client-ses')` instead of ESM import -- this is a legacy code style
- **S3 Path Design**: Uniformly uses the `{S3_FOLDER}/colleague/{userId}/documents/{docId}/` format to organize files, facilitating management by user and document dimensions
- **Scattered Environment Variables**: S3 and SES credentials use different environment variable prefixes (`S3_ACCESS_KEY_ID` vs `SES_ACCESS_KEY_ID`); it is recommended to use IAM Roles instead of Access Keys
- **Agent Direct S3 Upload**: The Agent module can upload directly to S3 (bypassing BE) or relay through BE's `uploadArtifactsToS3` service -- both paths coexist

## Further Learning

- [AWS SDK for JavaScript v3](https://docs.aws.amazon.com/sdk-for-javascript/v3/developer-guide/) - SDK v3 developer guide
- [S3 Best Practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html) - S3 performance optimization
- [SES Developer Guide](https://docs.aws.amazon.com/ses/latest/dg/) - SES email service
- [Nodemailer SES Transport](https://nodemailer.com/transports/ses/) - Nodemailer and SES integration

## Related Technologies

- [Docker](./docker.md) - AWS credentials are injected via environment variables in containers
- [Express](../backend/express.md) - Express controllers call the AWS SDK
- [AWS Bedrock](../ai-integration/aws-bedrock.md) - AI model service (covered separately)
