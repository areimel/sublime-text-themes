# Kojima

A Sublime Text port of the [Kojima website theme](https://github.com/areimel/kojima-astro-template)
([live site](https://kojima-astro-template.netlify.app/)): warm charcoal, ivory paper, safety orange,
square corners and 1px rules.

Two modes:

| Mode | UI theme | Code colors |
|---|---|---|
| Charcoal (dark) | `Kojima.sublime-theme` | `Kojima.sublime-color-scheme` |
| Ivory (light) | `Kojima Ivory.sublime-theme` | `Kojima Ivory.sublime-color-scheme` |

## Use it

In the command palette run **UI: Select Theme**, then **UI: Select Color Scheme**, and pick Kojima or
Kojima Ivory in each.

To follow the system light/dark setting, add this to `Preferences.sublime-settings`:

```json
{
	"theme": "auto",
	"dark_theme": "Kojima.sublime-theme",
	"light_theme": "Kojima Ivory.sublime-theme",
	"color_scheme": "auto",
	"dark_color_scheme": "Kojima.sublime-color-scheme",
	"light_color_scheme": "Kojima Ivory.sublime-color-scheme"
}
```

System detection is unreliable on some Linux desktops; if it does not switch, select the mode by hand.

## Palette

| Role | Charcoal | Ivory |
|---|---|---|
| Editor background | `#141310` | `#efebe0` |
| Text | `#efebe0` | `#141310` |
| Raised surface (sidebar, panels, palette) | `#1c1b17` | `#f8f5ed` |
| Fill / hover fill | `#292720` / `#363229` | `#e1dccf` / `#dad4c5` |
| Hairline rule | `#3f3b31` | `#c4beaf` |
| Secondary text | `#aaa596` | `#625e53` |
| Orange: markers / text | `#ff4d00` / `#ff4d00` | `#ff4d00` / `#b83200` |

Code colors are orange-forward:

| Token | Charcoal | Ivory |
|---|---|---|
| Keywords, storage | `#ff4d00` | `#b83200` |
| Function names (bold where defined) | `#ff9447` | `#94481a` |
| Strings | `#a4b58a` | `#52664b` |
| Numbers, constants | `#d8b971` | `#806222` |
| Types, classes, properties | `#8eafb9` | `#3e6674` |
| Tags, regex, decorators | `#c3a0b7` | `#775870` |
| Comments (italic) | `#848174` | `#736f64` |

Text selection is a translucent orange wash so code colors stay readable; search matches are solid orange.
The full map with contrast ratios is in
[docs/research/kojima-color-map.md](../docs/research/kojima-color-map.md); the source tokens are in
[docs/research/kojima-source-tokens.md](../docs/research/kojima-source-tokens.md).

## Files

The two `.sublime-theme` files only set variables; all UI rules live in
[`shared/Areimel Base.hidden-theme`](../shared/). The two `.sublime-color-scheme` files must keep the same
rules in the same order (`python3 tools/validate.py` checks this). The `Widget - *` files color input fields
such as the find panel.
