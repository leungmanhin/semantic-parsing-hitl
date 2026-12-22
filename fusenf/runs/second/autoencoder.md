# Autoencoder baseline of run `second` — 2026-12-22 09:02

§5.5: the concept paper's shallow autoencoder, kept as a BASELINE beside the other methods — every single lifted atom and every frequent pattern of §5.1 is a feature, present or absent in each family of the mining share, and two classes of features whose encoder weights point the same way are TIED. A tie says that the model rebuilds the two through the same hidden units: two tied classes may share many of their families, only one or two, or none — the ties section counts them. It does not say that one can stand for the other. Every row is a CANDIDATE with its evidence, not a finding: the groups are read by §5.1's generalizer and looked up in the results of the other steps, and no test is built here.

- key dials: `{"polarity": "three", "tense": "evidence", "habitual": "evidence"}`
- parameters: `{"views": ["lexicalized", "shape"], "hidden": 32, "sparsity": 0.5, "target": 0.1, "weight_decay": 0.0001, "rate": 0.01, "passes": 10000, "seeds": 5, "cosine": 0.85, "record_floor": 0.8, "floor": "init", "weight": "members", "twins": true, "threads": 4, "workers": 4, "keep": 2}`; the miner's: `{"min_atoms": 2, "max_atoms": 5, "min_families": 3, "support_role": "mine", "max_variables": null, "exclude_heads": [], "max_embeddings": 200000, "derived_rule_templates": ["distribution"]}`
- corpus: 6,388 sentences in 1,346 families ({'evaluate': 586, 'mine': 760}), of 2 datasets: `mrpc` with 477 `mine` families and 269 held out; `sick` with 283 `mine` families and 317 held out. The 760 families of the `mine` share are the rows of the matrix; the other 586 are held out: they measure the fit.
- look-up sources: the mutual-information step's records of the lexicalized view (found); the mutual-information step's records of the shape view (found); the paraphrase step's units (found); the role-filler step's units (found)
- time (s): {'lexicalized': {'collect': 19.9, 'train': 3108.0, 'after': 19.5, 'total': 3147.5}, 'shape': {'collect': 139.9, 'train': 3325.4, 'after': 65.9, 'total': 3531.2}, 'total': 6684.5}

## The result

**lexicalized**: 22,016 features in 5,353 classes (the features with the same mining families). The reference model rebuilds the mining share with R² 0.33 and the held-out share with R² 0.03, against predicting each feature's rate on the mining share; 4,369 classes enter (a norm that reaches the floor `init`). 13,025 pairs of classes are TIED at cosine 0.85 (in every seed: 4,273; between classes that share one or two families: 7,590); complete linkage makes 1,144 learned groups (400 read as a pattern, 4 as a frame, 740 without a reading), and the look-ups admit 0 of them (0 of the 441 groups by construction). 670 class-word alternations are shown by a TIED pair; of the 560 with one pair of words, by what the paraphrase step said of the two words: admitted 0, rejected 21, candidate 1, note 37, split 0, never proposed 501. Another 575 are tied only inside a class: by construction.

**shape**: 53,334 features in 5,963 classes (the features with the same mining families). The reference model rebuilds the mining share with R² 0.31 and the held-out share with R² 0.11, against predicting each feature's rate on the mining share; 5,774 classes enter (a norm that reaches the floor `init`). 15,899 pairs of classes are TIED at cosine 0.85 (in every seed: 4,965; between classes that share one or two families: 4,854); complete linkage makes 1,523 learned groups (379 read as a pattern, 0 as a frame, 1,144 without a reading), and the look-ups admit 0 of them (0 of the 1,128 groups by construction).

## The model

| view | model | features | classes | hidden | passes | reconstruction error | R², mining | R², held out | mean activation | hidden units active a family | classes entering |
|---|---|---|---|---|---|---|---|---|---|---|---|
| lexicalized | s0 | 22,016 | 5,353 | 32 | 10,000 | 81.7948 | 0.3300 | 0.0256 | 0.1176 | 2.48 | 4,369 |
| lexicalized | s1 | 22,016 | 5,353 | 32 | 10,000 | 81.8755 | 0.3294 | 0.0278 | 0.1129 | 2.42 | 4,527 |
| lexicalized | s2 | 22,016 | 5,353 | 32 | 10,000 | 81.8664 | 0.3294 | 0.0353 | 0.1122 | 2.49 | 4,319 |
| lexicalized | s3 | 22,016 | 5,353 | 32 | 10,000 | 82.1034 | 0.3275 | 0.0127 | 0.1100 | 2.39 | 4,350 |
| lexicalized | s4 | 22,016 | 5,353 | 32 | 10,000 | 81.4928 | 0.3325 | 0.0440 | 0.1117 | 2.46 | 4,366 |
| lexicalized | plain | 22,016 | 5,353 | 32 | 10,000 | 81.7287 | 0.3306 | 0.0248 | 0.3647 | 11.38 | 4,190 |
| lexicalized | once | 22,016 | 5,353 | 32 | 10,000 | 29.8027 | 0.3571 | 0.2781 | 0.1389 | 2.99 | 2,781 |
| lexicalized | h64 | 22,016 | 5,353 | 64 | 10,000 | 63.9037 | 0.4766 | 0.0784 | 0.1181 | 4.93 | 4,320 |
| lexicalized | h128 | 22,016 | 5,353 | 128 | 10,000 | 42.6860 | 0.6504 | 0.1869 | 0.1166 | 8.56 | 4,506 |
| lexicalized | x2 | 22,016 | 5,353 | 32 | 20,000 | 81.7881 | 0.3301 | 0.0254 | 0.1153 | 2.42 | 4,366 |
| lexicalized | d-mrpc | 11,783 | 2,721 | 32 | 10,000 | 50.2778 | 0.3984 | — | 0.1103 | 2.45 | 2,202 |
| lexicalized | d-sick | 12,549 | 2,674 | 32 | 10,000 | 97.2886 | 0.4601 | — | 0.1288 | 2.83 | 2,610 |
| shape | s0 | 53,334 | 5,963 | 32 | 10,000 | 321.0623 | 0.3094 | 0.1132 | 0.1471 | 4.30 | 5,774 |
| shape | s1 | 53,334 | 5,963 | 32 | 10,000 | 318.0462 | 0.3159 | 0.1149 | 0.1354 | 3.48 | 5,828 |
| shape | s2 | 53,334 | 5,963 | 32 | 10,000 | 320.3668 | 0.3109 | 0.1263 | 0.1354 | 3.68 | 5,790 |
| shape | s3 | 53,334 | 5,963 | 32 | 10,000 | 318.3075 | 0.3154 | 0.1177 | 0.1518 | 4.27 | 5,784 |
| shape | s4 | 53,334 | 5,963 | 32 | 10,000 | 321.2204 | 0.3091 | 0.1071 | 0.1419 | 4.11 | 5,782 |
| shape | plain | 53,334 | 5,963 | 32 | 10,000 | 317.1598 | 0.3178 | 0.1185 | 0.1477 | 4.21 | 5,754 |
| shape | once | 53,334 | 5,963 | 32 | 10,000 | 45.7231 | 0.3958 | 0.3120 | 0.1622 | 4.19 | 3,887 |
| shape | h64 | 53,334 | 5,963 | 64 | 10,000 | 261.2372 | 0.4381 | -0.0305 | 0.1395 | 6.89 | 5,909 |
| shape | h128 | 53,334 | 5,963 | 128 | 10,000 | 172.3973 | 0.6292 | -0.1869 | 0.1485 | 13.43 | 5,923 |
| shape | x2 | 53,334 | 5,963 | 32 | 20,000 | 315.2976 | 0.3218 | 0.1433 | 0.1499 | 4.43 | 5,713 |
| shape | d-mrpc | 41,197 | 3,969 | 32 | 10,000 | 253.6280 | 0.3533 | — | 0.1209 | 2.95 | 3,900 |
| shape | d-sick | 27,397 | 2,266 | 32 | 10,000 | 317.0922 | 0.4312 | — | 0.1177 | 3.36 | 2,259 |

The twin `once` weighs a class differently from the run: its error and R² are on another scale and do not compare with the other rows.

