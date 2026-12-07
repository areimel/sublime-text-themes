# Prior art: how established Sublime Text theme packages are built

Researched 2026-12-07 by reading the actual repo trees and raw files through the GitHub API and raw.githubusercontent.com. Stars, push dates and tags are as of that day. Anything not read directly is marked "uncertain".

## What matters for this repo

- **Rosé Pine is the closest match to our plan, and it is confirmed.** A full dark base theme `extends: "Default.sublime-theme"`, and the other variants `extends` the base. The official docs state that the extending theme's variables override the base's, and that the override also affects the base's rules ([themes docs, Inheritance](https://www.sublimetext.com/docs/themes.html)). We can rely on this.
- **Rosé Pine's variants do not stay small.** The Dawn and Moon files are about 168 lines each: they re-list the whole variable set and have `"rules": []`. We can do better with override-only files, since the docs say that is enough. Why Rosé Pine re-lists everything is uncertain; it may just be a leftover from its template.
- **A hidden base theme is a proven pattern.** `mauroreisvieira/github-sublime-theme` ships `Github.hidden-theme` (about 2,100 lines, 276 rules, itself `extends: "Adaptive.sublime-theme"`) and eight small `.sublime-theme` variants that `extends: "Github.hidden-theme"`. This probably answers the spec's open question about hiding "Areimel Base" from the picker. Whether the picker really hides it was not tested; it is a strong hint, not proof.
- **Only ayu and Material (the largest packages) write the whole UI from scratch.** They use hundreds of own PNGs and a build script. Rosé Pine and GitHub extend Default or Adaptive and reuse Default's textures. For one author with no build step, extending Default is the right call.
- **Color schemes are always duplicated per variant.** No package avoids it. They either generate it (Catppuccin: Whiskers template; Rosé Pine: `@rose-pine/build`; ayu and Material: TypeScript or gulp) or copy it by hand. Our hand-written files plus a parity validator is a sane alternative.
- **Most "popular" ports are color-scheme only.** Dracula, Nord and Catppuccin ship no UI theme. Catppuccin's README tells users to select `Adaptive`.

## Comparison table

