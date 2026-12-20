#!/usr/bin/env python3
"""Validate result.json and render the comparison.

Usage: python scripts/validate_compare.py result.json [--render] [--format table|list]
Exit 0: valid (and rendered markdown printed with --render).
Exit 1: errors listed. Fix the data, rerun.
Standard library only.
"""
import argparse
import json
import sys
from pathlib import Path

DEFAULTS = ["Shopee", "Lazada", "FairPrice", "Taobao", "Harvey Norman", "Gain City", "Courts", "Carousell", "Official store"]
ROW_FIELDS = ["price", "deal", "total_cost", "seller_rating", "seller_good", "seller_bad",
              "warranty", "import_type", "after_sales", "delivery", "stock"]
STATUSES = {"checked", "blocked", "not_listed", "not_checked"}
METHODS = {"script", "screenshot", "text", "computed"}


def norm(s):
    return str(s).strip().lower()


def is_default(name, default):
    n = norm(name)
    return n == norm(default) or (norm(default) == "official store" and n.startswith("official"))


def claim_errors(where, c, base):
    errs = []
    if not str(c.get("value", "")).strip():
        errs.append(f"{where}: empty value (use {{\"missing\": true}} if not found)")
    m = c.get("method")
    if m not in METHODS:
        errs.append(f"{where}: method must be one of {sorted(METHODS)}")
    src = str(c.get("source", "")).strip()
    if not src:
        errs.append(f"{where}: no source")
    elif m != "computed" and not src.startswith(("http://", "https://")):
        errs.append(f"{where}: source must be a URL")
    if m in ("script", "text") and not str(c.get("quote", "")).strip():
        errs.append(f"{where}: method {m} needs a verbatim quote")
    if m == "screenshot":
        ev = c.get("evidence")
        if not ev or not (base / ev).exists():
            errs.append(f"{where}: screenshot evidence file not found: {ev}")
    if m == "computed" and not c.get("from"):
        errs.append(f"{where}: computed needs 'from' (list of field names)")
    return errs


def cell_errors(where, cell, base):
    if not isinstance(cell, dict):
        return [f"{where}: must be an object"]
    if cell.get("missing") is True:
        return []
    if cell.get("unsure") is True:
        errs = [] if cell.get("note") else [f"{where}: unsure needs a 'note'"]
        if "value" in cell:
            errs += claim_errors(where, cell, base)
        return errs
    return claim_errors(where, cell, base)


def validate(d, base):
    errs = []
    for k in ("product", "checked_at", "platforms", "skipped"):
        if k not in d:
            errs.append(f"top level: missing '{k}'")
    if errs:
        return errs
    rows, skipped = d["platforms"], d["skipped"]
    seen = set()
    for i, r in enumerate(rows):
        name = r.get("platform", f"row {i}")
        w = f"platform {name}"
        if norm(name) in seen:
            errs.append(f"{w}: duplicated")
        seen.add(norm(name))
        st = r.get("status")
        if st not in STATUSES:
            errs.append(f"{w}: status must be one of {sorted(STATUSES)}")
        elif st == "checked":
            for f in ROW_FIELDS:
                if f not in r:
                    errs.append(f"{w}: field '{f}' left out (use missing or unsure)")
                else:
                    errs += cell_errors(f"{w}.{f}", r[f], base)
        elif not str(r.get("reason", "")).strip():
            errs.append(f"{w}: status {st} needs a 'reason'")
    for s in skipped:
        if not str(s.get("reason", "")).strip():
            errs.append(f"skipped {s.get('platform')}: needs a reason")
    covered = [r.get("platform", "") for r in rows] + [s.get("platform", "") for s in skipped]
    for dflt in DEFAULTS:
        if not any(is_default(c, dflt) for c in covered):
            errs.append(f"default platform '{dflt}' is neither in platforms nor in skipped")
    if "reviews" in d:
        if not d.get("review_sources_checked"):
            errs.append("reviews: 'review_sources_checked' is required")
        for src in d.get("review_sources_checked", []):
            if src.get("status") not in STATUSES:
                errs.append(f"review source {src.get('source')}: bad status")
            elif src["status"] != "checked" and not src.get("reason"):
                errs.append(f"review source {src.get('source')}: needs a reason")
        for i, rv in enumerate(d["reviews"]):
            w = f"review {i} ({rv.get('theme')})"
            if rv.get("sentiment") not in ("good", "bad"):
                errs.append(f"{w}: sentiment must be good or bad")
            for k in ("theme", "detail", "quote"):
                if not str(rv.get(k, "")).strip():
                    errs.append(f"{w}: missing '{k}'")
            if not str(rv.get("source", "")).startswith(("http://", "https://")):
                errs.append(f"{w}: source must be a URL")
    return errs


class Refs:
    def __init__(self):
        self.urls = []

    def ref(self, src):
        if src not in self.urls:
            self.urls.append(src)
        return f"[{self.urls.index(src) + 1}]"


