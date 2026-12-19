# §5.2 role-filler clustering — run `second` — 2026-12-19 00:15

When do two role slots name the same participant? Nothing is renamed and no roles are merged. What is mined is a CORRESPONDENCE: a rule for
one class, or from one class to another, that turns one relation into another, with its direction and its conditions. It is proposed where the
two sentences of a paraphrase pair describe the same individual and relate it to the same participant by different relations; a direction is
admitted if every contrast test passes on every sentence it was proposed from, the parses never tell the two relations apart, no label denies
what it makes hold, and the admitted rules together still pass. The human labels are fields: they decide support and the boundary, never a
proposal or a test.

## The result

- proposed by the 4088 aligned mining pairs: 421 correspondences — 151 within one class, 270 between two, 58 of these with a second event
- tested: the 84 that some pair labelled yes proposes (488 scenes, 2012 questions)
- statuses: admitted 16, candidate 24, note 379, rejected 2
- the same with a loose yes (mrpc: a looser standard than equivalence) counted as support: admitted 25, candidate 56, note 337, rejected 3
- the support asked for: within one class, yes pairs of 1 family for the class itself and of 2 for its change of relations over every class; between two, 2
- the manual evaluation, below: of the 32 admitted directions keep 25, remove for now 7

| pairs made equivalent / directions that hold | SICK, evaluation share | MRPC, evaluation share | GLUE, check set |
|---|---|---|---|
| no mined rule | 154 / 502 | 6 | 49 / 183 |
| §5.4's admitted rewrites | 178 / 553 | 6 | 50 / 188 |
| these rules in place of §5.4's general rewrites | 177 / 550 | 6 | 49 / 183 |

| correspondence | status | its yes families | its change over classes | loose | answers | pairs made equivalent alone | fillers alike |
|---|---|---|---|---|---|---|---|
| catch: Agent ⇄ Recipient, Patient ⇄ Theme | admitted | 2 | 2: catch | 0 | 2 of 4 | 0 | 0.13, 0.34 |
| launch: Goal ⇄ Location | admitted | 1 | 5: jump, launch, pour, put, sprinkle | 0 | 2 of 2 | 0 | 1.0 |
| pour: Goal ⇄ Location | admitted | 1 | 5: jump, launch, pour, put, sprinkle | 0 | 2 of 2 | 0 | 0.42 |
| put: Goal ⇄ Location | admitted | 1 | 5: jump, launch, pour, put, sprinkle | 0 | 2 of 2 | 0 | 0.27 |
| sprinkle: Goal ⇄ Location | admitted | 1 | 5: jump, launch, pour, put, sprinkle | 0 | 2 of 2 | 0 | 0.69 |
| boil: In ⇄ Location | admitted | 1 | 3: boil, catch, ride | 0 | 4 of 4 | 0 | 0.58 |
| catch: In ⇄ Location | admitted | 1 | 3: boil, catch, ride | 0 | 2 of 2 | 0 | 0.65 |
| ride: In ⇄ Location | admitted | 1 | 3: boil, catch, ride | 0 | 2 of 2 | 1 | 0.36 |
| hand: PartOf ⇄ Possession | admitted | 1 | 2: hand, tongue | 0 | 2 of 2 | 1 | 0.07 |
| tongue: PartOf ⇄ Possession | admitted | 1 | 2: hand, tongue | 0 | 4 of 4 | 1 | 0.79 |
| add: Patient ⇄ Theme | admitted | 1 | 6: add, drive, escort, place, ride, stir_up | 0 | 2 of 2 | 0 | 0.24 |
| drive: Patient ⇄ Theme | admitted | 1 | 6: add, drive, escort, place, ride, stir_up | 0 | 2 of 2 | 0 | 0.33 |
| escort: Patient ⇄ Theme | admitted | 1 | 6: add, drive, escort, place, ride, stir_up | 0 | 2 of 2 | 0 | 1.0 |
| place: Patient ⇄ Theme | admitted | 1 | 6: add, drive, escort, place, ride, stir_up | 0 | 2 of 2 | 1 | 0.32 |
| ride: Patient ⇄ Theme | admitted | 1 | 6: add, drive, escort, place, ride, stir_up | 0 | 4 of 4 | 1 | 0.34 |
| stir_up: Patient ⇄ Theme | admitted | 1 | 6: add, drive, escort, place, ride, stir_up | 0 | 2 of 2 | 0 | 1.0 |

Loose: yes families of a looser standard. Answers: in how many of the directions that fail between the pairs behind it the rule, alone in the
space, answers a question that they miss. Such a pair may differ in more than the relation, and a rule cannot change what is said inside another
event's clause ("is trying to do it"). Fillers alike: each relation beside the one it becomes; — where one has too few fillers to tell.

Their rules, each at (CTV (STV 1.0 0.99) (STV 0.0 0.001)). A second event's rules for its time and place are loaded only where the sentence states them.

