# Kojima theme source tokens

## What the theme is

Kojima is an Astro 5 / Tailwind 4 / shadcn-ui template for corporate intelligence and geopolitical-risk products. Its README describes the visual system as: "The visual system adapts Kojima's micro-graphic language: warm charcoal, ivory, safety orange, instrument plates, fine rules, and monospaced metadata." (README line 3; the apostrophe is restored here because the file stores it as an undecodable byte.)

The theme is opt-in via `<html data-theme="kojima">`, with the `.dark` class toggled by the page shell. Dark is the default mode (README line 47). Ivory is the light palette; charcoal is the dark palette.

- Repository: https://github.com/areimel/kojima-astro-template
- Live demo: https://kojima-astro-template.netlify.app/

Source files read: `src/styles/kojima.css` (main), `src/styles/global.css`, `src/styles/kojima-home.css`, `README.md`, `docs/animations.md`, `src/components/kojima/instrument-graphic.tsx`.

## Palette

Line numbers refer to `src/styles/kojima.css`. The first number in the Token column is the line in the ivory block (`html[data-theme="kojima"]`, lines 3-53); the second is the line in the charcoal block (`html[data-theme="kojima"].dark`, lines 55-75). A dash means the charcoal block does not redefine the token.

Where the charcoal block does not redefine a token, it inherits the ivory declaration. Where that declaration is `var(--x)`, the value is resolved against charcoal, so the resolved value is shown in parentheses.

