# v6 model choice (made on dev only, before any test score)

Candidates, all LoRA r32 on Ministral 3 8B, same recipe, trained on Daytona H100:

| model | generator | extra data | wild | wild3 | wild4 | fresh dev | values (fresh dev) | GSM8K full |
|---|---|---|---|---|---|---|---|---|
| v5 (submitted) | v5 | | 94.5 | 90.5 | 83.6 | 81.7 | 96.6 | 91.6 |
| v6-a | v6-a (f20aafa8) | | 98.0 | 97.9 | 98.4 | 90.9 | 96.6 | 91.4 |
| v6-c | v6-c (0f5831e5) | | 96.9 | 97.9 | 98.4 | 95.6 | 99.0 | 91.7 |
| v6-cp | v6-c (0f5831e5) | 4,000 pseudo-labelled real rows | 98.4 | 98.9 | 98.9 | 96.6 | 99.0 | 90.8 |

Base model GSM8K full: 92.0. Match is match_v6 (seed 1); fresh dev was adjudicated gold, 497 items.

Replacement rule (PLAN_v6_exec.md), v6-c against v5:
1. Dev (wild, wild3, wild4, fresh dev pooled): v6-c wins 131 items, v5 wins 14, McNemar exact p = 5.5e-25. Pass.
2. No class drops more than 2 points: none. Pass.
3. Synthetic not below v5 by more than 0.5: 0.98 against 0.68. Pass.
4. GSM8K full within 2 points of base: 91.7 against 92.0. Pass.
5. Values not below v5 on any set: 99.2 / 99.5 / 98.9 / 99.0 against 98.4 / 96.3 / 97.4 / 96.6. Pass.

v6-cp beats v6-c on dev (22 items to 10, p = 0.05) but fails check 2: one item each in cricket (24 to 23 of 24,
fresh-0407 reads the spaced decimal `3. 4` as a list) and phone (8 to 7 of 8, fresh-0156). The rule was fixed before
training, so it is applied as written: **v6-c is the v6 model.**

Caveat for the write-up: the v6-c generator families were written from v6-a's fresh-dev misses, so fresh dev
flatters v6-c. The frozen test (fresh_test, 798 items, SHA-256 89cc27ad…; wildtest, 150) is the unbiased number.