```
; add: Patient ⇄ Theme
(: p52_c63cbb57c0e7 (Implication (And (Member $e add) (Patient $e $p1)) (Theme $e $p1)))
(: p52_1c697f7b151c (Implication (And (Member $e add) (Theme $e $p1)) (Patient $e $p1)))
; boil: In ⇄ Location
(: p52_d20c16b24d9a (Implication (And (Member $e boil) (In $e $p1)) (Location $e $p1)))
(: p52_2dca00e29591 (Implication (And (Member $e boil) (Location $e $p1)) (In $e $p1)))
; catch: Agent ⇄ Recipient, Patient ⇄ Theme
(: p52_3b78914011e8 (Implication (And (Member $e catch) (Agent $e $p1) (Patient $e $p2)) (And (Recipient $e $p1) (Theme $e $p2))))
(: p52_422e7119715f (Implication (And (Member $e catch) (Recipient $e $p1) (Theme $e $p2)) (And (Agent $e $p1) (Patient $e $p2))))
; catch: In ⇄ Location
(: p52_2f30f3ecd6a3 (Implication (And (Member $e catch) (In $e $p1)) (Location $e $p1)))
(: p52_a48da6c475fc (Implication (And (Member $e catch) (Location $e $p1)) (In $e $p1)))
; drive: Patient ⇄ Theme
(: p52_26751b1c27e7 (Implication (And (Member $e drive) (Patient $e $p1)) (Theme $e $p1)))
(: p52_c5b9374196c6 (Implication (And (Member $e drive) (Theme $e $p1)) (Patient $e $p1)))
; escort: Patient ⇄ Theme
(: p52_2ef7c79e40d4 (Implication (And (Member $e escort) (Patient $e $p1)) (Theme $e $p1)))
(: p52_e1f67ef56a9e (Implication (And (Member $e escort) (Theme $e $p1)) (Patient $e $p1)))
; hand: PartOf ⇄ Possession
(: p52_882b7934acc7 (Implication (And (Member $x hand) (PartOf $x $p1)) (Possession $x $p1)))
(: p52_ab04531edab5 (Implication (And (GroupOf $x hand) (PartOf $x $p1)) (Possession $x $p1)))
(: p52_2c9244aa654b (Implication (And (Member $x hand) (Possession $x $p1)) (PartOf $x $p1)))
(: p52_98befd068ee5 (Implication (And (GroupOf $x hand) (Possession $x $p1)) (PartOf $x $p1)))
; launch: Goal ⇄ Location
(: p52_4c6083133b54 (Implication (And (Member $e launch) (Goal $e $p1)) (Location $e $p1)))
(: p52_b71c1d4d62a6 (Implication (And (Member $e launch) (Location $e $p1)) (Goal $e $p1)))
; place: Patient ⇄ Theme
(: p52_16bd5bf7443d (Implication (And (Member $e place) (Patient $e $p1)) (Theme $e $p1)))
(: p52_4cddd5428bdb (Implication (And (Member $e place) (Theme $e $p1)) (Patient $e $p1)))
; pour: Goal ⇄ Location
(: p52_6ab325408609 (Implication (And (Member $e pour) (Goal $e $p1)) (Location $e $p1)))
(: p52_4c883e7352b3 (Implication (And (Member $e pour) (Location $e $p1)) (Goal $e $p1)))
; put: Goal ⇄ Location
(: p52_35f2c91c68d1 (Implication (And (Member $e put) (Goal $e $p1)) (Location $e $p1)))
(: p52_9a1b521d73ca (Implication (And (Member $e put) (Location $e $p1)) (Goal $e $p1)))
; ride: In ⇄ Location
(: p52_e8473f6a4ca7 (Implication (And (Member $e ride) (In $e $p1)) (Location $e $p1)))
(: p52_865a8e6f85f9 (Implication (And (Member $e ride) (Location $e $p1)) (In $e $p1)))
; ride: Patient ⇄ Theme
(: p52_9975323d11d5 (Implication (And (Member $e ride) (Patient $e $p1)) (Theme $e $p1)))
(: p52_a469fd26e338 (Implication (And (Member $e ride) (Theme $e $p1)) (Patient $e $p1)))
; sprinkle: Goal ⇄ Location
(: p52_bb37410f19ef (Implication (And (Member $e sprinkle) (Goal $e $p1)) (Location $e $p1)))
(: p52_44aa60905aed (Implication (And (Member $e sprinkle) (Location $e $p1)) (Goal $e $p1)))
; stir_up: Patient ⇄ Theme
(: p52_ae838d92e5fd (Implication (And (Member $e stir_up) (Patient $e $p1)) (Theme $e $p1)))
(: p52_cfb422805f26 (Implication (And (Member $e stir_up) (Theme $e $p1)) (Patient $e $p1)))
; tongue: PartOf ⇄ Possession
(: p52_ad3dfd728cbf (Implication (And (Member $x tongue) (PartOf $x $p1)) (Possession $x $p1)))
(: p52_c1019a4487ac (Implication (And (GroupOf $x tongue) (PartOf $x $p1)) (Possession $x $p1)))
(: p52_edbe264e6257 (Implication (And (Member $x tongue) (Possession $x $p1)) (PartOf $x $p1)))
(: p52_c4582ec6de96 (Implication (And (GroupOf $x tongue) (Possession $x $p1)) (PartOf $x $p1)))
```

## The others with a strict yes behind them

| correspondence | status | its yes families | loose | why |
|---|---|---|---|---|
| add: Goal ⇄ To | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| bite ⇄ carry: Agent, Patient ⇄ Theme | candidate | 1 | 0 | too little support: 1 yes family of its own |
| chat ⇄ talk: Agent, CoAgent ⇄ To | candidate | 1 | 0 | too little support: 1 yes family of its own |
| check ⇄ look: Agent ⇄ Experiencer, Patient ⇄ Stimulus | candidate | 1 | 0 | too little support: 1 yes family of its own |
| clean ⇄ pour: Agent, Patient ⇄ Goal | candidate | 1 | 0 | too little support: 1 yes family of its own |
| climb: Path ⇄ Up | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| cross ⇄ walk: Agent, Path ⇄ Across | candidate | 1 | 0 | too little support: 1 yes family of its own |
| jump ⇄ make_a_jump: Agent, Source ⇄ Off | candidate | 1 | 0 | too little support: 1 yes family of its own |
| kick ⇄ score: Agent, Goal ⇄ Patient | candidate | 1 | 0 | too little support: 1 yes family of its own |
| look ⇄ study: Experiencer ⇄ Agent, Stimulus ⇄ Patient | candidate | 1 | 0 | too little support: 1 yes family of its own |
| man: In ⇄ With | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| own ⇄ owner: Holder ⇄ Bearer, Theme | candidate | 1 | 0 | too little support: 1 yes family of its own |
| pack ⇄ place: Agent, Goal ⇄ Location, Theme | candidate | 1 | 0 | too little support: 1 yes family of its own |
| place ⇄ put: Agent, Location ⇄ Goal, Theme | candidate | 1 | 0 | too little support: 1 yes family of its own |
| put ⇄ sprinkle: Agent, Goal ⇄ Location | candidate | 1 | 0 | too little support: 1 yes family of its own |
| put ⇄ sprinkle: Agent, Goal ⇄ Location, Theme ⇄ Patient | candidate | 1 | 0 | too little support: 1 yes family of its own |
| rain ⇄ walk: On ⇄ Agent | candidate | 1 | 0 | too little support: 1 yes family of its own |
| ride ⇄ surf: Agent, Theme ⇄ Patient | candidate | 1 | 0 | too little support: 1 yes family of its own |
| run: Across ⇄ Location | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| snow: Of ⇄ PartOf | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| stare ⇄ study: Experiencer ⇄ Agent, Stimulus ⇄ Patient | candidate | 1 | 0 | too little support: 1 yes family of its own |
| stir_up: Goal ⇄ Into | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| stroll ⇄ walk: Agent, Location ⇄ In | candidate | 1 | 0 | too little support: 1 yes family of its own |
| type: Location ⇄ On | candidate | 1 | 0 | too little support: 1 yes family of its own, 1 for its change over 1 class |
| climb: Location ⇄ Path | rejected | 1 | 0 | forward: the parses tell the two apart in 2 of 5 descriptions (Small children are climbing a statue in a park — Path is sk_statue_1, not sk_park_1); back: the parses tell the two apart in 2 of 18 descriptions (Small children are climbing a statue in a park — Location is sk_park_1, not sk_statue_1) |
| jump: Goal ⇄ Location | rejected | 1 | 0 | forward: the parses tell the two apart in 3 of 24 descriptions (A dog is jumping into the air in the country — Location is sk_country_1, not sk_air_1); back: the parses tell the two apart in 3 of 41 descriptions (A dog is jumping into the air in the country — Goal is sk_air_1, not sk_country_1) |

