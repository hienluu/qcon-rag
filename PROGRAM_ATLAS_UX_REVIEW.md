# Program Atlas — UX Design Review & Implementation Specification

## 1. Purpose and audience

Program Atlas is an AI-powered technical knowledge discovery and decision-support experience built around QCon conference programs. Its primary value is not finding talks, but helping practitioners understand engineering approaches, discover relevant evidence, and explore questions they might otherwise overlook.

Target users:
- Senior and staff software engineers: implementation patterns, practical constraints, failure modes, and operational details.
- Architects: system boundaries, architectural patterns, relationships, and trade-offs.
- Engineering directors: investment priorities, platform ownership, organizational adoption, governance, and risk.

This specification is based on a static desktop mockup and a heuristic UX review, not usability testing or inspection of the implementation. Existing interactions, responsive behavior, dark mode, and source accuracy have not been verified. Examples below are illustrative, not independently verified claims about conference talks.

## 2. Assessment

The existing design has a distinctive editorial identity and a strong conceptual foundation. Preserve the question-first experience, serif/sans-serif typography, restrained borders, approach-based synthesis, cross-program discovery, and multiple engineering perspectives.

The main weakness is that the interface behaves more like a curated technical publication than an interactive research experience.

| Area | Observed issue | Desired outcome |
|---|---|---|
| Answer | Dense opening paragraph combines conclusion, examples, and rationale | Main conclusion understood within seconds |
| Approaches | Long headings, truncated descriptions, ambiguous colored dots, small disclosure affordances | Scannable summaries with depth on demand |
| Evidence | Supporting talks are separated from individual claims | Direct, inspectable claim-to-source links |
| Relationships | Approaches appear independent even when complementary | Explain how patterns fit together and when they differ |
| Perspectives | Role selector is visible but substantive differentiation is not evident | Prioritize different engineering concerns using shared evidence |
| Sidebar | Long prose competes with the main answer | Concise, actionable discovery prompts |
| Continuation | No follow-up input is visible in the mockup | Clear path to refine and extend research |
| Visual hierarchy | Many sections have similar visual weight | Distinguish conclusion, approaches, evidence, and exploration |

## 3. Design principles

1. **Insight-first, not talk-first.** Talks are evidence for technical knowledge.
2. **Scannable first, deep on demand.** Optimize for information density rather than text density.
3. **Evidence-backed, not just AI-generated.** Make claims verifiable and distinguish evidence from inference.
4. **Perspective-aware, not merely persona-labeled.** Change the substance and prioritization, not just tone.
5. **Exploration-driven, not answer-terminated.** Help users discover useful next questions and connections.

Do not redesign the product into a generic chatbot, a card-heavy dashboard, or a conventional conference search results page.

## 4. Proposed information architecture

Retain the two-column desktop layout, approximately 70% main content and 30% exploration sidebar. Treat these proportions as starting points, not rigid requirements.

```text
Header: Program Atlas                 Engineering perspective selector
Breadcrumb / research scope

Main content (~70%)                   Explore further (~30%)
----------------------------------    --------------------------------
Question                              Blind spots worth exploring
Supporting talk / program counts       Question + why it matters
Key takeaway + inline citations
                                      Related patterns
How teams approach it                 Concise cross-program connections
  Expandable approach rows
                                      A different perspective
How approaches fit together           Question from another engineering lens
  Optional, when useful

Supporting talks & evidence

Follow-up question input / scope controls
```

On narrow screens, use a single column. Keep the question, answer, approaches, and evidence accessible before secondary exploration. Ensure a persistent follow-up input, if used, does not obscure content or keyboard focus.

## 5. P0 — Core experience

### 5.1 Answer summary

Replace the long opening paragraph with a concise key takeaway, followed by the existing structured approaches. Avoid duplicating all approach descriptions in the summary.

Example:

> **Key takeaway** — Sandboxing is necessary but not sufficient. The programs describe complementary approaches to execution isolation, authorization, durable runtime state, and governance.

Display the active engineering perspective and grounded research scope near the question, e.g., `12 supporting talks · 4 programs`, only when those counts are available and accurate.

Reading targets:
- 5 seconds: understand the central conclusion.
- 30 seconds: identify the key approaches.
- 3–5 minutes: investigate implementation details, implications, and evidence.

Acceptance criteria:
- The central conclusion is visible before the approach list.
- The summary is concise and does not require expanding a section.
- Material source-derived claims have inspectable citations.
- The answer does not imply industry-wide consensus based solely on a few abstracts.

