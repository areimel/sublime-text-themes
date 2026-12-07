#!/usr/bin/env python3
"""Validate the Areimel Themes Sublime Text package (standard library only).

Usage: python3 tools/validate.py [--quiet] [--contrast]
Exit status: 0 when no errors, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

ROOT = Path(os.environ.get("VALIDATE_ROOT") or Path(__file__).resolve().parent.parent)  # env: for tests
PKG_NAME = "Areimel Themes"
DEFAULT_ZIP = "Theme - Default.sublime-package"
THEME_EXT = ".sublime-theme"
THEME_EXTS = (THEME_EXT, ".hidden-theme")  # hidden themes can be extended but are not listed in the picker
SCHEME_EXTS = (".sublime-color-scheme", ".hidden-color-scheme")
JSON_EXTS = THEME_EXTS + (".sublime-settings",) + SCHEME_EXTS
PACKAGE_DIR_CANDIDATES = (
    "/snap/sublime-text/current/opt/sublime_text/Packages",
    "/opt/sublime_text/Packages",
    "/Applications/Sublime Text.app/Contents/MacOS/Packages",
    "C:/Program Files/Sublime Text/Packages",
    "C:/Program Files/Sublime Text 3/Packages",
)
HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
RAW_COLOR_RE = re.compile(r"^\s*(#|rgba?\(|hsla?\(|hwb\()", re.I)
VAR_RE = re.compile(r"var\(\s*([^)\s]+)\s*\)")
NON_COLOR_KEYS = {"name", "scope", "font_style"}
Shipped = dict[str, tuple[Path, str]]


@dataclass
class Issue:
    level: str  # error | warn | note
    file: str
    problem: str
    hint: str = ""


# ---------------------------------------------------------------- JSON loading

def strip_jsonc(text: str) -> str:
    """Blank out // and /* */ comments and trailing commas, keeping line numbers."""
    out: list[str] = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
            out.append(c)
        elif text.startswith("//", i):
            while i < n and text[i] != "\n":
                i += 1
            continue
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end < 0 else end + 2
            out.append("".join(ch if ch == "\n" else " " for ch in text[i:end]))
            i = end
            continue
        else:
            out.append(c)
        i += 1
    return remove_trailing_commas("".join(out))


def remove_trailing_commas(text: str) -> str:
    out = list(text)
    in_str = False
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if in_str:
            if c == "\\":
                i += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == ",":
            j = i + 1
            while j < n and text[j].isspace():
                j += 1
            if j < n and text[j] in "}]":
                out[i] = " "
        i += 1
    return "".join(out)


def parse_jsonc(text: str) -> Any:
    return json.loads(strip_jsonc(text))


