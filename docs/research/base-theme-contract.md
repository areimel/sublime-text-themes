# Areimel Base: variable contract

How to add a UI theme to this package. Read with `shared/Areimel Base.sublime-theme` open.

## The model

```
<theme>/<Name>.sublime-theme  ->  shared/Areimel Base.sublime-theme  ->  Default.sublime-theme (shipped)
   (variables only)                 (contract + re-pointing + rules)
```

A theme file is `"extends": "Areimel Base.sublime-theme"` plus a `variables` object, as in
`kojima/Kojima.sublime-theme`. Variables set in an extending theme also apply to the rules of the themes it
extends, so overriding `accent` recolors the tab underline, the modified dot, checkboxes and so on.

Base does three things:

1. **Defines the semantic variables** below, with neutral dark-grey defaults, so Base works as a theme on its own.
2. **Re-points Default's own variables** (`ui_bg`, `sidebar_*`, `quick_panel_*`, `vcs_*`, `file_tab_*`,
   `auto_complete_*`, `radio_*`, `checkbox_*` ...) at the semantic ones. Where Default has a light variable
   and a dark variable (`file_tab_close_light_tint` / `_dark_tint`, `auto_complete_bg_light_tint` / `_dark_tint`,
   `tabset_light_bg` ... `tabset_dark_bg`) both get the same value. The UI therefore does not change with the
   color scheme's luminosity bucket (`file_light`, `file_medium`, `file_medium_dark`, `file_dark`).
3. **Appends rules** for what Default hard-codes, such as rounded textures, shadows, per-style tab geometry,
   label opacity, and white or black literals. These rules come after Default's, and later rules win.

