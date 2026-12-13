# Conventions of the catalog

What decides whether a representation belongs in the catalog. Read it before proposing a change (`PROPOSING.md`);
the reference for each file and command is `README.md`. Every block marked `case:` below is checked against the
emitter by `tests/test_propose.py`, so it shows what the code writes today.

## 1. What a parse is

- **Recognition, not composition.** The parser fills templates — instances with slots, as JSON — and code renders
  the statements. The parser's only judgments are readings of the text: which template fires, a class or a group,
  which earlier mention a pronoun picks up. It never writes a statement, estimates a likelihood, or adds what it
  knows about the world.
- **What it cannot carry, it reports.** In the default mode a part of the text that no template covers goes under
  `unmapped` as `{span, code}` with a gap code (`catalog/_general.yaml`, `gap_codes`), and a remark on the
  instructions themselves under `issues`. A reported gap is a correct reply; a silent drop and a forced fit are not.
- **Every instance carries its `span`**, the words it was built from, verbatim. A span is provenance, never
  meaning: the emitter ignores it.

## 2. What a statement says

1. **The sentence's commitment, never the world's truth.** "Every mosquito carries malaria" is written at strength
   1.0 although false. The strength is the quantity the text states, the confidence the kind of claim; both are set
   by the emitter from the slots (`README.md`, *Rules of the road*, has the numbers). Contradictory sentences are
   both recorded; weighing them is a reasoner's work.
2. **No more than the text.** No world knowledge, no consequence the sentence does not draw, no default filled in.
   What the parser resolves rather than reads is a statement of its own, at its own certainty, and the statement of
   the text stays as written: a pronoun's antecedent is a `Coref` link (certain 0.99, likely 0.8, unsure 0.5,
   unlikely 0.2); a unit the text leaves out stays the reserved symbol `unspecified`, and the unit the reader
   understands is a link at its certainty; a relation among a group's members that the text leaves unsaid (the two
   jugs are different) is a mark at its certainty. A template that adds a resolution gives it a `certainty` slot and
   a `truth:` table keyed on it, as `coref`, `measure` and `reciprocal` do. WHICH earlier claim a later sentence
   denies, replaces or takes back is a resolution too: a `revision` instance at its certainty, and the program takes
   the claim back only when the parser is certain (§3). So is WHICH earlier clause a connective relates its sentence
   to (". But …", ". … , however, …"): that `link` carries a `certainty`; a link inside one sentence has none.
3. **No less than the text.** Every content word is in an instance's span or in an `unmapped` span. A reading that
   leaves a condition, an exception, a restriction or a hedge out states more than the sentence does.
4. **Never shaped for a reasoner.** What an engine cannot run is a matter for a lowering (`tmpl/lower_*.py`) or a
   rule (`rules.yaml`), never a reason to write a statement differently. A rule is judged by whether it is valid
   and whether it is measurably useful.
5. **One statement, one name.** What a text states twice at the same truth value is written once: two names for one
   statement reach a reasoner as two pieces of evidence.

## 3. How the constructions are written

A verb is an event individual with its class, its roles and its tense as separate statements; a property or a
kind is `Member`; a name is `Name` on an individual:

<!-- case: communication "Yusra told Lamine a secret." -->
    (: n1_name (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))
    (: x1_member (Member sk_secret_1 secret) (STV 1.0 0.99))
    (: c1_member (Member sk_tell_1 tell) (STV 1.0 0.99))
    (: c1_agent (Agent sk_tell_1 sk_yusra_1) (STV 1.0 0.99))
    (: c1_recipient (Recipient sk_tell_1 sk_lamine_1) (STV 1.0 0.99))
    (: c1_theme (Theme sk_tell_1 sk_secret_1) (STV 1.0 0.99))
    (: c1_past (Past sk_tell_1) (STV 1.0 0.99))

A scope — a denial, a modal, a belief, a decision — SEALS its content as one term. The content is stated inside the
scope and nowhere else, so nothing reads it as a fact:

<!-- case: negation "Yusra never laughs." -->
    (: s1_not (Not (And (Member sk_laugh_1 laugh) (Agent sk_laugh_1 sk_yusra_1))) (STV 1.0 0.99))

<!-- case: attitude "Lamine decided to leave." -->
    (: a1_theme (Theme sk_decide_1 (And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_lamine_1))) (STV 1.0 0.99))

What the text leaves open between alternatives (or, either … or) is ONE statement, an `Or` over them, and neither
alternative is stated on its own. Where they are one predication but for one participant, the event is one, and what
the sentence is sure of is stated beside the `Or`:

<!-- case: alternative "Either Teodor or Yusra will ring the bell." -->
    (: s1_member (Member sk_ring_1 ring) (STV 1.0 0.99))
    (: s1_patient (Patient sk_ring_1 sk_bell_1) (STV 1.0 0.99))
    (: s1_future (Future sk_ring_1) (STV 1.0 0.99))
    (: s1_or (Or (Agent sk_ring_1 sk_teodor_1) (Agent sk_ring_1 sk_yusra_1)) (STV 1.0 0.99))

A sentence that revises a claim the text made before — denies it, replaces it, takes it back — leaves the earlier
sentence as it was parsed and states only what it says itself; a `revision` link names the earlier claim. The link is
no statement. The program acts on it: a claim the parser is certain about is no longer stated — under a bare denial
it stands inside `Not`, at the denying sentence's own commitment — and in a text read sentence by sentence the
record of the revising sentence lists the earlier statements as superseded, so the history stays whole
(`README.md`, *What a record tells*). The link names what is revised and no more: a clause said again with another
time or place revises that time or place alone, and the earlier clause stays as it was stated. Read after "Lamine
sold the quilt.":

