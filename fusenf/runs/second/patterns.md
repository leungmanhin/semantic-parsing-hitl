# Connected patterns of run `second` — 2026-12-15 00:14

§5.1: connected patterns of atoms that share typed variables, counted by family, in two views — the lexicalized view keeps the class symbols, the shape view turns them into class variables. Every row is a CANDIDATE with its evidence, not a finding.

- key dials: `{"polarity": "three", "tense": "evidence", "habitual": "evidence"}`
- parameters: `{"min_atoms": 2, "max_atoms": 5, "min_families": 3, "support_role": "mine", "max_variables": null, "exclude_heads": [], "max_embeddings": 200000, "derived_rule_templates": ["distribution"]}`
- corpus: 6,388 sentences in 1,346 families ({'evaluate': 586, 'mine': 760}). The 760 families of the `mine` share decide which patterns are candidates and supply their evidence. The other 586 are held out: they are counted beside it and they check the generalization, nothing else.
- time (s): {'lexicalized': 31.5, 'shape': 174.7, 'tests': 179.8, 'renamed_corpus': 244.6, 'total': 634.3}

## How many

| view | connected atoms | atom sets found | distinct patterns | candidates | using a distribution rule | **without a distribution rule** | tree | join | inside one template instance | after merging candidates with identical matches |
|---|---|---|---|---|---|---|---|---|---|---|
| lexicalized | 2 | 78,861 | 9,820 | 2,085 | 352 | **1,733** | 1,681 | 52 | 1,043 | |
| lexicalized | 3 | 129,307 | 29,614 | 3,418 | 906 | **2,512** | 2,284 | 228 | 1,086 | |
| lexicalized | 4 | 184,188 | 52,848 | 4,097 | 1,695 | **2,402** | 2,042 | 360 | 847 | |
| lexicalized | 5 | 194,170 | 57,975 | 3,755 | 2,088 | **1,667** | 1,366 | 301 | 458 | |
| lexicalized | all | 586,526 | 150,257 | **13,355** | 5,041 | **8,314** | 7,373 | 941 | 3,434 | **3,062** |
| shape | 2 | 145,118 | 8,255 | 2,477 | 455 | **2,022** | 1,966 | 56 | 1,112 | |
| shape | 3 | 343,581 | 52,995 | 7,506 | 1,616 | **5,890** | 5,551 | 339 | 2,590 | |
| shape | 4 | 734,446 | 169,582 | 15,760 | 4,432 | **11,328** | 10,278 | 1,050 | 4,012 | |
| shape | 5 | 1,336,953 | 363,361 | 25,644 | 9,851 | **15,793** | 13,685 | 2,108 | 4,139 | |
| shape | all | 2,560,098 | 594,193 | **51,387** | 16,354 | **35,033** | 31,480 | 3,553 | 11,853 | **4,743** |

What each column counts:

