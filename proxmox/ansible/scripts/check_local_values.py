#!/usr/bin/env python3
"""Pre-commit hook: block commits containing values from the local inventory.

Generic scanners cannot recognise a random username, key name or port, but this
hook knows them: it reads inventory/ (git-ignored) and fails if any of its values
appears in the files being committed.

Usage (called by pre-commit with the staged files):
  scripts/check_local_values.py FILE [FILE...]
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "inventory"

# Values that are not secret: never reported
IGNORED = {"no", "yes", "true", "false", "prohibit-password", "all", "22", "CHANGE_ME"}
MIN_LENGTH = 3

YAML_VALUE_RE = re.compile(r"^\s*[\w.-]+\s*:\s*(.+?)\s*$")
INI_VALUE_RE = re.compile(r"[\w.-]+=(\S+)")


def clean(value: str) -> str:
    return value.strip().strip("\"'")


def candidates(raw: str):
    """A value, plus the parts of a path that identify you (file name, home user)."""
    value = clean(raw)
    yield value
    if "/" in value:
        parts = Path(value).parts
        yield Path(value).name                       # key file name
        yield Path(value).name.removesuffix(".pub")
        if len(parts) > 2 and parts[1] == "home":    # /home/<local user>/...
            yield parts[2]


def load_values() -> set:
    values = set()
    for path in INVENTORY.rglob("*"):
        if not path.is_file():
            continue
        for line in path.read_text(errors="ignore").splitlines():
            line, _, comment = line.partition("#")
            if comment.strip() == "keep":
                continue  # declared non-sensitive (see gen_examples.py)
            if not line.strip() or line.strip() == "---" or line.lstrip().startswith("["):
                continue  # blank, YAML marker, or [group] header
            if path.suffix in (".yml", ".yaml"):
                match = YAML_VALUE_RE.match(line)
                raws = [match.group(1)] if match else []
            else:  # hosts.ini: "name key=value key=value"
                raws = [line.split()[0]] + INI_VALUE_RE.findall(line)
            for raw in raws:
                if "{{" in raw:
                    continue
                for value in candidates(raw):
                    if len(value) >= MIN_LENGTH and value not in IGNORED:
                        values.add(value)
    return values


def main(files) -> int:
    if not INVENTORY.is_dir():
        return 0  # nothing local to protect (fresh clone, CI)

    values = load_values()
    if not values:
        return 0
    # Whole-word match so that port 2222 does not match 22220, etc.
    pattern = re.compile(r"(?<![\w.-])(" + "|".join(map(re.escape, sorted(values, key=len, reverse=True))) + r")(?![\w-])")

    found = 0
    for name in files:
        path = Path(name)
        try:
            text = path.read_text(errors="ignore")
        except (OSError, IsADirectoryError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for match in pattern.finditer(line):
                found += 1
                # Do not print the value itself: the terminal output may end up in a log
                print(f"{name}:{number}: contains a value from inventory/ (column {match.start() + 1})")

    if found:
        print(f"\n{found} local value(s) found: replace them with variables or placeholders.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
