---
name: Dark Factory bot website and builder pages
description: The default website every factory-built support bot starts from, plus the factory's own builder pages (style picker, report card, transcript viewer). A near-black premium page with a gradient wordmark and a white-tinted glass chat card. This is the default; builders may redesign the whole site, and the required chat elements always stay visible.
status: final
created: 2026-12-03
updated: 2026-12-03
sources:
  - imports/nova-reference-screenshot.webp
  - imports/nova-reference-animation.mp4
  - ../../architecture/stage-ship-2026-12-03/ARCHITECTURE-SPINE.md
  - ../../prds/prd-dark-factory-chatbot-2026-11-29/prd.md
colors:
  # Default values. Builders may change any of them, or redesign the site entirely (Ship spine SH-1).
  page-bg: '#09090A'
  dot-grid: '#FFFFFF0F'
  top-light: '#FFFFFF1A'
  glass: '#FFFFFF09'
  glass-strong: '#FFFFFF0F'
  hairline: '#FFFFFF14'
  hairline-strong: '#FFFFFF24'
  text: '#F4F4F5'
  text-secondary: '#C9C9CE'
  text-muted: '#8B8B93'
  text-faint: '#5F5F66'
  wordmark-top: '#FFFFFF'
  wordmark-mid: '#E9E9EC'
  wordmark-bottom: '#8D8D94'
  orb-highlight: '#FFFFFF'
  orb-light: '#EEF0F4'
  orb-mid: '#BFC2C9'
  orb-shade: '#6E7179'
  orb-edge: '#3B3D43'
  accent-glow: '#FFFFFF'
  status-waking: '#F5B94A'
  status-ready: '#9EE6B8'
  send-armed: '#F4F4F5'
  send-idle: '#FFFFFF2E'
  on-light: '#0B0B0C'
  # Builder pages only (factory-branded, never changed by the builder's website redesign).
  result-pass: '#9EE6B8'
  result-fail: '#F28B82'
  print-bg: '#FFFFFF'
  print-text: '#111113'
  print-muted: '#55555C'
typography:
  wordmark:
    fontFamily: '-apple-system, "SF Pro Display", Inter, "Helvetica Neue", Arial, sans-serif'
    fontSize: 'clamp(56px, 10vw, 168px), auto-fit to its column'
    fontWeight: '900'
    lineHeight: '0.9'
    letterSpacing: -0.04em
  description:
    fontFamily: '-apple-system, "SF Pro Text", Inter, "Segoe UI", system-ui, sans-serif'
    fontSize: 'clamp(16px, 1.35vw, 19px)'
    fontWeight: '400'
    lineHeight: '1.75'
  answer:
    fontFamily: '{typography.description.fontFamily}'
    fontSize: 17px
    fontWeight: '400'
    lineHeight: '1.65'
  body:
    fontFamily: '{typography.description.fontFamily}'
    fontSize: 15px
    fontWeight: '400'
    lineHeight: '1.6'
  label:
    fontFamily: '{typography.description.fontFamily}'
    fontSize: 13px
    fontWeight: '400'
    lineHeight: '1.4'
  caption:
    fontFamily: '{typography.description.fontFamily}'
    fontSize: 12px
    fontWeight: '400'
    lineHeight: '1.4'
    letterSpacing: 0.06em
  tile-value:
    fontFamily: '{typography.description.fontFamily}'
    fontSize: 18px
    fontWeight: '600'
    letterSpacing: -0.01em
rounded:
  card: 28px
  input: 22px
  bubble: 18px
  tile: 16px
  full: 9999px
spacing:
  page-gutter: 28px
  page-gap: 48px
  card-pad: 22px
  stack-sm: 8px
  stack-md: 16px
  stack-lg: 36px
  dot-grid-step: 22px
