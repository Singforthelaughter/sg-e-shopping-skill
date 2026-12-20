---
name: sg-shopping-compare
description: Use when buying in SG to compare prices, deals, reviews.
version: 0.1.0
author: Boon, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [shopping, singapore, price-comparison, reviews]
    related_skills: [product-price-monitor]
---

# SG Shopping Compare

Helps a Singapore shopper decide where to buy a product: judge the product, check only the platforms that matter for that product category, vet each seller, and return one readable comparison. Every fact carries a source. Anything not found is shown as missing.

Singapore only for now (SGD, SG platforms, SG warranty and consumer rules).

## When to Use

- The user in Singapore wants to buy something and asks where it is cheapest, which seller to trust, or whether the product is any good.
- Don't use for: price alerts over time (use `product-price-monitor`), or shoppers outside Singapore.

## Hard rules (apply to every stage)

1. **No source, no claim.** Every price, deal, rating, warranty or review theme needs a source URL plus how it was read (see Evidence ladder). If you cannot source it, mark it `missing` or `unsure`. Never fill a gap from memory or training data. Prices from memory are never used.
2. **Deterministic first.** Read facts with code, not by summarising prose. Evidence ladder, in order:
   1. `python scripts/extract_page.py <url>` (structured data: price, stock, rating).
   2. Browser screenshot of the listing, then read the value off the screenshot and save the file as `evidence`.
   3. Quoted text from the page (`quote` must be a verbatim snippet). Last resort.
3. **Say what was checked.** Every planned platform ends as `checked`, `blocked`, `not_listed` or `not_checked`, with a reason. Silence is not allowed.
4. **Check the table with code.** Save each page's text as you read it (`sources/<n>.txt`, plus `sources/index.json` mapping URL to file). Write `result.json`, then run `python scripts/check_quotes.py result.json sources/index.json` and `python scripts/validate_compare.py result.json --render`. If it fails, fix the data and rerun. Never hand-write the final table.
5. **Chat first.** Show the result in chat. Afterwards ask whether the user wants it saved to a note or another tool they use. Never save without asking.

## Pipeline

Working files go in a run folder outside this skill (for example `sg-shopping-runs/<date>-<product-slug>/`). Only `references/category-platforms.md` is edited inside the skill.

| Stage | Contract | Output |
|---|---|---|
| 1 Scope | `references/01_scope.md` | `scope.md` |
| 2 Product reviews | `references/02_product-reviews.md` | `reviews` in `result.json` |
| 3 Platform prices and deals | `references/03_platform-prices.md` | `platforms` in `result.json` |
| 4 Seller vetting | `references/04_seller-vetting.md` | seller fields in `result.json` |
| 5 Compare and learn | `references/05_compare.md` | table in chat, updated platform map |

Shared references (load only when a stage names them):
- `references/platforms.md`: default SG platforms, search URLs, access notes.
- `references/category-platforms.md`: which platforms to search per product category. This is the learned list. Refine it over time.
- `references/sg-checks.md`: Singapore-specific checks (parallel import, GST, safety mark, fake discounts, review sources).
- `templates/result.example.json`: the exact shape `result.json` must have.

Load one stage contract at a time. Do not load the other stages' references.

## Pitfalls

- Shopee, Lazada and Carousell often block scripts. Treat a blocked script as normal: fall to a screenshot, or mark `blocked` with the reason.
- A price on a search results page may be a "from" price for another variant. Confirm the exact model on the listing page.
- A struck-through "original price" is not proof of a deal. Use it only with a source, and flag it as unverified.
- Do not search every platform. Use the category map. Skipped platforms are listed with a reason.

## Verification

- `python scripts/validate_compare.py result.json` exits 0.
- Every default platform is either in `platforms` or in `skipped` with a reason.
- The reply in chat is the validator's rendered output, with the recommendation under it.
