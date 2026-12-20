"""Checks every sosctl command the pages name against the help of a release's sosctl.

Usage: sosctl-commands.py HELP-FILE PAGE.md...

A command is `sosctl <directory> <command> [<subcommand>] [--option...]` (the directory a path or „…”), or
`sosctl <command>` in a sentence. The command and the subcommand must be in the help; an option must be on the
help line of that command, unless the line leaves its options open („…”). Prints every mismatch and exits 1 on one.
"""
import re
import sys

WORD = re.compile(r"[a-z][a-z-]*\Z")


def commands(help_text):
    entries = []
    for line in help_text.splitlines():
        if line.startswith("sosctl <könyvtár> "):
            words = line.split()[2:]
            subs = set(words[1].split("|")) if len(words) > 1 and re.fullmatch(r"[a-z][a-z|-]*", words[1]) else None
            entries.append({"command": words[0], "subs": subs, "options": set(re.findall(r"--[a-z][a-z-]*", line)),
                            "open": line.rstrip().endswith("…")})
        elif line.startswith((" ", "\t")) and entries:
            entries[-1]["options"] |= set(re.findall(r"--[a-z][a-z-]*", line))
        elif line.startswith("sosctl "):
            entries.append({"command": line.split()[1], "subs": None, "options": set(), "open": True})
    return entries


def uses(text):
    for number, line in enumerate(text.splitlines(), 1):
        for match in re.finditer(r"sosctl ((?:/\S+|…) )?([a-z][a-z-]*)([^`\n|;&]*)", line):
            words = match[3].split()
            sub = words[0] if words and WORD.match(words[0]) and match[1] else None
            options = [w.split("=")[0] for w in words if w.startswith("--")] if match[1] else []
            yield number, match[0].strip(), match[2], sub, options


def problems(entries, path, text):
    for number, used, command, sub, options in uses(text):
        same = [e for e in entries if e["command"] == command]
        if not same:
            yield f"{path}:{number}: no sosctl command '{command}': {used}"
            continue
        with_subs = [e for e in same if e["subs"] is not None]
        if sub is not None and with_subs:
            same = [e for e in with_subs if sub in e["subs"]]
            if not same:
                yield f"{path}:{number}: no sosctl command '{command} {sub}': {used}"
                continue
        else:
            same = [e for e in same if e["subs"] is None] or same
        if any(e["open"] for e in same):
            continue
        known = set().union(*(e["options"] for e in same))
        for option in options:
            if option not in known:
                yield f"{path}:{number}: sosctl {command}{' ' + sub if sub and with_subs else ''} has no {option}: {used}"


def main(argv):
    entries = commands(open(argv[1], encoding="utf-8").read())
    if not entries:
        print("the help names no command")
        return 1
    found = [p for path in argv[2:] for p in problems(entries, path, open(path, encoding="utf-8").read())]
    for line in found:
        print(line)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
