# Authoring `.sublime-color-scheme` files

Reference notes for building and fixing the code-color files in this repo. Sources were fetched on 2026-12-07
against Sublime Text build 4215 (the installed snap). Build numbers in the tables are the "added in build"
badges printed beside each entry on the official pages; where I could not tell which entry a badge belongs to,
it is marked uncertain.

## What matters for this repo

- A scheme is a JSON file (comments and trailing commas are fine) with three top-level keys: `variables`,
  `globals`, `rules`. There is **no `extends`**, so each theme's dark and light schemes repeat the same rules
  with different `variables`. Put every color in `variables` and use `var(name)` everywhere; that is how Mariana
  does it and it keeps the two files diffable.
- Schemes are selected **by filename only** (`"Kojima.sublime-color-scheme"`), not by package path. Same-named
  files in different packages merge, and a file in `Packages/User/` with the same name overlays the shipped one
  (variables/globals merge, user rules are appended). Keep basenames unique and specific.
- Minimum build: everything this repo needs is available in build 4107+ (ST4 release). `block_caret_*`,
  `sheet_css` and the corner-style keys are newer (4065 to 4086), all well below 4107.
- Widget schemes (find panel, palette input fields) are separate: a `.hidden-color-scheme` plus a
  `Widget - <ThemeName>.sublime-settings` that points at it.
- `--redish`, `--bluish` etc. (used in popups/phantoms/sheets, e.g. by LSP diagnostics and git popups) are
  **auto-derived from the scheme's own colors**; they can be pinned by defining variables of the same name or an
  `html { }` rule in `popup_css`. Because they are guessed, a scheme with an unusual palette can get surprising
  popup colors. Pin them.
- The Linux light/dark `auto` switch is not documented and is the riskiest piece (see below). Manual selection
  must always work.
- The contrast rule in `CLAUDE.md` (4.5:1, comments 3:1) applies to scheme foregrounds against the scheme
  `background`. `min-contrast()` can enforce a floor in the color itself (see adjusters).

## File format

Source: https://www.sublimetext.com/docs/color_schemes.html

```json
{
    "name": "Example Color Scheme",
    "variables": { "green": "hsla(153, 80%, 40%, 1)", "black": "#111" },
    "globals":   { "background": "var(black)", "foreground": "#EEEEEE", "caret": "white" },
    "rules": [
        { "name": "Comment", "scope": "comment", "foreground": "#888888" },
        { "name": "Number", "scope": "constant.numeric", "foreground": "#7F00FF", "font_style": "italic" }
    ]
}
```

