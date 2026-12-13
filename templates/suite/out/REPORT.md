# Suite report

prompt `templates/generated/PROMPT_CATALOG.txt` (body sha256 c433a64f5e572310) · manifest d73193216e97 · type check: ran

## Catalog checks

2007 examples checked; findings: 0

Sentences two templates claim with the same expected atoms (composition, fine):
- "Ottoline bought the quilt for forty euros." — acquisition, measure
- "Lamine danced with Yusra." — activity, adjunct
- "The mill remained closed." — aspectual, copular
- "Teodor seems tired." — copular, evidential
- "Yusra deeply distrusts Lamine." — extent, psych
- "Teodor ran across the field." — motion, oblique

tested phrases: 340 held against the prompt — 105 recorded as standing in it (suite/prompt_phrases.json: 96 to word differently, 9 accepted)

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

53 cases, 159 records (ok 159; stale prompt 147; stale manifest 108, unstamped 51) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 40 | 120 | 120 | 120 | 120 |
| contrast | 3 | 9 | 9 | 9 | 9 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 147/147 · abstain cases false fires 0/12
- fill: exact 147/147 among fires
- stability: pairwise agreement 1.0 (53 cases, 159 pairs), unanimous 53/53
- type check: 159/159 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): content-unaccounted 5
  - r2 "Teodor washed the quilt, as well as the rug.": content-unaccounted: 'as', 'well', 'as': outside every span, neither parsed nor reported
  - r3 "Teodor washed the quilt, as well as the rug.": content-unaccounted: 'as', 'well', 'as': outside every span, neither parsed nor reported
  - r1 "Yusra cleaned the shed in addition to the barn.": content-unaccounted: 'addition': outside every span, neither parsed nor reported
  - r2 "Yusra cleaned the shed in addition to the barn.": content-unaccounted: 'addition': outside every span, neither parsed nor reported
  - r3 "Yusra cleaned the shed in addition to the barn.": content-unaccounted: 'addition': outside every span, neither parsed nor reported
- spans: 483/483 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 159 calls · in 16,935,138 · cached 16,079,056 (95% of the input) · out 25,608 · thinking 23,453 (calls with thought tokens: 51)
- issues reported by the parser: 3
  - P00 · acquisition · r1 "Corvin took a stroll.": The Lemmas and symbols section and the acquisition boundary instruct to parse a light verb with an event noun as one surface symbol using the activity template, whereas a negative example under acquisition instructs to report 'took a walk' as unmapped G00.
  - P00 · Lemmas and symbols · r2 "Corvin took a stroll.": The general instructions say a light verb with an event noun is parsed with the activity template as a single symbol, whereas the acquisition template example says to report 'took a walk' as unmapped (G00).
  - P00 · Lemmas and symbols / acquisition · r3 "Corvin took a stroll.": 'Lemmas and symbols' states a light verb with an event noun is one surface symbol using the activity template, whereas 'acquisition' and 'motion' state to report light-verb constructions as unmapped (G00).

Abstain cases (what the parser did, per run):
- "Teodor arrived." (target `motion`): r1 target_fired [motion×1, named-entity×1] · r2 target_fired [motion×1, named-entity×1] · r3 target_fired [motion×1, named-entity×1]
- "The gate was widened, saving time." (gap G00): r1 gap_reported [change-of-state×1, witness×1; unmapped G00] · r2 gap_reported [change-of-state×1, witness×1; unmapped G00] · r3 gap_reported [change-of-state×1, witness×1; unmapped G00]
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

69 cases, 201 records (ok 201; stale prompt 195; stale manifest 150, unstamped 51) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 54 | 156 | 156 | 156 | 156 |
| contrast | 2 | 6 | 6 | 6 | 6 |
| scoped | 9 | 27 | 27 | 27 | 27 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 9 | 0 (false fires) | – | 9 |

- selection: fire cases fired 192/192 · abstain cases false fires 0/9
- fill: exact 192/192 among fires
- stability: pairwise agreement 1.0 (66 cases, 198 pairs), unanimous 66/66
- type check: 201/201 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 941/941 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 201 calls · in 23,215,538 · cached 22,119,434 (95% of the input) · out 47,219 · thinking 53,027 (calls with thought tokens: 87)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine never said that Ottoline no longer bakes loaves." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "Yusra knows Lamine." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "Yusra told Teodor that Ottoline sent the quilt." (target `communication`): r1 target_fired [communication×1, named-entity×3, transfer×1, witness×1] · r2 target_fired [communication×1, named-entity×3, transfer×1, witness×1] · r3 target_fired [communication×1, named-entity×3, transfer×1, witness×1]

Mismatches: none

## causative — held_out

17 cases, 51 records (ok 51; stale prompt 48; stale manifest 9, unstamped 42) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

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
- spans: 198/198 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 51 calls · in 3,768,750 · cached 3,659,966 (97% of the input) · out 10,057 · thinking 6,150 (calls with thought tokens: 9)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Let's go to the market." (gap G00): r1 gap_reported [nothing fired; unmapped G00] · r2 gap_reported [nothing fired; unmapped G00] · r3 gap_reported [nothing fired; unmapped G00]
- "Teodor made a trip." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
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

23 cases, 69 records (ok 69; stale prompt 66; stale manifest 33, unstamped 36) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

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
- spans: 357/357 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 69 calls · in 6,657,270 · cached 6,310,390 (95% of the input) · out 16,196 · thinking 12,176 (calls with thought tokens: 27)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra gave Ottoline a call." (target `activity`): r1 target_fired [activity×1, named-entity×2] · r2 target_fired [activity×1, named-entity×2] · r3 target_fired [activity×1, named-entity×2]
- "Lamine handed Teodor an envelope." (target `transfer`): r1 target_fired [named-entity×2, transfer×1, witness×1] · r2 target_fired [named-entity×2, transfer×1, witness×1] · r3 target_fired [named-entity×2, transfer×1, witness×1]

Mismatches: none

## comparative — held_out

