# RULES — Career Knowledge Base Writing Standard

## 1. Purpose
This repo exists to convert real engineering work into:
- structured retrospectives
- deep technical understanding
- interview-ready communication

## 2. File & Naming Conventions
- All notes are Markdown: `.md`
- Filenames are `kebab-case.md`
- Use prefixes only if helpful:
  - `project-...`
  - `tech-...`
  - `story-...`
- Keep each note focused. Prefer multiple smaller notes over one massive one.

## 3. Cross-Linking
Every note must link to related notes:

### Project notes must include
- `Related Tech:` links to `/tech/...`
- `Interview Stories:` links to `/interview/...`
- `Tags:` (optional) for quick filtering

### Tech notes must include
- `Used In Projects:` links to `/projects/...`
- `Interview Q&A:` at least 5 bullets (common questions + crisp answers)

## 4. Anonymization & Safety
- Never expose real client/company names, internal URLs, secrets, proprietary code, or confidential metrics.
- Use placeholders: `[ClientA]`, `[TeamX]`, `[ServiceY]`, `[MetricZ]`.
- If a detail is sensitive but important conceptually, describe it abstractly.

## 5. Retrospective Quality Bar
Each project retrospective must contain:

1) **Summary**
- What it was
- Why it mattered
- My role and scope (impact radius)

2) **Context & Constraints**
- timeline, resources, legacy constraints, business goals

3) **Architecture / Key Decisions**
- decisions + rationale
- trade-offs & alternatives (what we didn’t choose and why)

4) **Execution**
- milestones, risks, mitigation

5) **Outcomes**
- measurable results (or best proxies)
- what improved (speed, reliability, cost, DX, conversion)

6) **Lessons Learned**
- what I’d repeat
- what I’d do differently

7) **If I Rebuild Today**
- how the approach changes with today’s tools/knowledge

8) **Interview-Ready Highlights**
- STAR bullet(s)
- 30s + 2min explanation versions

9) **Open Questions**
- missing facts, metrics, or details to confirm later

## 6. Tech Note Quality Bar
Each tech note must contain:

- **Problem Statement**
- **Concept / Mental Model**
- **How I Used It**
- **Common Pitfalls**
- **Trade-offs & Alternatives**
- **Practical Checklist**
- **Interview Q&A** (at least 5)

## 7. Interview Content Standard
- Use STAR format for stories.
- Keep phrasing crisp and neutral.
- Maintain:
  - 30-second version
  - 2-minute version
  - metrics & trade-offs
  - “what I learned” ending

## 8. Style
- Prefer short sentences.
- Use headings and bullet points.
- Distinguish “Facts” vs “Assumptions”.
- Avoid fluff; keep it engineering-focused.

## 9. JD Alignment (Optional, Single Active JD)

### 9.1 Concept
JD alignment is optional. I may specify **one active target JD** by name (alias).
If no active JD is specified, do not generate any JD mapping content.

### 9.2 Active JD Format
When I want JD alignment, I will provide either:
- an alias + pasted JD text, e.g. `ACTIVE_JD: frontend-2026-02` + JD content
or
- an alias + a local path in this repo, e.g. `ACTIVE_JD: frontend-2026-02 (jds/frontend-2026-02.md)`

The alias is the only identifier needed. No need to create notes for every JD.

### 9.3 Where JD Mapping Applies
Only generate a "JD Mapping" section when:
- `ACTIVE_JD` is provided in my request.

If `ACTIVE_JD` is provided, add to the end of the note (projects/interview only):

#### JD Mapping — <ACTIVE_JD>
- Matching requirements (3–6 bullets):
- Evidence (links to sections / metrics):
- Gaps / risks (truthful):
- Interview phrasing (30s + 2min):

Tech notes do NOT require JD mapping unless explicitly requested.

### 9.4 Keyword Discipline
- Mirror JD keywords only when true.
- Prefer evidence (metrics, scale, trade-offs) over keyword stuffing.
- Never invent experience. Use “Not done / Would approach like …” for gaps.

### 9.5 Keep It Thin
JD Mapping must be short (5–15 lines) and link out rather than duplicate content.

## 10. Bilingual Output (CN + EN)

### 10.1 Default Behavior
For every newly generated note, produce **two files**:
- Chinese version: `*.cn.md`
- English version: `*.en.md`

Example:
- `projects/colleagueai/overview.cn.md`
- `projects/colleagueai/overview.en.md`

### 10.2 Structure Consistency
The CN and EN versions must:
- use the **same headings and section order**
- contain the **same facts, metrics, and decisions**
- differ only in language, not content

### 10.3 Tone & Style
- CN: clear, natural Chinese, engineering-focused, concise.
- EN: interview-ready professional English, concise, avoids Chinglish.
- Do not invent details in either language. If uncertain, mark as `Open Questions`.

### 10.4 Cross-linking Rules
Cross-links should point to the matching language version whenever possible:
- CN note links to `*.cn.md`
- EN note links to `*.en.md`

If only one language exists for a target note, link to that one.

### 10.5 JD Mapping Language
If `ACTIVE_JD` is provided:
- Include the **JD Mapping** section in both CN and EN.
- EN version should mirror JD keywords truthfully (no keyword stuffing).

### 10.6 Interview Story Bank
For `interview/story-bank`:
- Append one STAR story in both languages:
  - `interview/story-bank.cn.md` (append)
  - `interview/story-bank.en.md` (append)

Maintain consistent story IDs/titles across both files.

## 11. Output Placement (Project Output Folder)

### 11.1 Project-scoped outputs
For any request that is explicitly scoped to a project (e.g. `projects/<name>/`), place generated files under:

- `projects/<project>/output/`

This includes:
- project retrospectives and sub-notes
- project-specific summaries
- project-specific STAR story extracts (optional)
- project-specific checklists / timelines

### 11.2 Global knowledge stays global (recommended)
Do NOT move global reusable content into a single project folder.

Keep these as global libraries:
- Cross-project tech deep dives: `tech/`
- Global interview bank: `interview/`
- Glossary: `glossary/`

Rationale: avoid duplication and improve searchability.

### 11.3 Bilingual file naming in output
Inside `projects/<project>/output/`, all notes must be bilingual:
- `*.cn.md`
- `*.en.md`

Example:
- `projects/colleagueai/output/overview.cn.md`
- `projects/colleagueai/output/overview.en.md`

### 11.4 Linking convention
- Project output notes should link to global notes when relevant:
  - CN links → `../..` paths to `tech/*.cn.md` and `interview/*.cn.md` when available
  - EN links → `tech/*.en.md` and `interview/*.en.md`
- Avoid duplicating full global content inside project output. Prefer links.

### 11.5 Interview story handling (global + project index)
- Always append the selected STAR story to:
  - `interview/story-bank.cn.md`
  - `interview/story-bank.en.md`
- Also create/update a lightweight per-project index:
  - `projects/<project>/output/stories.cn.md`
  - `projects/<project>/output/stories.en.md`
  The per-project index must link to the global story-bank anchors and must NOT duplicate the full story text.