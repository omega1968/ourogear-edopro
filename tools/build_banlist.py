#!/usr/bin/env python3
"""Generate and validate the standalone Ourogear TCG banlist."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "banlist" / "base-tcg-2026-10.txt"
OVERRIDES = ROOT / "banlist" / "overrides.json"
OUT = ROOT / "lflists" / "Ourogear-TCG.lflist.conf"


def render() -> tuple[str, dict[int, int]]:
    meta = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    base_text = BASE.read_text(encoding="utf-8")
    if [line for line in base_text.splitlines() if line.startswith("!")] != ["!2026.10 TCG"]:
        raise ValueError("Unexpected TCG base version; review the base and overrides before updating.")
    entries = {}
    for line in base_text.splitlines():
        if not line or line.startswith(("#", "!")):
            continue
        match = re.fullmatch(r"(\d+)\s+([012])\s+--(.+)", line)
        if not match:
            raise ValueError(f"Malformed base banlist entry: {line}")
        cid, limit = int(match[1]), int(match[2])
        if cid in entries:
            raise ValueError(f"Duplicate base ID: {cid}")
        entries[cid] = (limit, line)

    seen = set()
    cards = {c["id"]: c["name"] for c in json.loads((ROOT / "database" / "cards.json").read_text(encoding="utf-8"))}
    for card in meta["restrictions"]:
        cid, limit, name = card["id"], card["limit"], card["name"]
        if cid in seen or limit not in (0, 1, 2):
            raise ValueError(f"Invalid or duplicate override: {card}")
        seen.add(cid)
        if cid >= 990071001 and cid <= 990071099 and cards.get(cid) != name:
            raise ValueError(f"Unknown Ourogear card or mismatched name: {card}")
        if cid in entries and limit > entries[cid][0]:
            raise ValueError(f"Override would loosen TCG restriction for {name}")
        entries[cid] = (limit, f"{cid} {limit} --{name}")

    lines = [
        f'# Based on Project Ignis 2026.10 TCG; source blob {meta["base_blob_sha"]}',
        f'!{meta["format"]}',
    ]
    for limit, heading in enumerate(("Forbidden", "Limited", "Semi-limited")):
        lines.append(f"#{heading}")
        lines.extend(line for n, line in entries.values() if n == limit)
    return "\n".join(lines) + "\n", {cid: n for cid, (n, _) in entries.items()}


def check() -> None:
    expected, limits = render()
    if OUT.read_text(encoding="utf-8") != expected:
        raise ValueError("Generated banlist is stale; run python tools/build_banlist.py")
    deck = ROOT / "deck" / "Ourogear-Test.ydk"
    counts = Counter(int(line) for line in deck.read_text(encoding="utf-8").splitlines() if line.isdigit())
    for cid, count in counts.items():
        if count > limits.get(cid, 3):
            raise ValueError(f"Test deck exceeds Ourogear TCG limit for {cid}: {count}")
    print(f"Ourogear TCG banlist validated: {len(limits)} restricted IDs; test deck legal.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify the committed list and sample deck")
    args = parser.parse_args()
    if not args.check:
        text, _ = render()
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text, encoding="utf-8")
    check()


if __name__ == "__main__":
    main()
