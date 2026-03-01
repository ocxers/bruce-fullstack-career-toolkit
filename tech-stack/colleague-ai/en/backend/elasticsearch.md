# Elasticsearch

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://www.elastic.co/elasticsearch |
| Documentation | https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html |
| GitHub | https://github.com/elastic/elasticsearch |
| Version in Project | `@elastic/elasticsearch` 8.4.0 |
| Layer | Backend — Data Storage Layer |
| License | Elastic License 2.0 / SSPL |

## What Is It?

Elasticsearch is a distributed search and analytics engine built on Apache Lucene. Using JSON documents as its data model, it provides near real-time full-text search, structured search, and data aggregation capabilities. It is typically used as a search layer alongside traditional relational databases, but in the Colleague AI project, it serves as the **sole primary data store**, taking on all responsibilities of a traditional database.

## Why Was It Chosen?

> [Inferred] The following rationale is inferred from the code structure; the team's original decision motivations cannot be confirmed.

Colleague AI using Elasticsearch as the primary data store (rather than just a search engine) is an unconventional architectural decision. Possible considerations include:

| Dimension | Elasticsearch | PostgreSQL | MongoDB |
|----------|--------------|------------|---------|
| Full-Text Search | Native support, works out of the box | Requires `tsvector`/extensions | Basic text indexing |
| Aggregation Analytics | Powerful Aggregation API | Requires complex SQL | Aggregation Pipeline |
| Schema Flexibility | Dynamic mapping, highly flexible | Strict schema | Flexible but no mapping constraints |
| Real-time Analytics | Near real-time search + aggregation | Requires additional optimization | Medium |
| Transaction Support | No ACID transactions | Full ACID | Multi-document transactions |
| Data Consistency | Eventual consistency | Strong consistency | Configurable consistency |

**[Inferred]** For an educational AI platform, full-text search of conversation content, aggregation analysis of classroom discussions, and flexible structured storage of lesson plans are core requirements — all of which are Elasticsearch's strengths. The team likely concluded that a unified data store would avoid introducing additional data synchronization complexity.

## How Is It Used in the Project?

### Use Case 1: Primary Data Store — 29+ Models Mapping to 41 Indices

**All business data** in the project is stored in Elasticsearch. The `colleague-be/src/models/` directory contains 29 Model classes, each corresponding to an Elasticsearch index, while the `config/indices/` directory contains 41 index mapping template files.

**Core Index Overview:**

| Index Name | Model File | Purpose |
|--------|-----------|------|
| `colleague_user` | `UserModel.ts` | User accounts and permissions |
| `colleague_conversation_meta` | `ConversationMetaModel.ts` | AI conversation metadata |
| `colleague_conversation_message` | `ConversationMessageModel.ts` | Conversation message content |
| `colleague_lesson_plan_pg` | `LessonPlanModel.ts` | Lesson plans |
| `colleague_classroom` | `ClassroomModel.ts` | Classroom management |
| `colleague_classroom_assignment` | `ClassroomAssignmentModel.ts` | Classroom assignments |
| `colleague_organization` | `OrganizationModel.ts` | Schools/organizations |
| `colleague_coredocs` | `CoreDocsModel.ts` | Document knowledge base |
| `colleague_coredocs_chunks` | `CoreDocsChunksModel.ts` | Document chunk vectors |

**Client Initialization (`ESHelpers.ts`):**

```typescript
// colleague-be/src/utils/ESHelpers.ts
const { Client } = require('@elastic/elasticsearch')

export default class ESHelpers {
  protected static esUrl = parsed?.ES_URL ? parsed?.ES_URL : config.esUrl
  public static esClient = new Client({ node: ESHelpers.esUrl })
}
```

The project uses a singleton pattern to create the Elasticsearch Client; all Models interact with ES through `ESHelpers` static methods.

**Index Initialization (`initIndices.ts`):**

```typescript
// colleague-be/src/routes/initIndices.ts
const initialIndices = async () => {
  const appConfig = require('@/config/' + env + '.config').default
  await Promise.all([
    UserModel.initUserIndex(appConfig),
    ConversationMetaModel.initConversationMetaIndex(appConfig),
    ClassroomModel.initClassroomIndex(appConfig),
    LessonPlanModel.initLessonPlanIndex(appConfig),
    // ... 35+ indices initialized in parallel
  ])
}
```

All indices are initialized in parallel via `Promise.all` at startup. Each Model's `init*Index` method calls `ESHelpers.initialIndex`, which checks if the index exists and creates it from a JSON template if not:

```typescript
static initialIndex = async (_config: ConfigType, indexName: string) => {
  const mappings = await require('@/config/indices/template.' + indexName + '.index.json')
  const exists = await ESHelpers.esClient.indices.exists({ index: indexName })
  if (!exists) {
    await ESHelpers.esClient.indices.create({ index: indexName, ...mappings })
  }
}
```

**Unified CRUD Pattern:**

Each Model class follows a consistent CRUD pattern, with all database operations encapsulated through `ESHelpers`:

```typescript
// Query — ESHelpers.get() wraps esClient.search()
static getById = (id: string) => ESHelpers.get(ClassroomModel.indexName, {
  query: { bool: { must: [{ term: { _id: id } }] } }
})

// Create — ESHelpers.addDirectly() wraps esClient.index()
static add = (req, item) => ESHelpers.addDirectly(ClassroomModel.indexName, {
  ...item, created: getTimeStamp(req?.user)
})

// Update — ESHelpers.update() wraps esClient.update()
static update = (req, item) => ESHelpers.update(req, ClassroomModel.indexName, item)

// Delete — Soft delete pattern, setting deleted: true flag
static delete = (id: string) => ESHelpers.setDeletionFlags({
  indices: ClassroomModel.indexName, id, deleted: true
})
```

