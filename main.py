#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest One-Line Call — make.fun entry (fixer #2 revision).

Writes one sentence (139 chars, within the 1-160 gate) to /output/entry.txt:
a Dec 10 SOL price call built from the live tape read on 2026-12-09 ~22:20 WIB.

This is fixer #2's revision (2026-12-10 ~14:22 WIB). Fixer #1's atomic write
used tempfile.mkstemp (mode 0600) + os.replace, so entry.txt landed in
/output unreadable by anyone but the program's user — the server grade run
rejected the submission on run_completes ("entry.txt is not readable": the
grader reads outputs as a different user, so every file must be mode 0644).
This revision keeps the atomic write AND the ENTRY_SHA256 pin, but fixes
the mode: the temp file is chmod 0644 BEFORE os.replace, and the final file
is chmod 0644 again after the replace as a belt-and-braces step. The program
never chmods /output itself (the grader forbids that).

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
string constant, validated before it is written and verified by read-back.
"""

import hashlib
import os
import sys
import tempfile

ENTRY = (
    "SOL tags $65 on Dec 10: Warsh's 25bp hike is 95% priced, so the "
    "decision squeezes shorts paying negative funding after a 6% bounce "
    "off $58."
)

# SHA-256 of ENTRY, pinned so any edit to the champion line fails validation.
ENTRY_SHA256 = "e314ab1ba9a9acf8b6158e71419ce37bb405e360f6e088bdb5a9e13aa75fd094"

MIN_CHARS = 1
MAX_CHARS = 160

# Mode every output file must carry: readable by any user, as the grader
# reads /output as a different user than the program runs as.
OUTPUT_MODE = 0o644

REQUIRED_TOKENS = ("$65", "Dec 10", "25bp", "95%")
HEDGE_WORDS = ("could", "might", "maybe", "possibly")


def resolve_out_path() -> str:
    """Output path: /output/entry.txt, falling back to ./output/entry.txt.

    Prefers the harness path; any failure creating it (missing dir, read-only
    mount) falls back to a local ./output directory next to the program.
    """
    primary = "/output/entry.txt"
    try:
        os.makedirs(os.path.dirname(primary), exist_ok=True)
        probe = os.path.join(os.path.dirname(primary), ".write-probe")
        with open(probe, "w", encoding="utf-8") as fh:
            fh.write("")
        os.remove(probe)
        return primary
    except OSError:
        return os.path.join("output", "entry.txt")


def validate_entry(text: str) -> None:
    """Gate: one sentence, 1-160 chars, exact level + day + catalyst."""
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line with no surrounding whitespace")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(f"entry is {len(text)} chars, gate is 1-160")
    terminators = sum(text.count(mark) for mark in (".", "!", "?"))
    if terminators != 1 or not text.endswith("."):
        raise ValueError("entry must be exactly one sentence")
    for required in REQUIRED_TOKENS:
        if required not in text:
            raise ValueError(f"entry is missing required token: {required}")
    lowered = text.lower()
    for hedge in HEDGE_WORDS:
        if hedge in lowered:
            raise ValueError(f"entry contains a hedge word: {hedge}")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if digest != ENTRY_SHA256:
        raise ValueError("entry does not match the pinned champion hash")


def write_entry() -> str:
    """Validate, atomically write (mode 0644), and read-back-verify the entry.

    The temp file mkstemp makes is mode 0600, which the grader cannot read
    as another user — so it is chmod 0644 BEFORE os.replace moves it into
    place, and the final file is chmod 0644 again afterwards. The directory
    itself is never chmodded.
    """
    validate_entry(ENTRY)
    out_path = resolve_out_path()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    directory = os.path.dirname(out_path) or "."
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(ENTRY)
        os.chmod(tmp_path, OUTPUT_MODE)
        os.replace(tmp_path, out_path)
    except BaseException:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(out_path, OUTPUT_MODE)
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    if written != ENTRY:
        raise ValueError("read-back mismatch: entry.txt does not match ENTRY")
    validate_entry(written)
    return out_path


def main() -> int:
    out_path = write_entry()
    print(f"wrote {len(ENTRY)} chars to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