**Do not** reference Default's variables (`ui_bg`, `sidebar_bg` ...) from a theme file. Override the semantic
variable instead. If a theme needs a knob the contract lacks, add it to Base with a default (see "Extending the
contract").

## Semantic variables

Every theme should set all the **color** variables, `title_bar_style` and `dark_content`, even when a value
matches the default. Both files of a pair (dark and light) must override the same set of names.

### Colors

| Variable | Used for | Base default |
|---|---|---|
| `bg` | Editor background as the UI sees it: the tab strip, unselected tabs, checkbox and radio backgrounds. **Set it to the companion color scheme's `background`.** | `#1e1e1e` |
| `surface` | Raised chrome: sidebar, panels (find, console), status bar, command palette, popups, auto-complete, tooltips, dialogs, the title bar, the selected tab, hovered tabs | `#252526` |
| `fill` | Selected rows (sidebar, palette, auto-complete), buttons, active find toggles, progress track, mono code background in auto-complete details. Sidebar hover uses it at 60% | `#333333` |
| `fill_hover` | Hover on a `fill`: buttons, a selected sidebar row under the mouse | `#3d3d3d` |
| `rule` | Every 1px hairline (sidebar edge, under the tab strip, top of panels and status bar, split-group border) and every control border (inputs, buttons, palette, popups, tooltips); pressed button | `#3c3c3c` |
| `text` | Primary text; selected and hovered labels; icons, disclosure arrows and the panel close button (as `base_tint`) | `#e2e2e2` |
| `text_muted` | Quiet labels: sidebar files and headings, unselected tabs, status bar, palette paths; tab close icons; tab strip buttons; fold arrows; scroll pucks; minimap viewport; unchecked checkbox border | `#a3a3a3` |
| `accent` | **Markers only:** selected-tab underline, the unsaved dot (tabs and Open Files), the 2px marker on the sidebar row of the open file, the underline under active find toggles, checked checkbox/radio, progress bar fill | `#5c9ae6` |
| `accent_text` | Accent used as text, so it must reach 4.5:1 on `surface`: match letters in the palette and auto-complete, function and keyword kind badges | `#5c9ae6` |
| `on_accent` | A glyph drawn on an `accent` fill (the check mark or dot of a checked checkbox or radio) | `#1e1e1e` |
| `error` | Git deleted/missing badge; deleted-file tints on tabs and Open Files | `#e06c6c` |
| `green` | Git added/untracked badge; new-file tints | `#93bf7f` |
| `yellow` | Git modified badge; navigation kind badge | `#d9b45f` |
| `blue` | Links; git staged badge; type and namespace kind badges | `#7fa8d9` |
| `purple` | Git unmerged badge; markup kind badge | `#b48ed9` |

Values may be any Sublime color (`#rrggbb`, `hsl()`, `color(var(x) a(0.5))` ...) or `var(--background)` etc.
from the color scheme.

### Type, geometry, mode

| Variable | Type | Meaning | Default |
|---|---|---|---|
| `font_face` | string | UI font (also the palette input; Default hard-coded `"system"` there) | `"system"` |
| `font_size_sm` / `font_size` / `font_size_lg` / `font_size_title` | number | Tabs and status bar / sidebar and labels / palette and sidebar headings / dialog titles | 11 / 12 / 13 / 24 |
| `tab_height` | number (DIPs) | Tab strip height, whatever the `file_tab_style` setting | 32 |
| `tab_underline_margin` | array `[0, 0, 0, N]` | 9-slice margin of the selected-tab underline. **N is the underline thickness in DIPs.** It is an array because `var()` can't be used inside an array | `[0, 0, 0, 2]` |
| `rule_size` | number (DIPs) | Border between split editor groups (`grid_layout_control.border_size`). The other hairlines are fixed at 1 DIP (see limits) | 1 |
| `title_bar_style` | `"dark"` / `"light"` | `title_bar.style` (GTK/macOS window decoration variant) | `"dark"` |
| `dark_content` | bool | `dark_content` of the sidebar tree and the quick panel. Use `true` for dark themes | `true` |

## House style (what the rules enforce)

- **Flat, no shadows.** `popup_shadow` is disabled whatever the `popup_shadows` setting says. Text shadows are
  `transparent`. Button, input and scroll textures are replaced by tint-only layers.
- **Square tabs regardless of `file_tab_style`** (`""`, `rounded`, `square`, `angled` all look the same).
  Layers: layer0 = `bg` (opaque, so the whole tab is clickable), layer1 = `surface` (selected; fades in on hover),
  layer2 = `accent` underline of `tab_underline_margin` (selected; 50% on the selected tab of an unfocused group
  and on unsaved unselected tabs when `highlight_modified_tabs` is on), layer3 = 1px `rule` bottom line under
  unselected tabs, so the strip's hairline runs unbroken. `tab_overlap`, `spacing` and `connector_height` are 0.
  `tint_index` and `accent_tint_index` are -1, so the scheme's background and accent do not tint tabs.
- **Hairlines** in `rule`: right edge of the sidebar (left edge with `sidebar_on_right`), under the tab strip,
  top of panels, top of the status bar, between split groups. There are also 1px borders around the palette,
  popups, tooltips, inputs and buttons.
- **Labels** are `text_muted`; selected or hovered rows and tabs use `text`.
- **Accent** is used only for the markers listed under `accent`.
- **Command palette:** flat rows, `fill` on the selected row, `accent_text` on match letters.
- **Scroll bars:** no track, and a square puck in `text_muted` at Default's opacities (0.2, or 0.6 on hover).
- **Title bar:** `surface` background and `text` title when the `themed_title_bar` setting is on.

All hairlines, borders and underlines use one texture, `Areimel Themes/shared/assets/solid.png` (a solid white
square at 1x, 2x and 3x). It is drawn as a 9-slice with `draw_center: false`, so only the edges named by
`inner_margin` (`[left, top, right, bottom]`) are drawn, at that thickness in DIPs.
Everything else reuses Default's icons by path (`Theme - Default/common/...`).

## Editor background: theme `bg` vs `var(--background)`

The text area always paints the **color scheme's** background; a theme cannot change it. What the theme controls
is the chrome around the editor: the tab strip, the selected tab, split borders and auto-complete. Base paints
this chrome from **`bg`, not from `var(--background)`**, so the tab strip, the `surface` tab and the hairlines
are exact palette colors in every luminosity bucket. Default's scheme-derived blends (`tabset_*_bg`) are
re-pointed to `bg`.

Consequences:

- Set `bg` equal to the companion scheme's background (Kojima: `#141310` / `#efebe0`). Then the editor and the
  strip are seamless.
- If a user pairs the theme with an unrelated color scheme, the tab strip keeps the theme's `bg` and may not match
  the editor. A theme that should follow any scheme can set `"bg": "var(--background)"` instead. That is valid,
  but `surface`, `fill` and the others then need to be colors that work against unknown backgrounds.
- **Inactive-sheet dimming becomes a no-op.** Default dims with `blend(var(tabset_*_bg) N%)`, and that is now
  a blend of `bg` into the editor's own background. This is intended (flat look).
- Auto-complete uses `surface`: its `tint_modifier` variables are `surface` at full alpha, which replaces the
  scheme background.

Inputs (find panel, palette field) are text views. Their background comes from the theme's
`Widget - <Name>.sublime-settings` / `.hidden-color-scheme`, not from this file. Base keeps `text_line_control`
on `tint_index 0` so the field frame matches the widget scheme, and adds a 1px `rule` border. Each theme
needs its own widget pair, named after the theme file.

## Adding a theme

1. Create `<folder>/<Name>.sublime-theme` and `<folder>/<Name> <Light|Dark>.sublime-theme`, each with only
   `"extends": "Areimel Base.sublime-theme"` and `variables`. Copy `kojima/Kojima.sublime-theme` as a template.
   **Basenames are global across packages; make them unique.**
2. Set every color variable plus `title_bar_style` and `dark_content`, with the same keys in both files.
3. Check contrast: `text` and `text_muted` against `bg`, `surface` and `fill` at 4.5:1 or more; `accent_text`
   against `surface` and `fill` (palette match letters on the selected row) at 4.5:1 or more.
4. Add the widget pair and the color schemes; `bg` must equal the scheme's `background`.
5. Run `python3 tools/validate.py`.

## Extending the contract

- Before adding a variable, check whether an existing semantic role fits.
- Add a new variable to section 1 of Base with a default that looks right in the neutral palette. Wire it into
  the re-pointing (section 2) or into a rule (section 3). Then document it in the table above.
- A `var()` must be the whole value, or the base color inside `color(...)`. It cannot be inside an array or
  part of a string, which is why `tab_underline_margin` is a whole array.
- Rules have no specificity. A new rule must come **after** every Default rule it overrides, and after any Base rule
  that sets the same keys for a broader match. Re-state the variants that Base's broad rules would otherwise
  flatten; for example, Base repeats the close-button `content_margin` variants after the base tab rule.

## Known limits

- Hairline thickness (other than the split border and the tab underline) is fixed at 1 DIP. Making it variable
  would need array variables per edge (`[0, 0, N, 0]` ...).
- `layerN.inner_margin` for the tab underline is resolved through `var()`. A whole-value array variable is
  allowed by the docs, but check it in the app.
- Tab `highlighted` is taken to mean "selected tab of the focused group" (build 4050 attribute). If it does not
  behave that way, the "dim underline in an unfocused group" rule is the one to remove.
- Kind badges in auto-complete keep Default's `kind_container` layer tints (`white` / `black` at low opacity).
  These are subtle and were left alone on purpose.
