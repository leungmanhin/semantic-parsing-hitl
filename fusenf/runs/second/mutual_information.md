# Mutual information of run `second` — 2026-12-20 04:41

§5.3: which two units — frequent connected patterns (§5.1) and single lifted atoms — stand together in one sentence more often than chance puts them together, counted once a family and scored by pointwise mutual information with a family-bootstrap interval; where the two come from is a label, never a filter. A frequent pattern is admitted as a PACK, a named conjunction, only when on held-out families it predicts a further atom of its sentence better than every part of every cut does. Every row is a CANDIDATE with its evidence, not a finding.

- key dials: `{"polarity": "three", "tense": "evidence", "habitual": "evidence"}`
- parameters: `{"views": ["lexicalized", "shape"], "bootstrap": 1000, "seed": 1, "level": 0.95, "margin": 0.1, "probe_min_families": 5, "probe_min_held_out": 3, "min_target_families": 3, "exclusion_expected": 5.0, "keep": 2}`; the miner's: `{"min_atoms": 2, "max_atoms": 5, "min_families": 3, "support_role": "mine", "max_variables": null, "exclude_heads": [], "max_embeddings": 200000, "derived_rule_templates": ["distribution"]}`
- corpus: 6,388 sentences in 1,346 families ({'evaluate': 586, 'mine': 760}), of 2 datasets: `mrpc` with 477 `mine` families and 269 held out; `sick` with 283 `mine` families and 317 held out. The 760 families of the `mine` share score every pair and choose each pattern's target; the other 586 are held out: they are counted beside the scores and they test the targets.
- time (s): {'lexicalized': {'collect': 16.0, 'bootstrap': 0.1, 'cuts': 8.0, 'probe': 1.4, 'pairs': 1.4, 'total': 29.1}, 'shape': {'collect': 100.7, 'bootstrap': 0.1, 'cuts': 42.1, 'probe': 3.9, 'pairs': 0.9, 'total': 157.2}, 'total': 188.8}

## The result

**lexicalized**: 59,710 bound pairs scored, the cuts of 13,355 patterns, and 6,352 sentence pairs recorded. Of the 338 bound pairs that reach the pmi of the 100th strongest (7.25; patterns in at least 5 mining families), 338 have two parts that share a template instance, 0 join different instances through a distribution rule, 0 join different instances without one and 0 are mixed. The residual probe — its test exact and made within datasets — tested 133 patterns in the plain reading and admitted 78, against 1.14 expected by luck; in the echo-free reading it tested 27 and admitted 1, against 0.19 expected by luck.

**shape**: 300,845 bound pairs scored, the cuts of 51,387 patterns, and 6,731 sentence pairs recorded. Of the 189 bound pairs that reach the pmi of the 100th strongest (6.98; patterns in at least 5 mining families), 167 have two parts that share a template instance, 22 join different instances through a distribution rule, 0 join different instances without one and 0 are mixed. The residual probe — its test exact and made within datasets — tested 129 patterns in the plain reading and admitted 47, against 0.82 expected by luck; in the echo-free reading it tested 31 and admitted 0, against 0.20 expected by luck.

## How many

| view | units | patterns | bound pairs | from one template instance | different instances, through a distribution rule | different instances, without one | mixed | positive | negative | exclusion |
|---|---|---|---|---|---|---|---|---|---|---|
| lexicalized | 8,661 | 13,355 | 59,710 | 41,910 | 9,750 | **7,709** | 341 | 55,108 | 4,598 | 2,018 |
| shape | 1,947 | 51,387 | 300,845 | 222,088 | 34,247 | **40,975** | 3,535 | 247,972 | 52,851 | 27,918 |

The strongest bound pairs by pmi, among those of patterns in at least 5 mining families, in the classes of the table above — every pair that reaches the pmi of that place, since many pairs share a pmi:

| view | place | pmi of that place | pairs that reach it | from one template instance | different instances, through a distribution rule | different instances, without one | mixed |
|---|---|---|---|---|---|---|---|
| lexicalized | 100 | 7.25 | 338 | 338 | 0 | 0 | 0 |
| lexicalized | 500 | 6.98 | 1,301 | 1,301 | 0 | 0 | 0 |
| shape | 100 | 6.98 | 189 | 167 | 22 | 0 | 0 |
| shape | 500 | 6.76 | 506 | 471 | 35 | 0 | 0 |

The corpus mixes 2 datasets (`mrpc` with 477 mining families, `sick` with 283 mining families). Two units typical of one dataset stand together above the chance of the whole share for that reason alone — by at most log2(N / N_d) bits: 0.67 for `mrpc`, 1.43 for `sick` — and two units of different datasets stay apart. Every score therefore has the score against the chance WITHIN datasets beside it (*within*): the families expected together when each dataset is taken on its own, added up. 2,487 of the 55,108 positive bound pairs of the lexicalized view are not above it; 14,138 of the 247,972 positive bound pairs of the shape view are not above it.

What each column counts:

- *units*: the different single lifted atoms of the `mine` share, each renamed on its own (`Agent($e1,$x1)`).
- *patterns*: §5.1's frequent connected patterns, mined again here (at least 3 `mine` families); one record each in `mutual_information/packs.<view>.jsonl`.
- *bound pairs*: every way of cutting a pattern into two connected parts, each cut once. The two parts share the variables the cut goes through: that is the pair's alignment, and why such a pair is BOUND. Two connected units that share a variable make a connected pattern, so the cuts of the patterns are all the bound pairs up to the largest pattern.
- *from one template instance*: in every `mine` match some atom of one part and some atom of the other were emitted by one template instance of the parse (an event's class and its agent from one `activity` instance). Such a pair recurs because the template does.
- *different instances, through a distribution rule*: the two parts never come from one instance, but the pattern uses the rule the `distribution` template derives from other instances' atoms — it says again of each member what is said of the group, so the pair restates the parse.
- ***different instances, without one***: the pairs the text puts together — read these first.
- *mixed*: one instance in some matches, different instances in others.
- *positive* / *negative*: the sign of the pmi; *exclusion*: a bound pair whose whole interval lies below zero. Chance here is the two parts standing anywhere in a family; a binding is a narrower event than that, so two widespread parts are easily below it.
- Every one of these is a label on the records. Nothing is dropped.

## The strongest pairs: lexicalized

### Different template instances, without a distribution rule

The bound pairs whose parts never come from one template instance, in patterns that use no distribution rule and are the largest of their match class (the patterns with exactly these mining sentences), ranked by the interval's lower bound — at most one row a pattern, its best such cut.

| id | source | mining families | held-out families | part families | pmi | within | interval | times chance | the cut: part a ‖ part b | shared | an example |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-L011427 | freq-pattern-L011427 | 4 | 1 | 5 · 4 | 7.25 | 5.82 | [6.25, 8.57] | 152.0× | `Coref($x1,$x2) & Member($x2,dog) & PartOf($x4,$x1) ‖ LocatedIn($x3,$x4) & Member($x4,mouth)` | $x4 | A dog in the backyard is carrying black fur in a basket in its mouth. |
| mutual-information-L011417 | freq-pattern-L011417 | 4 | 2 | 4 · 4 | 7.57 | 6.90 | [6.11, 9.57] | 190.0× | `Bearer($e1,$x1) & Member($e1,wife) & Member($x2,male) & Theme($e1,$x2) ‖ Member($x1,wife)` | $x1 | Peterson, a former fertilizer salesman, is charged with murder in the deaths of  |
| mutual-information-L011393 | freq-pattern-L011393 | 4 | 6 | 5 · 5 | 6.93 | 5.50 | [5.89, 8.57] | 121.6× | `Agent($e1,$x1) & Coref($x2,$x1) & Member($x1,dog) & PartOf($x3,$x2) ‖ Member($x3,mouth)` | $x3 | A dog which is furry and black is in a backyard and is carrying a basket in its  |
| mutual-information-L007712 | freq-pattern-L007712 | 4 | 6 | 5 · 5 | 6.93 | 5.50 | [5.89, 8.57] | 121.6× | `Coref($x1,$x2) & Member($x2,dog) & PartOf($x3,$x1) ‖ Member($x3,mouth)` | $x3 | A dog which is furry and black is in a backyard and is carrying a basket in its  |
| mutual-information-L003479 | freq-pattern-L003479 | 5 | 0 | 6 · 6 | 6.72 | 5.30 | [5.83, 8.57] | 105.6× | `Agent($e1,$x1) & Member($x1,group) ‖ Of($x1,person)` | $x1 | A big group of people are standing and two are sitting on the couch |
| mutual-information-L006429 | freq-pattern-L006429 | 6 | 3 | 7 · 7 | 6.54 | 5.11 | [5.75, 7.98] | 93.1× | `Agent($e1,$x1) & Member($e1,perform) & Patient($e1,$x2) ‖ Member($x2,trick)` | $x2 | A magic trick is being performed by the magician |
| mutual-information-L001281 | freq-pattern-L001281 | 4 | 2 | 8 · 5 | 6.25 | 5.82 | [4.98, 7.57] | 76.0× | `Member($x1,body) ‖ Of($x1,water)` | $x1 | A young black child is waiting on the edge of a body of water near some buckets |
| mutual-information-L007624 | freq-pattern-L007624 | 4 | 2 | 7 · 5 | 6.44 | 5.02 | [4.66, 7.57] | 86.9× | `Agent($e1,$x1) & Member($e2,dress) & Patient($e2,$x1) ‖ In($e2,black)` | $e2 | A man dressed in black is wearing inline skates and performing acrobatics on a r |
| mutual-information-L011420 | freq-pattern-L011420 | 4 | 1 | 18 · 4 | 5.40 | 4.73 | [4.66, 6.11] | 42.2× | `Coref($x1,$x2) & Coref($x3,$x2) & Member($x1,male) ‖ Member($e1,wife) & Theme($e1,$x1)` | $x1 | Peterson, 31, is charged with two counts of first-degree murder in the slayings  |
| mutual-information-L000959 | freq-pattern-L000959 | 5 | 0 | 14 · 6 | 5.50 | 5.07 | [4.62, 6.40] | 45.2× | `Member($x1,group) ‖ Of($x1,person)` | $x1 | A big group of people are standing and two are sitting on the couch |
| mutual-information-L011400 | freq-pattern-L011400 | 4 | 2 | 6 · 7 | 6.18 | 4.75 | [4.57, 7.57] | 72.4× | `Agent($e1,$x1) & Location($e1,$x2) & Member($e1,perform) & Patient($e1,$x3) ‖ Member($x3,trick)` | $x3 | A man dressed in black is wearing inline skates and performing a trick on a rail |
| mutual-information-L006990 | freq-pattern-L006990 | 5 | 2 | 9 · 11 | 5.26 | 4.59 | [4.18, 6.31] | 38.4× | `Experiencer($e1,$x1) & In($e1,$x2) & Member($e1,say) ‖ Member($x2,statement)` | $x2 | "This decision is clearly incorrect," FTC Chairman Timothy Muris said in a writt |
| mutual-information-L010717 | freq-pattern-L010717 | 5 | 1 | 6 · 18 | 5.14 | 3.71 | [4.18, 5.98] | 35.2× | `Agent($e1,$x1) & Member($e1,chase) & Member($x1,dog) & Patient($e1,$x2) ‖ Member($x2,ball)` | $x2 | A ball is being chased by a dog on the grass |
| mutual-information-L006968 | freq-pattern-L006968 | 5 | 1 | 6 · 18 | 5.14 | 3.71 | [4.18, 5.98] | 35.2× | `Agent($e1,$x1) & Member($e1,chase) & Patient($e1,$x2) ‖ Member($x2,ball)` | $x2 | A ball is being chased by a dog on the grass |
| mutual-information-L006954 | freq-pattern-L006954 | 5 | 3 | 10 · 11 | 5.11 | 3.69 | [4.03, 5.98] | 34.5× | `Agent($e1,$x1) & In($x1,$x2) & Member($x1,man) ‖ Member($x2,hat)` | $x2 | A man in a hat is walking through a store |
| mutual-information-L006991 | freq-pattern-L006991 | 5 | 2 | 10 · 11 | 5.11 | 4.44 | [3.98, 6.14] | 34.5× | `Experiencer($e1,$x1) & In($e1,$x2) & Theme($e1,§1) ‖ Member($x2,statement)` | $x2 | "September and third quarter data confirm that demand in the global semiconducto |
| mutual-information-L003086 | freq-pattern-L003086 | 6 | 9 | 6 · 36 | 4.40 | 4.56 | [3.98, 4.93] | 21.1× | `Coref($x1,$x2) & Member($x2,woman) ‖ Member($x1,female)` | $x1 | A woman is turning her back from the view of a city |
| mutual-information-L003090 | freq-pattern-L003090 | 6 | 2 | 14 · 11 | 4.89 | 4.22 | [3.96, 5.81] | 29.6× | `Experiencer($e1,$x1) & In($e1,$x2) ‖ Member($x2,statement)` | $x2 | "September and third quarter data confirm that demand in the global semiconducto |
| mutual-information-L003502 | freq-pattern-L003502 | 5 | 1 | 5 · 36 | 4.40 | 4.31 | [3.96, 4.93] | 21.1× | `Coref($x1,$x2) & Member($x2,female) ‖ Member($x1,female)` | $x1 | She countersued for $125 million, saying Gruner & Jahr broke its contract with h |
| mutual-information-L003679 | freq-pattern-L003679 | 4 | 1 | 4 · 36 | 4.40 | 4.56 | [3.96, 4.93] | 21.1× | `rule consequent:$r1 ▸ Member($x1,young) [graded] & Coref($x2,$x1) ‖ Member($x2,female)` | $x2 | A young woman is getting a tattoo on her hand |
| mutual-information-L007698 | freq-pattern-L007698 | 4 | 2 | 4 · 36 | 4.40 | 4.31 | [3.96, 4.93] | 21.1× | `Coref($x1,$x2) & Coref($x3,$x2) & Member($x1,female) ‖ Member($x3,female)` | $x3 | She countersued for $125 million, saying Gruner & Jahr broke its contract with h |
| mutual-information-L007603 | freq-pattern-L007603 | 4 | 9 | 4 · 36 | 4.40 | 4.56 | [3.93, 4.93] | 21.1× | `Agent($e1,$x1) & Coref($x2,$x1) & Member($x1,woman) ‖ Member($x2,female)` | $x2 | A woman is turning her back from the view of a city |
| mutual-information-L007668 | freq-pattern-L007668 | 4 | 1 | 36 · 4 | 4.40 | 3.06 | [3.93, 4.93] | 21.1× | `Agent($e1,$x1) & Member($e1,run) ‖ Member($x2,grass) & Through($e1,$x2)` | $e1 | Two animals are running through high grass |
| mutual-information-L007622 | freq-pattern-L007622 | 4 | 2 | 37 · 4 | 4.36 | 2.94 | [3.90, 4.87] | 20.5× | `Agent($e1,$x1) & Member($x1,woman) & Patient($e1,$x2) ‖ GroupOf($x2,egg)` | $x2 | A woman is beating two eggs in a bowl and using a whisk made of wire |
| mutual-information-L011405 | freq-pattern-L011405 | 4 | 1 | 5 · 18 | 5.08 | 3.65 | [3.87, 5.98] | 33.8× | `Agent($e1,$x1) & Location($e1,$x2) & Member($x1,dog) & Patient($e1,$x3) ‖ Member($x3,ball)` | $x3 | A ball is being chased by a dog on the grass |

### The raw top 10

The ten strongest bound pairs of any label, to show what leads without the labels.

| id | label | source | mining families | held-out families | part families | pmi | within | interval | times chance | the cut: part a ‖ part b | shared | an example |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-L010792 | one, derived rule | freq-pattern-L010792 | 4 | 1 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,fight) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,fight)` | $r1, $x1 | Two dogs are fighting for a frisbee in a lake |
| mutual-information-L010792 | one, derived rule | freq-pattern-L010792 | 4 | 1 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,fight) ‖ rule consequent:$r1 ▸ Member($e1,fight)` | $r1, $e1 | Two dogs are fighting for a frisbee in a lake |
| mutual-information-L010812 | one, derived rule | freq-pattern-L010812 | 4 | 2 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,talk) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,talk)` | $r1, $x1 | Two men are talking |
| mutual-information-L010812 | one, derived rule | freq-pattern-L010812 | 4 | 2 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,talk) ‖ rule consequent:$r1 ▸ Member($e1,talk)` | $r1, $e1 | Two men are talking |
| mutual-information-L000998 | one | freq-pattern-L000998 | 4 | 1 | 4 · 4 | 7.57 | 7.48 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Holder($e1,$x1) [denied] ‖ rule consequent:$r1 ▸ Member($e1,have) [denied]` | $r1, $e1 | Hovan, a resident of Trumbull, Conn., had worked as a bus driver since 1967 and  |
| mutual-information-L003602 | one | freq-pattern-L003602 | 4 | 1 | 4 · 4 | 7.57 | 7.48 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Holder($e1,$x1) [denied] ‖ rule consequent:$r1 ▸ Member($e1,have) [denied] & rule consequent:$r1 ▸ Theme($e1,$e2) [denied]` | $r1, $e1 | Hovan, a resident of Trumbull, Conn., had worked as a bus driver since 1967 and  |
| mutual-information-L003602 | one | freq-pattern-L003602 | 4 | 1 | 4 · 4 | 7.57 | 7.48 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Holder($e1,$x1) [denied] & rule consequent:$r1 ▸ Theme($e1,$e2) [denied] ‖ rule consequent:$r1 ▸ Member($e1,have) [denied]` | $r1, $e1 | Hovan, a resident of Trumbull, Conn., had worked as a bus driver since 1967 and  |
| mutual-information-L010992 | one, derived rule | freq-pattern-L010992 | 4 | 0 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Member($e1,eat) & rule consequent:$r1 ▸ Patient($e1,$x1) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Member($e2,eat) & Patient($e2,$x2)` | $r1, $x1 | The woman is eating some cut pieces of raw meat |
| mutual-information-L007187 | one, derived rule | freq-pattern-L007187 | 4 | 1 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Member($e1,fight) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,fight)` | $r1 | Two dogs are fighting for a frisbee in a lake |
| mutual-information-L007204 | one, derived rule | freq-pattern-L007204 | 4 | 2 | 4 · 4 | 7.57 | 6.14 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Member($e1,talk) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2) & Member($e2,talk)` | $r1 | Two men are talking |