def load_file(path: Path, rl: str, issues: Optional[list[Issue]]) -> Any:
    """Parse a JSONC file; record failures in `issues` when given."""
    try:
        return parse_jsonc(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        msg = f"invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}"
    except (OSError, UnicodeDecodeError) as e:
        msg = f"cannot read file: {e}"
    if issues is not None:
        issues.append(Issue("error", rl, msg, "check for missing commas/quotes near that line"))
    return None


# ------------------------------------------------------------ shipped packages

def find_packages_dir() -> Optional[Path]:
    env = os.environ.get("SUBLIME_PACKAGES_DIR")
    for cand in ([env] if env else []) + list(PACKAGE_DIR_CANDIDATES):
        if Path(cand).is_dir():
            return Path(cand)
    return None


def index_shipped(pkg_dir: Optional[Path]) -> Shipped:
    """Map basename of every shipped theme/scheme file to (zip, member)."""
    index: Shipped = {}
    if pkg_dir is None:
        return index
    for z in sorted(pkg_dir.glob("*.sublime-package")):
        try:
            with zipfile.ZipFile(z) as zf:
                for member in zf.namelist():
                    if member.endswith(THEME_EXTS + SCHEME_EXTS):
                        index.setdefault(member.rsplit("/", 1)[-1], (z, member))
        except zipfile.BadZipFile:
            continue
    return index


def read_zip_json(zpath: Path, member: str) -> Any:
    with zipfile.ZipFile(zpath) as zf:
        return parse_jsonc(zf.read(member).decode("utf-8"))


def zip_names(zpath: Path) -> set[str]:
    with zipfile.ZipFile(zpath) as zf:
        return set(zf.namelist())


# ------------------------------------------------------------------ repo files

def repo_files() -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        found += [Path(dirpath) / f for f in sorted(filenames) if f.endswith(JSON_EXTS)]
    return found


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def refs_in(value: Any) -> set[str]:
    """All var(name) names referenced in any string within a JSON value."""
    if isinstance(value, str):
        return set(VAR_RE.findall(value))
    items = value.values() if isinstance(value, dict) else value if isinstance(value, list) else []
    out: set[str] = set()
    for v in items:
        out |= refs_in(v)
    return out


# -------------------------------------------------------------------- UI themes

def theme_parts(data: Any) -> tuple[Optional[str], dict, list]:
    if isinstance(data, list):
        return None, {}, data
    if isinstance(data, dict):
        return data.get("extends"), data.get("variables") or {}, data.get("rules") or []
    return None, {}, []


def texture_values(rules: list) -> list[str]:
    paths: list[str] = []
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        for key, val in rule.items():
            if not re.fullmatch(r"layer\d+\.texture", key):
                continue
            if isinstance(val, dict):
                val = val.get("keyframes", [])
            paths += [v for v in (val if isinstance(val, list) else [val]) if isinstance(v, str)]
    return paths


def chain_variables(name: str, loaded: dict[str, Any], shipped: Shipped) -> tuple[set[str], bool]:
    """Variable names defined along the extends chain, and whether the chain was fully readable."""
    defined: set[str] = set()
    seen: set[str] = set()
    cur: Optional[str] = name
    while cur and cur not in seen:
        seen.add(cur)
        data = loaded.get(cur)
        if data is None and cur in shipped:
            try:
                data = read_zip_json(*shipped[cur])
            except (json.JSONDecodeError, KeyError, OSError):
                return defined, False
        if data is None:
            return defined, False
        cur, variables, _ = theme_parts(data)
        defined |= set(variables)
    return defined, True


def check_texture(path: str, rl: str, default_zip: Optional[Path], issues: list[Issue]) -> None:
    if path.startswith("var("):
        return
    if path == "":
        return  # an empty texture clears an inherited one
    if path.startswith(PKG_NAME + "/"):
        png = ROOT / path[len(PKG_NAME) + 1:]
        if not png.is_file():
            issues.append(Issue("error", rl, f"texture not found: {path}",
                                "path is relative to the repo root after 'Areimel Themes/'"))
            return
        for scale in ("@2x", "@3x"):
            if not png.with_name(png.stem + scale + png.suffix).is_file():
                issues.append(Issue("warn", rl, f"missing {scale} sibling for {path}",
                                    "add the HiDPI variants next to the 1x PNG"))
    elif path.startswith("Theme - Default/"):
        if default_zip is not None and path[len("Theme - Default/"):] not in zip_names(default_zip):
            issues.append(Issue("error", rl, f"texture not in Sublime's Default theme package: {path}"))
    else:
        issues.append(Issue("warn", rl, f"texture path has unrecognised prefix: {path}",
                            "use 'Areimel Themes/...' or 'Theme - Default/...'"))


def check_themes(files: list[Path], shipped: Shipped, default_zip: Optional[Path], issues: list[Issue]) -> None:
    themes = {p.name: p for p in files if p.name.endswith(THEME_EXTS)}
    loaded = {name: load_file(p, rel(p), None) for name, p in themes.items()}
    for name, p in themes.items():
        data = loaded[name]
        if data is None:
            continue
        rl = rel(p)
        ext, _, rules = theme_parts(data)
        if ext and ext not in themes and ext not in shipped:
            if shipped:
                issues.append(Issue("error", rl, f"extends target not found: {ext}",
                                    "must be a theme in this repo or one shipped with Sublime"))
            else:
                issues.append(Issue("note", rl, f"extends {ext}: skipped resolution (Sublime not found)"))
        defined, complete = chain_variables(name, loaded, shipped)
        if complete:
            for ref in sorted(refs_in(data) - defined):
                if not ref.startswith("--"):
                    issues.append(Issue("error", rl, f"var({ref}) is not defined in this theme or its extends chain",
                                        "define it under 'variables' in the base or this theme"))
        for tex in texture_values(rules):
            check_texture(tex, rl, default_zip, issues)
    check_variable_parity(themes, loaded, issues)


def check_variable_parity(themes: dict[str, Path], loaded: dict, issues: list[Issue]) -> None:
    groups: dict[tuple[Path, Optional[str]], list[str]] = defaultdict(list)
    for name, p in themes.items():
        if loaded[name] is not None:
            groups[(p.parent, theme_parts(loaded[name])[0])].append(name)
    for names in groups.values():
        names.sort()
        base = set(theme_parts(loaded[names[0]])[1])
        for other in names[1:]:
            cur = set(theme_parts(loaded[other])[1])
            if cur != base:
                issues.append(Issue("error", rel(themes[other]),
                                    f"overrides different variables than {names[0]}: "
                                    f"only here {sorted(cur - base)}; only in {names[0]} {sorted(base - cur)}",
                                    "sibling themes in one folder must override the same variable names"))


# ---------------------------------------------------------------- colour schemes

def check_scheme_syntax(data: dict, rl: str, issues: list[Issue]) -> None:
    variables = data.get("variables") or {}
    sections = [("globals", data.get("globals") or {})]
    sections += [(f"rules[{i}]", r) for i, r in enumerate(data.get("rules") or []) if isinstance(r, dict)]
    for where, section in sections:
        for key, val in section.items():
            if key not in NON_COLOR_KEYS and isinstance(val, str) and RAW_COLOR_RE.match(val):
                issues.append(Issue("error", rl, f"{where}.{key} is a raw colour ({val})",
                                    "define it under 'variables' and use var(name)"))
    for key, val in variables.items():
        if isinstance(val, str) and (HEX_RE.match(val) or re.match(r"^\s*(var|color)\(", val)):
            continue
        issues.append(Issue("error", rl, f"variable '{key}' has unsupported value {val!r}",
                            "use #rrggbb, #rrggbbaa, or var()/color() of other variables"))
    used = refs_in({"g": data.get("globals"), "r": data.get("rules"), "v": variables})
    for ref in sorted(used - set(variables)):
        issues.append(Issue("error", rl, f"var({ref}) is not defined in 'variables'",
                            "colour-scheme variables cannot be inherited"))


def rule_signature(rule: Any) -> tuple:
    r = rule if isinstance(rule, dict) else {}
    return (r.get("name"), r.get("scope"), r.get("font_style"),
            tuple(sorted(r.keys())), tuple(sorted(refs_in(r))))


def check_scheme_parity(group: list[tuple[str, dict]], issues: list[Issue]) -> None:
    ref_name, ref = group[0]
    for name, cur in group[1:]:
        problems: list[str] = []
        rv, cv = set(ref.get("variables") or {}), set(cur.get("variables") or {})
        if rv != cv:
            problems.append(f"variable names differ: only here {sorted(cv - rv)}; only in {ref_name} {sorted(rv - cv)}")
        rg, cg = set(ref.get("globals") or {}), set(cur.get("globals") or {})
        if rg != cg:
            problems.append(f"globals keys differ: only here {sorted(cg - rg)}; only in {ref_name} {sorted(rg - cg)}")
        rr, cr = ref.get("rules") or [], cur.get("rules") or []
        for i in range(max(len(rr), len(cr))):
            a = rule_signature(rr[i]) if i < len(rr) else None
            b = rule_signature(cr[i]) if i < len(cr) else None
            if a != b:
                problems.append(f"rules differ at index {i} (name, scope, font_style): here {b}; {ref_name} has {a}")
                break
        for p in problems:
            issues.append(Issue("error", name, p, "keep sibling schemes' rule lists identical; only variables differ"))


def check_schemes(schemes: dict[Path, dict], issues: list[Issue]) -> None:
    by_folder: dict[tuple[Path, str], list[Path]] = defaultdict(list)
    for p, data in schemes.items():
        check_scheme_syntax(data, rel(p), issues)
        by_folder[(p.parent, p.suffix)].append(p)
    for paths in by_folder.values():
        if len(paths) > 1:
            check_scheme_parity([(rel(p), schemes[p]) for p in sorted(paths)], issues)


# ---------------------------------------------------------------------- contrast

RGBA = tuple[float, float, float, float]
RGB = tuple[float, float, float]


def parse_hex(h: str) -> RGBA:
    h = h.lstrip("#")
    a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def number(token: str) -> float:
    token = token.strip()
    return float(token[:-1]) / 100 if token.endswith("%") else float(token)


def resolve(expr: str, variables: dict, depth: int = 0) -> Optional[RGBA]:
    """Resolve a colour expression to RGBA; None when unsupported."""
    expr = expr.strip()
    if depth > 10:
        return None
    if HEX_RE.match(expr):
        return parse_hex(expr)
    m = re.fullmatch(r"var\(\s*([^)\s]+)\s*\)", expr)
    if m:
        val = variables.get(m.group(1))
        return resolve(val, variables, depth + 1) if isinstance(val, str) else None
    m = re.fullmatch(r"color\((.*)\)", expr, re.S)
    bm = re.match(r"(var\([^)]*\)|#[0-9a-fA-F]{6,8})\s*(.*)", m.group(1).strip(), re.S) if m else None
    base = resolve(bm.group(1), variables, depth + 1) if bm else None
    if bm is None or base is None:
        return None
    r, g, b, a = base
    try:
        for op, arg in re.findall(r"(\w+)\(((?:[^()]|\([^()]*\))*)\)", bm.group(2)):
            if op in ("alpha", "a"):
                a = number(arg)
            elif op == "blend":
                other_s, pct = arg.rsplit(None, 1)
                other = resolve(other_s, variables, depth + 1)
                if other is None:
                    return None
                t = number(pct)
                # N% is the share of the BASE colour kept (as in Default: blend(black 75%) stays light)
                r, g, b = (x * t + y * (1 - t) for x, y in zip((r, g, b), other[:3]))
            else:
                return None
    except ValueError:
        return None
    return (r, g, b, a)


def composite(fg: RGBA, bg: RGB) -> RGB:
    a = fg[3]
    return (fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a))


