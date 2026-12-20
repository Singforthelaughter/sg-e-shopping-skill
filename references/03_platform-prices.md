# 03_platform-prices - price and deal per platform

One job: for each planned platform, record the exact model's price, current deal and stock.

## Inputs
- Working (this run): `scope.md`
- Reference (every run): `platforms.md`
- Reference (every run): `sg-checks.md` (sections Total cost and Fake discounts)

Do NOT load: `category-platforms.md`, stage 02 and 04 contracts.

## Process
1. For each platform in the plan, find the listing for the exact model. Use the search URL in `platforms.md`.
2. On the listing page run `python scripts/extract_page.py <url>`. Exit code 0 gives price, stock and rating claims with a quote. Copy them into `result.json`.
3. If the script exits non-zero (blocked, or no structured data), open the page in the browser, take a screenshot, read the price and deal off it, and store the screenshot path as `evidence` with method `screenshot`.
4. Record the deal: vouchers, bank or card promo, sale event, bundle, cashback. Each deal needs a source. If you see none, set `deal` to `{"missing": true}`. Do not write "no deal" unless the page says so.
5. Compute `total_cost` only from sourced parts: price, voucher, delivery fee, GST or import fees. Use method `computed` and list the field names in `from`. If a part is missing, mark `total_cost` unsure and say which part.
6. Set the platform `status`: `checked`, `blocked` (reason), `not_listed`, or `not_checked` (reason).

## Outputs
- One entry per planned platform in `platforms` in `result.json`, with price, deal, total_cost, stock and delivery.

## Check
Every planned platform has a status. Every price is read by script or screenshot, not summarised from prose. `validate_compare.py` passes the price cells.