35 cases, 95 records (ok 95; stale prompt 88; stale manifest 44, unstamped 51) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 24 | 66 | 66 | 66 | 66 |
| scoped | 5 | 13 | 13 | 13 | 13 |
| abstain | 6 | 16 | 0 (false fires) | – | 16 |

- selection: fire cases fired 79/79 · abstain cases false fires 0/16
- fill: exact 79/79 among fires
- stability: pairwise agreement 0.978 (30 cases, 90 pairs), unanimous 29/30
- type check: 95/95 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 330/330 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 95 calls · in 9,509,821 · cached 9,144,496 (96% of the input) · out 17,344 · thinking 16,718 (calls with thought tokens: 38)
- issues reported by the parser: 3
  - P00 · Lemmas and symbols / witness · r1 "An older weaver is mending a quilt.": The Lemmas and symbols section states to lemmatize adjectives to the base (taller -> tall), whereas the witness example for a comparative before a noun ('a sturdier bracket') keeps the comparative form 'sturdier' in props.
  - P00 · witness · r2 "An older weaver is mending a quilt.": The Lemmas and symbols section says to lemmatize adjectives to the base form (taller -> tall), whereas the witness example for a comparative before a noun with no stated standard keeps the comparative form as written (sturdier).
  - P00 · Lemmas and symbols / witness · r3 "An older weaver is mending a quilt.": 'Lemmas and symbols' says to lemmatize adjectives to the base (taller -> tall), while the 'witness' example keeps a comparative before a noun with no stated standard in its comparative form ('sturdier').