<!-- case: revision "That is false." -->
    (: s2_v1_not (Not (And (Member sk_sell_1 sell) (Agent sk_sell_1 sk_lamine_1) (Theme sk_sell_1 sk_quilt_1) (Past sk_sell_1))) (STV 1.0 0.99))

A sentence that takes back a sentence which had itself revised — a denial, a withdrawal, a correction — and puts
nothing in its place undoes that revision: what the revising sentence had stated goes, and the claim it had taken
back is stated again, in the record of the sentence that takes it back. Read after "Ilse varnished the oar." and
"That is untrue.":

<!-- case: revision "Ignore that last remark." -->
    (: s1_e1_member (Member sk_varnish_1 varnish) (STV 1.0 0.99))
    (: s1_e1_agent (Agent sk_varnish_1 sk_ilse_1) (STV 1.0 0.99))
    (: s1_e1_patient (Patient sk_varnish_1 sk_oar_1) (STV 1.0 0.99))
    (: s1_e1_past (Past sk_varnish_1) (STV 1.0 0.99))

A hedge adds no statement: it sets the truth value of the clause it hedges.

<!-- case: hedge "Yusra probably left." -->
    (: s1_member (Member sk_leave_1 leave) (STV 0.9 0.7))
    (: s1_agent (Agent sk_leave_1 sk_yusra_1) (STV 0.9 0.7))

What the text says of a class, of every member of a group, or under a condition is a RULE: an `Implication` over
variables, with what the rule brings into being written as a function of the variable (`(sk_hunt $x)`). A class
narrowed by a modifier is a term, `(Narrow owl (Mod barn))`, not a new word.

<!-- case: generic "Barn owls hunt." -->
    (: r1_implication (Implication (Member $x (Narrow owl (Mod barn))) (And (Member (sk_hunt $x) hunt) (Agent (sk_hunt $x) $x))) (STV 0.9 0.7))

<!-- case: class-statement "Herons are birds." -->
    (: k1_inheritance (Inheritance heron bird) (STV 1.0 0.99))

A question states nothing; its record is a query (`tmpl/query.py`).

## 4. What a template is

- **A construction, never a word.** A template covers a grammatical construction — a kind of clause, of phrase, of
  link between clauses — for every word that can fill it. A verb, a noun or an adjective that is new to the catalog
  is a lemma in a slot of a template that exists. "Report", "supersede" and "invalid" need no template.
- **A boundary is part of a template.** Its `trigger.boundary` names what looks like the construction and is not,
  and which template or gap code takes it instead; its abstain examples test that.
- **Heads are few and typed.** A head (`PartOf`, `Agent`, `Implication`) is a relation in
  `atom-type-substrates.json` with the types of its arguments; the type checker (C9) holds every statement to it. A
  new head is a new general relation, named for what it relates, not for the sentence that prompted it.
- **What a template emits is a contract.** Other teams hold parses, rules and loaders written against the
  statements a construction gets today. A change adds what was not carried; it does not restate what is.

## 5. Examples and cases

- **Two sections, two jobs.** `examples.shown` is rendered into the prompt and teaches; `examples.held_out` is
  never shown and tests. No sentence is in both, and no held-out sentence quotes the prompt (`tmpl.suite check`).
- **What a case tests is not in the prompt.** The phrase a held-out case turns on — an abstain case's span, its
  sentence when it names none; a span a firing case expects as unmapped — stands nowhere in the rendered prompt,
  not even in another sentence: a line that shows the phrase has answered the case before it is asked. The same
  check holds each such phrase against the prompt (`prompt-phrase`). `suite/prompt_phrases.json` records the cases
  that broke this when the check was written — each to be worded differently, or accepted because the phrase is
  the construction's own marker — and takes no entry for a new case.
- **Two casts.** The shown examples use one set of names and places (Odile, Pieter, Marisol, Henrike, Femke, Anouk,
  Joost; Westmarch, Brackenford), the held-out cases another (Yusra, Lamine, Teodor, Ottoline; Calderwick,
  Aldmoor). A new example keeps to its section's cast.
- **Invented sentences only.** No sentence from a dataset, a benchmark, the legacy prompt or anybody's private
  text. A private sentence that shows a gap is replaced by an invented one with the same construction.
- **A case states its expectation.** A firing case (`positive`, `contrast`, `scoped`, `optional`) carries the
  instances the parser should give (and the `unmapped` spans it should report, when part of it is not covered),
  among them at least one of its own template: a `contrast` case is a near sentence the template still fires on,
  read differently. An abstain case is a sentence the template leaves alone, and names what should take it
  instead: `expected: {abstain: true, template: <id>}`, or a gap code and its span.
- **A stored run record is evidence.** `suite/raw/` holds what a model replied under a given version of the
  prompt. Records are added by a collect; they are never edited, moved or removed by hand.

## 6. The prompt is paid for

The rendered catalog (`generated/PROMPT_CATALOG.txt`) is sent with every sentence anybody parses. Every line of a
trigger, a slot's doc or a shown example costs each of those calls and competes with every other line for the
model's attention. The smallest wording that fixes a reading is the right one; a held-out case costs nothing, and
neither does a template's `notes:` — it is not rendered, so it teaches the parser nothing either. And the prompt
does not contradict itself: a line that sends a construction one way is reworded when another line sends it
elsewhere, in whichever template it stands.

The shared text at the top of the prompt (`catalog/_general.yaml`) is read with every sentence, by every template.
Reword it only for a cause that lies in it, and never where it says what a reply looks like: other teams' code
reads that.
