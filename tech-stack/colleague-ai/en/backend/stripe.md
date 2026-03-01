# Stripe

## Basic Information

| Property | Value |
|------|-----|
| Official Website | https://stripe.com/ |
| Documentation | https://docs.stripe.com/ |
| GitHub | https://github.com/stripe/stripe-node |
| Version in Project | `stripe ^14.17.0` (colleague-be) |
| Layer | Backend |
| License | MIT |

## What Is It?

Stripe is the world's leading online payment processing platform, providing developers with a complete payment infrastructure API. Core features:

1. **Developer-First** -- Clean API design, SDKs covering major languages, extremely high-quality documentation
2. **Complete Subscription Management** -- Checkout, Customer Portal, and Webhooks cover the entire subscription lifecycle
3. **Compliance and Security** -- Built-in PCI DSS compliance; developers don't need to handle credit card data directly

## Why Was It Chosen?

Colleague AI is an education-focused SaaS product that needs to support monthly subscription billing models (FREE / PLUS tiers). Stripe provides out-of-the-box subscription management, Webhook-driven event handling, and a customer self-service portal, significantly reducing the development and maintenance cost of the payment system.

| Comparison | Stripe | Paddle | LemonSqueezy |
|--------|--------|--------|--------------|
| Positioning | General payment platform | Merchant of Record | Merchant of Record |
| Tax Handling | Self-managed or via Stripe Tax | Automatic global tax handling | Automatic global tax handling |
| Subscription Management | Complete API + Portal | Complete API + Portal | Complete API + Portal |
| Pricing Flexibility | Very high (custom billing logic) | Medium | Medium |
| Developer Experience | Industry benchmark | Good | Good |
| Supported Payment Methods | 135+ | Fewer | Fewer |
| Fee Rate | 2.9% + 30¢ | 5% + 50¢ | 5% + 50¢ |
| Use Cases | Any scale of payment needs | Simplify tax compliance | Small-to-medium SaaS |

## How Is It Used in the Project?

### Use Case 1: Checkout Session (Subscription Checkout)

After a user selects the PLUS subscription plan, the backend creates a Checkout Session via the Stripe API, and the frontend redirects to Stripe's hosted payment page:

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

The `client_reference_id` links the Stripe subscription to the system's internal user ID.

### Use Case 2: Webhook Event Handling

Stripe notifies subscription status changes via Webhooks. The backend registers a dedicated Webhook endpoint in Express, using `express.raw()` to receive the raw request body for signature verification:

```typescript
// colleague-be/src/app.ts
app.post('/stripe-webhook', express.raw({ type: 'application/json' }), stripeController)

// colleague-be/src/controllers/stripeController.ts
const stripeWebhook = async (request, response) => {
  const signature = request.headers['stripe-signature']
  event = stripe.webhooks.constructEvent(
    request.rawBody, signature, process.env.STRIPE_WEBHOOK_SECRET
  )
  // Handle customer.subscription.created / updated / deleted
  // Handle checkout.session.completed
}
```

Subscription status changes automatically trigger user role upgrades/downgrades:

```typescript
// Subscription activated → upgrade to TeacherPlus
if (status === 'active') {
  UserModel.upgradeTeacherToTeacherPlusRole(userId)
}
// Subscription canceled → downgrade to Teacher
if (status === 'canceled' || (cancel_at_period_end && expired)) {
  UserModel.downgradeTeacherPlusToTeacherRole(userId)
}
```

### Use Case 3: Credit Usage Limit System

The project implements a credit limit mechanism based on subscription tier, with different monthly usage caps for FREE and PLUS users:

```typescript
// colleague-be/src/middleware/subscriptionCheck.ts
export const BASIC_CREDIT_LIMIT = parseInt(process.env.FREE_TIER_CREDIT_MONTHLY_LIMIT || '0')
export const PLUS_CREDIT_LIMIT = parseInt(process.env.PLUS_TIER_CREDIT_MONTHLY_LIMIT || '0')
```

Subscription type to product tier mapping:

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

### Use Case 4: Customer Portal & Billing Queries

Users can self-manage their subscriptions through the Stripe Customer Portal (upgrade/downgrade, cancel, update payment methods). The backend provides Portal Session creation and billing information queries:

```typescript
// colleague-be/src/graphql/resolvers/userSubscription.resolvers.ts
const session = await stripe.billingPortal.sessions.create({
  customer: subscription.customer,
  return_url: `${process.env.LTI_FRONTEND_HOST}/subscription`
})
```

### Use Case 5: Trial Period Management

The project supports platform-managed trial subscriptions (not Stripe's native trials), marked with a `colleague-managed-trial` status:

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

## Key Concepts

### 1. Webhook Signature Verification

Stripe Webhook requests include a `stripe-signature` header. The backend verifies request authenticity using `STRIPE_WEBHOOK_SECRET` to prevent forgery:

```typescript
stripe.webhooks.constructEvent(request.rawBody, signature, process.env.STRIPE_WEBHOOK_SECRET)
```

**Key Point**: The Webhook endpoint must use `express.raw()` instead of `express.json()` middleware; otherwise JSON parsing will alter the raw request body, causing signature verification to fail.

### 2. Product Metadata-Driven Role Mapping

The `role` and `canceled_role` fields configured in Stripe Product metadata allow the Webhook handler to automatically map to system user roles based on this metadata, without hardcoding.

### 3. Subscription Lifecycle

```
Checkout → created → active → (cancel_at_period_end) → canceled
                       ↓
                  updated (plan change)
```

### 4. Real-time Status Synchronization

After subscription status changes, the frontend is immediately notified to refresh user status via Socket.IO:

```typescript
await SocketIOServices.emitSubscriptionChangedMessage([user.email])
```

### 5. Upsert Pattern

Subscription records use Upsert (find by subscriptionId; update if exists, create if not), ensuring Webhook idempotency -- duplicate deliveries do not create duplicate records.

## Pitfalls & Lessons Learned

1. **Raw Body Must Be Preserved** -- Stripe Webhook verification requires the raw request body; in Express 5, `express.raw()` must be used before the Webhook route rather than the global `express.json()`
2. **Webhook Idempotency Handling** -- Stripe may send the same event multiple times; the Upsert pattern and status checks prevent duplicate operations
3. **Trial and Paid Subscription Coexistence** -- The system simultaneously supports Stripe-managed paid subscriptions and platform-managed trial subscriptions; queries must distinguish `status !== 'colleague-managed-trial'`
4. **Timestamp Units** -- Stripe uses Unix second-precision timestamps while JavaScript uses millisecond-precision; the project converts with `Math.floor(Date.now() / 1000)`
5. **Asynchronous Role Changes** -- Role upgrades/downgrades use the `.then().catch()` pattern for asynchronous execution, avoiding blocking the Webhook response and ensuring Stripe doesn't retry due to timeouts

## Further Learning

- [Stripe Subscription Integration Guide](https://docs.stripe.com/billing/subscriptions/overview)
- [Stripe Webhook Best Practices](https://docs.stripe.com/webhooks/best-practices)
- [Stripe Checkout Quick Start](https://docs.stripe.com/checkout/quickstart)
- [Stripe Customer Portal](https://docs.stripe.com/customer-management)
- [SaaS Subscription Billing Architecture Design](https://stripe.com/guides/billing-and-pricing-toolkit)

## Related Technologies

- [Express](./express.md) -- Stripe Webhook endpoint is mounted on Express routes
- [Authentication Architecture](../architecture/authentication.md) -- Subscription status affects user roles and permissions [Inferred]
- [Socket.IO](./socket-io.md) -- Subscription changes are pushed to the frontend in real time via Socket.IO
