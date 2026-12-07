# Authoring `.sublime-theme` files (UI chrome)

Sources read in full on 2026-12-07: the official theme reference ([themes.html][themes]), the minihtml color page
([minihtml.html][minihtml]) for the `color()` function and predefined variables, and the shipped
`Default.sublime-theme` from Sublime build 4215 (2,526 lines, read with the `unzip -p` command in `CLAUDE.md`).
Where this doc says "Default" it means that file. Claims tagged "(Default)" come from reading it, not from the docs.
Anything marked **unverified** was not tested in a running Sublime.

## What matters for this repo

- **Order wins, there is no specificity.** Every rule is tested against every element in file order; each matching rule
  overrides only the properties it sets ([specificity][themes-spec]). An extending theme's rules come after all of the
  base's rules ([inheritance][themes-inh]), so one plain `{"class": "x", ...}` rule in `Areimel Base` beats every
  conditional rule Default has for `x`, including the `file_dark/file_light` and `file_tab_style` variants.
- **Variables are late-bound across the chain.** A variable overridden in `Kojima.sublime-theme` changes rules in
  `Areimel Base` and in Default too ([inheritance][themes-inh]). That is what makes "variables only" theme files work.
- **A `var()` must be the entire value** and only works in top-level rule keys, so not inside `parents` or `settings`
  ([variables][themes-var]). Exception: the base color inside `color(...)`. A variable may hold an object, for example
  an animation object (Default does this: `"layer0.opacity": "var(sidebar_close_button_opacity)"`).
- **Flat fills need no PNG.** A layer with `layerN.tint` and no texture fills the element (Default's
  `sidebar_container`, `overlay_control`, `status_bar`, `panel_control` all do this). Textures are only needed for
  shapes: icons, close buttons, the modified-dot, check marks, rounded corners.
- **Default's tabs are texture-based and depend on the user setting `file_tab_style`** (`""`/`rounded`, `square`,
  `angled`). Our tab rule must blank the textures (`"layerN.texture": ""`) on every layer it uses, and must not carry a
  `settings` condition, or users on another style get Default's look back.
- **`var(--background)` and friends** (`--foreground`, `--accent`, `--redish` ... `--pinkish`) come from the *global*
  color scheme and are available in theme colors ([colors][themes-col], [predefined variables][minihtml-var]). Our color
  scheme can set these names in its `variables` and they override the auto-picked values. That is the supported way
  to make UI chrome and code colors agree.
- **Luminosity attributes decide which Default rules fire.** Our schemes are very dark (`#141310` has V=0.08 so
  `file_dark`) and very light (`#efebe0`, V=0.94, `file_light`). Default's per-luminosity tab and border rules will
  fire; either override them with unconditional rules or give the same value to all four.
- **Min build:** everything this repo needs is at or below build 4095 except `sidebar_on_right` (4197). The spec's
  4107 floor covers the rest.
