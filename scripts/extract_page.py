#!/usr/bin/env python3
"""Read price, stock and rating from a product page with structured data.

Usage: python scripts/extract_page.py <url>
Exit 0: JSON with claims (each has value, source, method, quote).
Exit 2: blocked or no structured data. JSON says why. Use a screenshot instead.
Standard library only.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
BLOCK_WORDS = ("captcha", "verify you are human", "access denied", "unusual traffic")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-SG,en;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # network, DNS, timeout
        return 0, str(e)


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def json_ld(html):
    out = []
    pat = r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>'
    for raw in re.findall(pat, html, re.S | re.I):
        try:
            out.append(json.loads(raw.strip()))
        except ValueError:
            continue
    return out


def type_has(node, name):
    t = node.get("@type")
    return name in t if isinstance(t, list) else t == name


def claim(value, url, quote):
    return {"value": value, "source": url, "method": "script", "quote": quote[:300]}


def extract(url, html):
    claims, name = {}, None
    for block in json_ld(html):
        for node in walk(block):
            if type_has(node, "Product"):
                name = name or node.get("name")
                rating = node.get("aggregateRating")
                if isinstance(rating, dict) and "listing_rating" not in claims:
                    v = f"{rating.get('ratingValue')}/5 from {rating.get('reviewCount') or rating.get('ratingCount')} ratings"
                    claims["listing_rating"] = claim(v, url, json.dumps(rating))
            if type_has(node, "Offer") or type_has(node, "AggregateOffer"):
                price = node.get("price", node.get("lowPrice"))
                if price is not None and "price" not in claims:
                    cur = node.get("priceCurrency", "")
                    claims["price"] = claim(f"{cur} {price}".strip(), url, json.dumps(node))
                avail = node.get("availability")
                if avail and "stock" not in claims:
                    claims["stock"] = claim(str(avail).rsplit("/", 1)[-1], url, json.dumps(node))
    if "price" not in claims:
        amt = re.search(r'<meta[^>]+property=["\'](?:product|og):price:amount["\'][^>]+content=["\']([^"\']+)', html, re.I)
        cur = re.search(r'<meta[^>]+property=["\'](?:product|og):price:currency["\'][^>]+content=["\']([^"\']+)', html, re.I)
        if amt:
            claims["price"] = claim(f"{cur.group(1) if cur else ''} {amt.group(1)}".strip(), url,
                                    f"meta price:amount={amt.group(1)} currency={cur.group(1) if cur else ''}")
    return name, claims


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 64
    url = sys.argv[1]
    status, html = fetch(url)
    result = {"url": url, "fetched_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"), "http": status}
    low = html.lower()
    if status in (0, 403, 429, 503) or status >= 400:
        result.update(status="blocked", reason=f"HTTP {status} {html[:120] if status == 0 else ''}".strip())
    elif any(w in low for w in BLOCK_WORDS) and len(html) < 20000:
        result.update(status="blocked", reason="page looks like a bot check")
    else:
        name, claims = extract(url, html)
        result["name"] = name
        result["claims"] = claims
        if "price" in claims:
            result["status"] = "ok"
        else:
            result.update(status="no_structured_data", reason="no Offer/price in JSON-LD or meta tags")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    sys.exit(main())