- *view*: `lexicalized` patterns keep the class symbols (`dog`, `run`); `shape` patterns turn each class symbol into a class variable (`$c1`), so one shape covers many lexicalized patterns.
- *connected atoms*: the size of a pattern — the number of atoms in it, each tied to another by a shared variable (the same event, thing, time or rule). A row counts the patterns of exactly that size; the `all` row adds the rows up.
- *atom sets found*: the number of occurrences the miner looked at — every connected set of that many atoms inside one sentence, counted once each, over the sentences of every share; a pattern found in 500 sentences contributes 500 here and 1 to the next column. A set is only looked at when its smaller parts are already frequent (a pattern cannot be frequent unless its parts are).
- *distinct patterns*: the different patterns among those atom sets. Two atom sets are the same pattern when they differ only in which events and things they name.
- *candidates*: the distinct patterns found in at least 3 families of the `mine` share (it has 760). Each is one record in `patterns.<view>.jsonl`.
- *using a distribution rule*: the candidates in which at least one atom comes from the rule that the `distribution` template adds for a group. That rule says of each member what the sentence's other statements already say of the group (the example below), so such a candidate shows how we write a plural down, not something the text adds. These are labelled, never dropped, and each view lists them in a table of their own.
- *without a distribution rule*: the other candidates. Read these first: the four columns to its right are about these candidates, and so is every table of a view but its last.
- *tree*: a pattern in which every atom hangs from one event or thing, each thing sits under one event only, and the arguments close no loop — what a rooted-subtree miner could state. Example: `Agent($e1,$x1) & Patient($e1,$x2)`.
- *join*: every other pattern. Something is an argument of two different events (`Agent($e1,$x1) & Experiencer($e2,$x1)`), or the arguments close a loop (`Agent($e1,$x1) & Coref($x2,$x1) & Patient($e1,$x3) & Possession($x3,$x2)`, as in "a woman is arranging her hair"). This is what the binding-aware view adds to the tree view.
- *inside one template instance*: in every match, all the atoms were emitted by a single template instance of the parse (one `activity` instance emits an event's class, its agent and its patient). Such a pattern repeats a template's own output and recurs because the template does (§5.3's template-internal label).
- *after merging candidates with identical matches*: candidates that match exactly the same sentences of the `mine` share cannot be told apart by where they occur — typically a part of a larger pattern that never occurs without the rest. Merged, each such group counts once. The tables below show one row per group, its largest pattern, with the number of candidates merged into it.
- Every one of these is a label on the records. Nothing is dropped.

The distribution rule, on "Three women are sitting in a village":

```
(: l1_location (Location sk_sit_1 sk_village_1) (STV 1.0 0.99))       ; said of the group's sitting
(: r1_implication
   (Implication (PartOf $x sk_group_1)                               ; the distribution rule: for each member $x …
                (And (Member (sk_sit $x) sit) (Agent (sk_sit $x) $x) (Ongoing (sk_sit $x))
                     (Location (sk_sit $x) sk_village_1)))            ; … the same again
   (STV 1.0 0.9))
```

A pattern such as `rule consequent:$r1 ▸ Location($e1,$x1) & Location($e2,$x1)` uses it: `$e1` is a member's sitting inside the rule, `$e2` the group's sitting outside it, and both are in the same place — two events joined by a place only because the second statement repeats the first.

## Held-out recurrence, the generalizer and the two tests

A candidate *recurs* when it also matches a sentence of a held-out family. One family is enough, so the share is to be read with the support beside it. The *generalizer* computes the tightest pattern that a candidate's `mine` matches share; the held-out matches then check it.

**lexicalized**

- recurrence: 6,323 of the 8,314 candidates without a distribution rule (76%) also occur in a held-out family; of all 13,355 candidates, 10,196 (76%)
- recurrence by mining families, candidates without a distribution rule: exactly 3: 58% of 3,752 · 4: 81% of 1,471 · 5: 94% of 1,145 · 6 to 9: 94% of 1,196 · 10 or more: 99% of 750
- generalizer: the generalization of a candidate's `mine` matches equals its pattern for 8,314 of the 8,314
- the two tests, all 13,355 candidates: the renaming test is passed by 13,355, the broken-link test by 13,355

**shape**

- recurrence: 27,641 of the 35,033 candidates without a distribution rule (79%) also occur in a held-out family; of all 51,387 candidates, 40,373 (79%)
- recurrence by mining families, candidates without a distribution rule: exactly 3: 65% of 15,215 · 4: 78% of 6,274 · 5: 88% of 3,318 · 6 to 9: 93% of 5,384 · 10 or more: 99% of 4,842
- generalizer: the generalization of a candidate's `mine` matches equals its pattern for 33,236 of the 35,033 and is tighter — a class every `mine` match shares — for 1,797; 1,183 of those have held-out matches, and the class holds in every one of them for 745 (63%)
- the two tests, all 51,387 candidates: the renaming test is passed by 51,387, the broken-link test by 51,387

The whole corpus with every individual renamed and every sentence's atoms shuffled, mined again: lexicalized: the identical table (13,355 patterns); shape: the identical table (51,387 patterns)

## Reading the tables

Each row is one group of candidates with identical matches, shown as its largest pattern.

- *mining families*: the support — the families of the `mine` share in which the pattern occurs. *mining sentences*: the sentences of that share in which it occurs.
- *held-out families*: the families of the other shares in which it occurs.
- *candidates merged into this row*: how many candidates match exactly these mining sentences (1 = only this one).
- *pattern*: `$e` is an event, `$x` a thing, `$t` a time, `$c` a class (shape view), `$r` a rule of the sentence; the same variable twice is the same event or thing, two variables are two. `Theme:$e1 ▸ …` marks an atom inside the clause that is the theme of `$e1` (a reported clause), `Not ▸ …` one under a negation, `rule premise:$r1 ▸ …` and `rule consequent:$r1 ▸ …` the two sides of a rule. `§1` stands for a clause in that argument place. `[graded]` and `[denied]` give the band of the statement's strength (no tag: asserted).
- *what the variables stood for*: the commonest classes of each variable's fillers in the `mine` matches; fillers with no class of their own (names, pronouns) are left out here and listed on the record.
- *an example*: one of the sample matches kept on the record (a `mine` sentence chosen by a hash, not the most typical).

## The lexicalized view

One row per group, by mining families. Every table but the last holds only candidates without a distribution rule.

### Joins between events: 2–3 atoms

What the binding-aware view adds that a rooted-subtree miner could not state: one thing in two events, or a loop among the arguments — kept clean: no rule, no sealed clause, and the match spans several template instances, so the pattern is not one template's own output.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-L000009 | 115 | 102 | 291 | 1 | `Agent($e1,$x1) & Agent($e2,$x1)` | $e1 wear · sit · stand; $e2 wear · play · jump; $x1 man · woman · boy | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-L002089 | 79 | 68 | 193 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Patient($e1,$x2)` | $e1 wear · hold · open; $e2 wear · sit · jump; $x1 man · woman · boy; $x2 shirt · jacket · sign | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-L002122 | 37 | 39 | 90 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2)` | $e1 sit · run · walk; $e2 wear · open · look; $x1 man · woman · cat; $x2 grass · table · sidewalk | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-L000071 | 34 | 24 | 52 | 1 | `Patient($e1,$x1) & Patient($e2,$x1)` | $e1 wear · improve · rise; $e2 wear · add · pound; $x1 rate · statement · southern | Spot gold was quoted at $358.65/359.15 an ounce at 0500 GMT, having darted as hi |
| freq-pattern-L000075 | 32 | 17 | 49 | 1 | `Agent($e1,$x1) & Patient($e2,$x1)` | $e1 wear · stand · sit; $e2 dress · hold · surround; $x1 man · woman · euro | A woman dressed in elegant clothing is inside a crowd of people and is looking d |
| freq-pattern-L002135 | 32 | 35 | 93 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,wear)` | $e1 wear; $e2 wear · sit · hold; $x1 man · woman · boy | A man is standing in the middle of a gym and is wearing a jersey |
| freq-pattern-L000077 | 31 | 15 | 49 | 1 | `Agent($e1,$x1) & Experiencer($e2,$x1)` | $e1 stand · sit · specify; $e2 say · look · argue; $x1 male · man · female | Goldman decided to increase its quarterly dividend to 25 cents a share from 12 c |
| freq-pattern-L002157 | 25 | 22 | 58 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,man)` | $e1 wear · sit · stand; $e2 wear · sit · walk; $x1 man | The man in a hat suited for cowboys is walking through a market and is putting a |
| freq-pattern-L002190 | 20 | 16 | 38 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Agent($e3,$x1)` | $e1 wear · stand · sit; $e2 wear · sit · tinker; $e3 wear · calculate · build; $x1 man · woman · girl | Three young men are furiously running, jumping and kicking near a vending machin |
| freq-pattern-L002191 | 20 | 18 | 34 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Coref($x2,$x1)` | $e1 wear · open · sit; $e2 jump · wear · stick_out; $x1 man · cat · woman; $x2 male · female | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-L002192 | 20 | 16 | 31 | 1 | `Agent($e1,$x1) & Patient($e1,$x2) & Patient($e2,$x2)` | $e1 wear · issue · pound; $e2 wear · add · pound; $x1 man · male · guinea_pig; $x2 statement · southern · wife | A coalition of campaign groups, including the militant national students body, i |
| freq-pattern-L002214 | 18 | 8 | 21 | 1 | `Agent($e1,$x1) & Experiencer($e2,$x1) & Theme($e2,§1)` | $e1 countersue · live · reverse; $e2 say · argue · rule; $x1 male · female · court | Goldman decided to increase its quarterly dividend to 25 cents a share from 12 c |
| freq-pattern-L002273 | 16 | 18 | 39 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,woman)` | $e1 wear · sit · dance; $e2 wear · hold · play; $x1 woman · seated | A woman is crouching down next to a dog and is smiling at a young girl sitting o |
| freq-pattern-L002278 | 16 | 0 | 24 | 2 | `Bearer($e1,$x1) & Experiencer($e2,$x1) & Theme($e1,$x2)` | $e1 president · director · chairman; $e2 say · make_clear · claim; $x1 daughter · mother · secretary; $x2 male · federal · union | Jim Guest, president of Consumers Union, said they stand by their reporting. |
| freq-pattern-L000221 | 15 | 26 | 36 | 1 | `Location($e1,$x1) & Location($e2,$x1)` | $e1 sit · run · stand; $e2 sit · run · stand; $x1 grass · beach · table | Muhammad and fellow sniper suspect Lee Boyd Malvo, who goes on trial Nov. 10, we |
| freq-pattern-L002293 | 15 | 18 | 33 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Theme($e1,$x2)` | $e1 carry · ride · drive; $e2 wear · run · talk; $x1 woman · man · dog; $x2 ball · unicycle · car | On Thursday, authorities evacuated residents who live in the canyon and closed o |
| freq-pattern-L002294 | 15 | 6 | 18 | 1 | `Agent($e1,$x1) & Experiencer($e2,$x1) & Member($e2,say)` | $e1 countersue · live · allude; $e2 say; $x1 male · female · state | When you crossed the line, you violated the constitutional right," said Charles  |
| freq-pattern-L002297 | 15 | 6 | 23 | 1 | `Agent($e1,$x1) & Patient($e1,$x2) & Patient($e2,$x1)` | $e1 wear · close · sue; $e2 dress · surround · splash; $x1 man · woman · girl; $x2 shirt · mask · coat | Agents described Carlow, 50, as a "major player'' who organized a network of ass |
| freq-pattern-L002314 | 14 | 7 | 31 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,sit)` | $e1 sit; $e2 wear · hold · read; $x1 man · person · woman | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-L002315 | 14 | 13 | 25 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,stand)` | $e1 stand; $e2 play · wear · pull; $x1 man · girl · woman | Adults and children are standing and playing in front of steps near a desert are |

### Joins between events: 4–5 atoms

