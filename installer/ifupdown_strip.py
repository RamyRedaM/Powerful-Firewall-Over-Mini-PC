#!/usr/bin/env python3
"""Comment out the ifupdown configuration of some interfaces so NetworkManager can take them over.

    ifupdown_strip.py /etc/network/interfaces enp1s0 enp2s0

Every `iface <name> ...` block (with its indented options) is commented out, and
<name> is removed from `auto` / `allow-hotplug` lines. Everything else (loopback,
`source` lines, other interfaces) is kept as it is. Used by ff-cutover on Debian
netinst installs; the original file is backed up first and restored on rollback.
"""
from __future__ import annotations

import sys

STANZA = ("iface", "mapping", "auto", "source", "source-directory", "rename")


def strip(text: str, names: set[str]) -> str:
    out: list[str] = []
    in_block = False
    for line in text.splitlines():
        s = line.strip()
        words = s.split()
        first = words[0] if words else ""
        if first in STANZA or first.startswith("allow-"):
            in_block = False
            if first in ("iface", "mapping") and len(words) > 1 and words[1] in names:
                in_block = True
                out.append("# ff-cutover: " + line)
                continue
            if (first == "auto" or first.startswith("allow-")) and any(w in names for w in words[1:]):
                keep = [w for w in words[1:] if w not in names]
                out.append("# ff-cutover: " + line)
                if keep:
                    out.append(" ".join([first] + keep))
                continue
            out.append(line)
            continue
        if in_block and s and not s.startswith("#"):
            out.append("# ff-cutover: " + line)
            continue
        out.append(line)
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    path, names = argv[1], {n for n in argv[2:] if n}
    with open(path) as f:
        text = f.read()
    new = strip(text, names)
    if new != text:
        with open(path, "w") as f:
            f.write(new)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
