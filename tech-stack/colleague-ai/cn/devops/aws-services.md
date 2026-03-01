# AWS Services（S3 / SES / Secrets Manager）

## 基本信息
| 属性 | 值 |
|------|-----|
| 官方网站 | https://aws.amazon.com/ |
| 官方文档 | https://docs.aws.amazon.com/ |
| GitHub | https://github.com/aws/aws-sdk-js-v3 |
| 项目中的版本 | colleague-be: `@aws-sdk/client-s3` ^3.614.0, `@aws-sdk/client-ses` ^3.614.0, `@aws-sdk/client-secrets-manager` ^3.614.0, `@aws-sdk/lib-storage` ^3.614.0；colleague-agent: `@aws-sdk/client-s3` ^3.968.0, `@aws-sdk/lib-storage` ^3.968.0 |
| 所属层级 | DevOps / 后端基础设施 |
| 许可证 | Apache-2.0 |

## 是什么？

AWS（Amazon Web Services）是全球领先的云计算平台。本文聚焦 Colleague AI 项目中使用的三项核心 AWS 服务：

- **S3（Simple Storage Service）**：对象存储服务，用于存储和检索任意数量的数据
- **SES（Simple Email Service）**：云邮件发送服务，用于发送事务性邮件和通知
- **Secrets Manager**：密钥管理服务，安全存储和轮换应用程序密钥 [推断：package.json 中有依赖但代码中通过环境变量管理]

> 注意：AWS Bedrock（AI 模型服务）在 [ai-integration/aws-bedrock.md](../ai-integration/aws-bedrock.md) 中单独介绍。

## 为什么选它？

项目运行在 AWS EKS 上，使用 AWS 全家桶可以获得最佳的集成体验和网络性能。

| 特性 | AWS | GCP | Azure |
|------|-----|-----|-------|
| 对象存储 | S3（最成熟） | Cloud Storage | Blob Storage |
| 邮件服务 | SES | 无原生服务 | Communication Services |
| 密钥管理 | Secrets Manager | Secret Manager | Key Vault |
| 容器编排 | EKS | GKE | AKS |
| SDK 成熟度 | v3 模块化 SDK | 成熟 | 成熟 |
| 项目适用性 | 全栈 AWS 架构，原生集成 | 需迁移 | 需迁移 |

## 在项目中怎么用的？

### 使用场景 1：S3 文件存储

S3 是项目中使用最广泛的 AWS 服务，用于存储用户上传的文件、AI 生成的内容、文档、字体等。

**配置集中管理**（`colleague-be/src/constant/constant.ts`）：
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

**文件上传**（使用 `@aws-sdk/lib-storage` 的 Upload 类处理大文件流式上传）：
```typescript
// colleague-be/src/controllers/file/uploadFile.ts
import { CopyObjectCommand, S3Client as S3 } from '@aws-sdk/client-s3'
import { Upload } from '@aws-sdk/lib-storage'

export const s3Client = new S3([
  { region: AWS_S3.Region, credentials: { accessKeyId: AWS_S3.AccessKeyID, secretAccessKey: AWS_S3.SecretAccessKey } }
])
```

**Agent 产物上传**（colleague-agent 将 AI 生成的文件上传到 S3）：
```typescript
// colleague-agent/src/service/outputChecker.ts
const s3Client = new S3Client({
  region: process.env.AWS_REGION || 'us-east-1',
  credentials: { ... }
})

// 上传 AI 生成的文档、幻灯片图片到 S3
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

**BE 的 uploadArtifactsToS3 服务**：
```typescript
// colleague-be/src/services/uploadArtifactsToS3.ts
// 从 Agent workspace 读取产物，批量上传到 S3
// 路径格式：{S3_FOLDER}/colleague/{userId}/documents/{aiGradingId}/output/{filename}
export async function uploadArtifactsToS3(
  conversationId: string, userId: string, aiGradingId: string,
  filterFileNames?: string[]
): Promise<ArtifactOutput[]> {
  // ... 读取 workspace 文件，逐个上传到 S3
}
```

S3 在后端的使用分布非常广泛：
- `controllers/file/uploadFile.ts` - 通用文件上传
- `controllers/file/convertFont.ts` - 字体文件存储
- `controllers/FontsController.ts` - 字体管理
- `controllers/CoreDocsController.ts` - 核心文档存储
- `controllers/ResearchController.ts` - 研究资料存储
- `controllers/UploadController.ts` - 上传控制器
- `services/slides/PptxExportService.ts` - PPT 导出存储
- `services/slides/SlideDataSyncService.ts` - 幻灯片数据同步

### 使用场景 2：SES 邮件发送

项目使用 Nodemailer + AWS SES 作为传输层发送事务性邮件：

```typescript
// colleague-be/src/controllers/EmailServices.ts
const nodemailer = require('nodemailer')
let aws = require('@aws-sdk/client-ses')

