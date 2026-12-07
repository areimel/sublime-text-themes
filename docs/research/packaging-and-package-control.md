# Packaging and Package Control

How Sublime Text packages work, and what it takes to list this repo on Package Control later.
Fetched 2026-12-07. Claims carry their source; anything marked **(unverified)** was not stated by a fetched
page and comes from this repo's own notes or inference.

## What matters for this repo

- The repo root is one package, `Areimel Themes`. Package Control requires exactly that shape: one package per
  repo, package root = repo root ([submitting guide](https://docs.sublimetext.io/guide/package-control/submitting.html)).
  Many themes in subfolders is not forbidden by any fetched page, but no page endorses it either (see
  [Several themes in one package](#several-themes-in-one-package)).
- The package folder name is part of every texture path. The name in the channel entry, the folder in
  `Packages/`, and the string in `"Areimel Themes/shared/assets/x.png"` must all match
  ([themes docs](https://www.sublimetext.com/docs/themes.html), [submitting](https://packagecontrol.io/docs/submitting_a_package)).
- Theme and scheme files are looked up by bare filename, not path. Two packages shipping `Kojima.sublime-theme`
  would collide. Keep basenames unique and specific.
- Releases are semver git tags (`1.0.0`, not branches). Branch releases are rejected for new packages.
- What ships is controlled by `.gitattributes` `export-ignore`. The current file is mostly right; one gap
  below.
- Reviewers want a README, a tagged release, a maintainer who will answer, and no changes outside the one
  package in the PR. A theme package has no commands, keybindings or Python, so most of the long checklist is
  moot.
- Risks to settle before submitting: the space in the name `Areimel Themes` (the naming guide asks for
  CamelCase or underscores) and the "one package holding several unrelated themes" shape.

## Package folder vs .sublime-package

Source: [Sublime packages docs](https://www.sublimetext.com/docs/packages.html),
[extensibility guide](https://docs.sublimetext.io/guide/extensibility/packages.html).

| Form | Where | Notes |
|---|---|---|
| Loose folder | `<data>/Packages/<Name>/` | What this repo uses in development (symlink). Edits take effect on save. |
| `.sublime-package` | `<data>/Installed Packages/<Name>.sublime-package` | A zip with a different extension. User-installed packages, including those from Package Control. |
| Shipped `.sublime-package` | `<executable>/Packages/` | Sublime's own packages. Do not modify. |

- Loose and zipped can mix: "any loose files in the package directory will override files stored in the
  .sublime-package file" ([packages docs](https://www.sublimetext.com/docs/packages.html)).
- Same-named package in `Installed Packages` beats the shipped one; a file in `Packages/<Name>/` beats the same
  path inside either archive. An override replaces the whole file; it is not merged
  ([extensibility guide](https://docs.sublimetext.io/guide/extensibility/packages.html)).
- Package Control hosts Git packages as archives. Reviewers state "Packages are delivered as archives, so files
  cannot be accessed through `open` or direct file paths" ([reviewing](https://docs.sublimetext.io/reference/package-control/reviewing.html)).
  Theme textures are resource paths, not file paths, so this should not affect them **(unverified: confirm by
  installing a tagged build as a `.sublime-package` and checking the console)**.
- `.no-sublime-package` forces an unzipped install; only allowed for bundled binaries or scripts run by an
  external app ([reviewing](https://docs.sublimetext.io/reference/package-control/reviewing.html)). Not needed here.

## Load order and overrides

Per the [extensibility guide](https://docs.sublimetext.io/guide/extensibility/packages.html):

1. `Packages/Default`
2. Shipped packages, lexicographic
3. Installed packages, lexicographic
4. Remaining loose packages in `Packages/`, lexicographic
5. `Packages/User`, always last

[packages docs](https://www.sublimetext.com/docs/packages.html) says the same in short form: "Default is always
ordered first, and User is always ordered last", others alphabetical, and ordering matters when files merge.

Consequence for theme work: a user's `Packages/User/Kojima.sublime-theme` is appended after the package's
version ([themes docs](https://www.sublimetext.com/docs/themes.html)), so users can tweak a shipped theme
without forking.

## Data directory per OS

Source: [side-by-side docs](https://www.sublimetext.com/docs/side_by_side.html) (ST4; ST3 uses the same path
ending in `3`).

| OS | Data directory |
|---|---|
| Linux | `~/.config/sublime-text` |
| macOS | `~/Library/Application Support/Sublime Text` |
| Windows | `%APPDATA%\Sublime Text` |

Portable installs use a `Data/` folder beside the executable **(unverified: not stated on the fetched pages)**.
The packages pages only define `Data/` and `Application/` abstractly. On this machine (snap, build 4215) the
data dir is `~/.config/sublime-text` per the design spec.

## Several themes in one package

- Sublime does not need theme files at the package root. This repo already assumes `kojima/Kojima.sublime-theme`
  works; the design spec lists "`extends` resolves a theme in a subfolder of the same package" as still to
  confirm. The themes docs do not say where `.sublime-theme` files may live
  ([themes docs](https://www.sublimetext.com/docs/themes.html)). Treat subfolders as **(unverified)** until
  `UI: Select Theme` lists both Kojima themes.
- Package Control puts no limit on how many themes a package holds. The naming guidance (UI themes include
  "Theme", color schemes include "Color Scheme") assumes one theme per package
  ([submitting](https://docs.sublimetext.io/guide/package-control/submitting.html)).

## Global-by-basename naming and merge behaviour

- Color schemes are "specified by filename only, not a package-based file path"
  ([color schemes docs](https://www.sublimetext.com/docs/color_schemes.html)).
- A same-named file in `Packages/User/` merges with the original. For schemes, `variables` and `globals` are
  merged with the user's keys winning, and the user's `rules` are appended
  ([color schemes docs](https://www.sublimetext.com/docs/color_schemes.html)). For themes, the user's rules are
  "appended to the original theme definition" ([themes docs](https://www.sublimetext.com/docs/themes.html)).
- Neither page says what happens when two non-User packages ship the same basename. This repo's CLAUDE.md
  asserts Sublime merges them **(unverified by the fetched docs)**. Either way the safe rule is the same:
  never reuse a basename, and never use a generic one like `Dark.sublime-theme`.
- `extends` takes a bare theme name. Rules run base first, then the extending theme; extending-theme variables
  override base variables ([themes docs](https://www.sublimetext.com/docs/themes.html)).
- Concrete: this repo's `Areimel Base.sublime-theme` is global. If it is ever split into its own package, any
  other package that also names a file `Areimel Base.sublime-theme` conflicts.

## Texture paths need the exact package folder name

[Themes docs](https://www.sublimetext.com/docs/themes.html): texture paths are "relative to the Packages/
folder", e.g. `"Theme - Default/arrow_right.png"`. Each needs an `@2x` sibling.

For this repo: `"Areimel Themes/shared/assets/x.png"`. Consequences:

- Dev symlink must be named `Areimel Themes` (`tools/install.py` does this).
- The Package Control `name` must be `Areimel Themes`. If the GitHub repo name (`sublime-text-themes`) differs,
  set `name` explicitly in the entry; the guide says to rename the local clone to match
  ([submitting](https://docs.sublimetext.io/guide/package-control/submitting.html)). The reviewing page
  checks that "Code ... reference[s] the correct package name, especially if it differs from the repo name"
  ([reviewing](https://docs.sublimetext.io/reference/package-control/reviewing.html)).
- A rename later needs `previous_names` and a rewrite of every texture path.

## Naming rules for packages

From [packagecontrol.io submitting](https://packagecontrol.io/docs/submitting_a_package) and
[docs.sublimetext.io submitting](https://docs.sublimetext.io/guide/package-control/submitting.html):

| Rule | Status for `Areimel Themes` |
|---|---|
| Avoid "Sublime" in the name | OK |
| No near-duplicates of existing names | Search the [package list](https://packagecontrol.io/search) first |
| CamelCase or underscore_notation | **Space is a mismatch.** The two guides also disagree (one says use underscores, the other says don't use snake_case). Many themes use spaces, e.g. "Theme - Default" is the guide's own example form. Reviewers may or may not object. |
| No `.` in name | OK |
| No `< > : " / \ | ? *` | OK |
| ASCII only | OK |
| UI themes should include "Theme"; color schemes "Color Scheme" | "Areimel Themes" contains "Themes"; probably fine **(unverified)** |
| Name must match folder references | See above |

## One package per repo, root is package

"Only include one package per Git repository and be sure the root of the package is the root of the
repository" ([submitting](https://docs.sublimetext.io/guide/package-control/submitting.html)). Do not add a
`packages.json`. Hosting may be public GitHub, Bitbucket or GitLab. This repo satisfies that.

## Semver tag releases

- Create a tag per version; "The tag names must be a semantic version number"
  ([submitting](https://packagecontrol.io/docs/submitting_a_package)).
- "Tags must be used in all scenarios"; branch-based versioning is deprecated
  ([reviewing](https://docs.sublimetext.io/reference/package-control/reviewing.html)).
- `tags` may be `true` or a prefix string such as `"st4107-"` to target a Sublime build range
  ([repository reference](https://docs.sublimetext.io/reference/package-control/repository.html)).
- Package Control checks for updates about hourly ([submitting](https://packagecontrol.io/docs/submitting_a_package)).
- Whether a leading `v` (`v1.0.0`) is accepted is not stated in the fetched pages **(unverified; use bare
  `1.0.0`)**.

```sh
git tag 1.0.0 && git push origin 1.0.0
```

## Channel JSON entry

Release keys from the [repository reference](https://docs.sublimetext.io/reference/package-control/repository.html):
`sublime_text` is mandatory and takes `*`, `<N`, `<=N`, `>N`, `>=N` or `min - max`; `tags` is `true` or a prefix;
`platforms` is optional (omitted means all). `details` is mandatory for default-channel submissions. `name`,
`labels`, `author`, `description`, `homepage`, `issues`, `previous_names` are optional metadata. `version`, `url`
and `date` are not allowed in the default channel.

Ready-to-adapt entry:

```json
{
	"name": "Areimel Themes",
	"details": "https://github.com/areimel/sublime-text-themes",
	"labels": ["theme", "color scheme"],
	"releases": [
		{
			"sublime_text": ">=4107",
			"tags": true
		}
	]
}
```

Notes:

- Labels are lowercase; "theme" is for UI theming and "color scheme" for syntax colors
  ([submitting](https://docs.sublimetext.io/guide/package-control/submitting.html)).
- `name` is only needed when it differs from the repo name, which it does here.
- Insert it "in alphabetical order, to the correct JSON file in the repository directory"
  ([channel README](https://github.com/sublimehq/package_control_channel)). The README does not explain how the
  `repository/*.json` files are split (reportedly by first letter **(unverified)**); look at the directory when
  submitting.
- Do not add `platforms`; themes are cross-platform.
- `$schema` and `schema_version` apply to standalone repository files, not to a single entry in the channel's
  `repository/*.json` files ([repository reference](https://docs.sublimetext.io/reference/package-control/repository.html)).

## git archive and .gitattributes

The submitting guide says to use `.gitattributes` with `export-ignore` "to exclude files that do nothing in the
package, such as images", noting it "drastically" reduces size
([submitting](https://docs.sublimetext.io/guide/package-control/submitting.html)). The PR template asks the
submitter to confirm this for "images, test files, and project files"
([PR template](https://github.com/sublimehq/package_control_channel/blob/master/.github/PULL_REQUEST_TEMPLATE.md)).
That Package Control builds installs from the repo via `git archive`-style export is the mechanism implied by
this; the fetched pages do not spell out the command **(inferred)**.

Current `.gitattributes`:

```
/docs /tools /samples /TODO.md /CLAUDE.md /.gitignore /.gitattributes   -> export-ignore
*.png binary
```

Assessment:

- Correct as it stands: dev-only directories and files are excluded; `shared/assets/*.png` still ships because
  textures are needed. `*.png binary` is fine and does not affect export.
- Gap 1: screenshots. If theme READMEs reference images, put them in an ignored location (for example
  `/screenshots` or `/docs/...`) or add them to `export-ignore`. The guide names images specifically.
- Gap 2: add `/.github export-ignore` as soon as any workflow or issue template is added.
- Optional: `/README.md` and `/kojima/README.md` may ship harmlessly; the review requires a README in the repo,
  not necessarily in the package. `LICENSE` should ship.
- Verify with: `git archive HEAD | tar -t` and confirm only theme files, `shared/`, `LICENSE` and READMEs appear.

## Submission checklist, step by step

Sources: [packagecontrol.io](https://packagecontrol.io/docs/submitting_a_package),
[docs.sublimetext.io](https://docs.sublimetext.io/guide/package-control/submitting.html),
[PR template](https://github.com/sublimehq/package_control_channel/blob/master/.github/PULL_REQUEST_TEMPLATE.md).

1. Search [Package Control](https://packagecontrol.io/search) for similar packages. Note any similar theme
   packages; the PR template asks you to name them and say why yours should still be added.
2. Settle the name (see above) and confirm it is not a near-duplicate.
3. Make sure the repo is public, root = package, one package only, no `packages.json`.
4. Delete any `.pyc` and `package-metadata.json` (none expected here). Check filenames for restricted
   characters and non-ASCII.
5. Confirm `.gitattributes` excludes everything that is not a theme asset.
6. Write a repo description and a README explaining what the package is and how to select the themes (the
   template requires both).
7. Tag a semver release (`1.0.0`) and push the tag.
8. Fork [sublimehq/package_control_channel](https://github.com/sublimehq/package_control_channel), add the entry
   above alphabetically to the correct `repository/*.json`, change nothing else.
9. Run the channel tests: install ChannelRepositoryTools and run "ChannelRepositoryTools: Test Default
   Channel" ([packagecontrol.io](https://packagecontrol.io/docs/submitting_a_package)). The channel repo also
   has `pyproject.toml` and `tools/`, so CI or local scripts may exist **(unverified)**.
10. Open the PR (one package per PR), tick every box in the template, and respond personally to the reviewer;
    the template says a human will assess long-term support.
11. Watch the PR: after two weeks without a reply the `stale` label is added; two more weeks and it is closed
    ([reviewing](https://docs.sublimetext.io/reference/package-control/reviewing.html)).

## What reviewers typically reject

All from the [reviewing page](https://docs.sublimetext.io/reference/package-control/reviewing.html) unless noted.

| Reason | Relevance here |
|---|---|
| PR touches anything beyond the targeted package (e.g. reformatting whole files) | Add one entry only |
| Branch-based versioning | Use tags |
| No README, or unintelligible | Required |
| Submitter lacks push access to the repo or owner permission | Submit from the `areimel` account |
| Similar existing package without justification; replacing one needs two weeks for its maintainer to object | Theme collections are common; explain the Kojima identity |
| Maintainer unresponsive (closed after about four weeks) | Reply promptly |
| New top-level menus; Python outside repo root; file access via `open` | N/A, no code |
| Bundled color scheme inside a language syntax package ([submitting](https://docs.sublimetext.io/guide/package-control/submitting.html)) | N/A; this is a theme package |
| Default keybindings or context-menu entries | N/A, none shipped |
| Undisclosed use of online services | N/A |

Reviewers "generally don't test packages" and the maintainer owns whether it works.

## If one theme should later be split into its own package

Options, cheapest first:

1. **Do nothing.** Users select any theme from the single package; only an update to the whole package is
   possible.
2. **Second repo, second package.** Copy the theme folder plus the files it needs from `shared/`
   (`Areimel Base.sublime-theme`, textures) into a new repo whose root is the package. Rename the texture paths
   to the new package folder. Both packages now define the same global basenames if the shared base is copied,
   so rename the copy (for example `Kojima Base.sublime-theme`) or have the new package depend on the first
   being installed. Package Control has no dependency mechanism for themes (libraries are Python-only)
   **(inferred; the [repository reference](https://docs.sublimetext.io/reference/package-control/repository.html)
   describes libraries only for Python modules)**, so a self-contained copy is safer.
3. **Mono-repo with a mirror.** Keep this repo as the source and publish a stripped package from CI. The
   channel requires the package root to be the repo root, so this means a second repo, with a build step this
   project has deliberately avoided.
4. **Use `previous_names`** if the first package is renamed, so existing installs redirect
   ([repository reference](https://docs.sublimetext.io/reference/package-control/repository.html)).

Because the shared base is global by basename, the cleanest long-term design is a base file whose name is
unique to this family (already `Areimel Base`), and per-theme packages that copy it under their own name.

## Links

- Sublime packages: https://www.sublimetext.com/docs/packages.html
- Sublime themes: https://www.sublimetext.com/docs/themes.html
- Sublime color schemes: https://www.sublimetext.com/docs/color_schemes.html
- Side-by-side install (data directories): https://www.sublimetext.com/docs/side_by_side.html
- Extensibility guide, packages (load order, overrides): https://docs.sublimetext.io/guide/extensibility/packages.html
- Submitting (packagecontrol.io): https://packagecontrol.io/docs/submitting_a_package
- Submitting (community docs): https://docs.sublimetext.io/guide/package-control/submitting.html
- Repository JSON reference: https://docs.sublimetext.io/reference/package-control/repository.html
- Reviewing checklist: https://docs.sublimetext.io/reference/package-control/reviewing.html
- Channel repo and README: https://github.com/sublimehq/package_control_channel
- PR template: https://github.com/sublimehq/package_control_channel/blob/master/.github/PULL_REQUEST_TEMPLATE.md
- Example repository.json (summarized only; its full text was not retrievable verbatim):
  https://raw.githubusercontent.com/wbond/package_control/master/example-repository.json