- `.sublime-color-scheme` was introduced in build 3149 and replaced `.tmTheme` as the preferred format
  (https://www.sublimetext.com/docs/color_schemes_tmtheme.html).
- `name` is optional and arbitrary. The file's basename is what users select.
- Trailing commas are tolerated (Mariana and the Widget scheme contain several). `//` comments are accepted
  by Sublime's JSON loader (repo `CLAUDE.md` states this; the shipped schemes happen not to use any).
- Error text found in the binary: `variables must be a map` (strings of `sublime_text`, build 4215), so
  `variables` must be an object, not an array.

## Colors

Source: https://www.sublimetext.com/docs/color_schemes.html (Colors), https://www.sublimetext.com/docs/minihtml.html (Colors)

| Format | Example | Notes |
|---|---|---|
| Hex RGB | `#FF0000`, `#F00` | short form allowed |
| Hex RGBA | `#FF0000AA`, `#F00A` | alpha is the last pair |
| `rgb()` | `rgb(255, 0, 0)` | ints 0-255 |
| `rgba()` | `rgba(255, 0, 0, 0.5)` | alpha 0.0-1.0 |
| `hsl()` | `hsl(0, 100%, 50%)` | hue 0-360 |
| `hsla()` | `hsla(0, 100%, 50%, 0.5)` | |
| `hwb()` | `hwb(0, 20%, 20%)`, `hwb(0, 20%, 20%, 0.5)` | build 3181 |
| CSS named | `tomato`, `rebeccapurple` | the CSS list (appendix on the page), not X11 |
| `transparent` | | listed on the minihtml page; used by the shipped widget scheme (`"inactive_selection_border": "transparent"`) |

The scheme page says "seven formats" but lists eight; ignore the count.

### Variables

`variables` entries are named colors referenced as `var(name)`. Values may be any color format, including
`color(...)` expressions. Names can be any string the CSS `var` function can query. Example from the docs:

```json
"variables": { "green": "hsla(153, 80%, 40%, 1)", "black": "#111", "white": "rgb(242, 242, 242)" },
"globals":   { "background": "var(black)", "caret": "color(var(white) alpha(0.8))" },
```

Repo rule: `var()` can be the base color inside `color(...)`, and otherwise stands alone as the whole value.
Variables referencing other variables is not documented on the page; Mariana never does it (each variable is a
literal color). Treat chained variables as **unverified** and avoid them.

### The `color()` function and adjusters

Syntax: `color(<base> adjuster(args) adjuster(args) ...)`. Adjusters apply left to right. It is based on the
2016 CSS Color Module Level 4 `color-mod()` draft, which CSS later removed
(https://www.sublimetext.com/docs/minihtml.html).

| Adjuster | Alias | Meaning | Example | Build |
|---|---|---|---|---|
| `alpha(v)` | `a()` | set alpha, 0.0-1.0 | `color(var(base) alpha(0.9))` | |
| `saturation(v)` | `s()` | HSL saturation: absolute `0.9`/`90%`, or relative `+10%` | `color(var(base) s(+ 10%))` | 3179 |
| `lightness(v)` | `l()` | HSL lightness: absolute or relative | `color(var(base) l(- 10%))` | 3179 |
| `blend(color pct [hsl])` | | mix `color` into base by pct; RGB by default, add `hsl` for HSL space; result alpha is always the base's alpha | `color(var(base) blend(#888 50% hsl))` | |
| `blenda(color pct [hsl])` | | like `blend` but also blends alpha | `color(var(base) blenda(#8888 50% hsl))` | |
| `min-contrast(bg ratio)` | | proprietary: nudge the color until it reaches `ratio` contrast against `bg`; typical 2.0-4.5 | `color(var(base) min-contrast(var(bg) 2.5))` | 3181 |

Notes:

- Build badges: the minihtml page puts 3179 against `saturation`/`lightness` and 3181 against `min-contrast`
  and `hwb`. The scheme page's badges follow the same pattern (badge after the entry).
- The page's own text for `lightness` shows a stray backtick (`0% \``) and for `saturation` an example of
  `saturation(0.9)` next to prose saying "90%": both fractional (`0.9`) and percent forms appear in the docs.
  Prefer the percent form (`l(+ 10%)` has a space after the sign in every doc and shipped example).
- Real use in Mariana: `color(var(black) alpha(0.25))`, `color(var(blue5) alpha(0.5))`,
  `color(var(blue2) alpha(0.38))`. Widget scheme: `color(var(dark_grey) a(0.8))`.
- `min-contrast()` is a possible way to guarantee the 4.5:1 requirement without hand-tuning, but how the shift
  is applied (which channel moves) is only described as "see `contrast()` in the CSS Color 4 draft"; verify
  the output visually before relying on it for the validator's numbers. **Uncertain.**

## Globals

Source: https://www.sublimetext.com/docs/color_schemes.html. "Min build" is the badge on the page; blank means
no badge (available since the early `.sublime-color-scheme` releases). All values are colors unless stated.

### Core

| Key | Colors | Accepts | Min build |
|---|---|---|---|
| `background` | default editor background | color | |
| `foreground` | default text color | color | |
| `invisibles` | rendered whitespace; defaults to `foreground` at 0.35 opacity | color | |
| `caret` | the caret | color | |
| `block_caret` | caret when `block_caret` setting is on | color | 3190 |
| `block_caret_border` | border of block caret | color | 4086 |
| `block_caret_underline` | underline the block caret draws as when over a selection | color | 4086 |
| `block_caret_corner_style` | block caret corners | `round` (default), `cut`, `square` | 4086 |
| `block_caret_corner_radius` | radius for `round`/`cut` | number | 4086 |
| `line_highlight` | background of caret line; only with `highlight_line` setting | color | |

### Accents

| Key | Colors | Min build |
|---|---|---|
| `misspelling` | squiggle under misspelled words | |
| `fold_marker` | marker for folded content | |
| `minimap_border` | border of the minimap viewport; needs `draw_minimap_border` (viewport only visible on hover unless `always_show_minimap_viewport`) | |
| `accent` | free color for the theme; Default theme uses it for modified tabs when `highlight_modified_tabs` is on. Also exposed as `--accent` in minihtml | |

### CSS for minihtml content

| Key | Applies to | Min build |
|---|---|---|
| `popup_css` | popups | |
| `phantom_css` | phantoms; falls back to `popup_css` when absent | |
| `sheet_css` | HTML sheets | 4065 |

See the dedicated section below.

### Gutter

| Key | Colors | Min build |
|---|---|---|
| `gutter` | gutter background | |
| `gutter_foreground` | line numbers | |
| `gutter_foreground_highlight` | line numbers on a highlighted line | 4050 |

### Diff markers (gutter)

Shown as colored lines for added/modified lines and a triangle for deleted lines.

| Key | Colors / values | Min build |
|---|---|---|
| `line_diff_width` | marker width, integer 1-8 | 3186 |
| `line_diff_added` | added lines | 3189 |
| `line_diff_modified` | modified lines | 3186 |
| `line_diff_deleted` | deleted lines | 3189 |

### Selection

| Key | Colors / values | Min build |
|---|---|---|
| `selection` | selected text background | |
| `selection_foreground` | overrides the scope-based text color of the selection | |
| `selection_border` | selection border | |
| `selection_border_width` | integer 0-4 | |
| `inactive_selection` | selection in an unfocused view | |
| `inactive_selection_border` | border for unfocused selection | 4074 |
| `inactive_selection_foreground` | text color override in unfocused view | |
| `selection_corner_style` | `round` (default), `cut`, `square` | |
| `selection_corner_radius` | radius for `round`/`cut` | |

Design note for Kojima (translucent orange wash): leave `selection_foreground` unset so syntax colors show
through. Setting it flattens all selected text to one color.

### Find

| Key | Colors | Min build |
|---|---|---|
| `highlight` | border of "other" matches with Highlight matches on; also Find in Files result highlights | |
| `find_highlight` | background of Find panel matches | |
| `find_highlight_foreground` | overrides text color of matches | |
| `scroll_highlight` | search result marks over the scroll bar | 4050 |
| `scroll_selected_highlight` | the selected result's mark on the scroll bar | 4050 |

The page marks the two scroll keys with a trailing `*` whose footnote is not in the fetched text. Uncertain
what it says (possibly that it needs an overlay/themed scroll bar).

### Rulers and guides

| Key | Colors | Depends on |
|---|---|---|
| `rulers` | ruler lines | `rulers` setting |
| `guide` | normal indent guides | `indent_guide_options` containing `draw_normal` |
| `active_guide` | guides for levels containing the caret | `indent_guide_options` containing `draw_active` |
| `stack_guide` | guides for parent levels of the caret's level | `draw_active` |

Guides also need `draw_indent_guides` on.

### Brackets and tags

| Key | Accepts | Notes |
|---|---|---|
| `brackets_options` | space-separated: `underline`, `stippled_underline`, `squiggly_underline`, `foreground`, `bold`, `italic` | caret next to a bracket; needs `match_brackets` |
| `brackets_foreground` | color | drawn with the style above |
| `bracket_contents_options` | space-separated: `underline`, `stippled_underline`, `squiggly_underline`, `foreground` | caret between a pair |
| `bracket_contents_foreground` | color | the page text says `brackets_contents_options` once; the key is `bracket_contents_foreground` |
| `tags_options` | same four as bracket contents | caret inside a tag; needs `match_tags` |
| `tags_foreground` | color | |

### Shadows

| Key | Meaning |
|---|---|
| `shadow` | color of the shadow showing a text area can scroll horizontally |
| `shadow_width` | width in device-independent pixels |

## Rules

Source: https://www.sublimetext.com/docs/color_schemes.html (Scope Rules, Style Rules)

| Key | Meaning | Min build |
|---|---|---|
| `scope` | required; a scope selector | |
| `name` | arbitrary label | |
| `foreground` | text color; **an array of 2+ colors enables hashed highlighting** | |
| `background` | background color | |
| `foreground_adjust` | space-separated adjusters applied to the foreground; only valid together with `background` | 3179 |
| `selection_foreground` | text color when selected | |
| `font_style` | space-separated list, see below | |

`font_style` values:

| Value | Effect | Min build |
|---|---|---|
| `bold` | | |
| `italic` | | |
| `glow` | a glow effect around text | 4050 |
| `underline` | | 4074 |
| `stippled_underline` | | 4075 |
| `squiggly_underline` | | 4075 |

Combine with spaces: `"font_style": "bold italic underline"` (Mariana uses this for markdown).

Scope matching: scopes are dotted strings, matched by prefix from the first label, so `keyword` matches
`keyword.control.php`. Most schemes target the first one or two labels. The selector language (`,` for or,
`-` for exclusion, `|`, `&`, parentheses, descendant matching by space) is used heavily by Mariana (see the
walkthrough). The color-scheme page does not document it; see https://www.sublimetext.com/docs/selectors.html
(not fetched for this note) and `scope-naming.md` in this folder.

Rule precedence is **not stated on the page**. From experience the most specific selector wins and, on a tie,
the later rule wins, but that is unverified here. Test any ambiguous overlap with `View Scope Name`
(ctrl+alt+shift+P) rather than relying on order.

`foreground_adjust` example from Mariana: a diff-line rule sets only a background and lets the existing
foreground be nudged:

```json
{ "scope": "diff.deleted", "background": "hsla(357, 45%, 60%, 0.15)", "foreground_adjust": "l(+ 5%)" }
```

### Hashed syntax highlighting

Source: https://www.sublimetext.com/docs/color_schemes.html

Give `foreground` an array of two or more colors. Sublime builds 256 colors by linear interpolation in HSL space
between them, hashes each token's text, and picks one. Every instance of the same token gets the same color
(`first_name` always one color, `name` another). Widest hue distance between the endpoints shows best. Docs
example:

```json
{ "scope": "source - punctuation - keyword", "foreground": ["hsl(200, 60%, 70%)", "hsl(330, 60%, 70%)"] }
```

Implication for this repo: a hashed rule makes contrast depend on the whole gradient, and validators that read
`foreground` as a string will choke on arrays. If used, keep lightness constant across endpoints. Not in the
Kojima design.

## Customization and merging

Source: https://www.sublimetext.com/docs/color_schemes.html (Customization)

- `.sublime-color-scheme` files are specified by **filename only**, not package path.
- A file with the same basename in `Packages/User/` customizes it. `variables` and `globals` merge key by key
  with the user's value winning; the user's `rules` are **appended** after the original rules.
- Docs example: `Packages/User/Monokai.sublime-color-scheme` overriding `variables.yellow`, `globals.background`
  and adding a rule for `comment.block.documentation.python`.
- Same-named files in two *packages* also merge (repo `CLAUDE.md` and the design spec rely on this being true;
  the page only spells out the `User/` case). Hence the unique-basename rule.
- Practical consequence: a user can retint a Kojima scheme by defining only `variables`, so every color in the
  scheme should come from variables for that to work.

## Hidden schemes and widget schemes

- `.hidden-color-scheme` is the extension for schemes that should not appear in `UI: Select Color Scheme`.
  Sublime registers both `*.sublime-color-scheme` and `*.hidden-color-scheme` (strings in the `sublime_text`
  binary); the changelog for the 4107 release notes `.hidden-tmTheme` support in the converter
  (`/snap/sublime-text/current/opt/sublime_text/changelog.txt`). The color-scheme docs page does not mention
  hidden schemes at all.
- Format is identical to a normal scheme. The shipped one, `Widget - Default.hidden-color-scheme` (name
  "Sublime Widgets"), is a small light scheme: 8 variables, 9 globals (`foreground`, `background`, `caret`,
  `invisibles`, `selection`, `selection_border`, `inactive_selection`, `inactive_selection_border`,
  `bracket_contents_options`) and 8 rules (comment, keyword/storage, support.constant, operator, constant,
  string, escape, punctuation). Read from `Theme - Default.sublime-package`.
- How input fields pick it: the theme package ships `Widget - <Theme>.sublime-settings` files. The shipped
  ones, verbatim from `Theme - Default.sublime-package`:

```json
// Widget - Default.sublime-settings
{ "color_scheme": "Widget - Default.hidden-color-scheme", "draw_shadows": false,
  "caret_extra_top": 1, "caret_extra_bottom": 1 }
// Widget - Default Dark.sublime-settings  (same, pointing at Widget - Default Dark.hidden-color-scheme)
// Widget - Adaptive.sublime-settings
{ "draw_shadows": false }
```

- The naming pattern is `Widget - ` + the active **theme's** basename (`Default`, `Default Dark`, `Adaptive`
  match `Default.sublime-theme`, `Default Dark.sublime-theme`, `Adaptive.sublime-theme`). The binary contains the
  literal `Widget - ` and `Widget - Theme.sublime-settings`. That the lookup key is the theme name is
  **inferred** from this; it is not documented. So for this repo: `Widget - Kojima.sublime-settings` and
  `Widget - Kojima Ivory.sublime-settings`, matching `Kojima.sublime-theme` / `Kojima Ivory.sublime-theme`.
  Verify in Sublime by switching theme and checking the find-panel input colors.
- `Widget - Adaptive` has no `color_scheme`: with no override, widgets presumably use the main color scheme
  (inferred). Setting `color_scheme` there is what recolors input fields independent of the editor scheme.
- `caret_extra_top/bottom` are normal view settings applied to the widget views; the widget settings file can
  hold any view setting.
- The `element()` API returns a string describing widget views (find input, quick panel input, etc.)
  (changelog, `/snap/sublime-text/current/opt/sublime_text/changelog.txt`).

## popup_css, phantom_css, sheet_css

Sources: https://www.sublimetext.com/docs/color_schemes.html (CSS), https://www.sublimetext.com/docs/minihtml.html

- `popup_css` styles popups, `phantom_css` styles phantoms (falls back to `popup_css`), `sheet_css` (build 4065)
  styles HTML sheets. They are strings of CSS; in `.tmTheme` the names are `popupCss`/`phantomCss`.
- minihtml is a deliberately small HTML/CSS engine. Supported CSS: `display` (`none`, `inline`, `block`,
  `list-item`, `inline-block` from 4085), `margin*`, `padding*`, `position` (`static`, `relative`) with
  `top/right/bottom/left`, `color`, `background-color`, `font-family`, `font-size`, `font-style`,
  `font-weight`, `line-height`, `text-decoration` (`none`, `underline`), `text-align` (4085), `white-space`
  (`normal`, `nowrap`, `pre`, `pre-wrap`; badge 4099 and 4170 appear near it, exact split uncertain),
  `border*` (style only `none`/`solid`), `border-radius*`, `list-style-type` (4050). Units: `rem`, `em`, `px`,
  `pt`; `rem` recommended because it follows the user's `font_size`. No selectors beyond tag/class/id are
  documented. Source: https://www.sublimetext.com/docs/minihtml.html
- Custom properties (`--x`) and `var(--x)` work. `var()` cannot supply part of a multi-number value such as
  `padding: var(--a) 4px`; it must be the whole property value.
- `color()` works in CSS too: `background-color: color(var(--background) alpha(0.25))`.
- minihtml adds class `dark` or `light` to `<html>`: `dark` when the scheme background's HSL lightness is below
  0.5, else `light`. So `html.light { ... }` rules in `popup_css` work. Source: minihtml page, "Predefined Classes".
- Plugin authors are told to give `<body>` a unique `id` and keep their own `<style>` selectors id-free, so
  schemes can override with `body#my-plugin div.error { ... }`.
- Default stylesheet, extracted from the `sublime_text` binary strings (build 4215; **not in the docs**, may
  change). Two variants exist, one for popups/phantoms and one for sheets:

```css
html { background-color: color(var(--background) blend(#fff 95%)); color: var(--foreground); }
html.light { background-color: color(var(--background) blend(#000 95%)); }
a { color: var(--bluish); }
.error, .deleted { color: var(--redish); }
.warning, .modified { color: var(--orangish); }
.success, .inserted { color: var(--greenish); }
```

Example for a scheme:

```json
"globals": {
    "popup_css": "html { background-color: var(--background); } a { color: var(--accent); } .error { color: var(--redish); }",
    "phantom_css": "html { --redish: #b52d24; } .error { color: var(--redish); }"
}
```

None of the five shipped Default schemes use `popup_css`, `phantom_css` or `sheet_css` (searched all
`Color Scheme - Default` files), so there is no shipped reference; the above is built from the docs.

## The `--redish` family

Source: https://www.sublimetext.com/docs/minihtml.html (Variables, Predefined Variables)

Predefined CSS variables available in popup/phantom/sheet CSS:

| Variable | Origin | Build |
|---|---|---|
| `--background`, `--foreground` | set directly from the scheme's `background` / `foreground` | |
| `--accent` | the scheme's `accent` global | 3179 |
| `--redish`, `--orangish`, `--yellowish`, `--greenish`, `--bluish`, `--purplish`, `--pinkish` | closest match to each hue among colors in the scheme | |
| `--cyanish` | same | 3179 |

How derived (per the docs): when a scheme loads, the hue variables are set to the closest matching color found
in the scheme, using the HSL color space and "several heuristics to try and pick colors suitable for
foreground use". The exact algorithm is not published. Consequence: your palette's closest "red" might be a
brown or an orange, and `.error` text in popups will take that color.

How to pin (both from the docs):

1. Define a variable with the predefined name in the scheme's `variables`; the docs say that value is used
   instead of matching. The page does not say whether the name is written `redish` or `--redish` in the JSON.
   **Uncertain**: test both. The `var(name)` reference syntax in schemes uses names without `--`, so `"redish"`
   is the more likely form.
2. Or override in CSS with an `html { }` rule inside `popup_css`/`phantom_css`/`sheet_css`:
   `"popup_css": "html { --redish: #b52d24; --greenish: #a4b58a; }"`.

Option 2 is unambiguous and documented; prefer it, and put the same rule in `phantom_css` and `sheet_css`
since `sheet_css` does not fall back to `popup_css` (only `phantom_css` is documented to fall back).

## Light/dark auto switching

Sources: Sublime's shipped `Default/Preferences.sublime-settings` (read from `Default.sublime-package`) and
`/snap/sublime-text/current/opt/sublime_text/changelog.txt`.

```json
// Preferences.sublime-settings (shipped defaults)
"color_scheme": "Mariana.sublime-color-scheme",
"light_color_scheme": "Breakers.sublime-color-scheme",
"dark_color_scheme": "Mariana.sublime-color-scheme",
"theme": "auto",
"light_theme": "Default.sublime-theme",
"dark_theme": "Default Dark.sublime-theme",
```

- Setting `"color_scheme": "auto"` switches between `light_color_scheme` and `dark_color_scheme` according to
  the OS appearance (shipped comment). Same for `"theme": "auto"` with `light_theme` / `dark_theme`.
- Introduced in the 4107 release: "Added automatic dark/light theme and color scheme switching, based on OS
  theme changes" (changelog, Platform Integration, `4 (Build 4107)` section).
- A macOS-only bug "auto theme not changing with OS auto theme" was fixed in a later build (changelog line
  727); no equivalent Linux entry exists in the changelog.
- For this repo: set `light_color_scheme` to Kojima Ivory and `dark_color_scheme` to Kojima, and likewise
  `light_theme` / `dark_theme`, so the pair travels together.

### Linux caveat

Not documented anywhere I could fetch. Evidence from this machine:

- The `sublime_text` binary contains the strings `org.gnome.desktop.interface`, `gtk-application-prefer-dark-theme`
  and `notify::gtk-theme-name`. That suggests the Linux detection reads the GTK/GNOME interface settings and
  reacts to GTK theme-name changes. **Inference only.**
- Here, `gsettings get org.gnome.desktop.interface color-scheme` returns `'default'` (GNOME, Ubuntu, Wayland),
  so a dark OS setting would need to be set to `prefer-dark` for any GNOME-based detection to flip. Whether
  Sublime reads `color-scheme`, the GTK theme name, or `gtk-application-prefer-dark-theme` is unknown.
- Conclusion: treat `auto` as unreliable on Linux until tested (toggle GNOME appearance with the settings app
  and watch the Sublime console). Always keep manual selection working (`UI: Select Color Scheme`,
  `UI: Select Theme`).
- Also note this machine's current `Preferences.sublime-settings` sets `"theme": "Gruvbox Material Dark.sublime-theme"`
  and leaves `color_scheme` unset (so the shipped default applies); `auto` isn't in use.

## Legacy `.tmTheme`

Source: https://www.sublimetext.com/docs/color_schemes_tmtheme.html

- XML plist, TextMate format. A first `dict` with `settings` holds the globals; each further `dict` is a scope
  rule with `name`, `scope`, `settings`.
- Supports a subset of what `.sublime-color-scheme` does, with camelCase global names
  (`lineHighlight`, `selectionForeground`, `findHighlight`, `popupCss`, `activeGuide`, ...). Colors are hex RGB,
  hex RGBA, or X11 names (not CSS names, same names can differ in value).
- "New features will only be added to the `.sublime-color-scheme` format." No variables, no `color()`,
  no `foreground_adjust`, no hashed highlighting. Not used in this repo.
- A package can also ship `.hidden-tmTheme` files; the binary converts them.

## Annotated walkthrough: Mariana

Source: `unzip -p "/snap/sublime-text/current/opt/sublime_text/Packages/Color Scheme - Default.sublime-package" Mariana.sublime-color-scheme`
(authors listed as "Sublime HQ Pty Ltd, Dmitri Voronianski"; about 12 KB). The Default package also holds
Breakers, Celeste, Monokai, Sixteen.

### `variables`: a literal-color palette, named by hue

19 variables, all literal `hsl()`/`hsla()` values, none derived from others:

- Neutrals: `black`, `white`, `white2` (`hsl(0,0%,97%)`), `white3` (`hsl(219,28%,88%)`, the foreground), `grey`.
- One blue family at hue about 210: `blue` (50% sat, 60% light), `blue-vibrant`, `blue2` (translucent, `0.7`
  alpha, used for selection and line highlight), `blue3` (dark, the background), `blue4` (selection border),
  `blue5` (hue 180, cyan-ish, the "teal" accent), `blue6` (muted, comments).
- Accents: `green`, `orange`, `orange2`, `orange3`, `pink`, `red`, `red2`.

Pattern worth copying: names are hue-plus-number, not semantic, so one variable is reused by several roles
(`orange` is caret, numbers, entity names, parameters, hr). Pattern worth *not* copying for this repo: the
numbered names hide meaning. Kojima should name variables by role-neutral palette (`orange`, `sage`, `slate`,
`ochre`, `mauve`, `text`, `text_muted`, `bg`, `raised`) so a user customization is legible.

### `globals`: 20 keys

```json
"foreground": "var(white3)", "background": "var(blue3)", "accent": "var(blue-vibrant)",
"caret": "var(orange)", "line_highlight": "var(blue2)",
"selection": "var(blue2)", "selection_border": "var(blue4)", "inactive_selection": "var(blue2)",
"misspelling": "var(red)", "shadow": "color(var(black) alpha(0.25))",
"active_guide": "var(blue5)", "stack_guide": "color(var(blue5) alpha(0.5))",
"highlight": "var(blue5)", "find_highlight_foreground": "var(grey)", "find_highlight": "var(orange3)",
"brackets_options": "underline", "brackets_foreground": "var(orange)",
"bracket_contents_options": "underline", "bracket_contents_foreground": "var(blue5)",
"tags_options": "stippled_underline", "tags_foreground": "var(pink)"
```

Observations:

- Only the structural keys are set; no gutter keys, no `rulers`, no `guide`, no diff markers, no `*_css`.
  Unset keys fall back to values derived by Sublime from `background`/`foreground` (not documented per key
  except `invisibles`), and the Default theme supplies gutter looks. Kojima sets more explicitly: `gutter`,
  `gutter_foreground`, `line_diff_*`, `rulers`, `guide`, `selection_foreground` omitted, etc.
- Selection is a translucent color with a border (`blue2` + `blue4`): same idea as the Kojima wash.
- Find: solid light background with dark text (`find_highlight` + `find_highlight_foreground`), the same
  recipe the Kojima spec wants (orange fill, dark text).
- `inactive_selection` equals `selection`; no `inactive_selection_border`.

### `rules`: structure and ordering

About 75 rules, ordered roughly from general to specific, grouped:

1. **Core tokens:** comment, string, string keys, punctuation, numbers, constants, keywords, operators,
   storage, entity names, variables, tags, support.*. Each is a `name` + `scope` + `foreground` (+ optional
   `font_style: "italic"` for "type-ish" or "built-in" tokens).
2. **Language one-offs** placed beside the general rule they override: `variable.other.dollar.only.js ...`,
   `entity.name.tag.yaml`, `source.yaml string.unquoted`, `support.type.property-name` (CSS).
3. **Markup/prose:** headings, bold/italic/underline and all their combinations (each combination is its own
   rule with `font_style` of two or three words, and the scopes written as `a b | b a` for either nesting
   order), links, lists, blockquote, raw/inline code with translucent `background`.
4. **Diff:** `markup.deleted/inserted/changed` text colors, then `diff.*` background rules.
5. **Messages** (`message.error/warning/info`) and the find-in-files line number scope
   (`constant.numeric.line-number.match`), unnamed.
6. **`foreground_adjust` rules last:** `diff.deleted`/`diff.inserted` and their `.char` variants set only a
   translucent `background` plus `foreground_adjust: "l(+ 5%)"` or `"l(+ 10%)"`.

Techniques worth reusing:

| Technique | Mariana example |
|---|---|
| Selector exclusion with `-` | `"keyword - keyword.operator, keyword.operator.word"` colors keywords but not symbolic operators; `"entity.name - (entity.name.section \| entity.name.tag \| entity.name.label)"` |
| Comma = OR | `"comment, punctuation.definition.comment"` |
| `\|` = OR between longer selectors | markup combination rules |
| Descendant (space) | `"markup.heading punctuation.definition.heading"`, `"source.yaml string.unquoted"` |
| Role-by-parent trick | `"meta.mapping.key string - meta.mapping.key meta meta \| ..."`: strings used as mapping keys (JSON/YAML) get the key color, but not strings inside nested values; the changelog line "Built-in color schemes now specially highlight string mapping keys" refers to this |
| Exclusion of a sub-scope | `"punctuation.definition - punctuation.definition.numeric.base"` |
| Translucent `background` for code spans | `"background": "color(var(blue2) alpha(0.38))"` |
| Literal `hsla()` in a rule | the diff backgrounds use `hsla(357, 45%, 60%, 0.15)` rather than variables: avoid this in Kojima, make them variables |

Things to take from it for Kojima:

- Order rules general to specific, and keep one rule per role so dark and light files stay in step.
- Cover at least: comment, string (and keys), number, constant (language/user/character), keyword, operator,
  storage and storage.type, entity.name (function / class / tag), variable (parameter / language / member /
  function call), support.*, invalid (+ deprecated), punctuation (separator / section / accessor), markup.*,
  diff `markup.inserted/deleted/changed`, and the `diff.*` background rules.
- Put a background rule on `invalid` with a readable foreground; Mariana uses `white2` on `red`.

## Links

- Color schemes (primary): https://www.sublimetext.com/docs/color_schemes.html
- minihtml reference: https://www.sublimetext.com/docs/minihtml.html
- Legacy `.tmTheme`: https://www.sublimetext.com/docs/color_schemes_tmtheme.html
- Scope naming guideline: https://www.sublimetext.com/docs/scope_naming.html
- Selectors (not fetched for this note): https://www.sublimetext.com/docs/selectors.html
- Local files read: `/snap/sublime-text/current/opt/sublime_text/Packages/Color Scheme - Default.sublime-package`
  (Mariana), `.../Theme - Default.sublime-package` (Widget schemes/settings), `.../Default.sublime-package`
  (`Preferences.sublime-settings`), `.../changelog.txt`, and `strings` of `.../sublime_text` (default
  stylesheet, `Widget - ` prefix, GNOME strings; not authoritative).
