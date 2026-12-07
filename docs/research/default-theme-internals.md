# Sublime's shipped Default theme: internals for extenders

Notes taken from **Sublime Text build 4215** (snap), read from
`/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package` (a zip). Line numbers below refer
to `Default.sublime-theme` in that build (2526 lines; variables at 3-199, rules at 201-2525). Everything here was read
from the files; statements that are inference rather than observation are marked "(inferred)".

## What matters for this repo

- `Areimel Base.sublime-theme` extends `Default.sublime-theme`. Default's rules run first; ours run after and win.
  There is no specificity, so to change a Default value you must repeat the rule's `class` (and the same
  `settings`/`attributes`/`parents` if you want to beat a narrower rule) later in the file.
- Default is **variable-driven for colors but hard-coded for geometry and textures**. Almost every texture path, every
  margin, tab height, tab overlap, spacing, opacity target and most `white`/`black` tints are literals. Variables only
  cover colors, font sizes, a few animated opacities and the tab tint strengths.
- Tabs are the hard part. Rounded tabs are four stacked textures; the **square** style (`"file_tab_style": "square"`)
  has no layer0/layer1 texture at all (only highlight and divider textures on layer2/layer3), so it is the natural
  starting point for flat square tabs. `file_tab_style` is a user setting; the theme cannot force it, so the base must
  style every variant that a user might pick, or document that square is required.
- Colors that follow the color scheme (`var(--background)`, `--bluish`, ...) are used for tab-bar backgrounds, grid
  borders, kind badges, VCS colors, annotation close buttons and checkbox/radio accents. Colors that are fixed
  (`white`, `black`, `#a6a6a6`, `#555`) are in checkboxes, tool tips, scroll tracks, fold buttons and the kind badges.
- Luminosity attributes `file_dark`, `file_medium_dark`, `file_medium`, `file_light` are set by Sublime from the color
  scheme's background. 56 lines of Default reference them. A theme that sets its own tab-bar colors must set them for
  all four, or only the ones its schemes can produce.
- Shadows: there are no drop-shadow rules except `popup_shadow` (gated by the `popup_shadows` setting, per platform)
  and text `shadow_color`/`shadow_offset` pairs on labels. Tab "shadows" are baked into textures (`tab_shadow.png`,
  `tab.png`).
- `Default Dark.sublime-theme` is only 95 lines: it extends Default, overrides ~60 variables and adds one rule
  (`title_bar` style `dark`). It adds no textures or structural rules.
- `Adaptive.sublime-theme` does **not** extend Default (it has no `extends`; it is a 2874-line standalone file that
  reuses `Theme - Default/common/*.png`). It keys on parent class `window` where Default keys on `edit_window`.

## 1. Variables defined in Default.sublime-theme

"Dark" is `Default Dark.sublime-theme`. "same" means Dark does not redefine it (it still changes if something it
references changes, because variables resolve lazily through the extends chain; evidence: Dark redefines only
`base_tint`, yet `icon_tint`, defined as `var(base_tint)` in Default, turns white).
`var(--x)` values are color-scheme variables (section 3).

### Fonts and base palette

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `font_face` | `system` | Font for every label, tab label, quick panel, tool tip, sidebar | same |
| `font_size_sm` | 11 | Tab labels, quick panel path/hint/key-binding labels, tool tips, status bar labels | same |
| `font_size` | 12 | `sidebar_label`, `label_control` | same |
| `font_size_lg` | 13 | `sidebar_heading`, `quick_panel_label`, text inputs in overlays and switch-project, `kind_label` in quick panel | same |
| `font_size_title` | 24 | `title_label_control` (dialog titles) | same |
| `base_hue` | `hsl(215, 10%, 50%)` | Seed color; most surface variables are `color(var(base_hue) l(N%))` | same value |
| `base_tint` | `black` | Seed for icon/shape tints, progress track | `white` |
| `ui_bg` | `color(var(base_hue) l(93%))` | `popup_control`, default for `sidebar_bg`, `switch_project_bg`, `dialog_bg` | `l(20%)` |
| `text_fg` | `hsl(0,0%,25%)` | Source of `label_color`, `status_bar_label_color`, `tool_tip_fg` | `hsl(0,0%,85%)` |
| `link_fg` | `hsl(215,45%,40%)` | `link_label`, quick panel detail link color | `hsl(215,45%,65%)` |
| `label_color` | `var(text_fg)` | `label_control`, `title_label_control`, `button_label_color` | same |
| `icon_tint` | `var(base_tint)` | Folder icons, file-type icons, sidebar button, find-panel icons | same (follows `base_tint`) |
| `shape_tint` | `var(base_tint)` | Disclosure arrows, panel close, dropdown button, `sidebar_button_tint` base | same (follows) |
| `icon_opacity` | animated 0.5 | Find-panel icon resting opacity | same |
| `icon_hover_opacity` | animated 0.9 | Find-panel icon hover opacity | same |

### Buttons, scroll bars, tooltips

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `button_bg` | `base_hue l(95%)` | `button_control` tint | `l(30%)` |
| `button_label_color` | `var(label_color)` | Label inside `button_control` | same |
| `button_label_shadow` | `color(white a(0.5))` | Label shadow (1px down) | `transparent` |
| `scroll_bar_bg` | `hsl(0,0%,30%)` | Track tint (opacity 0.1) | same |
| `scroll_bar_puck_bg` | `hsl(0,0%,30%)` | Puck tint | same |
| `scroll_bar_dark_bg` | `white` | Track tint when track has `dark` attribute | same |
| `scroll_bar_puck_dark_bg` | `white` | Puck tint when `dark` | same |
| `tool_tip_bg` | `white` | `tool_tip_control` fill | same |
| `tool_tip_fg` | `var(text_fg)` | Tool tip text | `hsl(0,0%,25%)` (pinned so it stays dark on white) |

