# 02_product-reviews - judge the product itself

One job: summarise what real buyers and reviewers say about the product, good and bad.

Skip this stage if `scope.md` says review wanted: no.

## Inputs
- Working (this run): `scope.md`
- Reference (every run): `sg-checks.md` (section Review sources and Fake reviews)

Do NOT load: `category-platforms.md`, other stage contracts.

## Process
1. Collect reviews from at least three different source types: platform reviews (Shopee, Lazada, official store), SG forums and communities (HardwareZone, Reddit), and video or professional reviews. Record each source in `review_sources_checked` with a status and reason.
2. Read with code where possible (`scripts/extract_page.py` for rating and review count; screenshots for review pages).
3. Write review items to `reviews` in `result.json`. Each item: `theme`, `sentiment` (`good` or `bad`), `detail`, `source` (URL), `quote` (verbatim text), and `count` / `of_total` if countable (for example 7 of 40).
4. For bad reviews give the most detail: what failed, how often, after how long, and how the seller or brand responded. Separate product defects from seller or delivery problems.
5. Report an honest unknown: if only 5 reviews exist, say so. Never write "most users say" without a count.
6. Flag reviews that look fake or incentivised (see `sg-checks.md`). Do not delete them. Mark them.

## Outputs
- `reviews` and `review_sources_checked` in `result.json`.

## Check
`python scripts/validate_compare.py result.json` shows no review errors: every item has a source and a quote.
