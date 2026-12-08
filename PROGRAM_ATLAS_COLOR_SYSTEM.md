# Program Atlas — Color System and Visual Design Direction

## 1. Objective

Design a modern technical research journal combined with an AI-powered knowledge discovery experience. The interface should feel warm, understated, intellectually engaging, and evidence-driven.

Target audience: senior software engineers, staff engineers, architects, and engineering directors. Prioritize technical credibility, readability, and exploration over decorative AI aesthetics.

This specification complements `PROGRAM_ATLAS_UX_REVIEW.md`. Preserve the existing editorial identity, serif headings, restrained dividers, and information architecture. Do not turn the application into a generic chatbot or a Perplexity clone.

## 2. Candidate palettes

| Palette | Canvas | Surface | Primary text | Secondary text | Accent | Border |
|---|---|---|---|---|---|---|
| Editorial Teal | `#F7F6F2` | `#FFFFFF` | `#202725` | `#626B66` | `#087F8C` | `#DDDFD8` |
| Technical Slate | `#F5F7FA` | `#FFFFFF` | `#1E293B` | `#64748B` | `#2563EB` | `#DCE2EA` |
| Warm Graphite & Olive | `#F5F3ED` | `#FDFCF9` | `#292C26` | `#6B7063` | `#527044` | `#DCDDD3` |
| Ink & Indigo | `#F8F8FC` | `#FFFFFF` | `#23243A` | `#686B80` | `#5145B5` | `#E0E1EB` |
| Monochrome & Amber | `#F7F6F3` | `#FFFFFF` | `#262626` | `#696969` | `#A65D16` | `#DDDAD4` |

- **Editorial Teal (recommended):** balances editorial warmth, technical credibility, and modern research interactions.
- **Technical Slate:** familiar engineering aesthetic; risks resembling a documentation portal.
- **Warm Graphite & Olive:** distinctive, understated technical journal aesthetic; strongest alternative.
- **Ink & Indigo:** contemporary and analytical; risks resembling generic AI products.
- **Monochrome & Amber:** restrained and confident; requires careful separation of interaction and warning colors.

These are qualitative design judgments, not user-tested findings. Implement Editorial Teal first; do not build five production themes unless explicitly requested.

## 3. Recommended semantic tokens

| Token | Light | Dark | Purpose |
|---|---|---|---|
| `background` | `#F7F6F2` | `#191E1F` | Page canvas |
| `surface` | `#FFFFFF` | `#232A2B` | Header, input, raised surfaces |
| `text-primary` | `#202725` | `#E8EDEA` | Headings and content |
| `text-secondary` | `#626B66` | `#A4B0AD` | Metadata and secondary copy |
| `accent` | `#087F8C` | `#65C8C4` | Links and interactive elements |
| `accent-subtle` | `#E5F1F0` | `#203B3C` | Selected and subtle interaction states |
| `border` | `#DDDFD8` | `#353F40` | Decorative dividers |
| `warning` | `#A65D16` | `#E5B36C` | Caveats and evidence limitations |
| `error` | `#B42318` | `#FF9B91` | Errors and destructive actions |
| `on-accent` | `#FFFFFF` | `#191E1F` | Text on filled accent buttons |

The dark warning/error and on-accent tokens are proposed implementation additions. All tokens are starting values subject to accessibility validation. In particular, the light teal may need darkening for small text on tinted surfaces or filled buttons.

### Example CSS mapping

Adapt naming and theme selectors to the existing codebase rather than introducing a parallel theming system.

```css
:root {
  color-scheme: light;
  --color-background: #F7F6F2;
  --color-surface: #FFFFFF;
  --color-text-primary: #202725;
  --color-text-secondary: #626B66;
  --color-accent: #087F8C;
  --color-accent-subtle: #E5F1F0;
  --color-border: #DDDFD8;
  --color-warning: #A65D16;
  --color-error: #B42318;
  --color-on-accent: #FFFFFF;
}
[data-theme="dark"] {
  color-scheme: dark;
  --color-background: #191E1F;
  --color-surface: #232A2B;
  --color-text-primary: #E8EDEA;
  --color-text-secondary: #A4B0AD;
  --color-accent: #65C8C4;
  --color-accent-subtle: #203B3C;
  --color-border: #353F40;
  --color-warning: #E5B36C;
  --color-error: #FF9B91;
  --color-on-accent: #191E1F;
}
```

## 4. Color usage by component

