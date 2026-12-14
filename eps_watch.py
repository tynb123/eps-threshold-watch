#!/usr/bin/env python3
"""eps-threshold-watch: judge an earnings release against an EPS threshold.

Reads earnings-release text (file, stdin, or URL), extracts the reported
adjusted / non-GAAP diluted EPS, and prints a strict verdict:

    EPS  > threshold  -> YES
    EPS <= threshold  -> NO
    EPS not found     -> UNKNOWN (never guess)

Why strict? Prediction markets and "beat the number" contracts often settle
on *strictly greater than* a published threshold, which is not the same as
beating analyst consensus. A print between consensus and the threshold
beats consensus and still settles NO. This tool keeps that distinction
explicit and refuses to judge when it cannot find the number in the source
text you gave it.

No dependencies. Python 3.9+.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from dataclasses import dataclass

# Patterns are ordered: most specific (adjusted/non-GAAP diluted EPS) first.
_PATTERNS = [
    r"(?:adjusted|non-gaap)\s+(?:diluted\s+)?(?:eps|earnings per share)"
    r"[^0-9$\-]{0,40}\$?\s*(-?\d+(?:\.\d+)?)",
    r"(?:diluted\s+)?(?:eps|earnings per share)\s*(?:was|of|:|=)\s*"
    r"\$?\s*(-?\d+(?:\.\d+)?)",
    r"\$(-?\d+(?:\.\d+)?)\s+(?:adjusted\s+|non-gaap\s+)?(?:diluted\s+)?"
    r"(?:eps|earnings per share)",
]


@dataclass
class Verdict:
    eps: float | None
    threshold: float
    result: str  # YES / NO / UNKNOWN
    matched: str | None = None

    def to_dict(self) -> dict:
        return {
            "eps": self.eps,
            "threshold": self.threshold,
            "result": self.result,
            "matched_text": self.matched,
        }


def extract_eps(text: str) -> tuple[float | None, str | None]:
    """Return (eps, matched_snippet) or (None, None). Never invents a number."""
    flat = re.sub(r"\s+", " ", text)
    for pat in _PATTERNS:
        m = re.search(pat, flat, flags=re.IGNORECASE)
        if m:
            start = max(0, m.start() - 30)
            return float(m.group(1)), flat[start : m.end() + 30].strip()
    return None, None


def judge(text: str, threshold: float) -> Verdict:
    eps, matched = extract_eps(text)
    if eps is None:
        return Verdict(eps=None, threshold=threshold, result="UNKNOWN")
    return Verdict(
        eps=eps,
        threshold=threshold,
        result="YES" if eps > threshold else "NO",
        matched=matched,
    )


def _read_source(args: argparse.Namespace) -> str:
    if args.url:
        req = urllib.request.Request(
            args.url, headers={"User-Agent": "eps-threshold-watch/0.1"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
            raw = resp.read().decode("utf-8", errors="replace")
        return re.sub(r"<[^>]+>", " ", raw)
    if args.file and args.file != "-":
        with open(args.file, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--threshold", type=float, required=True,
                   help="settlement threshold; EPS must be strictly above it")
    src = p.add_mutually_exclusive_group()
    src.add_argument("--file", help="earnings release text file ('-' = stdin)")
    src.add_argument("--url", help="earnings release / IR page URL")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    args = p.parse_args(argv)

    verdict = judge(_read_source(args), args.threshold)
    if args.json:
        print(json.dumps(verdict.to_dict(), ensure_ascii=False))
    elif verdict.result == "UNKNOWN":
        print(f"UNKNOWN  no adjusted EPS found in source "
              f"(threshold {verdict.threshold}); not guessing")
    else:
        print(f"{verdict.result}  EPS {verdict.eps} vs threshold "
              f"{verdict.threshold} (strictly greater = YES)")
        print(f"  source: ...{verdict.matched}...")
    return 0 if verdict.result != "UNKNOWN" else 2


if __name__ == "__main__":
    raise SystemExit(main())