## The contrast tests

Each on a scene built from the sentence a direction was proposed from, its facts plainly stated, with one more participant of the
same kind in an unrelated relation, an individual of another class that bears the same relations to it, and one more modifier.
Only that direction's rules are loaded.

| test | the rule must | questions passed | failed | undecided |
|---|---|---|---|---|
| original | give the mapping's conclusion | 244 | 0 | 0 |
| swap | not give a relation to another participant, nor the sentence with two participants exchanged | 622 | 0 | 0 |
| third_entity | not draw an added participant in, nor apply to an individual of another class | 630 | 0 | 0 |
| negation | give nothing where the first description is denied | 244 | 0 | 0 |
| modifier | not give a modifier that is not there; of a second event, its time and place, not the first doer's manner | 272 | 0 | 0 |

The fifth test reads the parses of the mining share: does the rule ever give one relation two different participants?
67 of the 421 correspondences do, 2 of them with a strict yes.

## Similar fillers

The 152 event slots with 5 families of fillers or more, the most alike first (the weighed cosine of their fillers):
a filler says what could stand there, and only a paraphrase that it is the same participant.

| within one class | | between two classes | |
|---|---|---|---|
| catch.Recipient / catch.Theme: 0.61 | fish, dog, man | put_away.Agent / remove.Agent: 0.62 | person, woman, man |
| talk.Agent / talk.To: 0.43 | recruit, officer, boy, woman | drop.Agent / remove.Agent: 0.61 | man, person, woman |
| jump.Location / jump.Source: 0.4 | pyramid, ramp, side, wall | put_away.Agent / watch.Experiencer: 0.58 | girl, woman, person |
| run.Location / run.Through: 0.39 | path, wave, grass, field | cut.Agent / remove.Agent: 0.57 | man, person, woman |
| jump.Goal / jump.Location: 0.3 | air, ground, wall, car | do.Agent / get.Agent: 0.56 | biker, man |
| jump.Goal / jump.Source: 0.25 | pool, wall | arrive.Agent / leave.Agent: 0.52 | bride, groom, person |
| play.Agent / play.CoAgent: 0.24 | mother, cat, boy, dog | pose.Agent / wear.Agent: 0.52 | model, kid, girl, boy |
| look.Agent / look.Experiencer: 0.22 | cat, kid, boy, woman | draw.Agent / put_away.Agent: 0.5 | girl, woman, person, man |

## The admitted rules together

Round 3 asked the same tests with the rules of every admitted correspondence whose class the scene has, and §5.4's rewrites of words beside
them, and whether any relation gets a participant that the mappings together do not give it. Held back: 0 for a chain, 0 for a failed question.

## Manual evaluation

A reading of the admitted rules by hand, of 2026-12-18, printed from `role_filler.review.json` beside this page. It changes nothing above or below: the
statuses, the rules handed on and every score are the method's own. A verdict is tied to a direction by the names of its rules, and a rule is named by
its text: it stays with the rule for as long as the run admits it unchanged.

How the rules were read: Every sentence of the run — mining share, evaluation share and check set, 7,077 sentences — whose stated facts meet a rule's premise: 439 conclusions in 353 sentences. Each was asked of the engine with the rules of its direction alone, and each is concluded. Read beside them: what follows from a conclusion one step on, through the sentence's own rules and the background's; for a place, the preposition before its noun in the sentence; for every conclusion, the type the catalog declares for the relation; and which directions of the evaluation hold with the rule in a proof. Not read: the correspondences that are not admitted, and §5.4's rewrites.

What counted as right: A conclusion is right where it names the same participant by a relation that the parser itself uses for that participant with this word, fits the type the catalog declares for the relation, and nothing false follows from it. It is not held to the catalog's description of the relation: by that a bike that is ridden is no Patient, since nothing changes it — and neither are the parses that say so, from which the rules were learned.

- admitted directions: 32 — keep 25, remove for now 7, not reviewed 0
- directions that come to hold below with a rule to remove in a proof: none

