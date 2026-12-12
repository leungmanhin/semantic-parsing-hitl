# Suite report

prompt `templates/generated/PROMPT_CATALOG.txt` (body sha256 13b4eb8fb8511f32) · manifest 1033676590bd · type check: ran

## Catalog checks

2006 examples checked; findings: 0

Sentences two templates claim with the same expected atoms (composition, fine):
- "Ottoline bought the quilt for forty euros." — acquisition, measure
- "Lamine danced with Yusra." — activity, adjunct
- "The mill remained closed." — aspectual, copular
- "Teodor seems tired." — copular, evidential
- "Yusra deeply distrusts Lamine." — extent, psych
- "Teodor ran across the field." — motion, oblique

## acquisition — held_out

13 cases, 39 records (ok 39; stale prompt 39; stale manifest 6, unstamped 33) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 4 | 12 | 12 | 12 | 12 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/12
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (13 cases, 39 pairs), unanimous 13/13
- type check: 39/39 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 129/129 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 39 calls · in 2,570,520 · cached 2,490,387 (97% of the input) · out 6,431 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Ottoline owns the quilt." (target `possession`): r1 target_fired [named-entity×1, possession×1, witness×1] · r2 target_fired [named-entity×1, possession×1, witness×1] · r3 target_fired [named-entity×1, possession×1, witness×1]
- "Teodor won the race." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "Yusra got tired." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1] · r2 target_fired [change-of-state×1, named-entity×1] · r3 target_fired [change-of-state×1, named-entity×1]
- "Lamine sold the spindle to Teodor." (target `transfer`): r1 target_fired [named-entity×2, transfer×1, witness×1] · r2 target_fired [named-entity×2, transfer×1, witness×1] · r3 target_fired [named-entity×2, transfer×1, witness×1]

Mismatches: none

## act — held_out

9 cases, 27 records (ok 27; stale prompt 27; stale manifest 27, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 21 | 21 | 21 | 21 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 1 | 3 | 0 (false fires) | – | 3 |

- selection: fire cases fired 24/24 · abstain cases false fires 0/3
- fill: exact 24/24 among fires
- stability: pairwise agreement 1.0 (9 cases, 27 pairs), unanimous 9/9
- type check: 27/27 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 129/129 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 27 calls · in 3,858,048 · cached 3,775,850 (98% of the input) · out 6,427 · thinking 14,410 (calls with thought tokens: 27)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Fishing is prohibited in the marsh." (target `norm`): r1 target_fired [activity×1, location×1, norm×1, witness×1] · r2 target_fired [activity×1, location×1, norm×1, witness×1] · r3 target_fired [activity×1, location×1, norm×1, witness×1]

Mismatches: none

## activity — held_out

50 cases, 150 records (ok 150; stale prompt 150; stale manifest 96, unstamped 54) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 36 | 108 | 108 | 108 | 108 |
| contrast | 3 | 9 | 9 | 9 | 9 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 135/135 · abstain cases false fires 0/15
- fill: exact 135/135 among fires
- stability: pairwise agreement 1.0 (50 cases, 150 pairs), unanimous 50/50
- type check: 150/150 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): content-unaccounted 5
  - r2 "Teodor washed the quilt, as well as the rug.": content-unaccounted: 'as', 'well', 'as': outside every span, neither parsed nor reported
  - r3 "Teodor washed the quilt, as well as the rug.": content-unaccounted: 'as', 'well', 'as': outside every span, neither parsed nor reported
  - r1 "Yusra cleaned the shed in addition to the barn.": content-unaccounted: 'addition': outside every span, neither parsed nor reported
  - r2 "Yusra cleaned the shed in addition to the barn.": content-unaccounted: 'addition': outside every span, neither parsed nor reported
  - r3 "Yusra cleaned the shed in addition to the barn.": content-unaccounted: 'addition': outside every span, neither parsed nor reported
- spans: 456/456 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 150 calls · in 15,224,190 · cached 14,387,607 (95% of the input) · out 24,209 · thinking 19,250 (calls with thought tokens: 39)
- issues reported by the parser: 3
  - P00 · acquisition · r1 "Corvin took a stroll.": The Lemmas and symbols section and the acquisition boundary instruct to parse a light verb with an event noun as one surface symbol using the activity template, whereas a negative example under acquisition instructs to report 'took a walk' as unmapped G00.
  - P00 · Lemmas and symbols · r2 "Corvin took a stroll.": The general instructions say a light verb with an event noun is parsed with the activity template as a single symbol, whereas the acquisition template example says to report 'took a walk' as unmapped (G00).
  - P00 · Lemmas and symbols / acquisition · r3 "Corvin took a stroll.": 'Lemmas and symbols' states a light verb with an event noun is one surface symbol using the activity template, whereas 'acquisition' and 'motion' state to report light-verb constructions as unmapped (G00).

Abstain cases (what the parser did, per run):
- "Teodor arrived." (target `motion`): r1 target_fired [motion×1, named-entity×1] · r2 target_fired [motion×1, named-entity×1] · r3 target_fired [motion×1, named-entity×1]
- "The gate was widened, saving time." (gap G00): r1 gap_reported [change-of-state×1, witness×1; unmapped G00] · r2 gap_reported [change-of-state×1, witness×1; unmapped G00] · r3 gap_reported [change-of-state×1, witness×1; unmapped G00]
- "Yusra had a rest." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "The ladder broke." (target `change-of-state`): r1 target_fired [change-of-state×1, witness×1] · r2 target_fired [change-of-state×1, witness×1] · r3 target_fired [change-of-state×1, witness×1]
- "Teodor built a shed." (target `creation`): r1 target_fired [creation×1, named-entity×1, witness×1] · r2 target_fired [creation×1, named-entity×1, witness×1] · r3 target_fired [creation×1, named-entity×1, witness×1]

Mismatches: none

## adjective-complement — held_out

43 cases, 129 records (ok 129; stale prompt 129; stale manifest 21, unstamped 108) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 24 | 72 | 72 | 72 | 72 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 5 | 15 | 15 | 15 | 15 |
| abstain | 13 | 39 | 0 (false fires) | – | 39 |

- selection: fire cases fired 90/90 · abstain cases false fires 0/39
- fill: exact 90/90 among fires
- stability: pairwise agreement 1.0 (43 cases, 129 pairs), unanimous 43/43
- type check: 129/129 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 381/381 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 129 calls · in 12,399,774 · cached 11,953,635 (96% of the input) · out 20,329 · thinking 9,979 (calls with thought tokens: 21)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra is married to Lamine." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "The delay was due to the rain." (target `oblique`): r1 target_fired [oblique×1, witness×2] · r2 target_fired [oblique×1, witness×2] · r3 target_fired [oblique×1, witness×2]
- "The house is surrounded by a wall." (target `stative-relation`): r1 target_fired [stative-relation×1, witness×2] · r2 target_fired [stative-relation×1, witness×2] · r3 target_fired [stative-relation×1, witness×2]
- "Yusra is tired." (target `copular`): r1 target_fired [copular×1, named-entity×1] · r2 target_fired [copular×1, named-entity×1] · r3 target_fired [copular×1, named-entity×1]
- "Lamine is in trouble." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "Yusra is likely to win." (target `hedge`): r1 target_fired [activity×1, hedge×1, named-entity×1] · r2 target_fired [activity×1, hedge×1, named-entity×1] · r3 target_fired [activity×1, hedge×1, named-entity×1]
- "Lamine was happy in Calderwick." (target `location`): r1 target_fired [copular×1, location×1, named-entity×2] · r2 target_fired [copular×1, location×1, named-entity×2] · r3 target_fired [copular×1, location×1, named-entity×2]
- "Ottoline is ready to leave." (target `attitude`): r1 target_fired [attitude×1, motion×1, named-entity×1] · r2 target_fired [attitude×1, motion×1, named-entity×1] · r3 target_fired [attitude×1, motion×1, named-entity×1]
- "Teodor is extremely tired." (target `degree`): r1 target_fired [degree×1, named-entity×1] · r2 target_fired [degree×1, named-entity×1] · r3 target_fired [degree×1, named-entity×1]
- "Lamine is sure that Yusra left." (target `attitude`): r1 target_fired [attitude×1, motion×1, named-entity×2] · r2 target_fired [attitude×1, motion×1, named-entity×2] · r3 target_fired [attitude×1, motion×1, named-entity×2]
- "Lamine is able to swim." (target `modal`): r1 target_fired [activity×1, modal×1, named-entity×1] · r2 target_fired [activity×1, modal×1, named-entity×1] · r3 target_fired [activity×1, modal×1, named-entity×1]
- "Teodor is supposed to wait." (target `norm`): r1 target_fired [activity×1, named-entity×1, norm×1] · r2 target_fired [activity×1, named-entity×1, norm×1] · r3 target_fired [activity×1, named-entity×1, norm×1]
- "Yusra fears the ferret." (target `psych`): r1 target_fired [named-entity×1, psych×1, witness×1] · r2 target_fired [named-entity×1, psych×1, witness×1] · r3 target_fired [named-entity×1, psych×1, witness×1]

Mismatches: none

## adjunct — held_out

12 cases, 36 records (ok 36; stale prompt 36; stale manifest 3, unstamped 33) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 6 | 18 | 18 | 18 | 18 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/9
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 153/153 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 2,234,328 · cached 1,925,193 (86% of the input) · out 7,191 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Ottoline bought the quilt for forty euros." (target `acquisition`): r1 target_fired [acquisition×1, named-entity×1, witness×1; unmapped G00] · r2 target_fired [acquisition×1, named-entity×1, witness×1; unmapped G00] · r3 target_fired [acquisition×1, named-entity×1, witness×1; unmapped G00]
- "Lamine worked for six hours." (target `measure`): r1 target_fired [activity×1, measure×1, named-entity×1] · r2 target_fired [activity×1, measure×1, named-entity×1] · r3 target_fired [activity×1, measure×1, named-entity×1]
- "The quilt was washed by Yusra." (target `activity`): r1 target_fired [activity×1, named-entity×1, witness×1] · r2 target_fired [activity×1, named-entity×1, witness×1] · r3 target_fired [activity×1, named-entity×1, witness×1]

Mismatches: none

## alternative — held_out

13 cases, 27 records (ok 27; stale prompt 27; stale manifest 27, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 14 | 14 | 14 | 14 |
| scoped | 3 | 6 | 6 | 6 | 6 |
| abstain | 3 | 7 | 0 (false fires) | – | 7 |

- selection: fire cases fired 20/20 · abstain cases false fires 0/7
- fill: exact 20/20 among fires
- stability: pairwise agreement 1.0 (13 cases, 15 pairs), unanimous 13/13
- type check: 27/27 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): content-unaccounted 3
  - r1 "Yusra washed fabrics such as linen or wool.": content-unaccounted: 'such', 'as': outside every span, neither parsed nor reported
  - r2 "Yusra washed fabrics such as linen or wool.": content-unaccounted: 'such', 'as': outside every span, neither parsed nor reported
  - r3 "Yusra washed fabrics such as linen or wool.": content-unaccounted: 'such', 'as': outside every span, neither parsed nor reported
- spans: 164/164 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 27 calls · in 3,685,530 · cached 3,599,595 (98% of the input) · out 7,376 · thinking 12,312 (calls with thought tokens: 27)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Did Teodor or Yusra feed the ferret?" (target `question`): r1 target_fired [activity×2, named-entity×2, question×1, witness×1] · r2 target_fired [activity×2, named-entity×2, question×1, witness×1]
- "The rent increased by nine crowns, or a fifth." (gap G00): r1 gap_reported [change-of-state×1, measure×1, witness×1; unmapped G00] · r2 gap_reported [change-of-state×1, measure×1, witness×1; unmapped G00]
- "Yusra washed fabrics such as linen or wool." (target `class-statement`): r1 target_fired [activity×1, class-statement×2, named-entity×1] · r2 target_fired [activity×1, class-statement×2, named-entity×1] · r3 target_fired [activity×1, class-statement×2, named-entity×1]

Mismatches: none

## aspectual — held_out

30 cases, 90 records (ok 90; stale prompt 90; stale manifest 57, unstamped 33) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 17 | 51 | 51 | 51 | 51 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 7 | 21 | 0 (false fires) | – | 21 |

- selection: fire cases fired 69/69 · abstain cases false fires 0/21
- fill: exact 69/69 among fires
- stability: pairwise agreement 1.0 (30 cases, 90 pairs), unanimous 30/30
- type check: 90/90 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 351/351 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 90 calls · in 9,798,171 · cached 9,432,627 (96% of the input) · out 17,518 · thinking 22,183 (calls with thought tokens: 45)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The news left Ottoline speechless." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1, witness×1] · r2 target_fired [change-of-state×1, named-entity×1, witness×1] · r3 target_fired [change-of-state×1, named-entity×1, witness×1]
- "Yusra no longer works." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "The audit began." (target `change-of-state`): r1 target_fired [change-of-state×1, witness×1] · r2 target_fired [change-of-state×1, witness×1] · r3 target_fired [change-of-state×1, witness×1]
- "Lamine made the wax soft." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1, witness×1] · r2 target_fired [change-of-state×1, named-entity×1, witness×1] · r3 target_fired [change-of-state×1, named-entity×1, witness×1]
- "Lamine kept Teodor from leaving." (target `causative`): r1 target_fired [causative×1, motion×1, named-entity×2] · r2 target_fired [causative×1, motion×1, named-entity×2] · r3 target_fired [causative×1, motion×1, named-entity×2]
- "Teodor began to like the quilt less." (gap G01): r1 gap_reported [named-entity×1; unmapped G01] · r2 gap_reported [named-entity×1; unmapped G01] · r3 gap_reported [named-entity×1; unmapped G01]
- "Teodor might keep the envelope." (target `possession`): r1 target_fired [modal×1, named-entity×1, possession×1, witness×1] · r2 target_fired [modal×1, named-entity×1, possession×1, witness×1] · r3 target_fired [modal×1, named-entity×1, possession×1, witness×1]

