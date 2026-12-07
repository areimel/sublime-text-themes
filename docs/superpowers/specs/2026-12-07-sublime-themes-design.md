# Sublime Text Themes: repo setup + Kojima theme

## Context

A new, empty project (`/home/alec/code_projects/desktop-app-projects/sublime-text-themes`) that will hold several
Sublime Text themes, starting with a port of the "Kojima" website theme
(`/home/alec/code_projects/personal-projects/kojima-astro-template/src/styles/kojima.css`). Themes must share
resources so a new theme doesn't start from scratch. The repo is published publicly on GitHub (`areimel`), with
README, CLAUDE.md, .gitignore and a research-notes folder.

Decisions made with the user:

- **Scope:** restyle the whole editor (UI chrome + code colors).
- **Modes:** charcoal (dark, default) and ivory (light).
- **Audience:** personal install now; keep layout Package Control-compatible for later.
- **Code colors:** orange-forward (orange for keywords and function names, earth tones in support).
- **Repo shape:** the repo root *is* one Sublime package holding all themes; a shared base UI theme that each
  theme extends; code-color files hand-written per theme and mode. No build step.

Environment facts: Sublime Text build 4215 (snap), data dir `~/.config/sublime-text`, Python 3.15, `gh` logged in
as `areimel`, Wayland session. Sublime's own themes can be read from
`/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package` (zip).

## Approaches considered

1. **Source repo + generator** (tokens → built packages in `dist/`). Best sharing, but a build step. Not chosen.
2. **One package, all themes** (chosen). Native sharing via `extends` + variables, live reload on save, directly
   listable later. Cost: all themes ship under one package name; code-color files are duplicated per mode.
3. **Hand-written package per theme.** Simplest, but shared fixes must be re-copied. Not chosen.

## My calls (correct any of these)

- **Package name:** `Areimel Themes`. Texture paths are hard-coded as `Areimel Themes/...`, so the repo is
  linked into Sublime under exactly that name. GitHub repo name: `sublime-text-themes`. License: MIT.
- **Base theme extends Sublime's `Default.sublime-theme`** rather than being written from scratch (the Rosé Pine
  pattern): far fewer rules, new Sublime UI elements stay styled, and Default's shipped icons can be reused.
  Chain: `Kojima.sublime-theme` → `Areimel Base.sublime-theme` → `Default.sublime-theme`.
- **Selection is toned down from the site.** The site selects with solid orange; in an editor that hides syntax
  colors, so text selection is a translucent orange wash, and solid orange with dark text is kept for search
  matches and the caret.
- **Duplication guard:** since the two code-color files per theme are hand-kept in step, a small stdlib Python
  checker (`tools/validate.py`) fails if they drift. It is excluded from any shipped package.
- **Minimum Sublime build:** 4107+ (ST4 only).

## Layout

```
sublime-text-themes/            <- linked as Packages/Areimel Themes
  shared/
    Areimel Base.sublime-theme  <- extends Default; every color/size is a variable
    assets/                     <- only textures Default can't supply (PNG @1x/@2x/@3x)
  kojima/
    Kojima.sublime-theme              <- extends Areimel Base, charcoal variables
    Kojima Ivory.sublime-theme        <- extends Areimel Base, ivory variables
    Kojima.sublime-color-scheme
    Kojima Ivory.sublime-color-scheme
    Widget - Kojima.sublime-settings / .hidden-color-scheme        (+ Ivory pair)
    README.md                         <- palette, screenshots, how to select
  tools/
    validate.py                 <- JSONC parse, undefined var() refs, light/dark rule parity,
                                   texture files exist, contrast ratios, unique filenames
    install.py                  <- create/remove the Packages symlink
  docs/
    research/                   <- reference notes (below)
    superpowers/specs/2026-12-07-sublime-themes-design.md
  README.md  CLAUDE.md  LICENSE  .gitignore  .gitattributes (export-ignore docs/, tools/)
```

Adding a theme later = new folder with two small variable-override theme files + two code-color files.

## Kojima design

Tokens (from `kojima.css:5-74`):

| Role | Charcoal | Ivory |
|---|---|---|
| Editor background | `#141310` | `#efebe0` |
| Text | `#efebe0` | `#141310` |
| Raised surface (sidebar, panels, palette) | `#1c1b17` | `#f8f5ed` |
| Subdued fill / hover | `#292720` / `#363229` | `#e1dccf` / `#dad4c5` |
| Hairline rule | `#3f3b31` | `#c4beaf` |
| Secondary text | `#aaa596` | `#625e53` |
| Orange (fills) / orange (text) | `#ff4d00` / `#ff4d00` | `#ff4d00` / `#b83200` |
| Sage, slate, ochre, mauve | `#a4b58a #8eafb9 #d8b971 #c3a0b7` | `#52664b #3e6674 #806222 #775870` |
| Error | `#b52d24` | `#ad2921` |

