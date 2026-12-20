# 04_seller-vetting - can I trust this seller

One job: for each checked platform, record seller quality, warranty and after-sales.

## Inputs
- Working (this run): `result.json` (platforms with price filled in)
- Reference (every run): `sg-checks.md` (sections Import type, Warranty, Safety, Retailer trust, Seller tier)

Do NOT load: `category-platforms.md`, stage 02 and 03 contracts.

## Process
1. For each `checked` platform, open the seller or store page and read: seller rating, number of ratings, seller tier (Mall or official versus normal seller, peer-to-peer), and age or follower count if shown.
2. Read buyer reviews of this seller on this listing. Record good and bad themes as `seller_good` and `seller_bad`, each with a quote and source. Use counts when you can.
3. Fill `import_type` (local set, parallel import, overseas, second-hand, or unsure), `warranty` (length and who honours it), `after_sales` (service centre, returns policy, repair), `delivery` (time, fee, click and collect).
4. For electrical items, check the safety mark and registration (see `sg-checks.md`). Record the result or `missing`.
5. For any field you cannot source, write `{"missing": true}`. If the source is unclear, write `{"unsure": true, "note": "..."}`.

## Outputs
- Seller fields filled in every `checked` row of `result.json`.

## Check
`python scripts/validate_compare.py result.json` passes. It fails if a `checked` row has a seller field left out. Missing is allowed. Silence is not.