### 5.2 Structured, expandable approach rows

Keep the existing compact row-based design as the default. Avoid turning each row into a large decorative card.

Collapsed row anatomy:

```text
Externalized authorization and policy                  5 talks  ▾
Enforce identity and policy outside the execution sandbox.
Anthropic · Google Cloud · Broadcom · Klaviyo +1
```

Expanded content, when supported by the evidence:
- What the approach is and how it works.
- Why teams use it and what problem it addresses.
- Architectural or operational implications relevant to the selected perspective.
- Trade-offs, limitations, and failure modes, when documented.
- Supporting talks with direct citations and relevant source excerpts.

For the sandboxing example, use shorter headings:

| Approach | One-sentence takeaway |
|---|---|
| Isolated execution environments | Treat sandbox provisioning and lifecycle management as infrastructure. |
| Externalized authorization and policy | Separate identity and policy enforcement from execution isolation. |
| Durable agent runtimes | Manage state and recovery independently of sandbox lifecycle. |
| Governance and verification | Introduce auditability, evaluations, and per-agent controls. |

Interaction requirements:
- Make the row disclosure control obvious; use a chevron and a generous clickable area.
- Default to collapsed rows for quick scanning; allow multiple rows to remain open.
- Use concise complete sentences rather than clipping essential information with ellipses.
- Replace unexplained colored dots with source counts or labeled conference provenance.
- Keep source links independently actionable and avoid nested interactive controls.
- Support keyboard activation and expose expanded state with appropriate accessible semantics.

Acceptance criteria:
- All four example approaches can be understood without expansion.
- Expansion reveals substantive detail rather than repeating the summary.
- Missing trade-off evidence is acknowledged, not invented.
- Counts distinguish unique supporting talks from overlapping approach memberships.

### 5.3 Evidence and citation UX

Make evidence a first-class component of the answer. Add inline citations adjacent to claims, not just a bibliography at the bottom.

Citation preview should provide, where available:
- Talk title, speaker, organization, and conference.
- Source type (abstract, transcript, slides, or other actual source).
- Relevant excerpt or clearly labeled paraphrase.
- Why the source supports the claim.
- Link to the original source or talk detail.

Support mouse hover as an enhancement, but provide click, touch, and keyboard access. Preserve the user's reading position when opening and closing a preview.

Distinguish these evidence categories where meaningful:

| Category | Meaning |
|---|---|
| Speaker observation | Claim attributable to a specific source |
| Cross-talk pattern | Synthesis supported by multiple talks |
| Atlas insight | AI-generated inference or connection |

Avoid attaching a citation to a claim that the source does not support. If only abstracts are available, explicitly communicate that limitation. Do not describe an abstract as a verified production case study unless its content supports that characterization.

Rename `Talks this is built from` to `Supporting talks & evidence`. Preserve the complete source list, with useful provenance and relevance explanations. Link inline citations to the corresponding source entries using stable identifiers.

Acceptance criteria:
- A user can inspect the evidence for a specific claim without manually searching the talk list.
- Citations resolve to actual source records; no fabricated source titles, excerpts, URLs, or counts.
- Evidence and AI inference are distinguishable.
- Missing or unresolved sources have an honest fallback state.

### 5.4 Follow-up research

Provide a clear way to continue research from the current answer. First inspect existing navigation and query components; reuse them where possible.

Example suggested questions:
- Compare Figma's and Google's sandboxing approaches.
- What are the trade-offs of these approaches?
- Which talks cover implementation details?

Provide a free-form `Ask a follow-up question…` input and make the active research scope visible. Support scope refinement by program, track, or selected talks only if the underlying retrieval system supports it.

Acceptance criteria:
- Suggested questions initiate a real research action or populate the input for submission.
- Follow-ups retain relevant question context, selected perspective, and research scope.
- Users can distinguish loading, empty, error, and completed states.
- Do not expose nonfunctional controls as if they were implemented.

## 6. P1 — Differentiated experience

### 6.1 Engineering perspectives

Retain the selector but consider labeling the concept `Engineering perspective` or `Engineering lens`. A user should be able to explore another perspective without changing their identity. Consider whether `Staff engineer` adequately represents senior engineers; validate naming rather than assuming a taxonomy.