## The strongest pairs: shape

### Different template instances, without a distribution rule

The bound pairs whose parts never come from one template instance, in patterns that use no distribution rule and are the largest of their match class (the patterns with exactly these mining sentences), ranked by the interval's lower bound — at most one row a pattern, its best such cut.

| id | source | mining families | held-out families | part families | pmi | within | interval | times chance | the cut: part a ‖ part b | shared | an example |
|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-S001670 | freq-pattern-S001670 | 4 | 2 | 11 · 11 | 4.65 | 4.44 | [2.65, 6.15] | 25.1× | `Coref($x1,$x2) [graded] ‖ Coref($x1,$x3) [graded]` | $x1 | Mahmud controlled access to Saddam and was frequently at his side. |
| mutual-information-S039439 | freq-pattern-S039439 | 4 | 2 | 96 · 4 | 2.98 | 2.34 | [2.62, 3.27] | 7.9× | `Member($e2,$c2) & Member($t1,$c3) & Time($e2,$t1) ‖ Member($e1,$c1) & Start($e1,$e2)` | $e2 | The value of the deal has increased since BP first announced it in February. |
| mutual-information-S018851 | freq-pattern-S018851 | 4 | 3 | 150 · 4 | 2.34 | 1.57 | [2.08, 2.55] | 5.1× | `Agent($e1,$x1) & GroupOf($x1,$c1) & Member($e1,$c2) ‖ Reciprocal($e1)` | $e1 | Football players in red and white are jumping and hugging each other |
| mutual-information-S030447 | freq-pattern-S030447 | 7 | 5 | 31 · 20 | 3.10 | 2.78 | [1.98, 3.91] | 8.6× | `Agent($e1,$x1) & Member($e1,$c2) & Member($e2,$c3) & Patient($e2,$x1) ‖ In($e2,$c1)` | $e2 | The rider dressed in orange is driving a motorcycle on one wheel |
| mutual-information-S039383 | freq-pattern-S039383 | 4 | 0 | 27 · 8 | 3.81 | 3.55 | [1.96, 4.70] | 14.1× | `GroupOf($x1,$c1) & PartOf($x2,$x1) ‖ Member($e1,$c2) & PartOf($x3,$x1) & Patient($e1,$x1)` | $x1 | Pat Anderson, the attorney representing the parents, Bob and Mary Schindler, dec |
| mutual-information-S032344 | freq-pattern-S032344 | 6 | 3 | 24 · 20 | 3.25 | 2.87 | [1.87, 4.10] | 9.5× | `Agent($e1,$x1) & Member($e1,$c2) & Member($x1,$c3) & Patient($e2,$x1) ‖ In($e2,$c1)` | $e2 | The rider dressed in orange is driving a motorcycle on one wheel |
| mutual-information-S039302 | freq-pattern-S039302 | 4 | 0 | 4 · 192 | 1.98 | 1.51 | [1.80, 2.17] | 4.0× | `Coref($x1,$x2) & Coref($x3,$x2) & Experiencer($e1,$x1) & Member($e1,$c1) ‖ Possession($x4,$x3)` | $x3 | TSMC feels that Syndia's actions are designed to interfere with TSMC's customer  |
| mutual-information-S039325 | freq-pattern-S039325 | 4 | 0 | 200 · 4 | 1.93 | 1.59 | [1.74, 2.12] | 3.8× | `Coref($x1,$x2) ‖ GroupOf($x2,$c1) & Member($e1,$c2) & Recipient($e1,$x2) & Theme($e1,§1)` | $x2 | Before the blast, Wells told police he had been forced to rob the bank and asked |
| mutual-information-S028683 | freq-pattern-S028683 | 9 | 1 | 99 · 14 | 2.30 | 2.18 | [1.46, 2.87] | 4.9× | `Coref($x1,$x2) & Member($x1,$c1) ‖ Coref($x3,$x2) & Member($x3,$c1) & Theme($e1,$x3)` | $x2 | Jim Eisenbrandt, Wittig's attorney, also was not available for comment immediate |
| mutual-information-S012909 | freq-pattern-S012909 | 8 | 2 | 9 · 192 | 1.81 | 1.34 | [1.36, 2.10] | 3.5× | `Coref($x1,$x2) & Coref($x3,$x2) & Coref($x4,$x2) ‖ Possession($x5,$x1)` | $x1 | Two women lost their battle in a British court yesterday to save their frozen em |
| mutual-information-S029305 | freq-pattern-S029305 | 8 | 10 | 14 · 103 | 2.08 | 1.79 | [1.22, 2.73] | 4.2× | `Agent($e1,$x1) & Coref($x2,$x1) & Member($x1,$c1) & Member($x1,(Narrow $c1 (Member $c2))) ‖ PartOf($x3,$x2)` | $x2 | A grey dog is bouncing a tennis ball on its head in a grass field |
| mutual-information-S019032 | freq-pattern-S019032 | 4 | 1 | 5 · 103 | 2.56 | 2.66 | [1.20, 3.11] | 5.9× | `Cardinality($x1,2) & GroupOf($x1,$c1) & PartOf($x2,$x1) ‖ PartOf($x3,$x1)` | $x1 | In Canada's capital of Ottawa, police reported two deaths possibly linked to the |
| mutual-information-S028679 | freq-pattern-S028679 | 9 | 1 | 37 · 43 | 2.10 | 1.71 | [1.11, 2.76] | 4.3× | `Bearer($e1,$x1) & Member($x1,$c1) & Theme($e1,$x2) ‖ Coref($x2,$x3) & Coref($x4,$x3)` | $x2 | Jim Eisenbrandt, Wittig's attorney, also was not available for comment immediate |
| mutual-information-S030488 | freq-pattern-S030488 | 7 | 3 | 10 · 131 | 2.02 | 1.61 | [1.11, 2.56] | 4.1× | `Coref($x1,$x2) & Coref($x3,$x2) & Member($x2,$c1) ‖ Member($x4,$c2) & Possession($x4,$x1)` | $x1 | A prosecutor said investigators were searching his home in Muenster in the prese |
| mutual-information-S028680 | freq-pattern-S028680 | 9 | 1 | 60 · 27 | 2.08 | 1.61 | [1.07, 2.75] | 4.2× | `Bearer($e1,$x1) & Theme($e1,$x2) ‖ Coref($x2,$x3) & Coref($x4,$x3) & Member($x2,$c1)` | $x2 | Jim Eisenbrandt, Wittig's attorney, also was not available for comment immediate |
| mutual-information-S028685 | freq-pattern-S028685 | 9 | 8 | 41 · 41 | 2.02 | 2.24 | [1.06, 2.70] | 4.1× | `Coref($x1,$x2) & Member($x1,$c1) & Member($x2,$c2) ‖ Patient($e1,$x3) & Possession($x3,$x1)` | $x1 | Children are surrounding a girl in a brown dress who is closing her eyes |
| mutual-information-S036541 | freq-pattern-S036541 | 4 | 4 | 332 · 4 | 1.19 | 0.61 | [1.05, 1.32] | 2.3× | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Member($x1,$c2) ‖ With($x2,$x1) & With($x2,$x3)` | $x1 | A person with a red hooded jacket and a black backpack is walking near a rocky w |
| mutual-information-S028002 | freq-pattern-S028002 | 11 | 4 | 21 · 119 | 1.74 | 1.32 | [1.03, 2.27] | 3.3× | `Member($e1,$c1) & Member($e2,$c2) & Patient($e1,$x1) & Patient($e2,$x1) ‖ Time($e2,$t1)` | $e2 | Spot gold was quoted at $358.65/359.15 an ounce at 0500 GMT, having darted as hi |
| mutual-information-S014866 | freq-pattern-S014866 | 6 | 5 | 349 · 6 | 1.12 | 0.42 | [1.02, 1.24] | 2.2× | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2) ‖ Outside($e1,$x2)` | $e1 | He had performed outside Cuba on several occasions, including shows in the US la |
| mutual-information-S016292 | freq-pattern-S016292 | 5 | 4 | 349 · 5 | 1.12 | 0.23 | [1.01, 1.24] | 2.2× | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2) ‖ Behind($e1,$x2)` | $e1 | The blond girl is dancing behind the sound equipment |
| mutual-information-S034961 | freq-pattern-S034961 | 5 | 5 | 349 · 5 | 1.12 | 0.23 | [1.01, 1.24] | 2.2× | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2) ‖ Member($x2,$c3) & Outside($e1,$x2)` | $e1 | A tiger is walking outside a cage |
| mutual-information-S017730 | freq-pattern-S017730 | 4 | 1 | 4 · 349 | 1.12 | 0.23 | [1.00, 1.24] | 2.2× | `Look ▸ Member($x1,$c1) ‖ Agent($e1,$x1) & Member($e1,$c2) & Member($x1,$c3)` | $x1 | A family, which looks happy, is posing by the fireplace |
| mutual-information-S039189 | freq-pattern-S039189 | 4 | 1 | 349 · 4 | 1.12 | 0.52 | [0.99, 1.24] | 2.2× | `Agent($e1,$x1) & Member($e1,$c2) & Member($x1,$c3) ‖ Manner($e1,$c1) & To($e1,$x2)` | $e1 | The woman is adding sugar to the meat slowly |
| mutual-information-S027172 | freq-pattern-S027172 | 14 | 11 | 20 · 192 | 1.47 | 1.77 | [0.97, 1.84] | 2.8× | `Agent($e1,$x1) & Agent($e2,$x1) & Coref($x2,$x1) & Member($e1,$c1) ‖ Possession($x3,$x2)` | $x2 | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| mutual-information-S034847 | freq-pattern-S034847 | 5 | 1 | 6 · 192 | 1.72 | 1.24 | [0.93, 2.09] | 3.3× | `Agent($e1,$x1) & Coref($x1,$x2) & Coref($x3,$x2) & Member($x3,$c1) ‖ Possession($x4,$x3)` | $x3 | "Yes, I do not wish to be present during this witness," Peterson, 31, calmly tol |