Mismatches: none

## attitude — held_out

66 cases, 198 records (ok 198; stale prompt 198; stale manifest 147, unstamped 51) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 51 | 153 | 153 | 150 | 150 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 9 | 27 | 27 | 27 | 27 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 189/189 · abstain cases false fires 0/9
- fill: exact 186/189 among fires
- stability: pairwise agreement 1.0 (66 cases, 198 pairs), unanimous 66/66
- type check: 198/198 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 921/921 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 198 calls · in 22,546,164 · cached 21,612,450 (96% of the input) · out 46,222 · thinking 48,434 (calls with thought tokens: 78)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine never said that Ottoline no longer bakes loaves." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "Yusra knows Lamine." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "Yusra told Teodor that Ottoline sent the quilt." (target `communication`): r1 target_fired [communication×1, named-entity×3, transfer×1, witness×1] · r2 target_fired [communication×1, named-entity×3, transfer×1, witness×1] · r3 target_fired [communication×1, named-entity×3, transfer×1, witness×1]

Mismatches:
- positive · "Lamine said that, luckily, Yusra sold the quilt." · r1: atoms differ; unmapped spans in a covered sentence · only expected: `Theme/And/(Evaluation _ luckily)`, `Theme/And/Evaluation/And/(Agent sk_sell_* sk_yusra_*)`, `Theme/And/Evaluation/And/(Member sk_sell_* sell)`, `Theme/And/Evaluation/And/(Past sk_sell_*)`, `Theme/And/Evaluation/And/(Theme sk_sell_* sk_quilt_*)` · kinds: core-link, particle, role, temporal
- positive · "Lamine said that, luckily, Yusra sold the quilt." · r2: atoms differ; unmapped spans in a covered sentence · only expected: `Theme/And/(Evaluation _ luckily)`, `Theme/And/Evaluation/And/(Agent sk_sell_* sk_yusra_*)`, `Theme/And/Evaluation/And/(Member sk_sell_* sell)`, `Theme/And/Evaluation/And/(Past sk_sell_*)`, `Theme/And/Evaluation/And/(Theme sk_sell_* sk_quilt_*)` · kinds: core-link, particle, role, temporal
- positive · "Lamine said that, luckily, Yusra sold the quilt." · r3: atoms differ; unmapped spans in a covered sentence · only expected: `Theme/And/(Evaluation _ luckily)`, `Theme/And/Evaluation/And/(Agent sk_sell_* sk_yusra_*)`, `Theme/And/Evaluation/And/(Member sk_sell_* sell)`, `Theme/And/Evaluation/And/(Past sk_sell_*)`, `Theme/And/Evaluation/And/(Theme sk_sell_* sk_quilt_*)` · kinds: core-link, particle, role, temporal

## causative — held_out

17 cases, 51 records (ok 51; stale prompt 51; stale manifest 6, unstamped 45) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 10 | 30 | 30 | 30 | 30 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/12
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (17 cases, 51 pairs), unanimous 17/17
- type check: 48/48 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 195/195 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 51 calls · in 3,468,153 · cached 3,360,423 (97% of the input) · out 10,045 · thinking 5,122 (calls with thought tokens: 6)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Let's go to the market." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Teodor made a trip." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "Yusra stopped working." (target `aspectual`): r1 target_fired [activity×1, aspectual×1, named-entity×1] · r2 target_fired [activity×1, aspectual×1, named-entity×1] · r3 target_fired [activity×1, aspectual×1, named-entity×1]
- "Lamine made the wax soft." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1, witness×1] · r2 target_fired [change-of-state×1, named-entity×1, witness×1] · r3 target_fired [change-of-state×1, named-entity×1, witness×1]

Mismatches: none

## change-of-state — held_out

41 cases, 123 records (ok 123; stale prompt 123; stale manifest 69, unstamped 54) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 27 | 81 | 81 | 81 | 81 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 7 | 21 | 0 (false fires) | – | 21 |

- selection: fire cases fired 102/102 · abstain cases false fires 0/21
- fill: exact 102/102 among fires
- stability: pairwise agreement 1.0 (41 cases, 123 pairs), unanimous 41/41
- type check: 123/123 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 339/339 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 123 calls · in 12,786,498 · cached 12,188,584 (95% of the input) · out 19,035 · thinking 15,793 (calls with thought tokens: 51)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine drank the milk warm." (target `depictive`): r1 target_fired [activity×1, copular×1, depictive×1, named-entity×1, witness×1] · r2 target_fired [activity×1, copular×1, depictive×1, named-entity×1, witness×1] · r3 target_fired [activity×1, copular×1, depictive×1, named-entity×1, witness×1]
- "The stew is too hot." (target `degree`): r1 target_fired [degree×1, witness×1] · r2 target_fired [degree×1, witness×1] · r3 target_fired [degree×1, witness×1]
- "The ladder fell." (target `motion`): r1 target_fired [motion×1, witness×1] · r2 target_fired [motion×1, witness×1] · r3 target_fired [motion×1, witness×1]
- "Yusra stopped working." (target `aspectual`): r1 target_fired [activity×1, aspectual×1, named-entity×1] · r2 target_fired [activity×1, aspectual×1, named-entity×1] · r3 target_fired [activity×1, aspectual×1, named-entity×1]
- "Ines left the shed unlocked." (target `aspectual`): r1 target_fired [aspectual×1, copular×1, named-entity×1, witness×1] · r2 target_fired [aspectual×1, copular×1, named-entity×1, witness×1] · r3 target_fired [aspectual×1, copular×1, named-entity×1, witness×1]
- "Teodor built a shed." (target `creation`): r1 target_fired [creation×1, named-entity×1, witness×1] · r2 target_fired [creation×1, named-entity×1, witness×1] · r3 target_fired [creation×1, named-entity×1, witness×1]
- "Ottoline helped Lamine." (target `activity`): r1 target_fired [activity×1, named-entity×2] · r2 target_fired [activity×1, named-entity×2] · r3 target_fired [activity×1, named-entity×2]

Mismatches: none

## class-property — held_out

16 cases, 48 records (ok 48; stale prompt 48; stale manifest 0, unstamped 48) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 9 | 27 | 27 | 27 | 27 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/9
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 45/45 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): rule-part-unmapped 3
  - r1 "Herons are very common.": rule-part-unmapped: class-property k1 is kept while «very» (G02), a part of its clause, is reported unmapped: if that part narrows its class or its condition, the statement says more than the text and the whole clause is to be reported
  - r2 "Herons are very common.": rule-part-unmapped: class-property k1 is kept while «very» (G02), a part of its clause, is reported unmapped: if that part narrows its class or its condition, the statement says more than the text and the whole clause is to be reported
  - r3 "Herons are very common.": rule-part-unmapped: class-property k1 is kept while «very» (G02), a part of its clause, is reported unmapped: if that part narrows its class or its condition, the statement says more than the text and the whole clause is to be reported
- spans: 66/66 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 2,712,255 · cached 2,504,983 (92% of the input) · out 4,546 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Ferrets are dying out." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Herons are patient." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]
- "Tin is brittle when cold." (target `conditional-property`): r1 target_fired [conditional-property×1, copular×2, range×1] · r2 target_fired [conditional-property×1, copular×2, range×1] · r3 target_fired [conditional-property×1, copular×2, range×1]

Mismatches: none

## class-statement — held_out

33 cases, 99 records (ok 99; stale prompt 99; stale manifest 60, unstamped 39) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 23 | 69 | 69 | 69 | 69 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 84/84 · abstain cases false fires 0/15
- fill: exact 84/84 among fires
- stability: pairwise agreement 1.0 (33 cases, 99 pairs), unanimous 33/33
- type check: 99/99 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): content-unaccounted 3
  - r1 "Yusra washed fabrics such as linen or wool.": content-unaccounted: 'such', 'as': outside every span, neither parsed nor reported
  - r2 "Yusra washed fabrics such as linen or wool.": content-unaccounted: 'such', 'as': outside every span, neither parsed nor reported
  - r3 "Yusra washed fabrics such as linen or wool.": content-unaccounted: 'such', 'as': outside every span, neither parsed nor reported
- spans: 195/195 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 99 calls · in 9,932,586 · cached 9,397,660 (95% of the input) · out 13,081 · thinking 16,208 (calls with thought tokens: 33)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra sang like a bird." (target `oblique`): r1 target_fired [activity×1, named-entity×1, oblique×1] · r2 target_fired [activity×1, named-entity×1, oblique×1] · r3 target_fired [activity×1, named-entity×1, oblique×1]
- "The ferrets are curious." (target `group`): r1 target_fired [copular×1, distribution×1, group×1] · r2 target_fired [copular×1, distribution×1, group×1] · r3 target_fired [copular×1, distribution×1, group×1]
- "Yusra is a weaver." (target `copular`): r1 target_fired [copular×1, named-entity×1] · r2 target_fired [copular×1, named-entity×1] · r3 target_fired [copular×1, named-entity×1]
- "Ferrets are widespread." (target `class-property`): r1 target_fired [class-property×1] · r2 target_fired [class-property×1] · r3 target_fired [class-property×1]
- "Wax is soft when warm." (target `conditional-property`): r1 target_fired [conditional-property×1, copular×2, range×1] · r2 target_fired [conditional-property×1, copular×2, range×1] · r3 target_fired [conditional-property×1, copular×2, range×1]

Mismatches: none

## communication — held_out

23 cases, 69 records (ok 69; stale prompt 69; stale manifest 30, unstamped 39) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 13 | 39 | 39 | 39 | 39 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 5 | 15 | 15 | 15 | 15 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 63/63 · abstain cases false fires 0/6
- fill: exact 63/63 among fires
- stability: pairwise agreement 1.0 (23 cases, 69 pairs), unanimous 23/23
- type check: 69/69 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 354/354 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 69 calls · in 6,356,673 · cached 6,009,790 (95% of the input) · out 16,081 · thinking 11,111 (calls with thought tokens: 24)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra gave Ottoline a call." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "Lamine handed Teodor an envelope." (target `transfer`): r1 target_fired [named-entity×2, transfer×1, witness×1] · r2 target_fired [named-entity×2, transfer×1, witness×1] · r3 target_fired [named-entity×2, transfer×1, witness×1]

Mismatches: none

## comparative — held_out

30 cases, 90 records (ok 90; stale prompt 90; stale manifest 36, unstamped 54) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 21 | 63 | 57 | 57 | 57 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 69/75 · abstain cases false fires 0/15
- fill: exact 69/69 among fires
- stability: pairwise agreement 0.978 (30 cases, 90 pairs), unanimous 29/30
- type check: 87/87 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 310/310 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 90 calls · in 8,402,520 · cached 8,046,516 (96% of the input) · out 16,363 · thinking 13,854 (calls with thought tokens: 30)
- issues reported by the parser: 3
  - P00 · Lemmas and symbols / witness · r1 "An older weaver is mending a quilt.": The Lemmas and symbols section states to lemmatize adjectives to the base (taller -> tall), whereas the witness example for a comparative before a noun ('a sturdier bracket') keeps the comparative form 'sturdier' in props.
  - P00 · witness · r2 "An older weaver is mending a quilt.": The Lemmas and symbols section says to lemmatize adjectives to the base form (taller -> tall), whereas the witness example for a comparative before a noun with no stated standard keeps the comparative form as written (sturdier).
  - P00 · Lemmas and symbols / witness · r3 "An older weaver is mending a quilt.": 'Lemmas and symbols' says to lemmatize adjectives to the base (taller -> tall), while the 'witness' example keeps a comparative before a noun with no stated standard in its comparative form ('sturdier').

