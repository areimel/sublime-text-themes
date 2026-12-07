#!/usr/bin/env python3
"""Link this repo into Sublime Text's Packages folder as "Areimel Themes" (standard library only).

Usage: python3 tools/install.py [--remove | --status]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LINK_NAME = "Areimel Themes"


def data_dir() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Sublime Text"
    if sys.platform.startswith("win"):
        return Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "Sublime Text"
    return Path.home() / ".config" / "sublime-text"


def link_path() -> Path:
    return data_dir() / "Packages" / LINK_NAME


def points_here(link: Path) -> bool:
    """True for a symlink (or Windows junction) that resolves to this repo."""
    try:
        return (link.is_symlink() or is_junction(link)) and link.resolve() == REPO.resolve()
    except OSError:
        return False


def is_junction(link: Path) -> bool:
    return hasattr(link, "is_junction") and link.is_junction()


def describe(link: Path) -> str:
    if not os.path.lexists(link):
        return "not installed"
    if points_here(link):
        return f"installed: {link} -> {REPO}"
    if link.is_symlink():
        return f"link points elsewhere: {link} -> {os.readlink(link)}"
    return f"a real {'directory' if link.is_dir() else 'file'} exists at {link}"


def make_link(link: Path) -> None:
    try:
        os.symlink(REPO, link, target_is_directory=True)
    except OSError as e:
        if not sys.platform.startswith("win"):
            raise
        print(f"Symlink failed ({e}); falling back to a directory junction.")
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(REPO)], check=True)


def remove_link(link: Path) -> None:
    if is_junction(link):
        os.rmdir(link)
    else:
        link.unlink()


def do_install() -> int:
    link = link_path()
    if points_here(link):
        print(f"Already installed: {link} -> {REPO}")
    elif os.path.lexists(link):
        print(f"Refusing to overwrite: {describe(link)}", file=sys.stderr)
        print("Move or delete it yourself (it may hold files you want), then re-run this script.", file=sys.stderr)
        return 1
    else:
        link.parent.mkdir(parents=True, exist_ok=True)
        make_link(link)
        print(f"Linked {link} -> {REPO}")
    print('\nNext steps in Sublime Text, open the command palette and run:\n'
          '  "UI: Select Theme"         then pick a theme from Areimel Themes\n'
          '  "UI: Select Color Scheme"  then pick the matching colour scheme')
    return 0


def do_remove() -> int:
    link = link_path()
    if not os.path.lexists(link):
        print(f"Nothing to remove: {link} does not exist.")
        return 0
    if not points_here(link):
        print(f"Refusing to remove: {describe(link)}", file=sys.stderr)
        print("Only a link pointing at this repo is removed; delete anything else manually.", file=sys.stderr)
        return 1
    remove_link(link)
    print(f"Removed {link}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Install Areimel Themes into Sublime Text via a symlink.")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--remove", action="store_true", help="remove the link (only if it points at this repo)")
    group.add_argument("--status", action="store_true", help="report the current state and exit")
    args = ap.parse_args()
    if args.status:
        print(describe(link_path()))
        return 0
    return do_remove() if args.remove else do_install()


if __name__ == "__main__":
    sys.exit(main())