Abstain cases (what the parser did, per run):
- "The stew is too hot." (target `degree`): r1 target_fired [degree×1, witness×1] · r2 target_fired [degree×1, witness×1] · r3 target_fired [degree×1, witness×1]
- "The fence got shabbier." (gap G01): r1 gap_reported [change-of-state×1, witness×1; unmapped G01]
- "Teodor has more quilts than Yusra." (gap G00): r1 gap_reported [named-entity×2, possession×1; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "Ines is poorer than Wren thinks." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "An older weaver is mending a quilt." (target `witness`): r1 target_fired [activity×1, witness×2] · r2 target_fired [activity×1, witness×2] · r3 target_fired [activity×1, witness×2]
- "Yusra is the tallest weaver." (target `superlative`): r1 target_fired [named-entity×1, superlative×1] · r2 target_fired [named-entity×1, superlative×1] · r3 target_fired [named-entity×1, superlative×1]

Mismatches: none

## conditional — held_out

37 cases, 81 records (ok 81; stale prompt 75; stale manifest 45, unstamped 36) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 28 | 60 | 60 | 60 | 60 |
| contrast | 1 | 1 | 1 | 1 | 1 |
| scoped | 4 | 8 | 8 | 8 | 8 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 69/69 · abstain cases false fires 0/12
- fill: exact 69/69 among fires
- stability: pairwise agreement 1.0 (22 cases, 66 pairs), unanimous 22/22
- type check: 81/81 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 432/432 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 81 calls · in 9,035,347 · cached 8,393,871 (93% of the input) · out 19,610 · thinking 22,399 (calls with thought tokens: 45)
- issues reported by the parser: 1
  - P00 · Unmapped spans · r2 "Teodor is grumpy when tired.": The 'Unmapped spans' section lists a condition on an individual ('the ladder is brittle when cold') as an example of a whole clause to report as unmapped, whereas the 'conditional' template explicitly covers '<X> is ADJ when / if ADJ' with the example 'Teodor is grumpy when tired'.

Abstain cases (what the parser did, per run):
- "If Lamine had sung, Yusra would have left." (target `counterfactual`): r1 target_fired [activity×1, counterfactual×1, motion×1, named-entity×2] · r2 target_fired [activity×1, counterfactual×1, motion×1, named-entity×2] · r3 target_fired [activity×1, counterfactual×1, motion×1, named-entity×2]
- "Whenever Yusra sang, the ferret hid." (target `frequency`): r1 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r2 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r3 target_fired [activity×2, frequency×1, named-entity×1, witness×1]
- "Teodor may leave only if Yusra arrives." (gap G08): r1 gap_reported [named-entity×2; unmapped G08] · r2 gap_reported [named-entity×2; unmapped G08] · r3 gap_reported [named-entity×2; unmapped G08]
- "Tin is brittle when cold." (target `conditional-property`): r1 target_fired [conditional-property×1, copular×2, range×1] · r2 target_fired [conditional-property×1, copular×2, range×1] · r3 target_fired [conditional-property×1, copular×2, range×1]

Mismatches: none

## conditional-property — held_out

17 cases, 47 records (ok 47; stale prompt 47; stale manifest 8, unstamped 39) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 9 | 23 | 23 | 23 | 23 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 6 | 18 | 0 (false fires) | – | 18 |

- selection: fire cases fired 29/29 · abstain cases false fires 0/18
- fill: exact 29/29 among fires
- stability: pairwise agreement 1.0 (15 cases, 45 pairs), unanimous 15/15
- type check: 44/44 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 175/175 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 47 calls · in 3,311,373 · cached 3,036,427 (92% of the input) · out 9,473 · thinking 2,415 (calls with thought tokens: 5)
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

## conjoined — held_out

16 cases, 16 records (ok 16; stale prompt 0; stale manifest 16, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 9 | 9 | 9 | 9 | 9 |
| scoped | 4 | 4 | 4 | 3 | 3 |
| abstain | 3 | 3 | 0 (false fires) | – | 3 |

- selection: fire cases fired 13/13 · abstain cases false fires 0/3
- fill: exact 12/13 among fires
- stability: pairwise agreement None (0 cases, 0 pairs), unanimous 0/0
- type check: 16/16 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 81/81 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 16 calls · in 2,507,330 · cached 2,469,239 (98% of the input) · out 3,650 · thinking 8,501 (calls with thought tokens: 16)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra and Teodor hugged each other." (target `activity`): r1 target_fired [activity×2, named-entity×2]
- "Teodor and Yusra laughed." (target `activity`): r1 target_fired [activity×2, named-entity×2]
- "Yusra and Teodor are friends." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1]

Mismatches:
- scoped · "If a farmer and a glazier quarrel, Ilse calms them." · r1: atoms differ · only expected: `Implication/And/(Agent $e $x) (STV 1.0 0.9)`, `Implication/And/(Member $y farmer) (STV 1.0 0.9)`, `Implication/And/(Member $z glazier) (STV 1.0 0.9)`, `Implication/And/(PartOf $y $x) (STV 1.0 0.9)`, `Implication/And/(PartOf $z $x) (STV 1.0 0.9)`, `Implication/And/(Patient _ $x) (STV 1.0 0.9)` · only parse: `Implication/And/(Agent $e $y) (STV 1.0 0.9)`, `Implication/And/(Member $u glazier) (STV 1.0 0.9)`, `Implication/And/(Member $z farmer) (STV 1.0 0.9)`, `Implication/And/(PartOf $u $y) (STV 1.0 0.9)`, `Implication/And/(PartOf $z $y) (STV 1.0 0.9)`, `Implication/And/(Patient _ $y) (STV 1.0 0.9)`, `Implication/And/Implication/(PartOf $x $y) (STV 1.0 0.9)`, `Implication/And/Implication/And/(Agent _ sk_ilse_*) (STV 1.0 0.9)`, `Implication/And/Implication/And/(Member _ calm) (STV 1.0 0.9)`, `Implication/And/Implication/And/(Patient _ $x) (STV 1.0 0.9)`, `Implication/And/Implication/And/Agent/(sk_calm $e $x) (STV 1.0 0.9)`, `Implication/And/Implication/And/Member/(sk_calm $e $x) (STV 1.0 0.9)`, `Implication/And/Implication/And/Patient/(sk_calm $e $x) (STV 1.0 0.9)` · kinds: ?, core-link, relation, role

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

20 cases, 52 records (ok 52; stale prompt 46; stale manifest 31, unstamped 21) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 14 | 36 | 36 | 36 | 36 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 4 | 10 | 0 (false fires) | – | 10 |

- selection: fire cases fired 42/42 · abstain cases false fires 0/10
- fill: exact 42/42 among fires
- stability: pairwise agreement 1.0 (16 cases, 48 pairs), unanimous 16/16
- type check: 52/52 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 278/278 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 52 calls · in 5,282,340 · cached 5,172,486 (98% of the input) · out 12,638 · thinking 9,605 (calls with thought tokens: 16)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "That is false." (target `revision`): r1 target_fired [revision×1] · r2 target_fired [revision×1] · r3 target_fired [revision×1]
- "If a ferret escapes, Wren catches it." (target `conditional`): r1 target_fired [activity×1, conditional×1, motion×1, named-entity×1, witness×1]
- "Yusra gave up." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "The clerk who laughed left." (target `activity`): r1 target_fired [activity×1, motion×1, witness×1] · r2 target_fired [activity×1, motion×1, witness×1] · r3 target_fired [activity×1, motion×1, witness×1]

Mismatches: none

## counterfactual — held_out

7 cases, 19 records (ok 19; stale prompt 19; stale manifest 4, unstamped 15) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 3 | 9 | 9 | 9 | 9 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 3 | 7 | 0 (false fires) | – | 7 |

- selection: fire cases fired 12/12 · abstain cases false fires 0/7
- fill: exact 12/12 among fires
- stability: pairwise agreement 1.0 (6 cases, 18 pairs), unanimous 6/6
- type check: 19/19 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 95/95 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 19 calls · in 1,523,262 · cached 1,415,446 (93% of the input) · out 4,177 · thinking 560 (calls with thought tokens: 1)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra mended the gate that would have fallen." (target `modal`): r1 target_fired [activity×1, modal×1, motion×1, named-entity×1, witness×1]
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

16 cases, 46 records (ok 46; stale prompt 46; stale manifest 46, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| abstain | 5 | 13 | 0 (false fires) | – | 13 |

- selection: fire cases fired 33/33 · abstain cases false fires 0/13
- fill: exact 33/33 among fires
- stability: pairwise agreement 1.0 (15 cases, 45 pairs), unanimous 15/15
- type check: 46/46 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 199/199 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 46 calls · in 6,842,173 · cached 6,732,102 (98% of the input) · out 9,534 · thinking 20,333 (calls with thought tokens: 46)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Ines dyed the quilt blue." (target `change-of-state`): r1 target_fired [change-of-state×1, named-entity×1, witness×1] · r2 target_fired [change-of-state×1, named-entity×1, witness×1] · r3 target_fired [change-of-state×1, named-entity×1, witness×1]
- "Corvin found the ferret asleep." (target `attitude`): r1 target_fired [attitude×1, copular×1, named-entity×1, witness×1]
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

20 cases, 44 records (ok 44; stale prompt 44; stale manifest 26, unstamped 18) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 6 | 14 | 14 | 14 | 14 |
| scoped | 7 | 17 | 17 | 17 | 17 |
| abstain | 7 | 13 | 0 (false fires) | – | 13 |

- selection: fire cases fired 31/31 · abstain cases false fires 0/13
- fill: exact 31/31 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 44/44 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 179/179 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 44 calls · in 4,519,933 · cached 3,827,483 (85% of the input) · out 8,451 · thinking 9,821 (calls with thought tokens: 20)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "The ferrets surrounded the barn. Yusra counted them." (target `coref`): r1 target_fired [activity×2, coref×1, group×1, mention×1, named-entity×1, witness×1]
- "A glazier coughed. They shrugged." (target `coref`): r1 target_fired [activity×2, coref×1, mention×1, witness×1]
- "The ferrets surrounded the barn." (target `group`): r1 target_fired [activity×1, group×1, witness×1] · r2 target_fired [activity×1, group×1, witness×1] · r3 target_fired [activity×1, group×1, witness×1]
- "Yusra led a search for three ferrets." (target `postmodifier`): r1 target_fired [activity×1, group×1, named-entity×1, postmodifier×1, witness×1] · r2 target_fired [activity×1, group×1, named-entity×1, postmodifier×1, witness×1] · r3 target_fired [activity×1, group×1, named-entity×1, postmodifier×1, witness×1]
- "Herons are patient." (target `class-statement`): r1 target_fired [class-statement×1] · r2 target_fired [class-statement×1] · r3 target_fired [class-statement×1]
- "If the wardens snore, Bram hums." (target `conditional`): r1 target_fired [activity×2, conditional×1, group×1, named-entity×1]
- "They scattered." (target `coref`): r1 target_fired [coref×1, mention×1, motion×1]

Mismatches: none

## duration — held_out

8 cases, 8 records (ok 8; stale prompt 7; stale manifest 8, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 4 | 4 | 4 | 4 | 4 |
| scoped | 2 | 2 | 2 | 2 | 2 |
| abstain | 2 | 2 | 0 (false fires) | – | 2 |

- selection: fire cases fired 6/6 · abstain cases false fires 0/2
- fill: exact 6/6 among fires
- stability: pairwise agreement None (0 cases, 0 pairs), unanimous 0/0
- type check: 8/8 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 24/24 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 8 calls · in 1,251,778 · cached 1,079,365 (86% of the input) · out 1,202 · thinking 2,549 (calls with thought tokens: 8)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine worked for six hours." (target `measure`): r1 target_fired [activity×1, measure×1, named-entity×1]
- "For years, Ilse did not sing." (gap G00): r1 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## evaluation — held_out

9 cases, 9 records (ok 9; stale prompt 6; stale manifest 9, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 3 | 3 | 3 | 3 | 3 |
| scoped | 2 | 2 | 2 | 2 | 2 |
| abstain | 4 | 4 | 0 (false fires) | – | 4 |

- selection: fire cases fired 5/5 · abstain cases false fires 0/4
- fill: exact 5/5 among fires
- stability: pairwise agreement None (0 cases, 0 pairs), unanimous 0/0
- type check: 8/8 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 25/25 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 9 calls · in 1,408,741 · cached 1,384,766 (98% of the input) · out 1,498 · thinking 3,045 (calls with thought tokens: 9)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Wren nodded sadly." (target `manner`): r1 target_fired [activity×1, manner×1, named-entity×1]
- "Hopefully, the heron fled." (gap G02): r1 gap_reported [nothing fired; unmapped G02]
- "Frankly, Bram overslept." (gap G02): r1 gap_reported [activity×1, named-entity×1; unmapped G02]
- "Sadly, herons stumble." (gap G02): r1 gap_reported [activity×1, generic×1, range×1; unmapped G02]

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

31 cases, 83 records (ok 83; stale prompt 79; stale manifest 14, unstamped 69) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 19 | 49 | 49 | 49 | 49 |
| scoped | 6 | 18 | 18 | 18 | 18 |
| abstain | 6 | 16 | 0 (false fires) | – | 16 |

- selection: fire cases fired 67/67 · abstain cases false fires 0/16
- fill: exact 67/67 among fires
- stability: pairwise agreement 1.0 (26 cases, 78 pairs), unanimous 26/26
- type check: 83/83 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 281/281 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 83 calls · in 6,177,692 · cached 5,616,511 (91% of the input) · out 13,792 · thinking 4,693 (calls with thought tokens: 8)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Only Ottoline sang in honour of Teodor." (gap G00): r1 gap_reported [named-entity×2; unmapped G00] · r2 gap_reported [named-entity×2; unmapped G00] · r3 gap_reported [named-entity×2; unmapped G00]
- "The ferret slept alone." (target `manner`): r1 target_fired [activity×1, manner×1, witness×1] · r2 target_fired [activity×1, manner×1, witness×1] · r3 target_fired [activity×1, manner×1, witness×1]
- "Also, Teodor left." (gap G05): r1 gap_reported [motion×1, named-entity×1; unmapped G05] · r2 gap_reported [motion×1, named-entity×1; unmapped G05] · r3 gap_reported [motion×1, named-entity×1; unmapped G05]
- "Teodor has just arrived." (gap G02): r1 gap_reported [motion×1, named-entity×1; unmapped G02] · r2 gap_reported [motion×1, named-entity×1; unmapped G02] · r3 gap_reported [motion×1, named-entity×1; unmapped G02]
- "Even though Lamine waited, Teodor left." (target `link`): r1 target_fired [activity×1, link×1, motion×1, named-entity×2] · r2 target_fired [activity×1, link×1, motion×1, named-entity×2] · r3 target_fired [activity×1, link×1, motion×1, named-entity×2]
- "The thermos holds only two pints." (gap G07): r1 gap_reported [measure×1, witness×1; unmapped G07]

Mismatches: none

## frequency — held_out

35 cases, 98 records (ok 98; stale prompt 98; stale manifest 14, unstamped 84) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 29 | 80 | 80 | 80 | 80 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 86/86 · abstain cases false fires 0/12
- fill: exact 86/86 among fires
- stability: pairwise agreement 1.0 (32 cases, 94 pairs), unanimous 32/32
- type check: 98/98 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 417/417 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 98 calls · in 7,225,171 · cached 6,771,567 (94% of the input) · out 18,709 · thinking 4,504 (calls with thought tokens: 8)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Visitors must never feed the ferrets." (target `norm`): r1 target_fired [activity×1, generic×1, group×1, norm×1, range×1] · r2 target_fired [activity×1, generic×1, group×1, norm×1, range×1] · r3 target_fired [activity×1, generic×1, group×1, norm×1, range×1]
- "Every ferret slept." (target `generic`): r1 target_fired [activity×1, generic×1, range×1] · r2 target_fired [activity×1, generic×1, range×1] · r3 target_fired [activity×1, generic×1, range×1]
- "Yusra never laughs." (target `negation`): r1 target_fired [activity×1, named-entity×1, negation×1] · r2 target_fired [activity×1, named-entity×1, negation×1] · r3 target_fired [activity×1, named-entity×1, negation×1]
- "Lamine used to sing." (target `habitual`): r1 target_fired [activity×1, habitual×1, named-entity×1] · r2 target_fired [activity×1, habitual×1, named-entity×1] · r3 target_fired [activity×1, habitual×1, named-entity×1]

Mismatches: none

## generic — held_out

45 cases, 129 records (ok 129; stale prompt 129; stale manifest 75, unstamped 54) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 34 | 96 | 96 | 96 | 96 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 8 | 24 | 0 (false fires) | – | 24 |

- selection: fire cases fired 105/105 · abstain cases false fires 0/24
- fill: exact 105/105 among fires
- stability: pairwise agreement 1.0 (42 cases, 126 pairs), unanimous 42/42
- type check: 123/123 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 487/487 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 129 calls · in 12,664,922 · cached 11,900,722 (94% of the input) · out 24,474 · thinking 24,336 (calls with thought tokens: 42)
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

33 cases, 99 records (ok 99; stale prompt 96; stale manifest 12, unstamped 87) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 21 | 63 | 63 | 63 | 63 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| abstain | 10 | 30 | 0 (false fires) | – | 30 |

- selection: fire cases fired 69/69 · abstain cases false fires 0/30
- fill: exact 69/69 among fires
- stability: pairwise agreement 1.0 (33 cases, 99 pairs), unanimous 33/33
- type check: 99/99 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 321/321 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 99 calls · in 9,728,265 · cached 9,338,259 (96% of the input) · out 15,559 · thinking 405 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor might be tired." (target `modal`): r1 target_fired [copular×1, modal×1, named-entity×1] · r2 target_fired [copular×1, modal×1, named-entity×1] · r3 target_fired [copular×1, modal×1, named-entity×1]
- "Lamine was about to sing." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "Unfortunately, Yusra left." (target `evaluation`): r1 target_fired [evaluation×1, motion×1, named-entity×1] · r2 target_fired [evaluation×1, motion×1, named-entity×1] · r3 target_fired [evaluation×1, motion×1, named-entity×1]
- "Teodor believes that Lamine did not sell the spindle." (target `attitude`): r1 target_fired [attitude×1, named-entity×2, negation×1, transfer×1, witness×1] · r2 target_fired [attitude×1, named-entity×2, negation×1, transfer×1, witness×1] · r3 target_fired [attitude×1, named-entity×2, negation×1, transfer×1, witness×1]
- "Lamine often laughed." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r2 target_fired [activity×1, frequency×1, named-entity×1, range×1] · r3 target_fired [activity×1, frequency×1, named-entity×1, range×1]
- "According to Lamine, the gate is open." (target `attitude`): r1 target_fired [attitude×1, copular×1, named-entity×1, witness×1] · r2 target_fired [attitude×1, copular×1, named-entity×1, witness×1] · r3 target_fired [attitude×1, copular×1, named-entity×1, witness×1]
- "Perhaps Yusra left." (target `modal`): r1 target_fired [modal×1, motion×1, named-entity×1] · r2 target_fired [modal×1, motion×1, named-entity×1] · r3 target_fired [modal×1, motion×1, named-entity×1]
- "Ottoline is about 40 years old." (target `measure`): r1 target_fired [measure×1, named-entity×1] · r2 target_fired [measure×1, named-entity×1] · r3 target_fired [measure×1, named-entity×1]
- "Lamine is sure that Yusra left." (target `attitude`): r1 target_fired [attitude×1, motion×1, named-entity×2] · r2 target_fired [attitude×1, motion×1, named-entity×2] · r3 target_fired [attitude×1, motion×1, named-entity×2]
- "Teodor is supposed to wait." (target `norm`): r1 target_fired [activity×1, named-entity×1, norm×1] · r2 target_fired [activity×1, named-entity×1, norm×1] · r3 target_fired [activity×1, named-entity×1, norm×1]

Mismatches: none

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

23 cases, 69 records (ok 69; stale prompt 66; stale manifest 18, unstamped 51) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 14 | 42 | 42 | 42 | 42 |
| scoped | 2 | 6 | 6 | 6 | 6 |
| optional | 2 | 6 | 6 | 6 | 6 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 54/54 · abstain cases false fires 0/15
- fill: exact 54/54 among fires
- stability: pairwise agreement 1.0 (23 cases, 69 pairs), unanimous 23/23
- type check: 63/63 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 231/231 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 69 calls · in 5,281,329 · cached 4,921,065 (93% of the input) · out 10,786 · thinking 1,185 (calls with thought tokens: 3)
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

16 cases, 46 records (ok 46; stale prompt 46; stale manifest 7, unstamped 39) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 22 | 22 | 22 | 22 |
| scoped | 3 | 9 | 9 | 9 | 9 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 4 | 12 | 0 (false fires) | – | 12 |

- selection: fire cases fired 34/34 · abstain cases false fires 0/12
- fill: exact 34/34 among fires
- stability: pairwise agreement 1.0 (15 cases, 45 pairs), unanimous 15/15
- type check: 46/46 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 159/159 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 46 calls · in 3,339,329 · cached 3,173,606 (95% of the input) · out 7,226 · thinking 2,200 (calls with thought tokens: 7)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor arrived in 2019." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1] · r2 target_fired [motion×1, named-entity×1, time×1] · r3 target_fired [motion×1, named-entity×1, time×1]
- "Yusra deeply distrusts Lamine." (target `extent`): r1 target_fired [extent×1, named-entity×2, psych×1] · r2 target_fired [extent×1, named-entity×2, psych×1] · r3 target_fired [extent×1, named-entity×2, psych×1]
- "Yusra probably left." (target `hedge`): r1 target_fired [hedge×1, motion×1, named-entity×1] · r2 target_fired [hedge×1, motion×1, named-entity×1] · r3 target_fired [hedge×1, motion×1, named-entity×1]
- "Lamine often laughed." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1] · r2 target_fired [activity×1, frequency×1, named-entity×1] · r3 target_fired [activity×1, frequency×1, named-entity×1]

Mismatches: none

## measure — held_out

41 cases, 115 records (ok 115; stale prompt 115; stale manifest 52, unstamped 63) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low; gemini-4-neon effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 33 | 97 | 97 | 97 | 97 |
| scoped | 4 | 8 | 8 | 8 | 8 |
| abstain | 4 | 10 | 0 (false fires) | – | 10 |

- selection: fire cases fired 105/105 · abstain cases false fires 0/10
- fill: exact 105/105 among fires
- stability: pairwise agreement 1.0 (37 cases, 111 pairs), unanimous 37/37
- type check: 115/115 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 334/334 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 115 calls · in 12,123,641 · cached 11,255,883 (93% of the input) · out 19,746 · thinking 20,205 (calls with thought tokens: 40)
- issues reported by the parser: 4
  - P00 · comparative · r1 "The bridge is more than 200 metres long.": The comparative template says under 'Not this template' both that a comparison against a bare number such as 'more than 200 metres long' uses the measure template and, in another bullet, to report a comparison with a measure as unmapped.
  - P00 · part-whole · r1 "The parcel weighs a pound.": The Not this template section of part-whole and stative-relation state that a measure like 'weighs a pound' has no template yet and should be reported as unmapped (G00), contradicting the measure template which explicitly covers 'weighs <n> <unit>'.
  - P00 · part-whole · r2 "The parcel weighs a pound.": The boundary section of part-whole and stative-relation state that 'weighs a pound' has no template yet (G00), contradicting the measure template which explicitly covers 'weighs <n> <unit>'.
  - P00 · part-whole · r3 "The parcel weighs a pound.": The 'Not this template' section of part-whole and stative-relation states that 'weighs a pound, costs a dollar' has no template yet (G00), contradicting the measure template which explicitly covers 'weighs / costs / measures <n> <unit>'.

Abstain cases (what the parser did, per run):
- "Yusra swept the yard once a week for two years." (target `frequency`): r1 target_fired [activity×1, frequency×1, named-entity×1, range×1, witness×1; unmapped G00] · r2 target_fired [activity×1, frequency×1, named-entity×1, range×1, witness×1; unmapped G00] · r3 target_fired [activity×1, frequency×1, named-entity×1, range×1, witness×1; unmapped G00]
- "The stew is too hot." (target `degree`): r1 target_fired [degree×1, witness×1] · r2 target_fired [degree×1, witness×1] · r3 target_fired [degree×1, witness×1]
- "Teodor worked for hours." (target `duration`): r1 target_fired [activity×1, duration×1, named-entity×1]
- "For two weeks, Ilse did not sing." (gap G00): r1 gap_reported [named-entity×1; unmapped G00] · r2 gap_reported [named-entity×1; unmapped G00] · r3 gap_reported [named-entity×1; unmapped G00]

Mismatches: none

## modal — held_out

14 cases, 38 records (ok 38; stale prompt 30; stale manifest 14, unstamped 24) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 11 | 29 | 29 | 29 | 29 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 32/32 · abstain cases false fires 0/6
- fill: exact 32/32 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 38/38 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 134/134 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 38 calls · in 3,816,126 · cached 3,736,144 (98% of the input) · out 6,564 · thinking 4,597 (calls with thought tokens: 8)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Would you close the window?" (target `imperative`): r1 target_fired [change-of-state×1, imperative×1, witness×1] · r2 target_fired [change-of-state×1, imperative×1, witness×1] · r3 target_fired [change-of-state×1, imperative×1, witness×1]
- "Yusra has to send the quilt." (target `norm`): r1 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, norm×1, transfer×1, witness×1]

Mismatches: none

## motion — held_out

23 cases, 69 records (ok 69; stale prompt 66; stale manifest 18, unstamped 51) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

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
- spans: 201/201 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 69 calls · in 5,446,809 · cached 5,016,407 (92% of the input) · out 9,849 · thinking 946 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra came to like the quilt." (target `aspectual`): r1 target_fired [aspectual×1, named-entity×1, psych×1, witness×1] · r2 target_fired [aspectual×1, named-entity×1, psych×1, witness×1] · r3 target_fired [aspectual×1, named-entity×1, psych×1, witness×1]
- "The price fell." (target `change-of-state`): r1 target_fired [change-of-state×1, witness×1] · r2 target_fired [change-of-state×1, witness×1] · r3 target_fired [change-of-state×1, witness×1]
- "Teodor made a trip." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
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

9 cases, 24 records (ok 24; stale prompt 24; stale manifest 21, unstamped 3) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 7 | 18 | 18 | 18 | 18 |
| abstain | 2 | 6 | 0 (false fires) | – | 6 |

- selection: fire cases fired 18/18 · abstain cases false fires 0/6
- fill: exact 18/18 among fires
- stability: pairwise agreement 1.0 (8 cases, 22 pairs), unanimous 8/8
- type check: 24/24 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 76/76 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 24 calls · in 2,836,230 · cached 2,402,937 (85% of the input) · out 3,927 · thinking 3,771 (calls with thought tokens: 9)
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

8 cases, 14 records (ok 14; stale prompt 13; stale manifest 14, unstamped 0) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 3 | 9 | 9 | 9 | 9 |
| scoped | 4 | 4 | 4 | 4 | 4 |
| abstain | 1 | 1 | 0 (false fires) | – | 1 |

- selection: fire cases fired 13/13 · abstain cases false fires 0/1
- fill: exact 13/13 among fires
- stability: pairwise agreement 1.0 (3 cases, 9 pairs), unanimous 3/3
- type check: 14/14 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 46/46 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 14 calls · in 1,747,995 · cached 1,613,008 (92% of the input) · out 2,115 · thinking 2,181 (calls with thought tokens: 5)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Has Wren unpacked yet?" (gap G02): r1 gap_reported [activity×1, named-entity×1, question×1; unmapped G02]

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

16 cases, 48 records (ok 48; stale prompt 45; stale manifest 18, unstamped 30) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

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
- spans: 165/165 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 48 calls · in 4,232,553 · cached 4,121,516 (97% of the input) · out 8,363 · thinking 6,626 (calls with thought tokens: 15)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor bought the spindle from Yusra." (target `acquisition`): r1 target_fired [acquisition×1, named-entity×2, witness×1] · r2 target_fired [acquisition×1, named-entity×2, witness×1] · r3 target_fired [acquisition×1, named-entity×2, witness×1]
- "Yusra has sent the quilt." (target `transfer`): r1 target_fired [named-entity×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, transfer×1, witness×1]
- "Ottoline has a brother." (target `stative-relation`): r1 target_fired [named-entity×1, stative-relation×1, witness×1] · r2 target_fired [named-entity×1, stative-relation×1, witness×1] · r3 target_fired [named-entity×1, stative-relation×1, witness×1]
- "Ines kept the ferret in the barn." (target `aspectual`): r1 target_fired [aspectual×1, locative×1, named-entity×1, witness×2] · r2 target_fired [aspectual×1, locative×1, named-entity×1, witness×2] · r3 target_fired [aspectual×1, locative×1, named-entity×1, witness×2]
- "Yusra has to send the quilt." (target `norm`): r1 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r2 target_fired [named-entity×1, norm×1, transfer×1, witness×1] · r3 target_fired [named-entity×1, norm×1, transfer×1, witness×1]

Mismatches: none

## postmodifier — held_out

50 cases, 150 records (ok 150; stale prompt 147; stale manifest 120, unstamped 30) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 33 | 99 | 99 | 99 | 99 |
| contrast | 1 | 3 | 3 | 3 | 3 |
| scoped | 4 | 12 | 12 | 12 | 12 |
| abstain | 12 | 36 | 0 (false fires) | – | 36 |

- selection: fire cases fired 114/114 · abstain cases false fires 0/36
- fill: exact 114/114 among fires
- stability: pairwise agreement 1.0 (50 cases, 150 pairs), unanimous 50/50
- type check: 147/147 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 750/750 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 150 calls · in 17,823,594 · cached 16,852,357 (95% of the input) · out 36,280 · thinking 57,386 (calls with thought tokens: 87)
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

Mismatches: none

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

18 cases, 54 records (ok 54; stale prompt 51; stale manifest 27, unstamped 27) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 8 | 24 | 24 | 24 | 24 |
| scoped | 5 | 15 | 15 | 15 | 15 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 39/39 · abstain cases false fires 0/15
- fill: exact 39/39 among fires
- stability: pairwise agreement 1.0 (18 cases, 54 pairs), unanimous 18/18
- type check: 54/54 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 279/279 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 54 calls · in 5,011,197 · cached 4,900,428 (98% of the input) · out 12,647 · thinking 1,953 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine decided to leave." (target `attitude`): r1 target_fired [attitude×1, motion×1, named-entity×1] · r2 target_fired [attitude×1, motion×1, named-entity×1] · r3 target_fired [attitude×1, motion×1, named-entity×1]
- "Ottoline sang, so the ferret left." (target `link`): r1 target_fired [activity×1, link×1, motion×1, named-entity×1, witness×1] · r2 target_fired [activity×1, link×1, motion×1, named-entity×1, witness×1] · r3 target_fired [activity×1, link×1, motion×1, named-entity×1, witness×1]
- "Teodor woke to find the gate open." (target `time-relation`): r1 target_fired [attitude×1, change-of-state×1, copular×1, named-entity×1, time-relation×1, witness×1] · r2 target_fired [attitude×1, change-of-state×1, copular×1, named-entity×1, time-relation×1, witness×1] · r3 target_fired [attitude×1, change-of-state×1, copular×1, named-entity×1, time-relation×1, witness×1]
- "Ottoline refused to sing." (target `control`): r1 target_fired [activity×1, control×1, named-entity×1] · r2 target_fired [activity×1, control×1, named-entity×1] · r3 target_fired [activity×1, control×1, named-entity×1]
- "Yusra is too tired to sing." (gap G00): r1 gap_reported [degree×1, named-entity×1; unmapped G00] · r2 gap_reported [degree×1, named-entity×1; unmapped G00] · r3 gap_reported [degree×1, named-entity×1; unmapped G00]

Mismatches: none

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

12 cases, 36 records (ok 36; stale prompt 33; stale manifest 36, unstamped 0) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 6 | 18 | 18 | 18 | 18 |
| scoped | 1 | 3 | 3 | 3 | 3 |
| abstain | 5 | 15 | 0 (false fires) | – | 15 |

- selection: fire cases fired 21/21 · abstain cases false fires 0/15
- fill: exact 21/21 among fires
- stability: pairwise agreement 1.0 (12 cases, 36 pairs), unanimous 12/12
- type check: 36/36 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 132/132 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 4,633,854 · cached 4,548,291 (98% of the input) · out 6,741 · thinking 10,351 (calls with thought tokens: 24)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Yusra and Teodor hugged each other." (target `activity`): r1 target_fired [activity×2, named-entity×2] · r2 target_fired [activity×2, named-entity×2] · r3 target_fired [activity×2, named-entity×2]
- "The ladder is different." (target `copular`): r1 target_fired [copular×1, witness×1] · r2 target_fired [copular×1, witness×1] · r3 target_fired [copular×1, witness×1]
- "Yusra and Teodor are friends." (target `stative-relation`): r1 target_fired [named-entity×2, stative-relation×1] · r2 target_fired [named-entity×2, stative-relation×1] · r3 target_fired [named-entity×2, stative-relation×1]
- "The herons quarrelled." (target `group`): r1 target_fired [activity×1, group×1] · r2 target_fired [activity×1, group×1] · r3 target_fired [activity×1, group×1]
- "Yusra and Teodor quarrelled." (target `conjoined`): r1 target_fired [activity×1, conjoined×1, named-entity×2] · r2 target_fired [activity×1, conjoined×1, named-entity×2] · r3 target_fired [activity×1, conjoined×1, named-entity×2]

Mismatches: none

## revision — held_out

14 cases, 29 records (ok 29; stale prompt 26; stale manifest 29, unstamped 0) · gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 11 | 23 | 23 | 23 | 23 |
| contrast | 1 | 2 | 2 | 2 | 2 |
| abstain | 2 | 4 | 0 (false fires) | – | 4 |

- selection: fire cases fired 25/25 · abstain cases false fires 0/4
- fill: exact 25/25 among fires
- stability: pairwise agreement 1.0 (14 cases, 16 pairs), unanimous 14/14
- type check: 29/29 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): revision-open 4, strength-not-stated 2
  - r1 "No, it is in the larder.": revision-open: revision s2.v1 names @s1.l1 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states; revision-open: revision s2.v2 names @s1.l2 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states
  - r2 "No, it is in the larder.": revision-open: revision s2.v1 names @s1.l1 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states; revision-open: revision s2.v2 names @s1.l2 at certainty unsure: nothing is taken back unless the parser is certain — the earlier claim stands beside what the sentence states
  - r1 "That is not right.": strength-not-stated: hedge s1.s1 holds at strength 0.9 and revision s2.v1 writes only its term (slot target): no statement carries that strength
  - r2 "That is not right.": strength-not-stated: hedge s1.s1 holds at strength 0.9 and revision s2.v1 writes only its term (slot target): no statement carries that strength
- spans: 99/99 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 29 calls · in 4,047,016 · cached 3,947,788 (98% of the input) · out 5,232 · thinking 15,722 (calls with thought tokens: 29)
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

42 cases, 126 records (ok 126; stale prompt 123; stale manifest 66, unstamped 60) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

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
- spans: 426/426 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 126 calls · in 12,532,140 · cached 11,979,246 (96% of the input) · out 21,457 · thinking 5,697 (calls with thought tokens: 15)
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

56 cases, 146 records (ok 146; stale prompt 146; stale manifest 53, unstamped 93) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 44 | 116 | 116 | 116 | 116 |
| scoped | 5 | 13 | 13 | 13 | 13 |
| optional | 1 | 3 | 3 | 3 | 3 |
| abstain | 6 | 14 | 0 (false fires) | – | 14 |

- selection: fire cases fired 132/132 · abstain cases false fires 0/14
- fill: exact 132/132 among fires
- stability: pairwise agreement 1.0 (45 cases, 135 pairs), unanimous 45/45
- type check: 146/146 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 701/701 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 146 calls · in 13,180,954 · cached 12,662,683 (96% of the input) · out 32,939 · thinking 17,101 (calls with thought tokens: 32)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Teodor will leave tomorrow." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1] · r2 target_fired [motion×1, named-entity×1, time×1] · r3 target_fired [motion×1, named-entity×1, time×1]
- "Teodor was a miller then." (gap G02): r1 gap_reported [copular×1, named-entity×1; unmapped G02] · r2 gap_reported [copular×1, named-entity×1; unmapped G02] · r3 gap_reported [copular×1, named-entity×1; unmapped G02]
- "Yusra arrived two days after the audit." (target `time`): r1 target_fired [motion×1, named-entity×1, time×1, witness×1]
- "Since the ferret slept, Yusra sang." (target `link`): r1 target_fired [activity×2, link×1, named-entity×1, witness×1] · r2 target_fired [activity×2, link×1, named-entity×1, witness×1] · r3 target_fired [activity×2, link×1, named-entity×1, witness×1]
- "Whenever Yusra sang, the ferret hid." (target `frequency`): r1 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r2 target_fired [activity×2, frequency×1, named-entity×1, witness×1] · r3 target_fired [activity×2, frequency×1, named-entity×1, witness×1]
- "Yusra went to the market to buy a thermos." (target `purpose`): r1 target_fired [acquisition×1, motion×1, named-entity×1, purpose×1, witness×2]

Mismatches: none

## transfer — held_out

12 cases, 36 records (ok 36; stale prompt 33; stale manifest 6, unstamped 30) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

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
- spans: 135/135 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 36 calls · in 2,468,283 · cached 2,340,047 (95% of the input) · out 6,077 · thinking 1,164 (calls with thought tokens: 3)
- issues reported by the parser: none

Abstain cases (what the parser did, per run):
- "Lamine paid Yusra a visit." (target `activity`): r1 target_fired [activity×1, named-entity×2] · r2 target_fired [activity×1, named-entity×2] · r3 target_fired [activity×1, named-entity×2]
- "Yusra gave up." (target `activity`): r1 target_fired [activity×1, named-entity×1] · r2 target_fired [activity×1, named-entity×1] · r3 target_fired [activity×1, named-entity×1]
- "Teodor told Ottoline the news." (target `communication`): r1 target_fired [communication×1, named-entity×2, witness×1] · r2 target_fired [communication×1, named-entity×2, witness×1] · r3 target_fired [communication×1, named-entity×2, witness×1]

Mismatches: none

## wh — held_out

16 cases, 42 records (ok 42; stale prompt 42; stale manifest 42, unstamped 0) · gemini-4-argon effort=low; gemini-4-hydrogen effort=low

| category | cases | runs | fired | exact | pass |
|---|---|---|---|---|---|
| positive | 16 | 42 | 42 | 42 | 42 |

- selection: fire cases fired 42/42 · abstain cases false fires 0/0
- fill: exact 42/42 among fires
- stability: pairwise agreement 1.0 (13 cases, 39 pairs), unanimous 13/13
- type check: 42/42 emitted parses type
- graph lints: none
- advisory lints (reported, never a failure): none
- spans: 182/182 instances carry one · missing 0 · not verbatim 0 · malformed 0 (a missing or non-verbatim span fails the record)
- usage: 42 calls · in 5,228,894 · cached 5,004,892 (96% of the input) · out 7,525 · thinking 1,116 (calls with thought tokens: 3)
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
