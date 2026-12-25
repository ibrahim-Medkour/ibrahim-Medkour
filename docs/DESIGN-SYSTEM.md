# Orbit — visual identity and engineering standards

## Three concepts considered
1. Editorial typography, monochrome and minimal.
2. Retro software terminal interface.
3. Abstract spatial software dashboard with orbital visual language.

**Selected: Orbit.** It combines an abstract 3D-inspired animated logo with original component-based information panels. It avoids generic typing animations, pixel-art towns and overused terminal styling.

## Tokens
- Midnight: `#0D1230`.
- Ice white: `#EEF4FF`.
- Secondary type: `#A1AFCE`.
- Cyan: `#55E8F4`.
- Lavender: `#B49AFF`.
- Lime: `#C2FF88`.
- Peach: `#FFB681`.

## Components
- Full-width hero SVG.
- About/focus panel SVG.
- Technical ecosystem panel SVG.
- Four linked project visualizations (genuine linked repositories).
- Learning journey roadmap SVG.
- Verified repository stats SVG; verified contribution data SVG.
- Closing contact panel.

All visual components are locally stored SVGs rendered using GitHub-supported README images. Only the hero's orbital marker animates. The text and essential metadata remain legible when animation is unavailable.

## Data integrity
Analytics are fetched from GitHub APIs, generated as self-contained SVG files, and committed by a scheduled GitHub Action. An API failure must abort before replacing existing analytics. GraphQL provides full contribution data where permitted, falling back to *recent public PushEvent* data accurately labeled as such.

Repository language counts reflect **primary repository languages**, not byte-level language use. Stars and followers reflect live GitHub metadata only after the first successful workflow run.

## Accessibility
Accessible alternative text on every image, high-contrast typography and meaningful external links outside SVG. GitHub README strips JavaScript and most CSS, so no unsupported interactivity is attempted.