components:
  page:
    background: '{colors.page-bg}'
    pattern: 'dots {colors.dot-grid} every {spacing.dot-grid-step}'
    light: 'radial {colors.top-light} from the top center'
  wordmark:
    typography: '{typography.wordmark}'
    fill: 'vertical gradient {colors.wordmark-top} → {colors.wordmark-mid} → {colors.wordmark-bottom}'
  description:
    typography: '{typography.description}'
    color: '{colors.text-secondary}'
  outline-button:
    border: '1px {colors.hairline-strong}'
    background: '{colors.glass}'
    color: '{colors.text}'
    radius: '{rounded.full}'
  chat-card:
    background: 'vertical gradient {colors.glass-strong} → {colors.glass}'
    border: '1px {colors.hairline}'
    radius: '{rounded.card}'
    blur: 18px
    shadow: '0 40px 120px -40px black, inset 0 1px 0 {colors.hairline}'
  pill:
    border: '1px {colors.hairline-strong}'
    radius: '{rounded.full}'
    typography: '{typography.label}'
    color: '{colors.text-secondary}'
  status-pill-waking:
    dot: '{colors.status-waking}'
  status-pill-ready:
    dot: '{colors.status-ready}'
  demo-pill:
    background: '{colors.glass-strong}'
    color: '{colors.text}'
  user-bubble:
    background: '{colors.glass-strong}'
    border: '1px {colors.hairline}'
    radius: '{rounded.bubble}'
  orb:
    size: 92px
    fill: 'radial {colors.orb-highlight} → {colors.orb-light} → {colors.orb-mid} → {colors.orb-shade} → {colors.orb-edge}'
    glow: '{colors.accent-glow}'
  mini-orb:
    size: 24px
  orbit-tool:
    size: 34px
    fill: 'radial {colors.orb-light} → {colors.orb-mid}'
    icon: '{colors.on-light}'
  dot-matrix-digit:
    grid: '5 × 7 dots'
    lit: '{colors.text}'
    unlit: '{colors.glass-strong}'
  order-tile:
    background: '{colors.glass}'
    border: '1px {colors.hairline}'
    radius: '{rounded.tile}'
    value: '{typography.tile-value}'
  source-row:
    divider: '1px {colors.hairline}'
    color: '{colors.text-secondary}'
    index: '{colors.text-muted}'
  input-bar:
    background: '#00000059'
    border: '1px {colors.hairline}'
    radius: '{rounded.input}'
    placeholder: '{colors.text-muted}'
  send-button:
    size: 44px
    armed: '{colors.send-armed}'
    idle: '{colors.send-idle}'
    icon: '{colors.on-light}'
  suggestion-chip:
    border: '1px {colors.hairline-strong}'
    radius: '{rounded.full}'
    color: '{colors.text-secondary}'
  recorded-notice:
    typography: '{typography.caption}'
    color: '{colors.text-muted}'
  builder-page:
    background: '{colors.page-bg}'
    max-width: 880px
    print: 'background {colors.print-bg}, text {colors.print-text}, secondary {colors.print-muted}, no glass or blur'
  verdict-card:
    background: 'vertical gradient {colors.glass-strong} → {colors.glass}'
    border: '1px {colors.hairline}'
    radius: '{rounded.card}'
  result-mark:
    pass: '{colors.result-pass}'
    fail: '{colors.result-fail}'
    rule: 'always paired with the words Passed or Below pass mark'
  data-table:
    header: '{typography.caption} in {colors.text-muted}'
    row-divider: '1px {colors.hairline}'
    cell: '{typography.body}'
  stage-row:
    divider: '1px {colors.hairline}'
    index: '{colors.text-muted}'
  key-field:
    background: '#00000059'
    border: '1px {colors.hairline-strong}'
    radius: '{rounded.input}'
  outcome-tag:
    border: '1px {colors.hairline-strong}'
    radius: '{rounded.full}'
    typography: '{typography.label}'
  redaction-mark:
    background: '{colors.glass-strong}'
    color: '{colors.text-secondary}'
    radius: 6px
---

## Brand & Style

The bot website is a quiet, premium stage for one thing: a conversation that answers from the business's own pages. The whole page is near-black, lit softly from above, with a faint dot grid like a dark workbench. Two elements carry the identity: a huge white-to-gray gradient **wordmark** of the business name, and a **glass chat card** that looks like frosted dark glass with a hairline edge.

There is one moment of spectacle: the **pearl orb** that appears when the bot is thinking, with tool icons orbiting it. Everything else stays restrained, so the orb reads as the bot's "mind at work".

The visual reference is the user's earlier Nova support demo (`imports/nova-reference-screenshot.webp`, `imports/nova-reference-animation.mp4`). This spine wins on any conflict with those references.

The default page is dark. Builders have full design freedom: they may restyle or rebuild the whole page, including a light theme, as long as the required chat elements stay visible and readable (Ship spine SH-1).

## Colors

The palette is monochrome on purpose, so the orb's white glow is the only bright thing on the page.

