# Research notes

Reference notes on building Sublime Text 4 themes, written while setting up this repo (December 2026,
Sublime Text build 4215). Each doc opens with a "What matters for this repo" summary and ends with its links.
Claims carry their source; anything not confirmed in the live app is marked as unverified.

| Doc | Read it when |
|---|---|
| [ui-themes.md](ui-themes.md) | Editing a `.sublime-theme`: file format, rule matching, properties, the catalogue of UI element classes |
| [default-theme-internals.md](default-theme-internals.md) | Changing `shared/Areimel Base.sublime-theme`: every variable and rule group in the Default theme it extends, and its reusable images |
| [base-theme-contract.md](base-theme-contract.md) | Adding a new theme: the variables a theme file sets |
| [color-schemes.md](color-schemes.md) | Editing a `.sublime-color-scheme`: globals, rules, color functions, widget schemes, light/dark switching |
| [scope-naming.md](scope-naming.md) | Deciding which syntax scopes a color rule should target |
| [kojima-source-tokens.md](kojima-source-tokens.md) | Checking a Kojima color or motif against the source website theme |
| [kojima-color-map.md](kojima-color-map.md) | Changing Kojima's code colors: which token kind gets which color, with contrast ratios |
| [packaging-and-package-control.md](packaging-and-package-control.md) | Installing, releasing, or listing the package on Package Control |
| [dev-workflow.md](dev-workflow.md) | Testing a change in the live app; what can and cannot be automated on this machine |
| [prior-art.md](prior-art.md) | Looking for how other theme packages solved something (ayu, Rosé Pine, Catppuccin, and others) |

## Key links

Official

- Themes: https://www.sublimetext.com/docs/themes.html
- Color schemes: https://www.sublimetext.com/docs/color_schemes.html
- Scope naming: https://www.sublimetext.com/docs/scope_naming.html
- Selectors: https://www.sublimetext.com/docs/selectors.html
- minihtml (popups, predefined color variables): https://www.sublimetext.com/docs/minihtml.html
- Packages: https://www.sublimetext.com/docs/packages.html
- Safe mode: https://www.sublimetext.com/docs/safe_mode.html
- Changelog and build numbers: https://www.sublimetext.com/download

Package Control

- Submitting a package: https://packagecontrol.io/docs/submitting_a_package
- Community guide: https://docs.sublimetext.io/guide/package-control/submitting.html
- Channel entry reference: https://docs.sublimetext.io/reference/package-control/repository.html
- Review guide: https://docs.sublimetext.io/reference/package-control/reviewing.html
- Channel repo: https://github.com/sublimehq/package_control_channel

Tooling

- PackageDev (syntax and completions for theme files): https://github.com/SublimeText/PackageDev
- JSON schemas for theme and scheme files: https://github.com/sublimelsp/LSP-json/tree/master/schemas

Reference implementations

- Sublime's own themes, on this machine:
  `/snap/sublime-text/current/opt/sublime_text/Packages/Theme - Default.sublime-package` and
  `Color Scheme - Default.sublime-package` (zip files; read with `unzip -p`)
- Rosé Pine (base theme extends Default, variants override variables): https://github.com/rose-pine/sublime-text
- ayu (from-scratch UI theme with a build step): https://github.com/dempfi/ayu
- Catppuccin: https://github.com/catppuccin/sublime-text

Kojima source

- https://github.com/areimel/kojima-astro-template
- https://kojima-astro-template.netlify.app/
