### Describe a project you successfully led

#### Question: In four paragraphs or fewer, describe a project you led where you successfully solved a product problem with a technical solution. Ideal projects are ambiguous, challenging, and part of your professional work. This is optional. Filling it in will increase your chances of being invited to an introductory call

#### Answer:

I led the 0-to-1 build of Colleague AI, a K-12 platform designed to help teachers create lesson plans, run classroom activities, and grade student work with AI assistance. The core product problem was ambiguous and high-stakes: teachers wanted AI speed, but only if it worked reliably inside their existing LMS workflows (e.g., Canvas and Google Classroom) and under real school network conditions.
As the hands-on technical lead and foundational owner, I drove architecture and execution across backend, frontend, and browser extension teams (mentoring 1–2 engineers). I introduced a monorepo architecture (Yarn Workspaces + shared TypeScript contracts) to align APIs and reduce cross-team friction, then designed a provider-agnostic AI orchestration layer so we could route requests across OpenAI, Anthropic, Bedrock, and Google based on task type, quality, cost, and availability.
A major technical turning point was replacing a fragile WebSocket chat pipeline with an SSE-based streaming architecture for AI responses, plus robust chunk ordering and retry logic on both web and extension clients. This directly addressed frequent disconnects and inconsistent message rendering in low-quality school networks. In parallel, I implemented provider fallback and asynchronous processing (BullMQ + Redis) to keep long-running AI jobs stable and prevent single-provider outages from becoming user-facing incidents.
The result was a measurable product improvement: disconnect-related failures dropped by about 80%, first-token latency improved to under 200ms, and the platform maintained continuity during provider outages. Beyond reliability, the shared monorepo and standards improved engineering velocity and onboarding efficiency by roughly 50% based on team onboarding experience. This project succeeded because I translated an ambiguous product need—“AI that teachers can actually trust in class”—into resilient system design and execution.

### What is most important to you in your next role?

#### Question: All Product Engineers we hired in the last 3 years answered this. We'd like to understand how this role fits with what you're looking for next.

#### Answer: The most important thing for me in my next role is working on meaningful product problems where engineering quality directly improves user outcomes.

I’m looking for a team where product engineers have strong ownership from discovery to production, collaborate closely with design and product, and are held to a high bar on reliability and user experience.
That’s the environment where I do my best work and create the most impact.