The same question, the longer joins.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-L005519 | 36 | 30 | 65 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Patient($e1,$x2) & Patient($e2,$x3)` | $e1 wear · hold · pound; $e2 wear · hold · specify; $x1 woman · man · girl; $x2 jacket · shirt · boy; $x3 coat · glass · sweatshirt | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-L005528 | 30 | 31 | 85 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,wear) & Patient($e1,$x2)` | $e1 wear; $e2 wear · sit · hold; $x1 man · woman · boy; $x2 shirt · jacket · hat | A man is standing in the middle of a gym and is wearing a jersey |
| freq-pattern-L005535 | 26 | 22 | 65 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Patient($e2,$x3)` | $e1 sit · run · walk; $e2 wear · open · hold; $x1 man · woman · girl; $x2 grass · sand · beach; $x3 hat · shirt · drawer | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-L005556 | 19 | 16 | 42 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,man) & Patient($e1,$x2)` | $e1 wear · hold · hold_up; $e2 sit · wear · stand; $x1 man; $x2 sign · shirt · suit | A man is standing in the middle of a gym and is wearing a jersey |
| freq-pattern-L005578 | 17 | 13 | 33 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Agent($e3,$x1) & Patient($e1,$x2)` | $e1 wear · calculate · pound; $e2 wear · sit · stand; $e3 wear · build · laugh; $x1 man · woman · girl; $x2 shirt · jacket · route | A man is wearing clothes that are covered with paint and is sitting outside in a |
| freq-pattern-L005579 | 17 | 16 | 32 | 1 | `Agent($e1,$x1) & Coref($x2,$x1) & Patient($e1,$x3) & Possession($x3,$x2)` | $e1 stick_out · raise · flap; $x1 girl · woman · boy; $x2 male · female; $x3 tongue · dividend · forecast | In addition, Goldman raised its quarterly dividend to 25 cents a share, up from  |
| freq-pattern-L005607 | 16 | 17 | 38 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,wear) & Patient($e2,$x2)` | $e1 wear; $e2 wear · hold · stick_out; $x1 woman · man · girl; $x2 suit · boy · sweatshirt | A man is wearing clothes that are covered with paint and is sitting outside in a |
| freq-pattern-L005610 | 16 | 0 | 20 | 2 | `Bearer($e1,$x1) & Experiencer($e2,$x1) & Theme($e1,$x2) & Theme($e2,§1)` | $e1 president · director · attorney; $e2 say · make_clear · hear; $x1 daughter · mother · secretary; $x2 male · federal · unit | Jim Guest, president of Consumers Union, said they stand by their reporting. |
| freq-pattern-L005630 | 15 | 12 | 37 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e2,wear)` | $e1 sit · walk · stand; $e2 wear; $x1 man · boy · woman; $x2 table · grass · bench | A man is standing in the middle of a gym and is wearing a jersey |
| freq-pattern-L009650 | 15 | 11 | 32 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,wear) & Patient($e1,$x2) & Patient($e2,$x3)` | $e1 wear; $e2 wear · hold · perform; $x1 woman · man · girl; $x2 jacket · shirt · coat; $x3 boy · sweatshirt · trick | A man is wearing clothes that are covered with paint and is sitting outside in a |
| freq-pattern-L005645 | 14 | 12 | 22 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Coref($x2,$x1) & Patient($e1,$x3)` | $e1 wear · open · specify; $e2 wear · jump · specify; $x1 cat · male · boy; $x2 male · female; $x3 drawer · plan · suit | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-L005646 | 14 | 11 | 21 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Coref($x2,$x1) & Possession($x3,$x2)` | $e1 wear · open · sit; $e2 jump · specify · hold; $x1 cat · man · male; $x2 male · female; $x3 government · pocket · hand | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-L005647 | 14 | 8 | 22 | 1 | `Agent($e1,$x1) & Agent($e2,$x2) & Patient($e1,$x3) & Patient($e2,$x3)` | $e1 wear · issue · pound; $e2 wear · add · pound; $x1 man · rain · growth; $x2 woman · colleague · dog; $x3 statement · southern · fund | A coalition of campaign groups, including the militant national students body, i |
| freq-pattern-L005651 | 14 | 0 | 21 | 2 | `Bearer($e1,$x1) & Experiencer($e2,$x1) & Member($e2,say) & Theme($e1,$x2)` | $e1 president · director · chairman; $e2 say; $x1 daughter · secretary · sheriff; $x2 male · federal · union | Jim Guest, president of Consumers Union, said they stand by their reporting. |
| freq-pattern-L009665 | 14 | 10 | 25 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Agent($e3,$x1) & Patient($e1,$x2) & Patient($e2,$x3)` | $e1 wear · pound · fill; $e2 wear · destroy · pound; $e3 wear · sit · pose; $x1 woman · man · girl; $x2 shirt · jacket · southern; $x3 sweatshirt · northern · hat | A man is wearing clothes that are covered with paint and is sitting outside in a |
| freq-pattern-L009666 | 14 | 0 | 18 | 2 | `Bearer($e1,$x1) & Experiencer($e2,$x1) & Member($e2,say) & Theme($e1,$x2) & Theme($e2,§1)` | $e1 president · director · attorney; $e2 say; $x1 daughter · secretary · sheriff; $x2 male · federal · union | Jim Guest, president of Consumers Union, said they stand by their reporting. |
| freq-pattern-L009687 | 13 | 11 | 32 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e2,wear) & Patient($e2,$x3)` | $e1 sit · stand · run; $e2 wear; $x1 man · boy · woman; $x2 grass · bench · rail; $x3 hat · shirt · jacket | A man is standing in the middle of a gym and is wearing a jersey |
| freq-pattern-L005725 | 11 | 8 | 23 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Agent($e3,$x1) & Member($e1,wear)` | $e1 wear; $e2 wear · sit · stand; $e3 wear · laugh · ride; $x1 man · woman · girl | A man is wearing clothes that are covered with paint and is sitting outside in a |
| freq-pattern-L005726 | 11 | 9 | 20 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($x1,man)` | $e1 sit · stand · perform; $e2 wear · rub · sing; $x1 man; $x2 table · rail · street | A man is standing in the middle of a gym and is wearing a jersey |
| freq-pattern-L005727 | 11 | 9 | 20 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,wear) & Member($x1,man)` | $e1 wear; $e2 sit · wear · stand; $x1 man | A man is standing in the middle of a gym and is wearing a jersey |

### Across a sealed clause

The scope question: something inside a reported or negated clause tied to something outside it. A tree miner cannot state this either, and a scope error in the parses or the emitter would show here first.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-L000137 | 20 | 18 | 21 | 1 | `Not ▸ Agent($e1,$x1) & Member($x1,man)` | $x1 man | The man is not eating a banana by a tree |
| freq-pattern-L002189 | 20 | 9 | 27 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Coref($x1,$x2) & Theme($e1,§1)` | $e1 say · tell · announce; $e2 help · talk; $x1 male · female; $x2 female · unstable · male | Police said they will conduct DNA tests to confirm the man's identity. |
| freq-pattern-L005605 | 16 | 8 | 21 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Coref($x1,$x2) & Member($e1,say) & Theme($e1,§1)` | $e1 say; $x1 male · female; $x2 female · unstable | Police said they will conduct DNA tests to confirm the man's identity. |
| freq-pattern-L000212 | 15 | 13 | 15 | 1 | `Not ▸ Agent($e1,$x1) & Member($x1,woman)` | $x1 woman | The woman is not handling a frog |
| freq-pattern-L002291 | 15 | 7 | 16 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Coref($x2,$x1) & Theme($e1,§1)` | $e1 say · decide · according_to; $x1 male · state · female; $x2 male · female | With Smithfields leadership, Farmland Foods will succeed and continue to sustain |
| freq-pattern-L002350 | 13 | 7 | 19 | 2 | `Theme:$e1 ▸ Patient($e2,$x1) & Possession($x1,$x2) & Theme($e1,§1)` | $e1 say · decide · announce; $x1 home · job · contract; $x2 male · mosque · female | Goldman decided to increase its quarterly dividend to 25 cents a share from 12 c |
| freq-pattern-L005679 | 13 | 6 | 16 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Coref($x1,$x2) & Experiencer($e1,$x2) & Theme($e1,§1)` | $e1 say · announce · admit; $e2 help · talk; $x1 male · female; $x2 female · male | Police said they will conduct DNA tests to confirm the man's identity. |
| freq-pattern-L002375 | 12 | 3 | 17 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Member($x1,male) & Theme($e1,§1)` | $e1 say · plan · tell; $e2 help; $x1 male | They said he organized a network of associates operating in as many as a dozen s |
| freq-pattern-L002376 | 12 | 7 | 13 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme($e1,§1) & Time($e1,$t1)` | $e1 say · announce · admit; $e2 make; $t1 day · week; $x1 male · office · female | Coca-Cola announced Friday morning that the U.S. Attorney's office in Atlanta ha |
| freq-pattern-L002377 | 12 | 5 | 12 | 2 | `Theme:$e1 ▸ Patient($e2,$x1) & Theme($e1,§1) & Time($e1,$t1)` | $e1 say · announce · admit; $e2 make; $t1 day; $x1 sentence · disease · form | Coca-Cola announced Friday morning that the U.S. Attorney's office in Atlanta ha |
| freq-pattern-L005719 | 11 | 4 | 15 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Patient($e2,$x2) & Coref($x1,$x3) & Theme($e1,§1)` | $e1 say · announce · help; $x1 male · female; $x2 report · right · maximum; $x3 unstable · male | Jim Guest, president of Consumers Union, said they stand by their reporting. |
| freq-pattern-L005720 | 11 | 7 | 17 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Patient($e2,$x2) & Possession($x2,$x3) & Theme($e1,§1)` | $e1 say · decide · announce; $x1 female · court; $x2 home · job · contract; $x3 male · mosque · female | Goldman decided to increase its quarterly dividend to 25 cents a share from 12 c |

### With a rule of the sentence

How the sentence's own rules relate to the atoms around them: atoms on a side of a rule — a generic statement ("There is no …"), a frequency, or the default by which an adjective's narrowed class implies the plain adjective — together with atoms outside the rule. A rule mis-scoped by the lifter or the emitter would show here.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-L000086 | 28 | 26 | 65 | 1 | `rule consequent:$r1 ▸ Member($x1,young) [graded] & Agent($e1,$x1)` | $e1 jump · stand · sit; $x1 girl · boy · man | A young black child is waiting on the edge of a body of water near some buckets |
| freq-pattern-L000127 | 21 | 24 | 55 | 1 | `rule consequent:$r1 ▸ Member($x1,black) [graded] & Agent($e1,$x1)` | $e1 run · play · stand; $x1 dog · bird · man | A young black child is waiting on the edge of a body of water near some buckets |
| freq-pattern-L000128 | 21 | 19 | 61 | 1 | `rule consequent:$r1 ▸ Member($x1,white) [graded] & Agent($e1,$x1)` | $e1 run · play · jump; $x1 dog · car · cat | A white dog is running through a snowy trail |
| freq-pattern-L000161 | 17 | 14 | 39 | 1 | `rule consequent:$r1 ▸ Member($x1,brown) [graded] & Agent($e1,$x1)` | $e1 run · lie · play; $x1 dog · cat · duck | A brown dog is running through a snowy trail |
| freq-pattern-L009631 | 16 | 14 | 37 | 13 | `rule consequent:$r1 ▸ Member($x1,brown) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member brown))) [graded] & Agent($e1,$x1) & Member($x1,(Narrow dog (Member brown))) & Member($x1,dog)` | $e1 run · lie · play; $x1 dog | A brown dog is running through a snowy trail |
| freq-pattern-L009632 | 16 | 16 | 50 | 13 | `rule consequent:$r1 ▸ Member($x1,white) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member white))) [graded] & Agent($e1,$x1) & Member($x1,(Narrow dog (Member white))) & Member($x1,dog)` | $e1 run · play · jump; $x1 dog | A white dog is running through a snowy trail |
| freq-pattern-L002306 | 14 | 11 | 26 | 1 | `rule consequent:$r1 ▸ Member($x1,young) [graded] & Agent($e1,$x1) & Location($e1,$x2)` | $e1 jump · play · ride; $x1 girl · boy · child; $x2 edge · air · sidewalk | A young black child is waiting on the edge of a body of water near some buckets |
| freq-pattern-L009662 | 14 | 17 | 37 | 13 | `rule consequent:$r1 ▸ Member($x1,black) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member black))) [graded] & Agent($e1,$x1) & Member($x1,(Narrow dog (Member black))) & Member($x1,dog)` | $e1 play · run · carry; $x1 dog | The black dog is walking along a tree trunk bridge over water |
| freq-pattern-L002368 | 12 | 14 | 39 | 1 | `rule consequent:$r1 ▸ Member($x1,black) [graded] & Agent($e1,$x1) & Location($e1,$x2)` | $e1 run · play · stand; $x1 dog · bird · child; $x2 grass · field · sand | A young black child is waiting on the edge of a body of water near some buckets |
| freq-pattern-L002369 | 12 | 10 | 23 | 1 | `rule consequent:$r1 ▸ Member($x1,brown) [graded] & Agent($e1,$x1) & Location($e1,$x2)` | $e1 run · lie · play; $x1 dog · duck; $x2 beach · grass · air | A brown and white dog is biting a dirty tennis ball in a dirt field |
| freq-pattern-L002370 | 12 | 11 | 31 | 1 | `rule consequent:$r1 ▸ Member($x1,white) [graded] & Agent($e1,$x1) & Location($e1,$x2)` | $e1 run · jump_up · jump; $x1 dog · animal · bird; $x2 grass · field · air | A brown and white dog is biting a dirty tennis ball in a dirt field |
| freq-pattern-L009713 | 11 | 10 | 22 | 12 | `rule consequent:$r1 ▸ Member($x1,brown) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow dog (Member brown))) [graded] & Agent($e1,$x1) & Location($e1,$x2) & Member($x1,(Narrow dog (Member brown)))` | $e1 run · lie · play; $x1 dog; $x2 beach · grass · air | A brown and white dog is biting a dirty tennis ball in a dirt field |

### The most widespread overall

The plain top by support, any structure, any label: what dominates the corpus — mostly a template's own output, which is why the tables above exclude it.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-L000001 | 278 | 263 | 753 | 1 | `Agent($e1,$x1) & Patient($e1,$x2)` | $e1 wear · play · cut; $x1 man · woman · person; $x2 ball · shirt · trick | A man is eating a banana |
| freq-pattern-L000002 | 197 | 192 | 669 | 1 | `Agent($e1,$x1) & Location($e1,$x2)` | $e1 sit · stand · play; $x1 man · dog · person; $x2 grass · beach · field | Three women are sitting in a village |
| freq-pattern-L000003 | 192 | 100 | 295 | 1 | `Experiencer($e1,$x1) & Theme($e1,§1)` | $e1 say · according_to · agree; $x1 male · spokesman · female | "In return we expect North Korea to give up nuclear weapons." |
| freq-pattern-L000004 | 179 | 80 | 278 | 1 | `Experiencer($e1,$x1) & Member($e1,say)` | $e1 say; $x1 male · spokesman · female | Another soldier drowned after diving into an aqueduct in northern Iraq, the Cent |
| freq-pattern-L002086 | 146 | 69 | 217 | 2 | `Experiencer($e1,$x1) & Member($e1,say) & Theme($e1,§1)` | $e1 say; $x1 male · spokesman · female | Another soldier drowned after diving into an aqueduct in northern Iraq, the Cent |
| freq-pattern-L000008 | 118 | 107 | 439 | 1 | `Agent($e1,$x1) & Member($x1,man)` | $e1 stand · sit · wear; $x1 man · naked · busy | A man is eating a banana |
| freq-pattern-L000009 | 115 | 102 | 291 | 1 | `Agent($e1,$x1) & Agent($e2,$x1)` | $e1 wear · sit · stand; $e2 wear · play · jump; $x1 man · woman · boy | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-L000011 | 93 | 55 | 140 | 1 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme($e1,§1)` | $e1 say · decline · according_to; $e2 make · provide · help; $x1 male · female · representative | "In return we expect North Korea to give up nuclear weapons." |
| freq-pattern-L000013 | 88 | 64 | 140 | 1 | `Coref($x1,$x2) & Possession($x3,$x1)` | $x1 male · female · isp; $x2 male · boy · man; $x3 tongue · apartment · dividend | In exchange, North Korea would be required to end its nuclear weapons program. |
| freq-pattern-L000015 | 86 | 75 | 198 | 1 | `Agent($e1,$x1) & Theme($e1,$x2)` | $e1 ride · carry · put; $x1 man · woman · person; $x2 bike · horse · ball | The value of the deal has increased since BP first announced it in February. |