UI chrome: flat surfaces, no shadows, square tabs with a 2px orange underline on the active tab over the
raised-surface color, 1px hairlines between panes, quiet secondary-text labels, orange only for active/selected
markers and the modified-file dot. Git status colors use sage (added), ochre (modified), error red (deleted).

Code colors (orange-forward), charcoal values; ivory uses the matching column:

- keywords, storage, operators-as-words: orange `#ff4d00`
- function and method names: a lighter orange (orange blended toward ivory, tuned by contrast)
- strings: sage · numbers and constants: ochre · types, classes, support: slate · tags and attributes: mauve
- variables and punctuation: text / secondary text · comments: secondary text, italic
- caret: orange block-capable; search match: solid orange with `#141310` text; selection: orange wash
- diff markers: sage / ochre / error red; invalid: error red

Every text color must reach 4.5:1 against its background (comments 3:1 minimum); `validate.py` checks this.

## Research docs (`docs/research/`)

`README.md` (index + link list), `ui-themes.md`, `color-schemes.md`, `scope-naming.md`, `packaging-and-package-control.md`,
`dev-workflow.md`, `default-theme-internals.md` (Default's variable names, read from the shipped package),
`prior-art.md` (ayu, Rosé Pine, Catppuccin, Dracula, Nord, Material), `kojima-source-tokens.md`.
Each claim carries its source URL; uncertain items are marked.

## Execution: agent teams and commits

A TODO list tracks every task below. About 18 subagents (ceiling 35), dispatched in parallel within each stage.

| Stage | Work | Agents | Commit |
|---|---|---|---|
| 1 | `git init`, .gitignore, .gitattributes, LICENSE, README + CLAUDE.md skeletons, design spec | me | 1: scaffold + design spec |
| 1b | Create public repo `areimel/sublime-text-themes`, push | me | — |
| 2 | Research docs: one Sonnet agent per doc (web + shipped files); Haiku agents for link checks and the index | 6 Sonnet, 2 Haiku | 2: research notes |
| 3 | Opus lead designs the base theme's variable contract from Default's 2,500-line file; Sonnet agents write rule groups (tabs, sidebar, panels + palette, status bar + scroll bars + inputs); Sonnet writes `validate.py` + `install.py` | 1 Opus, 4 Sonnet | 3: shared base theme + tools |
| 4 | Opus lead fixes the scope→color map; Sonnet agents write the charcoal and ivory code-color files and widget files; Haiku writes sample files in ~8 languages for eyeballing | 1 Opus, 2 Sonnet, 1 Haiku | 4: Kojima code colors |
| 5 | Sonnet agents write the two Kojima UI theme files and any textures; link into Sublime, fix console errors | 2 Sonnet | 5: Kojima UI themes |
| 6 | Independent Opus review of the whole package against the docs; fixes; final README, CLAUDE.md, kojima/README | 1 Opus, 1 Haiku | 6: review fixes + docs |

Each agent gets the relevant research doc and file ownership so no two agents edit the same file.
Push after each commit.

## Things to confirm while building

- Whether a base theme can be hidden from Sublime's theme picker (no `.hidden-theme` string found in the binary;
  if not, it stays listed as "Areimel Base").
- That `extends` resolves a theme that lives in a subfolder of the same package (Rosé Pine does this).
- Light/dark auto-switch on this Linux desktop (reported unreliable on some desktops); manual selection is the fallback.

## Verification

1. `python3 tools/validate.py` passes: all files parse, no undefined variables, charcoal/ivory rule parity,
   textures present, contrast targets met.
2. `python3 tools/install.py` links the repo to `~/.config/sublime-text/Packages/Areimel Themes`; in Sublime,
   `UI: Select Theme` and `UI: Select Color Scheme` list Kojima and Kojima Ivory.
3. Open Sublime with the sample files; read the console (`ctrl+\``) for theme/scheme errors; fix until clean.
4. Visual check of tabs, sidebar, command palette, find panel, status bar, autocomplete in both modes. I will try
   to capture screenshots on this Wayland session; if that isn't possible, this step is yours and I'll say so.
5. `gh repo view areimel/sublime-text-themes` shows the public repo with all commits pushed.