### Sidebar

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `sidebar_bg` | `var(ui_bg)` | `sidebar_container` fill; background used for `min-contrast` of VCS colors | `l(15%)` |
| `sidebar_row_selected` | `base_hue l(80%)` | `tree_row` tint at 0.3 (hover), 0.6 (selected), 1.0 (highlighted) | `l(25%)` |
| `sidebar_heading` | `hsl(0,0%,50%)` | Heading text | `hsl(0,0%,90%)` |
| `sidebar_heading_shadow` | `color(white a(0.36))` | Heading shadow | `transparent` |
| `sidebar_label` | `hsl(0,0%,20%)` | Row label | `hsl(0,0%,80%)` |
| `sidebar_label_selected` | `hsl(0,0%,5%)` | Label in highlighted row | `hsl(0,0%,90%)` |
| `sidebar_label_ignored` | `hsl(0,0%,60%)` | Label of git-ignored entries (set via `color`, see gotchas) | `hsl(0,0%,50%)` |
| `sidebar_button_tint` | `color(var(shape_tint) a(40%))` | Open-files close button tint | same |
| `sidebar_button_new_tint` | `--greenish` min-contrast 2.5 on `sidebar_bg` | Close button, `added` | same |
| `sidebar_button_modified_tint` | `color(var(shape_tint) a(40%))` | Close button, `modified` | same |
| `sidebar_button_deleted_tint` | `--redish` min-contrast 2.5 | Close button, `deleted` | same |
| `sidebar_button_opacity` | animated 0.3 | Disclosure arrow rest | same |
| `sidebar_button_hover_opacity` | animated 0.5 | Disclosure arrow hover | same |
| `sidebar_close_button_opacity` | animated 0.7 | Open-files close rest | same |
| `sidebar_close_button_hover_opacity` | animated 1.0 | Open-files close hover | same |
| `sidebar_scroll_bar_bg` | `base_hue s(+5%) l(20%)` | Sidebar and **overlay** scroll track tint | `var(scroll_bar_dark_bg)` (white) |
| `sidebar_scroll_bar_puck_bg` | `base_hue s(+5%) l(30%)` | Sidebar and overlay puck tint | `var(scroll_bar_puck_dark_bg)` |
| `vcs_untracked` | `grey` | Sidebar badge | same |
| `vcs_modified` / `vcs_staged` | `--bluish` min-contrast 2.5 on `sidebar_bg` | Badge colors | same |
| `vcs_missing` / `vcs_deleted` | `--redish` min-contrast 2.5 | Badge colors | same |
| `vcs_added` | `--greenish` min-contrast 2.5 | Badge color | same |
| `vcs_unmerged` | `--orangish` min-contrast 2.5 | Badge color | same |

### Panels, dialogs, progress, switch-project

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `switch_project_bg` | `var(ui_bg)` | Switch-project window panel and its scroll bar | same |
| `panel_bg` | `base_hue l(80%)` | `panel_control` (find, replace, console, goto panels) | `var(ui_bg)` |
| `progress_bar_bg` | `color(var(base_tint) a(0.06))` | Progress track | same (follows tint) |
| `progress_bar_fg` | `base_hue l(70%)` | Progress gauge | `l(40%)` |
| `dialog_bg` | `var(ui_bg)` | `dialog` fill | same |
| `dialog_button_bg` | `base_hue l(70%)` | `button_control` inside `dialog` | `l(50%)` |
| `icon_button_highlight` | `base_hue l(90%)` | Selected find-option toggle background | `l(30%)` |

### Tab bar, tabs, sheets

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `tabset_button_opacity` | animated 0.6 | Scroll-left/right and dropdown buttons | same |
| `tabset_new_tab_button_opacity` | animated 0.3 | New-tab "+" | same |
| `tabset_button_hover_opacity` | animated 0.8 | Those buttons on hover | same |
| `tabset_button_light_tint` | `color(black a(0.5))` | Tab-bar buttons under `file_light` | same |
| `tabset_dark_bg` | `--background blend(white 72%)` | Tab bar fill when `file_dark`; also tab `layer0.tint`, grid border | `blend(white 80%)` |
| `tabset_medium_dark_bg` | `--background blend(white 68%)` | Same, `file_medium_dark` | `blend(white 85%)` |
| `tabset_medium_bg` | `--background blend(black 64%)` | Same, `file_medium` | `blend(black 75%)` |
| `tabset_light_bg` | `--background blend(black 75%)` | Same, `file_light` | `blend(black 80%)` |
| `tabset_dark_tint_mod` | `color(white a(0.28))` | Angled tab bar `tint_modifier`; seed of unused `file_tab_selected_*_tint` | `a(0.20)` |
| `tabset_medium_dark_tint_mod` | `color(white a(0.32))` | Same | `a(0.15)` |
| `tabset_medium_tint_mod` | `color(black a(0.36))` | Same | `a(0.25)` |
| `tabset_light_tint_mod` | `color(black a(0.25))` | Same | `a(0.20)` |
| `file_tab_angled_unselected_{dark,medium_dark,medium,light}_tint` | white a.12 / white a.12 / black a.18 / black a.12 | Unselected tab fill, **angled only** | a.07 / a.07 / a.13 / a.12 |
| `file_tab_selected_{dark,medium_dark,medium,light}_tint` | derived from `tabset_*_tint_mod` with alpha reduced | **Defined but never referenced** in Default | same |
| `file_tab_angled_unselected_label_color` (+ `_medium_`, `_light_`) | gray 60 / 75 / 45 | Unselected tab text, angled only | same |
| `file_tab_angled_unselected_label_shadow` (+ `_medium_`, `_light_`) | black a.25 / black a.12 / white a.25 | Angled tab text shadow | all `transparent` |
| `file_tab_unselected_label_color` | `white` | Unselected tab text (square/rounded); fades via opacity 0.7 | same |
| `file_tab_unselected_light_label_color` | `hsl(0,0%,20%)` | Same under `file_light` | same |
| `file_tab_selected_label_color` | `white` | Selected tab text; also hover on unselected | same |
| `file_tab_selected_light_label_color` | `hsl(0,0%,20%)` | Same under `file_light` | same |
| `file_tab_highlight_new_tint` / `_deleted_tint` | `--greenish` / `--redish` | Tab layer2 tint for `added`/`deleted` | same |
| `file_tab_close_dark_tint` | `color(white a(50%))` | Tab close icon | same |
| `file_tab_close_dark_new_tint` / `_deleted_tint` | `--greenish` / `--redish` | Close icon, `added`/`deleted` | same |
| `file_tab_close_dark_modified_tint` | `color(white a(50%))` | Close icon, `modified` | same |
| `file_tab_close_light_tint` | `color(black a(0.5))` | Close icon under `file_light` | same |
| `file_tab_close_light_new_tint` / `_deleted_tint` | `--greenish` / `--redish` | Light variants | same |
| `file_tab_close_light_modified_tint` | `color(black a(50%))` | Light variant | same |
| `file_tab_close_opacity` | animated 0.5 | Close icon, unselected tab | same |
| `file_tab_close_hover_opacity` | animated 0.9 | Hovered close icon, unselected tab | same |
| `file_tab_close_selected_opacity` | animated 0.8 | Close icon, selected tab | same |
| `file_tab_close_selected_hover_opacity` | animated 1 | Hovered, selected tab | same |
| `sheet_dark_modifier` | `blend(var(tabset_dark_bg) 80%)` | `sheet_contents` `background_modifier` for unfocused sheets when `inactive_sheet_dimming` | same (but `tabset_dark_bg` changes) |
| `sheet_medium_dark_modifier` | `blend(var(tabset_medium_dark_bg) 85%)` | Same | same |
| `sheet_medium_modifier` | `blend(var(tabset_medium_bg) 85%)` | Same | same |
| `sheet_light_modifier` | `blend(var(tabset_light_bg) 85%)` | Same | same |
| `text_widget_dark_modifier` | `l(- 5%)` | Unfocused find/replace text area background | same |
| `text_widget_light_modifier` | `l(- 5%)` | Same under `file_light` | same |