// SES 配置
export const AWS_SES = {
  accessKeyId: process.env.SES_ACCESS_KEY_ID,
  secretAccessKey: process.env.SES_SECRET_ACCESS_KEY,
  region: AWS_REGION
}

const ses = new aws.SES(AWS_SES)

// 使用 Nodemailer + SES 传输层
transport = nodemailer.createTransport({
  SES: { ses, aws }
})
transport.use('compile', inlineBase64({ cidPrefix: 'colleague_' }))
```

邮件模板使用 Swig 模板引擎渲染 HTML 邮件，支持内联 Base64 图片（通过 `nodemailer-plugin-inline-base64` 插件）。

### 使用场景 3：Secrets Manager 密钥管理

项目在 `package.json` 中声明了 `@aws-sdk/client-secrets-manager` ^3.614.0 依赖。从代码分析来看，当前环境变量管理主要通过 `.env` 文件和 Jenkins Credentials 完成。Secrets Manager 可能用于生产环境中动态获取数据库密码、API 密钥等敏感信息 [推断]。

## 关键概念

1. **AWS SDK v3 模块化架构**：每个服务是独立的 npm 包（如 `@aws-sdk/client-s3`），按需引入避免打包所有 AWS 服务代码
2. **Upload 类（lib-storage）**：`@aws-sdk/lib-storage` 提供的 Upload 类自动处理多部分上传（multipart upload），适合大文件场景
3. **ACL 权限控制**：上传文件设置 `ACL: 'public-read'`，使文件可通过 URL 公开访问
4. **SES + Nodemailer 集成**：Nodemailer 作为邮件发送的抽象层，SES 作为底层传输——这样在本地开发时可以轻松切换到 SMTP
5. **区域配置**：所有 AWS 服务统一使用 `process.env.AWS_REGION || 'us-east-1'` 作为默认区域

## 踩坑与经验

- **SDK 版本差异**：BE 使用 ^3.614.0 而 Agent 使用 ^3.968.0，这是因为两个模块独立管理依赖。在单体仓库中应注意 SDK 版本的一致性
- **SES 的 require 风格**：EmailServices.ts 中使用 `require('@aws-sdk/client-ses')` 而非 ESM import，这是历史遗留代码风格
- **S3 路径设计**：统一使用 `{S3_FOLDER}/colleague/{userId}/documents/{docId}/` 格式组织文件，便于按用户和文档维度管理
- **环境变量分散**：S3 和 SES 的凭证分别使用不同的环境变量前缀（`S3_ACCESS_KEY_ID` vs `SES_ACCESS_KEY_ID`），建议统一使用 IAM Role 代替 Access Key
- **Agent 直连 S3**：Agent 模块可以直接上传到 S3（绕过 BE），也可以通过 BE 的 `uploadArtifactsToS3` 服务中转，两种路径并存

## 延伸学习

- [AWS SDK for JavaScript v3](https://docs.aws.amazon.com/sdk-for-javascript/v3/developer-guide/) - SDK v3 开发指南
- [S3 Best Practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/optimizing-performance.html) - S3 性能优化
- [SES Developer Guide](https://docs.aws.amazon.com/ses/latest/dg/) - SES 邮件服务
- [Nodemailer SES Transport](https://nodemailer.com/transports/ses/) - Nodemailer 与 SES 集成

## 关联技术

- [Docker](./docker.md) - 容器中通过环境变量注入 AWS 凭证
- [Express](../backend/express.md) - Express 控制器中调用 AWS SDK
- [AWS Bedrock](../ai-integration/aws-bedrock.md) - AI 模型服务（独立介绍）