Abstain cases (what the parser did, per run):
- "The stew is too hot." (target `degree`): r1 target_fired [degree×1, witness×1] · r2 target_fired [degree×1, witness×1] · r3 target_fired [degree×1, witness×1]
- "Teodor has more quilts than Yusra." (gap G00): r1 gap_reported [named-entity×2, possession×1; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "Ines is poorer than Wren thinks." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "An older weaver is mending a quilt." (target `witness`): r1 target_fired [activity×1, witness×2] · r2 target_fired [activity×1, witness×2] · r3 target_fired [activity×1, witness×2]
- "Yusra is the tallest weaver." (target `superlative`): r1 target_fired [named-entity×1, superlative×1] · r2 target_fired [named-entity×1, superlative×1] · r3 target_fired [named-entity×1, superlative×1]

Mismatches:
- positive · "The bracket is sturdier." · r1: comparative did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `(Member sk_bracket_* bracket)`, `(More sturdy sk_bracket_* sk_standard_*)` · kinds: core-link, measure
- positive · "The bracket is sturdier." · r2: comparative did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `(Member sk_bracket_* bracket)`, `(More sturdy sk_bracket_* sk_standard_*)` · kinds: core-link, measure
- positive · "The bracket is sturdier." · r3: comparative did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `(Member sk_bracket_* bracket)`, `(More sturdy sk_bracket_* sk_standard_*)` · kinds: core-link, measure
- positive · "Teodor swam farther." · r1: comparative did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `(More far sk_swim_* sk_standard_*)` · kinds: measure
- positive · "Teodor swam farther." · r2: comparative did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `(More far sk_swim_* sk_standard_*)` · kinds: measure
- positive · "Teodor swam farther." · r3: comparative did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `(More far sk_swim_* sk_standard_*)` · kinds: measure

## conditional — held_out

21 cases, 63 records (ok 63; stale prompt 63; stale manifest 24, unstamped 39) · gemini-4-argon effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 15 | 45 | 42 | 42 | 42 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 48/51 · abstain cases false fires 0/12
- fill: exact 48/48 among fires
- stability: pairwise agreement 1.0 (21 cases, 63 pairs), unanimous 21/21
- type check: 63/63 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 312/312 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 63 calls · in 5,961,222 · cached 5,361,401 (90% of the input) · out 14,438 · thinking 12,253 (calls with thought tokens: 24)
- issues reported by the parser: 1
  - P00 · Unmapped spans · r2 "Teodor is grumpy when tired.": The 'Unmapped spans' section lists a condition on an individual ('the ladder is brittle when cold') as an example of a whole clause to report as unmapped, whereas the 'conditional' template explicitly covers '<X> is ADJ when / if ADJ' with the example 'Teodor is grumpy when tired'.

Abstain cases (what the parser did, per run):
- "If Lamine had sung, Yusra would have left." (target `counterfactual`): r1 target_fired [activity×1, counterfactual×1, motion×1, named-entity×2] · r2 target_fired [activity×1, counterfactual×1, motion×1, named-entity×2] · r3 target_fired [activity×1, counterfactual×1, motion×1, named-entity×2]
- "Whenever Yusra sang, the ferret hid." (target `frequency`): r1 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r2 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r3 target_fired [activity×2, frequency×1, named-entity×1, witness×1]
- "Teodor may leave only if Yusra arrives." (gap G08): r1 gap_reported [named-entity×2; unmapped G08] · r2 gap_reported [named-entity×2; unmapped G08] · r3 gap_reported [named-entity×2; unmapped G08]
- "Tin is brittle when cold." (target `conditional-property`): r1 target_fired [conditional-property×1, copular×2, range×1] · r2 target_fired [conditional-property×1, copular×2, range×1] · r3 target_fired [conditional-property×1, copular×2, range×1]

Mismatches:
- positive · "Unless Yusra sings, Lamine leaves." · r1: conditional did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Future $e) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Past $e) (STV 1.0 0.9)` · kinds: ?, core-link, role, temporal
- positive · "Unless Yusra sings, Lamine leaves." · r2: conditional did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Future $e) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Past $e) (STV 1.0 0.9)` · kinds: ?, core-link, role, temporal
- positive · "Unless Yusra sings, Lamine leaves." · r3: conditional did not fire; atoms differ; unmapped spans in a covered sentence · only expected: `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Agent _ sk_lamine_*) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/(Member _ leave) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Agent/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/And/Member/(sk_leave $e) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Agent $e sk_yusra_*) (STV 1.0 0.9)`, `Implication/Not/And/(Future $e) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Member $e sing) (STV 1.0 0.9)`, `Implication/Not/And/(Past $e) (STV 1.0 0.9)` · kinds: ?, core-link, role, temporal

## conditional-property — held_out

15 cases, 45 records (ok 45; stale prompt 45; stale manifest 6, unstamped 39) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 21 | 21 | 21 | 21 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 6 | 18 | 0 (false fires) | – | 18 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/18
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (15 cases, 45 pairs), unanimous 15/15
- type check: 42/42 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 165/165 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 45 calls · in 2,998,497 · cached 2,728,438 (91% of the input) · out 9,003 · thinking 1,389 (calls with thought tokens: 3)
- issues reported by the parser: 1
  - P00 · Unmapped spans · r3 "The ladder is brittle when cold.": The Unmapped spans section lists 'the ladder is brittle when cold' as an example to leave out, contradicting the conditional and conditional-property templates which explicitly specify using the conditional template for 'the ladder is brittle when cold'.

Abstain cases (what the parser did, per run):
- "The ladder is brittle when cold." (target `conditional`): r1 target_fired [conditional×1, copular×2, witness×1] · r2 target_fired [conditional×1, copular×2, witness×1] · r3 target_fired [conditional×1, copular×2, witness×1]
- "Herons are patient if the weather is sunny." (target `conditional`): r1 target_fired [conditional×1, copular×2, range×1, witness×1] · r2 target_fired [conditional×1, copular×2, range×1, witness×1] · r3 target_fired [conditional×1, copular×2, range×1, witness×1]
- "Pewter is solid at room temperature." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Clay softens when wet." (target `generic`): r1 target_fired [change-of-state×1, copular×1, generic×1, range×1] · r2 target_fired [change-of-state×1, copular×1, generic×1, range×1] · r3 target_fired [change-of-state×1, copular×1, generic×1, range×1]
- "Herons are patient." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]
- "Otters are rare." (target `class-property`): r1 target_fired [class-property×1] · r2 target_fired [class-property×1] · r3 target_fired [class-property×1]

Mismatches: none

## control — held_out

16 cases, 48 records (ok 48; stale prompt 48; stale manifest 6, unstamped 42) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 21 | 21 | 21 | 21 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 36/36 · abstain cases false fires 0/12
- fill: exact 36/36 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 48/48 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 180/180 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 3,312,210 · cached 3,212,250 (97% of the input) · out 9,393 · thinking 3,692 (calls with thought tokens: 6)
- issues reported by the parser: 1
  - P01 · motion · r2 "Teodor learned to swim.": Intransitive 'swim' with no path or destination could be parsed as `motion` (where 'swim' is an anchor verb) or `activity` (as an action with no change of place).

Abstain cases (what the parser did, per run):
- "Lamine let Ottoline leave." (target `causative`): r1 target_fired [causative×1, motion×1, named-entity×2] · r2 target_fired [causative×1, motion×1, named-entity×2] · r3 target_fired [causative×1, motion×1, named-entity×2]
- "Yusra stopped working." (target `aspectual`): r1 target_fired [activity×1, aspectual×1, named-entity×1] · r2 target_fired [activity×1, aspectual×1, named-entity×1] · r3 target_fired [activity×1, aspectual×1, named-entity×1]
- "Teodor seems to be tired." (target `evidential`): r1 target_fired [copular×1, evidential×1, named-entity×1] · r2 target_fired [copular×1, evidential×1, named-entity×1] · r3 target_fired [copular×1, evidential×1, named-entity×1]
- "Yusra went to the market to buy a thermos." (target `purpose`): r1 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2] · r2 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2] · r3 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2]

Mismatches: none

## copular — held_out

40 cases, 120 records (ok 120; stale prompt 120; stale manifest 78, unstamped 42) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 23 | 69 | 69 | 69 | 69 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 9 | 27 | 27 | 27 | 27 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 6 | 18 | 0 (false fires) | – | 18 |

- selection: fire cases fired 102/102 · abstain cases false fires 0/18
- fill: exact 102/102 among fires
- stability: pairwise agreement 1.0 (40 cases, 120 pairs), unanimous 40/40
- type check: 120/120 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 345/345 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 120 calls · in 13,115,418 · cached 12,778,128 (97% of the input) · out 18,972 · thinking 22,223 (calls with thought tokens: 51)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Herons are birds." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]
- "Teodor is the locksmith." (target `identity`): r1 target_fired [identity×1, named-entity×1, witness×1] · r2 target_fired [identity×1, named-entity×1, witness×1] · r3 target_fired [identity×1, named-entity×1, witness×1]
- "Several potters, such as Ines and Corvin, laughed." (target `part-whole`): r1 target_fired [activity×1, distribution×1, group×1, named-entity×2, part-whole×2] · r2 target_fired [activity×1, distribution×1, group×1, named-entity×2, part-whole×2] · r3 target_fired [activity×1, distribution×1, group×1, named-entity×2, part-whole×2]
- "Teodor is extremely tired." (target `degree`): r1 target_fired [degree×1, named-entity×1] · r2 target_fired [degree×1, named-entity×1] · r3 target_fired [degree×1, named-entity×1]
- "Lamine is a cousin of Yusra." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "Lamine is fond of Yusra." (target `adjective-complement`): r1 target_fired [adjective-complement×1, named-entity×2] · r2 target_fired [adjective-complement×1, named-entity×2] · r3 target_fired [adjective-complement×1, named-entity×2]

Mismatches: none

## coref — held_out

16 cases, 48 records (ok 48; stale prompt 48; stale manifest 27, unstamped 21) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 11 | 33 | 33 | 27 | 27 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/9
- fill: exact 33/39 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 48/48 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 255/255 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 4,514,853 · cached 4,416,256 (98% of the input) · out 11,370 · thinking 8,275 (calls with thought tokens: 12)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "That is false." (target `revision`): r1 target_fired [revision×1] · r2 target_fired [revision×1] · r3 target_fired [revision×1]
- "Yusra gave up." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "The clerk who laughed left." (target `activity`): r1 target_fired [activity×1, motion×1, witness×1] · r2 target_fired [activity×1, motion×1, witness×1] · r3 target_fired [activity×1, motion×1, witness×1]