| correspondence | direction | rules | verdict | conclusions read | of these wrong | why, or a remark |
|---|---|---|---|---|---|---|
| add: Patient ⇄ Theme | Patient → Theme | `p52_c63cbb57c0e7` | **remove for now** | 18 | 4 | It also applies to "the index added 11.98 points", where the parser's `Patient` is the one that gains: the rule calls it the `Theme`, which with this verb is what is added, and no parse of the run does. The weakest of the removals: not supported there, and not shown false |
| add: Patient ⇄ Theme | Theme → Patient | `p52_1c697f7b151c` | **remove for now** | 11 | 7 | Learned from butter added to a mixer, the rule also applies to "he added, …": there what was said, a clause, becomes a `Patient`, which the catalog declares for an entity or a class |
| boil: In ⇄ Location | In → Location | `p52_d20c16b24d9a` | keep | 2 | 0 | — |
| boil: In ⇄ Location | Location → In | `p52_2dca00e29591` | **remove for now** | 4 | 0 | The step of ride's rule: a role does not say which preposition it came from. No conclusion of the run is wrong, because every sentence it applies to says "in"; it is removed for the reasoning, not for a sentence |
| catch: Agent ⇄ Recipient, Patient ⇄ Theme | Agent → Recipient, Patient → Theme | `p52_3b78914011e8` | keep | 8 | 0 | — |
| catch: Agent ⇄ Recipient, Patient ⇄ Theme | Recipient → Agent, Theme → Patient | `p52_422e7119715f` | keep | 40 | 0 | — |
| catch: In ⇄ Location | In → Location | `p52_2f30f3ecd6a3` | keep | 1 | 0 | — |
| catch: In ⇄ Location | Location → In | `p52_a48da6c475fc` | **remove for now** | 6 | 0 | The step of ride's rule: a role does not say which preposition it came from. No conclusion of the run is wrong, because every sentence it applies to says "in"; it is removed for the reasoning, not for a sentence |
| drive: Patient ⇄ Theme | Patient → Theme | `p52_26751b1c27e7` | keep | 4 | 0 | — |
| drive: Patient ⇄ Theme | Theme → Patient | `p52_c5b9374196c6` | keep | 16 | 0 | — |
| escort: Patient ⇄ Theme | Patient → Theme | `p52_2ef7c79e40d4` | keep | 1 | 0 | — |
| escort: Patient ⇄ Theme | Theme → Patient | `p52_e1f67ef56a9e` | keep | 3 | 0 | — |
| hand: PartOf ⇄ Possession | PartOf → Possession | `p52_882b7934acc7`, `p52_ab04531edab5` | keep | 23 | 0 | One loose conclusion: in "It features clasped hands …" the hands are a design's |
| hand: PartOf ⇄ Possession | Possession → PartOf | `p52_2c9244aa654b`, `p52_98befd068ee5` | **remove for now** | 13 | 2 | Where the owner is several people, what they own is taken for one of them: `PartOf` is also the atom for a member of a group, so the sentence's own rule over the members applies to the hands — they hold beers and sit around a table |
| launch: Goal ⇄ Location | Goal → Location | `p52_4c6083133b54` | keep | 1 | 0 | A destination ("into …", "onto …") becomes the place where the event holds; with this verb the parser itself writes either for "in / on …" |
| launch: Goal ⇄ Location | Location → Goal | `p52_b71c1d4d62a6` | keep | 1 | 0 | Would be wrong for a place that is no destination; the run has no such sentence with this verb |
| place: Patient ⇄ Theme | Patient → Theme | `p52_16bd5bf7443d` | keep | 3 | 0 | — |
| place: Patient ⇄ Theme | Theme → Patient | `p52_4cddd5428bdb` | keep | 11 | 0 | — |
| pour: Goal ⇄ Location | Goal → Location | `p52_6ab325408609` | keep | 30 | 0 | A destination ("into …", "onto …") becomes the place where the event holds; with this verb the parser itself writes either for "in / on …" |
| pour: Goal ⇄ Location | Location → Goal | `p52_4c883e7352b3` | keep | 1 | 0 | Would be wrong for a place that is no destination; the run has no such sentence with this verb |
| put: Goal ⇄ Location | Goal → Location | `p52_35f2c91c68d1` | keep | 23 | 0 | A destination ("into …", "onto …") becomes the place where the event holds; with this verb the parser itself writes either for "in / on …" |
| put: Goal ⇄ Location | Location → Goal | `p52_9a1b521d73ca` | keep | 1 | 0 | Would be wrong for a place that is no destination; the run has no such sentence with this verb |
| ride: In ⇄ Location | In → Location | `p52_e8473f6a4ca7` | keep | 3 | 0 | "In a race" and "in the event" are no places; the parser itself writes `Location` for the same phrase in the paired sentence |
| ride: In ⇄ Location | Location → In | `p52_865a8e6f85f9` | **remove for now** | 53 | 37 | `Location` is the role of an "in", an "on" and an "at" phrase alike, so the rule writes "in" where the sentence has another preposition: 36 times "on", once "at" |
| ride: Patient ⇄ Theme | Patient → Theme | `p52_9975323d11d5` | keep | 7 | 0 | Three pairs of the evaluation share come to hold with ride's two rules, both ways: the only rules here with which a direction does |
| ride: Patient ⇄ Theme | Theme → Patient | `p52_a469fd26e338` | keep | 138 | 0 | Three pairs of the evaluation share come to hold with ride's two rules, both ways: the only rules here with which a direction does |
| sprinkle: Goal ⇄ Location | Goal → Location | `p52_bb37410f19ef` | keep | 2 | 0 | A destination ("into …", "onto …") becomes the place where the event holds; with this verb the parser itself writes either for "in / on …" |
| sprinkle: Goal ⇄ Location | Location → Goal | `p52_44aa60905aed` | keep | 3 | 0 | Would be wrong for a place that is no destination; the run has no such sentence with this verb |
| stir_up: Patient ⇄ Theme | Patient → Theme | `p52_ae838d92e5fd` | keep | 1 | 0 | — |
| stir_up: Patient ⇄ Theme | Theme → Patient | `p52_cfb422805f26` | keep | 2 | 0 | — |
| tongue: PartOf ⇄ Possession | PartOf → Possession | `p52_ad3dfd728cbf`, `p52_c1019a4487ac` | keep | 3 | 0 | — |
| tongue: PartOf ⇄ Possession | Possession → PartOf | `p52_edbe264e6257`, `p52_c4582ec6de96` | **remove for now** | 6 | 4 | As for hand: the tongues of two boys wear hats. And where the owner is one of a group, the background's transitivity of `PartOf` makes the tongue a member of that group too: it looks up at the camera |

### To remove for now

**add: Patient ⇄ Theme, Patient → Theme.** It also applies to "the index added 11.98 points", where the parser's `Patient` is the one that gains: the rule calls it the `Theme`, which with this verb is what is added, and no parse of the run does. The weakest of the removals: not supported there, and not shown false. It would come back with: a premise that tells the senses of the word apart.

```
(: p52_c63cbb57c0e7 (Implication (And (Member $e add) (Patient $e $p1)) (Theme $e $p1)))
```

| in the sentence | the rule concludes |
|---|---|
| The technology-laced Nasdaq Composite Index added 11.98 points, or 0.72 percent, to 1,680.42. | `(Theme sk_add_1 sk_nasdaq_composite_index_1)` |
| Gemstar's shares gathered up 2.6 percent, adding 14 cents to $5.49 at the close. | `(Theme sk_add_1 sk_group_1)` |

**add: Patient ⇄ Theme, Theme → Patient.** Learned from butter added to a mixer, the rule also applies to "he added, …": there what was said, a clause, becomes a `Patient`, which the catalog declares for an entity or a class. It would come back with: a premise that tells the senses of the word apart.

```
(: p52_1c697f7b151c (Implication (And (Member $e add) (Theme $e $p1)) (Patient $e $p1)))
```

| in the sentence | the rule concludes |
|---|---|
| "Your withdrawal from our country is inevitable, whether it happens today or tomorrow," added the voice, which signed off giving the date as "mid-September." | `(Patient sk_add_1 (Member sk_withdrawal_1 inevitable))` |
| "These despicable acts were committed by killers whose only faith is hate," Bush said, adding that the United States will find the killers. | `(Patient sk_add_1 (And (Member sk_find_1 find) (Agent sk_find_1 sk_united_states_1) (Patient sk_find_1 sk_group_2) (Future sk_find_1)))` |

**boil: In ⇄ Location, Location → In.** The step of ride's rule: a role does not say which preposition it came from. No conclusion of the run is wrong, because every sentence it applies to says "in"; it is removed for the reasoning, not for a sentence. It would come back with: nothing, since a role does not say which preposition it came from; the cure is in the parses, where the same "in …" phrase after one verb is `In` in one sentence and `Location` in another.

```
(: p52_2dca00e29591 (Implication (And (Member $e boil) (Location $e $p1)) (In $e $p1)))
```

**catch: In ⇄ Location, Location → In.** The step of ride's rule: a role does not say which preposition it came from. No conclusion of the run is wrong, because every sentence it applies to says "in"; it is removed for the reasoning, not for a sentence. It would come back with: nothing, since a role does not say which preposition it came from; the cure is in the parses, where the same "in …" phrase after one verb is `In` in one sentence and `Location` in another.