def fmt(cell, refs):
    if cell.get("missing"):
        return "Not found"
    note = f"Unsure: {cell['note']}" if cell.get("unsure") else ""
    if "value" in cell:
        tag = "(computed from " + ", ".join(cell.get("from", [])) + ")" if cell.get("method") == "computed" else refs.ref(cell["source"])
        v = f"{cell['value']} {tag}"
        return f"{v} ({note})" if note else v
    return note


def esc(s):
    return str(s).replace("|", "/").replace("\n", " ")


def short(cell, refs, n=34):
    """Glance text for the summary table: short value, warning mark if unsure, dash if missing."""
    if cell.get("missing"):
        return "-"
    if "value" not in cell:
        return "?"
    refs.ref(cell["source"]) if cell.get("method") != "computed" else None
    v = str(cell["value"])
    s = cell.get("short") or (v if len(v) <= n else v[: n - 1].rstrip() + "...")
    return s + (" (?)" if cell.get("unsure") else "")


def row_srcs(r, refs):
    nums = []
    for f in ROW_FIELDS:
        c = r[f]
        if "value" in c and c.get("method") != "computed":
            n = refs.ref(c["source"])[1:-1]
            if n not in nums:
                nums.append(n)
    return ",".join(nums)


def cards(checked, refs, out):
    for r in checked:
        out.append(f"**{r['platform']}**")
        for label, key in (("Price", "price"), ("Deal", "deal"), ("Total cost", "total_cost"),
                           ("Stock", "stock"), ("Delivery", "delivery"), ("Warranty", "warranty"),
                           ("Type", "import_type"), ("Seller", "seller_rating"), ("Seller good", "seller_good"),
                           ("Seller bad", "seller_bad"), ("After-sales", "after_sales")):
            if r[key].get("missing"):
                continue
            out.append(f"- {label}: {fmt(r[key], refs)}")
        out.append("")


def render(d, fmt_kind):
    refs, out = Refs(), []
    checked = [r for r in d["platforms"] if r["status"] == "checked"]
    if checked and all("total_num" in r for r in checked):
        checked.sort(key=lambda r: r["total_num"])
    out += [f"## {d['product']}", f"_Singapore, checked {d['checked_at']}. Prices and deals change. (?) = unsure, - = not found. Numbers in Src match the Sources list._", ""]
    if fmt_kind == "table" and checked:
        out.append("| Platform | Price and deal | Stock and delivery | Warranty | Src |")
        out.append("|---|---|---|---|---|")
        for r in checked:
            price = short(r["price"], refs)
            deal = short(r["deal"], refs)
            price_deal = price if deal == "-" else f"{price} - {deal}"
            stock = f"{short(r['stock'], refs)}; {short(r['delivery'], refs)}"
            out.append(f"| **{esc(r['platform'])}** | {esc(price_deal)} | {esc(stock)} | {esc(short(r['warranty'], refs))} | {row_srcs(r, refs)} |")
        out.append("")
    if checked:
        out.append("### Details per platform")
        cards(checked, refs, out)
    if d.get("reviews"):
        out.append("### Product reviews")
        for sent, title in (("bad", "Bad"), ("good", "Good")):
            items = [x for x in d["reviews"] if x["sentiment"] == sent]
            out.append(f"**{title}**" if items else f"**{title}**: none found")
            for x in items:
                n = f" ({x['count']} of {x['of_total']})" if "count" in x and "of_total" in x else ""
                out.append(f"- {x['theme']}{n}: {x['detail']} \"{x['quote']}\" {refs.ref(x['source'])}")
        out.append("")
        out.append("Review sources not read: " + ("; ".join(f"{x['source']} ({x['status']}: {x['reason']})" for x in d.get("review_sources_checked", []) if x["status"] != "checked") or "none"))
        out.append("")
    other = [r for r in d["platforms"] if r["status"] != "checked"]
    if other or d["skipped"]:
        out.append("### Not compared")
        for r in other:
            out.append(f"- {r['platform']}: {r['status']} ({r['reason']})")
        for s in d["skipped"]:
            out.append(f"- {s['platform']}: skipped ({s['reason']})")
        out.append("")
    gaps = {}
    for r in checked:
        for f in ROW_FIELDS:
            c = r[f]
            if c.get("missing"):
                gaps.setdefault(r["platform"], []).append(f"{f} not found")
            elif c.get("unsure"):
                gaps.setdefault(r["platform"], []).append(f"{f} unsure: {c['note']}")
    out.append("### Gaps")
    out += [f"- {p}: " + "; ".join(v) for p, v in gaps.items()] or ["- none"]
    out += ["", "### Sources"] + [f"{i + 1}. {u}" for i, u in enumerate(refs.urls)]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--format", choices=("table", "list"), default="table")
    a = ap.parse_args()
    path = Path(a.file)
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"cannot read {path}: {e}")
        return 1
    errs = validate(d, path.parent)
    if errs:
        print(f"FAIL: {len(errs)} problem(s)")
        for e in errs:
            print(f"- {e}")
        return 1
    if a.render:
        print(render(d, a.format))
    else:
        print("pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