- the reconstruction error of s0 (lexicalized), pass by pass: 1,000: 84.8689 · 2,000: 84.4508 · 3,000: 83.4337 · 4,000: 82.6978 · 5,000: 82.1932 · 6,000: 82.0159 · 7,000: 82.0456 · 8,000: 81.9730 · 9,000: 81.8067 · 10,000: 81.7975 (the error before the step of each marked pass; the table's error is after the last step)
- the reconstruction error of s0 (shape), pass by pass: 1,000: 336.6548 · 2,000: 334.5166 · 3,000: 331.4930 · 4,000: 327.6533 · 5,000: 325.3446 · 6,000: 323.8955 · 7,000: 322.5290 · 8,000: 321.5508 · 9,000: 321.0496 · 10,000: 321.0509 (the error before the step of each marked pass; the table's error is after the last step)

Each seed model is the run's parameters with another seed; `plain` has no sparsity term, `once` counts a class once (`members`: for its members), `h64` and `h128` have a hidden layer of 64 and of 128 units, `x2` twice the passes, `d-…` the rows of one dataset. A class ENTERS a model when the norm of its weights reaches the floor of that model. With `init` the floor is batch 1's: the norm a column starts with on average.

## Ties

**lexicalized**: 36,606 pairs of classes recorded (cosine at least 0.8 in s0), 13,025 TIED (cosine at least 0.85, both classes entering).

| cosine at least | pairs tied | nested | overlapping | exclusive | in every seed |
|---|---|---|---|---|---|
| 0.8 | 23,426 | 6,454 | 15,254 | 1,718 | 7,089 |
| 0.85 **(the run's)** | 13,025 | 4,633 | 7,703 | 689 | 4,273 |
| 0.9 | 6,267 | 2,950 | 3,085 | 232 | 2,348 |
| 0.95 | 2,336 | 1,522 | 750 | 64 | 975 |

| tied in this many seeds | pairs |
|---|---|
| 1 | 2,720 |
| 2 | 1,980 |
| 3 | 1,951 |
| 4 | 2,101 |
| 5 | 4,273 |

The TIED pairs by the families both classes stand in: 0: 689 · 1: 5,510 · 2: 2,080 · 3-4: 2,664 · 5-9: 1,411 · 10+: 671.

Of the TIED pairs: 2,844 have a feature of the one class that is a part of a feature of the other (part of); 7,290 have a sentence in which one template instance emitted an atom of each name (one instance); 3,767 stand in common families but never in one sentence (across only); 563 show an alternation.

Of the 13,025 TIED pairs, 4,774 join two classes of one group; the others join classes of different groups or a class that is in no group — a group is a set in which every pair is tied, so the groups hold only part of the ties. Every recorded pair is in the tie records.

**shape**: 29,667 pairs of classes recorded (cosine at least 0.8 in s0), 15,899 TIED (cosine at least 0.85, both classes entering).

| cosine at least | pairs tied | nested | overlapping | exclusive | in every seed |
|---|---|---|---|---|---|
| 0.8 | 29,181 | 10,574 | 18,018 | 589 | 7,964 |
| 0.85 **(the run's)** | 15,899 | 7,432 | 8,285 | 182 | 4,965 |
| 0.9 | 7,666 | 4,592 | 3,021 | 53 | 2,735 |
| 0.95 | 2,765 | 2,144 | 614 | 7 | 990 |

| tied in this many seeds | pairs |
|---|---|
| 1 | 3,647 |
| 2 | 2,641 |
| 3 | 2,262 |
| 4 | 2,384 |
| 5 | 4,965 |

The TIED pairs by the families both classes stand in: 0: 182 · 1: 2,049 · 2: 2,805 · 3-4: 4,957 · 5-9: 3,278 · 10+: 2,628.

Of the TIED pairs: 5,697 have a feature of the one class that is a part of a feature of the other (part of); 14,234 have a sentence in which one template instance emitted an atom of each name (one instance); 892 stand in common families but never in one sentence (across only); 220 show an alternation.

Of the 15,899 TIED pairs, 5,851 join two classes of one group; the others join classes of different groups or a class that is in no group — a group is a set in which every pair is tied, so the groups hold only part of the ties. Every recorded pair is in the tie records.

### TIED pairs with no feature of one class a part of a feature of the other: lexicalized

Of the 10,181 TIED pairs with no feature of the one class a part of a feature of the other: 1,902 share at least 3 families — as many as the miner asks of a pattern —, 7,590 share fewer than that but at least one, 689 share none. Every pair is in the tie records.

Sharing at least 3 families — at most 20: those tied in the most seeds first, then the largest cosine (before rounding), then by the two classes' numbers:

| a | b | cosine | seeds | relation | families: a · b · both | together · across | one instance | within each dataset |
|---|---|---|---|---|---|---|---|---|
| 79: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1)` | 80: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Agent($e2,$x1)` | 1.000 | 5 | overlapping | 54 · 54 · 53 | 53 · 0 | 53 | mrpc: 0.993, passes; sick: one class, passes |
| 368: `Member($e1,hold) & Patient($e1,$x1)` | 402: `Agent($e1,$x1) & Member($e1,hold)` | 0.999 | 5 | nested | 16 · 15 · 15 | 15 · 0 | 15 | mrpc: 0.979, passes; sick: one class, passes |
| 1691: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Time($e1,$t1) & Agent($e2,$x1) & Patient($e2,$x2)` | 2255: `rule consequent:$r1 ▸ Agent($e1,$x1) & Agent($e2,$x1) & Patient($e2,$x2) & Time($e2,$t1)` | 0.999 | 5 | nested | 5 · 4 · 4 | 4 · 0 | 4 | mrpc: 0.999, passes; sick: absent |
| 247: `Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | 299: `Experiencer($e1,$x1) & Member($t1,day) & Time($e1,$t1)` | 0.998 | 5 | overlapping | 21 · 18 · 17 | 17 · 0 | 17 | mrpc: 0.991, passes; sick: absent |
| 2571: `Agent($e1,$x1) & Member($e1,kick)` | 3773: `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Member($e1,kick) [denied]` | 0.998 | 5 | nested | 4 · 3 · 3 | 0 · 3 | 0 | mrpc: absent; sick: 0.925, passes |
| 1401: `Not ▸ Agent($e1,$x1) & Not ▸ Agent($e2,$x1) & Not ▸ Member($e1,wear)` | 1402: `Not ▸ Agent($e1,$x1) & Not ▸ Member($e1,wear) & Not ▸ Patient($e1,$x2)` | 0.996 | 5 | overlapping | 6 · 6 · 5 | 5 · 0 | 5 | mrpc: absent; sick: 0.980, passes |
| 1944: `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Agent($e3,$x2) & Coref($x1,$x3) & Experiencer($e1,$x3) & Theme($e1,§1)` | 2648: `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Agent($e3,$x2) & Theme:$e1 ▸ Time($e2,$t1) & Member($x2,male) & Theme($e1,§1)` | 0.996 | 5 | nested | 4 · 3 · 3 | 3 · 0 | 3 | mrpc: 0.985, passes; sick: absent |
| 639: `Member($t1,week) & Time($e1,$t1)` | 746: `BeforeBy($t1,$t2,1,week)` | 0.995 | 5 | nested | 10 · 9 · 9 | 9 · 0 | 9 | mrpc: 0.996, passes; sick: absent |
| 637: `Theme:$e1 ▸ Agent($e2,$x1) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | 734: `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Patient($e2,$x2) & Theme($e1,§1) & Time($e1,$t1)` | 0.995 | 5 | nested | 10 · 9 · 9 | 8 · 1 | 8 | mrpc: 0.980, passes; sick: absent |
| 1400: `Not ▸ Agent($e1,$x1) & Not ▸ Agent($e2,$x1) & Not ▸ Patient($e1,$x2)` | 1401: `Not ▸ Agent($e1,$x1) & Not ▸ Agent($e2,$x1) & Not ▸ Member($e1,wear)` | 0.994 | 5 | overlapping | 6 · 6 · 5 | 5 · 0 | 5 | mrpc: absent; sick: 0.936, passes |
| 1400: `Not ▸ Agent($e1,$x1) & Not ▸ Agent($e2,$x1) & Not ▸ Patient($e1,$x2)` | 1402: `Not ▸ Agent($e1,$x1) & Not ▸ Member($e1,wear) & Not ▸ Patient($e1,$x2)` | 0.994 | 5 | overlapping | 6 · 6 · 5 | 5 · 0 | 5 | mrpc: absent; sick: 0.968, passes |
| 783: `rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Patient($e2,$x2) & Possession($x2,$x3)` | 1087: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1) & Possession($x3,$x4)` | 0.993 | 5 | overlapping | 9 · 7 · 6 | 6 · 0 | 6 | mrpc: 0.862, passes; sick: one class, passes |
| 2520: `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e1,run) & Patient($e2,$x3)` | 3682: `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e1,run) & Member($x2,grass)` | 0.993 | 5 | nested | 4 · 3 · 3 | 3 · 0 | 3 | mrpc: absent; sick: 0.907, passes |
| 259: `rule consequent:$r1 ▸ Member($x1,white) [graded] & Agent($e1,$x1)` | 349: `rule consequent:$r1 ▸ Member($x1,white) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member white))) [graded] & Member($x1,(Narrow dog (Member white))) & Member($x1,dog)` | 0.992 | 5 | overlapping | 21 · 17 · 16 | 16 · 0 | 16 | mrpc: absent; sick: 0.962, passes |
| 99: `Agent($e1,$x1) & Cardinality($x1,2)` | 107: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Cardinality($x2,2)` | 0.992 | 5 | overlapping | 45 · 42 · 41 | 41 · 0 | 41 | mrpc: 0.812, fails; sick: 0.994, passes |
| 1686: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Coref($x3,$x2) & Possession($x4,$x3)` | 2239: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x1,$x3) & Agent($e2,$x3) & Coref($x4,$x3)` | 0.991 | 5 | nested | 5 · 4 · 4 | 4 · 0 | 4 | mrpc: 0.793, fails; sick: one class, passes |
| 746: `BeforeBy($t1,$t2,1,week)` | 858: `Member($t1,week) & Patient($e1,$x1) & Time($e1,$t1)` | 0.991 | 5 | overlapping | 9 · 8 · 7 | 7 · 0 | 7 | mrpc: 0.991, passes; sick: absent |
| 85: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1)` | 87: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Agent($e2,$x1) & Patient($e2,$x3)` | 0.990 | 5 | overlapping | 53 · 52 · 51 | 51 · 0 | 51 | mrpc: 0.971, passes; sick: one class, passes |
| 40: `rule consequent:$r1 ▸ Location($e1,$x1) & Location($e2,$x1)` | 41: `rule consequent:$r1 ▸ Location($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3)` | 0.990 | 5 | overlapping | 83 · 80 · 78 | 78 · 0 | 77 | mrpc: 0.922, passes; sick: 0.998, passes |
| 1978: `GroupOf($x1,lawyer) & Possession($x1,$x2)` | 2189: `GroupOf($x1,attorney) & Possession($x1,$x2)` | 0.990 | 5 | overlapping | 4 · 4 · 3 | 0 · 3 | 0 | mrpc: 0.984, passes; sick: absent |

Sharing no family — at most 10: those whose smaller class has the most families first, then those tied in the most seeds, then the largest cosine (before rounding), then by the two classes' numbers:

| a | b | cosine | seeds | relation | families: a · b · both | together · across | one instance | within each dataset |
|---|---|---|---|---|---|---|---|---|
| 836: `Would(§0)` | 1615: `Member($x1,deal)` | 0.884 | 1 | exclusive | 8 · 5 · 0 | 0 · 0 | 0 | mrpc: 0.264, fails; sick: absent |
| 1522: `Agent($e1,$x1) & Coref($x1,$x2) & Coref($x3,$x2) & Member($x3,male)` | 1697: `Theme:$e1 ▸ Experiencer($e2,$x1) & Agent($e1,$x2) & Member($e1,tell) & Recipient($e1,$x3) & Theme($e1,§1)` | 0.881 | 1 | exclusive | 5 · 5 · 0 | 0 · 0 | 0 | mrpc: 0.166, fails; sick: absent |
| 1238: `Theme:$e1 ▸ Experiencer($e2,$x1) & Agent($e1,$x2) & Theme($e1,§1)` | 1522: `Agent($e1,$x1) & Coref($x1,$x2) & Coref($x3,$x2) & Member($x3,male)` | 0.881 | 1 | exclusive | 6 · 5 · 0 | 0 · 0 | 0 | mrpc: 0.168, fails; sick: absent |
| 933: `rule consequent:$r1/Not ▸ Location($e1,$x1) & rule consequent:$r1 ▸ Not(§0) & rule premise:$r1 ▸ PartOf($x2,$x3) & Not ▸ Location($e2,$x1)` | 1774: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Location($e1,$x2) & rule premise:$r1 ▸ PartOf($x1,$x3) & Not ▸ Agent($e2,$x3) & Not ▸ Location($e2,$x4)` | 0.864 | 1 | exclusive | 8 · 5 · 0 | 0 · 0 | 0 | mrpc: absent; sick: -0.313, fails |
| 1166: `Agent($e1,$x1) & Member($x1,dog) & Through($e1,$x2)` | 1852: `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Location($e1,$x2) [denied] & rule consequent:$r1 ▸ Member($e1,run) [denied]` | 0.852 | 1 | exclusive | 7 · 5 · 0 | 0 · 0 | 0 | mrpc: absent; sick: 0.309, fails |
| 1468: `Agent($e1,$x1) & Member($e1,run) & Member($x1,dog) & Through($e1,$x2)` | 1852: `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Location($e1,$x2) [denied] & rule consequent:$r1 ▸ Member($e1,run) [denied]` | 0.850 | 1 | exclusive | 6 · 5 · 0 | 0 · 0 | 0 | mrpc: absent; sick: 0.391, fails |
| 1697: `Theme:$e1 ▸ Experiencer($e2,$x1) & Agent($e1,$x2) & Member($e1,tell) & Recipient($e1,$x3) & Theme($e1,§1)` | 1980: `Agent($e1,$x1) & Coref($x1,$x2) & Coref($x3,$x2) & Member($x3,male) & Possession($x4,$x3)` | 0.938 | 1 | exclusive | 5 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.348, fails; sick: absent |
| 1238: `Theme:$e1 ▸ Experiencer($e2,$x1) & Agent($e1,$x2) & Theme($e1,§1)` | 1980: `Agent($e1,$x1) & Coref($x1,$x2) & Coref($x3,$x2) & Member($x3,male) & Possession($x4,$x3)` | 0.935 | 1 | exclusive | 6 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.340, fails; sick: absent |
| 1980: `Agent($e1,$x1) & Coref($x1,$x2) & Coref($x3,$x2) & Member($x3,male) & Possession($x4,$x3)` | 2263: `Theme:$e1 ▸ Experiencer($e2,$x1) & Agent($e1,$x2) & Coref($x1,$x2) & Member($e1,tell) & Theme($e1,§1)` | 0.933 | 1 | exclusive | 4 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.341, fails; sick: absent |
| 1544: `Theme:$e1/Not ▸ Theme($e2,§1) & Theme:$e1 ▸ Not(§0) & Theme($e1,§1)` | 2263: `Theme:$e1 ▸ Experiencer($e2,$x1) & Agent($e1,$x2) & Coref($x1,$x2) & Member($e1,tell) & Theme($e1,§1)` | 0.929 | 1 | exclusive | 5 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.631, fails; sick: absent |

### TIED pairs with no feature of one class a part of a feature of the other: shape

Of the 10,202 TIED pairs with no feature of the one class a part of a feature of the other: 5,166 share at least 3 families — as many as the miner asks of a pattern —, 4,854 share fewer than that but at least one, 182 share none. Every pair is in the tie records.

Sharing at least 3 families — at most 20: those tied in the most seeds first, then the largest cosine (before rounding), then by the two classes' numbers:

| a | b | cosine | seeds | relation | families: a · b · both | together · across | one instance | within each dataset |
|---|---|---|---|---|---|---|---|---|
| 1035: `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,$c1) & GroupOf($x2,$c2) & Patient($e1,$x2)` | 1151: `rule consequent:$r1 ▸ Patient($e1,$x1) & Agent($e2,$x2) & Agent($e3,$x2) & GroupOf($x2,$c1) & Patient($e2,$x1)` | 0.999 | 5 | nested | 12 · 11 · 11 | 11 · 0 | 11 | mrpc: 0.980, passes; sick: one class, passes |
| 1852: `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,$c1) & Patient($e1,$x2) & Patient($e2,$x3)` | 2178: `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Agent($e2,$x2) & Patient($e1,$x3) & Patient($e2,$x4)` | 0.999 | 5 | nested | 7 · 6 · 6 | 6 · 0 | 6 | mrpc: 0.973, passes; sick: one class, passes |
| 1999: `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,$c1) & GroupOf($x2,(Narrow $c2 (Member $c3))) & Patient($e1,$x2)` | 2408: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x1,$x3) & GroupOf($x2,$c1) & GroupOf($x2,(Narrow $c1 (Member $c2)))` | 0.999 | 5 | nested | 7 · 6 · 6 | 6 · 0 | 6 | mrpc: 0.847, fails; sick: one class, passes |
| 3214: `Agent($e1,$x1) & GroupOf($x1,$c1) & Member($x2,$c2) & Patient($e1,$x2) & Patient($e2,$x2)` | 4147: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Member($x2,$c1) & Patient($e2,$x2) & Patient($e3,$x2)` | 0.998 | 5 | nested | 4 · 3 · 3 | 3 · 0 | 3 | mrpc: 0.929, passes; sick: one class, passes |
| 2599: `Agent($e1,$x1) & Agent($e2,$x1) & Agent($e3,$x1) & GroupOf($x1,$c1) & Patient($e1,$x2)` | 3217: `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Agent($e2,$x2) & Agent($e3,$x2) & Patient($e1,$x3)` | 0.998 | 5 | nested | 5 · 4 · 4 | 4 · 0 | 4 | mrpc: 0.960, passes; sick: one class, passes |
| 1539: `Coref($x1,$x2) & Experiencer($e1,$x2) & Member($x1,$c1) & Member($x2,$c1) & Theme($e1,§1)` | 2115: `Theme:$e1 ▸ Member($e2,$c1) & Coref($x1,$x2) & Experiencer($e1,$x2) & Member($x1,$c2) & Member($x2,$c2)` | 0.998 | 5 | nested | 8 · 6 · 6 | 6 · 0 | 6 | mrpc: 0.959, passes; sick: absent |
| 3548: `Agent($e1,$x1) & Coref($x2,$x1) & GroupOf($x1,$c1) & Patient($e1,$x3) & Possession($x4,$x2)` | 4809: `Agent($e1,$x1) & Cardinality($x1,2) & Coref($x2,$x1) & GroupOf($x1,$c1) & Patient($e1,$x3)` | 0.998 | 5 | nested | 4 · 3 · 3 | 3 · 0 | 3 | mrpc: 0.983, passes; sick: one class, passes |
| 3529: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1) & GroupOf($x3,(Narrow $c1 (And (Member $c2) (Mod $c3)))) & Patient($e3,$x3)` | 3532: `Agent($e1,$x1) & GroupOf($x2,$c1) & GroupOf($x2,(Narrow $c1 (And (Member $c2) (Mod $c3)))) & Member($x1,$c4) & Patient($e1,$x2)` | 0.998 | 5 | overlapping | 4 · 4 · 3 | 3 · 0 | 3 | mrpc: 0.925, passes; sick: 0.974, passes |
| 3568: `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,(Narrow $c1 (Member $c2))) & Member($e1,$c3) & Member($e2,$c4)` | 4652: `rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & GroupOf($x2,(Narrow $c2 (Member $c3))) & Member($e2,$c4)` | 0.997 | 5 | nested | 4 · 3 · 3 | 3 · 0 | 3 | mrpc: 0.839, fails; sick: one class, passes |
| 247: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1) & Member($x1,$c1)` | 254: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Member($x1,$c1) & Patient($e2,$x3)` | 0.997 | 5 | nested | 40 · 39 · 39 | 39 · 0 | 39 | mrpc: 0.979, passes; sick: one class, passes |
| 183: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1) & Member($e2,$c1)` | 187: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Agent($e2,$x1) & Member($e2,$c1)` | 0.997 | 5 | nested | 52 · 51 · 51 | 51 · 0 | 51 | mrpc: 0.984, passes; sick: one class, passes |
| 2524: `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Member($x1,$c2) & Theme($e1,§1)` | 2526: `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1) & Theme:$e1 ▸ Agent($e2,$x2) & Theme:$e1 ▸ Theme($e2,§1) & Experiencer($e1,$x3) & Theme($e1,§1)` | 0.996 | 5 | overlapping | 5 · 5 · 4 | 4 · 0 | 4 | mrpc: 0.937, passes; sick: absent |
| 3166: `Agent($e1,$x1) & Member($x2,$c1) & Month($t1,$c2) & Patient($e1,$x2) & Time($e1,$t1)` | 4467: `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x2) & Month($t1,$c2) & Patient($e1,$x1) & Time($e1,$t1)` | 0.996 | 5 | nested | 4 · 3 · 3 | 3 · 0 | 3 | mrpc: 0.983, passes; sick: absent |
| 2177: `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,$c1) & Member($e1,$c2) & Member($e2,$c2)` | 2608: `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Agent($e2,$x2) & Member($e1,$c1) & Member($e2,$c1)` | 0.996 | 5 | nested | 6 · 5 · 5 | 5 · 0 | 5 | mrpc: 0.953, passes; sick: one class, passes |
| 283: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Member($e2,$c1) & Patient($e2,$x2)` | 284: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & GroupOf($x2,$c1) & Patient($e2,$x3)` | 0.996 | 5 | overlapping | 35 · 35 · 34 | 34 · 0 | 34 | mrpc: 0.995, passes; sick: 0.993, passes |
| 3477: `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1) & Theme:$e1/Theme:$e2 ▸ Patient($e3,$x2) & Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Theme($e1,§1)` | 3586: `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1) & Theme:$e1 ▸ Agent($e2,$x2) & Theme:$e1 ▸ Theme($e2,§1) & GroupOf($x1,$c1) & Theme($e1,§1)` | 0.995 | 5 | overlapping | 4 · 4 · 3 | 3 · 0 | 3 | mrpc: 0.990, passes; sick: absent |
| 1469: `Bearer($e1,$x1) & Coref($x2,$x3) & Coref($x4,$x3) & Member($x2,$c1) & Theme($e1,$x2)` | 1470: `Coref($x1,$x2) & Coref($x3,$x2) & Member($x1,$c1) & Member($x3,$c1) & Theme($e1,$x3)` | 0.995 | 5 | overlapping | 9 · 9 · 8 | 8 · 0 | 8 | mrpc: 0.990, passes; sick: absent |
| 301: `Agent($e1,$x1) & In($x1,$x2) & Member($e1,$c1) & Member($x1,$c2)` | 314: `Agent($e1,$x1) & In($x1,$x2) & Member($e1,$c1) & Member($x2,$c2)` | 0.995 | 5 | overlapping | 34 · 33 · 32 | 32 · 0 | 32 | mrpc: absent; sick: 0.969, passes |
| 246: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Agent($e2,$x1) & Member($x1,$c1) & Patient($e2,$x3)` | 254: `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Member($x1,$c1) & Patient($e2,$x3)` | 0.995 | 5 | nested | 40 · 39 · 39 | 39 · 0 | 39 | mrpc: 0.969, passes; sick: one class, passes |
| 2019: `rule consequent:$r1/Not ▸ Location($e1,$x1) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Not(§0) & Not ▸ Location($e2,$x1) & Member($x1,$c2)` | 2020: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Location($e1,$x2) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Not(§0) & Not ▸ Location($e2,$x2)` | 0.995 | 5 | overlapping | 7 · 7 · 6 | 6 · 0 | 6 | mrpc: absent; sick: 0.801, fails |

Sharing no family — at most 10: those whose smaller class has the most families first, then those tied in the most seeds, then the largest cosine (before rounding), then by the two classes' numbers:

| a | b | cosine | seeds | relation | families: a · b · both | together · across | one instance | within each dataset |
|---|---|---|---|---|---|---|---|---|
| 2428: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Location($e1,$x2) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Not(§0) & Member($x2,$c2)` | 2443: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1/Not ▸ Member($x2,$c2) & rule consequent:$r1 ▸ Not(§0) & rule premise:$r1 ▸ PartOf($x1,$x3)` | 0.876 | 1 | exclusive | 6 · 6 · 0 | 0 · 0 | 0 | mrpc: absent; sick: 0.498, fails |
| 2019: `rule consequent:$r1/Not ▸ Location($e1,$x1) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Not(§0) & Not ▸ Location($e2,$x1) & Member($x1,$c2)` | 2443: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1/Not ▸ Member($x2,$c2) & rule consequent:$r1 ▸ Not(§0) & rule premise:$r1 ▸ PartOf($x1,$x3)` | 0.853 | 1 | exclusive | 7 · 6 · 0 | 0 · 0 | 0 | mrpc: absent; sick: 0.354, fails |
| 2428: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Location($e1,$x2) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Not(§0) & Member($x2,$c2)` | 2981: `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Location($e1,$x2) & rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1/Not ▸ Member($x2,$c2) & rule consequent:$r1 ▸ Not(§0)` | 0.863 | 1 | exclusive | 6 · 5 · 0 | 0 · 0 | 0 | mrpc: absent; sick: 0.590, fails |
| 2960: `rule consequent:$r1 ▸ Member($e1,$c1) [denied] & rule consequent:$r1 ▸ Member($i1,$c2) [denied] & rule premise:$r1 ▸ Member($x1,(Narrow $c3 (Member $c4))) [denied]` | 2988: `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2) & NextTo($e1,$x2)` | 0.852 | 1 | exclusive | 5 · 5 · 0 | 0 · 0 | 0 | mrpc: absent; sick: -0.297, fails |
| 3132: `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1) & Theme:$e1 ▸ Experiencer($e2,$x2) & Theme:$e1 ▸ Theme($e2,§1) & Experiencer($e1,$x3) & Member($x3,$c1)` | 3624: `Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Bearer($e3,$x2) & Experiencer($e1,$x2) & Theme($e1,§1)` | 0.897 | 2 | exclusive | 4 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.253, fails; sick: absent |
| 3211: `Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Coref($x2,$x1) & Experiencer($e1,$x3) & Theme($e1,§1)` | 3609: `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1) & Theme:$e1 ▸ Experiencer($e2,$x2) & Theme:$e1 ▸ Theme($e2,§1) & Member($x1,$c1) & Theme($e1,§1)` | 0.892 | 1 | exclusive | 4 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.227, fails; sick: absent |
| 2595: `Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Coref($x2,$x1) & Experiencer($e1,$x3) & Theme($e1,§1)` | 3609: `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1) & Theme:$e1 ▸ Experiencer($e2,$x2) & Theme:$e1 ▸ Theme($e2,§1) & Member($x1,$c1) & Theme($e1,§1)` | 0.869 | 1 | exclusive | 5 · 4 · 0 | 0 · 0 | 0 | mrpc: 0.324, fails; sick: absent |
| 3532: `Agent($e1,$x1) & GroupOf($x2,$c1) & GroupOf($x2,(Narrow $c1 (And (Member $c2) (Mod $c3)))) & Member($x1,$c4) & Patient($e1,$x2)` | 4666: `Agent($e1,$x1) & Member($e1,$c1) & Member($e2,$c2) & Patient($e2,$x2) & Start($e2,$e1)` | 0.909 | 4 | exclusive | 4 · 3 · 0 | 0 · 0 | 0 | mrpc: 0.400, fails; sick: absent |
| 4133: `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Coref($x2,$x1) & Experiencer($e1,$x3)` | 4742: `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1) & Theme:$e1 ▸ Experiencer($e2,$x2) & Theme:$e1 ▸ Theme($e2,§1) & Experiencer($e1,$x3) & Member($x3,$c1)` | 0.913 | 2 | exclusive | 3 · 3 · 0 | 0 · 0 | 0 | mrpc: 0.305, fails; sick: absent |
| 3270: `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1) & Theme:$e1 ▸ Experiencer($e2,$x2) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x3) & Member($e1,$c2)` | 4133: `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Coref($x2,$x1) & Experiencer($e1,$x3)` | 0.908 | 2 | exclusive | 4 · 3 · 0 | 0 · 0 | 0 | mrpc: 0.420, fails; sick: absent |

## Groups

A GROUP is a set of classes in which every pair is tied (complete linkage over the classes that enter s0); one class of several features is a group BY CONSTRUCTION — its features have the same families.

| view | groups | learned | by construction | classes covered | learned, in every seed | by construction, in every seed | sizes (classes: groups) |
|---|---|---|---|---|---|---|---|
| lexicalized | 1,585 | 1,144 | 441 | 3,791 | 497 | 408 | 1: 441, 2: 629, 3: 265, 4: 135, 5: 58, 6: 18, 7: 15, 8: 11, 9: 5, 12: 1, 13: 1, 14: 2, 15: 2, 16: 1, 22: 1 |
| shape | 2,651 | 1,523 | 1,128 | 5,497 | 623 | 1,106 | 1: 1,128, 2: 901, 3: 309, 4: 156, 5: 64, 6: 39, 7: 24, 8: 13, 9: 5, 10: 1, 11: 3, 12: 5, 13: 1, 14: 1, 15: 1 |

| view | kind | read as a pattern | their statuses | as a frame | their statuses | no reading |
|---|---|---|---|---|---|---|
| lexicalized | learned | 400 | candidate 148, note 252 | 4 | candidate 1, note 1, rejected 2 | 740 |
| lexicalized | by construction | 345 | candidate 231, note 114 | 1 | note 1 | 95 |
| shape | learned | 379 | candidate 144, note 235 | 0 | — | 1,144 |
| shape | by construction | 557 | candidate 300, note 257 | 0 | — | 571 |

### Read as a pattern: lexicalized

The learned groups read as a pattern, at most 15: those found in the most seeds first, then those with the most classes, then with the most families, then in the order of their ids; 400 in all.

| id | the pattern | classes | features | families | seeds | the mutual-information record | status | plain · echo-free |
|---|---|---|---|---|---|---|---|---|
| autoencoder-L000024 | `Agent($e1,$x1) & Coref($x2,$x1) & Member($e1,tell) & Recipient($e1,$x3) & Theme($e1,§1)` | 8 | 18 | 36 | 5 | mutual-information-L010010 | note | no target · no target |
| autoencoder-L000110 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & GroupOf($x2,man)` | 5 | 6 | 29 | 5 | mutual-information-L005554 | note | no target · no target |
| autoencoder-L000098 | `rule consequent:$r1 ▸ Location($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Location($e2,$x1) & Patient($e2,$x3)` | 5 | 12 | 21 | 5 | mutual-information-L009620 | note | no target · no target |
| autoencoder-L000233 | `Coref($x1,$x2) & Experiencer($e1,$x2) & Member($e1,say) & Theme($e1,§1)` | 4 | 4 | 55 | 5 | mutual-information-L005524 | note | no target · no target |
| autoencoder-L000217 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,wear) & Patient($e1,$x2)` | 4 | 6 | 41 | 5 | mutual-information-L005528 | note | no target · no target |
| autoencoder-L000138 | `rule consequent:$r1 ▸ Member($x1,white) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member white))) [graded] & Agent($e1,$x1) & Member($x1,(Narrow dog (Member white))) & Member($x1,dog)` | 4 | 28 | 36 | 5 | mutual-information-L009632 | note | no target · no target |
| autoencoder-L000139 | `rule consequent:$r1 ▸ Member($x1,brown) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member brown))) [graded] & Agent($e1,$x1) & Member($x1,(Narrow dog (Member brown))) & Member($x1,dog)` | 4 | 28 | 23 | 5 | mutual-information-L009631 | note | no target · no target |
| autoencoder-L000236 | `Bearer($e1,$x1) & Coref($x2,$x3) & Coref($x4,$x3) & Theme($e1,$x2)` | 4 | 4 | 23 | 5 | mutual-information-L005734 | note | no target · no target |
| autoencoder-L000238 | `Agent($e1,$x1) & Member($e1,hold) & Patient($e1,$x2)` | 4 | 4 | 17 | 5 | mutual-information-L002320 | note | no target · no target |
| autoencoder-L000219 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & GroupOf($x2,kid)` | 4 | 6 | 14 | 5 | mutual-information-L005750 | note | no target · no target |
| autoencoder-L000220 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Cardinality($x2,2) & GroupOf($x2,man)` | 4 | 6 | 13 | 5 | mutual-information-L009738 | note | no target · no target |
| autoencoder-L000191 | `rule consequent:$r1 ▸ PartOf($i1,$x1) & rule premise:$r1 ▸ PartOf($i1,$x2) & Agent($e1,$x3) & PartOf($x2,$x1) & Patient($e1,$x2)` | 4 | 10 | 12 | 5 | mutual-information-L009982 | note | no target · no target |
| autoencoder-L000239 | `rule consequent:$r1 ▸ With($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & With($e2,$x1)` | 4 | 4 | 10 | 5 | mutual-information-L002605 | note | no target · no target |
| autoencoder-L000202 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ On($e2,$x2) & Experiencer($e1,$x3) & Theme($e1,§1)` | 4 | 8 | 8 | 5 | mutual-information-L006868 | note | no target · no target |
| autoencoder-L000244 | `Agent($e1,$x1) & Coref($x2,$x1) & Member($x1,boy) & Member($x2,male)` | 4 | 4 | 8 | 5 | mutual-information-L006413 | note | no target · no target |

### Read as a frame: lexicalized

Every learned group read as a frame (at most 30), in the order of their ids: the generalization of its tops and the class words that differ, with the paraphrase step's unit for each pair of them.

| id | the frame | slots | families | seeds | the look-up |
|---|---|---|---|---|---|
| autoencoder-L000243 | `Agent($e1,$x1) & InFrontOf($e1,$x2) & Member($e1,stand) & Member($x1,$c1)` | man / woman | 10 | 1 | man ↔ woman: rejected (paraphrase-E000772) |
| autoencoder-L000460 | `GroupOf($x1,$c1) & Possession($x1,$x2)` | attorney / lawyer | 6 | 5 | attorney ↔ lawyer: note (paraphrase-E000053) |
| autoencoder-L000830 | `Agent($e1,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($x2,field)` | run / stand | 4 | 5 | run ↔ stand: rejected (paraphrase-E000970) |
| autoencoder-L001143 | `Member($e1,$c1)` | earn / quote | 3 | 1 | earn ↔ quote: never proposed |

### No reading: lexicalized

The learned groups without a reading, at most 10, in the order of their ids — the most classes first, then the most features, then the smallest class number in the group; 740 in all.

| id | classes | features | the first three tops |
|---|---|---|---|
| autoencoder-L000001 | 22 | 64 | `Agent($e1,$x1) & Coref($x2,$x1) & Patient($e1,$x3) & Patient($e2,$x1) & Possession($x3,$x2)` · `Not ▸ Agent($e1,$x1) & Not ▸ Location($e1,$x2) & Not ▸ Member($e1,stir)` · `Agent($e1,$x1) & Coref($x2,$x1) & In($x1,$x3)` |
| autoencoder-L000002 | 16 | 47 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x1) & Coref($x4,$x1)` · `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Coref($x4,$x1) & Patient($e2,$x3)` · `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & Agent($e2,$x1) & Coref($x3,$x1) & Patient($e2,$x4)` |
| autoencoder-L000003 | 15 | 74 | `Theme:$e1 ▸ Agent($e2,$x1) & Agent($e1,$x1) & Entails($e1) & Member($e1,help) & Theme($e1,§1)` · `Agent($e1,$x1) & Coref($x1,$x2) & Experiencer($e2,$x2) & Member($x1,male) & Theme($e2,§1)` · `Theme:$e1 ▸ Location($e2,$x1) & Experiencer($e1,$x2) & Member($x2,male) & Theme($e1,§1)` |
| autoencoder-L000004 | 15 | 31 | `Experiencer($e1,$x1) & Member($e1,say) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` · `Theme:$e1 ▸ Agent($e2,$x1) & Experiencer($e1,$x2) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` · `Theme:$e1 ▸ Agent($e2,$x1) & Experiencer($e1,$x2) & Member($e1,say) & Member($t1,day) & Time($e1,$t1)` |
| autoencoder-L000005 | 14 | 68 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Agent($e3,$x1) & Theme:$e1 ▸ Patient($e2,$x2) & Member($x1,male) & Theme($e1,§1)` · `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Agent($e3,$x2) & Coref($x1,$x3) & Experiencer($e1,$x3) & Theme($e1,§1)` · `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Agent($e3,$x2) & Experiencer($e1,$x3) & Member($x1,male) & Theme($e1,§1)` |
| autoencoder-L000006 | 14 | 29 | `Agent($e1,$x1) & Location($e1,$x2) & Member($x2,beach) & Member($x1,man)` · `rule consequent:$r1 ▸ Member($x1,small) [graded] & Agent($e1,$x1) & Agent($e2,$x1) & Patient($e1,$x2)` · `Agent($e1,$x1) & Location($e1,$x2) & Location($e2,$x2) & Location($e3,$x2)` |
| autoencoder-L000007 | 13 | 146 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,wear) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,wear)` · `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,wear) & rule premise:$r1 ▸ PartOf($x1,$x2) & rule premise:$r2 ▸ PartOf($x3,$x2) & Agent($e2,$x2)` · `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,wear) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Agent($e3,$x2)` |
| autoencoder-L000008 | 12 | 214 | `rule consequent:$r1 ▸ Member($x1,black) [graded] & rule consequent:$r2 ▸ Member($x1,white) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member black))) [graded] & rule premise:$r2 ▸ Member($x1,(Narrow dog (Member white))) [graded] & Member($x1,(Narrow dog (And (Member black) (Member white))))` · `rule consequent:$r1 ▸ Member($x1,black) [graded] & rule consequent:$r2 ▸ Member($x1,white) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member black))) [graded] & Agent($e1,$x1) & Member($x1,(Narrow dog (And (Member black) (Member white))))` · `rule consequent:$r1 ▸ Member($x1,black) [graded] & rule consequent:$r2 ▸ Member($x1,white) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member black))) [graded] & Member($x1,(Narrow dog (And (Member black) (Member white)))) & Member($x1,(Narrow dog (Member black)))` |
| autoencoder-L000009 | 9 | 60 | `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Coref($x2,$x3) & Experiencer($e1,$x3) & Theme($e1,§1)` · `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1) & Theme:$e1/Theme:$e2 ▸ Patient($e3,$x2) & Theme:$e1 ▸ Theme($e2,§1) & Coref($x1,$x3) & Theme($e1,§1)` · `Theme:$e1 ▸ Theme($e2,§1) & Coref($x1,$x2) & Experiencer($e1,$x2) & Member($x1,male) & Theme($e1,§1)` |
| autoencoder-L000010 | 9 | 42 | `Agent($e1,$x1) & Member($e1,slice) & Member($x1,person) & Patient($e1,$x2)` · `Agent($e1,$x1) & Member($x2,onion) & Member($x1,person) & Patient($e1,$x2)` · `Member($x1,war)` |

### Read as a pattern: shape

The learned groups read as a pattern, at most 15: those found in the most seeds first, then those with the most classes, then with the most families, then in the order of their ids; 379 in all.

| id | the pattern | classes | features | families | seeds | the mutual-information record | status | plain · echo-free |
|---|---|---|---|---|---|---|---|---|
| autoencoder-S000157 | `rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Member($e2,$c2) & rule consequent:$r1 ▸ Time($e1,$e2)` | 5 | 5 | 14 | 5 | mutual-information-S003772 | note | no target · no target |
| autoencoder-S000311 | `Location($e1,$x1) & Member($e1,$c1) & Member($x1,$c2)` | 4 | 4 | 249 | 5 | mutual-information-S002487 | note | no target · no target |
| autoencoder-S000281 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Member($e1,$c1) [denied] & rule consequent:$r1 ▸ Member($x2,$c2) [denied] & rule premise:$r1 ▸ Member($x1,$c3) [denied]` | 4 | 8 | 85 | 5 | mutual-information-S010043 | note | no target · no target |
| autoencoder-S000282 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Member($e1,$c1) [denied] & rule consequent:$r1 ▸ Patient($e1,$x2) [denied] & rule premise:$r1 ▸ Member($x1,$c2) [denied]` | 4 | 8 | 71 | 5 | mutual-information-S010114 | note | no target · no target |
| autoencoder-S000283 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Location($e1,$x2) [denied] & rule consequent:$r1 ▸ Member($e1,$c1) [denied] & rule premise:$r1 ▸ Member($x1,$c2) [denied]` | 4 | 8 | 65 | 5 | mutual-information-S010119 | note | no target · no target |
| autoencoder-S000302 | `rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r2 ▸ Member($e2,$c2) & rule premise:$r1 ▸ PartOf($x1,$x2) & rule premise:$r2 ▸ PartOf($x3,$x2) & GroupOf($x2,$c3)` | 4 | 6 | 40 | 5 | mutual-information-S026163 | note | no target · no target |
| autoencoder-S000312 | `Member($x1,$c1) & Member($x2,$c2) & With($x1,$x2)` | 4 | 4 | 37 | 5 | mutual-information-S002858 | note | no target · no target |
| autoencoder-S000288 | `Agent($e1,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($x2,$c2) & PartOf($x2,$x3)` | 4 | 8 | 26 | 5 | mutual-information-S026417 | note | no target · no target |
| autoencoder-S000254 | `Theme:$e1 ▸ GroupOf($x1,$c1) & Theme:$e1 ▸ Member($e2,$c2) & Experiencer($e1,$x2) & Member($e1,$c3) & Theme($e1,§1)` | 4 | 16 | 24 | 5 | mutual-information-S026534 | note | no target · no target |
| autoencoder-S000304 | `Agent($e1,$x1) & Coref($x2,$x1) & Member($e1,$c1) & Member($x1,$c2) & PartOf($x3,$x2)` | 4 | 6 | 21 | 5 | mutual-information-S026955 | note | no target · no target |
| autoencoder-S000313 | `During($e1,$e2) & Member($e1,$c1) & Member($e2,$c2)` | 4 | 4 | 20 | 5 | mutual-information-S003412 | candidate | not eligible · not eligible |
| autoencoder-S000289 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x2,$c2) & Path($e1,$x2)` | 4 | 8 | 18 | 5 | mutual-information-S011168 | note | no target · no target |
| autoencoder-S000292 | `Before($e1,$e2) & Member($e1,$c1) & Member($e2,$c2) & Member($x1,$c3) & Patient($e1,$x1)` | 4 | 8 | 9 | 5 | mutual-information-S032408 | note | no target · no target |
| autoencoder-S000256 | `Theme:$e1 ▸ During($e2,$e3) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x1) & Member($e1,$c2) & Theme($e1,§1)` | 4 | 16 | 8 | 5 | mutual-information-S032123 | note | no target · no target |
| autoencoder-S000566 | `rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Cardinality($x2,2) & GroupOf($x2,$c2)` | 3 | 6 | 71 | 5 | mutual-information-S010138 | note | no target · no target |

### Read as a frame: shape

Every learned group read as a frame (at most 30), in the order of their ids: the generalization of its tops and the class words that differ, with the paraphrase step's unit for each pair of them.

(the shape view reads no frame: its class words are variables)

### No reading: shape

The learned groups without a reading, at most 10, in the order of their ids — the most classes first, then the most features, then the smallest class number in the group; 1,144 in all.

| id | classes | features | the first three tops |
|---|---|---|---|
| autoencoder-S000001 | 15 | 95 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Location($e1,$x2) & rule consequent:$r1 ▸ Member($e1,$c1) & Location($e2,$x2) & Member($e2,$c1)` · `rule consequent:$r1 ▸ Location($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & Agent($e2,$x2) & Location($e2,$x1) & Member($e2,$c1)` · `rule consequent:$r1 ▸ Location($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & Location($e2,$x1) & Member($e2,$c1) & Member($x1,$c2)` |
| autoencoder-S000002 | 14 | 249 | `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Member($e2,$c2) & Coref($x1,$x2) & Experiencer($e1,$x2) & Member($x1,$c3)` · `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Theme($e2,§1) & Coref($x1,$x2) & Experiencer($e1,$x2) & Member($x1,$c2)` · `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Coref($x1,$x2) & Experiencer($e1,$x2) & Member($e1,$c2) & Member($x1,$c3)` |
| autoencoder-S000003 | 13 | 83 | `Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x2) & Member($e1,$c2) & Theme($e1,§1)` · `Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Theme($e2,§1) & Experiencer($e1,$x2) & Theme($e1,§1)` · `Theme:$e1 ▸ Experiencer($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Experiencer($e1,$x2) & Member($e1,$c1) & Theme($e1,§1)` |
| autoencoder-S000004 | 12 | 412 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Theme($e2,§1) & Member($e1,$c2) & Member($x1,$c3)` · `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Theme($e2,§1) & Member($x1,$c2) & Theme($e1,§1)` · `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Theme($e2,§1) & Member($e1,$c1) & Member($x1,$c2) & Theme($e1,§1)` |
| autoencoder-S000005 | 12 | 280 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Theme($e3,§1) & Experiencer($e1,$x2) & Member($e1,$c2)` · `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Theme($e3,§1) & Experiencer($e1,$x2) & Theme($e1,§1)` · `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Theme($e3,§1) & Member($e1,$c2) & Theme($e1,§1)` |
| autoencoder-S000006 | 12 | 80 | `Agent($e1,$x1) & GroupOf($x2,$c1) & Member($e1,$c2) & Patient($e1,$x2) & Possession($x2,$x3)` · `rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Patient($e2,$x2) & Possession($x2,$x3)` · `rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2) & GroupOf($x2,$c2) & Patient($e2,$x2) & Possession($x2,$x3)` |
| autoencoder-S000007 | 12 | 39 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & Agent($e2,$x1) & Member($e2,$c1) & Member($x1,$c2)` · `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x2,$x3) & GroupOf($x3,$c2) & Member($x1,$c3)` · `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x2,$x3) & Member($x1,$c2)` |
| autoencoder-S000008 | 12 | 34 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2) & rule premise:$r1 ▸ PartOf($x1,$x3) & Agent($e2,$x3) & Patient($e3,$x2)` · `rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x3) & Patient($e3,$x1)` · `rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Agent($e2,$x3) & Member($e2,$c1) & Patient($e3,$x1)` |
| autoencoder-S000009 | 11 | 78 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Coref($x2,$x3) & Experiencer($e1,$x3) & Member($x2,$c2)` · `Theme:$e1 ▸ Agent($e2,$x1) & Coref($x2,$x3) & Experiencer($e1,$x3) & Member($e1,$c1) & Member($x2,$c2)` · `Theme:$e1 ▸ Agent($e2,$x1) & Coref($x2,$x3) & Experiencer($e1,$x3) & Member($x2,$c1) & Theme($e1,§1)` |
| autoencoder-S000010 | 11 | 73 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & In($x2,$x1) & Member($x1,$c2) & Member($x1,(Narrow $c2 (Member $c1)))` · `Agent($e1,$x1) & In($x1,$x2) & Member($e1,$c1) & Member($x1,$c2) & Member($x2,$c3)` · `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & In($x2,$x1) & Member($x1,$c2) & Member($x2,$c3)` |