| Lens | Prioritize | Example follow-up |
|---|---|---|
| Senior/staff engineer | Implementation, latency, lifecycle, failure handling | How do teams minimize sandbox startup latency? |
| Architect | Trust boundaries, system composition, design trade-offs | Which capabilities belong outside the sandbox? |
| Director | Ownership, investment, risk, rollout, governance | Should sandboxing be a shared platform capability? |

Switching perspectives should update the synthesis, ordering or emphasis of approaches, implications, recommended talks, and follow-up questions as appropriate. Preserve the original question and source provenance. Do not manufacture new facts to differentiate perspectives.

Acceptance criteria: switching lenses produces substantively different priorities, not merely rewritten prose; the active lens is obvious; source citations remain accurate.

### 6.2 Exploration sidebar

Preserve the three distinctive discovery concepts, but make the content shorter and more actionable.

| Existing label | Proposed label |
|---|---|
| You might not have asked | Blind spots worth exploring |
| Same problem, elsewhere | Related patterns |
| From another seat | A different perspective |

Example content:

**Blind spots worth exploring**

*What happens when an agent abuses legitimate permissions?*

Isolation does not necessarily prevent misuse within an authorized environment. Show relevant supporting signals and a clear exploration action.

**Related patterns**
- Centralizing agent execution through gateways — Zoox, QCon London.
- Separating autonomous reads from human-approved writes — LangChain, QCon New York.

**A different perspective**

*Should sandboxing become a shared platform capability?* — Engineering leadership lens.

Each item should contain a concise question or pattern title, a short explanation of relevance, source provenance where applicable, and a clear action. Prefer one strong blind spot over a long list of generic questions. Treat blind-spot questions as hypotheses to investigate, not established findings.

Acceptance criteria: users can understand the proposed exploration without reading a long paragraph; every actionable item has a working destination; related patterns explain the transferable connection rather than merely listing similar talks.

### 6.3 Context-dependent synthesis formats

Do not force every answer into the same presentation or make diagrams mandatory.

| Question / finding type | Preferred representation |
|---|---|
| General technical exploration | Compact expandable rows (default) |
| Competing alternatives | Comparison table with consistent criteria |
| Complementary system capabilities | Relationship explanation or conceptual architecture diagram |
| Adoption journey | Stages or maturity model, if supported |
| Challenges and lessons | Categorized findings |
| Emerging themes | Theme clusters |

For the sandboxing example, explicitly explain that the four approaches are complementary capabilities, not necessarily mutually exclusive choices. A conceptual model could show an agent runtime, authorization/policy enforcement, isolated execution, and cross-cutting governance. Label it as Atlas synthesis, not a speaker's actual architecture; do not imply a universal deployment topology.

The mockup's A (rows), B (comparison table), and C (while it thinks) options should be treated as different presentation needs, not mutually exclusive product directions. A is the default, B is appropriate for genuine comparisons, and C is a loading/research state. Show meaningful retrieval progress only when available; never fabricate research activity or expose private reasoning.

### 6.4 Typography, color, and layout

Preserve the editorial visual identity. Suggested starting tokens (adapt to existing design system):

| Element | Suggested style |
|---|---|
| Main question | Serif, 30–34px desktop |
| Section headings | Sans-serif, 18–20px, medium/semibold |
| Approach headings | Sans-serif, 16–17px, semibold |
| Body text | Sans-serif, 15–16px, line-height 1.5–1.65 |
| Metadata | Sans-serif, 12–13px, sufficient contrast |

- Reserve serif for the main question and optionally the executive synthesis.
- Use sans-serif for technical detail and sidebar text.
- Reduce excessive uppercase and letter spacing in headings.
- Increase whitespace between major sections; retain compact rows and hairline separators.
- Use a consistent accent color for links and interactive elements; reserve conference colors for provenance, always paired with text.
- Constrain long reading lines where practical (roughly 65–85 characters for prose).
- Avoid excessive cards, shadows, gradients, and decorative icons.
- Reuse existing theme tokens; verify light and dark modes rather than hardcoding light-mode colors.
- Target WCAG 2.2 AA contrast and keyboard accessibility, including visible focus, semantic headings, accessible disclosures, and adequate target sizes.

Acceptance criteria: the question, conclusion, approach titles, metadata, and exploration prompts have distinct hierarchy; layout reflows without horizontal overflow at narrow widths; interactive elements are recognizable without relying on color alone.

## 7. P2 — Future enhancements (not required for initial implementation)

