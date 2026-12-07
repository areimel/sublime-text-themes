# Scope naming for color-scheme authors

Fetched 2026-12-07 from the official docs, plus Sublime's shipped Mariana and Monokai schemes (Sublime Text build 4215, read with `unzip -p "/snap/sublime-text/current/opt/sublime_text/Packages/Color Scheme - Default.sublime-package" <Name>.sublime-color-scheme`) and the ayu, Catppuccin and Rosé Pine schemes on GitHub.

## What matters for this repo

- **Target prefixes, not full scopes.** A selector matches from the left-most label, so `keyword` covers `keyword.control.php`, `keyword.operator.python` and so on. Style the first one or two labels; add a third label or a language suffix only for a deliberate override ([color schemes: matching](https://www.sublimetext.com/docs/color_schemes.html#matching)).
- **The docs' minimal set is about 25 selectors** (listed [below](#minimal-scope-coverage-from-the-docs)). Sublime says extra specificity "may result in a slightly improved experience, however being too specific will result in a color scheme that often only looks good for one or two syntaxes" ([scope naming: color schemes](https://www.sublimetext.com/docs/scope_naming.html#color-schemes)).
- **Do not style `meta.*` directly.** The docs say meta scopes are for preferences and plugins, not color schemes ([scope naming: meta colors](https://www.sublimetext.com/docs/scope_naming.html#color-schemes)). Use `meta.*` only as context inside a compound selector, for example `meta.mapping.key string` for JSON keys.
- **Use one `entity.name` rule, then carve out exceptions.** The docs say to color `entity.name` once and override `entity.name.tag` and `entity.name.section`. Both Mariana and Monokai do exactly this with `entity.name - (entity.name.section | entity.name.tag | entity.name.label)`. A separate `entity.name.function` rule on top handles function definitions.
- **Function definition vs call are different scopes:** `entity.name.function` for the definition, `variable.function` for a call ([scope naming: variable](https://www.sublimetext.com/docs/scope_naming.html#variable)). A theme that only styles the first leaves every call uncolored.
- **Selector precedence is not in the official docs.** The selectors page describes matching and operators but not how conflicting rules are ranked. See [Specificity and ordering](#specificity-and-ordering). Treat the ranking claims there as unverified and check them in Sublime with `show_scope_name` (Ctrl+Alt+Shift+P) before relying on them.
- **Keep the dark and light scheme of a theme in lockstep.** `validate.py` already enforces same rules, same order, same scopes (see `CLAUDE.md`). Every selector in this doc must therefore go into both files.

## How selectors work

Source: [selectors](https://www.sublimetext.com/docs/selectors.html).

### Basic matching

Scopes are dotted strings from least to most specific, for example `keyword.control.php`. A token can have several scope names, kept in order (outermost first), for example `source.php meta.block.php keyword.control.php`.

| Token scope | Selector | Matches | Why |
|---|---|---|---|
| `keyword.control.php` | `keyword` | yes | prefix of the first label |
| `keyword.control.php` | `keyword.control` | yes | prefix |
| `keyword.control.php` | `control` | no | must start at the left-most label |
| `keyword.control.php` | `keyword.cont` | no | labels match whole, not partially |
| `keyword.control.php` | `keyword.control.php.embedded` | no | selector has labels the scope lacks |
| `source.php meta.block.php keyword.control.php` | `meta keyword` | yes | space means "in this order, not necessarily adjacent" |
| `source.php meta.block.php keyword.control.php` | `keyword meta` | no | `meta` must come before `keyword` |

A space between selectors expresses hierarchy (ancestor then descendant), not AND.

### Operators

| Operator | Meaning | Example | Notes |
|---|---|---|---|
| space | descendant, in order | `meta.mapping.key string` | any number of scopes may sit between |
| `>` | child: next scope immediately follows | `meta.block > keyword` | `source > keyword` does not match when `meta.block` sits between; `source.php > > keyword.control` skips exactly one |
| `\|` or `,` | OR | `text \| meta`, `text, meta` | both spellings are equal; Mariana and Monokai use `,` |
| `&` | AND on the same token | `keyword & meta` | needs both to match somewhere on the stack |
| `-` | NOT | `source - keyword` | right side must not match |
| `( )` | grouping | `source - (keyword \| storage)` | |

Precedence, highest first: `()`, `-`, `&`, `|` and `,` (equal), otherwise left to right. The docs' example: `a , b & -c | d , e` equals `(a , ((b & (- c)) | d)) , e`.

### Exclusion in practice

`-` excludes by scope anywhere on the stack, not just on the token's last scope. Examples taken from the shipped schemes:

| Selector | Scheme | Intent |
|---|---|---|
| `keyword - keyword.operator, keyword.operator.word` | Mariana | all keywords except symbolic operators, then add back word operators like `and` |
| `entity.name - (entity.name.section \| entity.name.tag \| entity.name.label)` | Mariana, Monokai | generic type/class color without clobbering the exceptions |
| `punctuation.definition - punctuation.definition.numeric.base` | Mariana | punctuation, minus the `0x` prefix that should stay number-colored |
| `meta.mapping.key string - meta.mapping.key meta meta` | Mariana, Monokai | string inside a mapping key, but not inside nested structures within the key |
| `variable.parameter - (source.c \| source.c++ \| source.objc \| source.objc++)` | Monokai | opt specific languages out |

## Specificity and ordering

**Not stated on the fetched official pages.** [selectors](https://www.sublimetext.com/docs/selectors.html) and [color_schemes](https://www.sublimetext.com/docs/color_schemes.html) describe matching but not how several matching rules are ranked. The following is the commonly described behavior; verify it before depending on subtle cases:

- Every matching rule gets a score, and the best score wins for each property (foreground, background, font style). A selector that matches deeper or more labels generally beats a shorter one, and a match on a more specific label counts for more than a match on a general one.
- On equal scores the rule that appears later in the file wins.
- Consequence: put general rules (`keyword`) before specific ones (`keyword.operator`), as the docs advise ("the most general form of a selector should be styled first", [scope naming: color schemes](https://www.sublimetext.com/docs/scope_naming.html#color-schemes)). Mariana's and Monokai's rule lists follow that order.
- A rule without a `foreground` (for example `markup.bold` with only `font_style`) leaves color to the next best match. Mariana and Monokai rely on this: `markup.bold` sets bold only, and the color comes from elsewhere.

Related fact from the docs: schemes are overridden per user by a same-named file in `Packages/User/`, so extra rules a user adds also compete in this ranking ([color schemes: customization](https://www.sublimetext.com/docs/color_schemes.html#customization)).

## Top-level scope tree

Source for every table below: [scope naming: alphabetical reference](https://www.sublimetext.com/docs/scope_naming.html#alphabetical-reference). Rule from the same page: the syntax name is the last label in a real scope (`keyword.control.ruby`), and the doc omits it. "Style?" is this repo's advice, not Sublime's.

Top-level list: `comment`, `constant`, `entity`, `invalid`, `keyword`, `markup`, `meta`, `punctuation`, `source`, `storage`, `string`, `support`, `text`, `variable`.

### comment

| Scope | Meaning | Style? |
|---|---|---|
| `comment.line` | single-line comment | yes, via `comment` |
| `comment.block` | multi-line comment | yes, via `comment` |
| `comment.block.documentation` | doc comments (Javadoc, PhpDoc) | optional override |
| `punctuation.definition.comment` | the `//` or `/*` delimiters (also carries the comment scope) | covered by `comment` |
| `meta.toc-list` | section-marker comments, text only; feeds the symbol list | do not style |

### constant

| Scope | Meaning |
|---|---|
| `constant.numeric` | numeric literals |
| `constant.numeric.integer`, `.binary`, `.octal`, `.decimal`, `.hexadecimal`, `.other` | integer forms |
| `constant.numeric.float`, `.binary`, `.octal`, `.decimal`, `.hexadecimal`, `.other` | float forms |
| `constant.numeric.complex`, `.real`, `.imaginary` | complex numbers |
| `constant.language` | built-ins such as booleans and null |
| `constant.character.escape` | `\n`, `\x20` inside strings |
| `constant.other.placeholder` | `sprintf`-style `%s` placeholders |
| `constant.other` | other language-specific values, such as Ruby symbols |

### entity

| Scope | Meaning |
|---|---|
| `entity.name.class`, `.struct`, `.enum`, `.union`, `.trait`, `.interface`, `.impl`, `.type` | data structure names (list is not exhaustive; use language terms) |
| `entity.name.class.forward-decl` (and other `forward-decl` variants) | forward declarations in C/C++; excluded from the symbol list |
| `entity.other.inherited-class` | class, interface or trait named as a parent |
| `entity.name.function`, `.constructor`, `.destructor` | function names at the definition site; in the symbol list |
| `entity.name.namespace` | namespace, package, module |
| `entity.name.constant` | constants (alternative: `variable.other.constant`) |
| `entity.name.label` | goto-style labels |
| `entity.name.section` | headings in Markdown, Textile |
| `entity.name.tag` | HTML/XML tags; the only `entity.name` scope on repeated constructs |
| `entity.other.attribute-name` | HTML, CSS and XML attribute names |

The docs ask syntaxes to avoid `entity.name.type.class` and `entity.name.type.struct`, which "unnecessarily nest" labels under `type`. A scheme that only styles `entity.name.type` will miss `entity.name.class`; style `entity.name` instead.

### invalid

| Scope | Meaning |
|---|---|
| `invalid.illegal` | illegal in context; the docs warn that overuse gives unpleasant highlighting |
| `invalid.deprecated` | deprecated; "very rarely used" because users may target old versions |

### keyword

| Scope | Meaning |
|---|---|
| `keyword.control` | `if`, `try`, `end`, `while` |
| `keyword.control.conditional` | `if` / `else` in syntaxes that split them out |
| `keyword.control.import` | import-style keywords |
| `punctuation.definition.keyword` | symbols inside a keyword, such as `@` in CSS |
| `keyword.other` | remaining non-operator keywords |
| `keyword.operator` | operators |
| `keyword.operator.assignment`, `.arithmetic`, `.bitwise`, `.logical` | operator kinds |
| `keyword.operator.word` | operators written as words: `and`, `or`, `not` |
| `keyword.declaration` | declaring keywords (see `storage` below; named in the minimal list) |

### markup

| Scope | Meaning |
|---|---|
| `markup.heading` | section headings |
| `markup.list.unnumbered`, `markup.list.numbered` | lists |
| `markup.bold`, `markup.italic`, `markup.underline` | text styling |
| `markup.inserted`, `markup.deleted` | diff output |
| `markup.underline.link` | links |
| `markup.quote` | blockquotes and other quotes |
| `markup.raw.inline`, `markup.raw.block` | literal/code quoting |
| `markup.other` | footnotes, tables and similar |

Real syntaxes go further than the doc: the shipped Markdown syntax emits `markup.heading.1` to `.6`, `markup.strikethrough`, `markup.quote.alert.*`, `markup.list.numbered.bullet` and `markup.list.unnumbered.bullet`; the shipped Diff syntax emits `markup.changed` alongside inserted/deleted. These are not in the scope-naming page; they come from scanning the shipped `.sublime-syntax` files and the Mariana/Monokai rules.

### meta

Per the docs these provide context and are not meant to be styled ([source](https://www.sublimetext.com/docs/scope_naming.html#meta)). Useful as parts of compound selectors.

| Scope | Covers |
|---|---|
| `meta.class`, `.struct`, `.enum`, `.union`, `.trait`, `.interface`, `.impl`, `.type` | the whole data structure: name, inheritance, body |
| `meta.function`, `meta.function.parameters`, `meta.function.return-type` | whole function; the three alternate and never stack |
| `meta.namespace` | whole namespace/module/package |
| `meta.preprocessor` | C-style preprocessor statements |
| `meta.annotation`, `.identifier`, `.parameters` | decorator/annotation parts; never more than one on the stack |
| `meta.path` | fully qualified identifiers (`myns::myclass`, `\MyNS\MyClass`) |
| `meta.function-call` | function name plus all arguments |
| `meta.block` | curly-brace sections |
| `meta.braces` | curly-brace sections, other semantics |
| `meta.group`, `meta.parens` | parenthesized sections |
| `meta.brackets` | square-bracket sections |
| `meta.generic` | generic type constructs |
| `meta.tag` | HTML/XML tag including punctuation, names, attributes |
| `meta.paragraph` | paragraphs in markup |
| `meta.string` | the entire string including punctuation, prefixes, suffixes, interpolations |
| `meta.interpolation` | the entire interpolation including punctuation |

### punctuation

| Scope | Meaning |
|---|---|
| `punctuation.separator` | commas, colons |
| `punctuation.separator.continuation` | line continuation (Python, R) |
| `punctuation.terminator` | semicolons and other statement terminators |
| `punctuation.accessor` | member access and scope resolution: `.`, `->`, `::` |
| `punctuation.definition.*` | the delimiter of a construct: `.comment`, `.string.begin/.end`, `.variable`, `.annotation`, `.keyword`, `.generic.begin/.end` |
| `punctuation.section.block.begin/.end` | `{` `}` |
| `punctuation.section.braces.begin/.end` | `{` `}` (alternative semantics) |
| `punctuation.section.group.begin/.end` | `(` `)` |
| `punctuation.section.parens.begin/.end` | `(` `)` (alternative semantics) |
| `punctuation.section.brackets.begin/.end` | `[` `]` |
| `punctuation.section.interpolation.begin/.end` | interpolation delimiters |

### source and text

| Scope | Meaning |
|---|---|
| `source` | whole code file (language suffix added, for example `source.python`) |
| `text` | prose content; many plugins and dynamic features are disabled inside `text.` scopes, and `markup.` is typically used within `text` |
| `text.html` | HTML; the variant goes after `.html`, as in `text.html.basic`, `text.html.markdown` |
| `text.xml` | XML |

### storage

| Scope | Meaning |
|---|---|
| `storage.type` | types such as `int`, `bool`, `char` |
| `storage.modifier` | `static`, `inline`, `const`, `public`, `private` |
| `storage.type.function` plus `keyword.declaration.function` | `func`, `function`, `def` (both scopes are applied, `storage.type` for old schemes) |
| `storage.type.class` plus `keyword.declaration.class` | `class`, and likewise `struct`, `enum`, `union`, `trait`, `interface`, `impl`; `storage.type keyword.declaration.type` for `typedef` and similar |

New schemes should target `keyword.declaration` (it is on the minimal list); `storage.type` still catches the same tokens, and also catches real types like `int`. Catppuccin and Mariana both style declaring keywords through `storage`/`keyword.declaration` separately from primitive types.

### string

| Scope | Meaning |
|---|---|
| `string.quoted.single`, `.double`, `.triple` | quote style |
| `string.quoted.other` | unconventional quotes, such as `<stdio.h>` |
| `string.unquoted` | shell and batch strings; also YAML scalars and unquoted keys |
| `string.regexp` | regex literals |
| `meta.string` | whole string with punctuation and interpolation |
| `punctuation.definition.string.begin/.end` | quote characters |
| `meta.interpolation`, `punctuation.section.interpolation.begin/.end` | interpolated code inside a string |
| `source.<lang>.embedded` | the code between interpolation delimiters |

When a string contains interpolation, the syntax removes the `string.*` scope with `clear_scopes`, so interpolated code is not string-colored. A scheme does not need a rule for this unless it wants to tint interpolation delimiters.

### support

| Scope | Meaning |
|---|---|
| `support.constant`, `support.function`, `support.module` | provided by a base framework (Cocoa, browser, Node) |
| `support.type`, `support.class` | also used by many syntaxes for any unrecognized class/type, "effectively scoping all user constructs" |

CSS property names are `support.type.property-name.css` (seen in the shipped CSS syntax and in Mariana's `support.type.property-name` rule), so a `support.type` color also colors CSS properties unless overridden.

### variable

| Scope | Meaning |
|---|---|
| `variable.other` | generic variable |
| `variable.other.readwrite` | mutable variable |
| `variable.other.constant` | immutable (`entity.name.constant` may fit better) |
| `variable.other.member` | fields, properties, members, attributes |
| `variable.language` | `this`, `self`, `super` |
| `variable.parameter` | function parameters; also receivers or named returns in Go |
| `variable.function` | a function or method being invoked (definitions use `entity.name.function`) |
| `variable.annotation` | final label of an annotation identifier |
| `punctuation.definition.variable` | the `$` in PHP and shell |
| `punctuation.definition.annotation` | the leading `@` of an annotation |

The shipped schemes also use `variable.member` (Mariana: `Member Variable`) which is not in the doc; both `variable.other.member` and `variable.member` appear in the wild, so cover both if member coloring matters (UNCERTAIN: check the specific syntax with `show_scope_name`).

## Minimal scope coverage from the docs

Source: [scope naming: minimal scope coverage](https://www.sublimetext.com/docs/scope_naming.html#minimal-scope-coverage). Verbatim list:

```
entity.name
entity.other.inherited-class
entity.name.section
entity.name.tag
entity.other.attribute-name
variable
variable.language
variable.parameter
variable.function
constant
constant.numeric
constant.language
constant.character.escape
storage.type
storage.modifier
support
keyword
keyword.control
keyword.operator
keyword.declaration
string
comment
invalid
invalid.deprecated
```

The page also lists `meta.` under "Colors" as a reminder to leave meta alone, and states that `entity.name` should carry one color for classes, types, structs and interfaces, overridden for `entity.name.tag` and `entity.name.section`.

## Recommended practical coverage checklist

Everything beyond the minimum is this repo's recommendation, informed by what Mariana, Monokai, ayu, Catppuccin and Rosé Pine style. Scopes below were also confirmed to exist in the shipped syntaxes (CSS, JSON, YAML, Markdown, Diff, JavaScript, Python) by scanning their `.sublime-syntax` files.

### Core text and code

| Area | Selector(s) | Notes |
|---|---|---|
| Comments | `comment, punctuation.definition.comment` | Mariana lists both; `punctuation.definition.comment` already carries the comment scope in most syntaxes, so it is belt and braces. Doc comments: `comment.block.documentation` as an optional override |
| Punctuation: separators | `punctuation.separator, punctuation.terminator` | commas, colons, semicolons; usually dimmer than text |
| Punctuation: brackets | `punctuation.section` | `{}()[]`; Mariana and Catppuccin color this separately |
| Punctuation: accessor | `punctuation.accessor` | `.`, `->`, `::` |
| Punctuation: delimiters | `punctuation.definition` | broad; Mariana excludes `punctuation.definition.numeric.base` so `0x` stays number-colored. Placing this too low can recolor string quotes: see pitfalls |
| Operators | `keyword.operator`, `keyword.operator.word` | word operators (`and`, `not`) read as keywords |
| Keywords | `keyword - keyword.operator, keyword.operator.word` | the Mariana pattern |
| Declarations | `keyword.declaration`, `storage.type.function`, `storage.type.class` | `storage.type` is still applied for old schemes |
| Types | `storage.type`, `support.type, support.class`, `entity.name`, `entity.other.inherited-class` | primitive vs user types differ per syntax |
| Numbers | `constant.numeric` | plus `storage.type.numeric` for suffixes like `u32` (Mariana, Monokai) |
| Language constants | `constant.language` | `true`, `null` |
| User constants | `constant.character, constant.other, variable.other.constant, entity.name.constant` | |
| Escapes and placeholders | `constant.character.escape`, `constant.other.placeholder` | |
| Member variables | `variable.other.member, variable.member` | |
| Annotations | `variable.annotation, punctuation.definition.annotation` | covers decorators and Rust/Java attributes; ayu also targets `meta.decorator ...` for syntaxes that use it |
| Library names | `support.function, support.macro`, `support.constant`, `support.type, support.class` | |

### Strings, interpolation and regex

| Area | Selector(s) | Notes |
|---|---|---|
| Strings | `string` | one rule; quotes inherit it |
| Regex | `string.regexp` | ayu, Catppuccin color it differently from strings |
| Interpolation delimiters | `punctuation.section.interpolation` | ayu tints them; `meta.interpolation` is context only. JavaScript templates also use `punctuation.definition.template-expression` (ayu) |
| Interpolated code | no rule needed | the syntax removes `string.*` on the interpolation |
| Template markers | `string - meta.template` (ayu) | shows one way to exclude template parts |

### Markup: Markdown

| Element | Selector | Notes |
|---|---|---|
| Headings | `markup.heading` (bold), `markup.heading punctuation.definition.heading` (the `#`), `markup.heading.1` to `.6` | Catppuccin colors each level; Mariana/Monokai color only the marker |
| Heading name | `entity.name.section` (inside headings) | ayu adds `markup.heading entity.name` |
| Bold | `markup.bold` | font style only in Mariana/Monokai |
| Italic | `markup.italic` | |
| Bold plus italic | `markup.italic markup.bold, markup.bold markup.italic` | needed because bold-in-italic and italic-in-bold are different stacks; Mariana adds underline combinations (six orderings for three) |
| Inline code | `markup.raw.inline` | Mariana and Monokai also give `markup.raw` a translucent background via `color(... alpha())` |
| Code blocks | `markup.raw.block`, `markup.raw` | |
| Fence language tag | `constant.other.language-name.markdown` (Catppuccin) | syntax-specific |
| Links | `markup.underline.link, string.other.link` | |
| Link text | `meta.link.inline.description` (Catppuccin) | |
| Quotes | `markup.quote`, `markup.quote punctuation.definition.blockquote` | |
| Lists | `markup.list.numbered.bullet`, `markup.list.unnumbered.bullet`, `markup.list punctuation.definition.list_item` | |
| Delimiters | `text punctuation.definition.italic, text punctuation.definition.bold, punctuation.definition.raw, punctuation.definition.link` | Monokai dims all of these in one `text & (...)` rule |
| Horizontal rule | `punctuation.definition.thematic-break`, `meta.separator` | |
| Strikethrough, tables | `markup.strike`/`markup.strikethrough`, `markup.table` | ayu uses `markup.strike` and `markup.table`; the shipped Markdown syntax emits `markup.strikethrough.markdown-gfm` (UNCERTAIN: the first two spellings may not match anything in the default Markdown syntax) |

### Markup: diffs and the git gutter

| Element | Selector | Notes |
|---|---|---|
| Diff header and hunk | `meta.diff, meta.diff.header`, `meta.diff.range` | Rosé Pine also styles `meta.diff.range` |
| Added / removed / changed lines | `markup.inserted`, `markup.deleted`, `markup.changed` | all five schemes use these three |
| Inline diff backgrounds | `diff.inserted`, `diff.deleted`, `diff.inserted.char`, `diff.deleted.char` | Mariana and Monokai define these with a `background` only, using `hsla(..., 0.15)` for the line and `hsla(..., 0.30)` for the changed characters. They are for Sublime's built-in diff view/inline diff rather than file syntaxes; the `diff.*` names are not in the scope-naming page |

Whether the left-gutter git markers read `markup.inserted/deleted/changed` or `diff.*` foregrounds is UNCERTAIN: not stated in the docs fetched here. Check against `show_scope_name` and Sublime's Default `Preferences` mark settings when working on this.

### Messages and find results

Rules found in both shipped schemes (not in the scope-naming page; used by Sublime's own UI such as Find in Files and build output):

| Selector | Use |
|---|---|
| `message.error`, `message.warning`, `message.info` | build/diagnostic message text |
| `constant.numeric.line-number.match` | line number of a match in Find Results |
| `constant.numeric.line-number.find-in-files - match` | line number of a non-match line |
| `entity.name.filename` / `entity.name.filename.find-in-files` | file name header in Find Results (Monokai; ayu uses the `.find-in-files` form) |

### Data and markup languages

| Language | Selector | Notes |
|---|---|---|
| JSON keys | `meta.mapping.key string` (Mariana: `meta.mapping.key string - meta.mapping.key meta meta`) | JSON keys are strings inside `meta.mapping.key.json`; the `- meta meta` tail keeps nested values out. Catppuccin scopes it `source.json meta.mapping.key string` |
| JSON key quotes | `source.json meta.mapping.key punctuation.definition.string.begin, ... .end` (Catppuccin) | to dim quotes |
| YAML keys | `entity.name.tag.yaml` (Mariana) or `meta.mapping.key string.unquoted` (Catppuccin, Monokai) | the YAML syntax's scope for keys differs across both approaches; cover the `meta.mapping.key` form first |
| YAML values | `string.unquoted.yaml` | Monokai gives these a neutral color so only keys stand out |
| YAML anchors | `variable.other.alias, entity.name.other.anchor` (Catppuccin) | |
| TOML | `entity.name.table.toml`, `constant.other.datetime.toml` (Catppuccin) | |
| CSS properties | `support.type.property-name` | Mariana and ayu; Catppuccin uses `support.type.property-name.css` |
| CSS selectors | `entity.name.tag.css` (type selectors), `entity.other.attribute-name.class.css`, `.id.css`, `entity.other.pseudo-class.css`, `entity.other.pseudo-element.css` | the CSS syntax emits these (seen in the shipped syntax); the general rule `entity.other.attribute-name` covers class/id/attr selectors |
| CSS values | `support.constant.property-value.css` | e.g. `flex`, `none`; Catppuccin gives it a neutral color |
| CSS units | `keyword.other.unit.css`, `constant.numeric.suffix.css` | Catppuccin colors the unit separately from the number |
| CSS custom properties | `variable.other.custom-property.css`, `entity.other.custom-property.css`, `support.function.var.css` | |
| CSS vendor prefix | `support.type.vendor-prefix.css` | ayu dims it |
| CSS colors | `constant.other.color.rgb-value.css` | seen in the shipped syntax |

### HTML, XML and JSX

| Element | Selector | Notes |
|---|---|---|
| Tag name | `entity.name.tag` | must be excluded from the generic `entity.name` rule |
| Tag delimiters | `punctuation.definition.tag` | `<`, `>`, `</`; ayu and Catppuccin both give them their own color |
| Attribute name | `entity.other.attribute-name` | |
| Attribute separators | `punctuation.separator.key-value` | `=` (Catppuccin) |
| JSX/React component vs native tag | `entity.name.tag.component.js` / `entity.name.tag.native.js` | seen in the shipped JavaScript syntax; style only if the theme wants to distinguish components |
| JSX attributes | `meta.tag.attributes.js`, `entity.other.attribute-name.js` | the generic attribute selector already matches |
| Doc-comment tags | `entity.name.tag.documentation`, `entity.other.attribute-name.documentation.js` | for JSDoc `@param` (Catppuccin) |

### Invalid and deprecated

| Selector | Notes |
|---|---|
| `invalid` | Mariana and Monokai set both foreground and background (white on red); others use only a color |
| `invalid.deprecated` | Mariana uses a lighter orange background; Monokai purple |

## Token kinds to selectors

The best combination of selectors for each common token kind. "Prefer" is the compact selector for a rule; "Also catches" explains what to expect from other syntaxes.

| Token kind | Prefer | Also catches / alternatives |
|---|---|---|
| Keyword (control) | `keyword`, `keyword.control` | `storage.type.function`, `keyword.declaration` for `def`/`function`/`class` |
| Keyword (declaration) | `keyword.declaration`, `storage.type.function`, `storage.type.class` | `storage` for modifiers like `public` |
| Keyword (operator word) | `keyword.operator.word` | add back after excluding `keyword.operator` |
| Function name (definition) | `entity.name.function` | `entity.name.function.constructor`, `.destructor` |
| Function call | `variable.function` | `support.function` for built-ins; `meta.function-call` is context only; JS and Go may also use `meta.function-call.generic` (ayu) |
| Type | `storage.type`, `support.type, support.class`, `entity.name` | user types are `entity.name.*`; built-in types may be `storage.type` or `support.type` depending on the syntax; `entity.other.inherited-class` for base classes |
| String | `string` | `string.regexp` and `constant.character.escape` override |
| Number | `constant.numeric` | suffix scopes `storage.type.numeric`, CSS unit scopes |
| Constant | `constant.language`, `constant.other`, `support.constant` | `variable.other.constant`, `entity.name.constant` |
| Comment | `comment` | `punctuation.definition.comment`, `comment.block.documentation` |
| Tag | `entity.name.tag` | `punctuation.definition.tag` for the angle brackets; YAML keys use it in Mariana |
| Attribute | `entity.other.attribute-name` | CSS class/id selectors also match it |
| Variable | `variable` | do not style `variable.function` or `variable.parameter` with the same rule unless intended; member: `variable.other.member` |
| Parameter | `variable.parameter` | `meta.parameter` (ayu) is syntax-dependent |
| Language variable | `variable.language` | `this`, `self` |
| Operator | `keyword.operator` | `punctuation.accessor` for `.` `->` `::` |
| Punctuation | `punctuation.separator, punctuation.terminator`, `punctuation.section` | `punctuation.definition.*` for quotes and delimiters; style narrowly, see pitfalls |

## Common pitfalls

1. **Over-broad selectors capture too much.** `punctuation.definition` as in Mariana colors string quotes, comment delimiters, heading `#`, tag brackets and more. That works only because later, more specific rules override it (`string`, `comment`, `punctuation.definition.annotation`). If a broad rule lands after the specific ones, or a specific rule is missing, those tokens change color. Always review what a broad rule matches with `show_scope_name`.
2. **`entity.name` swallows tags and sections.** Without the `- (entity.name.section | entity.name.tag | entity.name.label)` exclusion (or later overrides for them) tag names and Markdown headings get the class/type color. Mariana and Monokai both exclude.
3. **`keyword` also matches operators.** `keyword.operator` is under `keyword`. Either list operators as a later rule (cleaner) or exclude with `keyword - keyword.operator`, then add `keyword.operator.word` back. Monokai additionally excludes `keyword.operator` only for C-family languages.
4. **`storage` vs `storage.type`.** `storage` covers modifiers and types and function keywords. If the theme gives declarations one color and primitive types another, rely on `keyword.declaration` for the first and `storage.type` for the second, because the same tokens carry `storage.type.function keyword.declaration.function` for backwards compatibility.
5. **Styling `meta.*` directly.** The docs say not to. Meta scopes wrap large regions and would repaint everything inside them, including nested tokens that lack their own color.
6. **Rule ordering.** The docs say "the most general form of a selector should be styled first". On equal score the later rule wins (UNVERIFIED: see [Specificity and ordering](#specificity-and-ordering)). Keep general rules at the top of each file and specific overrides lower.
7. **Language-specific suffixes.** Real scopes end with the syntax name (`keyword.control.python`). Targeting that suffix only works for one language; Mariana and Catppuccin use language suffixes only for deliberate fixes (Java keywords, Lua fields, Rust attributes). Prefer `source.python keyword.control` style compounds only if a single language truly needs different treatment.
8. **Duplicating the same fix per language.** Catppuccin and ayu both list long per-language overrides (Java, C#, Lua, Rust). Every one costs a pair of rules in both light and dark schemes in this repo; keep them to cases that visibly break.
9. **Missing the `.markdown` case.** Markdown headings are `markup.heading` with `entity.name.section` inside, bold/italic stack in either order, and inline code is `markup.raw.inline`. Styling only `markup.bold` ignores bold-italic stacks; add the combined selectors.
10. **Foreground-less rules.** `foreground` may be `None` (Mariana's `markup.bold`); that style then falls through to the next match. Do not set an explicit foreground on `markup.bold` unless you want to override the color of the text in bold, which breaks bold inside links or headings.
11. **Hashed (semantic) highlighting.** A `foreground` that is an array of two or more colors interpolates 256 colors and hashes each token to one; used on `variable` it gives per-identifier colors ([color schemes: hashed syntax highlighting](https://www.sublimetext.com/docs/color_schemes.html#hashed-syntax-highlighting)). The docs' example selector is `source - punctuation - keyword`, a good illustration of subtractive selectors. `font_style` gained `underline` in build 4050 and the squiggly/stippled variants in 4074-4075; `foreground_adjust` is build 3179+ (the build numbers are printed on the color-schemes page next to each key).
12. **Contrast.** Theme colors must meet repo contrast thresholds (see `CLAUDE.md`). Scopes that get a dimmed color through alpha (Monokai uses `color(var(white) alpha(0.67))` for delimiters) change the effective contrast; `validate.py` has to resolve `color()` to be accurate (UNVERIFIED: check how `validate.py` handles it).

## Differences between how the reference schemes handle the same token

Useful when choosing between approaches:

| Token | Mariana | Monokai | Catppuccin | ayu |
|---|---|---|---|---|
| Function def | `entity.name.function` | falls under `entity.name` | `entity.name.function, variable.function, support.function` (one rule) | `entity.name.function` |
| Function call | `variable.function, variable.annotation` | same | in the same rule as the definition | `variable.function, variable.annotation, meta.function-call.generic` |
| Parameters | `variable.parameter` | `variable.parameter` with C-family excluded | `variable.parameter, variable.parameter.function` | `variable.parameter, meta.parameter` |
| Tags | `entity.name.tag` | `entity.name.tag, meta.mapping.key string.unquoted` | `entity.name.tag` | `entity.name.tag, meta.tag.sgml` |
| Entity names | `entity.name` with exclusions | same | one rule each for class, namespace, type | `entity.name` |
| Markdown headings | marker colored, text bold | same | six rules, one color each | `markup.heading, markup.heading entity.name` |
| Rule count | about 65 | about 55 | 98 | 70 |

Rosé Pine's rules (file at `Rosé Pine.sublime-color-scheme`) are coarse: `keyword, storage, support, constant.language, entity.other, keyword.control, keyword.declaration, storage.modifier, storage.type, variable.language` in one rule, then single rules for `constant`, `entity.name, entity.name.tag, entity.name.section, entity.other`, `variable`, `punctuation`, and the markup/diff set. It is the closest to the docs' "minimal" philosophy. (The file contains syntax that does not parse as strict JSON, so the scopes above were extracted with a text match, not by parsing.)

## Checking scopes yourself

- In Sublime, Ctrl+Alt+Shift+P (`show_scope_name`) shows the scope stack for the character under the caret; use it on a real sample to confirm a selector before committing it. (Standard Sublime command; not fetched from a doc page.)
- For a syntax, grep its `.sublime-syntax` inside `/snap/sublime-text/current/opt/sublime_text/Packages/<Name>.sublime-package`:
  `unzip -p "<package>" '*.sublime-syntax' | grep -oE "scope: [a-z][a-z0-9_.-]+" | sort -u`

## Links

- [Scope naming](https://www.sublimetext.com/docs/scope_naming.html): alphabetical reference, color schemes section, minimal scope coverage
- [Selectors](https://www.sublimetext.com/docs/selectors.html): matching, child operator, logical operators, grouping, operator precedence
- [Color schemes](https://www.sublimetext.com/docs/color_schemes.html): scope rules, style keys, hashed highlighting, customization
- Shipped schemes: `/snap/sublime-text/current/opt/sublime_text/Packages/Color Scheme - Default.sublime-package` (Mariana, Monokai, Breakers, Celeste, Sixteen)
- [ayu for Sublime Text](https://github.com/dempfi/ayu): `ayu-dark.sublime-color-scheme`
- [Catppuccin for Sublime Text](https://github.com/catppuccin/sublime-text): `build/Catppuccin Mocha.sublime-color-scheme`
- [Rosé Pine for Sublime Text](https://github.com/rose-pine/sublime-text): `Rosé Pine.sublime-color-scheme`
