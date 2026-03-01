# Stripe

## 基本信息

| 属性 | 值 |
|------|-----|
| 官方网站 | https://stripe.com/ |
| 官方文档 | https://docs.stripe.com/ |
| GitHub | https://github.com/stripe/stripe-node |
| 项目中的版本 | `stripe ^14.17.0` (colleague-be) |
| 所属层级 | 后端 |
| 许可证 | MIT |

## 是什么？

Stripe 是全球领先的在线支付处理平台，为开发者提供完整的支付基础设施 API。核心特点：

1. **开发者优先** -- API 设计清晰，SDK 覆盖主流语言，文档质量极高
2. **完整的订阅管理** -- Checkout、Customer Portal、Webhook 覆盖订阅全生命周期
3. **合规与安全** -- 内置 PCI DSS 合规，开发者不需要直接处理信用卡数据

## 为什么选它？

Colleague AI 是面向教育行业的 SaaS 产品，需要支持按月订阅的付费模式（FREE / PLUS 层级）。Stripe 提供了开箱即用的订阅管理、Webhook 事件驱动和客户自助门户，显著降低了支付系统的开发和维护成本。

| 对比项 | Stripe | Paddle | LemonSqueezy |
|--------|--------|--------|--------------|
| 定位 | 通用支付平台 | Merchant of Record | Merchant of Record |
| 税务处理 | 需自行或用 Stripe Tax | 自动处理全球税务 | 自动处理全球税务 |
| 订阅管理 | 完整 API + Portal | 完整 API + Portal | 完整 API + Portal |
| 定价灵活性 | 极高（自定义计费逻辑） | 中等 | 中等 |
| 开发者体验 | 行业标杆 | 良好 | 良好 |
| 支持的支付方式 | 135+ 种 | 较少 | 较少 |
| 费率 | 2.9% + 30¢ | 5% + 50¢ | 5% + 50¢ |
| 适用场景 | 任何规模的支付需求 | 希望简化税务 | 中小型 SaaS |

## 在项目中怎么用的？

### 使用场景 1：Checkout Session（订阅结账）

用户选择 PLUS 订阅计划后，后端通过 Stripe API 创建 Checkout Session，前端跳转到 Stripe 托管的支付页面：

```typescript
// colleague-be/src/controllers/stripeController.ts
export const createCheckoutSession = async (priceId: string, userId: string) => {
  const session = await stripe.checkout.sessions.create({
    payment_method_types: ['card'],
    line_items: [{ price: priceId, quantity: 1 }],
    client_reference_id: userId,
    mode: 'subscription',
    success_url: `${process.env.LTI_FRONTEND_HOST}/subscription`,
    cancel_url: `${process.env.LTI_FRONTEND_HOST}/pricingTable`
  })
  return session.url || undefined
}
```

通过 `client_reference_id` 将 Stripe 订阅与系统内部的用户 ID 关联。

### 使用场景 2：Webhook 事件处理

Stripe 通过 Webhook 通知订阅状态变更。后端在 Express 中注册了专用的 Webhook 端点，使用 `express.raw()` 接收原始请求体以验证签名：

```typescript
// colleague-be/src/app.ts
app.post('/stripe-webhook', express.raw({ type: 'application/json' }), stripeController)

// colleague-be/src/controllers/stripeController.ts
const stripeWebhook = async (request, response) => {
  const signature = request.headers['stripe-signature']
  event = stripe.webhooks.constructEvent(
    request.rawBody, signature, process.env.STRIPE_WEBHOOK_SECRET
  )
  // 处理 customer.subscription.created / updated / deleted
  // 处理 checkout.session.completed
}
```

订阅状态变更时自动触发用户角色升降级：

```typescript
// 订阅激活 → 升级到 TeacherPlus
if (status === 'active') {
  UserModel.upgradeTeacherToTeacherPlusRole(userId)
}
// 订阅取消 → 降级到 Teacher
if (status === 'canceled' || (cancel_at_period_end && expired)) {
  UserModel.downgradeTeacherPlusToTeacherRole(userId)
}
```

### 使用场景 3：Credit 用量限制系统

项目实现了基于订阅层级的 Credit 限额机制，FREE 和 PLUS 用户有不同的月度使用上限：

```typescript
// colleague-be/src/middleware/subscriptionCheck.ts
export const BASIC_CREDIT_LIMIT = parseInt(process.env.FREE_TIER_CREDIT_MONTHLY_LIMIT || '0')
export const PLUS_CREDIT_LIMIT = parseInt(process.env.PLUS_TIER_CREDIT_MONTHLY_LIMIT || '0')
```

订阅类型对应的产品层级：

