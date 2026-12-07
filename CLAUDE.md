# CLAUDE.md

Multi-theme Sublime Text 4 package. The repo root **is** the package; it is linked into Sublime as
`Packages/Areimel Themes`. There is no build step: Sublime reloads theme files on save.

## Commands

```sh
python3 tools/validate.py     # run before every commit; must pass
python3 tools/install.py      # symlink repo -> ~/.config/sublime-text/Packages/Areimel Themes
```

## Layout

- `shared/Areimel Base.sublime-theme` — the only place UI *rules* live. Extends Sublime's `Default.sublime-theme`.
  Every color and size is a variable.
- `<theme>/<Name>.sublime-theme` — `"extends": "Areimel Base.sublime-theme"` plus variable overrides only.
  Theme-specific rules are allowed but should be rare; prefer adding a variable to the base.
- `<theme>/<Name>.sublime-color-scheme` — code colors, hand-written. Sublime has no `extends` for these, so the
  dark and light files of a theme repeat the same rule list with different `variables`.
- `<theme>/Widget - <Name>.sublime-settings` + `.hidden-color-scheme` — colors for input fields (find panel, palette).
- `docs/research/` — reference notes. Read the relevant one before changing theme files.
- `docs/superpowers/specs/` — design specs.

## Rules that are easy to break

- **Package folder name is load-bearing.** Texture paths are written `"Areimel Themes/shared/assets/x.png"`.
  Never rename the package without rewriting every path.
- **Filenames are global.** Sublime merges same-named theme/scheme files across packages. Keep every
  `.sublime-theme` and `.sublime-color-scheme` basename unique and specific.
- **No CSS specificity in themes.** Rules apply in file order, later wins; an extending theme's rules run after
  its base's.
- **A `var()` must be the whole value**, except as the base color inside `color(...)`.
- **Images are PNG only**, with `@2x` and `@3x` siblings; reference the 1x path. No SVG.
- **Keep a theme's two color schemes in step**: same rules, same order, same scopes. `validate.py` enforces it.
- Theme files are JSON with `//` comments and trailing commas allowed.
- Text colors must reach 4.5:1 contrast on their background (comments 3:1).
- Sublime's shipped themes are the reference implementation:
  `unzip -p "/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package" "Default.sublime-theme"`

## Conventions

- Commit in descriptive checkpoints; push to `origin main`.
- `docs/`, `tools/`, `samples/` are `export-ignore`d in `.gitattributes` so they never ship in a package.