Mismatches:
- positive · "Bring a ladder and a rope. Wash them." · r1: atoms differ · only expected: `Implication/(PartOf $x sk_them_*) (STV 1.0 0.9)`, `Implication/Directive/And/(Member _ wash) (STV 1.0 0.9)`, `Implication/Directive/And/(Patient _ $x) (STV 1.0 0.9)`, `Implication/Directive/And/Member/(sk_wash $x) (STV 1.0 0.9)`, `Implication/Directive/And/Patient/(sk_wash $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role
- positive · "Bring a ladder and a rope. Wash them." · r2: atoms differ · only expected: `Implication/(PartOf $x sk_them_*) (STV 1.0 0.9)`, `Implication/Directive/And/(Member _ wash) (STV 1.0 0.9)`, `Implication/Directive/And/(Patient _ $x) (STV 1.0 0.9)`, `Implication/Directive/And/Member/(sk_wash $x) (STV 1.0 0.9)`, `Implication/Directive/And/Patient/(sk_wash $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role
- positive · "Bring a ladder and a rope. Wash them." · r3: atoms differ · only expected: `Implication/(PartOf $x sk_them_*) (STV 1.0 0.9)`, `Implication/Directive/And/(Member _ wash) (STV 1.0 0.9)`, `Implication/Directive/And/(Patient _ $x) (STV 1.0 0.9)`, `Implication/Directive/And/Member/(sk_wash $x) (STV 1.0 0.9)`, `Implication/Directive/And/Patient/(sk_wash $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role
- positive · "Teodor ate a loaf and a pear and liked them." · r1: atoms differ · only expected: `Implication/(PartOf $x sk_them_*) (STV 1.0 0.9)`, `Implication/And/(Experiencer _ sk_teodor_*) (STV 1.0 0.9)`, `Implication/And/(Member _ like) (STV 1.0 0.9)`, `Implication/And/(Stimulus _ $x) (STV 1.0 0.9)`, `Implication/And/Experiencer/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Member/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Past/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Stimulus/(sk_like $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role
- positive · "Teodor ate a loaf and a pear and liked them." · r2: atoms differ · only expected: `Implication/(PartOf $x sk_them_*) (STV 1.0 0.9)`, `Implication/And/(Experiencer _ sk_teodor_*) (STV 1.0 0.9)`, `Implication/And/(Member _ like) (STV 1.0 0.9)`, `Implication/And/(Stimulus _ $x) (STV 1.0 0.9)`, `Implication/And/Experiencer/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Member/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Past/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Stimulus/(sk_like $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role
- positive · "Teodor ate a loaf and a pear and liked them." · r3: atoms differ · only expected: `Implication/(PartOf $x sk_them_*) (STV 1.0 0.9)`, `Implication/And/(Experiencer _ sk_teodor_*) (STV 1.0 0.9)`, `Implication/And/(Member _ like) (STV 1.0 0.9)`, `Implication/And/(Stimulus _ $x) (STV 1.0 0.9)`, `Implication/And/Experiencer/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Member/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Past/(sk_like $x) (STV 1.0 0.9)`, `Implication/And/Stimulus/(sk_like $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role

## counterfactual — held_out

6 cases, 18 records (ok 18; stale prompt 18; stale manifest 3, unstamped 15) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 3 | 9 | 9 | 9 | 9 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 12/12 · abstain cases false fires 0/6
- fill: exact 12/12 among fires
- stability: pairwise agreement 1.0 (6 cases, 18 pairs), unanimous 6/6
- type check: 18/18 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 90/90 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 18 calls · in 1,366,818 · cached 1,261,058 (92% of the input) · out 3,948 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "If Lamine sings, Yusra leaves." (target `conditional`): r1 target_fired [activity×1, conditional×1, motion×1, named-entity×2] · r2 target_fired [activity×1, conditional×1, motion×1, named-entity×2] · r3 target_fired [activity×1, conditional×1, motion×1, named-entity×2]
- "Yusra would have left." (target `modal`): r1 target_fired [modal×1, motion×1, named-entity×1] · r2 target_fired [modal×1, motion×1, named-entity×1] · r3 target_fired [modal×1, motion×1, named-entity×1]

Mismatches: none

## creation — held_out

24 cases, 72 records (ok 72; stale prompt 72; stale manifest 24, unstamped 48) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 14 | 42 | 42 | 42 | 42 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 3 | 9 | 9 | 9 | 9 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 60/60 · abstain cases false fires 0/12
- fill: exact 60/60 among fires
- stability: pairwise agreement 1.0 (24 cases, 72 pairs), unanimous 24/24
- type check: 72/72 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 243/243 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 72 calls · in 5,429,538 · cached 5,281,746 (97% of the input) · out 11,725 · thinking 2,971 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra wrote Teodor a letter." (target `communication`): r1 target_fired [communication×1, named-entity×2, witness×1] · r2 target_fired [communication×1, named-entity×2, witness×1] · r3 target_fired [communication×1, named-entity×2, witness×1]
- "Lamine made the wax soft." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1, witness×1] · r2 target_fired [change-of-state×1, named-entity×1, witness×1] · r3 target_fired [change-of-state×1, named-entity×1, witness×1]
- "Ottoline painted the shed." (target `activity`): r1 target_fired [activity×1, named-entity×1, witness×1] · r2 target_fired [activity×1, named-entity×1, witness×1] · r3 target_fired [activity×1, named-entity×1, witness×1]
- "Lamine made Yusra send the quilt." (target `causative`): r1 target_fired [causative×1, named-entity×2, transfer×1, witness×1] · r2 target_fired [causative×1, named-entity×2, transfer×1, witness×1] · r3 target_fired [causative×1, named-entity×2, transfer×1, witness×1]

Mismatches: none

## degree — held_out

18 cases, 54 records (ok 54; stale prompt 54; stale manifest 0, unstamped 54) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 21 | 21 | 21 | 21 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 6 | 18 | 0 (false fires) | – | 18 |

- selection: fire cases fired 36/36 · abstain cases false fires 0/18
- fill: exact 36/36 among fires
- stability: pairwise agreement 1.0 (18 cases, 54 pairs), unanimous 18/18
- type check: 54/54 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): rule-part-unmapped 3
  - r1 "Ferrets are very curious.": rule-part-unmapped: class-statement k1 is kept while «very» (G02), a part of its clause, is reported unmapped: if that part narrows its class or its condition, the statement says more than the text and the whole clause is to be reported
  - r2 "Ferrets are very curious.": rule-part-unmapped: class-statement c1 is kept while «very» (G02), a part of its clause, is reported unmapped: if that part narrows its class or its condition, the statement says more than the text and the whole clause is to be reported
  - r3 "Ferrets are very curious.": rule-part-unmapped: class-statement k1 is kept while «very» (G02), a part of its clause, is reported unmapped: if that part narrows its class or its condition, the statement says more than the text and the whole clause is to be reported
- spans: 123/123 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 54 calls · in 3,114,924 · cached 2,949,799 (95% of the input) · out 6,712 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The ladder is crooked." (target `copular`): r1 target_fired [copular×1, witness×1] · r2 target_fired [copular×1, witness×1] · r3 target_fired [copular×1, witness×1]
- "Teodor added too much salt." (gap G00): r1 gap_reported [activity×1, named-entity×1; unmapped G00] · r2 gap_reported [activity×1, named-entity×1; unmapped G00] · r3 gap_reported [activity×1, named-entity×1; unmapped G00]
- "Lamine barely moved." (target `extent`): r1 target_fired [extent×1, motion×1, named-entity×1] · r2 target_fired [extent×1, motion×1, named-entity×1] · r3 target_fired [extent×1, motion×1, named-entity×1]
- "Ferrets are very curious." (gap G02): r1 gap_reported [class-statement×1; unmapped G02] · r2 gap_reported [class-statement×1; unmapped G02] · r3 gap_reported [class-statement×1; unmapped G02]
- "Teodor is taller than Yusra." (target `comparative`): r1 target_fired [comparative×1, named-entity×2] · r2 target_fired [comparative×1, named-entity×2] · r3 target_fired [comparative×1, named-entity×2]
- "Yusra is the tallest weaver." (target `superlative`): r1 target_fired [named-entity×1, superlative×1] · r2 target_fired [named-entity×1, superlative×1] · r3 target_fired [named-entity×1, superlative×1]

Mismatches: none

## depictive — held_out

15 cases, 45 records (ok 45; stale prompt 45; stale manifest 45, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 33/33 · abstain cases false fires 0/12
- fill: exact 33/33 among fires
- stability: pairwise agreement 1.0 (15 cases, 45 pairs), unanimous 15/15
- type check: 45/45 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 195/195 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 45 calls · in 6,685,734 · cached 6,577,715 (98% of the input) · out 9,316 · thinking 19,870 (calls with thought tokens: 45)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Ines dyed the quilt blue." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1, witness×1] · r2 target_fired [change-of-state×1, named-entity×1, witness×1] · r3 target_fired [change-of-state×1, named-entity×1, witness×1]
- "Lamine waited patiently." (target `manner`): r1 target_fired [activity×1, manner×1, named-entity×1] · r2 target_fired [activity×1, manner×1, named-entity×1] · r3 target_fired [activity×1, manner×1, named-entity×1]
- "Lamine looked pale." (target `evidential`): r1 target_fired [copular×1, evidential×1, named-entity×1] · r2 target_fired [copular×1, evidential×1, named-entity×1] · r3 target_fired [copular×1, evidential×1, named-entity×1]
- "Furious, Yusra resigned." (target `copular`): r1 target_fired [activity×1, copular×1, named-entity×1] · r2 target_fired [activity×1, copular×1, named-entity×1] · r3 target_fired [activity×1, copular×1, named-entity×1]

Mismatches: none

## direction — held_out

8 cases, 24 records (ok 24; stale prompt 24; stale manifest 24, unstamped 0) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 5 | 15 | 15 | 15 | 15 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 15/15 · abstain cases false fires 0/9
- fill: exact 15/15 among fires
- stability: pairwise agreement 1.0 (8 cases, 24 pairs), unanimous 8/8
- type check: 24/24 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 81/81 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 24 calls · in 2,781,393 · cached 2,594,405 (93% of the input) · out 3,867 · thinking 1,281 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The ferret ran around the hut." (target `oblique`): r1 target_fired [motion×1, oblique×1, witness×2] · r2 target_fired [motion×1, oblique×1, witness×2] · r3 target_fired [motion×1, oblique×1, witness×2]
- "Lamine put away the quilt." (target `activity`): r1 target_fired [activity×1, named-entity×1, witness×1] · r2 target_fired [activity×1, named-entity×1, witness×1] · r3 target_fired [activity×1, named-entity×1, witness×1]
- "The ferrets waited together." (target `manner`): r1 target_fired [activity×1, group×1, manner×1] · r2 target_fired [activity×1, group×1, manner×1] · r3 target_fired [activity×1, group×1, manner×1]

Mismatches: none

## distribution — held_out

12 cases, 36 records (ok 36; stale prompt 36; stale manifest 18, unstamped 18) · gemini-4-argon effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 4 | 12 | 12 | 12 | 12 |
| scoped | 5 | 15 | 15 | 15 | 15 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/9
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 129/129 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 3,268,143 · cached 2,903,553 (89% of the input) · out 6,267 · thinking 5,485 (calls with thought tokens: 12)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The ferrets surrounded the barn." (target `group`): r1 target_fired [activity×1, group×1, witness×1] · r2 target_fired [activity×1, group×1, witness×1] · r3 target_fired [activity×1, group×1, witness×1]
- "Yusra led a search for three ferrets." (target `postmodifier`): r1 target_fired [activity×1, group×1, named-entity×1, postmodifier×1, witness×1] · r2 target_fired [activity×1, group×1, named-entity×1, postmodifier×1, witness×1] · r3 target_fired [activity×1, group×1, named-entity×1, postmodifier×1, witness×1]
- "Herons are patient." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]

Mismatches: none

## evidential — held_out

14 cases, 42 records (ok 42; stale prompt 42; stale manifest 0, unstamped 42) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 10 | 30 | 30 | 30 | 30 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 33/33 · abstain cases false fires 0/9
- fill: exact 33/33 among fires
- stability: pairwise agreement 1.0 (14 cases, 42 pairs), unanimous 14/14
- type check: 42/42 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 123/123 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 42 calls · in 3,515,064 · cached 3,428,687 (98% of the input) · out 6,111 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor might be tired." (target `modal`): r1 target_fired [copular×1, modal×1, named-entity×1] · r2 target_fired [copular×1, modal×1, named-entity×1] · r3 target_fired [copular×1, modal×1, named-entity×1]
- "Yusra feels tired." (target `sensation`): r1 target_fired [named-entity×1, sensation×1] · r2 target_fired [named-entity×1, sensation×1] · r3 target_fired [named-entity×1, sensation×1]
- "The school looks like a prison." (target `stative-relation`): r1 target_fired [stative-relation×1, witness×2] · r2 target_fired [stative-relation×1, witness×2] · r3 target_fired [stative-relation×1, witness×2]

Mismatches: none

## existential — held_out

14 cases, 42 records (ok 42; stale prompt 42; stale manifest 42, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 33/33 · abstain cases false fires 0/9
- fill: exact 33/33 among fires
- stability: pairwise agreement 1.0 (14 cases, 42 pairs), unanimous 14/14
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 93/93 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 42 calls · in 6,041,715 · cached 5,781,379 (96% of the input) · out 5,482 · thinking 16,746 (calls with thought tokens: 42)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "There was a heron on the gate." (target `locative`): r1 target_fired [locative×1, witness×2] · r2 target_fired [locative×1, witness×2] · r3 target_fired [locative×1, witness×2]
- "There will be a quilt." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "There was no flood." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]

Mismatches: none

## extent — held_out

25 cases, 75 records (ok 75; stale prompt 75; stale manifest 30, unstamped 45) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 13 | 39 | 39 | 39 | 39 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 7 | 21 | 0 (false fires) | – | 21 |

- selection: fire cases fired 54/54 · abstain cases false fires 0/21
- fill: exact 54/54 among fires
- stability: pairwise agreement 1.0 (25 cases, 75 pairs), unanimous 25/25
- type check: 72/72 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 285/285 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 75 calls · in 6,595,146 · cached 6,207,154 (94% of the input) · out 14,050 · thinking 9,830 (calls with thought tokens: 21)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra laughed very loudly." (gap G02): r1 gap_reported [activity×1, manner×1, named-entity×1; unmapped G02] · r2 gap_reported [activity×1, manner×1, named-entity×1; unmapped G02] · r3 gap_reported [activity×1, manner×1, named-entity×1; unmapped G02]
- "Ottoline rows harder than Lamine does." (target `comparative`): r1 target_fired [activity×2, comparative×1, habitual×2, named-entity×2] · r2 target_fired [activity×2, comparative×1, habitual×2, named-entity×2] · r3 target_fired [activity×2, comparative×1, habitual×2, named-entity×2]
- "The ladder almost fell." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Lamine waited patiently." (target `manner`): r1 target_fired [activity×1, manner×1, named-entity×1] · r2 target_fired [activity×1, manner×1, named-entity×1] · r3 target_fired [activity×1, manner×1, named-entity×1]
- "Lamine often laughed." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1] · r2 target_fired [activity×1, frequency×1, named-entity×1] · r3 target_fired [activity×1, frequency×1, named-entity×1]
- "Teodor is extremely tired." (target `degree`): r1 target_fired [degree×1, named-entity×1] · r2 target_fired [degree×1, named-entity×1] · r3 target_fired [degree×1, named-entity×1]
- "Lamine slept very near the barn." (gap G02): r1 gap_reported [activity×1, location×1, named-entity×1, witness×1; unmapped G02] · r2 gap_reported [activity×1, location×1, named-entity×1, witness×1; unmapped G02] · r3 gap_reported [activity×1, location×1, named-entity×1, witness×1; unmapped G02]

Mismatches: none

## focus — held_out

25 cases, 75 records (ok 75; stale prompt 75; stale manifest 6, unstamped 69) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 14 | 42 | 42 | 42 | 42 |
| scoped | 6 | 18 | 18 | 18 | 18 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 60/60 · abstain cases false fires 0/15
- fill: exact 60/60 among fires
- stability: pairwise agreement 1.0 (25 cases, 75 pairs), unanimous 25/25
- type check: 75/75 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 249/249 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 75 calls · in 4,925,121 · cached 4,535,827 (92% of the input) · out 12,133 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Only Ottoline sang in honour of Teodor." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "The ferret slept alone." (target `manner`): r1 target_fired [activity×1, manner×1, witness×1] · r2 target_fired [activity×1, manner×1, witness×1] · r3 target_fired [activity×1, manner×1, witness×1]
- "Also, Teodor left." (gap G05): r1 gap_reported [motion×1, named-entity×1; unmapped G05] · r2 gap_reported [motion×1, named-entity×1; unmapped G05] · r3 gap_reported [motion×1, named-entity×1; unmapped G05]
- "Teodor has just arrived." (gap G02): r1 gap_reported [motion×1, named-entity×1; unmapped G02] · r2 gap_reported [motion×1, named-entity×1; unmapped G02] · r3 gap_reported [motion×1, named-entity×1; unmapped G02]
- "Even though Lamine waited, Teodor left." (target `link`): r1 target_fired [activity×1, link×1, motion×1, named-entity×2] · r2 target_fired [activity×1, link×1, motion×1, named-entity×2] · r3 target_fired [activity×1, link×1, motion×1, named-entity×2]

Mismatches: none

## frequency — held_out

32 cases, 95 records (ok 95; stale prompt 95; stale manifest 11, unstamped 84) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 26 | 77 | 77 | 77 | 77 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 83/83 · abstain cases false fires 0/12
- fill: exact 83/83 among fires
- stability: pairwise agreement 1.0 (32 cases, 94 pairs), unanimous 32/32
- type check: 95/95 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 404/404 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 95 calls · in 6,755,848 · cached 6,309,976 (93% of the input) · out 18,083 · thinking 3,076 (calls with thought tokens: 5)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Visitors must never feed the ferrets." (target `norm`): r1 target_fired [activity×1, generic×1, group×1, norm×1, range×1] · r2 target_fired [activity×1, generic×1, group×1, norm×1, range×1] · r3 target_fired [activity×1, generic×1, group×1, norm×1, range×1]
- "Every ferret slept." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "Yusra never laughs." (target `negation`): r1 target_fired [activity×1, named-entity×1, negation×1] · r2 target_fired [activity×1, named-entity×1, negation×1] · r3 target_fired [activity×1, named-entity×1, negation×1]
- "Lamine used to sing." (target `habitual`): r1 target_fired [activity×1, habitual×1, named-entity×1] · r2 target_fired [activity×1, habitual×1, named-entity×1] · r3 target_fired [activity×1, habitual×1, named-entity×1]

Mismatches: none

## generic — held_out

42 cases, 126 records (ok 126; stale prompt 126; stale manifest 72, unstamped 54) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 31 | 93 | 93 | 93 | 93 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 8 | 24 | 0 (false fires) | – | 24 |