### Candidates using a distribution rule

The artifact set, last: the candidates the *using a distribution rule* label took out of the tables above. Unfiltered, these would lead every ranking.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-L000006 | 127 | 108 | 399 | 1 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2)` |  | Three women are sitting in a village |
| freq-pattern-L000007 | 120 | 103 | 393 | 1 | `rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e1,$x2)` | $e1 play · sit · stand | Three women are sitting in a village |
| freq-pattern-L002087 | 120 | 102 | 389 | 1 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2) & Agent($e2,$x2)` | $e2 play · sit · stand | Three women are sitting in a village |
| freq-pattern-L000010 | 102 | 66 | 162 | 1 | `rule consequent:$r1 ▸ Patient($e1,$x1) & rule premise:$r1 ▸ PartOf($x1,$x2)` |  | DNA tests will be performed to confirm his identity. |
| freq-pattern-L000012 | 89 | 66 | 157 | 1 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Patient($e1,$x2)` | $x1 man · woman · person; $x2 southern · letter · home | Two British women lost a desperate court battle on Wednesday to have babies usin |

## The shape view

One row per group, by mining families. Every table but the last holds only candidates without a distribution rule.

### Joins between events: 2–3 atoms

What the binding-aware view adds that a rooted-subtree miner could not state: one thing in two events, or a loop among the arguments — kept clean: no rule, no sealed clause, and the match spans several template instances, so the pattern is not one template's own output.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S002516 | 115 | 102 | 291 | 2 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1)` | $c1 wear · sit · stand; $e2 wear · play · jump; $x1 man · woman · boy | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S002775 | 34 | 24 | 52 | 2 | `Member($e1,$c1) & Patient($e1,$x1) & Patient($e2,$x1)` | $c1 wear · improve · rise; $e2 wear · add · pound; $x1 rate · statement · southern | Spot gold was quoted at $358.65/359.15 an ounce at 0500 GMT, having darted as hi |
| freq-pattern-S002808 | 32 | 17 | 49 | 3 | `Agent($e1,$x1) & Member($e1,$c1) & Patient($e2,$x1)` | $c1 wear · stand · sit; $e2 dress · hold · surround; $x1 man · woman · euro | A woman dressed in elegant clothing is inside a crowd of people and is looking d |
| freq-pattern-S003362 | 15 | 26 | 36 | 2 | `Location($e1,$x1) & Location($e2,$x1) & Member($e1,$c1)` | $c1 sit · run · stand; $x1 grass · beach · table | Muhammad and fellow sniper suspect Lee Boyd Malvo, who goes on trial Nov. 10, we |
| freq-pattern-S003707 | 11 | 6 | 11 | 2 | `Agent($e1,$x1) & Also($x1,$e1) & Member($e1,$c1)` | $c1 raise · require · defer; $x1 measure · settlement · male | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-S004086 | 9 | 2 | 10 | 2 | `Member($e1,$c1) & Theme($e1,$x1) & Theme($e2,$x1)` | $c1 father · chairman · come; $e2 mother · president · come; $x1 evidence · fire · male | Let me just say this: the evidence that we have of weapons of mass destruction w |
| freq-pattern-S004770 | 7 | 1 | 9 | 2 | `Also($x1,$e1) & Experiencer($e1,$x1) & Member($e1,$c1)` | $c1 say · indicate · note; $x1 male | The WWF also thinks a further 13,000 animals are being caught every year around  |
| freq-pattern-S005297 | 6 | 0 | 7 | 2 | `Bearer($e1,$x1) & Bearer($e2,$x1) & Member($e1,$c1)` | $c1 involve · secretary · support; $x1 settlement · secretary | It supports the Windows CE, Palm, Symbian, and Linux operating systems. |
| freq-pattern-S007162 | 4 | 2 | 5 | 2 | `Experiencer($e1,$x1) & Experiencer($e2,$x1) & Member($e1,$c1)` | $c1 look · worried · say; $e2 look · worried · add | Three men are lying on a hill and looking at the mountains and sky |

