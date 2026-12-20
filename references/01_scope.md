# 01_scope - confirm the product and pick platforms

One job: agree on exactly what is being bought, and choose which platforms to search.

## Inputs
- Working (this run): the user's request.
- Reference (every run): `category-platforms.md`
- Reference (every run): `platforms.md`

Do NOT load: `sg-checks.md`, other stage contracts.

## Process
1. Pin the exact item: brand, model number, variant (size, capacity, colour), new or second-hand OK. If unclear, ask.
2. Ask once, in one message: budget, how soon they need it, and "Do you want a general review of this product across platforms first, with good and bad in detail, especially the bad?"
3. Find the product's category in `category-platforms.md`. Take its `search` list as the plan. List the other default platforms as `skipped` with the category's reason.
4. If the category is not in the map, plan the default platforms that plausibly sell it, and say the category is new.
5. Add any platform the user names to the plan. Remember it for Stage 5.
6. Write `scope.md`: product, model, category, budget, urgency, review wanted (yes or no), plan (platform and why), skipped (platform and why).

## Outputs
- `scope.md` in the run folder.

## Check
Show the user the product line and the plan in two or three lines. Continue when they confirm or correct it. A wrong model wastes every later stage.