- selection: fire cases fired 102/102 · abstain cases false fires 0/24
- fill: exact 102/102 among fires
- stability: pairwise agreement 1.0 (42 cases, 126 pairs), unanimous 42/42
- type check: 120/120 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 471/471 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 126 calls · in 12,195,597 · cached 11,437,549 (94% of the input) · out 23,683 · thinking 22,674 (calls with thought tokens: 39)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Every barrow but one is heavy." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "The postcards from Lamine are old." (target `postmodifier`): r1 target_fired [copular×1, distribution×1, group×1, named-entity×1, postmodifier×1] · r2 target_fired [copular×1, distribution×1, group×1, named-entity×1, postmodifier×1] · r3 target_fired [copular×1, distribution×1, group×1, named-entity×1, postmodifier×1]
- "No potter works in return for bread." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Every undated letter is short." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]
- "Ferrets escaped yesterday." (target `group`): r1 target_fired [distribution×1, group×1, motion×1, time×1] · r2 target_fired [distribution×1, group×1, motion×1, time×1] · r3 target_fired [distribution×1, group×1, motion×1, time×1]
- "A few students laughed." (target `group`): r1 target_fired [activity×1, distribution×1, group×1] · r2 target_fired [activity×1, distribution×1, group×1] · r3 target_fired [activity×1, distribution×1, group×1]
- "Most herons are patient." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]
- "Wax is soft when warm." (target `conditional-property`): r1 target_fired [conditional-property×1, copular×2, range×1] · r2 target_fired [conditional-property×1, copular×2, range×1] · r3 target_fired [conditional-property×1, copular×2, range×1]

Mismatches: none

## group — held_out

31 cases, 93 records (ok 93; stale prompt 93; stale manifest 57, unstamped 36) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 22 | 66 | 66 | 65 | 65 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 78/78 · abstain cases false fires 0/15
- fill: exact 77/78 among fires
- stability: pairwise agreement 0.978 (31 cases, 93 pairs), unanimous 30/31
- type check: 90/90 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 296/296 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 93 calls · in 9,444,414 · cached 9,029,618 (96% of the input) · out 15,079 · thinking 11,168 (calls with thought tokens: 24)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Few returned to the mill." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "The ferret slept." (target `activity`): r1 target_fired [activity×1, witness×1] · r2 target_fired [activity×1, witness×1] · r3 target_fired [activity×1, witness×1]
- "Every ferret slept." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "Teodor and Yusra laughed." (target `activity`): r1 target_fired [activity×2, named-entity×2] · r2 target_fired [activity×2, named-entity×2] · r3 target_fired [activity×2, named-entity×2]
- "Barn owls hunt." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]

