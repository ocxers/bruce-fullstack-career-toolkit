# Elasticsearch

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://www.elastic.co/elasticsearch |
| 官方文档 | https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html |
| GitHub | https://github.com/elastic/elasticsearch |
| 项目中的版本 | `@elastic/elasticsearch` 8.4.0 |
| 所属层级 | 后端 — 数据存储层 |
| 许可证 | Elastic License 2.0 / SSPL |

## 是什么？

Elasticsearch 是一个基于 Apache Lucene 的分布式搜索和分析引擎。它以 JSON 文档为数据模型，提供近实时的全文搜索、结构化搜索和数据聚合能力。通常它作为搜索层与传统关系型数据库配合使用，但在 Colleague AI 项目中，它被用作**唯一的主数据存储**，承担了传统数据库的全部职责。

## 为什么选它？

> [推断] 以下是基于代码结构推断的选型理由，无法确认团队的原始决策动机。

Colleague AI 将 Elasticsearch 作为主数据存储（而非仅作搜索引擎），这是一个非常规的架构决策。可能的考量包括：

| 对比维度 | Elasticsearch | PostgreSQL | MongoDB |
|----------|--------------|------------|---------|
| 全文搜索 | 原生支持，开箱即用 | 需要 `tsvector`/扩展 | 基础文本索引 |
| 聚合分析 | 强大的 Aggregation API | 需要复杂 SQL | Aggregation Pipeline |
| Schema 灵活性 | 动态 mapping，高度灵活 | 严格 schema | 灵活但无 mapping 约束 |
| 实时分析 | 近实时搜索 + 聚合 | 需要额外优化 | 中等 |
| 事务支持 | 无 ACID 事务 | 完整 ACID | 多文档事务 |
| 数据一致性 | 最终一致性 | 强一致性 | 可配置一致性 |

**[推断]** 对于一个教育 AI 平台来说，对话内容的全文搜索、课堂讨论的聚合分析、课程计划的灵活结构化存储是核心需求，这些恰好是 Elasticsearch 的强项。团队可能认为统一数据存储可以避免引入额外的数据同步复杂度。

## 在项目中怎么用的？

### 使用场景 1：主数据存储 — 29+ 模型对应 41 个索引

项目中**所有业务数据**都存储在 Elasticsearch 中。`colleague-be/src/models/` 目录包含 29 个 Model 类，每个类对应一个 Elasticsearch 索引，而 `config/indices/` 目录包含 41 个索引 mapping 模板文件。

**核心索引一览：**

| 索引名 | Model 文件 | 用途 |
|--------|-----------|------|
| `colleague_user` | `UserModel.ts` | 用户账号与权限 |
| `colleague_conversation_meta` | `ConversationMetaModel.ts` | AI 对话元数据 |
| `colleague_conversation_message` | `ConversationMessageModel.ts` | 对话消息内容 |
| `colleague_lesson_plan_pg` | `LessonPlanModel.ts` | 课程计划 |
| `colleague_classroom` | `ClassroomModel.ts` | 课堂管理 |
| `colleague_classroom_assignment` | `ClassroomAssignmentModel.ts` | 课堂作业 |
| `colleague_organization` | `OrganizationModel.ts` | 学校/机构 |
| `colleague_coredocs` | `CoreDocsModel.ts` | 文档知识库 |
| `colleague_coredocs_chunks` | `CoreDocsChunksModel.ts` | 文档分块向量 |

**客户端初始化（`ESHelpers.ts`）：**

```typescript
// colleague-be/src/utils/ESHelpers.ts
const { Client } = require('@elastic/elasticsearch')

export default class ESHelpers {
  protected static esUrl = parsed?.ES_URL ? parsed?.ES_URL : config.esUrl
  public static esClient = new Client({ node: ESHelpers.esUrl })
}
```

项目使用单例模式创建 Elasticsearch Client，所有 Model 通过 `ESHelpers` 的静态方法与 ES 交互。

**索引初始化（`initIndices.ts`）：**

