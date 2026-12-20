# SG e-shopping skill

A skill that lets an AI agent compare where to buy a product in Singapore, and say where each fact came from.

You give it a product. It reviews the product, checks the right shops for that kind of product, and returns one table of price, deal, stock, delivery and warranty. Every fact has a source link. Anything it could not find is marked as missing or unsure, never guessed.

## For humans

### The problem

- Many places sell the same item: Shopee, Lazada, FairPrice, Taobao, Harvey Norman, Gain City, Courts, Carousell, the brand's own store, and more.
- Checking each one for price, deals and reviews takes a long time, and it is hard to remember it all.
- Asking a general AI agent often fails. It may skip the right shop, rely on memory, or state a price it never read. Then you have to trust it or redo the work.

### What you get

1. **A product review first (if you want it).** Good and bad points across sources, with the bad in detail: what fails, how often, how long it lasts.
2. **A comparison across the shops that matter for that product.** The skill keeps a list of which shops to search for which kind of product. It does not search everything.
3. **One readable table**, sorted cheapest first, then a detail section per shop (price, deal, total cost, stock, delivery, warranty, local set or parallel import, seller good and bad, after-sales).
4. **An honest gaps list.** Shops it could not read (login walls, bot blocks) and facts it could not find are listed, with the reason.

Singapore only for now (SGD, Singapore shops, Singapore warranty and consumer rules).

### What it looks like

From the worked example in [`examples/`](examples/) (Ninja Combi SFP701SM, checked 20 Dec 2026):

```
Platform       Price and deal             Stock; delivery                  Warranty
Best Denki     S$559 - S$140 off          In stock; -                      -
Gain City      S$599 - 12% off at cart?   In stock; same-day if <4pm       1 yr
Lazada         S$597.96 +1.99 ship        Pre-order; 30 Dec-2 Jan          1 yr local
FairPrice      S$599 - S$100 off          Out of stock; -                  1 yr local
Harvey Norman  S$699 (unconfirmed) (?)    In stock? (?); -                 -
```

`(?)` means unsure. `-` means not found. The full version has a source number on every row and a sources list.

### How to use it

Ask your agent, for example:

- "I want to buy a Ninja Combi SFP701SM. Where should I buy it?"
- "Compare prices and reviews for a Dyson V12 in Singapore."

The agent will first confirm the exact model, your budget, how soon you need it, and whether you want the product review first. It then runs the steps below and replies in chat. It asks before saving anything to a note or another tool.

If you name a shop (for example "also check Best Denki"), the skill remembers it for that product category.

### What it does not do

- It does not buy anything.
- It does not watch prices over time. Use a price-monitor skill for that.
- It cannot read every shop. Shopee shows a login wall to scripts, and some sites block automated reads. These show as `blocked` in the result.
- It does not replace checking the listing before you pay. Prices and deals change; every result carries a timestamp.

## For agents

### Install

Copy this folder into your agent's skills directory (for Hermes: `skills/sg-shopping-compare/`). Entry file: [`SKILL.md`](SKILL.md). Requirements: Python 3 (standard library only), internet access, and a browser tool for pages that block scripts. Without code execution the rules still apply, but nothing is code-checked.

### Hard rules

1. **No source, no claim.** Every price, deal, rating, warranty or review theme needs a source URL and how it was read. Never fill a gap from memory.
2. **Read with code first.** Order: `scripts/extract_page.py`, then a screenshot saved as evidence, then a verbatim quote from the page.
3. **Say what was checked.** Every planned platform ends as `checked`, `blocked`, `not_listed` or `not_checked`, with a reason.
4. **Check with code.** Save each page's text, write `result.json`, then run `check_quotes.py` and `validate_compare.py`. Do not hand-write the final table.
5. **Chat first.** Show the result in chat, then ask whether to save it somewhere.

### Pipeline

Work in a run folder outside the skill. Load one stage contract at a time.

| Stage | Contract | Output |
|---|---|---|
| 1 Scope: confirm exact model, pick platforms from the category map | [`references/01_scope.md`](references/01_scope.md) | `scope.md` |
| 2 Product reviews: good and bad, sourced | [`references/02_product-reviews.md`](references/02_product-reviews.md) | `reviews` in `result.json` |
| 3 Platform prices and deals | [`references/03_platform-prices.md`](references/03_platform-prices.md) | `platforms` in `result.json` |
| 4 Seller vetting: warranty, import type, after-sales | [`references/04_seller-vetting.md`](references/04_seller-vetting.md) | seller fields in `result.json` |
| 5 Compare, recommend, update the platform map | [`references/05_compare.md`](references/05_compare.md) | table in chat |

### Commands (run from the skill root)

```
python scripts/extract_page.py <url>
python scripts/check_quotes.py <run>/result.json <run>/sources/index.json
python scripts/validate_compare.py <run>/result.json --render [--format list]
```

- `extract_page.py` reads price, stock and rating from a page's structured data. Exit 0 means claims with quotes; exit 2 means blocked or no data, so use a screenshot or page text.
- `check_quotes.py` fails if any quoted text is not in the saved page text.
- `validate_compare.py` fails on an unsourced value, a left-out field, a missing screenshot file, or a default platform that is neither compared nor skipped with a reason. With `--render` it prints the comparison.

The exact data shape is in [`templates/result.example.json`](templates/result.example.json). A cell is a sourced value, `{"missing": true}`, or `{"unsure": true, "note": "..."}`.

### Files

- [`SKILL.md`](SKILL.md): entry file, rules, pipeline.
- [`references/platforms.md`](references/platforms.md): default Singapore platforms and search URL patterns (marked unverified until confirmed).
- [`references/category-platforms.md`](references/category-platforms.md): which platforms to search per product category. Edited by stage 5 as the user names platforms and as runs show which shops carry what. Rows marked `seed` are starting guesses.
- [`references/sg-checks.md`](references/sg-checks.md): Singapore-specific checks (total cost, fake discounts, local vs parallel import, warranty, safety mark, CaseTrust, review sources). These say what to look for; confirm current rules on official sites before stating them.
- [`examples/`](examples/): one real run, as data and as rendered output.

## Status

Version 0.1.0. Tested on one product (Ninja Combi SFP701SM). The platform URL patterns and category map are starting points that improve with use. Feedback and corrections are welcome as issues or pull requests.

## License

MIT. See [`LICENSE`](LICENSE).