def luminance(c: RGB) -> float:
    def lin(v: float) -> float:
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


def contrast_ratio(a: RGB, b: RGB) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def threshold_for(scope: str) -> float:
    parts = [s.strip() for s in (scope or "").split(",")]
    return 3.0 if any(s.startswith("comment") for s in parts) else 4.5


def check_contrast(rl: str, data: dict, show: bool, issues: list[Issue], table: list[str]) -> None:
    variables = data.get("variables") or {}
    globs = data.get("globals") or {}
    bg_raw = globs.get("background")
    bg = resolve(bg_raw, variables) if isinstance(bg_raw, str) else None
    if bg is None:
        if bg_raw is not None:
            issues.append(Issue("note", rl, "contrast skipped: cannot resolve globals.background"))
        return
    bg_rgb = composite(bg, (0, 0, 0))
    entries = [("globals.foreground", globs.get("foreground"), None, 4.5)]
    for i, rule in enumerate(data.get("rules") or []):
        if isinstance(rule, dict):
            label = f"[{i}] {rule.get('name') or rule.get('scope') or '?'}"
            entries.append((label, rule.get("foreground"), rule.get("background"), threshold_for(rule.get("scope", ""))))
    for label, fg_raw, own_bg, limit in entries:
        if not isinstance(fg_raw, str):
            continue
        fg = resolve(fg_raw, variables)
        ground = resolve(own_bg, variables) if isinstance(own_bg, str) else None
        if fg is None or (isinstance(own_bg, str) and ground is None):
            issues.append(Issue("note", rl, f"contrast skipped for {label}: cannot resolve "
                                f"{fg_raw if fg is None else own_bg}"))
            continue
        ground_rgb = composite(ground, bg_rgb) if ground else bg_rgb
        ratio = contrast_ratio(composite(fg, ground_rgb), ground_rgb)
        ok = ratio >= limit
        if show:
            table.append(f"  {rl[-44:]:44} {label[:40]:40} {ratio:6.2f} (min {limit}) {'ok' if ok else 'FAIL'}")
        if not ok:
            issues.append(Issue("error", rl, f"low contrast {ratio:.2f}:1 (min {limit}) for {label}",
                                "adjust the colour variable or the scheme background"))


