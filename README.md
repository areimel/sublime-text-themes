# Sublime Text Themes

A collection of Sublime Text 4 themes in one package. Each theme restyles the whole editor: the app chrome
(tabs, sidebar, panels, status bar) and the code colors.

| Theme | Modes | Based on |
|---|---|---|
| [Kojima](kojima/) | Charcoal (dark), Ivory (light) | [kojima-astro-template](https://github.com/areimel/kojima-astro-template): warm charcoal, ivory, safety orange, fine rules |

## Install

Requires Sublime Text 4 (build 4107 or newer).

The package must be installed under the exact folder name `Areimel Themes`, because theme files refer to
their images by that name.

```sh
git clone https://github.com/areimel/sublime-text-themes.git
cd sublime-text-themes
python3 tools/install.py          # links this folder into Sublime's Packages directory
python3 tools/install.py --remove # unlinks it
```

Or link it by hand:

| OS | Packages directory |
|---|---|
| Linux | `~/.config/sublime-text/Packages/` |
| macOS | `~/Library/Application Support/Sublime Text/Packages/` |
| Windows | `%APPDATA%\Sublime Text\Packages\` |

Then in Sublime Text open the command palette and run **UI: Select Theme** and **UI: Select Color Scheme**.

## How the repo is organized

```
shared/     Base UI theme every theme extends, plus shared images
kojima/     One folder per theme: two UI theme files, two code-color files, widget files
tools/      validate.py (checks every theme file) and install.py
samples/    Code samples in several languages for checking colors by eye
docs/       Research notes on Sublime theme authoring, and design specs
```

The repo root is the Sublime package. Themes share one base UI theme (`shared/Areimel Base.sublime-theme`),
which extends Sublime's own Default theme and exposes every color as a variable. A theme is a short file that
sets those variables.

## Adding a theme

1. Copy `kojima/` to a new folder and rename the files. Filenames must be unique across all Sublime packages.
2. Change the variables in the two `.sublime-theme` files and the colors in the two `.sublime-color-scheme` files.
3. Run `python3 tools/validate.py`.

See [docs/research/](docs/research/) for reference notes and links.

## License

MIT