- **{colors.page-bg}** is the page. **{colors.dot-grid}** draws the dots, and **{colors.top-light}** is the soft light from the top center.
- **{colors.glass}**, **{colors.glass-strong}**, **{colors.hairline}** and **{colors.hairline-strong}** are translucent white layers. Glass surfaces, pills and borders are white at low opacity, never gray fills, so they pick up the light behind them.
- **{colors.text}** is for answers and headings, and **{colors.text-secondary}** for descriptions and source titles.
- **{colors.text-muted}** is the lowest contrast allowed for any text a customer must read. That includes the recorded notice, placeholders and timestamps, at 4.5:1 or better on {colors.page-bg}.
- **{colors.text-faint}** is decorative only, such as dividers and inactive dots. It is never used for text, including source index numbers, which use {colors.text-muted}.
- **{colors.status-waking}** (amber) and **{colors.status-ready}** (green) are only for the status dot in the header pill. They are never used for text.
- **The orb colors** ({colors.orb-highlight} through {colors.orb-edge}) make a lit pearl, with the highlight at the upper left.

**Builder pages** (style picker, report card, transcript viewer) use the same default tokens and are never restyled by the builder. Two colors exist only there: **{colors.result-pass}** and **{colors.result-fail}**, for the pass and fail marks, always beside the words. The report card's print version swaps to **{colors.print-bg}**, **{colors.print-text}** and **{colors.print-muted}**.

**Builder changes:** builders may change any color, including to a light palette. Whatever the palette, every text color must reach 4.5:1 and the status dots 3:1 against their background; the release check in SH-1 rejects a design that doesn't.

## Typography

One system sans family throughout, the platform UI face, which is SF on Apple devices.

- **Wordmark:** {typography.wordmark}, set in the heaviest weight with tight tracking. It always fits on one line in its column, scaling down for long business names, and never wraps or crops.
- **Description:** {typography.description}, in a generous line height for a calm read.
- **Answers:** {typography.answer}, slightly larger than the interface text, because the answer is the product.
- **Interface:** {typography.body} for the greeting and input, {typography.label} for pills and chips, and {typography.caption} for the "Sources" heading and fine print.
- **Numbers:** counters use the dot-matrix digit (see Components), never a typeface. Order-tile values use {typography.tile-value}.

Builders may change fonts and sizes freely. Every font is self-hosted.

## Layout & Spacing

- **Desktop** (above 980px): two columns. The **hero** (wordmark, description, button, fine print) is on the left, and the **chat card** is on the right, filling most of the viewport height (up to 760px). Gutter {spacing.page-gutter}, column gap {spacing.page-gap}.
- **Phone and tablet** (980px and below): one column, hero above the chat card. The wordmark auto-fits the width, and the page never scrolls sideways.
- **Inside the card:**
  - padding {spacing.card-pad}
  - the header row at the top
  - the conversation area filling the middle
  - suggestion chips, the input bar and the recorded notice pinned at the bottom
- **Builder pages:** one column, at most 880px wide, on the same dark page with its dot grid and top light. The transcript viewer is two panes above 980px (the chat list at 340px on the left, the open chat on the right) and stacked below.
- **Starting layouts** the agent offers: `split` (the default, as above), `chat-first` (the chat card centered, with a smaller wordmark above it) and `hero-top` (hero above the card at every width). Builders may also describe any other layout.

## Elevation & Depth

Depth comes from light, not stacked shadows:
- the top light on the page
- the chat card's soft drop shadow and inner top highlight
- the orb's glow

Only the chat card and the orb cast light or shadow. Pills, tiles and bubbles are flat translucent layers. In the orbit, depth is shown by scale and brightness: icons in front are larger and brighter. **Icons passing behind the orb are hidden by it**, fading out as they slide under the sphere and back in as they clear its edge.

## Shapes

- Large, soft corners: the card {rounded.card}, input {rounded.input}, user bubble {rounded.bubble} and order tiles {rounded.tile}.
- Every pill, chip, button and the send button is fully round ({rounded.full}).
- Source rows have no corners: they are divided by hairlines.
- The orb and the orbiting tools are perfect circles.

## Components