- Save and share research findings.
- Research history and cross-question knowledge connections.
- Personalized talk recommendations.
- Emerging themes across programs.

Do not expand the initial implementation into these features unless explicitly requested.

## 8. Implementation guidance for the coding agent

### Inspect before modifying

1. Locate the existing answer page, mock variants, design tokens, responsive styles, persona state, source data, and query/navigation flow.
2. Determine which features already exist but are not visible in the screenshot.
3. Identify whether changes require only frontend work or also retrieval, synthesis, citation, or API changes.
4. Propose a short implementation plan identifying affected components and dependencies before broad refactoring.

### Suggested component responsibilities

These names are conceptual; adapt to the existing framework and naming conventions.

| Component | Responsibility |
|---|---|
| AnswerHeader | Question, scope, perspective, source counts |
| AnswerSummary | Concise cited synthesis |
| ApproachList / ApproachRow | Compact summaries and accessible disclosure |
| Citation / SourcePreview | Claim-level evidence inspection |
| SupportingTalks | Deduplicated source list and provenance |
| ExplorationSidebar | Blind spots, related patterns, alternative perspectives |
| PerspectiveSelector | Lens selection and state coordination |
| FollowUpComposer | Contextual research continuation |
| SynthesisView | Optional appropriate table, diagram, or relationship explanation |

### Data and integration guardrails

Inspect existing schemas first. If extensions are needed, consider stable source IDs, claim-to-source mappings, approach summaries and optional detail fields, evidence type, perspective-specific implications, and exploration item destinations. These are suggested capabilities, not a mandated new schema.

- Reuse existing framework, components, data contracts, and design tokens where practical.
- Preserve existing routes, working interactions, and research functionality.
- Avoid unnecessary dependencies or framework migrations.
- Do not hardcode the sandboxing example into production logic.
- Do not fake citations, source counts, research progress, or persona differentiation.
- If backend support is missing, document the dependency and use an honest unavailable state; keep mock fixtures explicitly separate from production data.
- Keep the mock variant controls out of production UI if they are development-only controls; confirm their purpose first.

### Delivery sequence

1. P0: answer hierarchy, approach rows, citation UX, follow-up entry point.
2. P1: substantive perspectives, exploration sidebar, typography and responsive refinement, optional synthesis formats.
3. P2: defer unless requested.

Implement incrementally. For each change, report files changed, rationale, verification performed, and any remaining limitations. Priorities are product recommendations, not estimates of implementation effort.

## 9. Verification and usability validation

Run the project's existing lint, type checks, and tests. Add targeted tests for changed interactions where supported. Inspect the rendered page at desktop and narrow viewport sizes, in both themes if supported.

Functional checks:
- Approach expansion/collapse and keyboard operation.
- Citation resolution, source preview, and dismissal.
- Perspective switching with stable question and accurate evidence.
- Follow-up submission, context retention, and error/loading handling.
- Sidebar navigation and research scope behavior.
- Missing data, long titles, overlapping sources, and empty results.
- No regressions in existing navigation or research workflows.

Suggested usability metrics:

| Metric | What to evaluate |
|---|---|
| Time to first insight | How quickly the main conclusion is understood |
| Synthesis comprehension | Whether users understand the patterns and their relationships |
| Evidence discoverability | Ability to verify a specific claim |
| Follow-up engagement | Whether useful further exploration is easy |
| Cross-program discovery | Discovery of relevant talks otherwise missed |
| Perceived technical depth | Whether the answer is substantive enough for practitioners |
| Perspective relevance | Whether lenses offer meaningfully different value |

Conduct formative sessions with approximately 3–5 participants per audience segment using real engineering questions. Example tasks: explain the core conclusion, identify the evidence for a claim, distinguish complementary approaches, switch to a leadership perspective, and pursue a blind spot. The reading-time targets above are design hypotheses, not measured results.

## 10. Definition of done for the initial redesign

- The answer is understandable at a glance and supports deeper reading.
- Approach rows are concise, expandable, and evidence-backed.
- Users can inspect source provenance at the point of need.
- A clear research continuation path exists.
- The existing editorial identity and functioning features are preserved.
- Implemented interactions are accessible and responsive.
- Any unsupported backend-dependent functionality is explicitly documented.

The desired outcome is not a prettier conference page. It is a more effective technical research experience that helps engineering practitioners discover, understand, verify, and apply knowledge from conference programs.