### Joins between events: 4–5 atoms

The same question, the longer joins.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S010009 | 103 | 89 | 264 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Member($e2,$c2)` | $c1 wear · sit · stand; $c2 wear · play · jump; $x1 man · woman · boy | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S010022 | 79 | 68 | 193 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Patient($e1,$x2)` | $c1 wear · hold · open; $e2 wear · sit · jump; $x1 man · woman · boy; $x2 shirt · jacket · sign | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S010028 | 75 | 75 | 210 | 2 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Member($x1,$c2)` | $c1 wear · sit · stand; $c2 man · woman · boy; $e2 wear · play · walk | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S025768 | 71 | 58 | 174 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Member($e2,$c2) & Patient($e2,$x2)` | $c1 sit · jump · stand; $c2 wear · hold · open; $x1 man · woman · boy; $x2 shirt · sign · hat | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S025769 | 69 | 65 | 196 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Member($e2,$c2) & Member($x1,$c3)` | $c1 wear · sit · stand; $c2 wear · play · walk; $c3 man · woman · boy | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S025789 | 62 | 58 | 150 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Member($x2,$c2) & Patient($e1,$x2)` | $c1 wear · hold · open; $c2 shirt · jacket · sign; $e2 wear · sit · walk; $x1 man · woman · boy | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-S025830 | 58 | 53 | 151 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Member($x1,$c2) & Patient($e1,$x2)` | $c1 wear · hold · open; $c2 man · woman · boy; $e2 sit · wear · jump; $x2 shirt · jacket · sign | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S025865 | 53 | 49 | 136 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x1,$c1) & Member($x2,$c2) & Patient($e1,$x2)` | $c1 man · woman · boy; $c2 shirt · jacket · sign; $e1 wear · hold · open; $e2 wear · sit · walk | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-S026028 | 37 | 37 | 90 | 4 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($e2,$c2)` | $c1 sit · run · walk; $c2 wear · open · look; $x1 man · woman · cat; $x2 grass · table · sidewalk | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-S026031 | 36 | 30 | 65 | 2 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Patient($e1,$x2) & Patient($e2,$x3)` | $c1 wear · hold · pound; $e2 wear · hold · specify; $x1 woman · man · girl; $x2 jacket · shirt · boy; $x3 coat · glass · sweatshirt | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-S026063 | 33 | 18 | 64 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x2,$c1) & Member($e1,$c2) & Patient($e1,$x2)` | $c1 pant · ear · bead; $c2 wear · specify · destroy; $e2 wear · sit · use; $x1 woman · man · girl; $x2 black · pink · white | Pat Anderson, the attorney representing the parents, Bob and Mary Schindler, dec |
| freq-pattern-S010372 | 31 | 15 | 49 | 4 | `Agent($e1,$x1) & Experiencer($e2,$x1) & Member($e1,$c1) & Member($e2,$c2)` | $c1 stand · sit · specify; $c2 say · look · argue; $x1 male · man · female | Goldman decided to increase its quarterly dividend to 25 cents a share from 12 c |
| freq-pattern-S010374 | 31 | 16 | 47 | 1 | `Agent($e1,$x1) & Member($e1,$c1) & Member($e2,$c2) & Patient($e2,$x1)` | $c1 wear · stand · sit; $c2 dress · hold · surround; $x1 man · woman · euro | A woman dressed in elegant clothing is inside a crowd of people and is looking d |
| freq-pattern-S026087 | 31 | 31 | 78 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($x1,$c2)` | $c1 sit · run · walk; $c2 man · woman · cat; $e2 wear · open · look; $x2 grass · table · sidewalk | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-S026088 | 31 | 35 | 72 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($x2,$c2)` | $c1 sit · run · walk; $c2 grass · table · sidewalk; $e2 wear · look · play; $x1 man · woman · dog | A boy is comfortably sitting in a room and playing a piano by a lamp |
| freq-pattern-S010383 | 30 | 22 | 63 | 2 | `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,$c1) & Member($e1,$c2)` | $c1 woman · person · child; $c2 wear · play · stand; $e2 play · jump · sing | On Thursday, authorities evacuated residents who live in the canyon and closed o |
| freq-pattern-S010384 | 30 | 25 | 46 | 3 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($e1,$c1) & Patient($e1,$c2)` | $c1 wear · play · hold; $c2 glasses · sunglasses · orange_juice; $e2 wear · sit · lower; $x1 man · woman · person | Revelations of the expenditures shocked some employees at Delta, an airline that |
| freq-pattern-S026104 | 30 | 26 | 72 | 15 | `Agent($e1,$x1) & Agent($e2,$x1) & Member($x2,$c1) & Member($x2,(Narrow $c1 (Member $c2))) & Patient($e1,$x2)` | $c1 shirt · jacket · suit; $c2 red · pink · blue; $e1 wear · hold · hold_up; $e2 wear · sit · hold; $x1 man · woman · boy | Goldman also raised its quarterly dividend to 25 cents from 12 cents, citing the |
| freq-pattern-S026187 | 27 | 21 | 56 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & GroupOf($x1,$c1) & Member($e1,$c2) & Member($e2,$c3)` | $c1 woman · person · child; $c2 wear · stand · play; $c3 point · jump · sing | On Thursday, authorities evacuated residents who live in the canyon and closed o |
| freq-pattern-S026188 | 27 | 29 | 65 | 1 | `Agent($e1,$x1) & Agent($e2,$x1) & Location($e1,$x2) & Member($x1,$c1) & Member($x2,$c2)` | $c1 man · woman · dog; $c2 grass · table · sidewalk; $e1 sit · run · walk; $e2 wear · look · hold_up | A boy is comfortably sitting in a room and playing a piano by a lamp |

### Across a sealed clause

The scope question: something inside a reported or negated clause tied to something outside it. A tree miner cannot state this either, and a scope error in the parses or the emitter would show here first.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S002609 | 60 | 73 | 70 | 2 | `Not ▸ Agent($e1,$x1) & Not ▸ Member($e1,$c1) & Member($x1,$c2)` | $c1 wear · sit · run; $c2 man · woman · person | The man is not eating a banana by a tree |
| freq-pattern-S010110 | 58 | 26 | 81 | 2 | `Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x1) & Member($x1,$c2) & Theme($e1,§1)` | $c1 have · target · help; $c2 male · spokesman · female; $e1 say · according_to · plan; $e2 provide · help | Farmland Foods President George Richter said, "With Smithfield's support and lea |
| freq-pattern-S025829 | 58 | 26 | 80 | 2 | `Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x1) & Member($e1,$c2) & Member($x1,$c3) & Theme($e1,§1)` | $c1 have · target · help; $c2 say · according_to · plan; $c3 male · spokesman · female; $e2 provide · help | Farmland Foods President George Richter said, "With Smithfield's support and lea |
| freq-pattern-S010289 | 38 | 20 | 58 | 6 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Member($x1,$c2) & Theme($e1,§1)` | $c1 comment · impose · start; $c2 male · female · representative; $e1 say · decline · plan; $e2 help · listen | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S026025 | 38 | 20 | 57 | 2 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Member($e1,$c2) & Member($x1,$c3) & Theme($e1,§1)` | $c1 comment · impose · start; $c2 say · decline · plan; $c3 male · female · representative; $e2 help · listen | Pat Anderson, the lawyer representing the Schindlers, declined to comment on the |
| freq-pattern-S026050 | 35 | 19 | 43 | 4 | `Theme:$e1 ▸ Member($e2,$c1) & Coref($x1,$x2) & Experiencer($e1,$x2) & Member($e1,$c2) & Theme($e1,§1)` | $c1 have · impose · excited; $c2 say · believe · decide; $e2 help · talk; $x1 male · female · isp; $x2 male · female · leadership | Police said they will conduct DNA tests to confirm the man's identity. |
| freq-pattern-S002827 | 30 | 25 | 32 | 2 | `Not ▸ Agent($e1,$x1) & Not ▸ Member($e1,$c1) & GroupOf($x1,$c2)` | $c1 play · wear · fight; $c2 man · child · boy | The men are not fist fighting in a ring |
| freq-pattern-S026145 | 29 | 12 | 40 | 1 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x2) & Member($e1,$c2) & Member($x2,$c3)` | $c1 jaywalk · talk · provide; $c2 say · according_to · note; $c3 male · female · spokesman; $e2 provide · help; $x1 male · state · victim | Farmland Foods President George Richter said, "With Smithfield's support and lea |
| freq-pattern-S026146 | 29 | 12 | 41 | 6 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x2) & Member($x2,$c2) & Theme($e1,§1)` | $c1 jaywalk · talk · provide; $c2 male · female · spokesman; $e1 say · according_to · note; $e2 provide · help; $x1 male · state · victim | Farmland Foods President George Richter said, "With Smithfield's support and lea |
| freq-pattern-S026183 | 27 | 11 | 37 | 1 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x2) & Member($e1,$c2) & Member($x1,$c3)` | $c1 start · impose · provide; $c2 say · announce · according_to; $c3 male · female · office; $e2 help · listen; $x2 male · president · female | He said the situation undermines efforts to win international co-operation in th |
| freq-pattern-S026184 | 27 | 11 | 38 | 6 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x2) & Member($x1,$c2) & Theme($e1,§1)` | $c1 start · impose · provide; $c2 male · female · office; $e1 say · announce · according_to; $e2 help · listen; $x2 male · president · female | He said the situation undermines efforts to win international co-operation in th |
| freq-pattern-S026285 | 25 | 11 | 32 | 1 | `Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Patient($e2,$x1) & Experiencer($e1,$x2) & Member($e1,$c2) & Member($x2,$c3)` | $c1 target · visit · base; $c2 say · according_to · plan; $c3 male · female · spokesman; $e2 make · kill; $x1 contract · report · clinic | When you crossed the line, you violated the constitutional right," said Charles  |

### With a rule of the sentence

How the sentence's own rules relate to the atoms around them: atoms on a side of a rule — a generic statement ("There is no …"), a frequency, or the default by which an adjective's narrowed class implies the plain adjective — together with atoms outside the rule. A rule mis-scoped by the lifter or the emitter would show here.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S025748 | 125 | 132 | 328 | 27 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Agent($e1,$x1) & Member($x1,$c2) & Member($x1,(Narrow $c2 (Member $c1)))` | $c1 young · black · brown; $c2 dog · man · girl; $e1 run · sit · jump | A fur scarf is being held by an Asian woman |
| freq-pattern-S025764 | 72 | 77 | 141 | 27 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Member($x1,$c2) & Member($x1,(Narrow $c2 (Member $c1))) & Patient($e1,$x1)` | $c1 red · blue · white; $c2 shirt · jacket · dog; $e1 wear · use · raise | Two British women lost a desperate court battle on Wednesday to have babies usin |
| freq-pattern-S025781 | 62 | 65 | 125 | 22 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Agent($e1,$x2) & Member($x1,$c2) & Patient($e1,$x1)` | $c1 red · blue · white; $c2 shirt · jacket · hat; $e1 wear · raise · cut; $x2 man · woman · boy | Two British women lost a desperate court battle on Wednesday to have babies usin |
| freq-pattern-S025861 | 53 | 54 | 112 | 2 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x2) & Member($e1,$c2) & Member($x2,$c3) & Patient($e1,$x1)` | $c1 red · blue · white; $c2 wear · cut · hold; $c3 man · woman · boy; $x1 shirt · jacket · hat | "Germany is on the right path," he added, specifying his government's announced  |
| freq-pattern-S025870 | 52 | 60 | 135 | 22 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Agent($e1,$x1) & Location($e1,$x2) & Member($x1,$c2)` | $c1 black · young · brown; $c2 dog · girl · man; $e1 sit · jump · run; $x2 grass · air · field | A grey dog is bouncing a tennis ball on its head in a grass field |
| freq-pattern-S025909 | 50 | 50 | 84 | 22 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Agent($e1,$x1) & Member($x1,$c2) & Patient($e1,$x2)` | $c1 young · little · big; $c2 man · dog · boy; $e1 wear · chase · hold; $x2 ball · sign · shirt | A fur scarf is being held by an Asian woman |
| freq-pattern-S025911 | 50 | 43 | 104 | 14 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Location($e1,$x1) & Member($x1,$c2) & Member($x1,(Narrow $c2 (Member $c1)))` | $c1 green · sandy · snowy; $c2 grass · room · field; $e1 sit · stand · play | A dog is running on a snowy path |
| freq-pattern-S025920 | 49 | 43 | 102 | 13 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Location($e1,$x1) & Member($e1,$c3) & Member($x1,$c2)` | $c1 green · sandy · snowy; $c2 grass · room · field; $c3 sit · stand · play | A dog is running on a snowy path |
| freq-pattern-S025969 | 46 | 37 | 99 | 22 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Agent($e1,$x2) & Location($e1,$x1) & Member($x1,$c2)` | $c1 green · sandy · snowy; $c2 grass · room · field; $e1 sit · stand · play; $x2 man · dog · bird | A dog is running on a snowy path |
| freq-pattern-S025983 | 44 | 46 | 77 | 2 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & Agent($e1,$x1) & Member($e1,$c2) & Member($x2,$c3) & Patient($e1,$x2)` | $c1 young · little · big; $c2 wear · chase · hold; $c3 ball · sign · shirt; $x1 man · dog · boy | A fur scarf is being held by an Asian woman |
| freq-pattern-S002741 | 37 | 24 | 38 | 2 | `rule consequent:$r1 ▸ Location($e1,$x1) [denied] & rule consequent:$r1 ▸ Member($e1,$c1) [denied] & Member($x1,$c2)` | $c1 run · sit · stand; $c2 grass · water · road | There is no dog chasing a ball in the grass |
| freq-pattern-S010314 | 35 | 24 | 36 | 2 | `rule consequent:$r1 ▸ Agent($e1,$x1) [denied] & rule consequent:$r1 ▸ Location($e1,$x2) [denied] & rule consequent:$r1 ▸ Member($e1,$c1) [denied] & Member($x2,$c2)` | $c1 run · sit · ride; $c2 grass · water · road | There is no dog chasing a ball in the grass |

### The most widespread overall

The plain top by support, any structure, any label: what dominates the corpus — mostly a template's own output, which is why the tables above exclude it.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S000001 | 505 | 441 | 2165 | 1 | `Agent($e1,$x1) & Member($e1,$c1)` | $c1 play · stand · sit; $x1 man · woman · dog | The value of the deal has increased since BP first announced it in February. |
| freq-pattern-S000002 | 378 | 331 | 955 | 1 | `Member($e1,$c1) & Patient($e1,$x1)` | $c1 wear · play · cut; $x1 ball · man · shirt | The value of the deal has increased since BP first announced it in February. |
| freq-pattern-S002478 | 349 | 325 | 1581 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2)` | $c1 stand · sit · run; $c2 man · woman · dog | A man is eating a banana |
| freq-pattern-S009984 | 332 | 269 | 927 | 11 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Member($x1,$c2) & Member($x1,(Narrow $c2 (Member $c1)))` | $c1 young · black · brown; $c2 dog · man · girl | The address made no mention of the role of terrorist organisation Jemaah Islamiy |
| freq-pattern-S000010 | 280 | 153 | 470 | 1 | `Experiencer($e1,$x1) & Member($e1,$c1)` | $c1 say · look · full; $x1 male · spokesman · female | "In return we expect North Korea to give up nuclear weapons." |
| freq-pattern-S002483 | 278 | 263 | 753 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Patient($e1,$x2)` | $c1 wear · play · cut; $x1 man · woman · person; $x2 ball · shirt · trick | A man is eating a banana |
| freq-pattern-S002484 | 277 | 275 | 716 | 2 | `Member($e1,$c1) & Member($x1,$c2) & Patient($e1,$x1)` | $c1 wear · play · cut; $c2 ball · man · shirt | The value of the deal has increased since BP first announced it in February. |
| freq-pattern-S000014 | 246 | 213 | 757 | 1 | `Location($e1,$x1) & Member($e1,$c1)` | $c1 sit · stand · play; $x1 grass · beach · field | Three women are sitting in a village |
| freq-pattern-S000016 | 224 | 121 | 363 | 1 | `Member($e1,$c1) & Theme($e1,§1)` | $c1 say · tell · according_to | "In return we expect North Korea to give up nuclear weapons." |
| freq-pattern-S009985 | 213 | 231 | 589 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x2,$c2) & Patient($e1,$x2)` | $c1 wear · play · hold; $c2 ball · trick · shirt; $x1 man · woman · person | A man is eating a banana |

### The shapes with the most lexicalizations

The two levels (decision 4): the shapes that abstract over the most lexical variety, by the number of different class tuples that filled them. A shape filled by hundreds of tuples is a structural regularity of the corpus, not of a few words.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S002478 | 349 | 325 | 1581 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2)` | **646 lexicalizations** — $c1 stand · sit · run; $c2 man · woman · dog | A man is eating a banana |
| freq-pattern-S009984 | 332 | 269 | 927 | 11 | `rule consequent:$r1 ▸ Member($x1,$c1) [graded] & rule premise:$r1 ▸ Member($x1,(Narrow $c2 (Member $c1))) [graded] & Member($x1,$c2) & Member($x1,(Narrow $c2 (Member $c1)))` | **452 lexicalizations** — $c1 young · black · brown; $c2 dog · man · girl | The address made no mention of the role of terrorist organisation Jemaah Islamiy |
| freq-pattern-S000001 | 505 | 441 | 2165 | 1 | `Agent($e1,$x1) & Member($e1,$c1)` | **434 lexicalizations** — $c1 play · stand · sit; $x1 man · woman · dog | The value of the deal has increased since BP first announced it in February. |
| freq-pattern-S002484 | 277 | 275 | 716 | 2 | `Member($e1,$c1) & Member($x1,$c2) & Patient($e1,$x1)` | **422 lexicalizations** — $c1 wear · play · cut; $c2 ball · man · shirt | The value of the deal has increased since BP first announced it in February. |
| freq-pattern-S002487 | 210 | 187 | 669 | 1 | `Location($e1,$x1) & Member($e1,$c1) & Member($x1,$c2)` | **353 lexicalizations** — $c1 sit · stand · play; $c2 grass · beach · field | Three women are sitting in a village |
| freq-pattern-S009985 | 213 | 231 | 589 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x2,$c2) & Patient($e1,$x2)` | **332 lexicalizations** — $c1 wear · play · hold; $c2 ball · trick · shirt; $x1 man · woman · person | A man is eating a banana |
| freq-pattern-S025744 | 161 | 189 | 506 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2) & Member($x2,$c3) & Patient($e1,$x2)` | **326 lexicalizations** — $c1 wear · play · cut; $c2 man · woman · person; $c3 ball · trick · shirt | A man is eating a banana |
| freq-pattern-S009987 | 175 | 173 | 609 | 2 | `Agent($e1,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($x2,$c2)` | **312 lexicalizations** — $c1 sit · stand · play; $c2 grass · beach · field; $x1 man · dog · boy | Three women are sitting in a village |
| freq-pattern-S000002 | 378 | 331 | 955 | 1 | `Member($e1,$c1) & Patient($e1,$x1)` | **304 lexicalizations** — $c1 wear · play · cut; $x1 ball · man · shirt | The value of the deal has increased since BP first announced it in February. |
| freq-pattern-S009986 | 188 | 206 | 598 | 2 | `Agent($e1,$x1) & Member($e1,$c1) & Member($x1,$c2) & Patient($e1,$x2)` | **286 lexicalizations** — $c1 wear · play · cut; $c2 man · woman · person; $x2 ball · shirt · trick | A man is eating a banana |
| freq-pattern-S025745 | 128 | 137 | 438 | 2 | `Agent($e1,$x1) & Location($e1,$x2) & Member($e1,$c1) & Member($x1,$c2) & Member($x2,$c3)` | **285 lexicalizations** — $c1 sit · stand · run; $c2 man · dog · boy; $c3 grass · beach · water | A ball is being chased by a dog on the grass |
| freq-pattern-S002493 | 150 | 122 | 487 | 2 | `Agent($e1,$x1) & GroupOf($x1,$c1) & Member($e1,$c2)` | **260 lexicalizations** — $c1 person · man · child; $c2 play · sit · stand | Three women are sitting together near woven walls |