| Token (ivory / charcoal line) | Ivory (light) value | Charcoal (dark) value | Role |
| --- | --- | --- | --- |
| `--background` (5 / 57) | `#efebe0` | `#141310` | Page background |
| `--foreground` (6 / 58) | `#141310` | `#efebe0` | Primary text |
| `--card` (7 / 59) | `#f8f5ed` | `#1c1b17` | Card and panel surface |
| `--card-foreground` (8 / -) | `var(--foreground)` | `var(--foreground)` (resolves to `#efebe0`) | Text on cards |
| `--popover` (9 / 60) | `#f8f5ed` | `#1c1b17` | Popover and overlay surface |
| `--popover-foreground` (10 / -) | `var(--foreground)` | `var(--foreground)` (resolves to `#efebe0`) | Text in popovers |
| `--primary` (11 / -) | `#ff4d00` | `#ff4d00` (unchanged) | Decorative safety orange: buttons, selection, active tab underline, kicker square |
| `--primary-foreground` (12 / -) | `#141310` | `#141310` (unchanged) | Text on primary |
| `--secondary` (13 / 61) | `#e1dccf` | `#292720` | Secondary surface |
| `--secondary-foreground` (14 / -) | `var(--foreground)` | `var(--foreground)` (resolves to `#efebe0`) | Text on secondary |
| `--muted` (15 / 62) | `#e1dccf` | `#292720` | Muted surface |
| `--muted-foreground` (16 / 63) | `#625e53` | `#aaa596` | Secondary text, technical labels, kicker text, placeholders |
| `--accent` (17 / 64) | `#dad4c5` | `#363229` | Hover and accent surface |
| `--accent-foreground` (18 / -) | `var(--foreground)` | `var(--foreground)` (resolves to `#efebe0`) | Text on accent |
| `--destructive` (19 / 65) | `#ad2921` | `#b52d24` | Error and destructive buttons |
| `--destructive-foreground` (20 / -) | `#ffffff` | `#ffffff` (unchanged) | Text on destructive |
| `--border` (21 / 66) | `#c4beaf` | `#3f3b31` | Hairline rules, card borders, tab-list underline, separators |
| `--input` (22 / 67) | `#817b6c` | `#827b6b` | Input, textarea and select borders |
| `--ring` (23 / 68) | `#b83200` | `#ff4d00` | Focus-visible outline |
| `--chart-1` (24 / 69) | `#b83200` | `#ff4d00` | Chart series 1 |
| `--chart-2` (25 / 70) | `#52664b` | `#a4b58a` | Chart series 2 |
| `--chart-3` (26 / 71) | `#3e6674` | `#8eafb9` | Chart series 3 |
| `--chart-4` (27 / 72) | `#806222` | `#d8b971` | Chart series 4 |
| `--chart-5` (28 / 73) | `#775870` | `#c3a0b7` | Chart series 5 |
| `--sidebar` (29 / -) | `var(--card)` | `var(--card)` (resolves to `#1c1b17`) | Sidebar surface |
| `--sidebar-foreground` (30 / -) | `var(--foreground)` | `var(--foreground)` (resolves to `#efebe0`) | Sidebar text |
| `--sidebar-primary` (31 / -) | `var(--primary)` | `var(--primary)` (resolves to `#ff4d00`) | Sidebar active item |
| `--sidebar-primary-foreground` (32 / -) | `var(--primary-foreground)` | `var(--primary-foreground)` (resolves to `#141310`) | Text on sidebar active item |
| `--sidebar-accent` (33 / -) | `var(--accent)` | `var(--accent)` (resolves to `#363229`) | Sidebar hover surface |
| `--sidebar-accent-foreground` (34 / -) | `var(--foreground)` | `var(--foreground)` (resolves to `#efebe0`) | Sidebar hover text |
| `--sidebar-border` (35 / -) | `var(--border)` | `var(--border)` (resolves to `#3f3b31`) | Sidebar borders |
| `--sidebar-ring` (36 / -) | `var(--ring)` | `var(--ring)` (resolves to `#ff4d00`) | Sidebar focus ring |
| `--kojima-orange` (37 / -) | `#ff4d00` | `#ff4d00` (unchanged) | Raw brand orange; kicker square fill |
| `--kojima-accent-ink` (38 / 74) | `#b83200` | `#ff4d00` | Orange text that is readable on the page (links, active labels, `.text-primary`) |
| `--radius` (39 / -) | `0px` | `0px` (unchanged) | Corner radius; zero across the skin |
| `--shadow-2xs` (40 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow-xs` (41 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow-sm` (42 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow` (43 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow-md` (44 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow-lg` (45 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow-xl` (46 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--shadow-2xl` (47 / -) | `0 0 #0000` | `0 0 #0000` (unchanged) | Shadow token, neutralised |
| `--font-sans` (48 / -) | `"DM Sans", ui-sans-serif, system-ui, sans-serif` | same | Sans stack |
| `--display-family` (49 / -) | `var(--font-sans)` | same | Heading font |
| `--text-family` (50 / -) | `var(--font-sans)` | same | Body font |
| `--display-weight` (51 / -) | `700` | same | Heading weight |
| `--text-weight` (52 / -) | `400` | same | Body weight |

Other declarations in the same file, not custom properties: `color-scheme: light` (line 4) for ivory and `color-scheme: dark` (line 56) for charcoal.

## Chart colours

Chart series are defined in `kojima.css` lines 24-28 (ivory) and 69-73 (charcoal).

| Series | Ivory (light) | Charcoal (dark) |
| --- | --- | --- |
| chart-1 | `#b83200` | `#ff4d00` |
| chart-2 | `#52664b` | `#a4b58a` |
| chart-3 | `#3e6674` | `#8eafb9` |
| chart-4 | `#806222` | `#d8b971` |
| chart-5 | `#775870` | `#c3a0b7` |

Chart-1 is the orange series in both modes. Chart-2 to chart-5 are the only non-orange hues in the chart set. Note that the theme also has one non-orange, non-neutral hue outside the charts: `--destructive` (red, `#ad2921` ivory / `#b52d24` charcoal, lines 19 and 65).

## Selection, focus, radius and shadows

- **Selection** (lines 82-85): `::selection` uses `background: var(--primary)` (`#ff4d00`) and `color: var(--primary-foreground)` (`#141310`). Both values are the same in ivory and charcoal.
- **Focus ring** (lines 204-207): `:focus-visible` on `a, button, input, textarea, select, [tabindex]` gets `outline: 2px solid var(--ring)` with `outline-offset: 3px`. The ring is `#b83200` in ivory and `#ff4d00` in charcoal.
- **Invalid input** (lines 209-212): `aria-invalid="true"` inputs, textareas and select triggers use `var(--destructive)` for both border and outline.
- **Radius 0** (line 39 sets `--radius: 0px`; lines 105-119 set `border-radius: 0` on the shadcn `data-slot` list: button, badge, card, input, textarea, select-trigger, tabs-list, tabs-trigger, checkbox, toggle, input-group, input-otp-slot, dialog-content, alert-dialog-content, popover-content, hover-card-content, select-content, dropdown-menu-content, context-menu-content, tooltip-content, alert, progress, slider-track, slider-range, slider-thumb).
- **Shadows none** (lines 40-47 set every `--shadow*` token to `0 0 #0000`; line 118 sets `box-shadow: none` on the same `data-slot` list).

The `global.css` defaults (`--radius: 8px` at line 77 and real shadows at lines 79-90) are overridden inside `html[data-theme="kojima"]`.

## Typography

- **Families**: DM Sans is the only sans face. `--font-sans` (kojima.css line 48) is `"DM Sans", ui-sans-serif, system-ui, sans-serif`. Headings use `--display-family` and body text uses `--text-family`, both pointing at `--font-sans` (lines 49-50). The mono stack is not set in `kojima.css`; it comes from `global.css` lines 98-100: `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace`.
- **Font files**: `global.css` lines 10-40 load DM Sans at weights 400, 500, 600 and 700 from `/fonts/dm-sans/`, with `font-display: swap`.
- **Weights**: display 700 (`--display-weight`, line 51) for `h1, h2, h3, h4, [data-slot="card-title"], .section-heading` (lines 87-89). Accordion triggers are 700 (line 197). Body is 400 (`--text-weight`, line 52). Technical labels are 500 (line 100).
- **Line heights**: body 1.6 (line 79); `.kicker` 1.5 (line 223); `.section-heading` 1.05 (line 241); `.technical-label` 1.5 (line 246).
- **Letter-spacing**: headings `-0.035em` (line 90). Kojima-home overrides the hero h1 to `-.055em !important` (`kojima-home.css` line 14).
- **Technical label** (uppercase monospace): lines 94-103 apply to `[data-slot="button"], [data-slot="badge"], [data-slot="label"], [data-slot="tabs-trigger"], [data-slot="table-head"], .kicker, .technical-label` with `font-family: var(--font-mono)`, `font-size: 0.75rem`, `font-weight: 500`, `letter-spacing: 0.1em`, `text-transform: uppercase`. `.technical-label` (lines 244-247) adds `color: var(--muted-foreground)` and `line-height: 1.5`. Kojima-home micro-labels use `font: 10px` mono with `letter-spacing: .09em` (`kojima-home.css` lines 2-8), and some are 7-9px.

## Motifs

- **Square geometry**: zero radius (line 39, lines 105-119) and no shadows (lines 40-47, line 118). The orange kicker square is `.kicker::before` (lines 226-232): an empty 0.5rem square filled with `var(--kojima-orange)` (`#ff4d00`), with a 0.75rem gap to the label (line 221).
- **1px hairline rules**: cards use `1px solid var(--border)` (line 145). The tab list has a 1px bottom border (line 167). Accordion items and table rows take `--border` (lines 187-189). Separators use `--border` as a background (lines 200-202). `kojima-home.css` uses 1px borders for the instrument workspace (line 21), the plates (line 34), and the capability grid (line 77).
- **Orange kicker square**: see Square geometry above (`.kicker`, lines 218-232).
- **Registration marks**: `.registration-mark` (lines 249-275) is a 1.25rem (20px) inline box, `color: var(--muted-foreground)`, `pointer-events: none`. Its `::before` and `::after` draw a centred 1px horizontal and vertical line in `currentColor`. The source comment says it is decorative and should carry `aria-hidden="true"`.
- **Grids**: `.technical-grid` (lines 277-282) draws 1px lines in `var(--border)` on a 2rem (32px) cell. The instrument plates have their own grid: a 24-unit pattern, `0.6` stroke, `0.24` opacity (`instrument-graphic.tsx` lines 93-106).
- **Tab underline**: `[data-slot="tabs-list"]` has a 1px `--border` bottom edge (lines 162-170). Each trigger has a 2px transparent bottom border, 2.75rem minimum height, 1rem horizontal padding, and muted text (lines 172-179). The active trigger sets `border-color: var(--primary)`, `background: var(--card)` and `color: var(--foreground)` (lines 181-185).
- **Hairline icons**: none of the six files define an icon stroke rule. The thin-line look comes from the instrument SVG strokes in `instrument-graphic.tsx`: a 1.4 frame (line 125), 1.5 and 0.8 rings (lines 171, 181), 0.75 crosshair (line 215). The only icon sizing in the CSS is `kojima-home.css` line 67 (`svg { width: 12px }` inside instrument buttons).
- **Instrument plate palettes**: `instrument-graphic.tsx` lines 15-19 define a second set of colours, separate from the `kojima.css` tokens: paper `#eee9db` background, `#191a17` ink, `#ff4d00` accent; orange `#ff4d00` background, `#191a17` ink, `#eee9db` accent; dark `#191a17` background, `#eee9db` ink, `#ff4d00` accent. `kojima-home.css` lines 49-51 hardcode the swatches as `#ff4d00`/`#141310`, `#efebe0`/`#141310` and `#141310`/`#efebe0`, which match the `kojima.css` tokens.
- **Reduced motion**: lines 284-293 remove transitions on buttons and tab triggers. This affects motion only, not colour.

## Code colours note

The Kojima site has no syntax-highlighting palette. None of the six source files define token colours for code. For the Sublime Text theme, code colours therefore have to be derived from the orange tokens (`#ff4d00` in both modes, `#b83200` for ivory-side orange text, `--kojima-accent-ink`) plus the chart colours (chart-2 to chart-5 above). Any syntax colour that is not orange or a chart hue is an addition, not a value taken from the site.