```typescript
// colleague-be/src/routes/initIndices.ts
const initialIndices = async () => {
  const appConfig = require('@/config/' + env + '.config').default
  await Promise.all([
    UserModel.initUserIndex(appConfig),
    ConversationMetaModel.initConversationMetaIndex(appConfig),
    ClassroomModel.initClassroomIndex(appConfig),
    LessonPlanModel.initLessonPlanIndex(appConfig),
    // ... 共 35+ 个索引并行初始化
  ])
}
```

启动时通过 `Promise.all` 并行初始化所有索引。每个 Model 的 `init*Index` 方法调用 `ESHelpers.initialIndex`，该方法检查索引是否存在，不存在则根据 JSON 模板创建：

```typescript
static initialIndex = async (_config: ConfigType, indexName: string) => {
  const mappings = await require('@/config/indices/template.' + indexName + '.index.json')
  const exists = await ESHelpers.esClient.indices.exists({ index: indexName })
  if (!exists) {
    await ESHelpers.esClient.indices.create({ index: indexName, ...mappings })
  }
}
```

**统一 CRUD 模式：**

每个 Model 类遵循一致的 CRUD 模式，通过 `ESHelpers` 封装所有数据库操作：

```typescript
// 查询 — ESHelpers.get() 封装 esClient.search()
static getById = (id: string) => ESHelpers.get(ClassroomModel.indexName, {
  query: { bool: { must: [{ term: { _id: id } }] } }
})

// 新增 — ESHelpers.addDirectly() 封装 esClient.index()
static add = (req, item) => ESHelpers.addDirectly(ClassroomModel.indexName, {
  ...item, created: getTimeStamp(req?.user)
})

// 更新 — ESHelpers.update() 封装 esClient.update()
static update = (req, item) => ESHelpers.update(req, ClassroomModel.indexName, item)

// 删除 — 软删除模式，设置 deleted: true 标记
static delete = (id: string) => ESHelpers.setDeletionFlags({
  indices: ClassroomModel.indexName, id, deleted: true
})
```

值得注意的是，**删除操作使用软删除模式** — 不真正删除文档，而是设置 `deleted: true` 标记，查询时通过 `must_not: [{ term: { deleted: true } }]` 过滤。

### 使用场景 2：全文搜索与聚合分析

Elasticsearch 的搜索能力在项目中被深度利用。以 `ClassroomModel.searchClassrooms` 为例：

```typescript
// 多策略文本搜索：精确匹配 > 短语匹配 > 模糊匹配 > 前缀通配
query.query.bool.must.push({
  bool: {
    should: [
      { match_phrase: { name: { query: name, boost: 10 } } },
      { term: { 'name.keyword': { value: name, boost: 8 } } },
      { query_string: { default_field: 'name', query: `"${escapedName}"~2`, boost: 3 } },
      { query_string: { default_field: 'name', query: wildcardQuery, boost: 1 } }
    ],
    minimum_should_match: 1
  }
})
```

**聚合分析用于课堂洞察：**

```typescript
// 通过 Aggregation 统计课堂过滤条件
const query = {
  size: 0,
  aggs: {
    subjects: { terms: { field: 'subject' } },
    grades: { terms: { field: 'grade' } }
  }
}
```

**Nested 查询用于嵌套数据结构：**

Classroom 索引使用 `nested` 类型存储讨论摘要和评估摘要，支持 `inner_hits` 精确查询嵌套文档：

```typescript
filter.push({
  nested: {
    path: 'discussion_meta_summary',
    query: {
      bool: {
        filter: [
          { term: { 'discussion_meta_summary.conversationType': conversationType } },
          { term: { 'discussion_meta_summary.timeKey': timeKey } }
        ]
      }
    },
    inner_hits: {}
  }
})
```

**大数据量分页 — Point-in-Time API：**

```typescript
// ESHelpers.bulkSearch 使用 PIT 实现深度分页
const pit = await ESHelpers.esClient.openPointInTime({ index: indexName, keep_alive: '1m' })
// ... search_after 循环直到结果集耗尽
await ESHelpers.esClient.closePointInTime({ id: pit.id })
```

## 关键概念（5 个）

### 1. Index 与 Mapping
Index 类似关系数据库中的"表"，Mapping 定义字段类型和索引行为。项目中每个 Model 对应一个 Index，Mapping 通过 `config/indices/template.*.index.json` 预定义。例如 `keyword` 类型用于精确匹配，`text` 类型用于全文搜索，`nested` 类型用于嵌套对象查询。

