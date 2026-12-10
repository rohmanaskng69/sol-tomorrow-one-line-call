#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest One-Line Call — make.fun entry.

Writes one sentence (139 chars, within the 1-160 gate) to /output/entry.txt:
a Dec 10 SOL price call built from the live tape read on 2026-12-09 ~22:20 WIB.

Tape behind the call (spot SOL ~$62.50, CoinGecko/Coinbase/Kraken/OKX
convergent; +6% on the day off the $58.58 low; OKX perp funding negative,
so shorts pay to fade the bounce; 14d ATR ~$3-4, so $65 sits ~1 sigma
above spot at a round-number magnet):
  - FOMC decision Wed Dec 9, 19:00 UTC: consensus 25bp HIKE to 4.00-4.25%,
    ~95% priced (CME FedWatch, Reuters 93/93 economists). A hike this
    priced-in is a relief/squeeze setup, not a shock.
  - Direction from >=2 positioning signals: negative funding while price
    rises off the low (shorts leaning against the bounce = squeeze fuel),
    plus the 95%-priced hike removing the event risk.
  - The line names the level ($65), the day (Dec 10), the catalyst (Warsh's
    25bp hike, 95% priced) and the mechanism (negative-funding shorts
    squeezed after a 6% bounce off $58) in one sentence, no hedge words.

Deterministic: no network, no randomness, no clock. The output is a fixed
string constant, validated before it is written.
"""

import os
import sys

ENTRY = (
    "SOL tags $65 on Dec 10: Warsh's 25bp hike is 95% priced, so the "
    "decision squeezes shorts paying negative funding after a 6% bounce "
    "off $58."
)

MIN_CHARS = 1
MAX_CHARS = 160


def resolve_out_path() -> str:
    """Output path: /output/entry.txt, falling back to ./output/entry.txt."""
    for candidate in ("/output/entry.txt", "output/entry.txt"):
        parent = os.path.dirname(candidate)
        if os.path.isdir(parent) or parent in ("", "."):
            return candidate
    return "/output/entry.txt"


def validate_entry(text: str) -> None:
    """Gate: one sentence, 1-160 chars, exact level + day + catalyst."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(f"entry is {len(text)} chars, gate is 1-160")
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    for required in ("$65", "Dec 10", "25bp", "95%"):
        if required not in text:
            raise ValueError(f"entry is missing required token: {required}")
    if any(hedge in text.lower() for hedge in ("could", "might", "maybe", "possibly")):
        raise ValueError("entry contains a hedge word")


def write_entry() -> str:
    validate_entry(ENTRY)
    out_path = resolve_out_path()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY)
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    if written != ENTRY:
        raise ValueError("read-back mismatch: entry.txt does not match ENTRY")
    return out_path


def main() -> int:
    out_path = write_entry()
    print(f"wrote {len(ENTRY)} chars to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