```
(: p52_a48da6c475fc (Implication (And (Member $e catch) (Location $e $p1)) (In $e $p1)))
```

**hand: PartOf ⇄ Possession, Possession → PartOf.** Where the owner is several people, what they own is taken for one of them: `PartOf` is also the atom for a member of a group, so the sentence's own rule over the members applies to the hands — they hold beers and sit around a table. It would come back with: a premise that the owner is one individual, or a catalog that tells a member of a group from a part of a whole.

```
(: p52_2c9244aa654b (Implication (And (Member $x hand) (Possession $x $p1)) (PartOf $x $p1)))
(: p52_98befd068ee5 (Implication (And (GroupOf $x hand) (Possession $x $p1)) (PartOf $x $p1)))
```

| in the sentence | the rule concludes | and then, through another rule |
|---|---|---|
| Two blokes are sitting around a table and holding beers in their hands | `(PartOf sk_group_2 sk_group_1)` | `(Agent (sk_hold sk_group_2) sk_group_2)` |
| Two guys are sitting around a table and holding beers in their hands | `(PartOf sk_group_3 sk_group_1)` | `(Agent (sk_sit sk_group_3) sk_group_3)` |

**ride: In ⇄ Location, Location → In.** `Location` is the role of an "in", an "on" and an "at" phrase alike, so the rule writes "in" where the sentence has another preposition: 36 times "on", once "at". It would come back with: nothing, since a role does not say which preposition it came from; the cure is in the parses, where the same "in …" phrase after one verb is `In` in one sentence and `Location` in another.

```
(: p52_865a8e6f85f9 (Implication (And (Member $e ride) (Location $e $p1)) (In $e $p1)))
```

| in the sentence | the rule concludes |
|---|---|
| A woman is riding on an elephant | `(In sk_ride_1 sk_elephant_1)` |
| People are riding two camels at the beach | `(In sk_ride_1 sk_beach_1)` |
| A man on a motorcycle is riding on a track and waving | `(In sk_ride_1 sk_track_1)` |
| A young man and a woman are riding bikes on the boardwalk near the ocean | `(In sk_ride_1 sk_boardwalk_1)` |

**tongue: PartOf ⇄ Possession, Possession → PartOf.** As for hand: the tongues of two boys wear hats. And where the owner is one of a group, the background's transitivity of `PartOf` makes the tongue a member of that group too: it looks up at the camera. It would come back with: a premise that the owner is one individual, or a catalog that tells a member of a group from a part of a whole.

```
(: p52_edbe264e6257 (Implication (And (Member $x tongue) (Possession $x $p1)) (PartOf $x $p1)))
(: p52_c4582ec6de96 (Implication (And (GroupOf $x tongue) (Possession $x $p1)) (PartOf $x $p1)))
```

| in the sentence | the rule concludes | and then, through another rule |
|---|---|---|
| Two young boys are wearing hats and sticking their colored tongues out | `(PartOf sk_group_2 sk_group_1)` | `(Agent (sk_wear sk_group_2) sk_group_2)` |
| Two young girls are wearing hats and sticking their colored tongues out | `(PartOf sk_group_3 sk_group_1)` | `(Agent (sk_wear sk_group_3) sk_group_3)` |
| Two young boys are looking up at the camera and one is sticking out his tongue | `(PartOf sk_tongue_1 sk_boy_1)` | `(Experiencer (sk_look sk_tongue_1) sk_tongue_1)` |
| Two young girl are looking up at the camera and one is sticking out his tongue | `(PartOf sk_tongue_1 sk_girl_1)` | `(Experiencer (sk_look_up sk_tongue_1) sk_tongue_1)` |

## The evaluation share: SICK

Both rule sets are asked with 1600 steps a question, wherever one of their rules can change the answer. A sentence is parsed IN PART where the parser left
something of it unmapped: it states less than it says, and what it does not state is not asked either, so that a direction to it holds too easily.

| the pairs | the rules | pairs made equivalent | of these, no paraphrase by the label | the share of the paraphrases | directions that hold | of these, denied by the label | the share of the entailed directions |
|---|---|---|---|---|---|---|---|
| 3879, both sentences parsed whole | no mined rule | 151 | 0 | 0.288 | 481 | 0 | 0.291 |
|  | §5.4's admitted rewrites | 175 | 0 | 0.333 | 532 | 0 | 0.322 |
|  | these rules in place of §5.4's general rewrites | 174 | 0 | 0.331 | 529 | 0 | 0.32 |
| 160, one or both parsed in part | no mined rule | 3 | 3 | 0.0 | 21 | 10 | 0.153 |
|  | §5.4's admitted rewrites | 3 | 3 | 0.0 | 21 | 10 | 0.153 |
|  | these rules in place of §5.4's general rewrites | 3 | 3 | 0.0 | 21 | 10 | 0.153 |
| 4039, all | no mined rule | 154 | 3 | 0.277 | 502 | 10 | 0.285 |
|  | §5.4's admitted rewrites | 178 | 3 | 0.321 | 553 | 10 | 0.315 |
|  | these rules in place of §5.4's general rewrites | 177 | 3 | 0.319 | 550 | 10 | 0.313 |

- §5.4's admitted rewrites: 51 directions come to hold (entails 51)
- these rules in place of §5.4's general rewrites: 48 directions come to hold (entails 48)
- whether or not the direction then holds, §5.4's general rewrites answer 133 of the 19390 questions that the failing directions miss (by label, questions in directions: contradicts 19 in 19; entails 26 in 24; neutral 88 in 88)
- whether or not the direction then holds, these rules answer 50 of the 19390 questions that the failing directions miss (by label, questions in directions: contradicts 3 in 3; entails 12 in 12; neutral 35 in 29)

To be read, 3 directions: the two differ on it, or the label denies it and it comes to hold.

| pair | label | parsed | §5.4 | in place | the rules of the one that holds | sentences |
|---|---|---|---|---|---|---|
| sick-6054 x>y | entails | whole | holds | fails | (PartOf $v1 $v2) → (Possession $v1 $v2) | The little dog is grabbing the bedroom slipper with its mouth funnily ‖ The little dog is grabbing the bedroom slipper with its mouth |
| sick-7433 x>y | entails | whole | holds | fails | (Possession $v1 $v2) → (PartOf $v1 $v2) | A man is sitting on a train and resting his hand against his face ‖ The man is sitting on the train and resting his hand against his face |
| sick-7433 y>x | entails | whole | holds | fails | (PartOf $v1 $v2) → (Possession $v1 $v2) | A man is sitting on a train and resting his hand against his face ‖ The man is sitting on the train and resting his hand against his face |

## The evaluation share: MRPC