| Package | UI themes | Color schemes | UI approach | Variant sharing | Own PNGs | Maintained? |
|---|---|---|---|---|---|---|
| [ayu](https://github.com/dempfi/ayu) | 3 (dark, mirage, light) | 3 | From scratch, no `extends` (root is a rule array) | TypeScript templates generate every file | about 210 in `assets/`, about 338 in `icons/` | Yes. v6.2.1, pushed 2026-10-08, 4.4k stars |
| [Rosé Pine](https://github.com/rose-pine/sublime-text) | 3 | 3 | Extends Default | Variant `extends` base; scheme from `template.sublime-color-scheme` via npx | 25 in `images/` plus about 450 `file_type_*` in `theme/` | Light. Tag 0.1.4, pushed 2025-11-05, 32 stars |
| [Catppuccin](https://github.com/catppuccin/sublime-text) | 0 | 4 (Latte, Frappe, Macchiato, Mocha) | None; user selects Adaptive | Whiskers `.tera` template generates `build/*.sublime-color-scheme` | none | Yes. v2.3.0, pushed 2026-02-23 |
| [Dracula](https://github.com/dracula/sublime) | 0 | 1 (`.tmTheme`, XML) | None | n/a | only README screenshots | Quiet. v1.4.3, pushed 2025-06-24 |
| [Nord](https://github.com/nordtheme/sublime-text) | 0 | 1 (`.sublime-color-scheme`) | None | n/a | none | Dormant. Last push 2023-05-03 (`develop`) |
| [Material Theme](https://github.com/SublimeText/material-theme) | 4 (Default, Darker, Lighter, Palenight) | 4 `.tmTheme` | From scratch, ST3-era | gulp plus YAML sources generate everything | about 3,287 PNGs in `assets/`, `icons/` | No. README says it is unmaintained and a mirror; last push 2023-12 |
| [GitHub theme](https://github.com/mauroreisvieira/github-sublime-theme) | 8 | 9 | Extends a hidden theme that extends Adaptive | One `.hidden-theme` plus variable-only variants; TypeScript generates color schemes | 4 in `assets/` (previews only, export-ignored) | Yes. Tag 4070-3.0.6, pushed 2026-06-15, 207 stars |
| [rsms/sublime-theme](https://github.com/rsms/sublime-theme) | 1 adaptive | 4 | Extends Adaptive; variables only | One theme; plugin switches the color scheme | 10 in `img/` | Pushed 2025-12-16 |

## Package notes

### ayu (dempfi)

- **Layout.** Root holds `ayu-dark/-light/-mirage.sublime-theme` and `.sublime-color-scheme`. It also holds `widgets/Widget - ayu-*.stTheme` plus `.sublime-settings`, `Preferences.sublime-settings`, `ayu.skins`, `Icons.py`, `activation.py`, `Default.sublime-commands`, `messages/` (about 50 release notes) and `src/` ([tree](https://github.com/dempfi/ayu)).
- **Build.** `npm run build` runs `tsx src/build.ts`. It loops over `['light','dark','mirage']` and calls `templates.ui`, `templates.syntax` and `templates.widget` with palette objects from the `ayu` npm package ([build.ts](https://raw.githubusercontent.com/dempfi/ayu/master/src/build.ts)). Output is JSON via `JSON.stringify(..., null, '\t')`, so the generated `.sublime-theme` has no comments. The UI template is 1,608 lines ([ui.ts](https://raw.githubusercontent.com/dempfi/ayu/master/src/templates/ui.ts)).
- **From scratch.** Each generated theme is a plain array of rules with no `extends`. Its textures are all `ayu/assets/*.png`, so the folder name `ayu` is load-bearing, like ours. Two commented-out blocks reference Default's `tab_connector_*` textures.
- **Custom settings.** `Preferences.sublime-settings` exposes `ui_native_titlebar`, `ui_separator` and `ui_wide_scrollbars`. These are used as rule-level `"settings"` guards, for example `"settings": ["ui_separator"]` appears 10 times in `ui.ts`. It also guards on Sublime's own settings: `overlay_scroll_bars`, `show_tab_close_buttons`, `bold_folder_labels`, `highlight_modified_tabs`.
- **Activation.** `ayu.skins` maps a skin name to `{color_scheme, theme}`. `activation.py` plus `Default.sublime-commands` add an "ayu: Activate theme" command with live preview.
- **Packaging.** The `.gitattributes` file returned 404 (none). `dependencies.json` is empty, `messages.json` shows release notes on install and upgrade. The `.supports-a-file-icon-customization` marker file opts in to the AFileIcon package.
- **Status.** The most active in this list.

### Rosé Pine

Repo layout, from the git tree ([rose-pine/sublime-text](https://github.com/rose-pine/sublime-text)):

```
Rosé Pine.sublime-color-scheme  (+ Moon, Dawn)   <- generated from template
template.sublime-color-scheme                    <- source, export-ignore
theme/
  Rosé Pine.sublime-theme        1,051 lines: variables + all rules, extends Default
  Rosé Pine Moon.sublime-theme     ~168 lines: extends Rosé Pine, variables only, "rules": []
  Rosé Pine Dawn.sublime-theme      168 lines: same
  file_type_*.png (+@2x/@3x)     ~450 files: the file-type icons (own copies)
images/   border_{top,right,bottom,left}.png, overlay.png, tab.png,
          tab_square_highlight.png, tab_square_pinstripe.png (each with @2x/@3x)
icons     <- a gitlink with no .gitmodules in the repo (broken submodule; see mistakes)
.gitattributes   (two export-ignore lines)
```

- **Inheritance.** The base file starts with `"extends": "Default.sublime-theme"`. The Moon and Dawn files start with `"extends": "Rosé Pine.sublime-theme"` and end with `"rules": []`. The README says: "Any changes to `Rosé Pine.sublime-theme` are immediately reflected in the other derived themes" ([README](https://raw.githubusercontent.com/rose-pine/sublime-text/main/README.md)).
- **The variable contract.** The base declares a 15-color palette (`base`, `surface`, `overlay`, `muted`, `subtle`, `text`, `love`, `gold`, `rose`, `pine`, `foam`, `iris`, `highlight-low/med/high`). It then maps Default's own variable names onto it: `ui_bg`, `text_fg`, `sidebar_bg`, `sidebar_label`, `panel_bg`, `status_bar_bg`, `quick_panel_*`, `auto_complete_*`, `kind_*_color`, `vcs_*`, `scroll_bar_*`, `checkbox_*`, `radio_*`. The overridden Default variable names are worth copying into our base's contract.
- **Utility variables.** `"opaque": { "target": 1, "speed": 6.0, "interpolation": "smoothstep" }` and `transparent` are animated-opacity values reused across rules.
- **Rules override Default's look.** The base then appends rules for `title_bar`, `tree_row`, `close_button`, `disclosure_button_control`, `icon_folder`, `icon_file_type`, `tabset_control`, `tab_control` (about 17 rules), `tab_label`, `tab_close_button`, the find-panel `icon_*` buttons, `status_bar`, `sidebar_button_control`, `vcs_changes_annotation` and `sidebar_container`.
- **Tabs.** `tabset_control` sets `tab_height: 34`, `tab_overlap: 1`, `spacing: 5`, `connector_height: 0`. It uses layer0 as a flat `surface` fill and layer1 as `images/border_bottom.png` tinted `overlay`, a bottom hairline. `tab_control` uses four layers. Layer0 is flat `surface`. Layer1 is `images/tab.png` tinted `overlay`, shown only when `selected` (opacity 1) and transparent otherwise. Layer2 is `tab_square_pinstripe.png` tinted `rose`, shown only for `dirty` tabs when `highlight_modified_tabs` is on. Layer3 is Default's own `Theme - Default/common/tab_square_divider*.png` tinted `highlight-med`, switched between left and right variants by `left_of_selected` / `right_of_selected` attributes. Added and deleted tabs retint layer2 to `foam` and `love`. `tab_connector` is set to `connector_height: 0` and tinted `gold`, effectively hiding it. Unselected labels use `muted`, hovered ones `subtle`, selected `text`, with animated `opacity`.
- **Sidebar.** `sidebar_container` is `layer0` tinted `surface`, plus `layer1.texture: "Theme - Rose Pine/images/border_right.png"` tinted `overlay` with `inner_margin: [2, 0]` as the divider between sidebar and editor. A second rule under `"settings": ["sidebar_on_right"]` swaps in `border_left.png`. `tree_row` keeps layer0 invisible unless hover, selected or highlighted, then tints it `color(var(quick_panel_selected_row_bg) blend(var(sidebar_bg) 50%))`.
- **Dividers.** There is no `grid_layout_control` rule in the base, so the splitter between editor groups is left to Default (uncertain: not checked against the Default file). The only dividers Rosé Pine styles are the tab-strip bottom line, the sidebar edge and the tab separators.
- **Textures.** It uses Default's icons directly (`Theme - Default/common/open_file_close.png`, `disclosure_*`, `folder_*`, `symlink.png`, `tab_close.png`) and tints them via variables. Its own PNGs are only the borders and tab shapes. Paths are hard-coded as `Theme - Rose Pine/images/...`, so the install folder name must be exactly `Theme - Rose Pine`; the README says to use this name.
- **Custom settings.** None. It only honours Sublime's built-ins: `themed_title_bar`, `highlight_modified_tabs`, `show_tab_close_buttons`, `sidebar_on_right`.
- **Packaging.** `.gitattributes` has only two lines, `template.sublime-color-scheme export-ignore` and `theme/template.sublime-theme export-ignore`; the second file does not exist (a stale line). Tags are plain `0.1.4` and so on. The README says it is on Package Control.
- **Color schemes.** `template.sublime-color-scheme` uses placeholders (`"$base"`, `"$love"`) and is filled by `npx @rose-pine/build -t template.sublime-color-scheme -o .` ([template](https://raw.githubusercontent.com/rose-pine/sublime-text/main/template.sublime-color-scheme)). Its `variables` section defines palette vars plus semantic aliases (`"strings": "var(gold)"`, `"functions": "var(pine)"`, `"comments": "var(muted)"`), so rules refer to roles, not hues.
- **Widgets.** No `Widget - *.sublime-settings` files in the tree (uncertain whether input fields are themed another way; they inherit Default's behaviour otherwise).
- **Status.** Light maintenance, but the structure is simple and works.

### Catppuccin

- 13 files in total: `sublime-text.tera`, `build/Catppuccin {Latte,Frappe,Macchiato,Mocha}.sublime-color-scheme`, a CI workflow, README, LICENSE, `renovate.json` ([tree](https://github.com/catppuccin/sublime-text)).
- The `.tera` file has a front-matter header: `whiskers: { version: ^2.5.1, matrix: [flavor], filename: "build/Catppuccin {{ flavor.identifier | capitalize }}.sublime-color-scheme" }`. A single template renders all four flavors ([sublime-text.tera](https://raw.githubusercontent.com/catppuccin/sublime-text/main/sublime-text.tera)).
- Its `variables` block holds the 26 palette names, and `globals` and `rules` refer to them via `var(...)`, with `color(var(overlay1) alpha(0.4))` for translucent selection.
- CI runs `whiskers-check` on push and PR, which fails if `build/` has drifted from the template. That is the same job our `validate.py` does for parity.
- No UI theme; "select `Adaptive`" ([README](https://raw.githubusercontent.com/catppuccin/sublime-text/main/README.md)).
- The README tells developers to symlink the clone into `Packages/Catppuccin`, the same dev loop as ours.
- No `.gitattributes`, no `messages.json`; the repo is small enough that it does not matter.

### Dracula

- 22 files: `Dracula.tmTheme` (XML plist, v1.4.3), `INSTALL.md`, README, `images/` (language screenshots) ([tree](https://github.com/dracula/sublime)).
- Package Control name is "Dracula Color Scheme". Manual install folder is `Dracula Color Scheme` ([INSTALL.md](https://raw.githubusercontent.com/dracula/sublime/master/INSTALL.md)).
- It is a legacy `.tmTheme` and so cannot use `variables` or `color()` modifiers. Nothing structural to borrow; it is the cautionary example of the old format.

### Nord

- 24 files, mostly tooling (eslint, prettier, husky, remark, commitlint-style config). The deliverable is one `Nord.sublime-color-scheme` with `variables` (`nord0`..`nord15`), plus `Nord.skins`, `messages.json` and `changelog.md` ([tree](https://github.com/nordtheme/sublime-text)).
- `.gitattributes` is only `* text=auto eol=lf`, with no `export-ignore`. The lint tooling therefore ships inside the installed package. Our `export-ignore` of `docs/`, `tools/`, `samples/` is better.
- `Nord.skins` points at `Packages/nord-sublime-text/Nord.sublime-color-scheme`, which hard-codes the install folder name, as ours does.
- Default branch is `develop`, which matters if you point anything at `main`. Last push 2023-05; v0.1.0 is the only tag.

### Material Theme

- Build system is gulp 3 and Babel with YAML sources: `sources/schemes/scheme.yml` generates the schemes, and `.gulp/tasks/{themes,schemes,widgets,extras,release,bump,changelog}.js` generate the rest ([tree](https://github.com/SublimeText/material-theme)).
- Variants are `Material-Theme.sublime-theme`, `-Darker`, `-Lighter`, `-Palenight`, with matching `.tmTheme` schemes. The UI files are rule arrays with literal RGB arrays (for example `"bg": [38, 50, 56]`) and no `extends`. There are about 3,300 PNGs: 14 accent folders (`assets/accent-*`), plus `darker`, `lighter`, `palenight`, `default`.
- Settings: `Preferences.sublime-settings` is a long list of booleans such as `material_theme_accent_blue: false`, picked by the user in `Packages/User` ([Preferences.sublime-settings](https://raw.githubusercontent.com/SublimeText/material-theme/master/Preferences.sublime-settings)). A Python plugin (`MT.py`) reads them and rewrites the theme. Also `Main.sublime-menu`, `Default.sublime-commands`, `extras/` for PlainTasks and SublimeLinter.
- `.gitattributes` is the thorough one: `.github/`, `.gulp/`, `sources/`, `test/`, `package.json`, `gulpfile.babel.js` etc. are all `export-ignore`d ([.gitattributes](https://raw.githubusercontent.com/SublimeText/material-theme/master/.gitattributes)).
- Status: the README banner says the project is "no longer maintained" and the repo is a mirror. It targets Sublime Text 3 (`package.json`: "Material Theme for Sublime Text 3"). Treat it as history, not a template.

### GitHub theme (mauroreisvieira)

- Layout: `GitHub Dark.sublime-theme`, `GitHub Light`, `Dimmed`, `Dark/Light Colorblind`, `Dark/Light High Contrast`, `GitHub Adaptive.sublime-theme`, `Github.hidden-theme`, nine `schemes/*.sublime-color-scheme`, `src/` (TypeScript: `colors.ts`, `icons.ts`, `colors/adaptive.json`), `scripts/release.sh`, `messages/` ([tree](https://github.com/mauroreisvieira/github-sublime-theme)).
- **Hidden base.** `Github.hidden-theme` starts `{"extends": "Adaptive.sublime-theme", "rules": [ {"class": "title_bar", "bg": "var(titleBarBackground)", ...` and carries all rules, about 2,100 lines. It uses camelCase variables of its own: `sidebarBackground`, `tabActiveBackground`, `statusBarBorder`, `vcsModified` and so on. Each variant is about 86 lines: `"extends": "Github.hidden-theme"`, a `variables` block of literal hex values, and `"rules": []` ([GitHub Dark.sublime-theme](https://raw.githubusercontent.com/mauroreisvieira/github-sublime-theme/main/GitHub%20Dark.sublime-theme), [Github.hidden-theme](https://raw.githubusercontent.com/mauroreisvieira/github-sublime-theme/main/Github.hidden-theme)).
- **Adaptive trick.** `GitHub Adaptive` sets variables to Adaptive's color-scheme-derived `var(--background)`, `var(--foreground)` and `var(--accent)`, and builds the rest with `color(var(background) blend(...))`. So one theme follows whatever color scheme is selected.
- `.gitattributes` export-ignores `.github/`, `scripts/`, `src/`, configs, `assets/` (screenshots) and `examples/` ([.gitattributes](https://raw.githubusercontent.com/mauroreisvieira/github-sublime-theme/main/.gitattributes)). Tags look like `4070-3.0.6`, which appears to be "minimum build - version" (uncertain reading of the tag).
- Not read in detail: the README's settings section and whether it adds custom settings.

### rsms/sublime-theme

One `rsms-adaptive.sublime-theme` extends Adaptive and only sets variables (fonts, label colors, `tool_tip_*`), and four color schemes. `plugin.py` adds "lights on/off" and "toggle dark/light" commands. It also uses its own `img/` PNGs for tab highlights ([repo](https://github.com/rsms/sublime-theme)). A good minimal example of "variables only".

## Patterns worth borrowing

1. **One rule file, N variable files.** Base owns every rule; variants are `extends` plus `variables` only, with `"rules": []`. Confirmed by the docs and by Rosé Pine and GitHub. Do not copy Rosé Pine's habit of repeating every variable in every variant: put defaults in the base, and let a variant list only what differs.
2. **Name variables after Default's own names where they exist.** Rosé Pine overrides `sidebar_bg`, `panel_bg`, `status_bar_bg`, `quick_panel_selected_row_bg`, `kind_*_color` and `vcs_*`, so Default's own rules pick the colors up with no extra rules. Our base adds its own variables only where Default has no hook.
3. **Palette first, then semantic aliases.** Both Rosé Pine's scheme template and Catppuccin's `.tera` define raw palette variables, then role variables (`strings`, `functions`, `comments`) that point at them, and scope rules reference roles. This keeps charcoal and ivory scheme files diff-able.
4. **Reuse Default's textures, tint with variables.** Rosé Pine uses `Theme - Default/common/*.png` for close buttons, disclosure arrows, folder icons and tab dividers, and owns only about 8 shapes. Matches our "only textures Default can't supply" rule.
5. **Gate options with a `"settings"` guard.** ayu's `ui_separator` is one setting in `Preferences.sublime-settings` and `"settings": ["ui_separator"]` on 10 rules. Cheap, no plugin code, and users can toggle it live. If we expose options (for example an accent bar on tabs), copy this.
6. **Sublime's built-in settings are free switches.** Guard on `highlight_modified_tabs`, `show_tab_close_buttons`, `sidebar_on_right`, `themed_title_bar`, `overlay_scroll_bars`. Rosé Pine handles `sidebar_on_right` by swapping the sidebar border texture; we should too.
7. **A hidden base.** `Github.hidden-theme` as the extends target keeps the base out of the picker. Try renaming `Areimel Base.sublime-theme` to `Areimel Base.hidden-theme` and update the `extends` strings; check the picker and the console for errors (untested here).
8. **Fail CI on drift.** Catppuccin runs `whiskers-check` so a template and its outputs cannot disagree. `tools/validate.py` already plays this role; run it in CI too.
9. **Thorough `export-ignore`.** Material's `.gitattributes` is the model: dev tooling, sources and tests never reach a Package Control install.
10. **`.skins` or a command for one-step activation (optional).** ayu and Nord ship `.skins`; ayu and rsms add a command. For personal use the picker is enough, but `.skins` is a small file and pairs theme with scheme.

## Mistakes to avoid

- **Repeating every variable in every variant** (Rosé Pine Dawn/Moon). Bulk, and drift if the base gains a variable.
- **Hard-coding the install folder name without telling the user.** Rosé Pine (`Theme - Rose Pine/images/...`), ayu (`ayu/assets/...`) and Nord (`Packages/nord-sublime-text/...`) all depend on a folder name. If it differs, textures silently fail. Ours is `Areimel Themes`; keep `install.py` and the README explicit about it.
- **Stale or broken repo metadata.** Rosé Pine's `.gitattributes` names `theme/template.sublime-theme`, which does not exist, and its `icons` entry is a gitlink with no `.gitmodules`. Keep `export-ignore` lines in sync with real files.
- **Shipping tooling.** Nord has no `export-ignore`, so its eslint, husky and prettier config ships to users.
- **Legacy `.tmTheme`** (Dracula, Material). No variables, no `color()`, no `globals`-style UI keys. Use `.sublime-color-scheme`.
- **From-scratch UIs.** ayu and Material need hundreds of PNGs, a build step and constant upkeep for each Sublime UI change. Material is unmaintained now. Extending Default avoids that.
- **Generated, comment-free theme files** (ayu's output from `JSON.stringify`). Fine for a generator; but for hand-written files we keep comments, which JSONC allows.
- **Assuming `extends` in a subfolder resolves.** Rosé Pine does it (`theme/` folder, extends `Rosé Pine.sublime-theme` by bare name), which suggests it works, but our base lives in `shared/`. Untested here; confirm in the console when linking. Remember theme basenames are global.
- **Light/dark auto-switching assumptions.** None of the packages studied implement their own; Sublime's `dark_theme` / `light_theme` settings are what users set. Don't rely on it working on every desktop (our spec already flags this).

## Links

Official docs
- Themes (variables, inheritance, specificity, settings): https://www.sublimetext.com/docs/themes.html
- Color schemes: https://www.sublimetext.com/docs/color_schemes.html
- Scope naming: https://www.sublimetext.com/docs/scope_naming.html
- Packages (`.sublime-package`, packaging, `Packages/` layout): https://www.sublimetext.com/docs/packages.html
- Package Control, submitting a package: https://packagecontrol.io/docs/submitting_a_package
- Package Control channel repo (submission PRs): https://github.com/wbond/package_control_channel

Reference code
- Sublime's own shipped packages (Default, Theme - Default, Adaptive): https://github.com/sublimehq/Packages
- AFileIcon (file icons that ayu and Material integrate with): https://github.com/SublimeText/AFileIcon

Prior-art repos
- ayu: https://github.com/dempfi/ayu
- Rosé Pine: https://github.com/rose-pine/sublime-text (build tool: https://github.com/rose-pine/build)
- Catppuccin: https://github.com/catppuccin/sublime-text (templater: https://github.com/catppuccin/whiskers)
- Dracula: https://github.com/dracula/sublime
- Nord: https://github.com/nordtheme/sublime-text
- Material Theme (archived mirror): https://github.com/SublimeText/material-theme
- GitHub theme: https://github.com/mauroreisvieira/github-sublime-theme
- rsms: https://github.com/rsms/sublime-theme

Forum
- The Sublime Text forum (https://forum.sublimetext.com) is the right place for theme questions, but no specific thread URL was verified in this pass. Search it for "theme extends", "adaptive theme" and "hidden-theme" before relying on any claim about picker behaviour.