```typescript
// colleague-be/src/models/UserSubscriptionModel.ts
static getSubscriptionType = (plan: string): SubscriptionType => {
  switch (plan) {
    case 'ColleagueAIPlus': return SubscriptionType.ColleagueAIPlus
    case 'ColleagueAIGroup': return SubscriptionType.ColleagueAIGroup
    default: return SubscriptionType.ColleagueAIBasic
  }
}
```

### 使用场景 4：Customer Portal & Billing 查询

用户可以通过 Stripe Customer Portal 自助管理订阅（升降级、取消、更新支付方式），后端提供 Portal Session 创建和账单信息查询：

```typescript
// colleague-be/src/graphql/resolvers/userSubscription.resolvers.ts
const session = await stripe.billingPortal.sessions.create({
  customer: subscription.customer,
  return_url: `${process.env.LTI_FRONTEND_HOST}/subscription`
})
```

### 使用场景 5：试用期管理

项目支持平台管理的试用订阅（非 Stripe 原生试用），通过 `colleague-managed-trial` 状态标记：

```typescript
// colleague-be/src/models/UserSubscriptionModel.ts
static addTrialSubscription = async (userId: string) => {
  const trialPeriodDays = parseInt(process.env.TRIAL_PERIOD_DAYS || '30')
  await UserSubscriptionModel.upsert({
    userId,
    subscription: `colleague_trial_${userId}`,
    role: 'ColleagueAIPlus',
    status: 'colleague-managed-trial',
    current_period_start: Math.floor(trialStartDate.getTime() / 1000),
    current_period_end: Math.floor(trialEndDate.getTime() / 1000)
  })
}
```

## 关键概念

### 1. Webhook 签名验证

Stripe Webhook 请求附带 `stripe-signature` 头部，后端使用 `STRIPE_WEBHOOK_SECRET` 验证请求真实性，防止伪造：

```typescript
stripe.webhooks.constructEvent(request.rawBody, signature, process.env.STRIPE_WEBHOOK_SECRET)
```

**关键点**：Webhook 端点必须使用 `express.raw()` 而非 `express.json()` 中间件，否则 JSON 解析会破坏原始请求体，导致签名验证失败。

### 2. Product Metadata 驱动角色映射

Stripe Product 的 metadata 中配置了 `role` 和 `canceled_role` 字段，Webhook 处理器根据这些元数据自动映射到系统内的用户角色，无需硬编码。

### 3. Subscription 生命周期

```
Checkout → created → active → (cancel_at_period_end) → canceled
                       ↓
                  updated (plan change)
```

### 4. 实时状态同步

订阅状态变更后，通过 Socket.IO 立即通知前端刷新用户状态：

```typescript
await SocketIOServices.emitSubscriptionChangedMessage([user.email])
```

### 5. Upsert 模式

订阅记录使用 Upsert（按 subscriptionId 查找，存在则更新，不存在则创建），确保 Webhook 的幂等性 -- 重复投递不会创建重复记录。

## 踩坑与经验

1. **Raw Body 必须保留** -- Stripe Webhook 验证需要原始请求体，Express 5 中需要在 Webhook 路由之前使用 `express.raw()` 而非全局 `express.json()`
2. **Webhook 幂等处理** -- Stripe 可能重复发送同一事件，使用 Upsert 模式和状态检查避免重复操作
3. **试用与付费订阅并存** -- 系统同时支持 Stripe 管理的付费订阅和平台自管的试用订阅，查询时需要区分 `status !== 'colleague-managed-trial'`
4. **时间戳单位** -- Stripe 使用 Unix 秒级时间戳，JavaScript 使用毫秒级，项目中需要 `Math.floor(Date.now() / 1000)` 转换
5. **异步角色变更** -- 角色升降级使用 `.then().catch()` 模式异步执行，不阻塞 Webhook 响应，确保 Stripe 不会因超时而重试

## 延伸学习

- [Stripe 订阅集成指南](https://docs.stripe.com/billing/subscriptions/overview)
- [Stripe Webhook 最佳实践](https://docs.stripe.com/webhooks/best-practices)
- [Stripe Checkout 快速入门](https://docs.stripe.com/checkout/quickstart)
- [Stripe Customer Portal](https://docs.stripe.com/customer-management)
- [SaaS 订阅计费架构设计](https://stripe.com/guides/billing-and-pricing-toolkit)

## 关联技术

- [Express](./express.md) -- Stripe Webhook 端点挂载在 Express 路由上
- [认证架构](../architecture/authentication.md) -- 订阅状态影响用户角色和权限 [推断]
- [Socket.IO](./socket-io.md) -- 订阅变更通过 Socket.IO 实时推送到前端
