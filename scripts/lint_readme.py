#!/usr/bin/env python3
"""Lint the entry lists in README.md. Python 3 stdlib only.

Checks entries under "## Games" (### categories), "## Tools & Frameworks"
and "## Directories": entry format, alphabetical order, duplicate URLs and
tracking parameters. Prints file:line: message and exits 1 on errors.
"""
import re
import sys
import unicodedata
from urllib.parse import urlsplit, urlunsplit

SECTIONS = ("Games", "Tools & Frameworks", "Directories")
URL = r"(?:[^()\s]|\([^()\s]*\))+"
ENTRY = re.compile(
    r"^- \[(?P<name>(?:[^\[\]]|\[[^\[\]]*\])+)\]\((?P<url>https?://" + URL + r")\) - (?P<desc>\S.*)$"
)
TRACKING = re.compile(r"(^|[&;])(utm_[a-z]+|ref|aff|affiliate|fbclid|gclid)=", re.I)


def norm_url(url):
    """Lowercase scheme and host only, drop www and trailing slash, treat http like https."""
    p = urlsplit(url)
    host = (p.hostname or "").removeprefix("www.")
    if p.port:
        host += f":{p.port}"
    return urlunsplit(("https", host, p.path.rstrip("/"), p.query, p.fragment))


def sort_key(name):
    text = unicodedata.normalize("NFKD", name)
    return "".join(c for c in text if not unicodedata.combining(c)).casefold()


def lint(text, path="README.md"):
    """Return a list of 'path:line: message' strings."""
    errors = []
    seen = {}
    top = None  # current "## " heading
    group = None  # key of the current ordered group
    prev = None  # (name, line) of the previous entry in the group
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            top = line[3:].strip()
            group, prev = (top,), None
            continue
        if line.startswith("### "):
            group, prev = (top, line[4:].strip()), None
            continue
        if top not in SECTIONS or not line.startswith("- "):
            continue
        if top == "Games" and len(group) == 1:
            continue  # list line outside a genre
        m = ENTRY.match(line)
        if not m:
            errors.append(f"{path}:{n}: entry does not match '- [Name](https://...) - Text.'")
            continue
        name, url, desc = m["name"], m["url"], m["desc"].strip()
        first = desc.lstrip("\"'(\u201c\u2018") or " "
        if not (first[0].isupper() or first[0].isdigit()):
            errors.append(f"{path}:{n}: description must start with a capital letter ({name})")
        if not desc.endswith("."):
            errors.append(f"{path}:{n}: description must end with a period ({name})")
        if TRACKING.search(urlsplit(url).query):
            errors.append(f"{path}:{n}: tracking parameter in URL ({name})")
        key = norm_url(url)
        if key in seen:
            errors.append(f"{path}:{n}: duplicate URL, first used on line {seen[key]} ({name})")
        else:
            seen[key] = n
        if prev and sort_key(name) < sort_key(prev[0]):
            errors.append(
                f"{path}:{n}: '{name}' is out of order, it belongs before '{prev[0]}' (line {prev[1]})"
            )
        prev = (name, n)
    return errors


def main(argv):
    path = argv[1] if len(argv) > 1 else "README.md"
    with open(path, encoding="utf-8") as fh:
        errors = lint(fh.read(), path)
    for e in errors:
        print(e)
    if errors:
        print(f"{len(errors)} problem(s) found.")
        return 1
    print("README lint passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