### Quick panel, overlays, minimap

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `overlay_bg` | `base_hue l(90%)` | `overlay_control`, `quick_panel`, kind-badge contrast base | `var(ui_bg)` |
| `quick_panel_label_color` | `base_hue l(30%)` | Row label | `l(75%)` |
| `quick_panel_path_label_color` | `l(50%)` | Path label | `l(65%)` |
| `quick_panel_matched_label_color` | `black` | Fuzzy-match chars in label | `l(90%)` |
| `quick_panel_matched_path_label_color` | `l(40%)` | Match chars in path | `l(80%)` |
| `quick_panel_selected_row_bg` | `l(80%)` | Selected row fill (opacity 1) | `l(30%)` |
| `quick_panel_selected_label_color` | `l(20%)` | Label in selected row | `l(80%)` |
| `quick_panel_selected_path_label_color` | `l(40%)` | Path in selected row | `l(70%)` |
| `quick_panel_selected_matched_label_color` | `var(quick_panel_matched_label_color)` | Match chars in selected row | same |
| `quick_panel_selected_matched_path_label_color` | `l(30%)` | Same, path | `l(80%)` |
| `quick_panel_link_color` | `var(link_fg)` | Detail pane links | same |
| `viewport_always_visible_color` | `hsla(0,0%,50%,0.18)` | Minimap viewport box, `always_show_minimap_viewport` | same |
| `viewport_hide_show_color` | `hsla(0,0%,50%,0.25)` | Minimap viewport, hover-only mode | same |

### Auto-complete and kinds

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `auto_complete_bg_dark_tint` / `_light_tint` | white a.05 / black a.05 | `auto_complete` `tint_modifier` (tint_index 0 = scheme background) | same |
| `auto_complete_selected_row_dark_tint` / `_light_tint` | white a.2 / black a.15 | Selected `table_row` | same |
| `auto_complete_text_dark_tint` / `_light_tint` | white a.18 / black a.18 | Match highlight in `auto_complete_label` (text itself is transparent + `fg_blend`) | same |
| `auto_complete_detail_pane_dark_tint` / `_light_tint` | black a.1 / white a.1 | Detail pane `tint_modifier` | same |
| `auto_complete_detail_panel_mono_dark_bg` / `_light_bg` | white a.12 / black a.08 | Monospace span background in details | same |
| `kind_function_color` | `--redish` | Function badge | same |
| `kind_keyword_color` | `--pinkish` | Keyword badge | same |
| `kind_markup_color` | `--orangish` | Markup badge | same |
| `kind_namespace_color` | `--bluish` | Namespace badge | same |
| `kind_navigation_color` | `--yellowish` | Navigation badge | same |
| `kind_snippet_color` | `--greenish` | Snippet badge | same |
| `kind_type_color` | `--purplish` | Type badge | same |
| `kind_variable_color` | `--cyanish` | Variable badge | same |
| `kind_name_label_border_color` | `color(var(--accent) a(0.8))` | Outline on `auto_complete_kind_name_label` | same |

### Status bar, radios, checkboxes

| Name | Default value | Controls | Dark |
|---|---|---|---|
| `status_bar_bg` | `base_hue l(80%)` | `status_bar` fill; `switch_project_panel_cancel_container` | `var(ui_bg)` |
| `status_bar_label_color` | `var(text_fg)` | Status text; branch/annotation colors derive from it | same |
| `status_bar_icon_tint` | `color(var(status_bar_label_color) a(0.8))` | VCS branch icon | same |
| `status_bar_label_shadow` | `color(white a(0.18))` | Status text shadow | `transparent` |
| `radio_back` | `white` | Radio disc | `var(--background)` |
| `radio_border-unselected` | `#a6a6a6` | Radio ring | same |
| `radio_selected` | `--bluish l(- 10%)` | Radio dot | `var(--bluish)` |
| `radio_border-selected` | `--bluish l(- 10%)` | Ring when hover/checked | `var(--bluish)` |
| `checkbox_back` | `white` | Box fill | `var(--background)` |
| `checkbox_border-unselected` | `#a6a6a6` | Box border | same |
| `checkbox_selected` | `--bluish l(- 10%)` | Check mark | `var(--bluish)` |
| `checkbox_border-selected` | `--bluish l(- 10%)` | Border when checked | `var(--bluish)` |
| `checkbox-disabled` | `#a6a6a6` | Disabled mark | same |