# ----------------------------------------------------------------- name / widget

def check_unique_names(files: list[Path], shipped: Shipped, issues: list[Issue]) -> None:
    seen: dict[str, Path] = {}
    for p in files:
        if not p.name.endswith(THEME_EXTS + SCHEME_EXTS):
            continue
        if p.name in seen:
            issues.append(Issue("error", rel(p), f"duplicate basename (also {rel(seen[p.name])})",
                                "Sublime merges same-named files across packages; rename one"))
        seen[p.name] = p
        if p.name in shipped:
            issues.append(Issue("error", rel(p), f"collides with a file shipped in {shipped[p.name][0].name}",
                                "choose a more specific basename"))


def check_widgets(files: list[Path], issues: list[Issue]) -> None:
    names = {p.name for p in files}
    for p in files:
        m = re.fullmatch(r"Widget - (.+)\.sublime-settings", p.name)
        if not m:
            continue
        data = load_file(p, rel(p), None)
        scheme = data.get("color_scheme") if isinstance(data, dict) else None
        if data is not None and not isinstance(scheme, str):
            issues.append(Issue("error", rel(p), "missing 'color_scheme' setting"))
        elif isinstance(scheme, str) and scheme.rsplit("/", 1)[-1] not in names:
            issues.append(Issue("error", rel(p), f"color_scheme not found in repo: {scheme}",
                                "must name a .hidden-color-scheme in this repo"))
        if f"{m.group(1)}{THEME_EXT}" not in names:
            issues.append(Issue("error", rel(p), f"no matching theme '{m.group(1)}{THEME_EXT}' in repo",
                                "Sublime pairs Widget - X settings with theme X"))