### Shapes whose matches all share a class

The generalizer's own contribution: where it says more than the pattern — a class that every `mine` match has. The pattern shown is that generalization (the record's `generalization`), with the outcome of the held-out check.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S000160 | 39 | 33 | 49 | 1 | `Member($t1,day) & Weekday($t1,$c1)` | keeps day — holds in all 39 held-out matches | Also Tuesday, a soldier drowned in an aqueduct in northern Iraq. |
| freq-pattern-S010286 | 39 | 31 | 48 | 4 | `Member($e1,$c1) & Member($t1,day) & Time($e1,$t1) & Weekday($t1,$c2)` | keeps day — holds in all 37 held-out matches | Also Tuesday, a soldier drowned in an aqueduct in northern Iraq. |
| freq-pattern-S026858 | 17 | 10 | 18 | 2 | `Experiencer($e1,$x1) & Member($e1,$c1) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | keeps day — fails held-out: day not in every one of 11 matches | "Our policies are well known and I'm not aware of any changes," Secretary of Sta |
| freq-pattern-S026860 | 17 | 13 | 20 | 4 | `Member($e1,$c1) & Member($t1,day) & Patient($e1,$x1) & Time($e1,$t1) & Weekday($t1,$c2)` | keeps day — holds in all 15 held-out matches | Also Tuesday, a soldier drowned in an aqueduct in northern Iraq. |
| freq-pattern-S027527 | 12 | 14 | 13 | 4 | `Agent($e1,$x1) & Member($e1,$c1) & Member($t1,day) & Time($e1,$t1) & Weekday($t1,$c2)` | keeps day — holds in all 16 held-out matches | Two British women lost a desperate court battle on Wednesday to have babies usin |
| freq-pattern-S027541 | 12 | 9 | 13 | 4 | `Member($e1,$c1) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1) & Weekday($t1,$c2)` | keeps day — holds in all 11 held-out matches | One, Capt. Doug McDonald, remained hospitalized in critical condition on Thursda |
| freq-pattern-S027935 | 11 | 4 | 14 | 4 | `Theme:$e1 ▸ Member($e2,$c1) & Agent($e1,$x1) & Member($e1,tell) & Recipient($e1,$x2) & Theme($e1,§1)` | keeps tell — holds in all 5 held-out matches | "I go to their website and start complaining to them, would you please, please,  |
| freq-pattern-S027939 | 11 | 7 | 11 | 3 | `Theme:$e1 ▸ Member($e2,$c1) & Experiencer($e1,$x1) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | keeps day — holds in all 7 held-out matches | Coca-Cola announced Friday morning that the U.S. Attorney's office in Atlanta ha |
| freq-pattern-S012132 | 10 | 7 | 13 | 4 | `Experiencer($e1,$x1) & Member($e1,full) & Member($x1,$c1) & Of($e1,$c2)` | keeps full — holds in all 12 held-out matches | A dog is running alongside a fence on a track full of dirt |
| freq-pattern-S028260 | 10 | 4 | 10 | 7 | `Theme:$e1 ▸ Member($e2,$c1) & Theme:$e1 ▸ Patient($e2,$x1) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | keeps day — holds in all 4 held-out matches | Coca-Cola announced Friday morning that the U.S. Attorney's office in Atlanta ha |
| freq-pattern-S028634 | 9 | 4 | 9 | 4 | `Theme:$e1 ▸ Patient($e2,$x1) & Experiencer($e1,$x2) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | keeps day — holds in all 4 held-out matches | Coca-Cola announced Friday morning that the U.S. Attorney's office in Atlanta ha |
| freq-pattern-S029228 | 8 | 3 | 8 | 4 | `Theme:$e1 ▸ Agent($e2,$x1) & Theme:$e1 ▸ Patient($e2,$x2) & Member($t1,day) & Theme($e1,§1) & Time($e1,$t1)` | keeps day — holds in all 3 held-out matches | Coca-Cola announced Friday morning that the U.S. Attorney's office in Atlanta ha |