## Class-word alternations

Two features of one shape that differ in class words only, inside a class or across a recorded pair. An alternation is counted once for its words, whatever the frames that show it: 12,566 alternations, 10,241 of them in one pair of words; tied: 1,245, of which 670 are shown by a TIED pair (LEARNED) and 575 only inside a class that enters s0: two features with the same families, tied by construction and not by the model (CLASS-ONLY). The other 11,321 are shown only by recorded pairs that are not tied or inside classes that do not enter s0.

The 560 learned ones with one pair of words, by what the paraphrase step said of the two words: admitted 0, rejected 21, candidate 1, note 37, split 0, never proposed 501.

### The paraphrase step admitted

(none)

### The paraphrase step rejected

21 in all: by the seeds of the pair, then by the families the two features share, then by the two words.

| id | the two words | the frame | families of x · y · both | together · across | where | seeds | the unit |
|---|---|---|---|---|---|---|---|
| autoencoder-alternation-L002280 | big / small | `rule premise:$r1 ▸ Member($x1,(Narrow dog (Member $c1))) [graded] & Agent($e1,$x1)` | 4 · 5 · 4 | 1 · 3 | pair 1759 · 2479, cosine 0.965 (+4); class 5118 (+1) | 5 | paraphrase-E000109 (rejected) |
| autoencoder-alternation-L011946 | run / stand | `Location($e1,$x1) & Member($e1,$c1) & Member($x1,field)` | 4 · 3 · 3 | 0 · 3 | pair 2400 · 3483, cosine 0.967 | 5 | paraphrase-E000970 (rejected) |
| autoencoder-alternation-L009832 | man / woman | `Member($e1,dress) & Member($x1,$c1) & Patient($e1,$x1)` | 3 · 3 · 2 | 0 · 2 | pair 3654 · 3809, cosine 0.970 (+6); class 5134 | 5 | paraphrase-E000772 (rejected) |
| autoencoder-alternation-L003102 | brown / white | `rule premise:$r1 ▸ Member($x1,(Narrow cat (Member $c1))) [graded]` | 1 · 2 · 1 | 1 · 0 | pair 4556 · 5254, cosine 0.994 (+2); class 1437 (+2) | 5 | paraphrase-E000202 (rejected) |
| autoencoder-alternation-L003570 | car / jeep | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member black))) [graded]` | 2 · 1 · 1 | 0 · 1 | pair 4338 · 5223, cosine 0.968 | 5 | paraphrase-E000221 (rejected) |
| autoencoder-alternation-L008082 | grass / hay | `Patient($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4357 · 5258, cosine 0.993; class 5258 | 5 | paraphrase-E000579 (rejected) |
| autoencoder-alternation-L008562 | hot / sunny | `Member($t1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4530 · 5187, cosine 0.950; class 5187 | 5 | paraphrase-E000642 (rejected) |
| autoencoder-alternation-L009332 | large / small | `Member($x1,(Narrow dog (And (Member $c1) (Member white))))` | 1 · 3 · 1 | 0 · 1 | pair 3422 · 5092, cosine 0.882; class 5308 | 5 | paraphrase-E000697 (rejected) |
| autoencoder-alternation-L011430 | rainy / sunny | `Member($t1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4530 · 5187, cosine 0.950; class 5187 | 5 | paraphrase-E000919 (rejected) |
| autoencoder-alternation-L002605 | black / white | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x1) & Agent($e2,$x1)` | 3 · 3 · 2 | 1 · 1 | pair 3326 · 3327, cosine 0.908 (+2); class 1771 (+5) | 4 | paraphrase-E000136 (rejected) |
| autoencoder-alternation-L007495 | flute / instrument | `Member($x1,$c1)` | 2 · 3 · 2 | 0 · 2 | pair 3575 · 4429, cosine 0.952 | 4 | paraphrase-E000542 (rejected) |
| autoencoder-alternation-L002907 | boy / kid | `Cardinality($x1,2) & GroupOf($x1,$c1)` | 5 · 5 · 3 | 0 · 3 | pair 1776 · 1904, cosine 0.863 (+1); class 5253 | 3 | paraphrase-E000168 (rejected) |
| autoencoder-alternation-L002521 | black / brown | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x1) & Location($e1,$x2) & Location($e2,$x2)` | 3 · 3 · 2 | 2 · 0 | pair 3826 · 3827, cosine 0.894; class 5254 (+1) | 3 | paraphrase-E000125 (rejected) |
| autoencoder-alternation-L009015 | jeep / vehicle | `Member($x1,$c1)` | 3 · 7 · 2 | 0 · 2 | pair 1046 · 3392, cosine 0.862; class 5223 | 3 | paraphrase-E000661 (rejected) |
| autoencoder-alternation-L012170 | side / top | `Member($x1,$c1)` | 6 · 5 · 1 | 0 · 1 | pair 1226 · 1856, cosine 0.891 | 3 | paraphrase-E000988 (rejected) |
| autoencoder-alternation-L002898 | box / container | `Member($x1,$c1)` | 2 · 2 · 1 | 0 · 1 | pair 4423 · 4499, cosine 0.899 | 2 | paraphrase-E000163 (rejected) |
| autoencoder-alternation-L004103 | chop_down / water | `Member($e1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4626 · 5324, cosine 0.876 | 2 | paraphrase-E000272 (rejected) |
| autoencoder-alternation-L011867 | rocky / sandy | `rule premise:$r1 ▸ Member($x1,(Narrow beach (Member $c1))) [graded]` | 1 · 2 · 1 | 0 · 1 | pair 4609 · 5326, cosine 0.872 | 2 | paraphrase-E000960 (rejected) |
| autoencoder-alternation-L002905 | boy / girl | `GroupOf($x1,(Narrow $c1 (Member young)))` | 4 · 3 · 2 | 0 · 2 | pair 2375 · 3590, cosine 0.878 (+1) | 1 | paraphrase-E000166 (rejected) |
| autoencoder-alternation-L006780 | enemy / friend | `GroupOf($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4295 · 5308, cosine 0.960 | 1 | paraphrase-E000493 (rejected) |
| autoencoder-alternation-L011622 | recruit / soldier | `GroupOf($x1,$c1)` | 1 · 4 · 1 | 0 · 1 | pair 2116 · 5180, cosine 0.976 | 1 | paraphrase-E000927 (rejected) |

Examples:

- autoencoder-alternation-L002280: x: A big black and white dog is carrying a stick and is swimming / y: A small black and white dog is biting a stick and is swimming
- autoencoder-alternation-L011946: x: A black and white dog with a large branch is running in the field / y: A black and white dog with a large branch is standing in the field
- autoencoder-alternation-L009832: x: A man dressed in black is wearing inline skates and performing acrobatics on a rail / y: A woman dressed in black is wearing inline skates and performing a trick on a rail
- autoencoder-alternation-L003102: one sentence holds both: A brown and white cat with a brown and black bandanna is running very fast
- autoencoder-alternation-L003570: x: A man is standing on a dirt hill next to a black car / y: A man is standing on a dirt hill next to a black jeep

### The paraphrase step left as a candidate or a note

38 in all, the first 20 shown: by the seeds of the pair, then by the families the two features share, then by the two words.

| id | the two words | the frame | families of x · y · both | together · across | where | seeds | the unit |
|---|---|---|---|---|---|---|---|
| autoencoder-alternation-L001486 | attorney / lawyer | `GroupOf($x1,$c1) & Possession($x1,$x2)` | 4 · 4 · 3 | 0 · 3 | pair 1978 · 2189, cosine 0.990 (+2) | 5 | paraphrase-E000053 (note) |
| autoencoder-alternation-L006298 | doctor / patient | `Member($x1,$c1)` | 3 · 2 · 2 | 1 · 1 | pair 2942 · 4078, cosine 0.940 | 5 | paraphrase-E000433 (note) |
| autoencoder-alternation-L001634 | baby / tiger | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4570 · 5234, cosine 0.997 | 5 | paraphrase-E000059 (note) |
| autoencoder-alternation-L002081 | beat / keep | `Member($e1,$c1)` | 2 · 1 · 1 | 1 · 0 | pair 4477 · 5151, cosine 0.994; class 5151 | 5 | paraphrase-E000090 (note) |
| autoencoder-alternation-L002100 | beat / whisk | `Member($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4477 · 5151, cosine 0.994 | 5 | paraphrase-E000091 (note) |
| autoencoder-alternation-L002822 | bounce / hop | `Member($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4384 · 5097, cosine 0.940; class 5097 | 5 | paraphrase-E000156 (note) |
| autoencoder-alternation-L003170 | building / palace | `Member($x1,$c1)` | 4 · 1 · 1 | 0 · 1 | pair 2106 · 5297, cosine 0.853 | 5 | paraphrase-E000206 (note) |
| autoencoder-alternation-L003671 | cart / cross | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4458 · 5140, cosine 0.961 | 5 | paraphrase-E000233 (note) |
| autoencoder-alternation-L005273 | cub / tiger | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4570 · 5234, cosine 0.997 | 5 | paraphrase-E000351 (note) |
| autoencoder-alternation-L006989 | face / turn | `rule consequent:$r1 ▸ Member($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4065 · 5131, cosine 0.967 (+1) | 5 | paraphrase-E000504 (note) |
| autoencoder-alternation-L009000 | jacket / t_shirt | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member white))) [graded]` | 1 · 2 · 1 | 0 · 1 | pair 4591 · 5264, cosine 0.963 | 5 | paraphrase-E000659 (note) |
| autoencoder-alternation-L010296 | mow / shake | `Member($e1,$c1)` | 2 · 3 · 1 | 0 · 1 | pair 3428 · 4356, cosine 0.994 | 5 | paraphrase-E000799 (note) |
| autoencoder-alternation-L010308 | muscular / shirtless | `rule premise:$r1 ▸ Member($x1,(Narrow man (Member $c1))) [graded]` | 1 · 2 · 1 | 0 · 1 | pair 4388 · 5105, cosine 0.942 (+1) | 5 | paraphrase-E000802 (note) |
| autoencoder-alternation-L010589 | orbit / survey | `Member($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4313 · 4989, cosine 0.990; class 4989 | 5 | paraphrase-E000826 (note) |
| autoencoder-alternation-L010775 | path / trail | `Member($x1,$c1)` | 3 · 1 · 1 | 0 · 1 | pair 3315 · 5204, cosine 0.906; class 5204 | 5 | paraphrase-E000842 (candidate) |
| autoencoder-alternation-L011865 | rock / shorts | `GroupOf($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4565 · 5240, cosine 0.982 | 5 | paraphrase-E000955 (note) |
| autoencoder-alternation-L012194 | sit_up / take_a_break | `rule consequent:$r1 ▸ Member($e1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4493 · 5297, cosine 0.977 | 5 | paraphrase-E001002 (note) |
| autoencoder-alternation-L012195 | site / website | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4162 · 4949, cosine 0.988 | 5 | paraphrase-E001003 (note) |
| autoencoder-alternation-L012192 | sit / wear | `Agent($e1,$x1) & Agent($e2,$x1) & Agent($e3,$x1) & Member($e1,$c1) & Member($x1,man)` | 3 · 5 · 3 | 3 · 0 | pair 1859 · 3637, cosine 0.914 | 4 | paraphrase-E000999 (note) |
| autoencoder-alternation-L001109 | application / tradition | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4151 · 4835, cosine 0.991 | 4 | paraphrase-E000037 (note) |

Examples:

- autoencoder-alternation-L001486: x: Malvo's attorneys mounted an insanity defense, arguing that Muhammad's indoctrination left him unable to tell right from wrong. / y: Malvo's lawyers have presented an insanity defense, saying brainwashing by convicted sniper John Allen Muhammad left Malvo incapable of knowing right from wrong
- autoencoder-alternation-L006298: x: Greg Robinson, a doctor who has AIDS, resigned from Health Canada's advisory committee because of what he described as inconsistencies in the access program. / y: Dr. Greg Robinson -- an AIDS patient -- left Health Canada's advisory committee because of inconsistencies in pot access.
- autoencoder-alternation-L001634: x: A baby is playing with a doll / y: A baby tiger is playing with a ball
- autoencoder-alternation-L002081: one sentence holds both: A woman is beating the man that is keeping two eggs in the bowl, using a wire whisk
- autoencoder-alternation-L002100: x: A woman is beating two eggs in a bowl and using a whisk made of wire / y: Eggs are being strongly whisked in a bowl by a person

### Never proposed by the paraphrase step: untested

501 in all, the first 40 shown: by the seeds of the pair, then by the families the two features share, then by the two words.

| id | the two words | the frame | families of x · y · both | together · across | where | seeds | the unit |
|---|---|---|---|---|---|---|---|
| autoencoder-alternation-L004035 | chef / oil | `Member($x1,$c1)` | 3 · 3 · 2 | 2 · 0 | pair 3398 · 3400, cosine 0.976 | 5 | — |
| autoencoder-alternation-L005567 | death / prosecutor | `Member($x1,$c1)` | 3 · 2 · 2 | 2 · 0 | pair 3000 · 4111, cosine 0.994 | 5 | — |
| autoencoder-alternation-L007849 | gear / suit | `Member($x1,$c1)` | 2 · 4 · 2 | 0 · 2 | pair 1983 · 4587, cosine 0.896 | 5 | — |
| autoencoder-alternation-L000125 | accuse / interrogation | `Member($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 3980 · 4849, cosine 0.938 | 5 | — |
| autoencoder-alternation-L000347 | admit / help | `Member($e1,$c1) & Theme($e1,§1)` | 3 · 4 · 1 | 1 · 0 | pair 2251 · 2791, cosine 0.919 (+1) | 5 | — |
| autoencoder-alternation-L000348 | admit / interrogation | `Member($e1,$c1)` | 3 · 1 · 1 | 1 · 0 | pair 2791 · 4849, cosine 0.899 | 5 | — |
| autoencoder-alternation-L000437 | advertisement / bicyclist | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4620 · 5327, cosine 0.988 | 5 | — |
| autoencoder-alternation-L000442 | advertisement / pond | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4112 · 5327, cosine 0.971 | 5 | — |
| autoencoder-alternation-L001122 | appoint / implement | `Member($e1,$c1)` | 2 · 1 · 1 | 1 · 0 | pair 4282 · 4938, cosine 0.954; class 4938 | 5 | — |
| autoencoder-alternation-L001277 | arrange / shake | `Member($e1,$c1)` | 2 · 3 · 1 | 0 · 1 | pair 3428 · 4377, cosine 0.862 | 5 | — |
| autoencoder-alternation-L001292 | arrest / question | `Member($e1,$c1)` | 3 · 1 · 1 | 1 · 0 | pair 3256 · 4979, cosine 0.982 | 5 | — |
| autoencoder-alternation-L001302 | arrive / evacuate | `Theme:$e1 ▸ Member($e2,$c1)` | 1 · 2 · 1 | 1 · 0 | pair 3988 · 4663, cosine 0.949 | 5 | — |
| autoencoder-alternation-L001620 | baby / bread | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4569 · 5234, cosine 0.954 | 5 | — |
| autoencoder-alternation-L001627 | baby / garlic | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4572 · 5234, cosine 0.990 | 5 | — |
| autoencoder-alternation-L001636 | back / backyard | `Member($x1,$c1)` | 2 · 2 · 1 | 0 · 1 | pair 4518 · 4525, cosine 0.927 | 5 | — |
| autoencoder-alternation-L002075 | beat / dye | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | 2 · 1 · 1 | 0 · 1 | pair 4477 · 5151, cosine 0.994 (+1) | 5 | — |
| autoencoder-alternation-L002097 | beat / table | `Member($e1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4477 · 5151, cosine 0.994 | 5 | — |
| autoencoder-alternation-L002099 | beat / use | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | 2 · 1 · 1 | 1 · 0 | pair 4477 · 5151, cosine 0.994 | 5 | — |
| autoencoder-alternation-L002117 | bed / tunnel | `Member($x1,$c1)` | 1 · 2 · 1 | 1 · 0 | pair 4440 · 5127, cosine 0.900 | 5 | — |
| autoencoder-alternation-L002236 | bicyclist / hillside | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4620 · 5327, cosine 0.988 | 5 | — |
| autoencoder-alternation-L002237 | bicyclist / hungry | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4620 · 5327, cosine 0.988 | 5 | — |
| autoencoder-alternation-L002238 | bicyclist / pond | `Member($x1,$c1)` | 2 · 2 · 1 | 0 · 1 | pair 4112 · 4620, cosine 0.966 | 5 | — |
| autoencoder-alternation-L002239 | bicyclist / pyramid | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4620 · 5327, cosine 0.988 | 5 | — |
| autoencoder-alternation-L002509 | birthday / daughter | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4097 · 4739, cosine 0.908 | 5 | — |
| autoencoder-alternation-L002512 | birthday / smile | `Member($x1,$c1)` | 1 · 2 · 1 | 1 · 0 | pair 4098 · 4739, cosine 0.919 | 5 | — |
| autoencoder-alternation-L002529 | black / burning | `rule premise:$r1 ▸ Member($x1,(Narrow car (Member $c1))) [graded]` | 2 · 1 · 1 | 0 · 1 | pair 4338 · 5223, cosine 0.968 | 5 | — |
| autoencoder-alternation-L002745 | boil / stir | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | 1 · 2 · 1 | 0 · 1 | pair 4410 · 5183, cosine 0.962 | 5 | — |
| autoencoder-alternation-L002819 | bottom / slide | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4444 · 5275, cosine 0.973 | 5 | — |
| autoencoder-alternation-L002894 | bowl / sprinkle | `Member($e1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4468 · 5234, cosine 0.970 | 5 | — |
| autoencoder-alternation-L002953 | bread / cub | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4569 · 5234, cosine 0.954 | 5 | — |
| autoencoder-alternation-L002954 | bread / doll | `Member($x1,$c1)` | 2 · 1 · 1 | 0 · 1 | pair 4569 · 5234, cosine 0.954 | 5 | — |
| autoencoder-alternation-L002955 | bread / garlic | `Member($x1,$c1)` | 2 · 2 · 1 | 1 · 0 | pair 4569 · 4572, cosine 0.941 | 5 | — |
| autoencoder-alternation-L002958 | bread / tiger | `Member($x1,$c1)` | 2 · 2 · 1 | 0 · 1 | pair 4569 · 4570, cosine 0.942 | 5 | — |
| autoencoder-alternation-L002961 | break / sprinkle | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | 1 · 2 · 1 | 0 · 1 | pair 4468 · 5234, cosine 0.970 | 5 | — |
| autoencoder-alternation-L002997 | british / desperate | `rule consequent:$r1 ▸ Member($x1,$c1) [graded]` | 2 · 1 · 1 | 0 · 1 | pair 4201 · 4834, cosine 0.998 | 5 | — |
| autoencoder-alternation-L003138 | bucket / eye | `GroupOf($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4417 · 5117, cosine 0.912 | 5 | — |
| autoencoder-alternation-L003221 | business / collapse | `Member($x1,$c1)` | 3 · 1 · 1 | 1 · 0 | pair 2798 · 4979, cosine 0.967 | 5 | — |
| autoencoder-alternation-L003437 | cap / gear | `Member($x1,$c1)` | 1 · 2 · 1 | 0 · 1 | pair 4587 · 5255, cosine 0.890 | 5 | — |
| autoencoder-alternation-L003668 | carry_out / help | `Theme:$e1 ▸ Member($e2,$c1)` | 1 · 2 · 1 | 1 · 0 | pair 4153 · 4849, cosine 0.935 | 5 | — |
| autoencoder-alternation-L003672 | cart / doctor | `Member($x1,$c1)` | 2 · 3 · 1 | 0 · 1 | pair 2942 · 4458, cosine 0.864 | 5 | — |

### Only inside a class: tied by construction

575 class-word alternations are tied only inside a class, 385 of them with one pair of words, which this section counts and lists. By the families of that class: 1: 382 · 2: 2 · 3-4: 1 · 5-9: 0 · 10+: 0 — in a class of one family the two features come from the sentences of one family.

By what the paraphrase step said of the two words: admitted 2, rejected 26, candidate 8, note 62, split 0, never proposed 287.

Those the paraphrase step admitted or rejected (at most 30): the admitted first, then those in the classes with the most families, then by the two words:

| id | the two words | the frame | families of x · y · both | together · across | the class | the unit |
|---|---|---|---|---|---|---|
| autoencoder-alternation-L004055 | child / kid | `GroupOf($x1,(Narrow $c1 (Member small)))` | 1 · 1 · 1 | 0 · 1 | class 5090, 1 family | paraphrase-E000261 (admitted) |
| autoencoder-alternation-L009722 | little / small | `GroupOf($x1,(Narrow table (Member $c1)))` | 1 · 1 · 1 | 0 · 1 | class 5158, 1 family | paraphrase-E000721 (admitted) |
| autoencoder-alternation-L000981 | animal / dog | `Member($x1,(Narrow $c1 (And (Member large) (Member white))))` | 1 · 1 · 1 | 0 · 1 | class 5092, 1 family | paraphrase-E000030 (rejected) |
| autoencoder-alternation-L001759 | ball / volleyball | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member broken))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5093, 1 family | paraphrase-E000070 (rejected) |
| autoencoder-alternation-L001866 | barbell / weight | `Patient($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5193, 1 family | paraphrase-E000073 (rejected) |
| autoencoder-alternation-L003042 | broken / new | `rule premise:$r1 ▸ Member($x1,(Narrow volleyball (Member $c1))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5093, 1 family | paraphrase-E000192 (rejected) |
| autoencoder-alternation-L003779 | cat / dog | `GroupOf($x1,(Narrow $c1 (Member white)))` | 1 · 1 · 1 | 0 · 1 | class 5136, 1 family (+1) | paraphrase-E000237 (rejected) |
| autoencoder-alternation-L004201 | clean / dirty | `rule premise:$r1 ▸ Member($x1,(Narrow water (Member $c1))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5336, 1 family | paraphrase-E000278 (rejected) |
| autoencoder-alternation-L004207 | clean / muddy | `rule premise:$r1 ▸ Member($x1,(Narrow water (Member $c1))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5336, 1 family | paraphrase-E000279 (rejected) |
| autoencoder-alternation-L004249 | clear / dirty | `Degree($x1,$c1,very)` | 1 · 1 · 1 | 0 · 1 | class 5169, 1 family | paraphrase-E000282 (rejected) |
| autoencoder-alternation-L004339 | clown / performer | `Member($x1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5315, 1 family | paraphrase-E000299 (rejected) |
| autoencoder-alternation-L004564 | concert / show | `Member($x1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5171, 1 family | paraphrase-E000315 (rejected) |
| autoencoder-alternation-L004669 | construction / work | `rule consequent:$r1 ▸ From($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5297, 1 family | paraphrase-E000320 (rejected) |
| autoencoder-alternation-L005536 | dead / leafless | `rule consequent:$r1 ▸ Member($x1,$c1) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5125, 1 family | paraphrase-E000398 (rejected) |
| autoencoder-alternation-L007512 | food / noodle | `Patient($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5183, 1 family | paraphrase-E000544 (rejected) |
| autoencoder-alternation-L008021 | golf / tennis | `Member($x1,(Narrow ball (And (Member dirty) (Mod $c1))))` | 1 · 1 · 1 | 0 · 1 | class 5178, 1 family | paraphrase-E000576 (rejected) |
| autoencoder-alternation-L008274 | have_a_nap / have_a_rest | `Member($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5129, 1 family | paraphrase-E000620 (rejected) |
| autoencoder-alternation-L008276 | heal / revive | `Member($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5140, 1 family | paraphrase-E000624 (rejected) |
| autoencoder-alternation-L008570 | huge / small | `rule premise:$r1 ▸ Member($x1,(Narrow stick (Member $c1))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5229, 1 family | paraphrase-E000644 (rejected) |
| autoencoder-alternation-L009506 | left / right | `rule consequent:$r1 ▸ Direction($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5323, 1 family | paraphrase-E000704 (rejected) |
| autoencoder-alternation-L010208 | monument / structure | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member red))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5317, 1 family | paraphrase-E000792 (rejected) |
| autoencoder-alternation-L010299 | muddy / snowy | `rule premise:$r1 ▸ Member($x1,(Narrow path (Member $c1))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5204, 1 family | paraphrase-E000800 (rejected) |
| autoencoder-alternation-L010380 | new / tattered | `rule premise:$r1 ▸ Member($x1,(Narrow volleyball (Member $c1))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5093, 1 family | paraphrase-E000806 (rejected) |
| autoencoder-alternation-L010495 | old / young | `GroupOf($x1,(Narrow biker (And (Member $c1) (Mod dirt))))` | 1 · 1 · 1 | 0 · 1 | class 5085, 1 family (+1) | paraphrase-E000820 (rejected) |
| autoencoder-alternation-L010774 | path / road | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member snowy))) [graded]` | 1 · 1 · 1 | 0 · 1 | class 5204, 1 family | paraphrase-E000841 (rejected) |
| autoencoder-alternation-L011896 | round / square | `GroupOf($x1,(Narrow table (Member $c1)))` | 1 · 1 · 1 | 0 · 1 | class 5158, 1 family | paraphrase-E000964 (rejected) |
| autoencoder-alternation-L012287 | spice / sugar | `Patient($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5169, 1 family | paraphrase-E001018 (rejected) |
| autoencoder-alternation-L012446 | table_football / table_tennis | `rule consequent:$r1 ▸ Patient($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5310, 1 family | paraphrase-E001045 (rejected) |

The others, at most 15: those in the classes with the most families first, then by the two words:

| id | the two words | the frame | families of x · y · both | together · across | the class | the unit |
|---|---|---|---|---|---|---|
| autoencoder-alternation-L002293 | big / white | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Member($x1,(Narrow dog (Member big))) & Member($x1,(Narrow dog (Member white)))` | 3 · 3 · 3 | 3 · 0 | class 3617, 3 families | — |
| autoencoder-alternation-L004887 | couch / sofa | `Member($x1,$c1)` | 2 · 2 · 2 | 0 · 2 | class 4551, 2 families | paraphrase-E000334 (candidate) |
| autoencoder-alternation-L012148 | short / shorts | `In($x1,$c1)` | 2 · 2 · 2 | 0 · 2 | class 4393, 2 families (+1) | paraphrase-E000986 (note) |
| autoencoder-alternation-L000083 | 737_700 / option | `GroupOf($x1,$c1)` | 1 · 1 · 1 | 1 · 0 | class 4732, 1 family | paraphrase-E000002 (note) |
| autoencoder-alternation-L000085 | abortion / record | `GroupOf($x1,$c1)` | 1 · 1 · 1 | 1 · 0 | class 4650, 1 family | — |
| autoencoder-alternation-L000086 | abortion / statistic | `GroupOf($x1,$c1)` | 1 · 1 · 1 | 1 · 0 | class 4650, 1 family | — |
| autoencoder-alternation-L000097 | accelerate / delivery | `Member($e1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 4732, 1 family | — |
| autoencoder-alternation-L000098 | accelerate / exercise | `rule consequent:$r1 ▸ Member($e1,$c1)` | 1 · 1 · 1 | 1 · 0 | class 4732, 1 family | — |
| autoencoder-alternation-L000180 | action / relationship | `GroupOf($x1,$c1)` | 1 · 1 · 1 | 1 · 0 | class 4656, 1 family | — |
| autoencoder-alternation-L000185 | acute / respiratory | `rule consequent:$r1 ▸ Member($x1,$c1) [graded]` | 1 · 1 · 1 | 1 · 0 | class 5067, 1 family | — |
| autoencoder-alternation-L000186 | acute / severe | `rule consequent:$r1 ▸ Member($x1,$c1) [graded]` | 1 · 1 · 1 | 1 · 0 | class 5067, 1 family | — |
| autoencoder-alternation-L000440 | advertisement / hillside | `Member($x1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5327, 1 family | — |
| autoencoder-alternation-L000441 | advertisement / hungry | `Member($x1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5327, 1 family | — |
| autoencoder-alternation-L000443 | advertisement / pyramid | `Member($x1,$c1)` | 1 · 1 · 1 | 0 · 1 | class 5327, 1 family | — |
| autoencoder-alternation-L000524 | advise / say | `Theme:$e1 ▸ Member($e2,$c1)` | 1 · 1 · 1 | 0 · 1 | class 4896, 1 family | — |

## Relation alternations

Two features of one size that differ in one relation name: masking that atom's head gives one frame. They are notes — the generalizer does not anti-unify two relation names — with what the paraphrase step (its unit that puts the one relation name for the other in that atom, whatever the frame around it) and the role-filler step (a unit with the two relations for the class of the atom's first argument; lexicalized view) say of them.

**lexicalized**: 304 relation alternations; tied: 126 — 65 shown by a TIED pair (learned), 61 only inside a class (class-only). The paraphrase step has a unit for 4 (admitted 2, rejected 1, note 1) of the learned ones and for 2 (rejected 1, note 1) of the class-only ones. The role-filler step has a unit for 6 of the learned ones (0 admitted) and for 1 of the class-only ones (0 admitted).

The learned ones with a unit (at most 30): the pairs tied in the most seeds first, then the two features that share the most families, then by the two atoms as the records spell them:

| id | the two atoms | the frame | support: x · y · both · together · across | where | seeds | units |
|---|---|---|---|---|---|---|
| autoencoder-alternation-L012601 | `rule consequent:$r1 ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1 ▸ Location($e1,$x1)` | `rule consequent:$r1 ▸ Member($e1,sit) & rule consequent:$r1 ▸ _($e1,$x1)` | 16 · 15 · 15 · 15 · 0 | pair 371 · 406, cosine 0.988 (+4) | 5 | paraphrase —; role-filler role-filler-U000411 (note, walk) |
| autoencoder-alternation-L012770 | `Agent($e1,$x1)` ⇄ `Patient($e1,$x1)` | `Member($e1,hold) & _($e1,$x1)` | 15 · 16 · 15 · 15 · 0 | pair 368 · 402, cosine 0.999 (+22); class 1453 (+18) | 5 | paraphrase —; role-filler role-filler-U000075 (note, chase), role-filler-U000125 (note, draw) |
| autoencoder-alternation-L012604 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` ⇄ `rule consequent:$r1 ▸ Location($e1,$x1) [denied]` | `rule consequent:$r1 ▸ Member($e1,sit) [denied] & rule consequent:$r1 ▸ _($e1,$x1) [denied]` | 8 · 7 · 7 · 7 · 0 | pair 956 · 1154, cosine 0.985 (+7); class 3505 | 5 | paraphrase —; role-filler role-filler-U000411 (note, walk) |
| autoencoder-alternation-L012602 | `rule consequent:$r1 ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1 ▸ Patient($e1,$x1)` | `rule consequent:$r1 ▸ During($e1,$e2) & rule consequent:$r1 ▸ _($e1,$x1)` | 3 · 5 · 3 · 3 · 0 | pair 1628 · 2952, cosine 0.990 (+6); class 1612 (+1) | 5 | paraphrase —; role-filler role-filler-U000142 (note, eat) |
| autoencoder-alternation-L012605 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` ⇄ `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `rule consequent:$r1 ▸ Member($e1,sit) [denied] & rule consequent:$r1 ▸ _($e2,$x1) [denied]` | 4 · 3 · 3 · 3 · 0 | pair 2416 · 3505, cosine 0.892 (+3); class 708 (+3) | 5 | paraphrase —; role-filler role-filler-U000075 (note, chase) |
| autoencoder-alternation-L012863 | `PartOf($x1,$x2)` ⇄ `Possession($x1,$x2)` | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Coref($x4,$x1) & _($x3,$x4)` | 3 · 5 · 3 · 1 · 2 | pair 1711 · 3551, cosine 0.955 (+18) | 5 | paraphrase paraphrase-E003233 (admitted); role-filler — |
| autoencoder-alternation-L012791 | `Goal($e1,$x1)` ⇄ `Source($e1,$x1)` | `Member($x1,pool) & _($e1,$x1)` | 3 · 3 · 2 · 0 · 2 | pair 3366 · 3757, cosine 0.908 | 5 | paraphrase paraphrase-E002889 (rejected); role-filler — |
| autoencoder-alternation-L012864 | `Patient($e1,$x1)` ⇄ `Theme($e1,$x1)` | `Location($e1,$x1) & Member($x2,ball) & _($e1,$x2)` | 4 · 3 · 2 · 0 · 2 | pair 2452 · 3581, cosine 0.959 (+1) | 5 | paraphrase paraphrase-E003237 (admitted); role-filler — |
| autoencoder-alternation-L012848 | `Location($e1,$x1)` ⇄ `Through($e1,$x1)` | `Agent($e1,$x1) & Member($e1,run) & Member($x1,dog) & _($e1,$x2)` | 10 · 6 · 2 · 0 · 2 | pair 714 · 1468, cosine 0.915 (+1) | 1 | paraphrase paraphrase-E003099 (note); role-filler role-filler-U000335 (note, run) |

The other learned ones, at most 15: the pairs tied in the most seeds first, then the two features that share the most families, then by the two atoms as the records spell them.

| id | the two atoms | the frame | support: x · y · both · together · across | where | seeds | units |
|---|---|---|---|---|---|---|
| autoencoder-alternation-L012768 | `Agent($e1,$x1)` ⇄ `Location($e1,$x1)` | `Member($e1,sit) & _($e1,$x1)` | 51 · 41 · 41 · 41 · 0 | pair 88 · 109, cosine 0.987 (+15); class 2424 (+5) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012771 | `Agent($e1,$x1)` ⇄ `Recipient($e1,$x1)` | `Member($e1,tell) & _($e1,$x1)` | 18 · 17 · 17 · 17 · 0 | pair 307 · 328, cosine 0.999 (+7); class 439 (+5) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012833 | `Holder($e1,$x1)` ⇄ `Theme($e1,$x1)` | `Member($e1,have) & _($e1,$x1)` | 12 · 11 · 11 · 11 · 0 | pair 519 · 567, cosine 0.999 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012641 | `Not ▸ Agent($e1,$x1)` ⇄ `Not ▸ Location($e1,$x1)` | `Not ▸ Member($e1,play) & Not ▸ _($e1,$x1)` | 15 · 8 · 8 · 8 · 0 | pair 408 · 932, cosine 0.891; class 1442 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012767 | `Agent($e1,$x1)` ⇄ `Goal($e1,$x1)` | `Member($e1,put) & _($e1,$x1)` | 9 · 8 · 8 · 8 · 0 | pair 773 · 906, cosine 0.905 (+1); class 1300 (+2) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012584 | `rule consequent:$r1/Not ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1/Not ▸ Location($e1,$x1)` | `rule consequent:$r1/Not ▸ Member($e1,play) & rule consequent:$r1/Not ▸ _($e1,$x1)` | 8 · 7 · 7 · 7 · 0 | pair 934 · 1118, cosine 0.972 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012769 | `Agent($e1,$x1)` ⇄ `Path($e1,$x1)` | `Member($e1,climb) & _($e1,$x1)` | 10 · 7 · 7 · 7 · 0 | pair 682 · 1120, cosine 0.987 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012773 | `Agent($e1,$x1)` ⇄ `Theme($e1,$x1)` | `Member($e1,drop) & _($e1,$x1)` | 8 · 7 · 7 · 7 · 0 | pair 975 · 1176, cosine 0.995 (+8); class 598 (+5) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012642 | `Not ▸ Agent($e1,$x1)` ⇄ `Not ▸ Patient($e1,$x1)` | `Not ▸ Member($e1,wear) & Not ▸ _($e1,$x1)` | 9 · 6 · 6 · 6 · 0 | pair 795 · 1402, cosine 0.977 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012845 | `Location($e1,$x1)` ⇄ `Patient($e1,$x1)` | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,woman) & Patient($e1,$x2) & _($e2,$x3)` | 6 · 7 · 6 · 5 · 1 | pair 1175 · 1450, cosine 0.970 (+9); class 2526 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012772 | `Agent($e1,$x1)` ⇄ `Source($e1,$x1)` | `Member($e1,remove) & _($e1,$x1)` | 7 · 5 · 5 · 5 · 0 | pair 1121 · 1739, cosine 0.994; class 2328 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012585 | `rule consequent:$r1/Not ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1/Not ▸ Patient($e1,$x1)` | `rule consequent:$r1/Not ▸ Member($e1,wear) & rule consequent:$r1/Not ▸ _($e1,$x1)` | 5 · 4 · 4 · 4 · 0 | pair 1736 · 2380, cosine 0.988 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012600 | `rule consequent:$r1 ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1 ▸ Experiencer($e1,$x1)` | `rule consequent:$r1 ▸ _($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & rule premise:$r2 ▸ PartOf($x3,$x2) & Experiencer($e2,$x2) & Stimulus($e2,$x4)` | 4 · 5 · 4 · 4 · 0 | pair 1702 · 2271, cosine 0.989 (+4); class 1701 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012640 | `Not ▸ Agent($e1,$x1)` ⇄ `Not ▸ Goal($e1,$x1)` | `Not ▸ Member($e1,put) & Not ▸ _($e1,$x1)` | 5 · 4 · 4 · 4 · 0 | pair 1893 · 2564, cosine 0.979 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-L012706 | `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1)` ⇄ `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1)` | `Theme:$e1/Theme:$e2 ▸ _($e3,$x1) & Theme:$e1 ▸ Entails($e2)` | 7 · 5 · 4 · 4 · 0 | pair 1076 · 1670, cosine 0.943 (+6); class 2968 | 5 | paraphrase —; role-filler — |

The class-only ones with a unit (at most 15): those in the classes with the most families first, then by the two atoms as the records spell them:

| id | the two atoms | the frame | support: x · y · both · together · across | the class | units |
|---|---|---|---|---|---|
| autoencoder-alternation-L012775 | `Agent($e1,$x1)` ⇄ `To($e1,$x1)` | `Member($e1,add) & _($e1,$x1)` | 3 · 3 · 3 · 2 · 1 | class 2714, 3 families | paraphrase —; role-filler role-filler-U000395 (note, talk) |
| autoencoder-alternation-L012612 | `rule consequent:$r1 ▸ Down($e1,hill)` ⇄ `rule consequent:$r1 ▸ Up($e1,hill)` | `rule consequent:$r1 ▸ _($e1,hill)` | 1 · 1 · 1 · 0 · 1 | class 5327, 1 family | paraphrase paraphrase-E001721 (note); role-filler — |
| autoencoder-alternation-L012781 | `Down($e1,hill)` ⇄ `Up($e1,hill)` | `_($e1,hill)` | 1 · 1 · 1 · 0 · 1 | class 5327, 1 family | paraphrase paraphrase-E002800 (rejected); role-filler — |

**shape**: 259 relation alternations; tied: 173 — 73 shown by a TIED pair (learned), 100 only inside a class (class-only). The paraphrase step has a unit for 3 (admitted 2, rejected 1) of the learned ones and for 0 of the class-only ones.

The learned ones with a unit (at most 30): the pairs tied in the most seeds first, then the two features that share the most families, then by the two atoms as the records spell them:

| id | the two atoms | the frame | support: x · y · both · together · across | where | seeds | units |
|---|---|---|---|---|---|---|
| autoencoder-alternation-S000257 | `PartOf($x1,$x2)` ⇄ `Possession($x1,$x2)` | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & Coref($x4,$x1) & Member($x1,$c1) & _($x3,$x4)` | 3 · 4 · 3 · 1 · 2 | pair 3729 · 5194, cosine 0.965 (+43) | 5 | paraphrase paraphrase-E003233 (admitted); role-filler — |
| autoencoder-alternation-S000238 | `Down($e1,$x1)` ⇄ `Up($e1,$x1)` | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x1) & _($e1,$x2)` | 4 · 3 · 3 · 0 · 3 | pair 3783 · 5093, cosine 0.947 | 3 | paraphrase paraphrase-E002799 (rejected); role-filler — |
| autoencoder-alternation-S000258 | `Patient($e1,$x1)` ⇄ `Theme($e1,$x1)` | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x1) & Agent($e2,$x1) & _($e1,$x2)` | 19 · 3 · 3 · 1 · 2 | pair 645 · 5344, cosine 0.862 (+2) | 1 | paraphrase paraphrase-E003237 (admitted); role-filler — |

The other learned ones, at most 15: the pairs tied in the most seeds first, then the two features that share the most families, then by the two atoms as the records spell them.

| id | the two atoms | the frame | support: x · y · both · together · across | where | seeds | units |
|---|---|---|---|---|---|---|
| autoencoder-alternation-S000231 | `Agent($e1,$x1)` ⇄ `Goal($e1,$x1)` | `Theme($e1,$c1) & _($e1,$x1)` | 18 · 13 · 13 · 13 · 0 | pair 678 · 990, cosine 0.968 (+5) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000050 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` ⇄ `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `rule consequent:$r1 ▸ Location($e1,$x1) [denied] & rule consequent:$r1 ▸ Member($e1,$c1) [denied] & rule consequent:$r1 ▸ Member($e2,$c2) [denied] & rule consequent:$r1 ▸ _($e2,$x2) [denied] & Member($x1,$c3)` | 8 · 7 · 7 · 7 · 0 | pair 1744 · 2050, cosine 0.955 (+6); class 5200 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000047 | `rule consequent:$r1 ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1 ▸ Patient($e1,$x1)` | `rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r2 ▸ Member($e2,$c1) & rule consequent:$r1 ▸ _($e1,$x1) & rule premise:$r2 ▸ PartOf($x2,$x1)` | 6 · 7 · 6 · 6 · 0 | pair 1941 · 2298, cosine 0.991 (+3); class 2298 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000244 | `GroupOf($x1,$c1)` ⇄ `Member($x1,$c1)` | `rule consequent:$r1 ▸ Holds($e1,§1) & rule premise:$r1 ▸ PartOf($i1,$x1) & _($x1,$c1)` | 7 · 6 · 6 · 6 · 0 | pair 1972 · 2349, cosine 0.976 (+11); class 3223 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000044 | `rule consequent:$r1 ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1 ▸ Experiencer($e1,$x1)` | `rule consequent:$r1 ▸ _($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Experiencer($e3,$x2)` | 5 · 6 · 5 · 5 · 0 | pair 2391 · 2920, cosine 0.988 (+5); class 2920 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000045 | `rule consequent:$r1 ▸ Agent($e1,$x1)` ⇄ `rule consequent:$r1 ▸ Goal($e1,$x1)` | `rule consequent:$r1 ▸ Theme($e1,$e2) & rule consequent:$r1 ▸ _($e1,$x1) & Member($x1,$c1)` | 9 · 5 · 5 · 5 · 0 | pair 1479 · 3068, cosine 0.916 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000065 | `rule consequent:$r1 ▸ Location($e1,$x1) [denied]` ⇄ `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `rule consequent:$r1 ▸ Member($x1,$c1) [denied] & rule consequent:$r1 ▸ Member($x2,$c2) [denied] & rule consequent:$r1 ▸ _($e1,$x1) [denied] & rule premise:$r1 ▸ Member($x3,$c3) [denied]` | 5 · 8 · 5 · 5 · 0 | pair 1751 · 3040, cosine 0.938 (+9) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000230 | `Agent($e1,$x1)` ⇄ `Experiencer($e1,$x1)` | `rule consequent:$r1 ▸ Experiencer($e1,$x1) & rule consequent:$r2 ▸ Member($e2,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2) & rule premise:$r2 ▸ PartOf($x3,$x2) & _($e3,$x2)` | 5 · 6 · 5 · 5 · 0 | pair 2363 · 2920, cosine 0.974 (+5); class 2920 (+4) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000243 | `Goal($e1,$x1)` ⇄ `Theme($e1,$x1)` | `rule consequent:$r1 ▸ Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,$c1) & _($e2,$x2)` | 5 · 9 · 5 · 5 · 0 | pair 1479 · 3068, cosine 0.916 (+3) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000179 | `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1)` ⇄ `Theme:$e1/Theme:$e2 ▸ Patient($e3,$x1)` | `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1/Theme:$e2 ▸ _($e4,$x1)` | 5 · 4 · 4 · 4 · 0 | pair 2859 · 3588, cosine 0.952 (+11) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000234 | `Agent($e1,$x1)` ⇄ `Recipient($e1,$x1)` | `Theme:$e1/Directive ▸ Member($e2,$c1) & _($e1,$x1)` | 5 · 4 · 4 · 4 · 0 | pair 2676 · 3319, cosine 0.998 (+9); class 4761 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000068 | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` ⇄ `rule consequent:$r1 ▸ Theme($e1,$c1) [denied]` | `rule consequent:$r1 ▸ Goal($e1,$x1) [denied] & rule consequent:$r1 ▸ _($e1,$c1) [denied] & rule premise:$r1 ▸ Member($x2,$c2) [denied] & Member($x1,$c3)` | 4 · 3 · 3 · 3 · 0 | pair 3859 · 5210, cosine 0.962 (+4) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000069 | `rule consequent:$r1 ▸ Member($t1,$c1)` ⇄ `rule consequent:$r1 ▸ Month($t1,$c1)` | `rule consequent:$r1 ▸ Patient($e1,$x1) & rule consequent:$r1 ▸ _($t1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2)` | 4 · 3 · 3 · 3 · 0 | pair 3563 · 4857, cosine 0.977 (+1) | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000070 | `rule consequent:$r1 ▸ Member($t1,$c1)` ⇄ `rule consequent:$r1 ▸ Weekday($t1,$c1)` | `rule consequent:$r1 ▸ _($t1,$c1) & rule premise:$r1 ▸ PartOf($e1,$x1)` | 4 · 3 · 3 · 3 · 0 | pair 3335 · 4312, cosine 0.934; class 4312 | 5 | paraphrase —; role-filler — |
| autoencoder-alternation-S000184 | `Theme:$e1/To:$e2 ▸ Agent($e3,$x1)` ⇄ `Theme:$e1/To:$e2 ▸ Patient($e3,$x1)` | `Theme:$e1/To:$e2 ▸ _($e3,$x1) & Experiencer($e1,$x2)` | 5 · 4 · 3 · 3 · 0 | pair 2816 · 3526, cosine 0.982 (+2) | 5 | paraphrase —; role-filler — |

The class-only ones with a unit (at most 15): those in the classes with the most families first, then by the two atoms as the records spell them:

(none)

## What only the autoencoder proposes

- **lexicalized**: By the model: 1 of the 4 learned groups read as a frame has no unit of the paraphrase step for any of its pairs of words; 501 class-word alternations of one pair of words shown by a TIED pair were never proposed there; 56 relation alternations shown by a TIED pair have no unit of the paraphrase or the role-filler step. Of these 501 alternations never proposed there, by the two features shown: in common families and never in one sentence 211 · in one sentence 125 · sharing no family 165. By construction, not by the model: 0 of the 1 group by construction read as a frame have no unit; 287 class-word alternations of one pair of words and 58 relation alternations that only a class shows have none. Of the 287 class-word alternations never proposed there that only a class shows: never in one sentence 135 · in one sentence 152.
- **shape**: This view has no class word: no frame and no class-word alternation. 70 relation alternations shown by a TIED pair have no unit of the paraphrase step; 100 that only a class shows have none.

These are UNTESTED: no test was built for them in this step. A tie is no evidence that one feature can stand for the other; they stay candidates until a test takes them up.

## Sensitivity

**lexicalized**

| model | classes entering | tied | groups | kept | Jaccard |
|---|---|---|---|---|---|
| s0 (the reference) | 4,369 | 13,025 | 1,144 | — | — |
| plain | 4,190 | 12,719 | 1,060 | 0.5743 | 0.4095 |
| once | 2,781 | 9,982 | 721 | 0.3485 | 0.2458 |
| h64 | 4,320 | 8,301 | 1,127 | 0.4174 | 0.3421 |
| h128 | 4,506 | 4,430 | 1,154 | 0.2317 | 0.2090 |
| x2 | 4,366 | 12,713 | 1,130 | 0.9219 | 0.8746 |

| seed | tied | kept | Jaccard |
|---|---|---|---|
| s1 | 15,810 | 0.5718 | 0.3482 |
| s2 | 12,233 | 0.5571 | 0.4031 |
| s3 | 11,807 | 0.5589 | 0.4148 |
| s4 | 12,405 | 0.5599 | 0.4021 |

The pairs of s0 that would be TIED at each cosine under each floor:

| floor | 0.8 | 0.85 | 0.9 | 0.95 |
|---|---|---|---|---|
| none | 36,606 | 20,969 | 10,355 | 3,746 |
| median | 15,301 | 8,804 | 4,380 | 1,665 |
| init **(the run's)** | 23,426 | 13,025 | 6,267 | 2,336 |

Classes by the number of seed models they enter: 0: 645 · 1: 213 · 2: 115 · 3: 122 · 4: 168 · 5: 4,090

| of the pair's two classes, enter s0 | pairs at the run's cosine in s0 | of them at that cosine in every seed, whether or not the classes enter there |
|---|---|---|
| both | 13,025 | 4,385 |
| one | 1,969 | 72 |
| neither | 5,975 | 183 |

The run's floor keeps the first row.

Learned groups of s0 at each cosine (floor `init`):

| 0.8 | 0.85 | 0.9 | 0.95 |
|---|---|---|---|
| 1,133 | 1,144 | 1,040 | 825 |

Grouping by single ties instead (a class joins a group when it is tied to one of its classes) gives 363 groups over 3,634 classes, the largest of 2,266 classes.

**shape**

| model | classes entering | tied | groups | kept | Jaccard |
|---|---|---|---|---|---|
| s0 (the reference) | 5,774 | 15,899 | 1,523 | — | — |
| plain | 5,754 | 19,477 | 1,536 | 0.5738 | 0.3475 |
| once | 3,887 | 25,649 | 952 | 0.6153 | 0.3080 |
| h64 | 5,909 | 8,727 | 1,473 | 0.4115 | 0.3618 |
| h128 | 5,923 | 4,948 | 1,529 | 0.2645 | 0.2527 |
| x2 | 5,713 | 18,873 | 1,477 | 0.7407 | 0.5121 |

| seed | tied | kept | Jaccard |
|---|---|---|---|
| s1 | 16,933 | 0.5537 | 0.3663 |
| s2 | 15,271 | 0.5417 | 0.3818 |
| s3 | 15,350 | 0.5520 | 0.3905 |
| s4 | 14,428 | 0.5023 | 0.3575 |

The pairs of s0 that would be TIED at each cosine under each floor:

| floor | 0.8 | 0.85 | 0.9 | 0.95 |
|---|---|---|---|---|
| none | 29,667 | 16,159 | 7,762 | 2,798 |
| median | 20,740 | 11,864 | 5,910 | 2,181 |
| init **(the run's)** | 29,181 | 15,899 | 7,666 | 2,765 |

Classes by the number of seed models they enter: 0: 64 · 1: 57 · 2: 49 · 3: 48 · 4: 66 · 5: 5,679

| of the pair's two classes, enter s0 | pairs at the run's cosine in s0 | of them at that cosine in every seed, whether or not the classes enter there |
|---|---|---|
| both | 15,899 | 4,976 |
| one | 48 | 0 |
| neither | 212 | 6 |

The run's floor keeps the first row.

Learned groups of s0 at each cosine (floor `init`):

| 0.8 | 0.85 | 0.9 | 0.95 |
|---|---|---|---|
| 1,524 | 1,523 | 1,389 | 1,053 |

Grouping by single ties instead (a class joins a group when it is tied to one of its classes) gives 662 groups over 4,713 classes, the largest of 2,160 classes.

## Datasets

**lexicalized**

| dataset | rows | features | classes | R², mining | classes entering | TIED pairs: passes · fails · absent |
|---|---|---|---|---|---|---|
| mrpc | 477 | 11,783 | 2,721 | 0.3984 | 2,202 | 2,917 · 3,744 · 6,364 |
| sick | 283 | 12,549 | 2,674 | 0.4601 | 2,610 | 3,362 · 4,237 · 5,426 |

**shape**

| dataset | rows | features | classes | R², mining | classes entering | TIED pairs: passes · fails · absent |
|---|---|---|---|---|---|---|
| mrpc | 477 | 41,197 | 3,969 | 0.3533 | 3,900 | 4,932 · 7,702 · 3,265 |
| sick | 283 | 27,397 | 2,266 | 0.4312 | 2,259 | 4,584 · 3,014 · 8,301 |

## Decisions made in this step

- A CELL says that a feature is present in a family: a family counts once. Alternative: how many of the family's sentences hold the feature, which lets a family of many sentences weigh more.
- FEATURES WITH THE SAME FAMILIES ARE ONE CLASS with one column that counts for all of them: this is the model over every feature in which features with the same families start with the same weights, trained on a few thousand columns instead of tens of thousands. Alternative: a column a feature, each with its own random start, as in batch 1. The twin `once` counts a class once, however many features it stands for.
- THE MODEL is batch 1's: one hidden layer, the decoder tied to the encoder, a sparsity term with a plain twin, the whole matrix in every pass. The number of passes is that script's default. The error may still fall after it and the ties keep moving: the page gives the error pass by pass, and the twin with twice the passes measures both.
- A TIE is a cosine between the weight vectors of two classes that reaches the threshold, both classes ENTERING the model: a norm that reaches the floor. The default floor is batch 1's: the norm a column starts with on average, so a class enters when the training has left its weights at least that large. The sensitivity section counts the classes by the seeds they enter, and the pairs the floor leaves out with how many of them every seed finds again. On the grid: no floor, the median norm, other cosines.
- A GROUP is a set of classes in which every pair is tied, found by complete linkage as in batch 1, so a class is in one group at most and the groups hold only part of the ties: the page counts the ties inside a group, and every recorded pair is in the tie records. Alternatives: linking through single ties, which chains classes that are not tied to each other into one large group (its size is in the sensitivity section); every largest set of classes tied to each other, which lets groups overlap.
- SEED 0 IS THE REFERENCE: its ties and groups are the ones recorded, and the other seeds say in how many trainings each is found again. Keeping only what every seed finds would be a filter; it is a label.
- A GROUP READS AS A PATTERN when one of its features holds all the others as parts, and AS A FRAME when its largest features have one shape and differ in class words: the frame is their generalization by the generalizer of §5.1 and the words that differ are its slots. Anything else has no reading and stays a note. Alternative for a group of several kinds of features: the part they share, not built, since the generalizer does not relate patterns of different shapes.
- ALTERNATIONS are also read pair by pair, inside a class and across every recorded pair of classes: a group of several kinds of features has no reading while two of its features may still differ in one word. What a tied pair shows is the model's; what only a class shows is there by construction — the two features have the same families — and is counted and listed apart. A row shows an alternation at one place — the tied pair with the largest cosine, or the class — with the two smallest features that show it there, and `where` counts the other places. Alternative: the two smallest features anywhere, which may sit in another pair of classes than the one the row names. A pair that differs in one relation name is a note with what the other steps say of it beside it: the generalizer does not anti-unify two relation names.
- THE TESTS ARE LOOKED UP, NOT RUN: a group that reads as a pattern takes the result of the mutual-information step's residual probe for that pattern, an alternation of two class words takes the paraphrase step's result for the two words, and what neither step proposed is listed as untested. The step writes no rule and asks the engine nothing. Alternative: contrast tests built for what only this step proposes.
- A tie's labels are read off the two classes' names, the largest feature of each.
- EACH DATASET GETS A MODEL OF ITS OWN, and a tie carries whether it holds there: a model of the datasets together can tie two features for no other reason than that both are typical of one dataset.
- The fit on the held-out share is measured against predicting each feature's rate on the mining share.

## Limits

- A tie says that the model rebuilds two features through the same hidden units. Two tied classes may share many of their families, only one or two, or none: a tie also joins classes that never stand in one family, when the families of the one look like those of the other to the model, and a class in one or two families is tied on those few rows alone. It does not say that one can stand for the other: opposites tie as synonyms do.
- The ties depend on the seed and keep moving with more passes; the page gives both measures.
- The rows are families: two features that alternate between a family's sentences and stand in exactly the same families fall into one class, tied by construction and not by the model. The page counts and lists what only a class shows apart from what a tied pair shows.
- A class in one or two families gives the model little to learn from.
- A tie's labels are read off the two names; `one instance` reads a pattern's first embedding in a sentence, as the mutual-information step does.
- A relation alternation is found by masking one relation name: an alternation of a role that other atoms name in their scope is missed.
- A look-up finds what another step proposed on this run. A pair that was never proposed there is untested, not refuted.
- No rule is written, loaded or tested by this step.
- A run is identical when repeated on one machine with the same number of threads. Another number of threads, or another machine's arithmetic, may round a sum differently: that can move a tie that sits at the threshold and, over thousands of passes, lead a training to other weights, as another seed does.
- The structural encoder of the next-steps document is not built.

## Reading the tables

- *feature*, *pattern*, *frame*: `$e` is an event, `$x` a thing, `$t` a time, `$c` a class, `$r` a rule of the sentence; `Theme:$e1 ▸ …` marks an atom inside the clause that is the theme of `$e1`, `Not ▸ …` one under a negation, `rule premise:$r1 ▸ …` and `rule consequent:$r1 ▸ …` the two sides of a rule; `[graded]` and `[denied]` give the band of the statement's strength (no tag: asserted); `_(…)` is a relation name masked.
- *class*: the features with the same mining families, numbered by more families first; *a*, *b*: the two classes of a pair, shown by their names (the member with the most atoms, then the fewest variables, then the smallest string).
- *features*, *classes*, *rows*: the matrix of a model; *hidden*, *passes*: its hidden units and its passes.
- *reconstruction error*: the squared error of the rebuilt matrix a row, each class counted for its features; *R², mining*: one minus that error over the error of predicting each class's mean; *R², held out*: the same on the held-out families, against predicting each feature's rate on the mining share.
- *mean activation*: the hidden units' mean output; *hidden units active a family*: those above 0.5, on average.
- *classes entering*: the classes whose weights have a norm that reaches the model's floor. The floors: `init`, the norm a column starts with, in expectation; `median`, the median norm of the model's classes; `none`, no floor (every class enters).
- *cosine*: between the two classes' encoder weights in s0; *seeds*: the seed models in which the pair is tied (for a group, the seed models in which all of its pairs are tied; for a learned alternation, those in which its pair is tied).
- *pairs tied*: the pairs whose cosine reaches the value, both classes entering; *nested*: the families of one class are among the other's; *overlapping*: some in common; *exclusive*: none in common; *in every seed*: tied in each seed model.
- *relation*: nested, overlapping or exclusive, as above.
- *The TIED pairs by the families both classes stand in*: how many TIED pairs share no family, one, two, three or four, and so on — the families of both classes, as *both* below.
- *families: a · b · both*: the mining families of each class and those of both; *together*: the families where one sentence holds both names; *across*: the families of both where no sentence does; *one instance*: the together families with a sentence in which one template instance emitted an atom of each name.
- *within each dataset*: the cosine of the two names' classes in the dataset's own model, *one class* when the two are one class there, *absent* when a name has no family in the dataset; passes or fails at the run's cosine.
- *Sharing at least … families*, *Sharing no family*: the TIED pairs with no feature of the one class a part of a feature of the other, by the families both classes stand in: at least as many as the miner asks of a pattern, or none.
- *groups*, *learned*, *by construction*: as above; *classes covered*: the classes in a group; *sizes*: groups by their number of classes; *families* in the group tables: the union of the families of the group's classes.
- *learned, in every seed*: the learned groups whose pairs are all tied in each seed model; *by construction, in every seed*: the groups by construction whose class enters each seed model.
- *their statuses*: the statuses that the look-ups give the groups read as a pattern (the mutual-information step's record of the pattern) and as a frame (the paraphrase step's units of their pairs of words): a pattern with no record there, or a frame whose units are missing or disagree, is a candidate; *not run*: the step was not run on this run.
- *the pattern*: the top of a group read as a pattern; *the mutual-information record*: that step's record of the pattern, its *status* and the statuses of its residual probe's two readings, *plain · echo-free*.
- *admitted*, *rejected*, *candidate*, *note*, *split*: the status another step gave its unit or its record — the paraphrase step and the role-filler step for a unit, the mutual-information step for a pattern's record (their pages explain them); *untested* (a pattern's status): the mutual-information step has no record of the pattern; *never proposed*, and — in a unit column: that step has no unit for it; — in another column: none; *not run*: the step was not run on this run. Under *plain · echo-free*: the statuses of the mutual-information step's residual probe (its page explains them).
- *the frame*: the generalization of a group's tops, or of an alternation's two features; *slots*: the class words that differ, one top after another; *the look-up*: each pair of words with the paraphrase step's status and unit.
- *the first three tops*: the group's largest features that are a part of no other feature of the group.
- *learned*, *class-only* (an alternation): shown by a TIED pair; or tied only inside a class that enters s0 — its two features have the same families, so it is there by construction.
- *where* (a learned alternation): its pair — of the recorded pairs of classes that show it, a TIED one first, then the larger cosine in s0, then the smaller pair — with that pair's cosine, (+ how many more recorded pairs show it), and a class that shows it too, (+ how many more classes show it); *seeds*: the seed models in which that pair is tied.
- *the class* (a class-only alternation): the class the row shows it in — the first of the classes that show it, in class order, that enters s0 — with its families, (+ how many more classes show it).
- *x*, *y*: the two features a row shows; x holds the first of the row's two words (or atoms), y the other.
- *the two words*: a class-word alternation's pair of words, x's word first — the first in character order (a hyphen, digits and "_" before lowercase letters); *families of x · y · both*, *together · across*: of the two features the row shows, which are features of the pair of classes (or of the class) it names; *the unit*: the paraphrase step's unit of the two words and its status.
- *Examples*: for the first five rows of the table above, two sentences of one family where both features stand but never in one sentence, the one holding x and the other y; else, when every family of both has a sentence that holds both, one such sentence; *(no example)* when they share no family. The family is picked by a fixed hash of its name.
- *the two atoms*: a relation alternation's atoms; *as the records spell them*: a record writes an atom as `scope|Relation(arguments)|band` — the scope first, a rule's side as `Implication:consequent:$r1`, and nothing before the first `|` outside any scope — and `|` comes after every letter in character order, so the atoms inside a scope stand before those outside any; *support*: of the two features the row shows, at the pair of classes (or the class) it names; *units*: the paraphrase step's relation unit and the role-filler step's units, with their statuses; a role-filler unit also names the class word it is for — the look-up reads the class words of every feature pair that shows the alternation, so that word need not stand in the frame shown.
- *never proposed there, by the two features shown*: of the class-word alternations of one pair of words that the paraphrase step never proposed, those whose two features stand in common families and never in one sentence, those that stand in one sentence of some family, and those that share no family.
- *kept*: the share of s0's tied pairs that a model ties too; *Jaccard*: the pairs tied in both over those tied in either; *groups* in the twins' table: learned groups.
- *Classes by the number of seed models they enter*: how many classes enter no seed model, one, and so on; *of the pair's two classes, enter s0*: both, one or neither; *pairs at the run's cosine in s0*: the pairs whose cosine in s0 reaches the run's cosine, whether their classes enter or not; *of them at that cosine in every seed*: those whose cosine reaches it in every seed model, entering not asked.
- *passes · fails · absent*: the TIED pairs that pass in the dataset's model, that do not, and those with a name absent from the dataset.

