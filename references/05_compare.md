# 05_compare - present, recommend, learn

One job: render the comparison, recommend with reasons, and update the platform map.

## Inputs
- Working (this run): `result.json`, `scope.md`
- Reference (every run): `templates/result.example.json`
- Reference (every run): `category-platforms.md` (to edit)

Do NOT load: other stage contracts.

## Process
1. Add `short` (at most 34 characters, for example "S$599" or "In stock") to every price, deal, stock, delivery and warranty cell. The summary table shows `short`; the details section shows the full value. Missing cells are left out of the details and listed under Gaps.
2. Run `python scripts/check_quotes.py result.json sources/index.json` (every quote must appear in the saved page text), then `python scripts/validate_compare.py result.json --render`. Fix every error either one lists. If the user's chat cannot show tables (Discord), add `--format list`.
3. Reply in chat with the rendered output. If the chat has a message length limit, send a short version (best options, gaps in one line) and attach the full rendered file. Do not change any value when shortening. Under it add: a recommendation (best value, best safest, best if you need it fast), each with the row it comes from and why. Keep it to a few lines.
4. Say what is missing: the rendered `Gaps` section already lists it. Do not hide it.
5. Ask: "Want me to save this to a note or another tool you use?" Save only after a yes.
6. Learn the map. Edit `category-platforms.md`:
   - If the user named a platform for this category, add it to that category's `search` list.
   - If a platform returned `not_listed` for this category in this run, note it in `notes` (do not remove it from `search` after one run).
   - Set the row's `basis` to `user-named <date>` or `run <date>`.

## Outputs
- The comparison in chat.
- An updated `category-platforms.md`.

## Check
The validator exited 0, and the chat reply contains the rendered Sources section. A person reads the recommendation and sees which row backs it.