### The raw top 10

The ten strongest bound pairs of any label, to show what leads without the labels.

| id | label | source | mining families | held-out families | part families | pmi | within | interval | times chance | the cut: part a ‖ part b | shared | an example |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-S036910 | one, derived rule | freq-pattern-S036910 | 4 | 1 | 4 · 4 | 7.57 | 7.47 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Patient($e1,$x1) & rule consequent:$r1 ▸ To($e1,$x2) ‖ rule premise:$r1 ▸ PartOf($x1,$x3) & Patient($e2,$x3) & To($e2,$x2)` | $r1, $x1, $x2 | Goss said CIA Director George Tenet has provided the committee with 19 volumes o |
| mutual-information-S036911 | apart, derived rule | freq-pattern-S036911 | 4 | 1 | 4 · 4 | 7.57 | 7.47 | [6.40, 9.57] | 190.0× | `rule consequent:$r1 ▸ Patient($e1,$x1) & rule consequent:$r1 ▸ To($e1,$x2) ‖ GroupOf($x3,$c1) & Patient($e2,$x3) & To($e2,$x2)` | $x2 | Goss said CIA Director George Tenet has provided the committee with 19 volumes o |
| mutual-information-S037886 | one | freq-pattern-S037886 | 4 | 0 | 4 · 4 | 7.57 | 6.90 | [6.40, 9.57] | 190.0× | `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Member($e2,$c2) & Theme:$e1 ▸ Member($e4,$c2) ‖ Theme:$e1 ▸ Theme($e2,§1) & Theme:$e1 ▸ Theme($e4,§1)` | $e1, $e2, $e4 | "Poland, Spain and Germany, were ready to talk about a deal," he said. |
| mutual-information-S037886 | one | freq-pattern-S037886 | 4 | 0 | 4 · 4 | 7.57 | 6.90 | [6.40, 9.57] | 190.0× | `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Theme:$e1 ▸ Theme($e4,§1) ‖ Theme:$e1 ▸ Member($e2,$c2) & Theme:$e1 ▸ Member($e4,$c2) & Theme:$e1 ▸ Theme($e2,§1)` | $e1, $e2, $e4 | "Poland, Spain and Germany, were ready to talk about a deal," he said. |
| mutual-information-S035109 | one, derived rule | freq-pattern-S035109 | 4 | 5 | 4 · 4 | 7.57 | 6.14 | [6.25, 9.57] | 190.0× | `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule consequent:$r1/Not ▸ Patient($e1,$c1) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Not ▸ Agent($e2,$x2) & Not ▸ Patient($e2,$c1)` | $r1, $x1 | A group of children is not playing tambourines |
| mutual-information-S035109 | one, derived rule | freq-pattern-S035109 | 4 | 5 | 4 · 4 | 7.57 | 6.14 | [6.25, 9.57] | 190.0× | `rule consequent:$r1/Not ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Not ▸ Agent($e2,$x2) & Not ▸ Patient($e2,$c1) ‖ rule consequent:$r1/Not ▸ Patient($e1,$c1)` | $r1, $e1 | A group of children is not playing tambourines |
| mutual-information-S035138 | one, derived rule | freq-pattern-S035138 | 4 | 5 | 4 · 4 | 7.57 | 6.14 | [6.25, 9.57] | 190.0× | `rule consequent:$r1/Not ▸ Member($e1,$c1) & rule consequent:$r1/Not ▸ Patient($e1,$c2) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Not ▸ Agent($e2,$x2) & Not ▸ Patient($e2,$c2)` | $r1 | A group of children is not playing tambourines |
| mutual-information-S035138 | one, derived rule | freq-pattern-S035138 | 4 | 5 | 4 · 4 | 7.57 | 6.14 | [6.25, 9.57] | 190.0× | `rule consequent:$r1/Not ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Not ▸ Agent($e2,$x2) & Not ▸ Patient($e2,$c2) ‖ rule consequent:$r1/Not ▸ Patient($e1,$c2)` | $r1, $e1 | A group of children is not playing tambourines |
| mutual-information-S035152 | one, derived rule | freq-pattern-S035152 | 4 | 5 | 4 · 4 | 7.57 | 6.14 | [6.25, 9.57] | 190.0× | `rule consequent:$r1/Not ▸ Patient($e1,$c1) ‖ rule consequent:$r1 ▸ Not(§0) & rule premise:$r1 ▸ PartOf($x1,$x2) & Not ▸ Agent($e2,$x2) & Not ▸ Patient($e2,$c1)` | $r1 | A group of children is not playing tambourines |
| mutual-information-S035152 | one, derived rule | freq-pattern-S035152 | 4 | 5 | 4 · 4 | 7.57 | 6.14 | [6.25, 9.57] | 190.0× | `rule consequent:$r1/Not ▸ Patient($e1,$c1) & rule consequent:$r1 ▸ Not(§0) ‖ rule premise:$r1 ▸ PartOf($x1,$x2) & Not ▸ Agent($e2,$x2) & Not ▸ Patient($e2,$c1)` | $r1 | A group of children is not playing tambourines |

## The residual probe

A pattern is ELIGIBLE with at least 5 mining families and a bound pair of positive pmi. Its TARGET is one further single atom of its sentences, chosen on the `mine` share; it is written in its own variables — some such atom of the sentence, bound to the pattern's things or not. The pattern's rate — the share of its families where the target stands in a sentence with it — is held against EVERY part of every cut, in two ways: its GAIN over the part's rate, the part taken in the pattern's own mix of datasets, must reach the margin (0.1); and were its families a random draw of the part's families, made inside each dataset, as many with the target must come up with a chance — the TAIL — of at most 0.025 (half of 1 − 0.95). Among the atoms that pass this rule the one with the smallest tail is the target, then the larger gain, and the same test is made once on the held-out share (at least 3 families). Where no atom passes it, the best atom under the loosest setting of the grid is recorded all the same, so that the grid below can show what a looser setting would test. LUCK is the chance that the pattern's held-out families, drawn at random from those of its best part, pass all the same.

Two READINGS. In the PLAIN one any further atom counts. In the ECHO-FREE one an atom of the target counts only when it is not of a distribution rule and comes from another template instance than what it is counted with — than every atom of a pattern's first embedding; for a single atom, than some atom of that unit in the sentence. Otherwise the pattern predicts what the representation derives from it. There a part counts the target wherever the pattern does — a target atom free of the pattern's atoms is free of the part's atoms among them. A record's status follows the echo-free reading.

| | lexicalized, plain | lexicalized, echo-free | shape, plain | shape, echo-free |
|---|---|---|---|---|
| patterns | 13,355 | 13,355 | 51,387 | 51,387 |
| eligible | 4,709 | 4,709 | 19,677 | 19,677 |
| with a target (the loosest setting) | 215 | 71 | 215 | 59 |
| testable: with a target, enough held-out families | 182 | 61 | 187 | 56 |
| tested: the target passes on the mining share | 133 | 27 | 129 | 31 |
| admitted | 78 | 1 | 47 | 0 |
| expected to pass by luck | 1.145 | 0.188 | 0.825 | 0.204 |
| (pattern, target) combinations looked at | 39,070 | 17,372 | 250,643 | 132,355 |
| status `admitted` | 78 | 1 | 47 | 0 |
| status `not confirmed` | 55 | 26 | 82 | 31 |
| status `no target` | 4,553 | 4,678 | 19,531 | 19,645 |
| status `not eligible` | 8,646 | 8,646 | 31,710 | 31,710 |
| status `not testable` | 23 | 4 | 17 | 1 |

- *with a target*: an atom passes the loosest setting of the grid on the mining share; *testable*: and the pattern has at least 3 held-out families; *tested*: and its target passes the run's own setting on the mining share; *admitted*: and on the held-out share. A status of `no target` includes a target that passes only a looser setting.

### Sensitivity, plain reading

Every pattern's target kept as chosen: how many are tested and admitted, and how many would pass by luck, under each setting. A run at another setting would choose its own targets: outside this run's own setting a cell says what these targets would do there, not what that run would find.

| margin | level | lexicalized: tested | lexicalized: admitted | lexicalized: luck | shape: tested | shape: admitted | shape: luck |
|---|---|---|---|---|---|---|---|
| 0.05 | 0.90 | 182 | 88 | 2.916 | 187 | 59 | 3.041 |
| 0.05 | 0.95 | 145 | 82 | 1.287 | 142 | 51 | 0.989 |
| 0.05 | 0.99 | 94 | 57 | 0.117 | 70 | 36 | 0.077 |
| 0.10 | 0.90 | 166 | 84 | 2.557 | 171 | 55 | 2.674 |
| 0.10 | 0.95 **(the run's)** | 133 | 78 | 1.145 | 129 | 47 | 0.825 |
| 0.10 | 0.99 | 91 | 55 | 0.104 | 66 | 34 | 0.067 |
| 0.20 | 0.90 | 140 | 76 | 1.953 | 138 | 44 | 2.005 |
| 0.20 | 0.95 | 117 | 71 | 1.002 | 107 | 37 | 0.587 |
| 0.20 | 0.99 | 85 | 52 | 0.093 | 58 | 28 | 0.045 |

### Sensitivity, echo-free reading

Every pattern's target kept as chosen: how many are tested and admitted, and how many would pass by luck, under each setting. A run at another setting would choose its own targets: outside this run's own setting a cell says what these targets would do there, not what that run would find.

| margin | level | lexicalized: tested | lexicalized: admitted | lexicalized: luck | shape: tested | shape: admitted | shape: luck |
|---|---|---|---|---|---|---|---|
| 0.05 | 0.90 | 61 | 3 | 0.934 | 56 | 1 | 0.775 |
| 0.05 | 0.95 | 31 | 2 | 0.235 | 34 | 1 | 0.257 |
| 0.05 | 0.99 | 6 | 0 | 0.007 | 8 | 0 | 0.003 |
| 0.10 | 0.90 | 55 | 2 | 0.829 | 53 | 0 | 0.704 |
| 0.10 | 0.95 **(the run's)** | 27 | 1 | 0.188 | 31 | 0 | 0.204 |
| 0.10 | 0.99 | 5 | 0 | 0.005 | 7 | 0 | 0.001 |
| 0.20 | 0.90 | 43 | 0 | 0.603 | 41 | 0 | 0.519 |
| 0.20 | 0.95 | 25 | 0 | 0.179 | 26 | 0 | 0.167 |
| 0.20 | 0.99 | 5 | 0 | 0.005 | 6 | 0 | 0.001 |

### Admitted in the plain reading

The patterns the plain reading admits, by the held-out tail, the smallest first, then the larger gain (15 rows a view), each target with its ECHO label: `echo` — every family's target atom is of a derived rule or of one of the pattern's own template instances; `free` — in every family an atom of it is free of the pattern; `mixed` — in some. The standard rate of the best part (std) stands beside the part's counts over the whole share.

**lexicalized**: 78 admitted — by echo label: echo 74, mixed 3, free 1

| id | pattern | target | echo | free · derived · instance (mining families) | pattern, held out | best part, held out | tail, held out |
|---|---|---|---|---|---|---|---|
| mutual-information-L002099 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Location($e1,$x3)` | `rule consequent:$r1 ▸ Location($e1,$x1)` | echo | 0 · 60 · 0 | 0.98 (53/54) | 0.54 std · 53/103 | 3e-27 |
| mutual-information-L002163 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,play)` | `rule consequent:$r1 ▸ Member($e1,play)` | echo | 0 · 24 · 0 | 1.00 (18/18) | 0.32 std · 19/58 | 3.2e-15 |
| mutual-information-L002207 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,stand)` | `rule consequent:$r1 ▸ Member($e1,stand)` | echo | 0 · 17 · 0 | 1.00 (17/17) | 0.29 std · 17/59 | 3.6e-15 |
| mutual-information-L000226 | `rule consequent:$r1 ▸ Member($x1,black) [graded] & Member($x1,dog)` | `rule premise:$r1 ▸ Member($x1,(Narrow dog (Member black))) [graded]` | echo | 0 · 0 · 14 | 1.00 (20/20) | 0.47 std · 20/43 | 1e-12 |
| mutual-information-L002171 | `Agent($e1,$x1) & Cardinality($x1,2) & Location($e1,$x2)` | `rule consequent:$r1 ▸ Location($e1,$x1)` | echo | 0 · 23 · 0 | 0.92 (24/26) | 0.47 std · 24/51 | 3.7e-12 |
| mutual-information-L000166 | `rule consequent:$r1 ▸ Member($x1,white) [graded] & Member($x1,dog)` | `rule premise:$r1 ▸ Member($x1,(Narrow dog (Member white))) [graded]` | echo | 0 · 0 · 17 | 1.00 (20/20) | 0.49 std · 20/41 | 3.7e-12 |
| mutual-information-L002267 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,sit)` | `rule consequent:$r1 ▸ Member($e1,sit)` | echo | 0 · 16 · 0 | 1.00 (15/15) | 0.42 std · 15/38 | 1.6e-10 |
| mutual-information-L002468 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,walk)` | `rule consequent:$r1 ▸ Member($e1,walk)` | echo | 0 · 10 · 0 | 1.00 (9/9) | 0.23 std · 9/39 | 4.7e-09 |
| mutual-information-L000092 | `rule premise:$r1 ▸ PartOf($i1,$x1) & PartOf($x1,$x2)` | `rule consequent:$r1 ▸ PartOf($i1,$x1)` | echo | 0 · 27 · 0 | 1.00 (9/9) | 0.23 std · 9/39 | 1.5e-08 |
| mutual-information-L000523 | `rule premise:$r1 ▸ PartOf($i1,$x1) & On($x1,$x2)` | `rule consequent:$r1 ▸ On($i1,$x1)` | echo | 0 · 6 · 0 | 1.00 (10/10) | 0.31 std · 10/39 | 1.8e-08 |
| mutual-information-L002612 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,run)` | `rule consequent:$r1 ▸ Member($e1,run)` | echo | 0 · 8 · 0 | 1.00 (8/8) | 0.21 std · 8/38 | 2e-08 |
| mutual-information-L002102 | `rule consequent:$r1 ▸ Agent($e1,$x1) & Agent($e2,$x1) & Patient($e2,$x2)` | `rule consequent:$r1 ▸ Patient($e1,$x1)` | echo | 0 · 51 · 1 | 1.00 (39/39) | 0.83 std · 40/49 | 2.2e-08 |
| mutual-information-L000793 | `rule consequent:$r1 ▸ Member($x1,little) [graded] & Member($x1,girl)` | `rule premise:$r1 ▸ Member($x1,(Narrow girl (Member little))) [graded]` | echo | 0 · 0 · 5 | 1.00 (11/11) | 0.42 std · 11/26 | 1.3e-07 |
| mutual-information-L000623 | `rule consequent:$r1 ▸ Member($x1,little) [graded] & Member($x1,boy)` | `rule premise:$r1 ▸ Member($x1,(Narrow boy (Member little))) [graded]` | echo | 0 · 0 · 6 | 1.00 (10/10) | 0.38 std · 10/26 | 1.9e-07 |
| mutual-information-L000340 | `rule consequent:$r1 ▸ Member($x1,young) [graded] & Member($x1,boy)` | `rule premise:$r1 ▸ Member($x1,(Narrow boy (Member young))) [graded]` | echo | 0 · 0 · 10 | 1.00 (9/9) | 0.33 std · 9/28 | 2.1e-07 |

**shape**: 47 admitted — by echo label: echo 45, mixed 2, free 0

| id | pattern | target | echo | free · derived · instance (mining families) | pattern, held out | best part, held out | tail, held out |
|---|---|---|---|---|---|---|---|
| mutual-information-S002608 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Location($e1,$x3)` | `rule consequent:$r1 ▸ Location($e1,$x1)` | echo | 0 · 60 · 0 | 0.98 (53/54) | 0.54 std · 53/103 | 3e-27 |
| mutual-information-S002576 | `Agent($e1,$x1) & GroupOf($x1,$c1) & Location($e1,$x2)` | `rule consequent:$r1 ▸ Location($e1,$x1)` | echo | 0 · 61 · 0 | 0.91 (53/58) | 0.49 std · 54/122 | 7.3e-25 |
| mutual-information-S003025 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Patient($e1,$c1)` | `rule consequent:$r1 ▸ Patient($e1,$c1)` | echo | 0 · 22 · 0 | 1.00 (21/21) | 0.25 std · 21/88 | 5e-20 |
| mutual-information-S002995 | `Agent($e1,$x1) & GroupOf($x1,$c1) & Patient($e1,$c2)` | `rule consequent:$r1 ▸ Patient($e1,$c1)` | echo | 0 · 22 · 0 | 0.95 (21/22) | 0.25 std · 21/88 | 2e-19 |
| mutual-information-S003060 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Manner($e1,$c1)` | `rule consequent:$r1 ▸ Manner($e1,$c1)` | echo | 0 · 20 · 0 | 1.00 (18/18) | 0.20 std · 18/103 | 5.1e-18 |
| mutual-information-S002866 | `Agent($e1,$x1) & GroupOf($x1,$c1) & Manner($e1,$c2)` | `rule consequent:$r1 ▸ Manner($e1,$c1)` | echo | 0 · 20 · 0 | 0.86 (18/21) | 0.19 std · 20/105 | 5.6e-15 |
| mutual-information-S000146 | `rule consequent:$r1 ▸ Member($e1,$c1) [denied] & rule consequent:$r1 ▸ Member($e2,$c2) [denied]` | `rule consequent:$r1 ▸ Theme($e1,$e2) [denied]` | echo | 0 · 0 · 13 | 0.50 (19/38) | 0.12 std · 22/177 | 4.7e-13 |
| mutual-information-S002994 | `Agent($e1,$x1) & Cardinality($x1,2) & Location($e1,$x2)` | `rule consequent:$r1 ▸ Location($e1,$x1)` | echo | 0 · 23 · 0 | 0.92 (24/26) | 0.47 std · 24/51 | 3.7e-12 |
| mutual-information-S000159 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Member($e2,$c1) [denied]` | `rule consequent:$r1 ▸ Theme($e1,$e2) [denied]` | echo | 0 · 0 · 10 | 0.49 (18/37) | 0.12 std · 22/177 | 1.1e-11 |
| mutual-information-S003708 | `Agent($e1,$x1) & Cardinality($x1,2) & Patient($e1,$c1)` | `rule consequent:$r1 ▸ Patient($e1,$c1)` | echo | 0 · 10 · 0 | 1.00 (11/11) | 0.23 std · 21/90 | 3e-09 |
| mutual-information-S000241 | `rule premise:$r1 ▸ PartOf($i1,$x1) & PartOf($x1,$x2)` | `rule consequent:$r1 ▸ PartOf($i1,$x1)` | echo | 0 · 27 · 0 | 1.00 (9/9) | 0.23 std · 9/39 | 1.5e-08 |
| mutual-information-S000888 | `rule premise:$r1 ▸ PartOf($i1,$x1) & On($x1,$x2)` | `rule consequent:$r1 ▸ On($i1,$x1)` | echo | 0 · 6 · 0 | 1.00 (10/10) | 0.31 std · 10/39 | 1.8e-08 |
| mutual-information-S002634 | `rule consequent:$r1 ▸ Agent($e1,$x1) & Agent($e2,$x1) & Patient($e2,$x2)` | `rule consequent:$r1 ▸ Patient($e1,$x1)` | echo | 0 · 51 · 1 | 1.00 (39/39) | 0.83 std · 40/49 | 2.2e-08 |
| mutual-information-S002520 | `Agent($e1,$x1) & GroupOf($x2,$c1) & Patient($e1,$x2)` | `rule consequent:$r1 ▸ Agent($e1,$x1)` | echo | 0 · 63 · 0 | 0.89 (48/54) | 0.67 std · 52/84 | 3.4e-07 |
| mutual-information-S003131 | `rule consequent:$r1 ▸ Location($e1,$x1) & Location($e2,$x1) & Patient($e2,$x2)` | `rule consequent:$r1 ▸ Patient($e1,$x1)` | echo | 0 · 18 · 1 | 1.00 (12/12) | 0.45 std · 21/70 | 5.9e-07 |

### Admitted in the echo-free reading

Every pattern the echo-free reading admits, by the held-out tail, with its target, the rates of the pattern on each share (the families with the target / the families) and the standard rate of its best part (std) beside the part's counts over the whole share, gain, tail, luck, what a reader that sees the two parts of the first cut with different parts without their binding would find (unbound), and the atoms a pack would save (one replacement a sentence: the size less one).

**lexicalized**: 1 admitted

| id | pattern | target | pattern, mining | best part, mining | pattern, held out | best part, held out | gain, mining | tail, mining | gain, held out | tail, held out | luck | unbound: with target / families | atoms saved: mining · held out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-L000057 | `Member($x1,male) & Possession($x2,$x1)` | `Coref($x1,$x2)` | 0.92 (36/39) | 0.69 std · 75/110 | 0.96 (22/23) | 0.78 std · 44/57 | 0.23 | 3.2e-05 | 0.18 | 0.0068 | 0.0068 | mining 7/14 · held out 6/7 | 63 · 35 |

The packs as rules — printed, never loaded: no engine runs in this step and no rule is loaded anywhere.

```
(: p53_a2946fa98aa9 (Implication (And (Member $x1 male) (Possession $x2 $x1)) (Pack_a2946fa98aa9 $x1 $x2)) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))
(: p53_a2946fa98aa9_parts (Implication (Pack_a2946fa98aa9 $x1 $x2) (And (Member $x1 male) (Possession $x2 $x1))) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))
```

**shape**: 0 admitted

### A pack as a rule

A pack is written as two rules: the conjunction FOLDED into one pack atom that carries every variable of the pattern, and the pack atom UNFOLDED into the conjunction again; both with the truth value of a mined rule. They are printed and never loaded: no engine runs in this step. Only a pattern of plain asserted atoms is written so.

The rules of the admitted packs stand under their tables above.

### Tested and not confirmed, echo-free reading

Patterns whose target passes on the mining share and fails on the held-out share, by the mining tail, the smallest first, then the larger gain (15 rows a view); the standard rate of the best part (std) beside the part's counts over the whole share.

**lexicalized**

| id | pattern | target | pattern, mining | best part, mining | pattern, held out | best part, held out | gain, mining | tail, mining | gain, held out | tail, held out | luck | unbound: with target / families | atoms saved: mining · held out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-L000157 | `Recipient($e1,$x1) & Theme($e1,§1)` | `Coref($x1,$x2)` | 0.83 (15/18) | 0.57 std · 24/52 | 0.54 (7/13) | 0.45 std · 18/46 | 0.26 | 0.0033 | 0.09 | 0.32 | 0.0035 | mining 4/5 · held out 1/3 | 25 · 19 |
| mutual-information-L003426 | `Agent($e1,$x1) & Coref($x2,$x1) & With($e1,$x3)` | `Member($x1,mouth)` | 0.60 (3/5) | 0.12 std · 3/34 | 0.00 (0/3) | 0.11 std · 7/71 | 0.48 | 0.0035 | -0.11 | 1 | 0.022 | mining 0/2 · held out 0/0 | 22 · 8 |
| mutual-information-L000921 | `In($x1,$x2) & Member($x1,person)` | `Member($x1,jacket)` | 0.60 (3/5) | 0.10 std · 4/50 | 0.33 (2/6) | 0.09 std · 3/34 | 0.50 | 0.0036 | 0.24 | 0.078 | 0.0037 | mining 0/0 · held out 0/0 | 9 · 8 |
| mutual-information-L000206 | `PartOf($x1,$x2) & PartOf($x3,$x2)` | `Cardinality($x1,2)` | 0.31 (5/16) | 0.09 std · 10/103 | 0.10 (1/10) | 0.07 std · 9/98 | 0.22 | 0.0037 | 0.03 | 0.52 | 0.013 | — | 22 · 16 |
| mutual-information-L005839 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x3) & Member($x3,woman) & Patient($e1,$x2)` | `GroupOf($x1,egg)` | 0.44 (4/9) | 0.14 std · 4/51 | 0.29 (2/7) | 0.07 std · 2/39 | 0.31 | 0.0053 | 0.21 | 0.061 | 0 | mining 1/1 · held out 0/0 | 42 · 39 |
| mutual-information-L002308 | `rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & rule premise:$r2 ▸ PartOf($x4,$x3)` | `Member($e1,wear)` | 0.36 (5/14) | 0.14 std · 6/40 | 0.45 (5/11) | 0.29 std · 6/25 | 0.21 | 0.0055 | 0.16 | 0.084 | 0.0056 | mining 0/11 · held out 1/11 | 52 · 38 |
| mutual-information-L000266 | `In($x1,$x2) & Member($x1,man)` | `rule consequent:$r1 ▸ Member($x1,black) [graded]` | 0.31 (4/13) | 0.10 std · 4/50 | 0.50 (5/10) | 0.27 std · 9/34 | 0.21 | 0.0071 | 0.23 | 0.068 | 0.01 | mining 0/2 · held out 0/0 | 30 · 29 |
| mutual-information-L002581 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Coref($x3,$x2)` | `Member($t1,day)` | 0.38 (3/8) | 0.09 std · 4/21 | 0.00 (0/7) | 0.02 std · 8/152 | 0.28 | 0.0071 | -0.02 | 1 | 0 | mining 1/4 · held out 0/0 | 30 · 20 |
| mutual-information-L002612 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,run)` | `Cardinality($x1,3)` | 0.50 (4/8) | 0.12 std · 11/120 | 0.00 (0/8) | 0.10 std · 8/103 | 0.38 | 0.0072 | -0.10 | 1 | 0.0023 | mining 0/0 · held out 0/0 | 40 · 40 |
| mutual-information-L000522 | `rule premise:$r1 ▸ PartOf($i1,$x1) & Cardinality($x1,2)` | `InFrontOf($x1,$x2)` | 0.43 (3/7) | 0.10 std · 3/58 | 0.00 (0/10) | 0.07 std · 2/39 | 0.33 | 0.0077 | -0.07 | 1 | 0 | mining 0/2 · held out 0/1 | 15 · 18 |
| mutual-information-L000250 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($e2,$x2)` | `Goal($e1,$x1)` | 0.46 (6/13) | 0.25 std · 6/32 | 0.22 (2/9) | 0.15 std · 4/30 | 0.21 | 0.008 | 0.08 | 0.39 | 0.002 | mining 0/4 · held out 0/4 | 18 · 11 |
| mutual-information-L002468 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2) & Member($e1,walk)` | `Cardinality($x1,4)` | 0.40 (4/10) | 0.14 std · 4/27 | 0.00 (0/9) | 0.04 std · 3/103 | 0.26 | 0.0084 | -0.04 | 1 | 0.00091 | mining 0/0 · held out 0/1 | 46 · 48 |
| mutual-information-L002217 | `Coref($x1,$x2) & Coref($x3,$x2) & Member($x1,male)` | `Bearer($e1,$x1)` | 0.50 (9/18) | 0.29 std · 13/43 | 0.12 (1/8) | 0.23 std · 6/37 | 0.21 | 0.01 | -0.10 | 0.92 | 0.0034 | mining 0/2 · held out 0/3 | 48 · 24 |
| mutual-information-L002273 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,woman)` | `Member($x1,seated)` | 0.19 (3/16) | 0.04 std · 3/69 | 0.00 (0/18) | 0.00 std · 0/441 | 0.14 | 0.011 | 0.00 | 1 | 0 | mining 1/4 · held out 0/0 | 78 · 68 |
| mutual-information-L003414 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,girl)` | `rule consequent:$r1 ▸ Member($x1,blue) [graded]` | 0.60 (3/5) | 0.15 std · 4/27 | 0.00 (0/10) | 0.05 std · 16/441 | 0.45 | 0.013 | -0.05 | 1 | 0.011 | mining 0/2 · held out 0/2 | 28 · 48 |