Mismatches:
- positive · "Wardens said that the gate was unsafe." · r2: atoms differ · only expected: `Implication/(PartOf $x sk_group_*) (STV 1.0 0.9)`, `Implication/And/(Experiencer _ $x) (STV 1.0 0.9)`, `Implication/And/(Member _ say) (STV 1.0 0.9)`, `Implication/And/Experiencer/(sk_say $x) (STV 1.0 0.9)`, `Implication/And/Member/(sk_say $x) (STV 1.0 0.9)`, `Implication/And/Past/(sk_say $x) (STV 1.0 0.9)`, `Implication/And/Theme/(sk_say $x) (STV 1.0 0.9)`, `Implication/And/Theme/Past/(Member sk_gate_* unsafe) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role

## habitual — held_out

13 cases, 39 records (ok 39; stale prompt 39; stale manifest 3, unstamped 36) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 21 | 21 | 21 | 21 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 24/24 · abstain cases false fires 0/15
- fill: exact 24/24 among fires
- stability: pairwise agreement 1.0 (13 cases, 39 pairs), unanimous 13/13
- type check: 39/39 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 138/138 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 39 calls · in 2,592,162 · cached 2,389,058 (92% of the input) · out 6,309 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Herons eat frogs." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "Teodor reads every day." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r2 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r3 target_fired [activity×1, frequency×1, named-entity×1, range×1]
- "Yusra is sleeping." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "Lamine often laughed." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r2 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r3 target_fired [activity×1, frequency×1, named-entity×1, range×1]
- "The ferret slept." (target `activity`): r1 target_fired [activity×1, witness×1] · r2 target_fired [activity×1, witness×1] · r3 target_fired [activity×1, witness×1]

Mismatches: none

## hedge — held_out

33 cases, 99 records (ok 99; stale prompt 99; stale manifest 9, unstamped 90) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 21 | 63 | 63 | 63 | 63 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 10 | 30 | 0 (false fires) | – | 27 |

- selection: fire cases fired 69/69 · abstain cases false fires 0/30
- fill: exact 69/69 among fires
- stability: pairwise agreement 1.0 (33 cases, 99 pairs), unanimous 33/33
- type check: 99/99 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 318/318 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 99 calls · in 9,535,620 · cached 9,145,560 (96% of the input) · out 15,508 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor might be tired." (target `modal`): r1 target_fired [copular×1, modal×1, named-entity×1] · r2 target_fired [copular×1, modal×1, named-entity×1] · r3 target_fired [copular×1, modal×1, named-entity×1]
- "Lamine was about to sing." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "Unfortunately, Yusra left." (target `evaluation`): r1 target_missed [motion×1, named-entity×1; unmapped G02] · r2 target_missed [motion×1, named-entity×1; unmapped G02] · r3 target_missed [motion×1, named-entity×1; unmapped G02]
- "Teodor believes that Lamine did not sell the spindle." (target `attitude`): r1 target_fired [attitude×1, named-entity×2, negation×1, transfer×1, witness×1] · r2 target_fired [attitude×1, named-entity×2, negation×1, transfer×1, witness×1] · r3 target_fired [attitude×1, named-entity×2, negation×1, transfer×1, witness×1]
- "Lamine often laughed." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r2 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r3 target_fired [activity×1, frequency×1, named-entity×1, range×1]
- "According to Lamine, the gate is open." (target `attitude`): r1 target_fired [attitude×1, copular×1, named-entity×1, witness×1] · r2 target_fired [attitude×1, copular×1, named-entity×1, witness×1] · r3 target_fired [attitude×1, copular×1, named-entity×1, witness×1]
- "Perhaps Yusra left." (target `modal`): r1 target_fired [modal×1, motion×1, named-entity×1] · r2 target_fired [modal×1, motion×1, named-entity×1] · r3 target_fired [modal×1, motion×1, named-entity×1]
- "Ottoline is about 40 years old." (target `measure`): r1 target_fired [measure×1, named-entity×1] · r2 target_fired [measure×1, named-entity×1] · r3 target_fired [measure×1, named-entity×1]
- "Lamine is sure that Yusra left." (target `attitude`): r1 target_fired [attitude×1, motion×1, named-entity×2] · r2 target_fired [attitude×1, motion×1, named-entity×2] · r3 target_fired [attitude×1, motion×1, named-entity×2]
- "Teodor is supposed to wait." (target `norm`): r1 target_fired [activity×1, named-entity×1, norm×1] · r2 target_fired [activity×1, named-entity×1, norm×1] · r3 target_fired [activity×1, named-entity×1, norm×1]

Mismatches:
- abstain · "Unfortunately, Yusra left." · r1: target_missed · fired: motion×1, named-entity×1
- abstain · "Unfortunately, Yusra left." · r2: target_missed · fired: motion×1, named-entity×1
- abstain · "Unfortunately, Yusra left." · r3: target_missed · fired: motion×1, named-entity×1

## identity — held_out

16 cases, 48 records (ok 48; stale prompt 48; stale manifest 48, unstamped 0) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 13 | 39 | 39 | 39 | 39 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/9
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 45/45 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 192/192 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 6,310,329 · cached 6,179,907 (98% of the input) · out 8,490 · thinking 14,847 (calls with thought tokens: 24)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "30 + 15 = 45." (gap G14): r1 gap_reported [nothing fired; unmapped G14] · r2 gap_reported [nothing fired; unmapped G14] · r3 gap_reported [nothing fired; unmapped G14]
- "Yusra is the mayor of Calderwick." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "Calderwick is a village in Norfolk." (target `locative`): r1 target_fired [copular×1, locative×1, named-entity×2] · r2 target_fired [copular×1, locative×1, named-entity×2] · r3 target_fired [copular×1, locative×1, named-entity×2]

Mismatches: none

## imperative — held_out

22 cases, 66 records (ok 66; stale prompt 66; stale manifest 15, unstamped 51) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 13 | 39 | 39 | 39 | 39 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 51/51 · abstain cases false fires 0/15
- fill: exact 51/51 among fires
- stability: pairwise agreement 1.0 (22 cases, 66 pairs), unanimous 22/22
- type check: 60/60 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 222/222 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 66 calls · in 4,811,223 · cached 4,458,159 (93% of the input) · out 10,296 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Can you swim?" (target `question`): r1 target_fired [activity×1, mention×1, modal×1, question×1] · r2 target_fired [activity×1, mention×1, modal×1, question×1] · r3 target_fired [activity×1, mention×1, modal×1, question×1]
- "Let's go to the market." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "rm -rf /tmp/quilt" (gap G14): r1 gap_reported [nothing fired; unmapped G14] · r2 gap_reported [nothing fired; unmapped G14] · r3 gap_reported [nothing fired; unmapped G14]
- "The quilt was washed." (target `activity`): r1 target_fired [activity×1, witness×1] · r2 target_fired [activity×1, witness×1] · r3 target_fired [activity×1, witness×1]
- "Yusra has to send the quilt." (target `norm`): r1 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, norm×1, transfer×1, witness×1]

Mismatches: none

## link — held_out

39 cases, 117 records (ok 117; stale prompt 117; stale manifest 72, unstamped 45) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 26 | 78 | 78 | 78 | 78 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 8 | 24 | 0 (false fires) | – | 24 |

- selection: fire cases fired 93/93 · abstain cases false fires 0/24
- fill: exact 93/93 among fires
- stability: pairwise agreement 1.0 (39 cases, 117 pairs), unanimous 39/39
- type check: 117/117 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 570/570 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 117 calls · in 13,055,064 · cached 12,706,408 (97% of the input) · out 26,577 · thinking 31,931 (calls with thought tokens: 66)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine left so that Yusra could sleep." (target `purpose`): r1 target_fired [activity×1, modal×1, motion×1, named-entity×2, purpose×1] · r2 target_fired [activity×1, modal×1, motion×1, named-entity×2, purpose×1] · r3 target_fired [activity×1, modal×1, motion×1, named-entity×2, purpose×1]
- "Yusra laughed because of the rain." (target `oblique`): r1 target_fired [activity×1, named-entity×1, oblique×1, witness×1] · r2 target_fired [activity×1, named-entity×1, oblique×1, witness×1] · r3 target_fired [activity×1, named-entity×1, oblique×1, witness×1]
- "However, the heron flew." (gap G05): r1 gap_reported [motion×1, witness×1; unmapped G05] · r2 gap_reported [motion×1, witness×1; unmapped G05] · r3 gap_reported [motion×1, witness×1; unmapped G05]
- "Teodor was so sure that Lamine left." (target `attitude`): r1 target_fired [attitude×1, extent×1, motion×1, named-entity×2] · r2 target_fired [attitude×1, extent×1, motion×1, named-entity×2] · r3 target_fired [attitude×1, extent×1, motion×1, named-entity×2]
- "If Lamine sings, Yusra leaves." (target `conditional`): r1 target_fired [activity×1, conditional×1, motion×1, named-entity×2] · r2 target_fired [activity×1, conditional×1, motion×1, named-entity×2] · r3 target_fired [activity×1, conditional×1, motion×1, named-entity×2]
- "Lamine was too weak to row." (gap G00): r1 gap_reported [degree×1, named-entity×1; unmapped G00] · r2 gap_reported [degree×1, named-entity×1; unmapped G00] · r3 gap_reported [degree×1, named-entity×1; unmapped G00]
- "Lamine waited while Yusra sang." (target `time-relation`): r1 target_fired [activity×2, named-entity×2, time-relation×1] · r2 target_fired [activity×2, named-entity×2, time-relation×1] · r3 target_fired [activity×2, named-entity×2, time-relation×1]
- "Yusra went to the market to buy a thermos." (target `purpose`): r1 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2] · r2 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2] · r3 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2]

Mismatches: none

## location — held_out

25 cases, 75 records (ok 75; stale prompt 75; stale manifest 27, unstamped 48) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 18 | 54 | 54 | 54 | 54 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 66/66 · abstain cases false fires 0/9
- fill: exact 66/66 among fires
- stability: pairwise agreement 1.0 (25 cases, 75 pairs), unanimous 25/25
- type check: 75/75 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 327/327 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 75 calls · in 5,911,476 · cached 5,650,809 (96% of the input) · out 14,939 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor arrived in 2019." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1] · r2 target_fired [motion×1, named-entity×1, time×1] · r3 target_fired [motion×1, named-entity×1, time×1]
- "Teodor ran across the field." (target `motion`): r1 target_fired [motion×1, named-entity×1, oblique×1, witness×1] · r2 target_fired [motion×1, named-entity×1, oblique×1, witness×1] · r3 target_fired [motion×1, named-entity×1, oblique×1, witness×1]
- "Lamine was modest in his demands." (target `adjective-complement`): r1 target_fired [adjective-complement×1, coref×1, group×1, mention×1, named-entity×1] · r2 target_fired [adjective-complement×1, coref×1, group×1, mention×1, named-entity×1] · r3 target_fired [adjective-complement×1, coref×1, group×1, mention×1, named-entity×1]

Mismatches: none

## locative — held_out

24 cases, 72 records (ok 72; stale prompt 72; stale manifest 24, unstamped 48) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 18 | 54 | 54 | 54 | 54 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 63/63 · abstain cases false fires 0/9
- fill: exact 63/63 among fires
- stability: pairwise agreement 1.0 (24 cases, 72 pairs), unanimous 24/24
- type check: 72/72 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 225/225 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 72 calls · in 5,527,590 · cached 5,271,125 (95% of the input) · out 11,539 · thinking 668 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The meeting is at noon." (target `time`): r1 target_fired [time×1, witness×1] · r2 target_fired [time×1, witness×1] · r3 target_fired [time×1, witness×1]
- "Lamine is in trouble." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "Lamine entered the shed." (target `motion`): r1 target_fired [motion×1, named-entity×1, witness×1] · r2 target_fired [motion×1, named-entity×1, witness×1] · r3 target_fired [motion×1, named-entity×1, witness×1]

Mismatches: none

## manner — held_out

15 cases, 45 records (ok 45; stale prompt 45; stale manifest 6, unstamped 39) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 21 | 21 | 21 | 21 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 33/33 · abstain cases false fires 0/12
- fill: exact 33/33 among fires
- stability: pairwise agreement 1.0 (15 cases, 45 pairs), unanimous 15/15
- type check: 45/45 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 156/156 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 45 calls · in 3,182,892 · cached 3,019,219 (95% of the input) · out 7,081 · thinking 1,990 (calls with thought tokens: 6)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor arrived in 2019." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1] · r2 target_fired [motion×1, named-entity×1, time×1] · r3 target_fired [motion×1, named-entity×1, time×1]
- "Yusra deeply distrusts Lamine." (target `extent`): r1 target_fired [extent×1, named-entity×2, psych×1] · r2 target_fired [extent×1, named-entity×2, psych×1] · r3 target_fired [extent×1, named-entity×2, psych×1]
- "Yusra probably left." (target `hedge`): r1 target_fired [hedge×1, motion×1, named-entity×1] · r2 target_fired [hedge×1, motion×1, named-entity×1] · r3 target_fired [hedge×1, motion×1, named-entity×1]
- "Lamine often laughed." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1] · r2 target_fired [activity×1, frequency×1, named-entity×1] · r3 target_fired [activity×1, frequency×1, named-entity×1]

Mismatches: none

## measure — held_out

37 cases, 111 records (ok 111; stale prompt 111; stale manifest 48, unstamped 63) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 32 | 96 | 96 | 96 | 96 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 102/102 · abstain cases false fires 0/9
- fill: exact 102/102 among fires
- stability: pairwise agreement 1.0 (37 cases, 111 pairs), unanimous 37/37
- type check: 111/111 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 318/318 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 111 calls · in 11,497,752 · cached 10,638,329 (93% of the input) · out 18,847 · thinking 18,255 (calls with thought tokens: 36)
- issues reported by the parser: 4
  - P00 · comparative · r1 "The bridge is more than 200 metres long.": The comparative template says under 'Not this template' both that a comparison against a bare number such as 'more than 200 metres long' uses the measure template and, in another bullet, to report a comparison with a measure as unmapped.
  - P00 · part-whole · r1 "The parcel weighs a pound.": The Not this template section of part-whole and stative-relation state that a measure like 'weighs a pound' has no template yet and should be reported as unmapped (G00), contradicting the measure template which explicitly covers 'weighs <n> <unit>'.
  - P00 · part-whole · r2 "The parcel weighs a pound.": The boundary section of part-whole and stative-relation state that 'weighs a pound' has no template yet (G00), contradicting the measure template which explicitly covers 'weighs <n> <unit>'.
  - P00 · part-whole · r3 "The parcel weighs a pound.": The 'Not this template' section of part-whole and stative-relation states that 'weighs a pound, costs a dollar' has no template yet (G00), contradicting the measure template which explicitly covers 'weighs / costs / measures <n> <unit>'.

Abstain cases (what the parser did, per run):
- "Yusra swept the yard once a week for two years." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1, range×1, witness×1; unmapped G00] · r2 target_fired [activity×1, frequency×1, named-entity×1, range×1, witness×1; unmapped G00] · r3 target_fired [activity×1, frequency×1, named-entity×1, range×1, witness×1; unmapped G00]
- "The stew is too hot." (target `degree`): r1 target_fired [degree×1, witness×1] · r2 target_fired [degree×1, witness×1] · r3 target_fired [degree×1, witness×1]
- "For two weeks, Ilse did not sing." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## modal — held_out

11 cases, 33 records (ok 33; stale prompt 33; stale manifest 9, unstamped 24) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/6
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (11 cases, 33 pairs), unanimous 11/11
- type check: 30/30 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 99/99 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 33 calls · in 2,865,408 · cached 2,698,854 (94% of the input) · out 4,863 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Would you close the window?" (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Yusra has to send the quilt." (target `norm`): r1 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, norm×1, transfer×1, witness×1]

Mismatches: none

## motion — held_out

23 cases, 69 records (ok 69; stale prompt 69; stale manifest 15, unstamped 54) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 11 | 33 | 33 | 33 | 33 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 54/54 · abstain cases false fires 0/15
- fill: exact 54/54 among fires
- stability: pairwise agreement 1.0 (23 cases, 69 pairs), unanimous 23/23
- type check: 69/69 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 198/198 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 69 calls · in 5,146,212 · cached 4,662,409 (91% of the input) · out 9,794 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra came to like the quilt." (target `aspectual`): r1 target_fired [aspectual×1, named-entity×1, psych×1, witness×1] · r2 target_fired [aspectual×1, named-entity×1, psych×1, witness×1] · r3 target_fired [aspectual×1, named-entity×1, psych×1, witness×1]
- "The price fell." (target `change-of-state`): r1 target_fired [change-of-state×1, witness×1] · r2 target_fired [change-of-state×1, witness×1] · r3 target_fired [change-of-state×1, witness×1]
- "Teodor made a trip." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "Lamine handed Teodor an envelope." (target `transfer`): r1 target_fired [named-entity×2, transfer×1, witness×1] · r2 target_fired [named-entity×2, transfer×1, witness×1] · r3 target_fired [named-entity×2, transfer×1, witness×1]
- "Aside from Yusra, the millers left." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## named-entity — held_out

23 cases, 69 records (ok 69; stale prompt 69; stale manifest 66, unstamped 3) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 23 | 69 | 69 | 69 | 69 |

- selection: fire cases fired 69/69 · abstain cases false fires 0/0
- fill: exact 69/69 among fires
- stability: pairwise agreement 1.0 (23 cases, 69 pairs), unanimous 23/23
- type check: 69/69 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 165/165 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 69 calls · in 7,875,993 · cached 7,374,274 (94% of the input) · out 9,891 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Mismatches: none

## negation — held_out

8 cases, 23 records (ok 23; stale prompt 23; stale manifest 20, unstamped 3) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 6 | 17 | 17 | 17 | 17 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 17/17 · abstain cases false fires 0/6
- fill: exact 17/17 among fires
- stability: pairwise agreement 1.0 (8 cases, 22 pairs), unanimous 8/8
- type check: 23/23 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 71/71 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 23 calls · in 2,679,788 · cached 2,248,544 (84% of the input) · out 3,719 · thinking 3,240 (calls with thought tokens: 8)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor did not mend the ladder in exchange for a loaf." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "For two weeks, Ilse did not sing." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## norm — held_out

32 cases, 96 records (ok 96; stale prompt 96; stale manifest 0, unstamped 96) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 25 | 75 | 75 | 75 | 75 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 81/81 · abstain cases false fires 0/15
- fill: exact 81/81 among fires
- stability: pairwise agreement 1.0 (32 cases, 96 pairs), unanimous 32/32
- type check: 96/96 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 366/366 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 96 calls · in 7,303,863 · cached 7,033,734 (96% of the input) · out 17,285 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: 1
  - P00 · modal · r3 "Ottoline may leave.": The modal 'may' on an agentive verb ('Ottoline may leave') is ambiguous between permission (`norm`) and epistemic possibility (`modal`), and the sentence provides no context to decide the reading.

Abstain cases (what the parser did, per run):
- "Ottoline permitted Lamine to leave." (target `causative`): r1 target_fired [causative×1, motion×1, named-entity×2] · r2 target_fired [causative×1, motion×1, named-entity×2] · r3 target_fired [causative×1, motion×1, named-entity×2]
- "Ottoline must be hungry." (target `modal`): r1 target_fired [copular×1, modal×1, named-entity×1] · r2 target_fired [copular×1, modal×1, named-entity×1] · r3 target_fired [copular×1, modal×1, named-entity×1]
- "Lamine can swim." (target `modal`): r1 target_fired [activity×1, modal×1, named-entity×1] · r2 target_fired [activity×1, modal×1, named-entity×1] · r3 target_fired [activity×1, modal×1, named-entity×1]
- "This spindle is illegal." (target `copular`): r1 target_fired [copular×1, witness×1] · r2 target_fired [copular×1, witness×1] · r3 target_fired [copular×1, witness×1]
- "Teodor was allowed inside the shed." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## oblique — held_out

49 cases, 147 records (ok 147; stale prompt 147; stale manifest 72, unstamped 75) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 29 | 87 | 87 | 87 | 87 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 6 | 18 | 18 | 18 | 18 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 12 | 36 | 0 (false fires) | – | 36 |

- selection: fire cases fired 111/111 · abstain cases false fires 0/36
- fill: exact 111/111 among fires
- stability: pairwise agreement 1.0 (49 cases, 147 pairs), unanimous 49/49
- type check: 144/144 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 594/594 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 147 calls · in 14,195,145 · cached 13,832,635 (97% of the input) · out 28,214 · thinking 18,340 (calls with thought tokens: 30)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor arrived in 2019." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1] · r2 target_fired [motion×1, named-entity×1, time×1] · r3 target_fired [motion×1, named-entity×1, time×1]
- "Lamine's rent rose 5 percent compared to 3 percent." (gap G00): r1 gap_reported [change-of-state×1, measure×1, named-entity×1, witness×1; unmapped G00] · r2 gap_reported [change-of-state×1, measure×1, named-entity×1, witness×1; unmapped G00] · r3 gap_reported [change-of-state×1, measure×1, named-entity×1, witness×1; unmapped G00]
- "The shed is narrow compared with the stable." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Lamine sang instead of Yusra." (gap G00): r1 gap_reported [activity×1, named-entity×2; unmapped G00] · r2 gap_reported [activity×1, named-entity×2; unmapped G00] · r3 gap_reported [activity×1, named-entity×2; unmapped G00]
- "Ines ate bread, along with cheese." (target `activity`): r1 target_fired [activity×2, named-entity×1] · r2 target_fired [activity×2, named-entity×1] · r3 target_fired [activity×2, named-entity×1]
- "Yusra left after the audit." (target `time-relation`): r1 target_fired [motion×1, named-entity×1, time-relation×1, witness×1] · r2 target_fired [motion×1, named-entity×1, time-relation×1, witness×1] · r3 target_fired [motion×1, named-entity×1, time-relation×1, witness×1]
- "Lamine entered the shed." (target `motion`): r1 target_fired [motion×1, named-entity×1, witness×1] · r2 target_fired [motion×1, named-entity×1, witness×1] · r3 target_fired [motion×1, named-entity×1, witness×1]
- "The quilt was washed by Yusra." (target `activity`): r1 target_fired [activity×1, named-entity×1, witness×1] · r2 target_fired [activity×1, named-entity×1, witness×1] · r3 target_fired [activity×1, named-entity×1, witness×1]
- "Teodor is taller than Yusra." (target `comparative`): r1 target_fired [comparative×1, named-entity×2] · r2 target_fired [comparative×1, named-entity×2] · r3 target_fired [comparative×1, named-entity×2]
- "Corvin is the youngest carpenter from Aldmoor." (target `superlative`): r1 target_fired [locative×1, named-entity×2, superlative×1] · r2 target_fired [locative×1, named-entity×2, superlative×1] · r3 target_fired [locative×1, named-entity×2, superlative×1]
- "Lamine is the shipwright on the crew." (target `identity`): r1 target_fired [identity×1, named-entity×1, postmodifier×1, witness×2] · r2 target_fired [identity×1, named-entity×1, postmodifier×1, witness×2] · r3 target_fired [identity×1, named-entity×1, postmodifier×1, witness×2]
- "The ruling is a first step toward recovery." (gap G00): r1 gap_reported [superlative×1, witness×1; unmapped G00] · r2 gap_reported [superlative×1, witness×1; unmapped G00] · r3 gap_reported [superlative×1, witness×1; unmapped G00]

Mismatches: none

## part-whole — held_out

24 cases, 72 records (ok 72; stale prompt 72; stale manifest 18, unstamped 54) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 20 | 60 | 60 | 60 | 60 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 63/63 · abstain cases false fires 0/9
- fill: exact 63/63 among fires
- stability: pairwise agreement 1.0 (24 cases, 72 pairs), unanimous 24/24
- type check: 72/72 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 318/318 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 72 calls · in 6,205,185 · cached 5,904,184 (95% of the input) · out 15,180 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The box contains a letter." (target `locative`): r1 target_fired [locative×1, witness×2] · r2 target_fired [locative×1, witness×2] · r3 target_fired [locative×1, witness×2]
- "Half of the loaf is stale." (target `portion`): r1 target_fired [copular×1, portion×1, witness×1] · r2 target_fired [copular×1, portion×1, witness×1] · r3 target_fired [copular×1, portion×1, witness×1]
- "Lamine had a ladder." (target `possession`): r1 target_fired [named-entity×1, possession×1, witness×1] · r2 target_fired [named-entity×1, possession×1, witness×1] · r3 target_fired [named-entity×1, possession×1, witness×1]

Mismatches: none

## particle — held_out

3 cases, 9 records (ok 9; stale prompt 9; stale manifest 9, unstamped 0) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 3 | 9 | 9 | 9 | 9 |

- selection: fire cases fired 9/9 · abstain cases false fires 0/0
- fill: exact 9/9 among fires
- stability: pairwise agreement 1.0 (3 cases, 9 pairs), unanimous 3/3
- type check: 9/9 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 27/27 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 9 calls · in 965,538 · cached 841,860 (87% of the input) · out 1,251 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Mismatches: none

## perception — held_out

12 cases, 36 records (ok 36; stale prompt 36; stale manifest 3, unstamped 33) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 5 | 15 | 15 | 15 | 15 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/9
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 114/114 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 2,270,190 · cached 2,087,505 (92% of the input) · out 5,605 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra saw the point." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]
- "Teodor felt tired." (target `sensation`): r1 target_fired [named-entity×1, sensation×1] · r2 target_fired [named-entity×1, sensation×1] · r3 target_fired [named-entity×1, sensation×1]
- "Yusra fears the ferret." (target `psych`): r1 target_fired [named-entity×1, psych×1, witness×1] · r2 target_fired [named-entity×1, psych×1, witness×1] · r3 target_fired [named-entity×1, psych×1, witness×1]

Mismatches: none

## portion — held_out

28 cases, 84 records (ok 84; stale prompt 84; stale manifest 3, unstamped 81) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 15 | 45 | 45 | 45 | 45 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 11 | 33 | 0 (false fires) | – | 33 |

- selection: fire cases fired 51/51 · abstain cases false fires 0/33
- fill: exact 51/51 among fires
- stability: pairwise agreement 1.0 (28 cases, 84 pairs), unanimous 28/28
- type check: 84/84 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 333/333 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 84 calls · in 7,519,611 · cached 7,255,630 (96% of the input) · out 15,883 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra's ferrets slept." (target `group`): r1 target_fired [activity×1, distribution×1, group×1, named-entity×1] · r2 target_fired [activity×1, distribution×1, group×1, named-entity×1] · r3 target_fired [activity×1, distribution×1, group×1, named-entity×1]
- "The price fell by 8 percent." (target `measure`): r1 target_fired [change-of-state×1, measure×1, witness×1] · r2 target_fired [change-of-state×1, measure×1, witness×1] · r3 target_fired [change-of-state×1, measure×1, witness×1]
- "Yusra drank a cup of tea." (target `measure`): r1 target_fired [activity×1, measure×1, named-entity×1, witness×1] · r2 target_fired [activity×1, measure×1, named-entity×1, witness×1] · r3 target_fired [activity×1, measure×1, named-entity×1, witness×1]
- "Every ferret slept." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "None of the ferrets slept." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "One of the weavers laughed." (target `part-whole`): r1 target_fired [activity×1, group×1, part-whole×1, witness×1] · r2 target_fired [activity×1, group×1, part-whole×1, witness×1] · r3 target_fired [activity×1, group×1, part-whole×1, witness×1]
- "Lamine drank a lot of water." (target `witness`): r1 target_fired [activity×1, named-entity×1, witness×1] · r2 target_fired [activity×1, named-entity×1, witness×1] · r3 target_fired [activity×1, named-entity×1, witness×1]
- "Lamine is a member of the guild." (target `part-whole`): r1 target_fired [named-entity×1, part-whole×1, witness×1] · r2 target_fired [named-entity×1, part-whole×1, witness×1] · r3 target_fired [named-entity×1, part-whole×1, witness×1]
- "All of the ferrets slept." (target `group`): r1 target_fired [activity×1, distribution×1, group×1] · r2 target_fired [activity×1, distribution×1, group×1] · r3 target_fired [activity×1, distribution×1, group×1]
- "Ottoline is one of the oldest glaziers." (target `superlative`): r1 target_fired [named-entity×1, superlative×1] · r2 target_fired [named-entity×1, superlative×1] · r3 target_fired [named-entity×1, superlative×1]
- "The ferrets slept." (target `group`): r1 target_fired [activity×1, distribution×1, group×1] · r2 target_fired [activity×1, distribution×1, group×1] · r3 target_fired [activity×1, distribution×1, group×1]

Mismatches: none

## possession — held_out

16 cases, 48 records (ok 48; stale prompt 48; stale manifest 15, unstamped 33) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 5 | 15 | 15 | 15 | 15 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 33/33 · abstain cases false fires 0/15
- fill: exact 33/33 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 48/48 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 168/168 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 3,931,956 · cached 3,820,919 (97% of the input) · out 8,420 · thinking 5,829 (calls with thought tokens: 12)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor bought the spindle from Yusra." (target `acquisition`): r1 target_fired [acquisition×1, named-entity×2, witness×1] · r2 target_fired [acquisition×1, named-entity×2, witness×1] · r3 target_fired [acquisition×1, named-entity×2, witness×1]
- "Yusra has sent the quilt." (target `transfer`): r1 target_fired [named-entity×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, transfer×1, witness×1]
- "Ottoline has a brother." (target `stative-relation`): r1 target_fired [named-entity×1, stative-relation×1, witness×1] · r2 target_fired [named-entity×1, stative-relation×1, witness×1] · r3 target_fired [named-entity×1, stative-relation×1, witness×1]
- "Ines kept the ferret in the barn." (target `aspectual`): r1 target_fired [aspectual×1, locative×1, named-entity×1, witness×2] · r2 target_fired [aspectual×1, locative×1, named-entity×1, witness×2] · r3 target_fired [aspectual×1, locative×1, named-entity×1, witness×2]
- "Yusra has to send the quilt." (target `norm`): r1 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, norm×1, transfer×1, witness×1]

Mismatches: none

## postmodifier — held_out

50 cases, 150 records (ok 150; stale prompt 150; stale manifest 120, unstamped 30) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 33 | 99 | 99 | 96 | 96 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| abstain | 12 | 36 | 0 (false fires) | – | 36 |

- selection: fire cases fired 114/114 · abstain cases false fires 0/36
- fill: exact 111/114 among fires
- stability: pairwise agreement 1.0 (50 cases, 150 pairs), unanimous 50/50
- type check: 147/147 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 747/747 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 150 calls · in 17,782,146 · cached 16,810,389 (95% of the input) · out 36,150 · thinking 56,860 (calls with thought tokens: 87)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor voted against the plan." (target `oblique`): r1 target_fired [activity×1, named-entity×1, oblique×1, witness×1] · r2 target_fired [activity×1, named-entity×1, oblique×1, witness×1] · r3 target_fired [activity×1, named-entity×1, oblique×1, witness×1]
- "Corvisia is a genus of aquatic beetles." (target `copular`): r1 target_fired [copular×1, named-entity×1] · r2 target_fired [copular×1, named-entity×1] · r3 target_fired [copular×1, named-entity×1]
- "The ferret in the barn slept." (target `locative`): r1 target_fired [activity×1, locative×1, witness×2] · r2 target_fired [activity×1, locative×1, witness×2] · r3 target_fired [activity×1, locative×1, witness×2]
- "Yusra drank a cup of tea." (target `measure`): r1 target_fired [activity×1, measure×1, named-entity×1, witness×1] · r2 target_fired [activity×1, measure×1, named-entity×1, witness×1] · r3 target_fired [activity×1, measure×1, named-entity×1, witness×1]
- "Marenthia is a genus of water ferns." (target `copular`): r1 target_fired [copular×1, named-entity×1] · r2 target_fired [copular×1, named-entity×1] · r3 target_fired [copular×1, named-entity×1]
- "Teodor was charged with conspiracy to burn the mill." (gap G00): r1 gap_reported [activity×1, named-entity×1, oblique×1; unmapped G00] · r2 gap_reported [activity×1, named-entity×1, oblique×1; unmapped G00] · r3 gap_reported [activity×1, named-entity×1, oblique×1; unmapped G00]
- "There was no sign that the ferret escaped." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Ottoline wants evidence that Bram mended the gate." (gap G00): r1 gap_reported [named-entity×2, psych×1; unmapped G00] · r2 gap_reported [named-entity×2, psych×1; unmapped G00] · r3 gap_reported [named-entity×2, psych×1; unmapped G00]
- "The report that Bram read was untrue." (target `activity`): r1 target_fired [activity×1, copular×1, named-entity×1, witness×1] · r2 target_fired [activity×1, copular×1, named-entity×1, witness×1] · r3 target_fired [activity×1, copular×1, named-entity×1, witness×1]
- "Lamine was the last to speak." (target `superlative`): r1 target_fired [activity×1, named-entity×1, superlative×1] · r2 target_fired [activity×1, named-entity×1, superlative×1] · r3 target_fired [activity×1, named-entity×1, superlative×1]
- "Lamine washed the quilt of Teodor." (target `witness`): r1 target_fired [activity×1, named-entity×2, witness×1] · r2 target_fired [activity×1, named-entity×2, witness×1] · r3 target_fired [activity×1, named-entity×2, witness×1]
- "Yusra went to the market to buy a thermos." (target `purpose`): r1 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2] · r2 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2] · r3 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2]

Mismatches:
- positive · "The story that they are giants is untrue." · r1: atoms differ · only expected: `That/And/(Member sk_they_* giant)`, `That/And/Implication/(Member $x giant)`, `That/And/Implication/(PartOf $x sk_they_*)` · only parse: `That/(Member sk_they_* giant)` · kinds: core-link, relation
- positive · "The story that they are giants is untrue." · r2: atoms differ · only expected: `That/And/(Member sk_they_* giant)`, `That/And/Implication/(Member $x giant)`, `That/And/Implication/(PartOf $x sk_they_*)` · only parse: `That/(Member sk_they_* giant)` · kinds: core-link, relation
- positive · "The story that they are giants is untrue." · r3: atoms differ · only expected: `That/And/(Member sk_they_* giant)`, `That/And/Implication/(Member $x giant)`, `That/And/Implication/(PartOf $x sk_they_*)` · only parse: `That/(Member sk_they_* giant)` · kinds: core-link, relation

## psych — held_out

16 cases, 48 records (ok 48; stale prompt 48; stale manifest 9, unstamped 39) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/9
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 48/48 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 153/153 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 3,222,435 · cached 3,122,803 (97% of the input) · out 7,691 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: 2
  - P01 · psych · r2 "Teodor was frightened.": Both psych (agentless passive '<experiencer> was V-ed') and copular (adjectival participle '<subject> was <ADJ>') apply to 'Teodor was frightened'.
  - P01 · psych · r3 "Teodor was frightened.": Both psych (as an agentless passive `<experiencer> was V-ed` of frighten) and copular (as a past copular predication with the participial adjective frightened) seem to apply to 'Teodor was frightened'.

Abstain cases (what the parser did, per run):
- "Ottoline is afraid of the ferret." (target `adjective-complement`): r1 target_fired [adjective-complement×1, named-entity×1, witness×1] · r2 target_fired [adjective-complement×1, named-entity×1, witness×1] · r3 target_fired [adjective-complement×1, named-entity×1, witness×1]
- "Yusra fears that Lamine sold the spindle." (target `attitude`): r1 target_fired [attitude×1, named-entity×2, transfer×1, witness×1] · r2 target_fired [attitude×1, named-entity×2, transfer×1, witness×1] · r3 target_fired [attitude×1, named-entity×2, transfer×1, witness×1]
- "Teodor heard the news." (target `perception`): r1 target_fired [named-entity×1, perception×1, witness×1] · r2 target_fired [named-entity×1, perception×1, witness×1] · r3 target_fired [named-entity×1, perception×1, witness×1]

Mismatches: none

## purpose — held_out

18 cases, 54 records (ok 54; stale prompt 54; stale manifest 24, unstamped 30) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| scoped | 5 | 15 | 15 | 15 | 15 |
| abstain | 5 | 15 | 0 (false fires) | – | 12 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/15
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (18 cases, 54 pairs), unanimous 18/18
- type check: 54/54 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 267/267 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 54 calls · in 4,710,600 · cached 4,599,828 (98% of the input) · out 12,152 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine decided to leave." (target `attitude`): r1 target_fired [attitude×1, motion×1, named-entity×1] · r2 target_fired [attitude×1, motion×1, named-entity×1] · r3 target_fired [attitude×1, motion×1, named-entity×1]
- "Ottoline sang, so the ferret left." (target `link`): r1 target_fired [activity×1, link×1, motion×1, named-entity×1, witness×1] · r2 target_fired [activity×1, link×1, motion×1, named-entity×1, witness×1] · r3 target_fired [activity×1, link×1, motion×1, named-entity×1, witness×1]
- "Teodor woke to find the gate open." (target `time-relation`): r1 target_missed [change-of-state×1, named-entity×1; unmapped G06] · r2 target_missed [change-of-state×1, named-entity×1; unmapped G06] · r3 target_missed [change-of-state×1, named-entity×1; unmapped G06]
- "Ottoline refused to sing." (target `control`): r1 target_fired [activity×1, control×1, named-entity×1] · r2 target_fired [activity×1, control×1, named-entity×1] · r3 target_fired [activity×1, control×1, named-entity×1]
- "Yusra is too tired to sing." (gap G00): r1 gap_reported [degree×1, named-entity×1; unmapped G00] · r2 gap_reported [degree×1, named-entity×1; unmapped G00] · r3 gap_reported [degree×1, named-entity×1; unmapped G00]

Mismatches:
- abstain · "Teodor woke to find the gate open." · r1: target_missed · fired: change-of-state×1, named-entity×1
- abstain · "Teodor woke to find the gate open." · r2: target_missed · fired: change-of-state×1, named-entity×1
- abstain · "Teodor woke to find the gate open." · r3: target_missed · fired: change-of-state×1, named-entity×1

## question — held_out

11 cases, 33 records (ok 33; stale prompt 33; stale manifest 33, unstamped 0) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 10 | 30 | 30 | 30 | 30 |
| abstain | 1 | 3 | 0 (false fires) | – | 3 |

- selection: fire cases fired 30/30 · abstain cases false fires 0/3
- fill: exact 30/30 among fires
- stability: pairwise agreement 1.0 (11 cases, 33 pairs), unanimous 11/11
- type check: 33/33 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 141/141 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 33 calls · in 4,011,498 · cached 3,936,239 (98% of the input) · out 5,925 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra asked who mended the barn." (target `communication`): r1 target_fired [communication×1, named-entity×1; unmapped G00] · r2 target_fired [communication×1, named-entity×1; unmapped G00] · r3 target_fired [communication×1, named-entity×1; unmapped G00]

Mismatches: none

## reciprocal — held_out

12 cases, 36 records (ok 36; stale prompt 36; stale manifest 36, unstamped 0) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 6 | 18 | 18 | 18 | 18 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 5 | 15 | 0 (false fires) | – | 12 |

- selection: fire cases fired 21/21 · abstain cases false fires 0/15
- fill: exact 21/21 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 126/126 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 4,582,860 · cached 4,498,355 (98% of the input) · out 6,615 · thinking 10,763 (calls with thought tokens: 24)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra and Teodor hugged each other." (target `activity`): r1 target_fired [activity×2, named-entity×2] · r2 target_fired [activity×2, named-entity×2] · r3 target_fired [activity×2, named-entity×2]
- "The ladder is different." (target `copular`): r1 target_fired [copular×1, witness×1] · r2 target_fired [copular×1, witness×1] · r3 target_fired [copular×1, witness×1]
- "Yusra and Teodor are friends." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "The herons quarrelled." (target `group`): r1 target_fired [activity×1, group×1] · r2 target_fired [activity×1, group×1] · r3 target_fired [activity×1, group×1]
- "Yusra and Teodor quarrelled." (target `conjoined`): r1 target_missed [named-entity×2; unmapped G00] · r2 target_missed [named-entity×2; unmapped G00] · r3 target_missed [named-entity×2; unmapped G00]

Mismatches:
- abstain · "Yusra and Teodor quarrelled." · r1: target_missed · fired: named-entity×2
- abstain · "Yusra and Teodor quarrelled." · r2: target_missed · fired: named-entity×2
- abstain · "Yusra and Teodor quarrelled." · r3: target_missed · fired: named-entity×2

## revision — held_out

14 cases, 28 records (ok 28; stale prompt 28; stale manifest 28, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 11 | 22 | 22 | 22 | 22 |
| contrast | 1 | 2 | 2 | 2 | 2 |
| abstain | 2 | 4 | 0 (false fires) | – | 4 |

- selection: fire cases fired 24/24 · abstain cases false fires 0/4
- fill: exact 24/24 among fires
- stability: pairwise agreement 1.0 (14 cases, 14 pairs), unanimous 14/14
- type check: 28/28 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): revision-open 4, strength-not-stated 2
  - r1 "No, it is in the larder.": revision-open: revision s2.v1 names @s1.l1 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states; revision-open: revision s2.v2 names @s1.l2 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states
  - r2 "No, it is in the larder.": revision-open: revision s2.v1 names @s1.l1 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states; revision-open: revision s2.v2 names @s1.l2 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states
  - r1 "That is not right.": strength-not-stated: hedge s1.s1 holds at strength 0.9 and revision s2.v1 writes only its term (slot target): no statement carries that strength
  - r2 "That is not right.": strength-not-stated: hedge s1.s1 holds at strength 0.9 and revision s2.v1 writes only its term (slot target): no statement carries that strength
- spans: 98/98 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 28 calls · in 3,851,288 · cached 3,754,109 (97% of the input) · out 5,174 · thinking 15,759 (calls with thought tokens: 28)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "I meant that the hall costs nothing." (gap G11): r1 gap_reported [nothing fired; unmapped G11] · r2 gap_reported [nothing fired; unmapped G11]
- "It was not dry." (target `negation`): r1 target_fired [copular×1, coref×1, mention×1, negation×1] · r2 target_fired [copular×1, coref×1, mention×1, negation×1]

Mismatches: none

## sensation — held_out

8 cases, 24 records (ok 24; stale prompt 24; stale manifest 0, unstamped 24) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 5 | 15 | 15 | 15 | 15 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 18/18 · abstain cases false fires 0/6
- fill: exact 18/18 among fires
- stability: pairwise agreement 1.0 (8 cases, 24 pairs), unanimous 8/8
- type check: 24/24 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 54/54 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 24 calls · in 2,008,578 · cached 1,877,759 (93% of the input) · out 2,729 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The wall feels cold." (target `evidential`): r1 target_fired [copular×1, evidential×1, witness×1] · r2 target_fired [copular×1, evidential×1, witness×1] · r3 target_fired [copular×1, evidential×1, witness×1]
- "Yusra is tired." (target `copular`): r1 target_fired [copular×1, named-entity×1] · r2 target_fired [copular×1, named-entity×1] · r3 target_fired [copular×1, named-entity×1]

Mismatches: none

## stative-relation — held_out

42 cases, 126 records (ok 126; stale prompt 126; stale manifest 63, unstamped 63) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 35 | 105 | 105 | 105 | 105 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 111/111 · abstain cases false fires 0/15
- fill: exact 111/111 among fires
- stability: pairwise agreement 1.0 (42 cases, 126 pairs), unanimous 42/42
- type check: 126/126 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 429/429 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 126 calls · in 12,313,101 · cached 11,760,209 (96% of the input) · out 21,509 · thinking 4,714 (calls with thought tokens: 12)
- issues reported by the parser: 3
  - P00 · part-whole · r1 "The parcel weighs a pound.": The boundary notes of part-whole and stative-relation state that 'weighs a pound' has no template yet (G00), contradicting the measure template which explicitly covers 'weighs <n> <unit>'.
  - P00 · part-whole / stative-relation · r2 "The parcel weighs a pound.": The boundary notes of part-whole and stative-relation state that 'weighs a pound' has no template yet (G00), contradicting the measure template which explicitly covers 'weighs <n> <unit>'.
  - P00 · part-whole · r3 "The parcel weighs a pound.": The boundary of part-whole says 'weighs a pound, costs a dollar: a measure, no template yet (G00)', which contradicts the measure template that covers it.

Abstain cases (what the parser did, per run):
- "Ottoline owns the quilt." (target `possession`): r1 target_fired [named-entity×1, possession×1, witness×1] · r2 target_fired [named-entity×1, possession×1, witness×1] · r3 target_fired [named-entity×1, possession×1, witness×1]
- "The box contains a letter." (target `locative`): r1 target_fired [locative×1, witness×2] · r2 target_fired [locative×1, witness×2] · r3 target_fired [locative×1, witness×2]
- "The parcel weighs a pound." (target `measure`): r1 target_fired [measure×1, witness×1] · r2 target_fired [measure×1, witness×1] · r3 target_fired [measure×1, witness×1]
- "Yusra fears the ferret." (target `psych`): r1 target_fired [named-entity×1, psych×1, witness×1] · r2 target_fired [named-entity×1, psych×1, witness×1] · r3 target_fired [named-entity×1, psych×1, witness×1]
- "Yusra needs to rest." (target `norm`): r1 target_fired [activity×1, named-entity×1, norm×1] · r2 target_fired [activity×1, named-entity×1, norm×1] · r3 target_fired [activity×1, named-entity×1, norm×1]

Mismatches: none

## superlative — held_out

36 cases, 108 records (ok 108; stale prompt 108; stale manifest 63, unstamped 45) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 29 | 87 | 87 | 87 | 87 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 93/93 · abstain cases false fires 0/15
- fill: exact 93/93 among fires
- stability: pairwise agreement 1.0 (36 cases, 108 pairs), unanimous 36/36
- type check: 108/108 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 369/369 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 108 calls · in 9,720,180 · cached 9,426,200 (97% of the input) · out 20,179 · thinking 1,941 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra runs fastest." (gap G00): r1 gap_reported [habitual×1, motion×1, named-entity×1; unmapped G00] · r2 gap_reported [habitual×1, motion×1, named-entity×1; unmapped G00] · r3 gap_reported [habitual×1, motion×1, named-entity×1; unmapped G00]
- "Teodor was the finest glazier of his era." (gap G00): r1 gap_reported [copular×1, named-entity×1; unmapped G00] · r2 gap_reported [copular×1, named-entity×1; unmapped G00] · r3 gap_reported [copular×1, named-entity×1; unmapped G00]
- "Teodor is taller than Yusra." (target `comparative`): r1 target_fired [comparative×1, named-entity×2] · r2 target_fired [comparative×1, named-entity×2] · r3 target_fired [comparative×1, named-entity×2]
- "Most ferrets slept." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "Teodor is the tallest." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## time — held_out

72 cases, 216 records (ok 216; stale prompt 216; stale manifest 126, unstamped 90) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 54 | 162 | 162 | 162 | 162 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 8 | 24 | 24 | 24 | 24 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 7 | 21 | 0 (false fires) | – | 21 |

- selection: fire cases fired 195/195 · abstain cases false fires 0/21
- fill: exact 195/195 among fires
- stability: pairwise agreement 0.986 (72 cases, 216 pairs), unanimous 71/72
- type check: 216/216 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): content-unaccounted 2
  - r1 "The audit took place on Monday.": content-unaccounted: 'took', 'place': outside every span, neither parsed nor reported
  - r3 "The audit took place on Monday.": content-unaccounted: 'took', 'place': outside every span, neither parsed nor reported
- spans: 765/765 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 216 calls · in 22,425,681 · cached 21,449,560 (96% of the input) · out 37,748 · thinking 32,211 (calls with thought tokens: 75)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Ines left immediately after the audit." (target `time-relation`): r1 target_fired [motion×1, named-entity×1, time-relation×1, witness×1; unmapped G02] · r2 target_fired [motion×1, named-entity×1, time-relation×1, witness×1; unmapped G02] · r3 target_fired [motion×1, named-entity×1, time-relation×1, witness×1; unmapped G02]
- "Teodor reads every day." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1] · r2 target_fired [activity×1, frequency×1, named-entity×1] · r3 target_fired [activity×1, frequency×1, named-entity×1]
- "Yusra rang the bell early." (target `manner`): r1 target_fired [activity×1, manner×1, named-entity×1, witness×1] · r2 target_fired [activity×1, manner×1, named-entity×1, witness×1] · r3 target_fired [activity×1, manner×1, named-entity×1, witness×1]
- "Lamine left after the audit." (target `time-relation`): r1 target_fired [motion×1, named-entity×1, time-relation×1, witness×1] · r2 target_fired [motion×1, named-entity×1, time-relation×1, witness×1] · r3 target_fired [motion×1, named-entity×1, time-relation×1, witness×1]
- "A heron in mid dive was fishing." (target `postmodifier`): r1 target_fired [activity×1, postmodifier×1, witness×1] · r2 target_fired [activity×1, postmodifier×1, witness×1] · r3 target_fired [activity×1, postmodifier×1, witness×1]
- "Lamine waited at the market." (target `location`): r1 target_fired [activity×1, location×1, named-entity×1, witness×1] · r2 target_fired [activity×1, location×1, named-entity×1, witness×1] · r3 target_fired [activity×1, location×1, named-entity×1, witness×1]
- "Yusra has since moved." (gap G02): r1 gap_reported [motion×1, named-entity×1; unmapped G02] · r2 gap_reported [motion×1, named-entity×1; unmapped G02] · r3 gap_reported [motion×1, named-entity×1; unmapped G02]

Mismatches: none

## time-relation — held_out

45 cases, 135 records (ok 135; stale prompt 135; stale manifest 42, unstamped 93) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 36 | 108 | 108 | 108 | 108 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 123/123 · abstain cases false fires 0/12
- fill: exact 123/123 among fires
- stability: pairwise agreement 1.0 (45 cases, 135 pairs), unanimous 45/45
- type check: 135/135 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 645/645 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 135 calls · in 11,460,105 · cached 10,965,962 (96% of the input) · out 30,235 · thinking 11,699 (calls with thought tokens: 21)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor will leave tomorrow." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1] · r2 target_fired [motion×1, named-entity×1, time×1] · r3 target_fired [motion×1, named-entity×1, time×1]
- "Teodor was a miller then." (gap G02): r1 gap_reported [copular×1, named-entity×1; unmapped G02] · r2 gap_reported [copular×1, named-entity×1; unmapped G02] · r3 gap_reported [copular×1, named-entity×1; unmapped G02]
- "Since the ferret slept, Yusra sang." (target `link`): r1 target_fired [activity×2, link×1, named-entity×1, witness×1] · r2 target_fired [activity×2, link×1, named-entity×1, witness×1] · r3 target_fired [activity×2, link×1, named-entity×1, witness×1]
- "Whenever Yusra sang, the ferret hid." (target `frequency`): r1 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r2 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r3 target_fired [activity×2, frequency×1, named-entity×1, witness×1]

Mismatches: none

## transfer — held_out

12 cases, 36 records (ok 36; stale prompt 36; stale manifest 3, unstamped 33) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 5 | 15 | 15 | 15 | 15 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 27/27 · abstain cases false fires 0/9
- fill: exact 27/27 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 132/132 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 2,167,686 · cached 2,039,450 (94% of the input) · out 5,984 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine paid Yusra a visit." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "Yusra gave up." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "Teodor told Ottoline the news." (target `communication`): r1 target_fired [communication×1, named-entity×2, witness×1] · r2 target_fired [communication×1, named-entity×2, witness×1] · r3 target_fired [communication×1, named-entity×2, witness×1]

Mismatches: none

## wh — held_out

13 cases, 39 records (ok 39; stale prompt 39; stale manifest 39, unstamped 0) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 13 | 39 | 39 | 39 | 39 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/0
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (13 cases, 39 pairs), unanimous 13/13
- type check: 39/39 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 168/168 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 39 calls · in 4,759,575 · cached 4,542,510 (95% of the input) · out 6,980 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Mismatches: none

## witness — held_out

20 cases, 60 records (ok 60; stale prompt 60; stale manifest 51, unstamped 9) · gemini-4-argon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 19 | 57 | 57 | 57 | 57 |
| abstain | 1 | 3 | 0 (false fires) | – | 3 |

- selection: fire cases fired 57/57 · abstain cases false fires 0/3
- fill: exact 57/57 among fires
- stability: pairwise agreement 1.0 (20 cases, 60 pairs), unanimous 20/20
- type check: 60/60 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 195/195 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 60 calls · in 6,397,149 · cached 6,037,768 (94% of the input) · out 9,555 · thinking 0 (calls with thought tokens: 0)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine chased a suspected thief." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none