Notably, **delete operations use a soft delete pattern** — documents are not actually deleted but rather flagged with `deleted: true`, and queries filter them via `must_not: [{ term: { deleted: true } }]`.

### Use Case 2: Full-Text Search and Aggregation Analytics

Elasticsearch's search capabilities are deeply utilized in the project. Using `ClassroomModel.searchClassrooms` as an example:

```typescript
// Multi-strategy text search: exact match > phrase match > fuzzy match > prefix wildcard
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

**Aggregation analytics for classroom insights:**

```typescript
// Using Aggregation to compute classroom filter criteria
const query = {
  size: 0,
  aggs: {
    subjects: { terms: { field: 'subject' } },
    grades: { terms: { field: 'grade' } }
  }
}
```

**Nested queries for nested data structures:**

The Classroom index uses `nested` types to store discussion summaries and assessment summaries, supporting `inner_hits` for precise nested document queries:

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

**Large-volume Pagination — Point-in-Time API:**

```typescript
// ESHelpers.bulkSearch uses PIT for deep pagination
const pit = await ESHelpers.esClient.openPointInTime({ index: indexName, keep_alive: '1m' })
// ... search_after loop until result set is exhausted
await ESHelpers.esClient.closePointInTime({ id: pit.id })
```

## Key Concepts (5)

### 1. Index and Mapping
An Index is analogous to a "table" in a relational database, and a Mapping defines field types and indexing behavior. In the project, each Model corresponds to an Index, with Mappings predefined via `config/indices/template.*.index.json`. For example, `keyword` type is used for exact matching, `text` type for full-text search, and `nested` type for nested object queries.

### 2. Document Model
Elasticsearch uses JSON Documents as its basic storage unit, similar to MongoDB's document model. The project uses the `_id` field as the primary key and `_source` to store complete document content. The `ESHelpers.get()` method converts raw ES responses into a unified `{ id, ...source }` format.

### 3. Full-Text Search and Relevance Scoring
By combining query types like `match_phrase`, `query_string`, and `term` with `boost` weights, multi-tier search relevance ranking is achieved. The project extensively uses this capability for searching classrooms, lesson plans, and more.

### 4. Aggregations
The aggregation framework enables real-time statistical analysis without pre-computation. The project uses `terms` aggregation for category distribution and `filter` aggregation for role counts. Queries that would require `GROUP BY` + index optimization in traditional databases can be executed natively and efficiently in ES.

### 5. Eventual Consistency
Elasticsearch uses a Near Real-Time (NRT) indexing mechanism, with writes taking approximately 1 second by default before becoming searchable. The project forces immediate index refresh via the `refresh: true` parameter, trading write performance for instant data visibility. This can become a performance bottleneck in high-concurrency write scenarios.

## Pitfalls & Lessons Learned

### No Transaction Support
Elasticsearch does not support cross-document transactions. Cascading operations in the project (e.g., deleting a Classroom along with associated Assignments and Submissions) can only be executed step by step through application-layer code, with a risk of partial failures:

```typescript
// When deleting a classroom, cascade deletes are wrapped in try-catch, failures silently ignored
try {
  await ESHelpers.setDeletionFlags({
    indices: [ClassroomAssignmentModel.indexName, ClassroomAssignmentSubmissionModel.indexName],
    query: { term: { classroomId: id } },
    classroomDeleted: true
  })
} catch (error) { /* ignore */ }
```

### Mapping Conflicts
Once an index is created, field types cannot be changed (only new fields can be added). The project appends new fields at startup via the `updateMappingProperties` method, but cannot modify existing field types. This requires determining field types correctly during the design phase.

### Performance Cost of refresh: true
All write operations in the project use `refresh: true`, which forces an index segment refresh after every write. Under high write loads, this can cause performance issues. For scenarios that don't require instant visibility, the default 1-second refresh interval could be used instead.

### Data Bloat from Soft Deletes
All delete operations use `deleted: true` flags rather than physical deletion. Over long-running periods, "deleted" documents continue to consume storage and affect query performance. Regular cleanup or Index Lifecycle Management (ILM) policy configuration is needed.

### Deep Pagination Limitations
ES defaults to limiting `from + size` to no more than 10,000. The project solves large-volume traversal needs through `Point-in-Time` + `search_after`, but hardcoded upper limits like `size: 10000` still exist.

## Further Learning

- [Elasticsearch: The Definitive Guide](https://www.elastic.co/guide/en/elasticsearch/guide/current/index.html) — Official getting started guide
- [Elasticsearch Node.js Client Documentation](https://www.elastic.co/guide/en/elasticsearch/client/javascript-api/current/index.html) — Client library used in the project
- [Elasticsearch as a Primary Database](https://www.elastic.co/blog/found-uses-of-elasticsearch) — Discussion on using ES as a primary database
- [Mapping Types](https://www.elastic.co/guide/en/elasticsearch/reference/current/mapping-types.html) — Understanding `keyword` vs `text`, `nested` vs `object`
- [Aggregations](https://www.elastic.co/guide/en/elasticsearch/reference/current/search-aggregations.html) — Complete aggregation framework reference

## Related Technologies

- [-> Express](express.md) — HTTP service layer; ESHelpers executes data operations within the request context
- [-> GraphQL](graphql.md) — API layer; Resolvers call Model methods to query Elasticsearch
- [-> Redis](redis.md) — Caching layer, working alongside Elasticsearch to reduce high-frequency query pressure
- [-> Data Flow](../architecture/data-flow.md) — Complete data flow: GraphQL -> Model -> ESHelpers -> Elasticsearch
