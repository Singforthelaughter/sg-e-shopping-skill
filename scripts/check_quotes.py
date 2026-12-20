#!/usr/bin/env python3
"""Check that every quote in result.json appears in the saved source text.

Usage: python scripts/check_quotes.py result.json sources/index.json
index.json maps a source URL to a saved text file (path relative to index.json).
Save each page's text (DOM text, extractor output or fetched markdown) when you read it.
Exit 0: all quotes found. Exit 1: lists quotes not found (fix the quote or the cell).
Skips method 'computed' and 'screenshot'. Standard library only.
"""
import json
import re
import sys
from pathlib import Path


def norm(s):
    return re.sub(r"\s+", " ", str(s).replace("\\/", "/").replace('\\"', '"')).strip().lower()


def cells(d):
    for r in d.get("platforms", []):
        for k, v in r.items():
            if isinstance(v, dict) and v.get("quote"):
                yield f"{r['platform']}.{k}", v
    for i, rv in enumerate(d.get("reviews", [])):
        yield f"review {i} ({rv.get('theme')})", rv


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 64
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    idx_path = Path(sys.argv[2])
    idx = json.loads(idx_path.read_text(encoding="utf-8"))
    bad = []
    for where, c in cells(d):
        if c.get("method") in ("computed", "screenshot"):
            continue
        f = idx.get(c.get("source"))
        if not f:
            bad.append(f"{where}: no saved source for {c.get('source')}")
            continue
        text = norm((idx_path.parent / f).read_text(encoding="utf-8", errors="ignore"))
        if norm(c["quote"]) not in text:
            bad.append(f"{where}: quote not found in {f}: {c['quote'][:80]}")
    if bad:
        print(f"FAIL: {len(bad)} quote(s) not found")
        print("\n".join(f"- {b}" for b in bad))
        return 1
    print("pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