Note: `checkbox-disabled` uses a hyphen, the others use `checkbox_`.

## 2. Rule structure by UI area

Rules apply in file order, later wins. "Hard-coded" means a literal in the rule, not a variable: an extending theme
must override it with its own later rule. Textures live in `Theme - Default/common/` (section 4).

| Area | Lines | Classes styled | Variable-driven | Hard-coded (override needed) |
|---|---|---|---|---|
| Title bar | 204-206 | `title_bar` | none | `style: "light"` only. No `bg`/`fg` here (Adaptive sets those under `themed_title_bar`) |
| Sidebar container and tree | 207-277 | `sidebar_container`, `sidebar_tree`, `tree_row`, `sidebar_heading`, `sidebar_label` (+ `bold_folder_labels` setting) | `sidebar_bg`, `sidebar_row_selected`, label/heading colors and shadow | `row_padding [16,3,4,3]` (Windows `[16,2,4,2]`), `indent 12`, `indent_offset 13`, `spacer_rows true`, row opacities 0.0/0.3/0.6/1.0, heading `font.bold`, shadow offset `[0,1]` |
| Open-files close, disclosure, folder icons | 278-388 | `close_button` (attrs `hover`, `dirty`, `added`, `modified`, `deleted`), `disclosure_button_control` (`expanded`, `hover`), `icon_folder`, `icon_folder_loading`, `icon_folder_dup`, `icon_file_type` | tints via `sidebar_button_*`, `shape_tint`, `icon_tint` | all textures, `content_margin`s, `layer0.opacity` 0.3/0.5 on folder/file icons |
| VCS badges | 389-462 | `file_system_entry` (attrs `untracked`, `modified`, `missing`, `staged`, `added`, `deleted`, `unmerged`, `ignored`), `vcs_status_badge`, `sidebar_label` in ignored entry | `vcs_*` | textures, `content_margin 6`, `!overlay_scroll_bars` margin tweak |
| Tab set (bar) | 464-544 | `tabset_control`; settings `file_tab_style` (`""`/`rounded`, `angled`, `square`), `mouse_wheel_switches_tabs`, `enable_tab_scrolling`; parents `edit_window` luminosity | `tabset_*_bg`, `tabset_*_tint_mod` | `tab_height` 34 base, 32 rounded and square; `tab_overlap` 10 rounded, 16 angled, **1 square**; `connector_height 2` (rounded, square); `spacing 5` (square) |
| Tab connector | 545-564 | `tab_connector` (`left_overhang`, `right_overhang`) | tint comes from `tint_index 0` | Rounded-only textures with `inner_margin 12`; no rule for square or angled |
| Tabs: base per style | 566-620 | `tab_control` | none | **Rounded** (566-586): 4 textures, `inner_margin 12/7`, `content_margin [16,5,11,4]`. **Square** (587-602): *no* `layer0`/`layer1` texture, `layer2` = `tab_square_highlight`, `layer3` = `tab_square_divider` (`inner_margin 2`), `content_margin [14,3,9,4]`. **Angled** (603-620): `tab_shadow` @0.2, `tab`, `tab_highlight`, `inner_margin 19`, `content_margin [26,8,22,4]`. All: `hit_test_level 0.3`, `tint_index 1`, `accent_tint_index 2` |
| Tabs: background | 621-727 | `tab_control` | `file_tab_angled_unselected_*_tint` (angled only); `tabset_*_bg` for layer0 | `layer0.opacity 0` when selected (rounded only), `layer1` opacity 1.0 selected / 0.0 unselected / 0.6 hover (0.4 on `file_light`), animated at speed 5; overhang textures for first/last selected tab (rounded only) |
| Tabs: modified highlight | 728-791 | `tab_control` with `dirty`, `added`, `deleted`; settings `highlight_modified_tabs` | `file_tab_highlight_new_tint`, `_deleted_tint` | `layer2.opacity` 0.6/0.8/1.0; pinstripe textures for dirty unselected rounded and square |
| Tabs: dividers | 792-890 | `tab_control` with `left`, `right`, `left_of_selected`, `right_of_selected`, `left_of_hover`, `right_of_hover`, `highlighted`, `selected`, `hover` | `layer3.tint` = `file_tab_unselected_light_label_color` under `file_light` | divider textures (`*_divider`, `_left`, `_right`), opacity 0.3 between idle tabs. Dividers are layer3 in the **label color** (white by default), not a border |
| Tabs: border | 891-933 | `tab_control` angled only | none | `tab_border`/`tab_border_gradient` textures, `layer3.tint "black"`, opacities 0.05-0.2 |
| Tab labels | 934-1035 | `tab_label` (`transient` italic), parents `tab_control`/`edit_window` | label color variables | `font.size` via var, opacity 0.7 unselected, 1.0 hover/selected; angled `shadow_offset [0,-1]`/`[0,1]` |
| Tab close button | 1036-1117 | `tab_close_button`; settings `show_tab_close_buttons`, `show_tab_close_buttons_on_left` | `file_tab_close_*` | `tab_close` / `tab_dirty` textures, `content_margin [10,9]`, tab `content_margin` for left-side close and no-close |
| Tab scroll, new tab, dropdown | 1135-1233 | `scroll_tabs_left_button`, `scroll_tabs_right_button`, `new_tab_button`, `show_tabs_dropdown_button`; settings `hide_tab_scrolling_buttons`, `hide_new_tab_button`, `enable_tab_scrolling` | `tabset_button_*` opacity, `tabset_button_light_tint` | textures and margins; icons are not tinted for dark (uses engine default, white-ish) |
| Sheets | 1235-1275 | `sheet_contents`; settings `inactive_sheet_dimming`, `file_tab_style` | `sheet_*_modifier` | none significant |
| Quick panel and overlay | 1277-1351 | `overlay_control`, `quick_panel`, `mini_quick_panel_row`, `quick_panel_row`, `quick_panel_entry`, `quick_panel_label`, `quick_panel_path_label`, `quick_panel_detail_label`, `quick_panel_label hint`/`key_binding` | all colors | `row_padding [6,4,6,4]`, `content_margin 4` on overlay, `spacing 1`, hint italic 0.8 alpha |
| Views (splits, minimap, fold) | 1353-1418 | `grid_layout_control`, `minimap_control`, `fold_button_control` | `--background`, `tabset_*_bg` for grid border, viewport colors | `border_size 2`; fold arrow `layer0.tint white` / `black` under `text_area_control file_light` |
| Popup shadow and popup | 1419-1453 | `popup_shadow` (per platform linux/osx/windows, setting `popup_shadows`), `popup_control` | `ui_bg` | shadow textures and inner margins (linux `[24,20,24,28]`) |
| Auto-complete | 1454-1560, 1842-1886 | `auto_complete`, `scroll_bar_control` in `auto_complete_popup`, `table_row`, `auto_complete_label`, `auto_complete_hint`, `symbol_container`, `trigger_container`, `auto_complete_detail_pane`, `auto_complete_info`, `auto_complete_kind_name_label`, `auto_complete_details` | `auto_complete_*` tints, `kind_*` | `row_padding 0`, `fg_blend`, margins, `spacing 8`, font sizes `1.1rem`/`0.9rem` |
| Kind badges | 1515-1841 | `kind_container`, `kind_label` x many (`kind_function`... `kind_color_*`) | `kind_*_color`; `--background`; `overlay_bg` for contrast | layer0 opacity 0.5, layer1 0.1; literals `white`, `black`, `#555` for `kind_color_dark/light`; rem font sizes |
| Annotation close | 1887-1898 | `annotation_close_button` | `--foreground` | texture, opacity 0.8/1.0 |
| Panels | 1900-1935 | `panel_control`, `switch_project_panel_cancel_container`, `panel_grid_control`, `panel_close_button` | `panel_bg`, `switch_project_bg`, `status_bar_bg`, `shape_tint` | `content_margin 2`, grid spacings 4, close margins 8 |
| Dialogs and progress | 1937-1953 | `dialog`, `progress_bar_control`, `progress_gauge_control` | `dialog_bg`, `progress_bar_bg`, `progress_bar_fg` | `content_margin [0,6]` on gauge |
| Scroll bars | 1955-2083 | `scroll_area_control` (`overlay_scroll_bars`), `scroll_bar_control`, `scroll_track_control`, `puck_control`, `scroll_corner_control`; parents `sidebar_container`, `switch_project_window`, `overlay_control`, `popup_control auto_complete_popup`; attrs `dark`, `horizontal`, `hover` | `scroll_bar_*`, `sidebar_scroll_bar_*`, `switch_project_bg` | `scroll.png` / `scroll_horiz.png` with `inner_margin 2` (rounded ends), track opacity 0.1, puck 0.2 -> 0.6 hover, `content_margin`s, sidebar and overlay bar `layer0.opacity 0` |
| Text inputs | 2085-2139 | `text_line_control`, `text_area_control` (`deleted_line_texture`; dimmed when unfocused), `dropdown_button_control` | `text_widget_*_modifier`, `shape_tint` | `input.png` (12x12, `inner_margin 4`, rounded corners), `tint_index 0`, `content_margin 4`, `font.face "system"` literal in overlay/switch-project |
| Buttons, icon toggles | 2141-2357 | `button_control` (`hover`, `pressed`, `disabled`, in `dialog`), `icon_button_group`, `icon_button_control` (`selected`), `icon_regex`, `icon_case`, `icon_whole_word`, `icon_wrap`, `icon_in_selection`, `icon_highlight`, `icon_preserve_case`, `icon_context`, `icon_use_buffer`, `icon_use_gitignore` | `button_bg`, `dialog_button_bg`, `icon_button_highlight`, `icon_tint`, `icon_*opacity` | `button.png` (rounded, `inner_margin 4`), `min_size [80,18]`, `content_margin [10,4]`, opacities 0.6/0.8/1.0/0.3, selected icon 0.9 |
| Labels, links, tool tips | 2359-2404 | `label_control`, `title_label_control`, `link_label`, `tool_tip_control`, `tool_tip_label_control` | colors and sizes | `content_margin [8,3,8,3]` on tool tip; button label `shadow_offset [0,1]` |
| Status bar | 2406-2465 | `status_bar`, `sidebar_button_control` (setting `sidebar_on_right`), `status_container`, `status_button`, `label_control` in `status_bar`, `vcs_status`, `vcs_branch_icon`, `vcs_changes_annotation` | `status_bar_*`, `icon_tint` | margins, `min_size [80,0]`, annotation `font.size 9` |
| Checkboxes | 2467-2493 | `checkbox_box_control`, parents `checkbox_control` (`checked`, `disabled`) | `checkbox_*` | three textures, `content_margin [13,13,0,0]`, opacity 0/1 |
| Radio buttons | 2495-2524 | `radio_button_list_control`, `checkbox_box_control` under it | `radio_*` | textures, `spacing 4`; hover re-tints the ring |

