# Tech Stack Deep Dive — AI Prompt

> **用途**：将此文件作为 prompt 提供给 AI，AI 会自动 review 整个 codebase，然后按照下面的规范生成结构化的技术栈深度解析文档。

---

## 你的任务

你是一位资深全栈工程师。请完成以下工作：

1. **Review 整个 codebase**：浏览项目的所有源代码、配置文件、依赖声明（`package.json`、`requirements.txt`、`go.mod`、`*.csproj`、`Dockerfile` 等），全面识别项目使用的所有技术。
2. **生成技术栈文档**：按照下面的「目录结构」和「文件模板」，在 `tech-stack/` 目录下生成完整的技术栈解析文档。
3. **遵守写作规范**：严格按照下方「写作规范」执行。

---

## 目录结构

请按以下结构组织文档。根据项目实际情况增减目录和文件，但必须保持层级清晰：

```
tech-stack/
├── README.md                        # 入口：技术全景图 + 索引表
│
├── frontend/                        # 前端技术
│   ├── [framework].md               # 如 react.md、vue.md、angular.md
│   ├── [styling].md                 # 如 tailwindcss.md、sass.md
│   ├── [build-tool].md              # 如 vite.md、webpack.md
│   └── ...
│
├── backend/                         # 后端技术
│   ├── [runtime-or-framework].md    # 如 nodejs.md、express.md、django.md
│   ├── [database].md                # 如 postgresql.md、mongodb.md、redis.md
│   ├── [orm].md                     # 如 prisma.md、typeorm.md
│   └── ...
│
├── ai-integration/                  # AI / ML 相关（如有）
│   ├── [api-or-model].md            # 如 openai-api.md、langchain.md
│   ├── [technique].md               # 如 sse-streaming.md、rag.md
│   └── ...
│
├── devops/                          # 基础设施与 DevOps
│   ├── [container].md               # 如 docker.md
│   ├── [ci-cd].md                   # 如 github-actions.md
│   ├── [cloud].md                   # 如 aws.md、vercel.md
│   └── ...
│
├── testing/                         # 测试相关（如有）
│   ├── [test-framework].md          # 如 jest.md、pytest.md、playwright.md
│   └── ...
│
└── architecture/                    # 跨技术的架构主题（如有）
    ├── [pattern].md                 # 如 authentication.md、data-flow.md
    └── ...
```

> **说明**：
> - 目录名使用 `kebab-case`
> - 文件名使用技术的官方小写名称，如 `react.md`、`tailwindcss.md`
> - 如果某个类别下只有 1~2 个技术，也要创建目录，保持结构一致性
> - 如果项目没有涉及某个类别（如 `ai-integration/`），则跳过该目录

---

## README.md 入口文件模板

```markdown
# [项目名] — 技术栈深度解析

## 项目简介
一段话描述项目的核心功能和定位。

## 架构概览
（使用 Mermaid 图展示技术之间的关系和数据流）

## 技术索引

| 技术 | 领域 | 版本 | 一句话说明 | 详情 |
|------|------|------|-----------|------|
| React | 前端 | 18.x | UI 组件库 | [→ 详情](frontend/react.md) |
| Node.js | 后端 | 20.x | 服务端运行时 | [→ 详情](backend/nodejs.md) |
| ... | ... | ... | ... | ... |

## 技术关系图
（可选：用 Mermaid 展示技术之间的依赖和交互关系）
```

---

## 单个技术文件模板

每个 `[技术名].md` 文件必须包含以下章节：

```markdown
# [技术名称]

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | [链接] |
| 官方文档 | [链接] |
| GitHub | [链接]（如适用） |
| 项目中的版本 | x.x.x |
| 所属层级 | 前端 / 后端 / DevOps / ... |
| 许可证 | MIT / Apache 2.0 / ... |

## 是什么？

一句话定义 + 2~3 个核心特点。

## 为什么选它？

- **选型理由 1**：...
- **选型理由 2**：...
- **与备选方案的对比**（如有）：

| 维度 | [本技术] | [备选 A] | [备选 B] |
|------|---------|---------|---------|
| ... | ... | ... | ... |

## 在项目中怎么用的？

描述该技术在项目中承担的具体职责，并给出关键代码片段或配置示例。

### 使用场景 1：[场景名]
（代码片段 + 说明）

### 使用场景 2：[场景名]
（代码片段 + 说明）

## 关键概念（3~5 个）

### 概念 1：[名称]
简明解释 + 在项目中的体现

### 概念 2：[名称]
...

## 踩坑与经验

- **问题 1**：...
  - 原因：...
  - 解决方案：...

- **问题 2**：...

## 延伸学习

- [官方入门教程](链接)
- [推荐文章/视频](链接)
- [相关 RFC / 提案](链接，如适用)

## 关联技术

- [→ 相关技术 A](../目录/技术A.md)
- [→ 相关技术 B](../目录/技术B.md)
```

---

## 写作规范

### 内容要求
1. **基于代码事实**：所有描述必须来自实际代码 review，不得臆造
2. **版本准确**：从 lock 文件或依赖声明中提取准确版本号
3. **官方链接**：每个技术必须附带官方文档链接，且链接必须有效
4. **代码示例**：从项目源码中提取真实的代码片段，不要编造示例
5. **选型理由**：如果代码中无法推断选型原因，可基于技术特点和项目需求合理推断，但需标注 `[推断]`

### 格式要求
1. **文件名**：`kebab-case.md`
2. **每篇长度**：100~200 行为宜，核心技术可适当放宽
3. **交叉链接**：技术之间有关联时必须互相链接
4. **Mermaid 图**：README 中至少包含一张架构概览图
5. **图表规范**：根据场景搭配使用 Mermaid 和 ASCII 图：

   | 场景 | 推荐格式 | 原因 |
   |------|---------|------|
   | 架构概览、技术关系图 | Mermaid | 渲染美观，GitHub/IDE 原生支持 |
   | 简单数据流、请求链路 | ASCII | 轻量直观，终端/任何编辑器可读 |
   | 目录结构 | ASCII `tree` | 已是行业惯例 |
   | 组件交互、状态流转 | Mermaid | 适合展示复杂关系 |

   **ASCII 图示例**：
   ```
   Client → API Gateway → Auth Service → Database
                  ↓
             Cache (Redis)
   ```

   **Mermaid 图示例**：
   ```mermaid
   graph LR
     A[Client] --> B[API Gateway]
     B --> C[Auth Service]
     B --> D[Cache]
     C --> E[(Database)]
   ```

   > 原则：优先保证可读性。如果图表在纯文本环境也需可读，使用 ASCII；如果需要渲染展示，使用 Mermaid。

### 优先级
1. **先写 README.md**：完成技术全景图和索引表
2. **再写核心技术**：项目的主要框架、语言、数据库
3. **最后写辅助技术**：工具链、测试框架、小型工具库

### 语言
- **默认中文**：所有说明文字使用中文
- 代码标识符、技术名称保持英文原名
- 如果项目的 RULES.md 中有双语要求，则同时生成 `*.cn.md` 和 `*.en.md`

---

## 执行检查清单

完成后请自查：

- [ ] README.md 包含完整的技术索引表
- [ ] README.md 包含 Mermaid 架构图
- [ ] 每个技术文件都包含模板中的所有章节
- [ ] 所有官方文档链接有效
- [ ] 版本号来自实际依赖文件
- [ ] 代码示例来自实际源码
- [ ] 技术之间有交叉链接
- [ ] 文件命名符合 kebab-case
- [ ] 目录结构清晰、层级合理