**shape**

| id | pattern | target | pattern, mining | best part, mining | pattern, held out | best part, held out | gain, mining | tail, mining | gain, held out | tail, held out | luck | unbound: with target / families | atoms saved: mining · held out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-S005534 | `rule consequent:$r1 ▸ Not(§0) & rule premise:$r1 ▸ PartOf($x1,$x2) & GroupOf($x2,(Narrow $c1 (Member $c2)))` | `Not ▸ Member($x1,(Narrow $c1 (Member $c2)))` | 0.80 (4/5) | 0.19 std · 6/34 | 0.00 (0/3) | 0.07 std · 2/30 | 0.61 | 0.002 | -0.07 | 1 | 0.0085 | mining 0/0 · held out 0/1 | 10 · 6 |
| mutual-information-S000383 | `Recipient($e1,$x1) & Theme($e1,§1)` | `Coref($x1,$x2)` | 0.83 (15/18) | 0.57 std · 24/52 | 0.54 (7/13) | 0.45 std · 18/46 | 0.26 | 0.0033 | 0.09 | 0.32 | 0.0035 | mining 4/5 · held out 1/3 | 25 · 19 |
| mutual-information-S000438 | `PartOf($x1,$x2) & PartOf($x3,$x2)` | `Cardinality($x1,2)` | 0.31 (5/16) | 0.09 std · 10/103 | 0.10 (1/10) | 0.07 std · 9/98 | 0.22 | 0.0037 | 0.03 | 0.52 | 0.013 | — | 22 · 16 |
| mutual-information-S000528 | `Theme:$e1 ▸ Member($e2,$c1) & Recipient($e1,$x1)` | `Coref($x1,$x2)` | 0.92 (11/12) | 0.57 std · 24/52 | 0.50 (2/4) | 0.45 std · 18/46 | 0.34 | 0.0044 | 0.05 | 0.62 | 0 | mining 4/5 · held out 1/3 | 15 · 5 |
| mutual-information-S000497 | `Cardinality($x1,2) & GroupOf($x1,(Narrow $c1 (Member $c2)))` | `CoAgent($e1,$x1)` | 0.23 (3/13) | 0.04 std · 3/71 | 0.00 (0/19) | 0.07 std · 4/68 | 0.19 | 0.0046 | -0.07 | 1 | 0.0072 | mining 0/9 · held out 0/9 | 33 · 39 |
| mutual-information-S003186 | `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1) & Experiencer($e1,$x1) & Member($x1,$c2)` | `Possession($x1,$x2)` | 0.67 (12/18) | 0.44 std · 14/32 | 0.60 (3/5) | 0.60 std · 6/10 | 0.23 | 0.0047 | 0.00 | 0.74 | 0.024 | mining 0/0 · held out 0/1 | 46 · 10 |
| mutual-information-S003392 | `Theme:$e1/Theme:$e2 ▸ Agent($e3,$x1) & Experiencer($e1,$x2) & Member($x2,$c1)` | `Possession($x1,$x2)` | 0.71 (10/14) | 0.43 std · 10/23 | 0.67 (2/3) | 0.67 std · 4/6 | 0.28 | 0.0048 | 0.00 | 0.8 | 0 | mining 0/0 · held out 0/0 | 38 · 6 |
| mutual-information-S003381 | `rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x2,$x3) & rule premise:$r2 ▸ PartOf($x4,$x3)` | `GroupOf($x1,(Narrow $c1 (Member $c2)))` | 0.64 (9/14) | 0.34 std · 13/38 | 0.18 (2/11) | 0.34 std · 63/188 | 0.30 | 0.0061 | -0.16 | 0.95 | 0.0078 | mining 1/11 · held out 4/11 | 52 · 38 |
| mutual-information-S004527 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x1) & With($e1,$x2)` | `Coref($x1,$x2)` | 0.57 (4/7) | 0.20 std · 9/34 | 0.00 (0/3) | 0.11 std · 3/21 | 0.37 | 0.0072 | -0.11 | 1 | 0 | mining 1/2 · held out 0/0 | 36 · 10 |
| mutual-information-S004568 | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member $c2))) [graded] & Agent($e1,$x1) & With($e1,$x2)` | `Coref($x1,$x2)` | 0.57 (4/7) | 0.20 std · 9/34 | 0.00 (0/3) | 0.11 std · 3/21 | 0.37 | 0.0072 | -0.11 | 1 | 0 | mining 1/2 · held out 0/0 | 36 · 10 |
| mutual-information-S004763 | `Agent($e1,$x1) & Member($x1,(Narrow $c1 (Member $c2))) & With($e1,$x2)` | `Coref($x1,$x2)` | 0.57 (4/7) | 0.20 std · 9/34 | 0.00 (0/3) | 0.11 std · 3/21 | 0.37 | 0.0072 | -0.11 | 1 | 0 | mining 1/2 · held out 0/0 | 36 · 10 |
| mutual-information-S000887 | `rule premise:$r1 ▸ PartOf($i1,$x1) & Cardinality($x1,2)` | `InFrontOf($x1,$x2)` | 0.43 (3/7) | 0.10 std · 3/58 | 0.00 (0/10) | 0.07 std · 2/39 | 0.33 | 0.0077 | -0.07 | 1 | 0 | mining 0/2 · held out 0/1 | 15 · 18 |
| mutual-information-S010880 | `Coref($x1,$x2) & Coref($x3,$x2) & Member($x1,$c1) & Member($x3,$c1)` | `Theme($e1,§1)` | 0.95 (18/19) | 0.74 std · 20/27 | 0.50 (4/8) | 0.47 std · 7/14 | 0.21 | 0.0077 | 0.03 | 0.62 | 0.00058 | mining 2/8 · held out 3/6 | 78 · 39 |
| mutual-information-S011224 | `rule premise:$r1 ▸ PartOf($x1,$x2) & rule premise:$r2 ▸ PartOf($x3,$x2) & Agent($e1,$x2) & Patient($e1,$x4)` | `GroupOf($x1,(Narrow $c1 (Member $c2)))` | 0.64 (9/14) | 0.37 std · 10/29 | 0.18 (2/11) | 0.34 std · 63/188 | 0.27 | 0.0079 | -0.16 | 0.95 | 0.0078 | mining 6/25 · held out 5/17 | 78 · 57 |
| mutual-information-S000484 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($e2,$x2)` | `Goal($e1,$x1)` | 0.46 (6/13) | 0.25 std · 6/32 | 0.22 (2/9) | 0.15 std · 4/30 | 0.21 | 0.008 | 0.08 | 0.39 | 0.002 | mining 0/4 · held out 0/4 | 18 · 11 |

### What a pack predicts

The echo-free admissions as plain rows. Each is a ONE-WAY statement about this corpus — where the pattern stands, the target tends to stand in the same sentence —, printed with its measured held-out rate and never loaded. The target's variables are its own, not the pattern's: a row says that such an atom stands in the sentence, not which things it holds.

**lexicalized**

- `Member($x1,male) & Possession($x2,$x1)` ⇒ `Coref($x1,$x2)`: 0.96 (22 of 23 held-out families)

**shape**

(none)

## Same sentence, not bound

Sentence pairs: two single atoms in one sentence, counted once a family, scored like the bound pairs. The first table shows the pairs that share no variable, that no template instance emits together and that no distribution rule restates, in any family: two statements of one sentence that only the text puts together.

**lexicalized**: 142,062 pairs meet in a `mine` sentence, 5,590 of them in at least 3 families: 2,722 bound in some family, 1,849 from one template instance in some, 1,517 with one of the two only as the atom of a distribution rule in some, **1,503 with none of the three**; 6,352 recorded.

| id | a | b | families of a · b | expected | together | across | bound | one instance | derived rule | pmi | within | interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-pair-L000007 | `Member($e1,wife)` | `Member($x1,wife)` | 4 · 4 | 0.0 | 4 | 0 | 0 | 0 | 0 | 7.57 | 6.90 | [6.11, 9.57] |
| mutual-information-pair-L000028 | `GroupOf($x1,egg)` | `Member($x1,bowl)` | 4 · 9 | 0.0 | 4 | 0 | 0 | 0 | 0 | 6.40 | 4.97 | [5.48, 7.57] |
| mutual-information-pair-L000060 | `Member($e1,perform)` | `Member($x1,trick)` | 12 · 7 | 0.1 | 6 | 0 | 0 | 0 | 0 | 5.76 | 4.75 | [4.98, 6.76] |
| mutual-information-pair-L000141 | `Member($e1,chase)` | `Member($x1,ball)` | 6 · 18 | 0.1 | 5 | 0 | 0 | 0 | 0 | 5.14 | 3.71 | [4.18, 5.98] |
| mutual-information-pair-L000199 | `Member($e1,chase)` | `Member($x1,dog)` | 6 · 47 | 0.4 | 6 | 0 | 0 | 0 | 0 | 4.02 | 2.59 | [3.69, 4.44] |
| mutual-information-pair-L000200 | `Member($x1,(Narrow ball (Mod tennis)))` | `Member($x1,dog)` | 7 · 47 | 0.4 | 7 | 0 | 0 | 0 | 0 | 4.02 | 2.59 | [3.66, 4.44] |
| mutual-information-pair-L000203 | `Member($x1,dog)` | `Member($x1,mouth)` | 47 · 5 | 0.3 | 5 | 0 | 0 | 0 | 0 | 4.02 | 2.59 | [3.66, 4.44] |
| mutual-information-pair-L000206 | `Member($e1,bite)` | `Member($x1,dog)` | 4 · 47 | 0.2 | 4 | 0 | 0 | 0 | 0 | 4.02 | 2.59 | [3.62, 4.44] |
| mutual-information-pair-L000209 | `Member($e1,splash)` | `Member($x1,water)` | 5 · 21 | 0.1 | 4 | 0 | 0 | 0 | 0 | 4.86 | 3.43 | [3.59, 5.76] |
| mutual-information-pair-L000254 | `Member($e1,jump)` | `Member($x1,air)` | 29 · 11 | 0.4 | 7 | 0 | 0 | 0 | 0 | 4.06 | 2.87 | [3.15, 4.73] |
| mutual-information-pair-L000266 | `GroupOf($x1,egg)` | `Member($x1,woman)` | 4 · 76 | 0.4 | 4 | 0 | 0 | 0 | 0 | 3.32 | 1.92 | [3.00, 3.64] |
| mutual-information-pair-L000268 | `Member($e1,drive)` | `Member($x1,car)` | 6 · 15 | 0.1 | 4 | 0 | 0 | 0 | 0 | 5.08 | 4.20 | [2.98, 6.11] |
| mutual-information-pair-L000289 | `Member($x1,dog)` | `Member($x1,grass)` | 47 · 21 | 1.3 | 13 | 1 | 0 | 0 | 0 | 3.32 | 1.90 | [2.69, 3.88] |
| mutual-information-pair-L000290 | `Member($e1,ride)` | `Member($x1,bike)` | 14 · 15 | 0.3 | 5 | 0 | 0 | 0 | 0 | 4.18 | 2.85 | [2.66, 5.08] |
| mutual-information-pair-L000295 | `Member($x1,ball)` | `Member($x1,dog)` | 18 · 47 | 1.1 | 11 | 1 | 0 | 0 | 0 | 3.30 | 1.88 | [2.66, 3.86] |
| mutual-information-pair-L000307 | `Member($e1,run)` | `Member($x1,dog)` | 36 · 47 | 2.2 | 18 | 1 | 0 | 0 | 0 | 3.02 | 1.67 | [2.52, 3.49] |
| mutual-information-pair-L000312 | `Member($e1,wife)` | `Member($x1,male)` | 4 · 110 | 0.6 | 4 | 0 | 0 | 0 | 0 | 2.79 | 2.34 | [2.47, 3.03] |
| mutual-information-pair-L000313 | `Member($x1,male)` | `Member($x1,wife)` | 110 · 4 | 0.6 | 4 | 0 | 0 | 0 | 0 | 2.79 | 2.34 | [2.47, 3.03] |
| mutual-information-pair-L000325 | `Member($e1,run)` | `Member($x1,grass)` | 36 · 21 | 1.0 | 10 | 3 | 0 | 0 | 0 | 3.33 | 1.99 | [2.44, 4.00] |
| mutual-information-pair-L000362 | `Member($x1,horse)` | `Member($x1,man)` | 4 · 127 | 0.7 | 4 | 0 | 0 | 0 | 0 | 2.58 | 1.19 | [2.32, 2.81] |

The 10 strongest of any kind:

| id | a | b | families of a · b | expected | together | across | bound | one instance | derived rule | pmi | within | interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-pair-L000001 | `rule consequent:$r1 ▸ Holder($e1,$x1) [denied]` | `rule consequent:$r1 ▸ Member($e1,have) [denied]` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 7.48 | [6.40, 9.57] |
| mutual-information-pair-L000002 | `rule premise:$r1 ▸ Member($x1,(Narrow dog (Member big))) [graded]` | `Member($x1,(Narrow dog (Member big)))` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 6.14 | [6.40, 9.57] |
| mutual-information-pair-L000003 | `rule premise:$r1 ▸ Member($x1,(Narrow jacket (Member red))) [graded]` | `Member($x1,(Narrow jacket (Member red)))` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 6.14 | [6.40, 9.57] |
| mutual-information-pair-L000004 | `rule premise:$r1 ▸ Member($x1,(Narrow shirt (Member blue))) [graded]` | `Member($x1,(Narrow shirt (Member blue)))` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 6.14 | [6.40, 9.57] |
| mutual-information-pair-L000005 | `Member($x1,(Narrow chairman (Mod $x2)))` | `Member($x1,chairman)` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 6.90 | [6.25, 9.57] |
| mutual-information-pair-L000006 | `rule premise:$r1 ▸ Member($x1,(Narrow girl (Member little))) [graded]` | `Member($x1,(Narrow girl (Member little)))` | 5 · 5 | 0.0 | 5 | 0 | 5 | 5 | 0 | 7.25 | 5.82 | [6.25, 9.57] |
| mutual-information-pair-L000007 | `Member($e1,wife)` | `Member($x1,wife)` | 4 · 4 | 0.0 | 4 | 0 | 0 | 0 | 0 | 7.57 | 6.90 | [6.11, 9.57] |
| mutual-information-pair-L000008 | `rule premise:$r1 ▸ Member($x1,(Narrow boy (Member little))) [graded]` | `Member($x1,(Narrow boy (Member little)))` | 6 · 6 | 0.0 | 6 | 0 | 6 | 6 | 0 | 6.98 | 5.56 | [6.11, 8.57] |
| mutual-information-pair-L000009 | `rule premise:$r1 ▸ Member($x1,(Narrow dog (Member small))) [graded]` | `Member($x1,(Narrow dog (Member small)))` | 6 · 6 | 0.0 | 6 | 0 | 6 | 6 | 0 | 6.98 | 5.56 | [6.11, 8.57] |
| mutual-information-pair-L000010 | `rule premise:$r1 ▸ Member($x1,(Narrow man (Member young))) [graded]` | `Member($x1,(Narrow man (Member young)))` | 6 · 6 | 0.0 | 6 | 0 | 6 | 6 | 0 | 6.98 | 5.56 | [6.11, 8.57] |

**shape**: 39,496 pairs meet in a `mine` sentence, 5,715 of them in at least 3 families: 2,968 bound in some family, 1,885 from one template instance in some, 1,823 with one of the two only as the atom of a distribution rule in some, **1,290 with none of the three**; 6,731 recorded.

| id | a | b | families of a · b | expected | together | across | bound | one instance | derived rule | pmi | within | interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-pair-S000261 | `Member($t1,$c1)` | `Start($e1,$e2)` | 109 · 4 | 0.6 | 4 | 0 | 0 | 0 | 0 | 2.80 | 2.16 | [2.44, 3.08] |
| mutual-information-pair-S000509 | `Theme:$e1/Not ▸ Experiencer($e2,$x1)` | `Possession($x1,$x2)` | 5 · 192 | 1.3 | 5 | 0 | 0 | 0 | 0 | 1.98 | 1.51 | [1.81, 2.17] |
| mutual-information-pair-S000523 | `Theme:$e1 ▸ Month($t1,$c1)` | `Coref($x1,$x2)` | 4 · 200 | 1.1 | 4 | 0 | 0 | 0 | 0 | 1.93 | 1.59 | [1.73, 2.12] |
| mutual-information-pair-S000532 | `Member($t1,$c1)` | `Possession($e1,$x1)` | 109 · 11 | 1.6 | 8 | 0 | 0 | 0 | 0 | 2.34 | 1.83 | [1.62, 2.87] |
| mutual-information-pair-S000586 | `Only($c1,$e1)` | `Theme($e1,§1)` | 5 · 224 | 1.5 | 5 | 0 | 0 | 0 | 0 | 1.76 | 1.10 | [1.59, 1.93] |
| mutual-information-pair-S000740 | `Experiencer($e1,$x1)` | `Only($c1,$e1)` | 280 · 5 | 1.8 | 5 | 0 | 0 | 0 | 0 | 1.44 | 0.98 | [1.31, 1.58] |
| mutual-information-pair-S000846 | `Measure($x1,$c1,18,$c2)` | `Member($t1,$c1)` | 5 · 109 | 0.7 | 4 | 1 | 0 | 0 | 0 | 2.48 | 1.83 | [1.14, 3.03] |
| mutual-information-pair-S000883 | `Member($t1,$c1)` | `Member($x1,(Narrow $c1 (And (Mod $c2) (Mod $x2))))` | 109 · 7 | 1.0 | 5 | 0 | 0 | 0 | 0 | 2.32 | 1.67 | [1.07, 2.91] |
| mutual-information-pair-S000887 | `Measure($x1,$c1,18,$c2)` | `Time($e1,$t1)` | 5 · 119 | 0.8 | 4 | 1 | 0 | 0 | 0 | 2.35 | 1.72 | [1.04, 2.88] |
| mutual-information-pair-S000890 | `Theme:$e1 ▸ Theme($e2,§1)` | `Coref($x1,$x2)` | 43 · 200 | 11.3 | 30 | 3 | 0 | 0 | 0 | 1.41 | 1.07 | [1.03, 1.71] |
| mutual-information-pair-S000910 | `Theme:$e1/Theme:$e2 ▸ Member($e3,$c1)` | `Coref($x1,$x2)` | 33 · 200 | 8.7 | 23 | 2 | 0 | 0 | 0 | 1.41 | 1.07 | [1.01, 1.75] |
| mutual-information-pair-S000930 | `To:$e1 ▸ Agent($e2,$x1)` | `BeforeBy($t1,$t2,1,$c1)` | 12 · 26 | 0.4 | 4 | 0 | 0 | 0 | 0 | 3.28 | 2.88 | [0.90, 4.18] |
| mutual-information-pair-S001012 | `GroupOf($x1,$c1)` | `Reciprocal($e1)` | 390 · 4 | 2.1 | 4 | 0 | 0 | 0 | 0 | 0.96 | 0.94 | [0.84, 1.06] |
| mutual-information-pair-S001021 | `Theme:$e1 ▸ Member($e2,$c1)` | `Coref($x1,$x2)` | 159 · 200 | 41.8 | 84 | 4 | 0 | 0 | 0 | 1.01 | 0.68 | [0.79, 1.20] |
| mutual-information-pair-S001028 | `Theme:$e1 ▸ Entails($e2)` | `Coref($x1,$x2)` | 11 · 200 | 2.9 | 8 | 1 | 0 | 0 | 0 | 1.47 | 1.13 | [0.75, 1.93] |
| mutual-information-pair-S001044 | `Coref($x1,$x2)` | `Theme($e1,§1)` | 200 · 224 | 58.9 | 106 | 5 | 0 | 0 | 0 | 0.85 | 0.52 | [0.66, 1.01] |
| mutual-information-pair-S001047 | `Theme:$e1 ▸ During($e2,$e3)` | `Coref($x1,$x2)` | 8 · 200 | 2.1 | 6 | 0 | 0 | 0 | 0 | 1.51 | 1.18 | [0.64, 1.99] |
| mutual-information-pair-S001070 | `Implication(§premise,§consequent) [graded]` | `In($x1,$x2)` | 345 · 50 | 22.7 | 39 | 5 | 0 | 0 | 0 | 0.78 | 0.38 | [0.54, 1.00] |
| mutual-information-pair-S001088 | `Agent($e1,$x1)` | `Bearer($e1,$c1)` | 505 · 7 | 4.7 | 7 | 0 | 0 | 0 | 0 | 0.59 | 0.01 | [0.52, 0.67] |
| mutual-information-pair-S001097 | `Agent($e1,$x1)` | `Beside($x1,$x2)` | 505 · 5 | 3.3 | 5 | 0 | 0 | 0 | 0 | 0.59 | 0.01 | [0.52, 0.66] |

The 10 strongest of any kind:

| id | a | b | families of a · b | expected | together | across | bound | one instance | derived rule | pmi | within | interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-pair-S000001 | `rule consequent:$r1/Theme:$e1/Might ▸ Member($e2,$c1)` | `rule consequent:$r1/Theme:$e1 ▸ Might(§0)` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 4 | 7.57 | 6.90 | [6.25, 9.57] |
| mutual-information-pair-S000002 | `Look ▸ Member($x1,$c1)` | `Look(§0)` | 4 · 4 | 0.0 | 4 | 0 | 0 | 4 | 0 | 7.57 | 6.14 | [6.25, 9.57] |
| mutual-information-pair-S000003 | `Theme:$e1/To:$x1 ▸ Member($e2,$c1)` | `Theme:$e1 ▸ To($x1,§1)` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 6.90 | [6.25, 9.57] |
| mutual-information-pair-S000004 | `Would ▸ Member($e1,$c1)` | `Would ▸ Patient($e1,$x1)` | 4 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.57 | 6.90 | [6.25, 9.57] |
| mutual-information-pair-S000005 | `rule consequent:$r1/To:$e1 ▸ Member($e2,$c1)` | `rule consequent:$r1 ▸ To($e1,§1)` | 5 · 5 | 0.0 | 5 | 0 | 5 | 5 | 5 | 7.25 | 7.24 | [6.25, 9.57] |
| mutual-information-pair-S000006 | `Of:$x1 ▸ Member($e1,$c1)` | `Of($x1,§1)` | 5 · 5 | 0.0 | 5 | 0 | 5 | 5 | 0 | 7.25 | 6.58 | [6.25, 9.57] |
| mutual-information-pair-S000007 | `Theme:$e1/rule consequent:$r1 ▸ Time($e2,$t1)` | `Theme:$e1/rule premise:$r1 ▸ Member($t1,$c1)` | 5 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.25 | 6.58 | [6.25, 9.57] |
| mutual-information-pair-S000008 | `Result:$e1 ▸ Member($x1,$c1)` | `Result($e1,§1)` | 6 · 6 | 0.0 | 6 | 0 | 6 | 6 | 0 | 6.98 | 6.05 | [6.11, 8.57] |
| mutual-information-pair-S000009 | `Theme:$e1/Directive ▸ Member($e2,$c1)` | `Theme:$e1 ▸ Directive(§0)` | 6 · 6 | 0.0 | 6 | 0 | 6 | 6 | 0 | 6.98 | 6.31 | [6.11, 8.57] |
| mutual-information-pair-S000010 | `Might ▸ Member($e1,$c1)` | `Might ▸ Patient($e1,$x1)` | 5 · 4 | 0.0 | 4 | 0 | 4 | 4 | 0 | 7.25 | 6.58 | [5.98, 9.57] |

## Exclusion candidates

Pairs of single atoms that chance would put together in at least 5.0 `mine` families (*expected*) and whose whole interval lies below zero — never together in a sentence, or rarely —, by the interval's upper bound (the end nearest to zero), then by the families expected together within datasets. *across*: families that hold both, never in one sentence; the example is two sentences of one such family.

**lexicalized**: 1,151 exclusion candidates; 384 of the 2,240 pairs expected in at least 5.0 families never meet; 636 have their whole interval below −1 — together at most half as often as chance. Against the chance within datasets: 345 of the 1,151 candidates are expected in fewer than 5.0 families and would not be listed, and 58 stand together at least as often as it expects.

| id | a | b | families of a · b | expected | expected within | together | across | bound | one instance | derived rule | pmi | within | interval | an example: a / b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-pair-L006285 | `Implication(§premise,§consequent) [denied]` | `Patient($e1,$x1)` | 171 · 378 | 85.0 | 105.6 | 0 | 119 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-L006018 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Patient($e1,$x1)` | 158 · 378 | 78.6 | 98.1 | 0 | 116 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-L006004 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Location($e1,$x1)` | 158 · 249 | 51.8 | 95.6 | 0 | 93 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-L006111 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `Agent($e1,$x1)` | 71 · 505 | 47.2 | 70.2 | 0 | 70 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-L006045 | `rule consequent:$r1 ▸ Location($e1,$x1) [denied]` | `Agent($e1,$x1)` | 65 · 505 | 43.2 | 64.8 | 0 | 65 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-L006023 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Theme($e1,$x1)` | 158 · 199 | 41.4 | 47.9 | 0 | 52 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no Asian woman holding a fur scarf / A woman is turning her back from the view of a city |
| mutual-information-pair-L006114 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `Implication(§premise,§consequent) [graded]` | 71 · 345 | 32.2 | 46.6 | 0 | 49 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no Asian woman holding a fur scarf / A fur scarf is being held by an Asian woman |
| mutual-information-pair-L006283 | `Implication(§premise,§consequent) [denied]` | `Member($x1,woman)` | 171 · 76 | 17.1 | 44.3 | 0 | 43 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no blonde lady looking at a tower / A fur scarf is being held by an Asian woman |
| mutual-information-pair-L006122 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `Patient($e1,$x1)` | 71 · 378 | 35.3 | 44.0 | 0 | 70 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-L006116 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `Location($e1,$x1)` | 71 · 249 | 23.3 | 42.7 | 0 | 33 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-L006017 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Member($x1,woman)` | 158 · 76 | 15.8 | 41.6 | 0 | 40 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no Asian woman holding a fur scarf / A fur scarf is being held by an Asian woman |
| mutual-information-pair-L006057 | `rule consequent:$r1 ▸ Location($e1,$x1) [denied]` | `Patient($e1,$x1)` | 65 · 378 | 32.3 | 40.4 | 0 | 42 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-L006048 | `rule consequent:$r1 ▸ Location($e1,$x1) [denied]` | `Location($e1,$x1)` | 65 · 249 | 21.3 | 39.5 | 0 | 63 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-L006036 | `rule consequent:$r1 ▸ Location($e1,$x1)` | `Implication(§premise,§consequent) [denied]` | 86 · 171 | 19.4 | 36.8 | 0 | 28 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | Two people are fist fighting in a ring / Nobody is fist fighting in a ring |
| mutual-information-pair-L006198 | `Not ▸ Agent($e1,$x1)` | `Theme($e1,$x1)` | 122 · 199 | 31.9 | 36.6 | 0 | 34 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | The cat isn't playing with a watermelon / A woman is turning her back from the view of a city |
| mutual-information-pair-L006202 | `Not ▸ Location($e1,$x1)` | `Agent($e1,$x1)` | 35 · 505 | 23.3 | 34.9 | 0 | 35 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | The man in a cowboy hat is not walking through a market and  / A man in a hat is walking through a store |
| mutual-information-pair-L005987 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `rule consequent:$r1 ▸ Location($e1,$x1)` | 158 · 86 | 17.9 | 34.4 | 0 | 27 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | Nobody is fist fighting in a ring / Two people are fist fighting in a ring |
| mutual-information-pair-L006282 | `Implication(§premise,§consequent) [denied]` | `Member($x1,person)` | 171 · 62 | 13.9 | 34.3 | 0 | 46 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / Someone is removing the peel of a banana |
| mutual-information-pair-L006009 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Member($e1,stand)` | 158 · 60 | 12.5 | 32.7 | 0 | 30 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no boy playing a keyboard / A big group of people are standing and two are sitting on th |
| mutual-information-pair-L006016 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Member($x1,person)` | 158 · 62 | 12.9 | 32.2 | 0 | 44 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / Someone is removing the peel of a banana |

**shape**: 1,815 exclusion candidates; 493 of the 3,667 pairs expected in at least 5.0 families never meet; 915 have their whole interval below −1 — together at most half as often as chance. Against the chance within datasets: 365 of the 1,815 candidates are expected in fewer than 5.0 families and would not be listed, and 52 stand together at least as often as it expects.

| id | a | b | families of a · b | expected | expected within | together | across | bound | one instance | derived rule | pmi | within | interval | an example: a / b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| mutual-information-pair-S006704 | `Implication(§premise,§consequent) [denied]` | `Patient($e1,$x1)` | 171 · 378 | 85.0 | 105.6 | 0 | 119 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006394 | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | `Patient($e1,$x1)` | 165 · 378 | 82.1 | 101.8 | 0 | 117 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006389 | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | `Location($e1,$x1)` | 165 · 249 | 54.1 | 98.5 | 0 | 96 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-S006293 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Patient($e1,$x1)` | 158 · 378 | 78.6 | 98.1 | 0 | 116 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006286 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Location($e1,$x1)` | 158 · 249 | 51.8 | 95.6 | 0 | 93 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-S006558 | `rule premise:$r1 ▸ Member($x1,$c1) [denied]` | `Patient($e1,$x1)` | 142 · 378 | 70.6 | 88.1 | 0 | 106 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006445 | `rule consequent:$r1 ▸ Member($x1,$c1) [denied]` | `Member($e1,$c1)` | 85 · 726 | 81.2 | 85.0 | 0 | 85 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006433 | `rule consequent:$r1 ▸ Member($x1,$c1) [denied]` | `Agent($e1,$x1)` | 85 · 505 | 56.5 | 84.7 | 0 | 85 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006504 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `Agent($e1,$x1)` | 71 · 505 | 47.2 | 70.2 | 0 | 70 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006344 | `rule consequent:$r1 ▸ Location($e1,$x1) [denied]` | `Agent($e1,$x1)` | 65 · 505 | 43.2 | 64.8 | 0 | 65 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-S006454 | `rule consequent:$r1 ▸ Member($x1,$c1) [denied]` | `Patient($e1,$x1)` | 85 · 378 | 42.3 | 52.9 | 0 | 70 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / A man is eating a banana |
| mutual-information-pair-S006443 | `rule consequent:$r1 ▸ Member($x1,$c1) [denied]` | `Location($e1,$x1)` | 85 · 249 | 27.8 | 51.7 | 0 | 50 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no dog chasing a ball in the grass / A ball is being chased by a dog on the grass |
| mutual-information-pair-S006287 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Manner($e1,$c1)` | 158 · 106 | 22.0 | 51.6 | 0 | 58 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / The man is absently eating a banana by a tree |
| mutual-information-pair-S006640 | `Not ▸ Member($x1,$c1)` | `Implication(§premise,§consequent) [denied]` | 93 · 171 | 20.9 | 50.2 | 0 | 48 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | The man is not eating a banana by a tree / There is no man eating a banana |
| mutual-information-pair-S006374 | `rule consequent:$r1 ▸ Member($e1,$c1) [denied]` | `Not ▸ Member($x1,$c1)` | 165 · 93 | 20.2 | 48.4 | 0 | 47 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / The man is not eating a banana by a tree |
| mutual-information-pair-S006299 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Theme($e1,$x1)` | 158 · 199 | 41.4 | 47.9 | 0 | 52 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no Asian woman holding a fur scarf / A woman is turning her back from the view of a city |
| mutual-information-pair-S006272 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied]` | `Not ▸ Member($x1,$c1)` | 158 · 93 | 19.3 | 47.2 | 0 | 46 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no man eating a banana / The man is not eating a banana by a tree |
| mutual-information-pair-S006508 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `Implication(§premise,§consequent) [graded]` | 71 · 345 | 32.2 | 46.6 | 0 | 49 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no Asian woman holding a fur scarf / A fur scarf is being held by an Asian woman |
| mutual-information-pair-S006499 | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | `rule premise:$r1 ▸ Member($x1,(Narrow $c1 (Member $c2))) [graded]` | 71 · 333 | 31.1 | 46.3 | 0 | 48 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | There is no Asian woman holding a fur scarf / A fur scarf is being held by an Asian woman |
| mutual-information-pair-S006463 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded]` | `rule consequent:$r1 ▸ Patient($e1,$x1) [denied]` | 332 · 71 | 31.0 | 46.3 | 0 | 48 | 0 | 0 | 0 | −∞ | −∞ | [−∞, −∞] | A fur scarf is being held by an Asian woman / There is no Asian woman holding a fur scarf |

## Decisions made in this step

- TOGETHER means in one sentence, and a family counts once. Alternative: anywhere in the family. A family's sentences are variants of one scene and some deny the others, so counting by family alone scores a statement and its denial as associated.
- A BOUND PAIR is a frequent pattern cut in two connected parts. Two connected units that share a variable merge into one connected pattern, so up to the largest pattern of §5.1 the bound pairs are exactly the cuts of its candidates. Alternative: pair the patterns with each other directly, which reaches larger conjunctions at a much larger scan.
- A pattern and one of its own parts are not scored as a pair: they always stand together, and the score would be log2(N / the part's families) by construction. The two parts of a cut share no atom, so no containment pair is among the bound pairs.
- SENTENCE PAIRS are scanned over single atoms, each pair with three labels of its own: the families where the two share a variable, where one template instance emitted both, and where one of them stands only as the atom of a derived rule. The table of pairs that are not bound shows the pairs with none of the three. Alternative: pairs of patterns as well, not built.
- Where a pair's parts come from is read off the first embedding of the pattern in each mining sentence, as §5.1 reads its evidence.
- THE PROBE tests a pattern against every part of every cut, not only against the two parts of one cut. Alternative: one test a cut. A pattern that beats the two parts of one cut and not a part of another is explained by that part.
- THE FURTHER PATTERN is one lifted atom in the same sentence that is not one of the pattern's own atoms. Alternatives, not built: a larger pattern, or one bound to the pack's variables.
- THE PROBE HAS TWO READINGS. In the plain one any further atom counts. In the echo-free one a target atom counts only when it is not of a derived rule and no template instance of the pattern's own atoms emitted it: otherwise the pattern predicts what the representation derives from it — a group's event said again of each member, a narrowed class and the rule that unfolds it. The next-steps document asks that a candidate predict a relation beyond its components and the current representation; the echo-free reading is the second half of that. A record's status follows the echo-free reading; the plain reading is reported in full, each target with its echo label. Alternative: the plain reading alone.
- AN ATOM EMITTED TWICE is one atom of the sentence and counts with every template instance that emitted it: for a pattern's own instances in the echo-free reading and for a sentence pair's one instance. Where the two parts of a bound pair come from is read off the atom the sentence kept, as §5.1 reads it.
- The target is chosen on the mining share and tested once on the held-out share, by the same rule on both: the gain reaches the margin and the chance of as many families with the target by a random draw is small enough. A gain equal to the margin passes. Of several atoms that pass, the one with the smallest tail is the target; an atom that passes only a looser setting of the grid is recorded when none passes the run's own, and never in place of one that does.
- THE TEST is exact and made within datasets. A pattern's families are among each part's, so the question is whether they hold the target more often than a random draw of the part's families would. The chance of as many is computed, not approximated (with one dataset it is Fisher's exact test, one-sided), the draw is made inside each dataset, and the chance must be at most half of one less the level against every part; the gain is taken over each part's rate in the pattern's own mix of datasets. Alternatives, measured on this run and not kept: an interval for the difference of two rates (Wilson's, Newcombe's) treats the pattern's families and the part's as two separate samples; rates over the whole share let a pattern that lives in one dataset predict whatever is typical of that dataset.
- LUCK is computed, not simulated: the chance that the families of a random draw from the best part's, made inside each dataset, pass the same test. Alternative: scatter the target over random sentences and test again. Sentences of one family are near-duplicates, so scattering changes how a target gathers in families.
- A PACK ATOM carries every variable of the conjunction, so that the conjunction can be unfolded from it; the variables the two parts share are the alignment. Only a pattern of plain asserted atoms is written as a rule, and no rule is loaded.
- An EXCLUSION candidate is a pair that chance would put together in several families and whose whole interval lies below zero: never together, or rarely. The candidates are listed by the interval's upper bound, the end nearest to zero.
- CHANCE is taken over the whole mining share, as the method defines it. The corpus mixes datasets: two units typical of one dataset stand together above that chance for this reason alone, and two units of different datasets stay apart. Every score therefore has the score against the chance within datasets beside it, as a label, and the exclusion candidates are listed with those first that the chance within datasets expects together as well. Alternative: score and rank within datasets.
- At the default level a pair in three families has no lower bound: it is absent from about one resample in twenty, more than the one in forty that the interval leaves out below. It is ranked last and kept.

## Limits

- A pack larger than the largest pattern of §5.1 is outside the scan.
- The run has two shares. The held-out share admits; no third share is left untouched for a final test.
- A pack's prediction is a statement about this corpus: what tends to stand in the same sentence. It is printed with its measured rate and is not a rule of the language.
- The probe looks at one target a pattern, the best on the mining share; a pattern may predict others.
- `unbound` is read off a cut with two different parts; a pattern whose every cut has the same part twice has none, since the step does not count a unit twice in a sentence.
- Only a pattern of plain asserted atoms is written as a rule: an atom on a side of a rule, inside a clause, under a negation, graded or denied, or with a clause in an argument place is not.
- Inside a dataset the families are treated alike: a pattern typical of one topic of a dataset predicts what is typical of that topic.
- Where the two parts of a pair come from, and which occurrence of a pattern the echo-free reading takes, are read off the first embedding of the pattern in a sentence, and that depends on the order in which the sentence's atoms were written. The miner hands a step one embedding a sentence; reading every embedding needs a change there.
- Where the miner capped a sentence every count is a lower bound, and a pattern one of whose parts is then missing where the pattern stands is not probed (status capped).

## Reading the tables

- *pattern*: `$e` is an event, `$x` a thing, `$t` a time, `$c` a class (shape view), `$r` a rule of the sentence; the same variable twice is the same event or thing, two variables are two. `Theme:$e1 ▸ …` marks an atom inside the clause that is the theme of `$e1` (a reported clause), `Not ▸ …` one under a negation, `rule premise:$r1 ▸ …` and `rule consequent:$r1 ▸ …` the two sides of a rule. `§1` stands for a clause in that argument place. `[graded]` and `[denied]` give the band of the statement's strength (no tag: asserted).
- *the cut: part a ‖ part b*: the pattern with its atoms split into the two parts, in the pattern's own variables; *shared*: the variables both parts hold — the alignment.
- *mining families*: the families of the `mine` share where the pattern stands; *held-out families*: those of the other shares; *part families*: the same for each part.
- *pmi*: log2(n · N / (n_a · n_b)) — n of a bound pair the mining families that hold the pattern, the two parts bound; n of a sentence pair the mining families with the two in one sentence —, n_a and n_b those with each part, N the `mine` families; *times chance*: 2 to that power. *interval*: the 95% family bootstrap (1000 resamples of the families, seed 1); −∞ where the pair is absent from too many resamples (in the JSON files: `null`). Rows are ranked by the interval's lower bound, then the pmi. A value that was not computed is written —.
- *within*: the score against the chance within datasets; −∞ for a pair that never meets, — where the datasets expect nothing together; *expected within*: the families that chance puts together when each dataset is taken on its own.
- *target*: one single lifted atom, renamed on its own — its variables are its own, not the pattern's (a `$c1` in the target need not be the pattern's `$c1`); it stands in the same sentence, bound to the pattern or not.
- *rates* in the probe's tables: the share of the families with the target, with the counts; *best part*: the part with the largest standard rate — its rate in the pattern's own mix of datasets, marked std —, beside its counts over the whole share; *gain*: the pattern's rate less the rate of its best part, the part taken in the pattern's mix of datasets; *tail*: the chance that a random draw of a part's families, made inside each dataset, holds the target in as many — the largest over the parts; *luck*: the chance to pass with nothing to find.
- *expected*: n_a · n_b / N; *together*: the families with both in one sentence; *bound*: the families where the two share a variable that is not a class variable; *one instance*: those where one template instance emitted both; *derived rule*: those where one of the two stands only as the atom of a distribution rule.
- *an example*: a `mine` sentence chosen by a hash of its family, not the most typical.