Both rule sets are asked with 1600 steps a question, wherever one of their rules can change the answer. A sentence is parsed IN PART where the parser left
something of it unmapped: it states less than it says, and what it does not state is not asked either, so that a direction to it holds too easily.

| the pairs | the rules | pairs made equivalent | of these, no paraphrase by the label | the share of the paraphrases |
|---|---|---|---|---|
| 55, both sentences parsed whole | no mined rule | 0 | 0 | 0.0 |
|  | §5.4's admitted rewrites | 0 | 0 | 0.0 |
|  | these rules in place of §5.4's general rewrites | 0 | 0 | 0.0 |
| 207, one or both parsed in part | no mined rule | 6 | 1 | 0.037 |
|  | §5.4's admitted rewrites | 6 | 1 | 0.037 |
|  | these rules in place of §5.4's general rewrites | 6 | 1 | 0.037 |
| 262, all | no mined rule | 6 | 1 | 0.029 |
|  | §5.4's admitted rewrites | 6 | 1 | 0.029 |
|  | these rules in place of §5.4's general rewrites | 6 | 1 | 0.029 |

- §5.4's admitted rewrites: 1 direction comes to hold (paraphrase 1)
- these rules in place of §5.4's general rewrites: 0 directions come to hold (none)
- whether or not the direction then holds, §5.4's general rewrites answer 2 of the 1623 questions that the failing directions miss (by label, questions in directions: non-paraphrase 1 in 1; paraphrase 1 in 1)
- whether or not the direction then holds, these rules answer 0 of the 1623 questions that the failing directions miss (by label, questions in directions: none)

To be read, 1 direction: the two differ on it, or the label denies it and it comes to hold.

| pair | label | parsed | §5.4 | in place | the rules of the one that holds | sentences |
|---|---|---|---|---|---|---|
| mrpc-test-0744 x>y | paraphrase | whole | holds | fails | (PartOf $v1 $v2) → (Possession $v1 $v2) | Mr. Bremer said Iran continued to interfere in fledgling political reconstruction, including Tehran s intelligence service. ‖ Mr. Bremer said that Iran, including its intelligence service, continued to interfere in fledgling political reconstruction. |

§5.4's own evaluation of its rewrites differs from the one here on 0 directions of the two shares.

## The check set: the GLUE diagnostic pairs

Expert labels; nothing is mined from these pairs. A denied direction that comes to hold is an error of the rule or of a parse that does not state
what tells the two sentences apart, so each is listed.

| the pairs | the rules | pairs made equivalent | of these, no paraphrase by the label | the share of the paraphrases | directions that hold | of these, denied by the label | the share of the entailed directions |
|---|---|---|---|---|---|---|---|
| 130, both sentences parsed whole | no mined rule | 7 | 0 | 0.206 | 31 | 3 | 0.257 |
|  | §5.4's admitted rewrites | 7 | 0 | 0.206 | 33 | 3 | 0.275 |
|  | these rules in place of §5.4's general rewrites | 7 | 0 | 0.206 | 31 | 3 | 0.257 |
| 308, one or both parsed in part | no mined rule | 42 | 29 | 0.157 | 152 | 80 | 0.282 |
|  | §5.4's admitted rewrites | 43 | 30 | 0.157 | 155 | 82 | 0.286 |
|  | these rules in place of §5.4's general rewrites | 42 | 29 | 0.157 | 152 | 80 | 0.282 |
| 438, all | no mined rule | 49 | 29 | 0.171 | 183 | 83 | 0.275 |
|  | §5.4's admitted rewrites | 50 | 30 | 0.171 | 188 | 85 | 0.283 |
|  | these rules in place of §5.4's general rewrites | 49 | 29 | 0.171 | 183 | 83 | 0.275 |

- §5.4's admitted rewrites: 5 directions come to hold (contradicts 1, entails 3, neutral 1)
- these rules in place of §5.4's general rewrites: 0 directions come to hold (none)
- whether or not the direction then holds, §5.4's general rewrites answer 20 of the 1287 questions that the failing directions miss (by label, questions in directions: contradicts 2 in 2; entails 8 in 8; neutral 10 in 10)
- whether or not the direction then holds, these rules answer 0 of the 1287 questions that the failing directions miss (by label, questions in directions: none)

To be read, 5 directions: the two differ on it, or the label denies it and it comes to hold.

| pair | label | parsed | §5.4 | in place | the rules of the one that holds | sentences |
|---|---|---|---|---|---|---|
| gluediag-133 x>y | entails | whole | holds | fails | (Patient $v1 $v2) → (Theme $v1 $v2) | We propose models of the probability distribution from which the attested vowel inventories have been drawn. ‖ We propose models of the probability distribution. |
| gluediag-135 x>y | entails | whole | holds | fails | (Patient $v1 $v2) → (Theme $v1 $v2) | We propose models of the probability distribution from a restricted space of linear functions. ‖ We propose models of the probability distribution. |
| gluediag-244 x>y | neutral | in part | holds | fails | (Theme $v1 $v2) → (Patient $v1 $v2) | Russia vowed Tuesday to retaliate if Britain imposes sanctions in response to a suspected chemical attack on British soil and dema ‖ Russia vowed Tuesday to retaliate if Britain imposes sanctions in response to a chemical attack on British soil and demanded acces |
| gluediag-244 y>x | entails | in part | holds | fails | (Patient $v1 $v2) → (Theme $v1 $v2) | Russia vowed Tuesday to retaliate if Britain imposes sanctions in response to a suspected chemical attack on British soil and dema ‖ Russia vowed Tuesday to retaliate if Britain imposes sanctions in response to a chemical attack on British soil and demanded acces |
| gluediag-425 y>x | contradicts | in part | holds | fails | (Theme $v1 $v2) → (Patient $v1 $v2) | The topic for the current sentence is drawn based on the topic of the preceding sentence (or word) rather than on the global docum ‖ The topic for the current sentence is drawn based on the global document-level topic distribution in vanilla LDA. |

### The 52 changes of a relation in the check set, put to the tests

Refuted by a contrast test or the clash test: 5 of 24 where the experts let neither direction follow, 0 of 16 where one follows,
2 of 12 where both do. The tests guard the form of a mapping: they catch two participants exchanged, not a change that is well formed
and says something else (that only a label or a paraphrase tells), and they also refuse an exchange that the verb allows ("met with").