# ------------------------------------------------------------------------- main

def print_report(issues: list[Issue], quiet: bool, table: list[str], count: int) -> None:
    grouped: dict[str, list[Issue]] = defaultdict(list)
    for i in issues:
        if not (quiet and i.level == "note"):
            grouped[i.file].append(i)
    for file, items in grouped.items():
        print(file)
        for i in items:
            print(f"  {i.level.upper():5} {i.problem}")
            if i.hint and i.level != "note":
                print(f"        hint: {i.hint}")
    if table:
        print("\nContrast:")
        print("\n".join(table))
    errors = sum(i.level == "error" for i in issues)
    warns = sum(i.level == "warn" for i in issues)
    print(f"\n{count} files checked: {errors} error(s), {warns} warning(s)")


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate the Areimel Themes package.")
    ap.add_argument("--quiet", action="store_true", help="print only problems (no notes)")
    ap.add_argument("--contrast", action="store_true", help="print the per-scheme contrast table")
    args = ap.parse_args()

    issues: list[Issue] = []
    table: list[str] = []
    files = repo_files()
    pkg_dir = find_packages_dir()
    shipped = index_shipped(pkg_dir)
    default_zip = pkg_dir / DEFAULT_ZIP if pkg_dir and (pkg_dir / DEFAULT_ZIP).is_file() else None
    if pkg_dir is None:
        issues.append(Issue("note", "(environment)", "skipped: Sublime packages not found; shipped-name collision "
                            "and Theme - Default checks need them (set SUBLIME_PACKAGES_DIR)"))

    schemes: dict[Path, dict] = {}
    for p in files:
        data = load_file(p, rel(p), issues)
        if data is not None and p.name.endswith(SCHEME_EXTS):
            if isinstance(data, dict):
                schemes[p] = data
            else:
                issues.append(Issue("error", rel(p), "colour scheme must be a JSON object"))
    check_unique_names(files, shipped, issues)
    check_themes(files, shipped, default_zip, issues)
    check_schemes(schemes, issues)
    for p, data in schemes.items():
        check_contrast(rel(p), data, args.contrast, issues, table)
    check_widgets(files, issues)

    print_report(issues, args.quiet, table, len(files))
    return 1 if any(i.level == "error" for i in issues) else 0


if __name__ == "__main__":
    sys.exit(main())