### Candidates using a distribution rule

The artifact set, last: the candidates the *using a distribution rule* label took out of the tables above. Unfiltered, these would lead every ranking.

| id | mining families | held-out families | mining sentences | candidates merged into this row | pattern | what the variables stood for | an example |
|---|---|---|---|---|---|---|---|
| freq-pattern-S000013 | 250 | 187 | 662 | 1 | `rule premise:$r1 ▸ PartOf($x1,$x2) & GroupOf($x2,$c1)` | $c1 person · man · child; $x2 person | Three women are sitting in a village |
| freq-pattern-S000015 | 240 | 181 | 604 | 1 | `rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2)` | $c1 play · sit · stand; $x2 person | Three women are sitting in a village |
| freq-pattern-S002485 | 239 | 180 | 602 | 1 | `rule consequent:$r1 ▸ Member($e1,$c1) & rule premise:$r1 ▸ PartOf($x1,$x2) & GroupOf($x2,$c2)` | $c1 play · sit · stand; $c2 person · man · child; $x2 person | Three women are sitting in a village |
| freq-pattern-S000022 | 186 | 152 | 519 | 1 | `rule consequent:$r1 ▸ Agent($e1,$x1) & rule consequent:$r1 ▸ Member($e1,$c1)` | $c1 play · sit · stand; $x1 man · woman · person | Three women are sitting in a village |
| freq-pattern-S000034 | 130 | 86 | 213 | 1 | `rule consequent:$r1 ▸ Member($e1,$c1) & rule consequent:$r1 ▸ Patient($e1,$x1)` | $c1 wear · eat · kill; $x1 southern · letter · home | DNA tests will be performed to confirm his identity. |