| the change | the experts | refuted by | sentences |
|---|---|---|---|
| ask: Agent ⇄ Recipient | neutral / neutral | clash | Mueller’s team asked former senior Justice Department officials for information. ‖ Mueller’s team was asked for information. |
| ask: Agent ⇄ Recipient | neutral / neutral | clash | Everyone should be afraid of the part when he asked Congress to allow his cabinet secretaries to terminate who ‖ Everyone should be afraid of the part when he was asked to allow his cabinet secretaries to terminate whoever  |
| ask: Agent ⇄ Recipient, Recipient ⇄ Agent | neutral / neutral | swap, clash | Mueller’s team asked former senior Justice Department officials for information. ‖ Mueller’s team was asked for information by former senior Justice Department officials. |
| ask: Agent ⇄ Recipient, Recipient ⇄ Agent | neutral / neutral | swap, clash | President Trump will ask Republican lawmakers to use a controversial White House framework as the baseline for ‖ Republican lawmakers will ask President Trump to use a controversial White House framework as the baseline for |
| give: Recipient ⇄ Theme, Theme ⇄ Recipient | neutral / neutral | swap, clash | This gives the model a sense of the implied action dynamics of the verb between the agent and the world. ‖ This gives the model to a sense of the implied action dynamics of the verb between the agent and the world. |
| meet: Agent ⇄ CoAgent | entails / entails | clash | The head of Russia's foreign spy service met with top U.S. intelligence officials, despite existing sanctions. ‖ Top U.S. intelligence officials met with the head of Russia's foreign spy service, despite existing sanctions. |
| meet: Agent ⇄ CoAgent | entails / entails | clash | The head of Russia's foreign spy service met with top U.S. intelligence officials, despite existing sanctions. ‖ Top U.S. intelligence officials met with the head of Russia's foreign spy service, despite existing sanctions. |
| acquire: From ⇄ Source | entails / entails | — | In this paper, we present an approach to acquire trivial physical knowledge from unstructured natural language ‖ We present in this paper an approach to acquire trivial physical knowledge from unstructured natural language  |
| assign ⇄ distinguish: Patient, To ⇄ From | entails / entails | — | All of these are today seen as younger synonyms of other species or as nomina dubia, and are not assigned to A ‖ All of these are today seen as younger synonyms of other species or as nomina dubia, and are distinguished fro |
| attach: Theme ⇄ To | entails / neutral | — | They should be attached to the lifting mechanism in the faucet. ‖ They should be attached to the lifting mechanism. |
| bake: Beneficiary ⇄ Patient | neutral / neutral | — | I baked him a cake. ‖ I baked him. |
| betroth ⇄ betrothed: Patient ⇄ Bearer, To ⇄ Theme | neutral / neutral | — | At the age of 24, she was betrothed to Prince Albert Victor, Duke of Clarence and Avondale, the eldest son of  ‖ At the age of 24, she was betrothed to Prince Albert Victor, Duke of Clarence and Avondale, the eldest able-bo |
| change ⇄ hardening: In ⇄ Of | neutral / entails | — | The announcement represents a significant hardening of Britain's posture toward Russia, with which it has had  ‖ The announcement represents a significant change in Britain's posture toward Russia, with which it has had a v |
| compute: For ⇄ Over | entails / entails | — | A distribution is then computed over these actions using a softmax function and particular actions are chosen  ‖ Logits are then computed for these actions and particular actions are chosen according to a softmax over these |
| content: Of ⇄ PartOf | neutral / neutral | — | This paper presents an approach for understanding the contents of these message vectors by translating them in ‖ This paper presents an approach for understanding the contents of these message vectors by translating them in |
| content: Of ⇄ Possession | entails / entails | — | This paper presents an approach for understanding the contents of these message vectors by translating them in ‖ This paper presents an approach for understanding these message vectors' content by translating them into natu |
| demand: Patient ⇄ Theme | entails / neutral | — | Russia vowed Tuesday to retaliate if Britain imposes sanctions in response to a suspected chemical attack on B ‖ Russia vowed Tuesday to retaliate if Britain imposes sanctions in response to a chemical attack on British soi |
| deny: Patient ⇄ Recipient | neutral / entails | — | After being denied, he grew angry and ignored the police officer's warnings to relax, so he was handcuffed and ‖ After being denied, he grew angry and ignored the police officer's warnings to relax, so he was arrested. |
| deny: Patient ⇄ Recipient | contradicts / contradicts | — | After being denied, he grew angry and ignored the police officer's warnings to relax, so he was handcuffed and ‖ After being denied, he grew angry and ignored the police officer's warnings to relax, so he was escorted home. |
| drag: Goal ⇄ Source | contradicts / contradicts | — | We were dragging the bin into the garage when she had an unfortunate realization. ‖ We were dragging the bin out of the garage when she had an unfortunate realization. |
| draw: Patient ⇄ Theme | contradicts / contradicts | — | The topic for the current sentence is drawn based on the topic of the preceding sentence (or word) rather than ‖ The topic for the current sentence is drawn based on the global document-level topic distribution in vanilla L |
| eat: CoAgent ⇄ Patient | neutral / neutral | — | I ate pizza with some friends. ‖ I ate some friends. |
| end: PartOf ⇄ Patient | entails / neutral | — | It is the clearest evidence yet that Xi plans to rule beyond the end of this second term, in 2023, taking Chin ‖ Xi's second term ends in 2023. |
| find: Experiencer ⇄ Recipient, Stimulus ⇄ Theme | contradicts / contradicts | — | Last time I visited was nearly 6 months ago and I am still finding husky fur on my socks. ‖ Last time I visited was more than 6 months ago and I am still finding husky fur on my socks. |
| find: Patient ⇄ Stimulus | neutral / neutral | — | Last time I visited was nearly 6 months ago and I am still finding husky fur on my socks. ‖ Last time I visited my friend was nearly 6 months ago and I am still finding husky fur on my socks. |
| get_down: Location ⇄ On | entails / entails | — | The man gets down on one knee and inspects the bottom of the elephant's foot only to find a large thorn deeply ‖ The man gets down on one knee and inspects the bottom of the foot of the elephant only to find a large thorn d |
| have ⇄ say: Holder ⇄ Experiencer | neutral / neutral | — | Temple said that the business was facing difficulties, but didn't have a chance of going into the red. ‖ Temple didn't have a chance of going into the red. |
| important ⇄ straightforward: In ⇄ Location | neutral / neutral | — | In example (1) it is quite straightforward to see the exaggerated positive sentiment used in order to convey s ‖ In example (1) it is quite important to see the exaggerated positive sentiment used in order to convey strong  |
| invade ⇄ invasion: Patient ⇄ Of | entails / entails | — | During World War II, the five remaining Greek boats were sunk by Axis aircraft during the German invasion of G ‖ During World War II, the five remaining Greek boats were sunk by Axis aircraft when the Germans invaded Greece |
| measure: Agent ⇄ Bearer, Patient ⇄ Theme | entails / entails | — | To assess the reliability of ratings, we calculated the intra-class correlation coefficient (ICC), which measu ‖ To assess the unreliability of ratings, we calculated the intra-class correlation coefficient (ICC), which mea |
| move: By ⇄ Possession | entails / entails | — | Wal-Mart's recent move is tied to its continuing efforts to beat back competition against retailers like Amazo ‖ The recent move by Wal-Mart is tied to its continuing efforts to beat back competition against retailers like  |
| occupy: Before ⇄ During | contradicts / contradicts | — | The regiment returned to Baltimore on May 13, when Major General Benjamin F. Butler occupied the city with sev ‖ Long before May 13, Major General Benjamin F. Butler occupied the city with several Union regiments in anticip |
| offer_up: Patient ⇄ Theme | neutral / neutral | — | Musk decided to offer up his personal Tesla roadster. ‖ Musk decided to offer up his personal yacht. |
| overshadow: Agent ⇄ Bearer, Patient ⇄ Theme | entails / neutral | — | The climbing beans choked the corn, and the squash grew so big that it overshadowed several adjacent rows of b ‖ The squash overshadowed several adjacent rows of beans. |
| overshadow: Patient ⇄ Theme | neutral / neutral | — | The climbing beans choked the corn, and the squash grew so big that it overshadowed several adjacent rows of b ‖ The corn overshadowed several adjacent rows of beans. |
| pay ⇄ see: Agent ⇄ Experiencer | neutral / entails | — | There was a book I was trying to import and I saw that it was finally available with Amazon Prime shipping and ‖ I waited until Prime availability and paid a higher sticker price for a book so I could get free 2-day shippin |
| pay ⇄ see: Agent ⇄ Experiencer | contradicts / contradicts | — | There was a book I was trying to import and I saw that it was finally available with Amazon Prime shipping and ‖ I waited until Prime availability and paid a higher Shipping & Handling fee to have a book in 2 days vs. 2 wee |
| propose: Patient ⇄ Theme | entails / neutral | — | We propose models of the probability distribution from which the attested vowel inventories have been drawn. ‖ We propose models of the probability distribution. |
| propose: Patient ⇄ Theme | entails / neutral | — | We propose models of the probability distribution from a restricted space of linear functions. ‖ We propose models of the probability distribution. |
| sample: From ⇄ Source | entails / neutral | — | We consider some context words as positive examples and sample negatives at random from the dictionary. ‖ We consider some words as positive examples and sample negatives at random from the dictionary. |
| sample: From ⇄ Source | neutral / neutral | — | We consider some context words as positive examples and sample negatives at random from the dictionary. ‖ We consider all context words as positive examples and sample many negatives at random from the dictionary. |
| sample: From ⇄ Source | neutral / entails | — | We consider some context words as positive examples and sample negatives at random from the dictionary. ‖ We consider many context words as positive examples and sample negatives at random from the dictionary. |
| sample: From ⇄ Source | neutral / entails | — | We consider all context words as positive examples and sample negatives at random from the dictionary. ‖ We consider all words as positive examples and sample negatives at random from the dictionary. |
| sample: Patient ⇄ Theme | entails / neutral | — | We consider some context words as positive examples and sample negatives at random from the dictionary. ‖ We consider some words as positive examples and sample negatives at random from the dictionary. |
| sample: Patient ⇄ Theme | neutral / entails | — | We consider all context words as positive examples and sample negatives at random from the dictionary. ‖ We consider all words as positive examples and sample negatives at random from the dictionary. |
| shift: Agent ⇄ Patient | neutral / neutral | — | The leading car gradually shifted to the left lane. ‖ The leading car shifted to the third gear. |
| show: Recipient ⇄ To | neutral / entails | — | Weird that you want to show something to a stack of papers. ‖ Weird that you want to show this video to a stack of papers. |
| sink: Patient ⇄ Theme | neutral / neutral | — | During World War II, the five remaining Greek boats were sunk by Axis aircraft during the German invasion of G ‖ During World War II, the five remaining Greek boats were sunk by Axis aircraft during the Greek invasion of Ge |
| skip: Goal ⇄ To | contradicts / contradicts | — | Just watched the first 15 minutes, got bored, skipped to the magic bit, it's funnier as a GIF. ‖ Just watched the first 30 minutes, got bored, skipped to the magic bit, it's funnier as a GIF. |
| speak: CoAgent ⇄ With | entails / entails | — | Tillerson cut his trip short Monday to fly home, and his spokesman said Tuesday that the secretary of state wa ‖ Tillerson cut his trip short Monday to go home by air, and his spokesman said Tuesday that the secretary of st |
| specify: Agent ⇄ Bearer | neutral / entails | — | This attribute group specifies prominent body parts involved in carrying out the action. ‖ This attribute group specifies prominent limbs involved in carrying out the action. |
| talk: Recipient ⇄ To | entails / entails | — | I was driving through my neighborhood a few weeks ago, and there was a lady holding a child's hand, standing o ‖ A few weeks ago, I was driving through my neighborhood, and there was a lady holding a child's hand, standing  |

