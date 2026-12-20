# category-platforms - which platforms to search for which product

The agent searches only the platforms in `search`. Everything else is `skipped` with the reason in `skip_reason`. Rows marked `seed` are starting guesses. Refine them from real runs and from platforms the user names.

Edit by Stage 5 only. Keep one row per category.

| category | search | skip_reason | notes | basis |
|---|---|---|---|---|
| electronics (phones, laptops, audio) | Official store, Harvey Norman, Courts, Gain City, Shopee, Lazada | FairPrice: not sold. Taobao: no local warranty. Carousell: only if second-hand is OK. | Check local set vs parallel import. | seed |
| home appliances (large) | Official store, Harvey Norman, Courts, Gain City, Lazada, Shopee | FairPrice: not sold. Taobao: delivery and safety risk. | Check installation, delivery fee and old-unit removal. | seed |
| groceries and household | FairPrice, Shopee, Lazada | Harvey Norman, Gain City, Courts: not sold. Taobao: not suitable. Carousell: not suitable. | Check unit price and delivery threshold. | seed |
| fashion and accessories | Shopee, Lazada, Taobao, Official store | FairPrice, Harvey Norman, Gain City, Courts: not sold. | Check return policy and size chart. | seed |
| home and furniture | Shopee, Lazada, Taobao, Courts, Carousell | FairPrice: not sold. | Check delivery and assembly. | seed |
| small kitchen appliances (air fryers, multicookers) | Official store, Courts, Gain City, Best Denki, Harvey Norman, Lazada, FairPrice, Shopee | Taobao: no SG warranty, electrical safety risk. Carousell: only if second-hand is OK. | FairPrice resells via the official store (can be out of stock online). Best Denki also sells on Lazada, at a higher price. Shopee shows a login wall to scripts. Courts can list indent stock. | run 2026-12-20 |
| second-hand or discontinued items | Carousell, Shopee | Others: usually new stock only. | Check seller identity and meet-up safety. | seed |

To add a category, copy a row and fill every column. `basis` is `seed`, `user-named YYYY-MM-DD`, or `run YYYY-MM-DD`.