| Component | Design direction |
|---|---|
| Page canvas | Warm neutral background; avoid pure white across the entire page. |
| Header | Neutral surface with a subtle divider. |
| Question heading | Primary text; preserve serif typography. |
| Key takeaway | Primary text and typographic hierarchy; no large colored callout. |
| Approach rows | Neutral background, primary titles, secondary descriptions, restrained dividers. Use subtle hover and visible focus states. |
| Citations | Accent-colored links or compact source markers; clear interactive affordance. |
| Engineering lens selector | Neutral unselected states; subtle accent tint for selection, with a non-color indicator. |
| Exploration sidebar | Neutral surface; accent for actionable questions and links, not entire panels. |
| Follow-up input | Surface background, clearly visible input boundary and focus state; accent submit action. |
| Source metadata | Secondary text; conference colors only for provenance. |
| Evidence limitations | Amber text/icon with explicit explanatory label; avoid treating every inference as a warning. |
| Error states | Red with explicit error message; reserve for genuine errors or destructive actions. |

Use charcoal for content, teal for interaction, muted gray for metadata, amber for meaningful caveats, and red for errors. Do not color-code personas.

## 5. Conference provenance colors

Retain the existing conference identification concept, using restrained labels rather than unexplained colored dots.

| Conference | Label | Light foreground | Light background |
|---|---|---|---|
| Boston | BOS | `#286C91` | `#E4EFF6` |
| San Francisco | SF | `#9B5918` | `#F8EDDE` |
| London | LDN | `#34734D` | `#E5F0E8` |
| New York | NYC | `#7353A1` | `#EEE8F6` |

Always accompany color with a readable text label. Conference color indicates provenance, not importance, relevance, or evidence quality. Use the same mapping throughout the application. Define and validate dark-mode foreground/background pairs rather than blindly reusing light-mode colors.

## 6. Visual balance and typography

Use the approximate **90–8–2 rule** as a visual guideline, not a strict pixel allocation:

- 90% neutral colors: canvas, surfaces, text, and dividers.
- 8% brand and interaction colors: links, citations, selection, and primary actions.
- 2% semantic and provenance colors: conference labels, warnings, and errors.

Preserve serif typography for main questions and optionally the opening synthesis. Use sans-serif for technical details, metadata, controls, and sidebar content. Let typography and spacing establish hierarchy rather than relying on colored containers.

Avoid purple-to-blue gradients, saturated conference badges, excessive shadows, decorative icons, large colored summary panels, and pure black dark mode. The product should feel like a reading and research environment, not a monitoring dashboard.

## 7. Theme behavior and accessibility

- Preserve existing Auto / Light / Dark controls and persistence behavior, if present.
- Auto should follow the operating system preference; explicit selection should override it.
- Use semantic tokens across components, not scattered hex literals.
- Define hover, active, selected, focus-visible, disabled, and error states consistently.
- Validate WCAG 2.2 AA: at least 4.5:1 for normal text and 3:1 for large text; at least 3:1 for required non-text control boundaries and state indicators against adjacent colors.
- Decorative hairline dividers need not meet the control-boundary contrast requirement; introduce a stronger control-border token where needed.
- Do not rely on color alone to indicate links, selection, provenance, warnings, or errors. Use underlines, text, icons, or other appropriate cues.
- Test citation popovers, expanded rows, selectors, inputs, and keyboard focus in both modes.
- Verify readable text and controls on tinted backgrounds, not only on the page canvas.

The palette has not been fully contrast-tested against the actual frontend. Adjust individual tokens as needed and document any deviations from the proposed values.

## 8. Implementation plan for the coding agent

### P0 — Establish the foundation

1. Inspect existing styling, theme infrastructure, and components. Identify hardcoded colors and existing semantic tokens.
2. Map Editorial Teal onto the current design system. Preserve existing layout and functionality.
3. Apply the palette to the header, canvas, headings, synthesis, approach rows, sidebar, citations, and follow-up controls.
4. Implement or refine light/dark token mappings and preserve theme selection behavior.
5. Validate contrast and keyboard interaction states. Fix failures before shipping.

### P1 — Refine semantic usage

1. Standardize conference provenance labels and dark-mode equivalents.
2. Refine selected, hover, focus, and warning treatments across components.
3. Review representative pages for consistency, visual hierarchy, and excessive color usage.
4. Compare before/after screenshots at desktop and mobile widths in both modes.

### Acceptance criteria

- The application retains its editorial identity and existing functionality.
- Color values are centralized in the existing theme/token system.
- Teal consistently identifies interactive elements; content remains predominantly neutral.
- Conference labels are recognizable without color alone.
- Light and dark themes have readable content and distinguishable interaction states.
- Relevant WCAG AA contrast checks pass and results are documented.
- No unnecessary framework changes, dependencies, or unrelated refactoring are introduced.

## 9. Handoff instructions

Before modifying code, review this document alongside `PROGRAM_ATLAS_UX_REVIEW.md`. Inspect the repository and propose a minimal implementation plan, identifying affected components, existing tokens to reuse, accessibility issues, and any conflicts with current design conventions. Obtain agreement on the plan before implementation.

The recommended direction is Editorial Teal. Alternative palettes are provided for design comparison, not as requirements to implement additional themes.