| Component | Anatomy and look |
|---|---|
| Wordmark | Business name in {typography.wordmark}, with a vertical gradient fill. Replaced by the builder's logo when one is supplied, at the same visual height. |
| Outline button | Label "How this bot was tested". A hairline border, glass fill and full-round shape. |
| Fine print | {typography.label} in {colors.text-muted}. States that the bot is a demo built by the Dark Factory, that conversations are recorded, and what data it uses: made-up test data, or for Demo 1 the company's public pages, with the "Unofficial build, not affiliated with Second Brain Labs" label (FR-50). |
| Chat card | Frosted glass with a hairline border, {rounded.card} corners and an 18px backdrop blur. |
| Header row | Left: "New chat" with a chevron, or the verified customer's name once verified. Right: the **Demo** pill, then the **status pill** (amber dot "Waking up · Ns", then green dot "Ready"). |
| Bot greeting | Mini-orb avatar, then the bot's name in {colors.text-muted}, then one greeting paragraph in {typography.answer}. |
| User bubble | The customer's question in a glass bubble aligned to the top right. |
| Pearl orb | A 92px lit sphere with a white glow that breathes slowly while thinking. Drawn above the orbiting tools. |
| Orbit tools | Four 34px light-gray discs with dark line icons: help page, website, FAQ, orders. They travel an ellipse around the orb with a faint ring. |
| Dot-matrix counter | Two 5×7 dot digits, with lit dots glowing softly, plus a small two-line label such as "pages searched". Top left of the conversation area. |
| Status line | One line centered under the orb, with a light sweep (shimmer) moving across gray text. |
| Thought line | A small mini-orb plus "Thought for Ns · N sources" ("1 source" when there is one) in {typography.caption}, above the answer. |
| Answer text | {typography.answer} in {colors.text}. |
| Order tiles | Three equal tiles in a row (value plus a small caption). Used only for structured order data. |
| Sources list | A "SOURCES" caption, then hairline-divided rows: index number, "Page › Section" link, and a type tag such as "Help page" or "Order lookup". |
| Hand-off button | An outline pill such as "Talk to the team". |
| Suggestion chips | Outline pills above the input showing example questions. |
| Input bar | A dark translucent bar with the placeholder "Ask anything...", a focus glow ring, and the round send button (white when it can send, dim when it can't). |
| Recorded notice | Under the input, centered: "Conversations are recorded · Demo on test data". |

### Builder pages

| Component | Anatomy and look |
|---|---|
| Page header | "Dark Factory" in {typography.label} and {colors.text-muted}, then the page name and the bot's name as the `<h1>` in {typography.answer} weight 600, and the Demo pill. No gradient wordmark: that belongs to the bot. |
| Verdict card | A glass card like the chat card. A large ✓ or ✗ mark in its result color, the verdict sentence in 24px weight 600, then three headline numbers as plain figures in {typography.tile-value} with captions, then the bot link and the total cost. |
| Data table | Hairline-divided rows, caption-style headers, right-aligned numbers. The result column shows the mark plus "Passed" or "Below pass mark". |
| Stage timeline | Eleven hairline-divided rows: step number, step name, a one-line result, attempts ("2 attempts"), and the short commit ID in a monospace face. Failed attempts are listed under their step in {colors.text-secondary}. |
| Technical details | Collapsed by default under a "Technical details" row with a chevron. Hashes in a monospace face, wrapping, never cut off. |
| Facts footer | {typography.caption} in {colors.text-muted}: "Facts hash … · matches README". |
| Style picker tiles | Three glass tiles side by side (stacked on phones), each a small live render of a starting layout with the bot's real name, plus a fourth tile, "Describe your own". |
| Key field | A dark translucent field with a visible label, "Viewer key", a show/hide toggle, and an outline **Open transcripts** button. |
| Chat list row | Date and time in {colors.text-muted}, the first question on one line, an outcome tag, and "deleted in N days". The open row has a {colors.glass-strong} background. |
| Outcome tag | An outline pill: Answered, I don't know, Passed to your team, Limit reached, Error. "Passed to your team" adds a small {colors.status-waking} dot, always with its words. |
| Redaction mark | A small glass chip with the words, such as "[phone removed]". |

Working references: [`mockups/motion-prototype.html`](mockups/motion-prototype.html) (bot website), [`mockups/builder-report-card.html`](mockups/builder-report-card.html) and [`mockups/builder-transcript-viewer.html`](mockups/builder-transcript-viewer.html) (builder pages). This spine wins on conflict.

## Do's and Don'ts

| Do | Don't |
|---|---|
| In the default design, keep the page near-black and the palette monochrome | Mix brand colors into the default design without a redesign |
| Let the orb be the only bright, moving focal point | Animate the hero, chips or tiles continuously |
| Keep the Demo pill, sources, recorded notice and status pill visible in every design | Hide, shrink below readable size or recolor any of them to near-invisible |
| Show tiles only for structured order data | Turn numbers from the answer text into tiles |
| Use {colors.text-muted} or brighter for any text a customer must read | Use {colors.text-faint} for notices or placeholders |
| Hide orbit icons while they pass behind the orb | Let icons show through the sphere |
| Self-host every font and asset | Load fonts, scripts or images from other sites |
| Show pass and fail as a mark plus words on builder pages | Use red and green alone to say pass or fail |
| Keep builder pages in the factory's own look | Let the builder's website redesign restyle the report card or viewer |