Not styled by Default at all: there is no rule for `window`/`edit_window` backgrounds, `title_bar` colors, a divider
between sidebar and editor, or the scroll-bar-less minimap fill. Those come from engine defaults and the color scheme.

## 3. Luminosity attributes and color-scheme variables

Sublime sets one of `file_dark`, `file_medium_dark`, `file_medium`, `file_light` on windows, tab sets, tabs, sheets,
auto-complete and text areas based on the active view's background (Sublime's description; the exact thresholds are not
in the theme files). Default tests them in two ways: as `attributes` on the element, or as `parents` entries on
`edit_window`, `tab_control`, `auto_complete`, `text_area_control`.

| What | Lines | Dark / medium-dark / medium / light handling |
|---|---|---|
| Tab bar tint (angled) | 497-520 | four rules, each a `tint_modifier` variable |
| Tab bar fill (rounded, square) | 521-544 | `layer0.tint` = `tabset_*_bg` for each of four |
| Tab fill layer0 (rounded, square) | 654-677 | same four `tabset_*_bg` |
| Unselected tab tint (angled) | 621-645 | four `file_tab_angled_unselected_*_tint` |
| Unselected tab hover opacity | 708-713 | `file_light` gets 0.4 instead of 0.6 |
| Dirty highlight opacity (angled) | 738-746 | `file_light` 0.8, others 0.6 |
| Divider tint | 793-798 | only `file_light` switches to `file_tab_unselected_light_label_color` |
| Border (angled) | 892-933 | per level texture, tint and opacity |
| Tab labels | 951-1035 | `file_light` uses `*_light_label_color` (square/rounded and angled); angled also has a `file_medium` color |
| Tab close buttons | 1055-1117 | `file_light` uses `file_tab_close_light_*` |
| Tab bar buttons (scroll, new tab, dropdown) | 1150-1228 | only `file_light` re-tints to `tabset_button_light_tint`; other three use the texture's own color |
| Sheet dimming | 1240-1275 | four rules, `sheet_*_modifier` |
| Grid border | 1359-1378 | four rules, `border_color` = `tabset_*_bg` |
| Fold arrows | 1414-1418 | `file_light` text area: black tint instead of white |
| Auto-complete | 1455-1465, 1490-1498, 1507-1514, 1537-1559, 1857-1886 | two-way: `file_light` vs everything else, via `*_dark_tint` / `*_light_tint` |
| Unfocused text widget | 2119-2127 | `file_light` uses `text_widget_light_modifier` |

