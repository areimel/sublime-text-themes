# Kojima code colours: token map and reasoning

Files: `kojima/Kojima.sublime-color-scheme` (charcoal), `kojima/Kojima Ivory.sublime-color-scheme` (ivory),
`kojima/Widget - Kojima[ Ivory].sublime-settings` + `.hidden-color-scheme`.
Source palette: `kojima-astro-template/src/styles/kojima.css` (see the design spec for the token table).

## Idea

One instrument, not a rainbow. Orange carries the structure of the code (keywords, then function names in a
second, lighter orange); everything else sits in the site's muted earth tones at similar lightness so nothing
competes with the orange. Text-coloured identifiers keep the page calm. Punctuation and operators recede to
the secondary-text colour, comments recede further. No glow, square selection corners, no shadow.

## Variables

Every colour lives once in `variables` as hex; `globals` and `rules` only use `var()` / `color(var() alpha())`.
The two files share variable names, globals and rules exactly; only the values below differ.

| Variable | Role | Charcoal | Ivory |
|---|---|---|---|
| `bg` | editor background | `#141310` | `#efebe0` |
| `fill` | line highlight, inline code (at 55-60%) | `#292720` | `#e1dccf` |
| `rule` | indent guides, rulers | `#3f3b31` | `#c4beaf` |
| `fg` | text, variables, parameters | `#efebe0` | `#141310` |
| `muted` | punctuation, symbolic operators, quotes | `#aaa596` | `#625e53` |
| `comment` | comments, gutter numbers | `#848174` (muted 25% toward bg) | `#736f64` (muted 12% toward bg) |
| `ink` | text on solid orange (find match) | `#141310` | `#141310` |
| `orange` | fills: find match, accent, minimap border, selection border | `#ff4d00` | `#ff4d00` |
| `orange_ink` | keywords, storage, caret, headings | `#ff4d00` | `#b83200` |
| `orange_fn` | function / method names | `#ff9447` | `#94481a` |
| `selection` | selection wash (8-digit hex) | `#ff4d0033` (20%) | `#ff4d0024` (14%) |
| `sage` | strings, markdown code, inserted | `#a4b58a` | `#52664b` |
| `slate` | types, classes, support, keys, attributes, links | `#8eafb9` | `#3e6674` |
| `ochre` | numbers, constants, escapes, CSS values, changed | `#d8b971` | `#806222` |
| `mauve` | tags, regex, decorators | `#c3a0b7` | `#775870` |
| `error` | diff gutter marker, invalid/diff backgrounds | `#b52d24` | `#ad2921` |
| `red` | red *text* (invalid, deleted, misspelling) | `#c97066` (error 35% toward ivory) | `#ad2921` |