### 2. Document 模型
Elasticsearch 以 JSON Document 为基本存储单元，类似 MongoDB 的文档模型。项目通过 `_id` 字段作为主键，`_source` 存储完整文档内容。`ESHelpers.get()` 方法将 ES 原始响应转换为 `{ id, ...source }` 的统一格式。

### 3. 全文搜索与相关性评分
通过 `match_phrase`、`query_string`、`term` 等查询类型结合 `boost` 权重，实现多层级搜索相关性排序。项目在搜索课堂、课程计划等场景中广泛使用此能力。

### 4. Aggregations（聚合）
聚合框架允许对数据进行实时统计分析，无需预计算。项目用 `terms` 聚合统计分类分布，用 `filter` 聚合统计角色计数。这在传统数据库中需要 `GROUP BY` + 索引优化才能实现的查询，在 ES 中可以原生高效执行。

### 5. 最终一致性（Eventual Consistency）
Elasticsearch 使用近实时（Near Real-Time）索引机制，写入后默认需要约 1 秒才能被搜索到。项目中通过 `refresh: true` 参数强制立即刷新索引，牺牲写入性能换取数据即时可见性。这在高并发写入场景下可能成为性能瓶颈。

## 踩坑与经验

### 无事务支持
Elasticsearch 不支持跨文档事务。项目中的级联操作（如删除 Classroom 时同步删除关联的 Assignment 和 Submission）只能通过应用层代码逐步执行，存在部分失败的风险：

```typescript
// 删除课堂时，try-catch 包裹级联删除，失败被静默忽略
try {
  await ESHelpers.setDeletionFlags({
    indices: [ClassroomAssignmentModel.indexName, ClassroomAssignmentSubmissionModel.indexName],
    query: { term: { classroomId: id } },
    classroomDeleted: true
  })
} catch (error) { /* ignore */ }
```

### Mapping 冲突
一旦索引创建后，字段类型无法更改（只能新增字段）。项目通过 `updateMappingProperties` 方法在启动时追加新字段，但无法修改已有字段的类型。这要求在设计阶段就确定好字段类型。

### refresh: true 的性能代价
项目中所有写操作都使用 `refresh: true`，这会在每次写入后强制刷新索引段（segment），在高写入负载下可能导致性能问题。对于不需要即时可见的场景，可以考虑使用默认的 1 秒刷新间隔。

### 软删除导致的数据膨胀
所有删除操作使用 `deleted: true` 标记而非物理删除，长期运行后"已删除"文档会持续占用存储和影响查询性能。需要定期清理或配置 Index Lifecycle Management (ILM) 策略。

### 深度分页的限制
ES 默认限制 `from + size` 不超过 10,000。项目通过 `Point-in-Time` + `search_after` 解决了大数据量遍历需求，但仍存在 `size: 10000` 这样的硬编码上限值。

## 延伸学习

- [Elasticsearch: The Definitive Guide](https://www.elastic.co/guide/en/elasticsearch/guide/current/index.html) — 官方入门指南
- [Elasticsearch Node.js Client 文档](https://www.elastic.co/guide/en/elasticsearch/client/javascript-api/current/index.html) — 项目使用的客户端库
- [Elasticsearch as a Primary Database](https://www.elastic.co/blog/found-uses-of-elasticsearch) — 关于将 ES 用作主数据库的讨论
- [Mapping Types](https://www.elastic.co/guide/en/elasticsearch/reference/current/mapping-types.html) — 理解 `keyword` vs `text`、`nested` vs `object`
- [Aggregations](https://www.elastic.co/guide/en/elasticsearch/reference/current/search-aggregations.html) — 聚合框架完整参考

## 关联技术

- [→ Express](express.md) — HTTP 服务层，ESHelpers 在请求上下文中执行数据操作
- [→ GraphQL](graphql.md) — API 层，Resolver 调用 Model 方法查询 Elasticsearch
- [→ Redis](redis.md) — 缓存层，配合 Elasticsearch 减少高频查询压力
- [→ Data Flow](../architecture/data-flow.md) — 完整数据流：GraphQL → Model → ESHelpers → Elasticsearch