Medium-dark and medium are only distinguished in the tab bar, tab borders and sheet dimming. Everywhere else the
split is `file_light` against the rest.

Color-scheme variables used by Default (all come from the active `.sublime-color-scheme`; `--greenish` and kin are
derived by Sublime from the scheme's palette if the scheme does not set them (inferred)):

| Variable | Used for | Lines |
|---|---|---|
| `var(--background)` | `tabset_*_bg` blends (83-89), grid border (1356), kind container layer0 tint (1520) | 83-89, 1356, 1520 |
| `var(--foreground)` | `annotation_close_button` tint | 1891 |
| `var(--redish)`, `--orangish`, `--yellowish`, `--greenish`, `--cyanish`, `--bluish`, `--purplish`, `--pinkish` | VCS, tab highlight and close tints, kind badges, checkbox/radio selected | 38-50, 113-123, 171-178, 190-198, 1733-1819 |
| `var(--accent)` | kind name label border | 180 |
| `min-contrast(var(sidebar_bg) 2.5)` / `min-contrast(var(overlay_bg) 2.5)` | VCS colors; kind labels in quick panel | 38-56, 1590-1730 |

Because tab-bar and grid colors derive from `--background` by `blend(white|black N%)`, a theme that wants a fixed
tab-bar color has to replace those variables (or the `layer0.tint` and `border_color` rules) with literal colors.

## 4. Texture catalogue

Reference as `"Theme - Default/common/<name>.png"`. Every file has `@2x` and `@3x` siblings in `common/` (100 files
each); `adaptive/` has `@1.25x`/`@1.5x`/`@2x` for some. Sizes are 1x pixels. The "Rule" column gives the class using
it in Default (Adaptive reuses nearly all of them).

### Tabs

| File | Size | Rule |
|---|---|---|
| `tab_rounded`, `tab_rounded_inverse`, `tab_rounded_highlight`, `tab_rounded_pinstripe` | 42x32 | rounded `tab_control` layers 1, 0, 2, dirty-unselected layer2 (inner margin 12) |
| `tab_rounded_left_overhang`, `tab_rounded_right_overhang` | 42x32 | selected first/last rounded tab |
| `tab_rounded_divider`, `_left`, `_right` | 14x32 | rounded layer3 dividers |
| `tab_connector_rounded_left_overhang`, `_right_overhang` | 37x2 | `tab_connector` |
| `tab_square_highlight` | 2x32 | square layer2 (modified/new/deleted highlight) |
| `tab_square_pinstripe` | 2x32 | square dirty-unselected layer2 |
| `tab_square_divider`, `_left`, `_right` | 4x30 | square layer3 dividers (inner margin `[2,0,2,0]`) |
| `tab`, `tab_highlight`, `tab_shadow` | 42x34 | angled layers 1, 2, 0 |
| `tab_border`, `tab_border_gradient` | 42x34 | angled layer3 |
| `tab_close`, `tab_dirty` | 20x18 | `tab_close_button` |
| `tab_scroll_left`, `tab_scroll_right`, `new_tab`, `tab_dropdown` | 21x24 / 24x24 | tab bar buttons |

The `tab_square_*` files are the only tab textures with square geometry. Reusable as-is for flat tabs: the three
`tab_square_divider*`, `tab_square_highlight`, `tab_square_pinstripe`, `tab_close`, `tab_dirty` and the tab bar
buttons. I did not decode pixel contents (no image library available), so the exact look of the divider and highlight
files is unverified; render them before relying on them.

### Controls and chrome

| File | Size | Rule |
|---|---|---|
| `button` | 12x12 | `button_control` (rounded rect, inner margin 4) |
| `input` | 12x12 | `text_line_control` (rounded rect) |
| `icon_button_highlight` | 12x12 | `icon_button_control` (selected toggle) |
| `scroll`, `scroll_horiz` | 7x14 / 14x7 | track and puck, rounded ends |
| `checkbox_back`, `_border`, `_check`, `_disabled` | 13x13 | `checkbox_box_control` layers |
| `radio_button_back`, `_border`, `_on` | 13x13 | radio layers |
| `dropdown_button` | 18x16 | `dropdown_button_control` |
| `panel_close` | 16x16 | `panel_close_button` |
| `sidebar_button`, `sidebar_button_right` | 20x22 | status bar sidebar toggle |
| `branch` | 12x22 | `vcs_branch_icon` |
| `icon_regex`, `_case_sensitive`, `_whole_word`, `_wrap`, `_in_selection`, `_highlight_matches`, `_preserve_case`, `_context`, `_use_buffer`, `_use_gitignore` | 28x22 | find panel toggles |
| `disclosure_expanded`, `disclosure_unexpanded` | 16x16 | sidebar tree arrows |
| `fold_closed`, `fold_opened` | 16x16 | gutter fold buttons (`fold_button_control`) |
| `deleted_line_indicator` | 8x8 | `text_area_control.deleted_line_texture` |
| `open_file_close`, `open_file_dirty` | 16x16 | sidebar open files; reused for `annotation_close_button` |

### Sidebar icons, VCS, shadows

| File | Size | Rule |
|---|---|---|
| `folder_closed`, `folder_open`, `symlink` | 18x16 | `icon_folder`, `icon_folder_dup` |
| `folder_loading_01` ... `_20` | 18x16 | `icon_folder_loading` keyframes at 0.08 s |
| `status_modified`, `status_staged`, `status_unmerged`, `status_untracked` | 12x12 | `vcs_status_badge` |
| `linux_shadow`, `mac_shadow` | 88x88 | `popup_shadow` (9-slice, `draw_center false`) |
| `windows_shadow` | 70x70 | `popup_shadow` on Windows |

### Present but unused by Default rules

`bookmark`, `broken_image`, `circle`, `dot`, `fold`, `fold_large`, `label`, `warning` (no reference in Default or
Adaptive; they are probably used by the engine or by plugins/minihtml via `res://Packages/Theme - Default/common/...`
(inferred)). `footer_divider` (16x2) is used only by Adaptive (`panel_control`, `adaptive_dividers`), as a
9-slice 1px line with `draw_center false`; it is a ready-made 1px divider texture.

### Other folders

- `adaptive/`: `menu-bg`, `win7-*`, `win8-*`, `win10-*` window-button and corner images for the themed title bar on
  Windows. No rule in Default or Adaptive `.sublime-theme` references them; the engine appears to load them by name
  when `themed_title_bar` is on (inferred). Irrelevant on Linux.
- `fallback/`: `folder_closed`, `symlink`, `folder_loading_01`...`20` (1x and `@2x` only). Not referenced by any
  rule; likely engine fallbacks when the theme does not supply the folder icons (inferred).
- `icons/`: `file_type_{binary,css,default,image,markup,source,text}` at 1x/2x/3x. `icon_file_type` rules in
  Default (384-388) set only tint, opacity and margin; the texture is picked by the engine from the file's syntax
  (inferred), so a theme only controls the tint. Adaptive tints them white (0.5), black (0.4) for light.

## 5. Widget settings and hidden color schemes

Sublime's single-line inputs (find, replace, goto, quick panel input, console) are small text views that load a
settings file named `Widget - <Theme name>.sublime-settings`, where `<Theme name>` is the active theme file's basename
without extension. In build 4215:

- `Widget - Default.sublime-settings`: `color_scheme: "Widget - Default.hidden-color-scheme"`, `draw_shadows: false`,
  `caret_extra_top: 1`, `caret_extra_bottom: 1`.
- `Widget - Default Dark.sublime-settings`: same, pointing at the dark scheme.
- `Widget - Adaptive.sublime-settings`: only `draw_shadows: false`. No color scheme, so widgets use the editor's
  active scheme, which fits Adaptive's "follow the scheme" idea.

The `.hidden-color-scheme` files are ordinary color schemes with the hidden extension so they do not appear in the
scheme picker. `Widget - Default.hidden-color-scheme` ("Sublime Widgets", light): foreground `#222`, background
white, caret 80% dark, selection 20% dark, bracket contents stippled underline; rules for comment, keyword/storage,
`support.constant`, `keyword.operator`, constant, string, escape, punctuation. `Widget - Default Dark.hidden-color-scheme`
("Sublime Widgets Dark") is the dark equivalent: foreground `hsl(0,0%,90%)`, background `hsl(215,10%,30%)`, caret
orange.

For this repo: the widget background must match the panel/overlay background our theme paints around it, because the
text view draws its own `background`. `input.png` (via `text_line_control`) is tinted with `tint_index 0`, the
scheme background, so a theme with its own `Widget - <Name>.sublime-settings` and scheme will control both the field
fill and the surrounding rounded texture. The settings file is looked up by theme name, so each `.sublime-theme` in
this repo that has a different look needs its own `Widget - <Name>` pair; a theme that extends ours does not inherit
ours automatically (inferred from the name-based lookup; verify in the app).

## 6. Gotchas for extenders

1. **Tab style is a user setting.** Rules are conditioned on `file_tab_style`; the empty string `""` and `rounded`
   share rules (`["", "rounded"]`). The default style when unset is rounded. If our base styles only `square`, anyone
   who has not set `"file_tab_style": "square"` gets Default's rounded tabs with our colors. Style `""`, `rounded`,
   `square` and `angled` separately, or ship a documented setting.
2. **Square tabs have no layer0/layer1 texture in Default**, so those layers draw as plain fills (inferred from the
   missing `layer0.texture`/`layer1.texture` in the square rule at 587-602). Rounded corners come only from
   `tab_rounded*.png` and the overhang files, which apply to `["", "rounded"]`. Do not set any rounded texture on
   square tabs.
3. **Rounded textures re-appear through state rules.** Overhang textures (714-727) and `tab_rounded_pinstripe`
   (764-771) are keyed on `["", "rounded"]`; they are safe if you only style square. But `tab_connector` rules for
   left/right overhang (551-564) also only match rounded; square keeps `connector_height 2`, so a 2px band under the
   tabs remains. Set `connector_height` to 0 if it must go.
4. **Square tab geometry is hard-coded**: `tab_height 32`, `tab_overlap 1`, `spacing 5` (rules 484-491), content
   margin `[14,3,9,4]`. Square still has a 1px overlap and 5px spacing; override all three for a continuous strip.
5. **Square dividers are textures, not borders.** `tab_square_divider*` is 4x30 (shorter than the 32px tab) tinted in
   the tab *label color* (white, or dark gray under `file_light`), drawn at opacity 0.3 between idle tabs and 1.0 next
   to the selected/hovered tab (rules 845-890, see opacity logic). For a 1px divider you need a custom texture (or
   `footer_divider.png` as a 9-slice line), and you must replace the layer3 rules for all of `left`, `right`,
   `left_of_selected`, `right_of_selected`, `left_of_hover`, `right_of_hover`, and the `!highlighted` fallback, or
   your texture will be mixed with Default's.
6. **Hover and selected fills are layer1 opacity animations** (700-713), not color rules. Unselected: opacity 0 ->
   0.6 on hover (0.4 on `file_light`). Colors come from `tint_index 1`, which the engine takes from the scheme (inferred;
   no `layer1.tint` is set in Default). To pin a color, set `layer1.tint` on `tab_control` and keep the opacity rules.
7. **Selected tab hides layer0** only for rounded (rule 680-685). For square, layer0 stays at 1.0 with
   `tabset_*_bg` tint, so selected and unselected tabs share the bar color unless layer1 is a different tint.
8. **Shadows.** `popup_shadow` is gated by the `popup_shadows` setting and platform; to remove, set
   `layer0.opacity` to 0 and `content_margin` to 0 in a later `popup_shadow` rule (one per platform if you want the
   rule to apply everywhere, or omit `platforms`). `tab_shadow.png` is angled only. Text shadows
   (`shadow_color`/`shadow_offset`) are on `sidebar_heading`, `label_control` in buttons and status bar, and angled
   tab labels; the variables `*_shadow` can be set to `transparent`, as Default Dark does. Remember that the `Widget -`
   settings files also carry `draw_shadows`.
9. **Hard-coded tints that ignore variables**: `layer3.tint "black"` on angled borders (892-906), `fold_button_control`
   `white`/`black` (1400, 1417), `kind_container` `layer1.tint white/black` (1522-1558), `kind_color_dark/light`
   (1823-1840, `#555`), `tool_tip_bg white` and `scroll_bar_dark_bg white` (variables, but light-themed defaults),
   `layer0.tint "white"` fold icon. A dark theme with a non-white tool tip, or a warm light theme where white fold
   arrows disappear on ivory, needs its own rules.
10. **Rounded textures hide in non-tab controls.** `button.png`, `input.png`, `scroll.png` and `scroll_horiz.png`
    are rounded rectangles with 4px/2px inner margins; `checkbox_*` and `radio_button_*` are fixed shapes (radio is
    round). For square corners use a flat 12x12 single-color PNG with `inner_margin` and reuse the same rule keys, or
    set `layer0.texture` to a custom asset. Opacity animations stay as in Default unless overridden.
11. **1px dividers are not in Default.** There is no separator rule between sidebar/tabs/editor/status bar; the
    only divider-like texture is `footer_divider.png` (used by Adaptive for panel and status bar when the
    `adaptive_dividers` setting is true; Adaptive rules 1940-1985, 2700-2740). Add a `layer1` on `status_bar`,
    `panel_control` and `sidebar_container` yourself (set `layer1.draw_center false`, `inner_margin [0,1,0,1]`).
12. **`--background` blends make tab bars depend on the scheme.** `tabset_*_bg` are computed from the active scheme's
    background; with two modes per theme, set these variables per mode, or replace them with literals, or tab bars
    will drift from the palette.
13. **Dark vs light need both.** Default has hard-coded white defaults (`tool_tip_bg`, checkbox/radio back,
    `scroll_bar_dark_bg`, `file_tab_*_label_color`) and Default Dark overrides many. If our base extends Default but
    ships a dark and a light variant, each variant must set `base_tint`, `ui_bg`, `text_fg`, `panel_bg`,
    `overlay_bg`, `status_bar_bg`, `tool_tip_*`, checkbox/radio colors, and the sidebar scroll variables.
14. **`sidebar_scroll_bar_*` also drive overlay (quick panel) scroll bars** (2074-2083); `sidebar_label_ignored` is set
    through the key `color`, while other labels use `fg`, so check which key a rule takes (459-462).
15. **Unused variable**: `file_tab_selected_*_tint` do nothing. Do not define them expecting an effect.
16. **Variable syntax limits.** `var()` as a whole value is fine; arithmetic-style modifiers (`a(- 80%)`, `l(+ 5%)`)
    are used inside `color(...)`. Animated values are objects `{ "target", "speed", "interpolation" }` and cannot be
    used inside `color()`.
17. **Class strings with spaces are descendant-style compound classes**: `"overlay_control kind_info"`,
    `"popup_control auto_complete_popup"`, `"kind_container kind_function"`, `"quick_panel_label hint"`.
18. **`extends` is by file basename** (Default Dark uses `"extends": "Default.sublime-theme"`), so keep our own
    basenames unique and never reuse a shipped name.

## Links

- Theme spec and repo conventions: `/home/alec/code_projects/desktop-app-projects/sublime-text-themes/CLAUDE.md`,
  `docs/superpowers/specs/2026-12-07-sublime-themes-design.md`
- Source package (build 4215): `/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package`
  (read with `unzip -p "<package>" "Default.sublime-theme"`)
- Sublime Text docs, themes: https://www.sublimetext.com/docs/themes.html
- Sublime Text docs, color schemes: https://www.sublimetext.com/docs/color_schemes.html
- Sublime Text docs, settings (`file_tab_style`, `popup_shadows`, `highlight_modified_tabs`, `themed_title_bar`):
  https://www.sublimetext.com/docs/settings.html
- Sublime Text changelog (build notes): `/snap/sublime-text/current/opt/sublime_text/changelog.txt`
