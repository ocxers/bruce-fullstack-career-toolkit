# Tech: Browser Extension DOM Injection (EN)

## Problem Statement
Embedding AI into 3rd-party platforms (e.g., Canvas) requires UI injection and content extraction without breaking host functionality.

## Mental Model
Using Content Scripts to inject Shadow DOM for style isolation and MutationObserver to handle page changes.

## How I Used It
- **Where**: `colleague-chat-extension`.
- **Why**: Teachers get AI assistance without leaving their current workflow.

## Pitfalls & Edge Cases
- **SPA route changes**: Single-page apps use History API for navigation without reloading Content Scripts. Must intercept `popstate` and `pushState`.
- **Shadow DOM leaks**: Some global styles (e.g., `font-family` inheritance) penetrate Shadow DOM. Explicitly reset root element styles.
- **CSP restrictions**: Target page CSP may block inline scripts or external resources. Configure via `manifest.json` `content_security_policy`.
- **iframe nesting**: LMS pages frequently use nested iframes. Content Scripts don't inject into iframes by default—set `all_frames: true` in manifest.
- **DOM race conditions**: Attempting injection before page render completes causes anchor-not-found errors. Implement MutationObserver-based "wait+inject" pattern.
- **Memory leaks**: MutationObserver callbacks referencing external state without `disconnect()` on page unload cause memory leaks.

## Trade-offs & Alternatives
| Approach | Pros | Cons | Best For |
|----------|------|------|----------|
| Content Script + Shadow DOM | Good style isolation, lifecycle control | Complex implementation, debugging difficulty | Embedding complex UI in target pages |
| iframe injection | Complete isolation, independent runtime | High communication cost, no host DOM access | Standalone feature modules |
| Popup extension | Simple development, no host impact | Cannot embed in page, interaction interruption | Lightweight tool extensions |
| Side Panel API | Native Chrome support, stable | Limited browser compatibility | Chrome 114+ environments |

**Why Content Script + Shadow DOM**: The core requirement was for teachers to access AI without leaving their current page. iframe would add communication complexity; Popup would interrupt workflow.

## Practical Checklist
- [ ] Use Shadow DOM (`attachShadow({mode: 'open'})`) for style isolation
- [ ] Use MutationObserver on target containers for dynamic injection
- [ ] Implement FSM for injection lifecycle (Searching → Injecting → Mounted → Validating)
- [ ] Design multi-anchor matching algorithm instead of relying on unstable CSS classes
- [ ] Configure `all_frames: true` for iframe nesting
- [ ] Listen for `popstate` / `pushState` to handle SPA routing
- [ ] Implement `disconnect()` logic to prevent MutationObserver memory leaks
- [ ] Establish content↔background communication protocol via `runtime.sendMessage`

## Interview Q&A
- **Q: Why Shadow DOM instead of iframe for UI injection?**
  - A: Shadow DOM allows direct access to host page DOM (e.g., extracting assignment content) while iframe requires cross-origin messaging. Shadow DOM also provides style isolation without affecting host page styles.
- **Q: Is MutationObserver performance-expensive? How did you optimize it?**
  - A: Cost depends on observation scope. I limited `subtree` depth and used `attributeFilter` to narrow the watch scope. I also debounced high-frequency mutation callbacks to prevent unnecessary re-injection.
- **Q: How do you handle DOM structure changes in 3rd-party pages?**
  - A: Designed a "multi-anchor" matching algorithm based on text features and neighboring nodes rather than hardcoded CSS selectors. When the primary anchor fails, it falls back to secondary anchors. FSM manages injection state to prevent duplicates.
- **Q: How do Content Script and Background Script communicate?**
  - A: Via Chrome Runtime Messaging API. We defined a request/response protocol—Content Script sends page context (e.g., current student assignment), Background Script calls the backend AI service and streams results back via Port long connections.
- **Q: How did you test the browser extension?**
  - A: Three layers: 1) Unit tests covering injection logic and anchor matching; 2) Integration tests using Puppeteer to simulate real page environments; 3) Manual regression across different LMS platforms. E2E automation is a current improvement area.

## Used In Projects
- [Colleague AI](../../projects/colleagueai/output/project-retrospective.en.md)