`--redish --orangish --yellowish --greenish --cyanish --bluish --purplish --pinkish` are also set (plain hex,
deliberately duplicating `red`, `orange_ink`, `ochre`, `sage`, `slate`, `slate`, `mauve`, `mauve`). Per the
minihtml docs (<https://www.sublimetext.com/docs/minihtml.html>, "Predefined variables"), a scheme variable
with one of these names replaces Sublime's heuristic pick, so popups and the UI theme get palette colours.
They are plain hex rather than `var()` aliases because the color-scheme docs only promise "any valid color
format" for variable values.

### Tuning notes

- **Function orange, charcoal.** Brief: orange blended toward ivory. A straight 40% blend (`#f98c5a`) reads
  salmon/pink next to the earth tones; nudged warmer to `#ff9447`. CIELAB distance from keyword orange 35.7,
  from ochre 36.6, so it sits halfway between the two and is clearly its own colour. Bold on definitions.
- **Function orange-brown, ivory.** `#94481a`: 5.51:1, dE 27 from keyword `#b83200`, 24 from ochre `#806222`,
  23.5 from error. The ivory palette is darker and tighter, so the gap is smaller than in charcoal; bold
  definitions carry part of the distinction.
- **Red text, charcoal.** The site error `#b52d24` is only 2.98:1 on charcoal, so text uses `red` = `#c97066`
  (5.30:1); `error` stays for markers and backgrounds.
- **Caret** uses `orange_ink`, not `orange`: `#ff4d00` is 2.79:1 on ivory, too faint for a 1px caret.
- **Invalid** is red text on a 18% error wash rather than light-on-red, because light text on red can't also
  pass against ivory with one shared rule.
- **Selection** is a wash (20% / 14%) plus a 45% orange 1px border, square corners. Solid orange is reserved
  for find matches (`#141310` on `#ff4d00`, 5.59:1).

## Token map

| Token kind | Scopes (abridged) | Colour | Style |
|---|---|---|---|
| Comment | `comment`, `punctuation.definition.comment` | comment | italic |
| Doc-comment tags | `comment keyword`, `comment storage.type`, `comment variable.parameter` ... | muted | italic |
| Keyword, storage, word operators | `keyword`, `keyword.control`, `keyword.declaration`, `keyword.operator.word`, `keyword.operator.new`, `keyword.operator.logical.python` (and/or/not/in/is), `storage.*` | orange_ink | |
| Symbolic operators | `keyword.operator` | muted | |
| this / self / super | `variable.language` | orange_ink | italic |
| Punctuation | `punctuation.*` | muted | |
| Embedded delimiters | `punctuation.section.embedded` (`<?php`, `{%`) | orange_ink | |
| Function definition | `entity.name.function(.constructor/.destructor)` | orange_fn | bold |
| Function call | `variable.function` | orange_fn | |
| Library function / macro | `support.function`, `support.macro` | orange_fn | italic |
| Entity name fallback | `entity.name` | slate | |
| Type definition | `entity.name.class/struct/enum/union/trait/interface/impl/type/namespace` | slate | bold |
| Inherited class | `entity.other.inherited-class` | slate | italic |
| Support type/class/module/constant | `support.*` | slate | |
| Variable | `variable`, `variable.other(.member)`, `punctuation.definition.variable` | fg | |
| Parameter | `variable.parameter` | fg | italic |
| Constant | `constant.*`, `entity.name.constant`, `variable.other.constant` | ochre | |
| Number | `constant.numeric`, `storage.type.numeric`, `keyword.other.unit`, `constant.numeric.suffix` | ochre | |
| String | `string`, `punctuation.definition.string` | sage | |
| Escape / placeholder | `constant.character.escape`, `constant.other.placeholder` | ochre | |
| Interpolation body | `meta.interpolation`, `meta.template.expression` | fg | |
| Interpolation delimiters | `punctuation.section.interpolation`, `punctuation.definition.template-expression` | orange_ink | |
| Regex | `string.regexp` | mauve | |
| Regex operators/classes/groups | `string.regexp keyword`, `... constant.other.character-class` | orange_fn | |
| Regex delimiters | `string.regexp punctuation.definition.string` | muted | |
| Decorator / annotation | `variable.annotation`, `punctuation.definition.annotation` | mauve | |
| JSON / YAML key | Mariana's `meta.mapping.key string` selector, `entity.name.tag.yaml`, `support.type.property-name.json` | slate | |
| YAML unquoted value | `source.yaml string.unquoted - meta.mapping.key` | fg | |
| Attribute name | `entity.other.attribute-name` | slate | |
| Tag name | `entity.name.tag` | mauve | |
| Tag punctuation | `punctuation.definition.tag` | muted | |
| JSX component tag | `entity.name.tag.component`, `meta.tag support.class.component` | slate | |
| CSS property | `support.type.property-name` | slate | |
| CSS value | `support.constant.property-value`, `constant.other.color` | ochre | |
| CSS selector | `entity.other.attribute-name.class.css/.id.css`, `entity.other.pseudo-class/-element` (+ their `.`/`#`/`:`) | orange_fn | |
| CSS custom property | `variable.other.custom-property` | fg | |
| CSS vendor prefix | `support.type.vendor-prefix` | muted | |
| CSS names (animation, counter, layer) | `entity.other.animation-name` ... | ochre | |
| Invalid | `invalid`, `invalid.illegal` | red on error 18% | |
| Deprecated | `invalid.deprecated` | ochre on ochre 12% | italic |
| Markdown heading / section | `markup.heading`, `entity.name.section`, heading `#` | orange_ink | bold |
| Bold / italic / underline | `markup.bold/italic/underline` (+ bold-italic) | — | styled |
| Emphasis delimiters | `text punctuation.definition.bold/italic` | muted | |
| Code | `markup.raw(.inline/.block)` | sage (inline on fill 60%) | |
| Code fence | `punctuation.definition.raw`, `constant.other.language-name` | muted | |
| Link | `markup.underline.link`, `string.other.link` | slate | |
| Quote | `markup.quote` | muted | italic |
| List bullet | `markup.list punctuation.definition.list_item` | orange_ink | |
| Thematic break | `punctuation.definition.thematic-break` | muted | |
| Diff header | `meta.diff(.header/.range/.index)` | slate | |
| Diff inserted / deleted / changed | `markup.inserted/deleted/changed` | sage / red / ochre | |
| Inline diff | `diff.inserted(.char)`, `diff.deleted(.char)` | sage / error wash 14-32% | |
| Build messages | `message.error/warning/info` | red / ochre / slate | |
| Find-in-files line number | `constant.numeric.line-number.match` | orange_ink | |

66 rules. Scope coverage includes the full "Minimal Scope Coverage" list from
<https://www.sublimetext.com/docs/scope_naming.html>. Selector specificity, not file order, decides most
overlaps (e.g. `storage.type.numeric` beats `storage.type`, `keyword.other.unit` beats `keyword`,
`punctuation.section.interpolation` beats `punctuation.section`). Font style is resolved per property, so a
bold/italic rule only applies where a more specific rule doesn't set its own `font_style`; that's why generic
`entity.name` and `entity.other.attribute-name` carry no style (CSS class selectors are attribute-names).

## Globals

caret / block caret border: orange_ink; block caret fill orange 55%; all corner styles `square`, radius 0;
line highlight fill 55%; selection wash + orange 45% 1px border; inactive selection muted 18% with muted 30%
border; find highlight orange with ink text, other-match outline orange, scroll markers orange / fg;
gutter bg, numbers comment, current line fg; line_diff width 2, sage / ochre / error; guides rule,
active guide muted 70%, stack guide muted 40%; rulers rule; brackets underline orange_ink, bracket contents
underline orange 50%; tags stippled underline orange_ink; misspelling red; fold marker orange_ink;
minimap border and accent orange; invisibles muted 35%; shadow transparent, width 0.

## Contrast (WCAG 2.x, against the editor background)

Computed with a throwaway script (sRGB relative luminance).

| Colour | Charcoal on `#141310` | Ivory on `#efebe0` | Target |
|---|---|---|---|
| fg | 15.60 | 15.60 | 4.5 |
| muted (punctuation) | 7.55 | 5.43 | 3 |
| comment | 4.75 | 4.21 | 3 |
| orange_ink (keywords) | 5.59 | 5.05 | 4.5 |
| orange_fn (functions) | 8.47 | 5.51 | 4.5 |
| sage | 8.45 | 5.25 | 4.5 |
| slate | 7.95 | 5.25 | 4.5 |
| ochre | 9.82 | 4.78 | 4.5 |
| mauve | 7.99 | 5.16 | 4.5 |
| red | 5.30 | 5.66 | 4.5 |
| ink on orange (find match) | 5.59 | 5.59 | 4.5 |
| (reference) `#ff4d00` on ivory | — | 2.79 | not used for text |
| (reference) `#b52d24` on charcoal | 2.98 | — | not used for text |

Over the selection wash (charcoal composite `#431f0d`, ivory `#f1d5c0`), syntax colours stay readable but some
dip below 4.5 while selected:

| Colour | Charcoal | Ivory |
|---|---|---|
| fg | 12.24 | 13.29 |
| keywords | 4.38 | 4.30 |
| functions | 6.65 | 4.69 |
| sage / slate / mauve | 6.63 / 6.24 / 6.27 | 4.47 / 4.47 / 4.40 |
| ochre | 7.70 | 4.07 |
| red | 4.16 | 4.82 |
| comment | 3.73 | 3.59 |

Widget schemes (background `surface`: `#1c1b17` / `#f8f5ed`): comment 4.41 / 4.60, keywords 5.18 / 5.52,
muted 7.00 / 5.94, sage 7.84 / 5.74, slate 7.37 / 5.74, ochre 9.11 / 5.23, mauve 7.41 / 5.65.

## Widgets

`Widget - Kojima.sublime-settings` / `Widget - Kojima Ivory.sublime-settings` are matched to
`Kojima.sublime-theme` / `Kojima Ivory.sublime-theme` by name and point at the hidden schemes. Inputs sit on
`surface` rather than `fill`: on `fill` keyword orange drops to 4.49:1 (charcoal) and ochre to 4.16:1 (ivory).
If the UI theme needs the field to stand out from a `surface` panel, give the input a `rule` border in the
theme. Caret orange_ink, same selection wash and border, square corners, no shadows.

## Open questions (check in the live app)

- Ivory keyword `#b83200` vs error/red `#ad2921` are close (dE 16.8); invalid text has a red wash to tell it
  apart, diff-deleted lines do not.
- The selection border may look boxy on multi-line selections; drop `selection_border_width` to `0` if so.
- Block caret: orange at 55% with the glyph's own colour on top; untested.
- `keyword.operator.logical.python` also covers `|` in Python patterns (orange, not muted).