- **The docs have gaps.** Default uses classes and properties the page does not mention (see
  [undocumented](#things-default-uses-that-the-docs-do-not-document)). Default is the real reference.

## File format

A `.sublime-theme` file is one JSON document (comments and trailing commas are accepted; the theme files in Default
use both). It is an object with `rules` (array) and optionally `variables` (object) and `extends` (string)
([format][themes-fmt]). Since build 3179 the object form is the documented one; the page's own example still shows
a bare top-level array of rules, which is the older form. Use the object form.

```json
{
    "extends": "Areimel Base.sublime-theme",
    "variables": { "accent": "#ff4d00" },
    "rules": [
        { "class": "label_control", "color": "var(accent)" }
    ]
}
```

(`extends` is available since build 3179 per the [inheritance section][themes-inh]. The same build gates `rules` /
`variables` as a documented object key.)

### Extends and exactly how merging works

From [Inheritance][themes-inh], plus what Default shows:

| Thing | Behaviour |
|---|---|
| Rules | Final list is base rules followed by extending-theme rules. Not replaced, appended. |
| Rule overlap | No rule is ever "replaced". All matching rules apply in order; later ones override earlier ones **per property**. |
| Variables | Extending theme's variables override same-named base variables. The override applies to base rules *and* extending rules. New names are added. |
| `extends` value | Filename including extension, e.g. `"Default.sublime-theme"`. |
| Chain depth | Docs show one level. Our chain is `Kojima` -> `Areimel Base` -> `Default` (two levels). Not stated in the docs that multi-level works; **unverified here**, but it is the pattern the repo spec relies on (Rosé Pine does it). |
| Same-name files | Theme files with the same filename in different packages are merged; `Packages/User/<Name>.sublime-theme` is appended to the theme of that name ([customization][themes-cust]). Keep basenames unique. |
| Removing a rule | Impossible. Neutralise with a later rule (`opacity 0`, `texture ""`, `tint_index -1`). |

Merge consequence to design around: a conditional Default rule (for example `["selected"]` -> `layer1.opacity: 1.0`)
is only beaten by our rule if ours sets the same property later. If our base sets a property unconditionally and
we also want a state variant, put the unconditional rule first and the variant after, inside our file.

### Rules

| Key | Meaning | Source |
|---|---|---|
| `class` | Element class. Multiple space-separated names, all must be present on the element (`popup_control auto_complete_popup`). | [terminology][themes-term] |
| `attributes` | Array of strings; each must be set. Prefix `!` to require absence. `hover` is common to all elements. | [attributes][themes-attr] |
| `settings` | Filters on `.sublime-settings` values. Array of strings = boolean settings (`!name` for false). Or object `{name: bool/string/[strings]}`; an array value matches if any string equals the user's value; unset coerces to `""`. | [terminology][themes-term] |
| `parents` | Array of `{class, attributes}`, ordered **furthest to closest** ancestor. | [terminology][themes-term] |
| `platforms` | `"osx"`, `"windows"`, `"linux"`. | [terminology][themes-term] |
| anything else | Properties. | |

`settings` object example from Default: `{"file_tab_style": ["", "rounded"]}` matches the unset (empty) value too. Themes can
define their own settings keys; users toggle them in `Preferences.sublime-settings`.

`parents` matches any ancestor in order, not just the direct parent (Default uses
`[{"class": "edit_window", ...}, {"class": "tab_control", ...}]` skipping levels). The docs say "ordered from furthest
to closest" and do not explicitly say gaps are allowed; Default's usage shows they are.

### Common values

| Type | Format |
|---|---|
| Padding / margin | single int (all sides), `[h, v]`, or `[left, top, right, bottom]` ([padding][themes-pad]). Units are DIPs. |
| Font size | number (px) or `"12px"` / `"1.2rem"` string (since 4050). `rem` is based on the global `font_size` unless the element says otherwise ([font sizes][themes-font]). |
| Animation | object, see [animation](#value-animation). |

## Rule matching in practice

1. Every rule is tested against every element in file order. All matches apply.
2. Later matches override earlier ones for the properties they define; properties they omit are left alone.
3. A rule with more conditions is **not** stronger. Put specific rules after general ones in the file.
4. `settings` and `attributes` are filters, so a rule gated on `file_tab_style: "square"` never fires for
   `rounded` users. If you want your look regardless of the setting, do not gate on it.

## Property families

All elements accept `layer0.*` to `layer3.*` and `hit_test_level` ([properties][themes-props]).

### Layers (`layerN.*`)

Up to four layers, drawn bottom (`layer0`) to top (`layer3`).

| Key | Type | Notes |
|---|---|---|
| `layerN.opacity` | float 0-1 or animation object | Master opacity. A layer with opacity 0 (or the default) is not drawn, so always set `opacity` to 1.0 (Default does, e.g. `"layer0.opacity": 1.0` on every filled element). |
| `layerN.tint` | color | Fill color. With no texture it fills the element; with a texture it colors the texture (Default's `button.png`, `scroll.png`). |
| `layerN.texture` | path string or object | PNG, path relative to `Packages/`, 1x path only; `@2x`/`@3x` siblings are auto-picked ([textures][themes-tex]). `""` clears it (Default uses `"layer0.texture": ""` on `tab_connector`). Can be a keyframe object ([texture animation](#texture-animation)). |
| `layerN.inner_margin` | margin | 9-slice: the texture is cut by these four insets; corners stay fixed, edges and center stretch. |
| `layerN.draw_center` | bool | `false` skips the center cell of the 9-slice. |
| `layerN.repeat` | bool | Tile instead of stretch. |
| `hit_test_level` | float | Pixel opacity needed to count as a click. Default tabs use `0.3`. |

Paths in Default look like `"Theme - Default/common/tab_close.png"`; ours must be `"Areimel Themes/shared/assets/x.png"`.

### Texture tinting (`tint_index`, `tint_modifier`)

Some elements have a tint taken from the view's color scheme background. `tint_index` (int 0-3) picks which layer
receives it; `tint_modifier` (docs: array of four ints 0-255, RGB blended in with the 4th as strength) adjusts it
([tinting][themes-tint]). Elements listing "texture tinting properties": `tabset_control`, `tab_control`,
`tab_connector`, `auto_complete`, `scroll_bar_control`, `scroll_track_control`, `scroll_corner_control`, `puck_control`.

- Default passes CSS color strings, not four-int arrays, to `tint_modifier`: `"tint_modifier": "transparent"` and
  `"var(tabset_dark_tint_mod)"` where the variable is `color(white a(0.28))`. The docs page still describes the int array;
  treat CSS color strings as working (Default does it) but not documented.
- `"tint_index": -1` appears in Default (`scroll_bar_control` inside `switch_project_window`) and means "tint no layer".
  Not documented; evidence is Default only.
- Tabs additionally have `accent_tint_index` / `accent_tint_modifier`, which tint a layer with the color scheme's accent
  (`tab_control`, `tab_close_button`).
- **Unverified:** whether a layer with an explicit `layerN.tint` is *also* re-tinted when `tint_index` points at it.
  Default's tabs use `tint_index: 1` with textures and no explicit tint on that layer. For our tint-only tab layers
  set `tint_index` to `-1` (or to a layer we do not use) to be safe, then confirm visually.

### Value animation

Any float property (mainly opacity) can be an object ([animation][themes-anim]):

```json
"layer0.opacity": { "target": 0.5, "speed": 4.0, "interpolation": "smoothstep" }
```

`target` 0-1, `speed` >= 1.0 (larger = faster), `interpolation` `"linear"` (default) or `"smoothstep"`. Store as a variable
and reference whole (`"var(sidebar_button_opacity)"`).

### Texture animation

`layerN.texture` may be `{"keyframes": ["a.png", "b.png"], "loop": true, "frame_time": 0.0333}`. `frame_time` default
0.0333 (30 fps); `loop` defaults false. Used by Default for the folder-loading spinner.

### Margins, spacing, indents

| Property | On | Meaning |
|---|---|---|
| `content_margin` | most containers | Space around contents. On buttons and icons it **is the size** of the element. |
| `spacing` | `file_system_entry`, `vcs_status`, `icon_button_group`, `quick_panel_entry`, `auto_complete_info`, `tabset_control` (square, Default) | Pixels between child controls. |
| `min_size` | `button_control`, `status_button` | `[w, h]` minimum. |
| `row_padding` | data tables (`quick_panel`, `auto_complete`, `sidebar_tree`) | Padding per row. |
| `indent`, `indent_offset`, `indent_top_level`, `spacer_rows` | `sidebar_tree` | Tree layout. |
| `tab_height`, `tab_width`, `tab_min_width`, `tab_overlap`, `max_margin_trim` | tabs | Tab geometry. |

### Fonts and text color

On elements marked "font properties" ([font][themes-fontp]):

| Property | Notes |
|---|---|
| `font.face`, `font.size`, `font.bold`, `font.italic` | `"system"` is Default's face. |
| `color` | Text color. `fg` is a backwards-compatible alias. |
| `shadow_color`, `shadow_offset` | `[x, y]`. Default uses `[0, 1]` / `[0, -1]`; skip them for a flat look. |
| `opacity` (4073) | Multiplied into `color` and `shadow_color` alpha. |

Quick panel / auto-complete labels use **filter label properties** ([filter labels][themes-filt]): `fg`, `match_fg`, `bg`,
`selected_fg`, `selected_match_fg`, and a second, selected-row `bg` (the docs list `bg` twice, apparently one for each
state; Default's flat rows use `layer0.tint` on the row instead). Auto-complete labels also take `fg_blend` (blend those
colors onto the view's foreground).

Styled labels (`border_color`, `background_color`) are on `auto_complete_kind_name_label` and `vcs_changes_annotation`.

## Colors

### CSS syntax (build 3177+ per the docs; 3179 for most things)

From [Colors][themes-col] and [minihtml colors][minihtml-col]: named colors, `#rgb`, `#rgba`, `#rrggbb`, `#rrggbbaa`,
`rgb()/rgba()`, `hsl()/hsla()`, `hwb()` (since 3181 per the page), and `transparent`.

```json
"#ff4d00"
"rgba(255, 77, 0, 0.5)"
"hsla(0, 100%, 100%, 0.5)"
"var(--background)"
"color(var(--redish) a(0.5))"
```

(The docs example for the last one is missing its closing parenthesis; the form above is correct.)

### `color()` adjusters

Proprietary CSS color-mod implementation ([minihtml][minihtml-mod]).

| Adjuster | Meaning | Since |
|---|---|---|
| `alpha(x)` / `a(x)` | Set alpha; `a(- 80%)` subtracts, `a(+ 10%)` adds (Default uses `a(- 80%)`). | |
| `saturation()` / `s()` | HSL saturation, relative forms like `s(+ 5%)`. | 3179 |
| `lightness()` / `l()` | HSL lightness, `l(80%)` absolute or `l(- 5%)` relative. | 3179 |
| `blend(color pct)` / `blenda()` | Mix in `color` at `pct`. | |
| `min-contrast(bg ratio)` | Push the color until it has at least `ratio` contrast against `bg`. Typically 2.0-4.5. | 3181 |

Examples from Default: `color(var(--redish) min-contrast(var(sidebar_bg) 2.5))`, `color(var(--background) blend(white 72%))`,
`color(var(base_hue) s(+ 5%) l(20%))`. `var()` is only allowed as the base color or an adjuster argument of the color
function in the same way (Default passes `var(sidebar_bg)` into `min-contrast`).

### Legacy syntax (deprecated)

Arrays: `[r, g, b]`, `[r, g, b, a]` (a float 0-1; before build 3127 it was an int 0-255), `["hsl", h, s, l]` (+ alpha),
and derived colors from the global scheme: `["foreground", 0.9]` (opacity), `["foreground", "grayscale", 25]`
(desaturate), `["background", 255, 255, 255, 0.1]` (tint) ([legacy][themes-legacy]). Do not use in new themes.

### Color-scheme variables

All of these resolve from the **global** color scheme, never a per-view one ([derived colors][themes-col]):

| Variable | Since |
|---|---|
| `--background`, `--foreground` | |
| `--accent` | 3179 |
| `--redish`, `--orangish`, `--yellowish`, `--greenish`, `--bluish`, `--purplish`, `--pinkish` | |
| `--cyanish` | 3179 |

They are auto-picked from the scheme's colors, but "if a variable with one of the predefined names is set in the selected
`.sublime-color-scheme`, that value will be used" ([minihtml][minihtml-var]). So set `"redish"`, `"greenish"` etc. in our
schemes' `variables` (the CSS name `--redish` maps to the scheme variable `redish`; **check this mapping against a built
scheme**, the page names the CSS variable but not the exact scheme key).

Per-view color is exposed only through tinting properties (`tint_index`, `color_scheme_tint`, `background_modifier`).

## Textures and DPI

- PNG only, no SVG ([textures][themes-tex]).
- Reference the 1x path; add `name@2x.png`. `name@3x.png` is supported for 300%+ scales (build 3167).
- One pixel in the file = one device pixel at 1x. Dimensions in the theme are DIPs and scale automatically.
- Paths are relative to `Packages/`, so ours start `Areimel Themes/`.
- Use `inner_margin` plus a small stretchable PNG for any bar, border or pill; keep the margins equal to the fixed edge
  pixels. Tint white textures with `layerN.tint` so one asset serves every theme and mode (Default's `scroll.png`,
  `tab_close.png` are tinted this way).
- Icons (close, dirty dot, folder, fold, checkbox) have no tint-only alternative; reuse Default's PNGs by path
  (`Theme - Default/common/...`) rather than shipping copies. Check the filename exists with
  `unzip -l "/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package"`.

## Elements catalogue

Notation: **A** = attributes, **P** = properties. `Lum` = the four luminosity attributes. "Common" attributes: `hover` on
everything. Build numbers after a name are the "since" tags printed next to the item on [themes.html][themes]; absent means
the page gives none.

### Windows and title bar

| Class | Notes |
|---|---|
| `title_bar` | A: Lum. P: `fg`, `bg` (Mac 10.10+ only), `style` (4050): `"system"` (default), `"dark"` (Mac/Linux), `"light"` (Mac only). On Linux only `style` can matter, and only system/dark. |
| `window` | Not styleable; for `parents`. A: Lum (global scheme). |
| `edit_window` | Main editor window; for `parents`. Default keys its tab and border rules off this. |
| `switch_project_window` | Switch Project window; for `parents`. |

### Sidebar

| Class | A | P / notes |
|---|---|---|
| `sidebar_container` | | `content_margin` around the tree. Default fills it with `layer0.tint`. |
| `sidebar_tree` | | `indent`, `indent_offset`, `indent_top_level`, `spacer_rows`, `row_padding`, `dark_content`. |
| `tree_row` | `selectable`, `selected`, `expandable`, `expanded`; Default also uses `highlighted` | Layers for hover/selected backgrounds. Default: hover 0.3, selected 0.6, highlighted 1.0 opacity of `sidebar_row_selected`. |
| `sidebar_heading` | | font props; `case` (3179): `"upper"` (default), `"lower"`, `"title"`. |
| `file_system_entry` (3181) | `ignored`, `untracked`, `modified`, `missing`, `added`, `staged`, `deleted`, `unmerged` | `content_margin`, `spacing`. Folder variants mean "contains one or more". Use as a `parents` entry to color labels by git state. |
| `sidebar_label` | | font props. |
| `close_button` | | `content_margin` = size. Open Files "x". |
| `disclosure_button_control` | | `content_margin` = size. |
| `icon_folder`, `icon_folder_loading`, `icon_folder_dup`, `icon_file_type` | | `content_margin` = size. Do not set `layer0.texture` on `icon_file_type` (dynamic, see file icon themes). |
| `vcs_status_badge` (3181) | same git attributes as above | `content_margin` = size. Only shown when `show_git_status` is true. |

### Tabs

| Class | A | P / notes |
|---|---|---|
| `tabset_control` | Lum | tinting props; `content_margin`, `tab_overlap`, `tab_width`, `tab_min_width`, `tab_height`, `mouse_wheel_switch`. Default also uses undocumented `connector_height`, `spacing`. Its `layer0` is the strip background. |
| `tab_control` | Lum, `dirty`, `added`, `modified`, `deleted`, `selected`, `transient`, `highlighted` (4050), and 4095: `left`, `right`, `multiple`, `left_of_selected`, `left_of_hover`, `right_of_selected`, `right_of_hover`, `left_overhang`, `right_overhang` | tinting props; `content_margin` (around label), `max_margin_trim`, `accent_tint_index`, `accent_tint_modifier`. Default also sets undocumented `close_button_side`. |
| `tab_label` | `dirty`, `added`, `modified`, `deleted`, `transient` | font props. Selected/unselected color is usually set via `parents: tab_control [selected]`. |
| `tab_close_button` | | `content_margin`, `accent_tint_*`. Default swaps its texture to `tab_dirty.png` when parent `tab_control` is `dirty` and the button is not hovered. |
| `scroll_tabs_left_button`, `scroll_tabs_right_button`, `show_tabs_dropdown_button` | | `content_margin` = size. |
| `tab_connector` (4095) | `left_overhang`, `right_overhang` | tinting props. Only meaningful for rounded tabs; blank it for flat tabs. |
| `sheet_contents` (4095) | Lum, `highlighted` | `background_modifier`: a space-separated list of `color()` adjusters (e.g. `blend(var(x) 85%)`). Implements inactive sheet dimming; set to `""` to disable. |

### Quick panel and overlays

| Class | A | P / notes |
|---|---|---|
| `overlay_control` | | `content_margin`. Specializations (4050): `overlay_control goto_file`, `goto_symbol`, `goto_symbol_in_project`, `goto_line`, `goto_word`, `command_palette`. |
| `quick_panel` | | data table props (`dark_content`, `row_padding`). Layers only visible in the Switch Project window. |
| `mini_quick_panel_row` | `selected` | Non-file row. |
| `quick_panel_row` | `selected` | Goto Anything file row, also Switch Project. |
| `quick_panel_entry` (4050) | | `spacing` between label and detail lines. |
| `quick_panel_label` | | filter label props. Filenames and all mini-row text. |
| `quick_panel_path_label` | | filter label props. |
| `quick_panel_label key_binding` (4073), `quick_panel_label hint` (4073) | | filter label props, right-hand annotations. |
| `quick_panel_detail_label` (4083) | | `color`, `link_color`, `monospace_color`, `monospace_background_color`. |
| `symbol_container` (4050) | | `content_margin` around the label in Goto Symbol. |
| `kind_container` + one kind class (4050) | | `content_margin`. Kind classes: `kind_ambiguous`, `kind_keyword`, `kind_type`, `kind_function`, `kind_namespace`, `kind_navigation`, `kind_markup`, `kind_variable`, `kind_snippet`, plus (quick panel only) `kind_color_redish/orangish/yellowish/greenish/cyanish/bluish/purplish/pinkish`, `kind_color_dark`, `kind_color_light`. Shared with auto-complete: disambiguate with `parents`. |
| `kind_label` (4050) | | font props; one Unicode glyph. |
| `quick_panel_score_label` | | Obsolete. |

### Views

| Class | A | P / notes |
|---|---|---|
| `text_area_control` | Lum | Not directly styleable (color scheme controls it), use in `parents`. Default also sets undocumented `deleted_line_texture` and `background_modifier` on it. |
| `grid_layout_control` | | `border_color`, `border_size` (DIPs): the **divider between panes**. |
| `minimap_control` | | `viewport_color`, `viewport_opacity` (animatable). |
| `fold_button_control` | `expanded` | `content_margin` = size; gutter fold arrows. |
| `popup_shadow` (4075) | | Wrapper around popups, controls the shadow. |
| `popup_control html_popup` | | Show Definitions and plugin popups; scroll bar tint = the HTML doc background. |
| `popup_control annotation_popup` (4050) | | Build-result annotations. |
| `annotation_close_button` (4050) | | `content_margin` = size. |

### Auto-complete

| Class | A | P / notes |
|---|---|---|
| `popup_control auto_complete_popup` | | Container. |
| `auto_complete` | | data table props, tinting props. Tint = the active view's background. |
| `table_row` | `selected` | Row. |
| `kind_container`, `kind_label` | | As in the quick panel; use `parents: [{"class": "popup_control auto_complete_popup"}]` (or the quick panel's `overlay_control`) to separate. `rem` here is the editor font size. |
| `trigger_container` (4050) | | `content_margin` around label. |
| `auto_complete_label` | | filter label props, plus `fg_blend`. |
| `auto_complete_label auto_complete_hint` (4073) | | font props, `fg_blend`. |
| `auto_complete_detail_pane` (4050) | | `content_margin`. Holds `auto_complete_info` (`spacing`), `auto_complete_kind_name_label` (font props + styled label props), `auto_complete_details` (`font.face/size`, `color`, `link_color`, `monospace_color`, `monospace_background_color`). All 4050. |

### Panels

All are `panel_control <name>` with `content_margin`: `find_panel`, `replace_panel`, `find_in_files_panel`,
`input_panel`, `console_panel`, `output_panel`, `output_panel io_panel`, `switch_project_panel`. A bare
`panel_control` rule styles all (Default fills it with `panel_bg`).

| Class | P |
|---|---|
| `panel_grid_control` | `inside_spacing`, `outside_vspacing`, `outside_hspacing` |
| `panel_close_button` | `content_margin` = size |
| `switch_project_panel_cancel_container` | undocumented; Default fills with `status_bar_bg` |

### Status bar

| Class | A | P / notes |
|---|---|---|
| `status_bar` | `panel_visible` | `content_margin`. Fill via `layer0`. |
| `sidebar_button_control` (4050) | | `content_margin` = size. Replaced `panel_button_control` (obsolete). |
| `status_container` | | `content_margin`. |
| `status_button` | | `content_margin`, `min_size`. Indentation, syntax, encoding, line endings. |
| `vcs_status` (3181) | | `content_margin`, `spacing`; contains `vcs_branch_icon` (3181, `content_margin`) and `vcs_changes_annotation` (3181, font + styled label props). |

### Scroll bars

| Class | A | P / notes |
|---|---|---|
| `scroll_area_control` | `scrollable` (3186), `hscrollable` (3186) | `content_margin`, `overlay`, `left_shadow`/`top_shadow`/`right_shadow`/`bottom_shadow` colors and `*_shadow_size` ints. |
| `scroll_bar_control` | `dark`, `horizontal` | tinting props, `content_margin`. |
| `scroll_track_control` | `dark`, `horizontal` | tinting props. |
| `scroll_corner_control` | `dark` | tinting props. |
| `puck_control` | `dark`, `horizontal` | tinting props. Default's puck/track use `scroll.png` tinted. |

`dark` means "content is dark, use a light bar". Respect `overlay_scroll_bars` (see settings below).

### Inputs, buttons, labels, tooltips, dialogs

| Class | A | P / notes |
|---|---|---|
| `text_line_control` | | `content_margin`, `color_scheme_tint`, `color_scheme_tint_2` (tint the scheme background), tinting. Find, replace, input, quick-panel text field. Default uses `input.png` with `tint_index: 0`. This is where our `Widget - <Name>` settings/hidden scheme supply the field colors. |
| `dropdown_button_control` | `hover` | `content_margin` = size. |
| `button_control` | `pressed`, `disabled` | `min_size`, `content_margin`; layers for the face. |
| `icon_button_group` | | `spacing`. No layer support. |
| `icon_button_control` | `selected`, `left`, `right` | Toggle buttons in find panels. |
| `icon_regex`, `icon_case`, `icon_whole_word`, `icon_wrap`, `icon_in_selection`, `icon_highlight`, `icon_preserve_case`, `icon_context`, `icon_use_buffer`, `icon_use_gitignore` (4073) | | `content_margin` = size; the icon is `layer0.texture`. |
| `icon_reverse` | | Obsolete. |
| `label_control` | | font props. Panels, update window, button text, status text. Target subtypes with `parents`. |
| `title_label_control` | | font props. About window. |
| `tool_tip_control` | | `content_margin`. |
| `tool_tip_label_control` | | font props. |
| `dialog` | | Indexer status and Update windows background. |
| `progress_bar_control` | | Container. |
| `progress_gauge_control` | | `content_margin` (height of bar). |

### Things Default uses that the docs do not document

Found by diffing class and property names in Default against the docs page (observed, not specified, so they could change):

| Item | Where in Default | Meaning (inferred) |
|---|---|---|
| `link_label` | `fg` color | Links in dialogs |
| `checkbox_control`, `checkbox_box_control`, `radio_button_list_control` | checkbox/radio rules with layers `back`, `border`, `check`; attributes `checked`, `disabled`, `hover` | Checkboxes and radio buttons (Update window, plugin dialogs) |
| `switch_project_panel_cancel_container` | `layer0.tint`, `content_margin` | Cancel row in Switch Project |
| `connector_height` | `tabset_control` | Height of tab connector |
| `close_button_side` | `tab_control` | `"left"`; documented only inside the `show_tab_close_buttons_on_left` setting text |
| `deleted_line_texture` | `text_area_control` | Gutter marker for deleted lines |
| `background_modifier` on `text_area_control` | inside `text_line_control` | Dim inactive input |
| attribute `highlighted` on `tree_row` | sidebar rules | Focused row |
| `tint_index: -1` | `scroll_bar_control` | Disable tint |

## Settings the docs say themes should support

From [Settings][themes-set] (build in brackets where given):

| Setting | Effect to implement |
|---|---|
| `overlay_scroll_bars` | Semi-transparent bars; set `overlay: true` on `scroll_area_control`. |
| `always_show_minimap_viewport` | Viewport always visible on the minimap (`viewport_opacity` 1.0 vs animate on hover). |
| `bold_folder_labels` | `font.bold: true` on folder `sidebar_label` (parent `tree_row [expandable]`). |
| `mouse_wheel_switches_tabs` | Linux tab wheel; combine with `!enable_tab_scrolling` to set `mouse_wheel_switch: true` on `tabset_control`. |
| `highlight_modified_tabs` | Use together with the `dirty` attribute. |
| `show_tab_close_buttons` | Tab close buttons. |
| `show_tab_close_buttons_on_left` (4077) | Set `"close_button_side": "left"` on `tab_control`. |
| `inactive_sheet_dimming` (4095) | Dim non-`highlighted` sheets via `sheet_contents.background_modifier`. |
| `hide_tab_scrolling_buttons` (4095) | Hide tab scroll buttons. |
| `hide_new_tab_button` (4095) | Hide new-tab button. |
| `sidebar_on_right` (4197) | Sidebar on right; used to show the right-sided show-sidebar button. |
| `file_tab_style` | Not in the docs' list, but Default gates ~40 rules on it (`""`, `rounded`, `square`, `angled`). Decide whether we support it; the easy answer is to ignore it by not gating. |

Also relevant for conditions: `show_git_status` (needed for `vcs_status_badge`), `file_icon_theme` (global setting).

## Luminosity attributes

Set on `title_bar`, `window`, `tabset_control`, `tab_control`, `sheet_contents`, `text_area_control` ([luminosity][themes-lum]). Computed
from the **V (value) of the background in HSV**. Most elements use the global color scheme; **tabs and the tab background use the
color scheme of the selected view** (relevant when users set per-syntax schemes).

| Attribute | V range | Kojima examples (V = max channel / 255) |
|---|---|---|
| `file_light` | 0.60-1.00 | Ivory `#efebe0` = 0.94 |
| `file_medium` | 0.30-0.59 | |
| `file_medium_dark` | 0.10-0.29 | Charcoal raised surface `#363229` = 0.21 |
| `file_dark` | 0.00-0.09 | Charcoal editor bg `#141310` = 0.08 |

Hazard: `#1c1b17` (V=0.11) is `file_medium_dark` while `#141310` (V=0.08) is `file_dark`. Because Default branches on these four, a
dark scheme whose background drifts from 0.09 to 0.10 flips to another set of Default rules. Our unconditional overrides
make this irrelevant; keep any variant rules we add covering all four attributes.

## Build requirements

Tags are as printed on [themes.html][themes]. A tag next to a heading applies to that item; I could not confirm the
meaning of the lone `4206` tag after the file icon section (likely the `icons/` folder or same-name theme lookup).

| Build | Feature |
|---|---|
| 3127 | Opacity as float 0-1 in legacy colors |
| 3167 | `@3x` textures |
| 3177 / 3179 | CSS color syntax, `var()`, `extends`, `variables`, `color()` `s()` / `l()`, `--accent`, `--cyanish`, `sidebar_heading.case` |
| 3181 | `min-contrast()`, `hwb()`, `file_system_entry`, `vcs_status_badge`, `vcs_status`, `vcs_branch_icon`, `vcs_changes_annotation` |
| 3186 | `scrollable`, `hscrollable` |
| 4050 | `title_bar.style`, `highlighted` on tabs, `rem`/`px` font strings, `sidebar_button_control`, `overlay_control` specializations, kind containers/labels, `quick_panel_entry`, `symbol_container`, `annotation_popup`, auto-complete detail pane parts, `trigger_container` |
| 4073 | `opacity` on font props, `quick_panel_label key_binding/hint`, `auto_complete_hint`, `icon_use_gitignore` |
| 4075 | `popup_shadow` |
| 4077 | `show_tab_close_buttons_on_left` |
| 4083 | `quick_panel_detail_label` |
| 4095 | Tab attributes `left/right/multiple/*_of_*/*_overhang`, `tab_connector`, `sheet_contents`, `inactive_sheet_dimming`, `hide_tab_scrolling_buttons`, `hide_new_tab_button` |
| 4197 | `sidebar_on_right` |
| 4206 | Tagged on the File Icon Themes section (see note above) |

The repo's 4107 minimum includes everything except `sidebar_on_right`; it is a visual nicety, so gate on it only if we
add a right-hand sidebar button rule.

## Worked examples

### Flat square tab, 2px underline on the selected tab

Goal: no rounded corners, no textures from Default, raised-surface fill on the selected tab, a 2px accent line at the
bottom of the selected tab only.

Plan: kill every Default texture on layers 0-3, then use layers as flat fills. A tint-only layer always fills the **whole**
element, so a bottom stripe cannot come from a tint-only layer by itself. Two options:

1. **Pure tint, underline as a separate stripe via margin trick (preferred, no assets).** Not available: `inner_margin`
   is documented for textures only, so slicing a texture-less fill is **unverified**. Do not rely on it.
2. **One tiny asset (recommended).** A white PNG, `tab_underline.png`, 1 px wide by 4 px tall: top 2 rows fully
   transparent, bottom 2 rows opaque white (plus `@2x` 2x8 with 4 and 4 rows, `@3x` 3x12 with 6 and 6). With
   `inner_margin` `[0, 0, 0, 2]` the bottom 2 rows stay fixed and the rest stretches, and `layerN.tint` colors it.
   Slice behaviour with a zero left/right margin is **unverified**; if the stretch looks wrong use `[1, 0, 1, 2]` and a
   3-px-wide texture.

```json
{
    "variables": {
        "tab_strip_bg":    "#141310",
        "tab_unselected":  "transparent",
        "tab_selected_bg": "#1c1b17",
        "tab_accent":      "#ff4d00",
        "tab_text":        "#aaa596",
        "tab_text_active": "#efebe0"
    },
    "rules": [
        // strip background, ignoring file_tab_style
        { "class": "tabset_control", "layer0.tint": "var(tab_strip_bg)", "layer0.opacity": 1.0,
          "tab_overlap": 0, "tab_height": 32, "content_margin": 0, "spacing": 0 },
        // no connector pieces between tabs
        { "class": "tab_connector", "layer0.texture": "", "layer0.opacity": 0.0 },

        // the tab: blank everything Default put on layers 0-3
        { "class": "tab_control",
          "layer0.texture": "", "layer0.tint": "transparent", "layer0.opacity": 0.0,
          "layer1.texture": "", "layer1.tint": "var(tab_selected_bg)", "layer1.opacity": 0.0,
          "layer2.texture": "", "layer2.opacity": 0.0,   // Default's modified "pinstripe" lives here
          "layer3.texture": "", "layer3.opacity": 0.0,   // Default's divider
          "tint_index": -1, "tint_modifier": "transparent",
          "content_margin": [14, 3, 9, 4], "hit_test_level": 0.3 },

        // selected: raised fill on layer1, underline stripe on layer2
        { "class": "tab_control", "attributes": ["selected"], "layer1.opacity": 1.0,
          "layer2.texture": "Areimel Themes/shared/assets/tab_underline.png",
          "layer2.inner_margin": [0, 0, 0, 2],
          "layer2.tint": "var(tab_accent)", "layer2.opacity": 1.0 },
        // hover on an unselected tab: faint fill only
        { "class": "tab_control", "attributes": ["!selected", "hover"], "layer1.opacity": 0.5 },

        { "class": "tab_label", "color": "var(tab_text)", "opacity": 1.0 },
        { "class": "tab_label", "parents": [{"class": "tab_control", "attributes": ["selected"]}],
          "color": "var(tab_text_active)" }
    ]
}
```

Notes:
- Our `tab_control` rule has no `settings` gate, so it overrides Default's `rounded`, `square` and `angled` variants
  alike. Default's `selected` rule (`layer1.opacity: 1.0`) and its `!selected` animation come earlier in the chain,
  so ours win.
- The `selected` rule must come after the generic `tab_control` rule in our file.
- Default's modified indicator lives on `layer2` (pinstripe, driven by `highlight_modified_tabs` and `dirty`) and in the
  close button texture `tab_dirty.png`. Because we reuse `layer2` for the underline, express the modified dot via
  `tab_close_button` (texture `tab_dirty.png`, orange `layer0.tint`) instead of the layer. Our
  selected rule above overrides `layer2.texture`, which is the point.
- Dirty-tab rules in Default have conditions `settings: {highlight_modified_tabs: true}` and `attributes: [dirty]`
  and set `layer2.opacity` to 0.6-1.0; those come before ours, but our unconditional `layer2.opacity: 0.0` also wins over
  them, and our selected rule sets it back to 1.0. If we want the underline only on selected tabs and not on dirty-but-unselected
  ones, this is correct.
- The tab color-scheme tint in Default is applied through `tint_index: 1`; here we set `-1` to leave the tint out.
  **Unverified** that `-1` fully disables tinting for a layer that also has an explicit `layerN.tint`; check visually.

### 1px divider between panes

```json
{ "class": "grid_layout_control", "border_color": "var(divider)", "border_size": 1 }
```

- This is the whole job; `grid_layout_control` is the element drawn between view groups ([views][themes-views]).
- Default sets `border_size: 2` and then four luminosity-keyed `border_color` rules (via `parents: edit_window [file_*]`),
  all earlier in the chain than ours, so our single unconditional rule overrides all five.
- The sidebar edge and the tab/panel edges are not covered by this element. A sidebar separator needs a layer on
  `sidebar_container` (for example a 1px-wide asset on `layer1` with `inner_margin`, again slice behaviour unverified),
  or simply a different background color between sidebar and editor.

## Links

- [Sublime Text: Themes][themes] (the primary source; every build tag here comes from it)
- [Sublime Text: minihtml reference][minihtml] (`color()` function, `min-contrast`, predefined `--background` etc.)
- Shipped reference implementation (local):
  `unzip -p "/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package" "Default.sublime-theme"`
- Community docs at <https://docs.sublimetext.io/>: reachable, but no theme reference page was found there
  (`/reference/themes/` returned 404 on 2026-12-07). Not used.

[themes]: https://www.sublimetext.com/docs/themes.html
[themes-fmt]: https://www.sublimetext.com/docs/themes.html#format
[themes-term]: https://www.sublimetext.com/docs/themes.html#terminology
[themes-spec]: https://www.sublimetext.com/docs/themes.html#specificity
[themes-tex]: https://www.sublimetext.com/docs/themes.html#texture-images
[themes-pad]: https://www.sublimetext.com/docs/themes.html#padding-margins
[themes-inh]: https://www.sublimetext.com/docs/themes.html#inheritance
[themes-var]: https://www.sublimetext.com/docs/themes.html#variables
[themes-col]: https://www.sublimetext.com/docs/themes.html#colors
[themes-legacy]: https://www.sublimetext.com/docs/themes.html#legacy-color-syntax
[themes-font]: https://www.sublimetext.com/docs/themes.html#font-sizes
[themes-attr]: https://www.sublimetext.com/docs/themes.html#attributes
[themes-lum]: https://www.sublimetext.com/docs/themes.html#luminosity
[themes-set]: https://www.sublimetext.com/docs/themes.html#settings
[themes-props]: https://www.sublimetext.com/docs/themes.html#properties
[themes-anim]: https://www.sublimetext.com/docs/themes.html#value-animation
[themes-tint]: https://www.sublimetext.com/docs/themes.html#texture-tinting-properties
[themes-fontp]: https://www.sublimetext.com/docs/themes.html#font-properties
[themes-filt]: https://www.sublimetext.com/docs/themes.html#filter-label-properties
[themes-views]: https://www.sublimetext.com/docs/themes.html#views
[themes-cust]: https://www.sublimetext.com/docs/themes.html#customization
[minihtml]: https://www.sublimetext.com/docs/minihtml.html
[minihtml-col]: https://www.sublimetext.com/docs/minihtml.html#colors
[minihtml-mod]: https://www.sublimetext.com/docs/minihtml.html#color-mod-function-proprietary
[minihtml-var]: https://www.sublimetext.com/docs/minihtml.html#predefined-variables
