# Dev workflow: developing and testing themes

Researched 2026-12-07 on Linux/GNOME Wayland, Sublime Text build 4215 (snap, `/snap/bin/subl`). Items marked
**(verified here)** were run on this machine; **(uncertain)** means not confirmed by a source or a test.

## What matters for this repo

- Edit, save, look. Sublime reloads `.sublime-theme` / `.sublime-color-scheme` files on save; there is no build step
  (see `CLAUDE.md`). The official docs pages for themes and color schemes do not describe reloading
  ([themes](https://www.sublimetext.com/docs/themes.html), [color schemes](https://www.sublimetext.com/docs/color_schemes.html)),
  so the reload claim rests on repo experience plus a Sublime issue where a color scheme "should reload its colors and
  rebuild" the theme after a parse error is fixed ([sublimehq/sublime_text#2683](https://github.com/sublimehq/sublime_text/issues/2683)).
  That issue also reports that after a parse error some adaptive-theme parts stayed wrong until a later build fixed it:
  if the UI looks half-updated after fixing an error, re-select the theme or restart Sublime.
- Parse errors go to the Sublime console (`ctrl+``). Example format from that issue:
  `Error trying to parse sublime-color-scheme: Unexpected character, expected a comma or closing bracket` with a
  line and column. On a parse failure Sublime falls back to default colors.
- **Console is not readable from a shell.** `~/.config/sublime-text/Log` is empty **(verified here)**, and the running
  instance's stdout/stderr are `/dev/null` **(verified here)**: `/proc/<pid>/fd/1` and `fd/2` both point there, and the
  process was started with `--detached`. See "Reading console errors from a shell".
- **Screenshots from a shell are blocked on this machine.** `org.gnome.Shell.Screenshot` returns `AccessDenied`
  **(verified here)**; `gnome-screenshot` and `grim` are not installed **(verified here)**. The portal is the only route
  and it needs a user prompt. See "Capturing a screenshot".
- `theme` and `color_scheme` are global settings. The user's `Packages/User/Preferences.sublime-settings` currently
  sets `"theme": "Gruvbox Material Dark.sublime-theme"` **(verified here)**. Changing them while testing edits the user's
  real preferences; note the old values and restore them.
- Never rename the package folder (`Areimel Themes`); texture paths depend on it (`CLAUDE.md`).

## Live reload

- Save the file; Sublime re-parses it. The shipped docs do not state this (see above), so treat "on save" as
  observed behavior, not documented behavior.
- A theme that `extends` another reloads on the same trigger; whether editing only the *base* file refreshes the
  extending theme was not verified **(uncertain)**. If the UI does not change, re-select the theme via `UI: Select Theme`.
- Package-qualified vs bare `theme` value: a Sublime 4215 report says a bare filename for a theme in a package was
  silently ignored and only `Theme - Sienna/Sienna.sublime-theme` worked, with no console error
  ([johansatge/sienna#10](https://github.com/johansatge/sienna/issues/10)). The docs say color schemes are identified
  "by filename only, not a package-based file path" ([color schemes](https://www.sublimetext.com/docs/color_schemes.html)).
  If a theme from this package does not apply, try both forms. `UI: Select Theme` writes the form that works.
- User overrides: a same-named file in `Packages/User/` is appended to the original theme or scheme
  ([themes](https://www.sublimetext.com/docs/themes.html)). Stale customization files in `User` can mask your edits;
  check `~/.config/sublime-text/Packages/User` when a change appears to do nothing.

## Console and parse errors

- Open: `ctrl+`` (`show_panel` with `"panel": "console"`; verified in the shipped
  `Default (Linux).sublime-keymap`, `unzip -p /snap/sublime-text/current/opt/sublime_text/Packages/Default.sublime-package "Default (Linux).sublime-keymap"`).
- Observed message shapes in the wild (not an exhaustive list):
  - `Error trying to parse sublime-color-scheme: Unexpected character, expected a comma or closing bracket` plus
    line/column ([#2683](https://github.com/sublimehq/sublime_text/issues/2683)).
  - Trailing-comma and missing-comma failures in `.sublime-theme` files, logged with file path and line
    ([Centurion#26](https://github.com/allanhortle/Centurion/issues/26),
    [Minteresting#1](https://github.com/daytonn/Minteresting/issues/1)). This repo allows trailing commas and
    comments in theme files (`CLAUDE.md`), so those two causes should not apply here; other JSON mistakes will.
  - A theme referencing a missing variable or texture may be silent or print a different message. Not verified **(uncertain)**.
- Console logging switches from the Python API (type in the console): `sublime.log_commands(True)` (logs every
  command run, useful to find command names), `sublime.log_input(True)`, `sublime.log_result_regex(True)`,
  `sublime.log_control_tree(True)` (ctrl+alt+click logs the control tree under the mouse; build 4064, useful for finding
  which theme class/attributes an element has)
  ([API reference](https://www.sublimetext.com/docs/api_reference.html)).

## Commands worth knowing

Command palette (`ctrl+shift+p`); names from the shipped `Default.sublime-commands` **(verified here)**:

| Palette caption | Command |
|---|---|
| UI: Select Theme | `select_theme` |
| UI: Select Color Scheme | `select_color_scheme` |
| UI: Customize Theme | `customize_theme` (opens the User override file) |
| UI: Customize Color Scheme | `customize_color_scheme` |
| View Package File | `view_resource` (open any shipped file, e.g. `Default.sublime-theme`) |
| Preferences: Browse Packages | `open_dir` with `{"dir": "$packages"}` |
| Show Scope Name | `show_scope_name`, key `ctrl+alt+shift+p` |

`show_scope_name` shows the scope stack at the last caret and the syntax contexts, and links to the defining syntax
source. Use it to find which scope to target in a color scheme rule.

## Console snippets (Python API)

Paste in the console. `view` and `window` exist in the console namespace. Signatures from the
[API reference](https://www.sublimetext.com/docs/api_reference.html).

```python
# Scope under the first caret, and the style the current scheme gives that scope
view.scope_name(view.sel()[0].b)
view.style_for_scope("keyword.control")        # dict: foreground, bold, italic, source_* ; colors as #rrggbb

# What Sublime resolved for the UI (build 4096+)
sublime.ui_info()                               # top-level keys: system, theme, color_scheme

# Find resources and read one
sublime.find_resources('*.sublime-theme')       # list of "Packages/..." paths, includes this package
sublime.find_resources('*.sublime-color-scheme')
sublime.load_resource('Packages/Areimel Themes/shared/Areimel Base.sublime-theme')[:300]

# Read the preferences
s = sublime.load_settings('Preferences.sublime-settings')
s.get('theme'), s.get('color_scheme'), s.get('light_theme'), s.get('dark_theme')

# Set them (writes to the user's Preferences when followed by save_settings)
s.set('color_scheme', 'Packages/Areimel Themes/<theme>/<Name>.sublime-color-scheme')
sublime.save_settings('Preferences.sublime-settings')

# Run commands from the console
window.run_command('select_theme')
sublime.run_command('exit')                     # do not
```

- `sublime.load_resource` raises `FileNotFoundError` for a bad path, which makes it a quick existence check
  ([API reference](https://www.sublimetext.com/docs/api_reference.html)).
- Whether `Settings.set` persists without `save_settings` is not stated in the reference text I read; assume you must
  call `sublime.save_settings` **(uncertain)**.
- `View.style_for_scope` returns the effective color for a scope, which makes it a way to assert a scheme rule
  without looking at the screen. The `source_*` keys name where the style came from.

## `subl` CLI

`subl --help` on this machine prints build 4215 usage **(verified here)**; same list as the
[command line docs](https://www.sublimetext.com/docs/command_line.html):

| Flag | Meaning |
|---|---|
| `--project <project>` | Load a project |
| `--command <command>` | Run the given command |
| `-n`, `--new-window` | Open a new window |
| `--launch-or-new-window` | Only open a new window if the app is open |
| `-a`, `--add` | Add folders to the current window |
| `-w`, `--wait` | Wait for files to close |
| `-b`, `--background` | Don't activate the app |
| `--safe-mode` | Launch in a clean sandboxed environment |
| `file:line:col` | Open at a location |

`--command` runs a command in the running instance. Arguments are a JSON object after a space inside the same string
([forum thread](https://forum.sublimetext.com/t/how-do-i-use-subl-command-at-a-cmd-prompt/48102) and
[unofficial docs](https://sublime-text-unofficial-documentation.readthedocs.io/en/latest/command_line/command_line.html),
via search summaries; not run here):

```sh
subl --command 'select_theme'                                   # opens the picker (GUI)
subl --command 'show_panel {"panel": "console", "toggle": true}'
subl --command 'view_resource'
```

Use the real command name, not the palette caption. The unofficial docs say window commands work when an instance is
already running. The snap wrapper may start a new window when no instance exists; use `--launch-or-new-window` and
`-b` to avoid stealing focus. Commands that open a picker need a human.

## Safe mode

[Safe mode docs](https://www.sublimetext.com/docs/safe_mode.html): build 4.0+; on Linux run `subl --safe-mode` with
all Sublime windows closed. It uses a separate, erased-on-startup data directory (`~/.config/sublime-text-safe-mode/`)
with no user preferences or third-party packages; only the license key is copied over. Do not store anything there.
Because this package lives in `Packages/`, it is not loaded in safe mode either, so safe mode shows what the
stock UI looks like (a useful baseline for comparing against `Default.sublime-theme`), not a way to debug this package.
It is a GUI launch; do not run it from an automated session without asking.

## Reading console errors from a shell

What was found:

1. `~/.config/sublime-text/Log` is empty **(verified here)**. Sublime 4 does not write a console log file there.
   Searches for a documented log file returned nothing; the closest source is the forum note that console output is
   only mirrored where a launching terminal exists
   ([forum thread](https://forum.sublimetext.com/t/no-console-output-on-printf-before-sigwait/48473)) **(uncertain)**.
2. The running instance writes stdout/stderr to `/dev/null` **(verified here)**.
3. Launching `/snap/sublime-text/current/opt/sublime_text/sublime_text` directly from a terminal may print the console
   to stdout; I could not test that without starting the GUI **(uncertain)**. Only try with the user's permission.

Best options for an automated agent, in order:

- **Static check, no GUI:** `python3 tools/validate.py` parses the theme and scheme files with comments and trailing
  commas allowed. Catches the JSON mistakes behind most console errors.
- **In-app probe (needs a one-time user-installed plugin):** a plugin in `Packages/User` that registers a
  `WindowCommand` (say `areimel_probe`) which writes JSON to a known file, e.g. `sublime.ui_info()`,
  `view.style_for_scope(...)` for a list of scopes, and `sublime.find_resources('*.sublime-theme')`. The agent then
  runs `subl --command areimel_probe` and reads the file. This confirms that the theme loaded and colors resolved
  without needing console text. It cannot capture core parse-error messages; those are written by Sublime itself
  and no API for reading the console buffer was found **(uncertain)**.
- **Ask the human** to copy the console text when a theme fails to load silently.

## Capturing a screenshot

Session is GNOME on Wayland **(verified here)** (`XDG_SESSION_TYPE=wayland`, `XDG_CURRENT_DESKTOP=ubuntu:GNOME`).

| Route | Result on this machine |
|---|---|
| `gnome-screenshot` | Not installed **(verified here)**. It uses the same Shell D-Bus API as below. |
| `grim` | Not installed **(verified here)**, and wlroots-only: GNOME's Mutter does not implement the protocol it needs **(from memory, uncertain)**. |
| `org.gnome.Shell.Screenshot` D-Bus (`Screenshot`, `ScreenshotWindow`, `ScreenshotArea`) | The interface is present, but `gdbus call ... Screenshot false false <file>` returned `AccessDenied: Screenshot is not allowed` **(verified here)**. GNOME restricts it to allow-listed callers. |
| `org.freedesktop.portal.Screenshot` (xdg-desktop-portal, version 2) | Call is accepted and returns a request handle **(verified here)**, but no `Response` arrived in 6 s; it likely waits on a permission or confirmation dialog for the user **(uncertain)**. With `interactive: false` the portal still asks the user the first time for non-sandboxed callers (portal docs, from memory). After approval it saves a file and returns its URI in the `Response` signal. |
| `ffmpeg` (installed) | `x11grab` does not see Wayland-native windows; screencast would need the portal's PipeWire stream plus consent. Not tried. |
| ImageMagick `import` (installed) | X11 only; on Wayland it would capture at most XWayland windows. Sublime runs as a native Wayland client here, so assume not useful **(uncertain)**. |

Portal call, for the record (will show a prompt to the user the first time):

```sh
gdbus call --session --dest org.freedesktop.portal.Desktop --object-path /org/freedesktop/portal/desktop \
  --method org.freedesktop.portal.Screenshot.Screenshot "" "{'interactive': <false>, 'handle_token': <'cc1'>}"
# then watch: gdbus monitor --session --dest org.freedesktop.portal.Desktop   (look for Response with uri)
```

Practical answer: an automated agent cannot silently screenshot this desktop. Ask the user to take one
(PrtSc, or `Shift+PrtSc` for an area) or approve the portal prompt once, and have them save into `docs/` scratch or the
scratchpad. A Python helper needs `python3-gi` or `dbus-python`, and `gi` is not installed **(verified here)**.

## Tooling

- [PackageDev](https://github.com/SublimeText/PackageDev): syntax definitions and completions for Sublime
  package files, including `.sublime-color-scheme` and build systems. Its README does not mention `.sublime-theme` and
  does not name ST4 explicitly (it says it targets "recent builds"). Useful, but not essential.
- [LSP-json schemas](https://github.com/sublimelsp/LSP-json/tree/master/schemas): the directory lists
  `sublime-theme.json`, `sublime-color-scheme.json`, `sublime-settings.json`, `preferences.sublime-settings.json`,
  and others. With the LSP-json package these give validation and completion for theme files; the page only shows
  the file list, not how they are wired. Reading `sublime-theme.json` directly is a quick reference for valid
  theme keys, and could be used offline by an agent to validate the repo's files **(not tried; schemas may not
  accept comments/trailing commas, strip them first)**.
- [ColorHelper](https://github.com/facelessuser/ColorHelper): inline color previews, color picker, contrast and
  blend tools. README names CSS/SCSS/SASS/HTML; it does not say it works in `.sublime-color-scheme` or
  `.sublime-theme` files **(uncertain)**. The repo's own contrast gate is `tools/validate.py`.

## Settings that affect how a theme renders

From the shipped defaults, `unzip -p /snap/sublime-text/current/opt/sublime_text/Packages/Default.sublime-package "Preferences.sublime-settings"`
**(verified here)**:

| Setting | Default | Notes |
|---|---|---|
| `theme` | `"auto"` | `"auto"` switches between `light_theme` and `dark_theme` by OS appearance |
| `light_theme` / `dark_theme` | `Default.sublime-theme` / `Default Dark.sublime-theme` | used when `theme` is `auto` |
| `color_scheme` | `Mariana.sublime-color-scheme` | `"auto"` uses `light_color_scheme` / `dark_color_scheme` |
| `light_color_scheme` / `dark_color_scheme` | `Breakers...` / `Mariana...` | |
| `themed_title_bar` | `true` | Adaptive theme only; custom vs default title bar |
| `file_tab_style` | `"rounded"` | `"square"`, `"angled"`; for Default/Default Dark/Adaptive themes |
| `inactive_sheet_dimming` | `true` | |
| `adaptive_dividers` | `false` | divider lines when using the Adaptive theme |
| `overlay_scroll_bars` | `"system"` | `"enabled"` / `"disabled"` |
| `highlight_modified_tabs` | `false` | |
| `show_tab_close_buttons` / `show_tab_close_buttons_on_left` | `true` / `false` | |
| `bold_folder_labels` | `false` | |
| `file_icon_theme` | `[]` | |
| `popup_shadows`, `animation_enabled`, `tree_animation_enabled` | `true` | turn animations off when screenshotting |
| `ui_scale` | `0.0` | needs restart; test at 1.0 and a HiDPI value for `@2x`/`@3x` textures |
| `theme_font_options` | `[]` | |

Themes can filter rules on these via the rule `"settings"` key
([themes docs](https://www.sublimetext.com/docs/themes.html): "Themes should respect these settings").
The repo's themes extend `Default.sublime-theme`, so `file_tab_style`, `adaptive_dividers` etc. only affect
elements this package styles itself; check each setting as a variant, not just the default.

Testing dark vs light: set `"theme": "auto"` and flip the OS appearance, or set `light_theme` / `dark_theme` in User
preferences to this package's two files and flip
`gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'` / `'default'`
(changes the user's desktop appearance; ask first and restore it) **(uncertain whether Sublime on Linux follows this key)**.

## Test checklist (repeat for dark and light)

Switch: `UI: Select Theme`, then `UI: Select Color Scheme`, for the theme under test. Confirm with
`sublime.ui_info()` in the console, and confirm the console shows no new errors.

- [ ] Console: no parse errors after save
- [ ] Title bar (`themed_title_bar` true and false) and window background
- [ ] Tabs: active, inactive, hover, modified (`highlight_modified_tabs`), close button, many tabs (scroll buttons), `file_tab_style` rounded/square
- [ ] Tab bar new-tab button and tab overflow
- [ ] Side bar: folders, files, selected, hover, expanded/collapsed arrows, `bold_folder_labels`, `file_icon_theme` if any
- [ ] Editor chrome: gutter, line numbers, fold arrows, current line, selection, find highlights, brackets, minimap, scroll bars (`overlay_scroll_bars` all three values)
- [ ] Split panes: dividers, `inactive_sheet_dimming`, `adaptive_dividers` both ways
- [ ] Status bar: text, buttons, sidebar toggle, git status, syntax selector
- [ ] Command palette and quick panel: input field, selected row, hover, match highlight, hint text
- [ ] Find / replace / find in files panels: inputs, toggles, result rows, the `Widget - <Name>` scheme
- [ ] Goto anything, goto symbol, and other overlays
- [ ] Console and output panels
- [ ] Popups: autocomplete, hover popups, tooltips, `popup_shadows`
- [ ] Context menu and main menu (if rendered by the theme)
- [ ] Dialogs: file picker pieces rendered by Sublime, buttons, checkboxes, radio, text fields, labels, disabled state
- [ ] Settings/Preferences split view and diff views
- [ ] Code samples: each language in `samples/` for syntax colors; scopes via `ctrl+alt+shift+p`; comments readable
- [ ] Contrast spot check: text 4.5:1, comments 3:1 (`tools/validate.py`)
- [ ] HiDPI textures: run at `ui_scale` 1.0 and 2.0
- [ ] Return the user's `theme` / `color_scheme` to the original values

## Links

- Safe mode: https://www.sublimetext.com/docs/safe_mode.html
- Themes: https://www.sublimetext.com/docs/themes.html
- Color schemes: https://www.sublimetext.com/docs/color_schemes.html
- API reference: https://www.sublimetext.com/docs/api_reference.html
- Command line: https://www.sublimetext.com/docs/command_line.html
- `subl --command` forum thread: https://forum.sublimetext.com/t/how-do-i-use-subl-command-at-a-cmd-prompt/48102
- Unofficial command line docs: https://sublime-text-unofficial-documentation.readthedocs.io/en/latest/command_line/command_line.html
- Parse error / reload issue: https://github.com/sublimehq/sublime_text/issues/2683
- Bare vs qualified theme path: https://github.com/johansatge/sienna/issues/10
- Trailing comma parse errors: https://github.com/allanhortle/Centurion/issues/26
- Console output buffering thread: https://forum.sublimetext.com/t/no-console-output-on-printf-before-sigwait/48473
- PackageDev: https://github.com/SublimeText/PackageDev
- LSP-json schemas: https://github.com/sublimelsp/LSP-json/tree/master/schemas
- ColorHelper: https://github.com/facelessuser/ColorHelper
