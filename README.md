# SG e-shopping skill

An agent skill for Singapore shoppers. It checks a product's reviews, then compares price, deals, seller trust, warranty and delivery across the platforms that matter for that product category. Every fact carries a source, and anything not found is shown as missing.

- Entry file: `SKILL.md` (hard rules and the 5-stage pipeline).
- Stage contracts: `references/01_scope.md` to `05_compare.md`.
- Platform knowledge: `references/platforms.md`, `references/category-platforms.md` (which platforms to search per category, refined over time), `references/sg-checks.md`.
- Scripts (Python, standard library only): `scripts/extract_page.py` (read price from a page), `scripts/check_quotes.py` (every quote must appear in the saved page text), `scripts/validate_compare.py` (validate and render the comparison).
- Worked example: `examples/` (Ninja Combi SFP701SM, 20 Dec 2026).

The scripts need Python and internet access. Without them the rules still apply, but nothing is code-checked.

Install: copy this folder into your agent's skills directory (for Hermes: `skills/sg-shopping-compare/`).