## The admitted changes over every class

A measurement, no admission: a correspondence is admitted for its class. How many descriptions of the mining share, whatever the class, have the
first relation, and in how many of these the second is somebody else's — there the parses tell the two apart, and a rule for every class would
confuse them. The last column: the event templates of the catalog that state both roles of one event (— where one of the two is no role of the event's own).

| the change | admitted for | §5.4 admits it for every class | told apart, → | told apart, ← | an example | stated together by |
|---|---|---|---|---|---|---|
| Patient ⇄ Theme | add, drive, escort, place, ride, stir_up | yes | 0 of 1704 | 0 of 576 | — | none |
| Goal ⇄ Location | launch, pour, put, sprinkle | no | 10 of 149 | 10 of 883 | Teams of inspectors walked into a restricted area at one park without being stopped; others took pictures of sensitive areas witho | — |
| In ⇄ Location | boil, catch, ride | no | 3 of 292 | 3 of 883 | A classroom full of students is looking attentively in the same direction inside a bamboo structure | — |
| PartOf ⇄ Possession | hand, tongue | yes | 2 of 222 | 2 of 342 | He played four seasons in Miami, including the Dolphins' 27-17 loss to Washington in the Super Bowl. | — |
| Agent ⇄ Recipient, Patient ⇄ Theme | catch | no | 0 of 1332 | 32 of 85 | In a separate complaint, the FTC alleged that AOL and CompuServe failed to deliver timely $400 rebates to consumers. | communication, transfer |

## Parameters

`{"min_confidence": 0.1, "polarity_cut": 0.5, "coref_threshold": 0.99, "beam": 64, "loose_yes": ["mrpc"], "steps": 1600, "min_own_families": 1, "min_change_families": 2, "min_two_class_families": 2}`

Questions the engine did not answer (an error or a stall; undecided in a test, not derived elsewhere): round1 2, round2 0, round3 0, round4 0.

