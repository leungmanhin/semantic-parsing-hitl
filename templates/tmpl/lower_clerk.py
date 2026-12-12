"""CLAIM FORMS: a parse's records → the claim proposals of a provenance-priced intake.

``tmpl.lower_pettachainer`` writes a parse for an ENGINE: the same statements in another spelling. This module writes it
for a consumer of another kind: an intake whose deterministic "Clerk" keys, prices and records CLAIMS. There a claim is
ONE term, with the words of the text it came from and one number — how firmly the text asserts it. Who said it, what the
claim is worth and how it pools with other reports are that consumer's to add; nothing of that is decided here. The
notation is the one that intake teaches its own reader (its ingress rulebook, version 10.2): this module writes the
forms the rulebook teaches, so that what the consumer builds on them (its typing of a claim, its keys, its questions)
meets our claims as it meets its own.

WHAT CHANGES SHAPE. Our statements are small atoms over the symbols of one text; a claim is one closed term:

    an event      the atoms of one event — its class, its roles, its place, time and manner — are ONE claim, the
                  event a bound variable:  (exists ($e) (and (run $e) (agent $e mirela-1) (patient $e $a) (bakery $a)))
                  An indefinite participant is bound beside the event with its kind; events that share an indefinite
                  are one claim, so that the sharing is not lost — and so is whatever a clause says MORE of a thing
                  the text has brought in, under a tense, a denial or an alternative: a crate was damaged,
                  ``(exists ($a) (and (crate $a) (truth-scope (damaged $a) …)))``; its kind binds it, once.
    alternatives  our ``Or`` is that notation's ``or``, each alternative a clause inside the claim of what the
                  alternatives are about (the catalog's alternative template states what they share beside it):
                  ``(exists ($e) (and (ring $e) (patient $e (unresolved "the bell")) (or (agent $e teodor-1) (agent
                  $e yusra-1))))``. An indefinite that one alternative alone brings in is bound inside it; whole
                  clauses are ``(or (exists …) (exists …))``.
    a state       ``(Member x k)`` is the one-place predicate ``(k x)``; a relation keeps its two places,
                  ``(near a b)``; having is ``(has owner thing)``. Where it holds is said of its subject beside
                  it, ``(and (happy x) (in x calderwick))``, and so is a NOUN predicate's own of-phrase — the
                  subject is that noun: a maze of stalls, ``(and (maze x) (of x $a))``. A state that an EVENT
                  names (saw the lantern lit, sang while the kiln was hot) keeps its own claim, and stands in the
                  event's claim as what holds, tenseless as an aim is: ``(stimulus $e (lit x))``,
                  ``(during $e (hot x))``. Whatever else our statements say of a state's symbol is said of what
                  holds: its span from a date, the truth-scope's bounds (until 1900: ``(truth-scope P (interval
                  (unresolved) "1900-12-31T23:59:59+08:00"))``), from words, OURS, ``(end P (unresolved "noon"))``;
                  a measure of it, the dimension applied to what holds, ``(equal (duration P) (quantity 6 week))``,
                  a duration with no number in its own words, ``(equal (duration P) (unresolved "a long time"))``;
                  a particle, a focus word, a time relation, OURS, ``(still P)``, ``(only P ladder)``, ``(during P
                  $e)``. A direction from a place is OURS, ``(direction-from x y north)``. A state that holds MORE
                  THAN ONE THING — a graded property holds the property and its degree — is, wherever something
                  names it, all of them: ``(and (worn x) (so (worn x)))``. What holds may name what the same
                  claim binds by its kind (a rope the text brings in): it is bound around every writing of it.
    a name        an individual has an id, and its name is a fact about it: ``(called mirela-1 "mirela")``.
    a description a definite phrase that nothing here resolves stays in its words, ``(unresolved "the harbour")``; a
                  possessed thing is the relation applied to its owner, ``(blanket-of marisol-1)``. A consumer that
                  holds the individual passes its id (``bindings``: our symbol → its id).
    a pronoun     is written as its antecedent when the parse links the two with at least ``RESOLVED`` certainty;
                  below that it stays ``(unresolved "she")`` and the link is a proposal of the parser's own,
                  ``(hypothesis parser (candidate-same (unresolved "she") odile-1))``, with no strength.
    tense         a past event has ``(time $e (prior-to "<utterance time>"))`` unless the text dates it; a past state
                  is ``(truth-scope P (interval (unresolved) (prior-to "<utterance time>")))``; the future is
                  ``(will P)``; a habit is ``(habit S A (usually) none (interval unspecified))``.
    a rule        the variables are bound: ``(forall ($x) (implies (badger $x) (exists ($e) (and (sleep $e) …))))``;
                  a rule held inside a report, a belief, a modal, a tense or another rule's consequence is written
                  there in the same forms, binding only what the clause around it leaves free.
                  A habit held there is written as a habit; a habit DENIED there sits low on its scale and is kept,
                  its position not ours to give. "Might" inside a clause is no hedge on the claim: the content of a
                  belief, the holder's degree, ``(degree teodor-1 P (interval 0.5 0.5) (phrase "might"))`` (inside a
                  saying or another attitude, that degree is the content); elsewhere ``(possibly P)``.
    what someone  a saying or an attitude with its content is ``(says x P)``, ``(believes x P)`` — the notation's own
    says or holds two heads — or, OURS, the attitude word as parsed, ``(know x P)``, ``(aware x P)``; a saying with an
                  addressee, a time or a manner keeps the event form, the clause as its ``content``. A question is
                  the asking, ``(asks <speaker> P)`` (the asked word a bound variable, a choice an ``or``), a command
                  the requesting, ``(requests <speaker> P)``, the act the addressee's. A YES / NO QUESTION SOMEONE
                  IN THE TEXT ASKS, wonders about or is told the answer to (``(Theme e (Whether P))``) is that same
                  asking with its asker, ``(asks teodor-1 P)``, when the clause says no more than who asked; with an
                  addressee, under a denial or with another verb the event or the attitude keeps its form and what
                  is asked about is OURS in the content's place, ``(whether P)`` — never P itself, which nobody
                  states. A WH-QUESTION someone asks, holds or is told (``(Theme e (Question $who P))``) goes the
                  same two ways: the bare asking is ``(asks teodor-1 P)`` with the asked word bound beside what P
                  binds, as in a question of the text's own; elsewhere what is asked is OURS in the content's
                  place, ``(question ($q) P)``, the asked word bound there. A kind that is asked for is
                  the variable in the predicate's place: what is he, ``(exists ($q) ($q lamine-1))``; what did she
                  do, ``(exists ($e $q) (and ($q $e) (agent $e yusra-1)))``. What is LIKED or PERCEIVED, when it
                  is a clause, fills the role the parse gives it (OURS): ``(stimulus $e (exists ($e2) …))``.
    two clauses   a reason or a contrast the text states between two clauses is a claim of its own beside theirs,
                  each part written as it stands alone and a denied part under ``not``:
                  ``(because REASON RESULT)``, ``(although CONCESSION MAIN)``; an aim is the action's ``purpose``,
                  the intended act with no tense and no modal; a cause given as a thing is the event's ``reason``.
    an amount     on an event it is the event's ``quantity``: ``(quantity $e (quantity 6 hour))``, a duration with no
                  number in its own words, ``(quantity $e (unresolved "all day"))``; a measure of a thing
                  is the dimension applied to the thing, equal to the amount: ``(equal (weight x) (quantity 40
                  kilogram))`` (OURS: modelled on the rulebook's own comparison of two such terms); how often an event
                  recurs is its habit's recurrence, ``(every (quantity 2 week))``.
    how many      a group is a quantity of its kind, ``(quantity 3 badger)``, ``(quantity several badger)``,
                  ``(about (quantity 30 badger))``; a part of a definite whole is a quantity OF that whole,
                  ``(quantity 20 (unresolved "the students"))``, ``(quantity half (unresolved "the loaf"))``; an
                  amount the text gives in several words keeps them, ``(quantity (unresolved "a lot") water)``; a
                  definite or possessed plural stays in its words. A bound (at least, at most) is OURS:
                  ``(at-least (quantity 90 weaver))``. A plural with NO count, no quantity word and no article
                  (lanterns, paper lanterns) is that rulebook's "things said to exist, with no count": bound
                  like one thing of its kind, ``(exists ($a) (and (lantern $a) …))`` — how many is not carried,
                  and the claim's detail says so. A percentage is the share as that notation spells one, OF its
                  whole: ``(quantity (quantity 60 percent) (unresolved "the hives"))``; the whole may be a kind
                  the text names by a word, ``(quantity (quantity 41 percent) population)``.
    amounts       a unit the text leaves out is the one our link supplies when the parse is sure of it (as a sure
    and counts    pronoun is written as its antecedent), else the bare number, ``(equal (capacity x) 6)``; an
                  asked amount ``(quantity $q $u)``; a change, OURS, ``(measure-by $e price (quantity 8 percent))``,
                  ``measure-from``, ``measure-to``. A count given as a range, OURS, ``(quantity (range 400 500)
                  pilgrim)``; an asked count ``(quantity $q quilt)``; a hedge word other than about, OURS, ``(nearly
                  (quantity 14000 household))``; a described counted plural ``(quantity 3 $k)``, its kind a kind
                  variable defined by the description; a share as a fraction, OURS, ``(quantity (fraction 1 3) W)``,
                  the rest ``(quantity rest W)``; how many times an event happened ``(quantity $e (quantity 2
                  knock))``, a vague count as a group's, ``(quantity $e (quantity many knock))``. A vague distance
                  between two ordered events or times (long before, shortly after), OURS, beside the ordering:
                  ``(before-by $e $e2 (unresolved "long"))``. A tag after a name (a code, a title), OURS, ``(tag x
                  "IATA: CDF")``.
    particles     again, already, still on an event, OURS, ``(again $e)``; over a denial (has not left yet, still
                  has not left) said of the denial, ``(still (not …))``, which is a claim of its own beside it.
                  A property of a kind ``(common crane)``;
                  with where or when it holds, as ``(reliable X DOMAIN)`` takes a domain, ``(rare crane winter)``;
                  a degree for a class, OURS, ``(for-class (short x) glazier)``. An event's span whose end the
                  text gives in words: the notation's relations, ``(until $e (unresolved "dawn"))``, ``after``.
    a noun that   names an event (the delay) is bound as an event of its class, with its tense and its roles. A noun
    names         before a noun (a river guide) is the head noun and, OURS, the compound as one kind: ``(guide x)
                  (river-guide x)`` — of an event's class as of a thing's (a morning rehearsal: ``(rehearsal $e)
                  (morning-rehearsal $e)``), and an adjective on it is its own predicate.
    a narrowed    a class the noun phrase narrows has no symbol there. Said OF A THING it is the thing's kind and
    class         what each restriction says of the thing: a name or a date before the noun, OURS, ``(mod x
                  aldmoor-1)``, ``(mod x (year-of "1923"))``; a period, OURS, ``(within x (century 17))``; an owner
                  ``(has o x)``; a relation ``(in x calderwick-1)``; a relational noun ``(exists ($s) (and (mayor
                  $s) (bearer $s x) (theme $s calderwick-1)))``; a relative clause ``(exists ($e) (and (weave $e)
                  (patient $e x) (agent $e lamine-1)))``. IN A KIND'S PLACE — the class of a superlative or an
                  ordinal, a class word as a filler — it is a KIND VARIABLE the claim binds and defines by its
                  members, a variable in the predicate's place as an asked kind is: ``(exists ($k) (and (forall
                  ($y) (implies ($k $y) (and (album $y) (has ottoline-1 $y)))) (forall ($y) (implies (and (album
                  $y) (has ottoline-1 $y)) ($k $y))) (ordinal x 2 $k $k)))``. The rule that defines such a class
                  in our statements says nothing more there: not carried.
    how often     a frequency word makes the clause a habit whose recurrence is the word itself, as the text has
                  it: ``(habit S A (often) none (interval unspecified))``, ``(every morning)``, ``(twice a week)``,
                  at a clock time ``(usually (at "12:00"))``, a state's habit its predicate; "never" and "hardly
                  ever" are the habit low on its scale, ``(degree S (habit S A (usually) …) (interval 0.03 0.03)
                  (phrase "never"))`` — that rulebook's own example and number; seldom and rarely need a position
                  of their own and are kept. A recurrence that holds on every occasion over a when-clause or a
                  class (whenever Yusra sang …; every shop … on Mondays) is the rule it states; on some occasions
                  only, it is the habit — of the when-clause's event with what the text adds to it, of another
                  event with the recurrence ``(usually (when P))``, of each member of a class, ``(forall ($x)
                  (implies (ferret $x) (habit $x … (often) none (interval unspecified))))``. A state at a time the
                  text gives in words or by an occasion is OURS, ``(holds-at P T)``; a counted group of former
                  members counts a kind variable, those who were and are not; a preposition over a clause is OURS,
                  ``(except P x)``; a focus word over a modal's event is over the possibility. "Seems" and "appears" are the speaker's hedge: the clause at the
                  strength of our hedge word "apparently".
    focus         a focus word (only, even, also) is OURS, on its event, ``(only $e lamine-1)``; over an event only
                  a denial states (not even Teodor laughed) it is over the denied clause, ``(even (not P) teodor-1)``.
    ours          an obligation, a permission, an ability and a comparison have no form there: they are written
                  with our own head, ``(obligated P)``, ``(can P)``, ``(more hard basalt chalk)``, and marked; so are
                  a weak obligation (should, ought to, supposed to), ``(should P)`` — its strength on our dial is
                  how strong the obligation is, never the speaker's doubt, so the claim is plain —, what would be,
                  ``(would P)``, and a counterfactual, ``(counterfactual A B)``, each part as it would stand alone.
                  A noun's content clause and the act a gerund clause names are a thing and a clause with no
                  preposition between them: written as a preposition over a thing and a clause is, the head's own
                  word, ``(that (unresolved "the claim") P)``, ``(act (unresolved "painting the gate") P)``; P is
                  what the claim or the act is, never a claim of the text's.
    evidence      what a perception verb gives as evidence (looks, sounds, smells, feels, tastes) is the notation's
                  manner of knowing around the claim, ``(manner-of-knowing (cold x) feel)``; a denied seeming is
                  what seems, leaned against at the strength of an appearance.
    improvised    A PARSE MADE IN THE IMPROVISE MODE (``mode="improvise"``) may hold a head this module has no form
                  for — one a template of the reply's own writes, or one of ours in a shape that mode stretched it
                  into. It goes out UNDER ITS OWN NAME, marked as ours (``own_heads``), each argument written as
                  that kind of argument is written everywhere — a symbol as the consumer's term, a clause as a
                  clause, a word, a number and words as they are: ``(InsteadOf sk_walk_1 (And …take the ferry…))`` is
                  one more conjunct of the walking, ``(instead-of $e (exists ($e2) (and (take $e2) …)))``, as a
                  preposition is; said of no event it is a term of its own, ``(as-if P Q)``. In the default mode
                  such a head is kept, as ever: there a head with no form shows what this module lacks.
                  A head the reply COINED (none of the substrate's) takes a clause in any place, so a STATE it names
                  after its first place is read there as what holds: ``(follows-from $e (worn x))``.
                  AN EVENT THAT A DENIAL OR A POSSIBILITY HOLDS, NAMED FROM OUTSIDE IT (a link of the reply's own
                  to the event of a denied clause): the denial is a claim of its own, as ever, and the statement
                  that names the event is written with the event as what it is — its clause, as a state that
                  another event names is —, ``(let-alone (exists ($e) (and (open $e) …)) (exists ($e2) …))``;
                  never one claim with the event bound outside its denial, which would deny next to nothing.
                  WHAT THE PARSER SAID OF ITS OWN PARSE goes with the claims as fields (``tmpl.marks``): each
                  claim's ``detail`` says ``improvised``, the notes on the instances its records are written
                  from — one it stretched, also one written INSIDE a record, as a negation is —, and
                  ``own_templates``, the templates of the reply's own among them (id and title: the one place
                  that says what a coined head means); an entry of ``folded`` / ``kept`` / ``not_carried`` says the
                  same of its record when there is any, a ``left_out`` piece the notes that went with it, and
                  ``notes_without_statement`` a note whose instance is in no record. No claim is written or
                  priced differently for a mark.
    what a verb   a verb that implies its complement (managed to open, continued to wait) or its denial (failed to,
    implies       forgot to) is its own event with the complement as its ``content``, and the complement is a
                  claim of its own, at the verb's tense: asserted, or below one half when the verb precludes it.
                  A state that continues (remained closed) is asserted as the state it is.

THE NUMBER. Our truth value says two things on one dial: how much (most 0.9, no 0.0) and how firmly (probably 0.9).
A claim's number is the FIRMNESS alone, and how much is part of the term:

    firmness      ``PLAIN`` (0.93) for a flat assertion — that intake's declared convention —, and a hedge's
                  strength s on our dial read as ``0.5 + (PLAIN - 0.5) * 2 * (s - 0.5)``: one line through the
                  two fixed points, ours 1.0 ↔ 0.93 and ours 0.5 ↔ 0.5. A DENIAL is the same term below one half
                  (``1 - s`` on our dial, so a flat denial is 0.07): no ``not`` leads a claim.
    how much      every / all / each and a bare generic are ``forall``; most is ``(most ($x) R B)``; no / none is the
                  rule over the denied consequent, ``(forall ($x) (implies R (not B)))``. Many and few have NO form
                  in that notation yet: such a rule is reported under ``kept``, never rounded to another word.
    confidence    ours (the kind of claim: 0.99 / 0.9 / 0.7) is not carried: that consumer computes its own from
                  who said the claim.

NOTHING ATTACHED TO A CLAIM IS LEFT BEHIND. A parse's records are grouped into claims by what they are about: the
records of one event or state, of the indefinites they share (what a clause inside a statement says of one that the
text types elsewhere included: only a clause that holds a symbol's own typing is closed over it), and whatever else
mentions an event that another record holds inside itself (a focus word on an event under a modal, on an event inside
a report). A group is written as a
whole or kept as a whole: a claim never goes out without its tense, its time, its place or a word that qualifies it.
What a text states in SEVERAL claims is written claim by claim, and a claim with no form yet does not hold the others
back.

NOTHING IS DROPPED UNSEEN. Every record of the parse lands in exactly one place: in a proposal (``detail`` names the
records of each); under ``folded`` — what is written INSIDE the terms that mention its symbol (the facts of a time,
a group's count, the kind a definite phrase names in its own words); under ``kept`` with the reason this module has no
form for it; or under ``not_carried`` — what the other notation has no place for by design (a pronoun's gender, the
default of a narrowed class, our per-member rule beside a group's own claim), each with its reason. A claim is written
only when every record of it has a form: a claim with a part left out would say less than the text.

THAT NOTATION'S OWN WORDS ARE NEVER OURS. Its connectives, its forms with a fixed number of parts, its binders and its
role names (``RESERVED``, ``TAUGHT_ROLES``) mean there what its rulebook says, and its admission refuses a WHOLE
submission for one term that uses one of them in another shape, or that stands under a connective it takes in no
shape (unless, only-if, iff, xor, nand, nor). So a word of ours never stands under such a name. A kind, a property or
an event class spelled so (a degree, a habit, equal, a patient) is kept with that reason (``predicate``); so is a
head with no form of its own here — one the reply coined (OnlyIf, Equal), one of ours in a shape no branch knows —,
except our ``And`` / ``Or`` over two parts or more, which ARE its connectives, and a role name said of an event with
what fills it (``own_form``). ``refused_there`` is the last look at every claim before it is proposed, whatever wrote
it: a claim that still holds such a term is kept, and the text's other claims go out without it.

THE WORDS A CLAIM QUOTES (``parsed_region``) are stretches of the text as that consumer matches them: in the text's
order, none reaching into the next, each found exactly once — counted as a search by bytes counts, so a stretch that
overlaps itself is two (no no, in "no no no"). A span found more than once is quoted with its neighbours, and
stretches that then meet are one. A span that is not in the text word for word cannot be quoted: the claim's notes
name it; and a claim with nothing to quote quotes the whole text, never nothing. One stretch that consumer cannot
match and its admission refuses the whole submission.

    proposals(item, catalog=None, *, speaker, utterance_time, text=None, addressee=None, bindings=None)
        -> {"proposals": [{"term", "parsed_region", "parsed_strength", "rests_on", "rival_interpretations",
                           "revises"}, …],                                  the consumer's record, nothing else in it
            "detail":    [{"records": [...], "own_roles": [...], "own_heads": [...], "notes": [...]}, …]   one per
                         proposal, ours: its records, the role names and predicates of OURS it uses, what to know
            "folded":    [{"record", "term", "why"}, …]
            "kept":      [{"record", "term", "why"}, …]
            "not_carried": [{"record", "term", "why"}, …]}
           and, with ``mode="improvise"``, "left_out": what the emitter could not write (``tmpl.partial``) — the
           parse's own templates (``item["templates"]``) are read first (``tmpl.imagine``) —, in each ``detail``
           "improvised" and "own_templates" (the module doc: improvised), and "notes_without_statement"

``speaker`` is the consumer's id for whoever the text comes from, ``utterance_time`` when it was said, as an ISO date
and clock time with its UTC offset ("2026-12-02T09:00:00+08:00").
"""
from __future__ import annotations

import datetime as _dt
import re

from . import catalog as CAT
from . import emit as E
from . import imagine as IM
from . import marks as MK
from . import partial as P
from .lower import Str, render

PLAIN = 0.93            # a flat assertion (the consumer's declared convention)
MIDDLE = 0.5            # leaning neither way; "might"
RESOLVED = 0.8          # a coreference link at least this certain is written into the term
PROPOSER = "parser"     # whose proposals the parser's own are

#: our role heads → the consumer's role names (each with its event first). Its sixteen roles: agent, patient, theme,
#: recipient, instrument, time, place, source, destination, quantity, reason, condition, purpose, manner, content, result.
ROLES = {"Agent": "agent", "Patient": "patient", "Theme": "theme", "Recipient": "recipient", "Instrument": "instrument",
         "Source": "source", "Goal": "destination", "Manner": "manner", "Location": "place"}
TAUGHT_ROLES = {"agent", "patient", "theme", "recipient", "instrument", "time", "place", "source", "destination",
                "quantity", "reason", "condition", "purpose", "manner", "content", "result"}
#: our other heads that attach a participant to an event: carried under their own name (the rulebook leaves such a
#: predicate to the parser), listed as ``own_roles`` in a proposal's detail
EVENT_HEADS = {"Experiencer", "Stimulus", "Holder", "Bearer", "Beneficiary", "CoAgent", "Path", "Direction", "DirectionFrom", "Extent"}
#: the roles whose filler may be a CLAUSE (our head → the role's name): what is held or said is the notation's own
#: ``content``; what is liked or perceived keeps the role the parse gives it
CLAUSE_ROLES = {"Theme": "content", "Stimulus": "stimulus"}
#: what a term may name and still stand in ANOTHER claim than the one that binds things: nothing an ``exists`` binds
CLOSED_KINDS = {"named", "definite", "mention", "word", "literal", "time", "group", "amount"}
#: NO TAUGHT FORM (ours, marked): a focus word on an event, ``(only $e lamine-1)``; the top of a class on a scale and a
#: rank in it, ``(superlative tall yusra-1 weaver)``, ``(ordinal teodor-1 2 tall locksmith)``; each other, ``(reciprocal $e)``
FOCUS = {"Only", "OnlyCount", "Also", "Even", "Cleft"}
SUPERLATIVES = {"Most": "superlative", "AmongMost": "among-superlative"}
#: frequency words that put a habit LOW on its scale: the notation writes them as a degree with a position, which is
#: not ours to give — except "never", whose position its own rulebook states (0.03)
SELDOM = {"seldom", "rarely"}
LOW_AS_NEVER = {"never", "hardly_ever"}                         # the rulebook's own examples of 0.03
#: a particle on an event (the particle template): OURS, ``(again $e)``
PARTICLES = {"Again", "Still", "Already"}
NEVER_AT = 0.03
#: an appearance that names no way of knowing (seems, appears) is the speaker's hedge: the strength of our own
#: hedge words "apparently" and "seemingly" on our dial
SEEMS = 0.9
#: where a STATE holds: the place said of the state's subject, beside the state ((and (happy x) (in x calderwick)))
SPATIAL = {"In", "On", "At", "Under", "Behind", "Near", "NextTo", "Inside", "Outside", "Above", "Below", "Beside", "InFrontOf",
           "Beneath", "Among", "Amid"}
#: the facts of a time, wherever they stand: written as the time value of what happens then
TIME_FACTS = {"Year", "Month", "Day", "Weekday", "Hour", "Minute", "Week", "Decade", "Century", "BeforeBy", "Member"}
#: relations between two things that keep their two places under another name
RELATIONS = {"LocatedIn": "in", "PartOf": "part-of", "MadeOf": "made-of", "Same": "equal"}
TENSES = {"Past", "Future", "Ongoing", "Prospective", "Habitual"}
#: what a verb implies of its complement (managed to, failed to, remained): the complement is a claim of its own
IMPLIED = {"Entails", "Precludes", "Continues"}
#: a stated relation between two clauses (the link template) → because / although, and which clause is the reason or
#: the concession: for "X because Y" the connective's own clause (sub), for "X, so Y" the first clause (main)
BECAUSE_SUB, BECAUSE_MAIN = {"Because", "Since", "As"}, {"So", "Therefore", "Thus", "Consequently", "AsAResult"}
ALTHOUGH_SUB, ALTHOUGH_MAIN = {"Although", "EvenThough", "Despite"}, {"But", "Yet", "However", "Nevertheless"}
LINKS = BECAUSE_SUB | BECAUSE_MAIN | ALTHOUGH_SUB | ALTHOUGH_MAIN
#: an action's aim (the purpose template; ``Purpose`` is what ``run`` calls a purpose record's own ``To``) → the purpose role
PURPOSES = {"SoThat", "InOrderTo", "InOrderThat", "SoAsTo", "Purpose"}
AIM_WRAPPERS = {"Can", "Would", "Might", "Past", "Future"}       # what is intended carries no modal and no tense
#: a cause the text gives as a thing, by a preposition → the reason role
REASONS = {"BecauseOf", "DueTo", "OnAccountOf", "OwingTo", "ThanksTo"}
#: a thing and the clause that is its content, with no preposition between them: a noun's that-clause (the postmodifier
#: template), the act a gerund clause names (the act template) — OURS, as a preposition over a thing and a clause is
CONTENT_OF = {"That", "Act"}
#: NO TAUGHT FORM: a norm or an ability over a clause, and a comparison, are written under a predicate of OURS — our
#: head in the notation's spelling — and every claim that uses one says so in its detail (``own_heads``)
WRAPPERS = {"Obligated", "Permitted", "Can", "Must", "Would"}
#: THAT NOTATION'S OWN WORDS (its rulebook; the module doc) and how many parts each takes there — ``None``: a connective
#: it refuses in any shape (it wants such a clause written out with implies, not, and, or). No word of ours stands
#: under one of these names: the notation would read its own form, or refuse the claim and every claim sent with it
RESERVED = {"not": 1, "possibly": 1, "before-reference": 1, "implies": 2, "exists": 2, "forall": 2, "says": 2, "believes": 2,
            "asks": 2, "requests": 2, "equal": 2, "under": 2, "in-context": 2, "before": 2, "probability": 2, "quantity": 2,
            "most": 3, "degree": 4, "habit": 5, "at-stake": 5, "truth-scope": 2, "manner-of-knowing": 2, "hypothesis": 2,
            "unless": None, "only-if": None, "iff": None, "xor": None, "nand": None, "nor": None}
CONNECTIVES = {"and", "or"}                                      # … its two connectives of two parts or more (our And, Or)
BINDERS = {"exists", "forall", "most"}                           # … whose first part is the list of what they bind
#: the heads of that notation's time values: what may stand as a part of ``before`` beside an event or a thing
TIME_FORMS = {"prior-to", "interval", "unresolved", "quantity", "morning-of", "afternoon-of", "evening-of", "night-of",
              "week-of", "month-of", "year-of"}
#: what a perception verb gives as evidence: the notation's manner of knowing, the way named by our head's word
PERCEPTION = {"Look", "Sound", "Smell", "Feel", "Taste"}
COMPARISONS = {"More", "MoreBy", "SameDegree", "TimesAs"}
#: the templates whose strength says HOW MUCH or how generally (a quantity word, a generic, a comparison between
#: kinds), never how firmly: in a claim that is no rule such a strength is not carried, and the claim says so
QUANTITY_DIALS = {"comparative", "class-statement", "class-property", "generic", "conditional", "conditional-property",
                  "frequency", "distribution", "superlative"}
#: the words of an approximate amount the notation writes as ``(about …)``
ABOUT = {"about", "around", "roughly", "approximately", "circa", "some", "or so", "or_so"}
#: the two ends of a span of time: (head → which end)
SPANS = {"Start": 0, "TimeAtLeast": 0, "End": 1, "TimeAtMost": 1}
#: quantifier words → the form of the rule (the module doc); a word in neither list has no form yet
UNIVERSAL = {"every", "each", "all", "any", None}            # any heron wades: every one of them
DENIED = {"no", "none"}
FIRST_PERSON = {"i", "me", "my", "mine", "myself"}
MONTHS = {m: k for k, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                      "september", "october", "november", "december"), 1)}
STATE_TEMPLATES = {"possession": ("has", "Holder", "Theme")}      # a state our catalog writes as an event → (head, first, second)


class Kept(Exception):
    """A record this module has no claim form for: reported under ``kept``, never dropped and never approximated."""


def word(sym: str) -> str:
    """A lemma or class symbol in the consumer's spelling: lower case, hyphens (give_up → give-up)."""
    return str(sym).replace("_", "-").lower()


def head_word(head: str) -> str:
    """One of our heads as a predicate of the consumer's: InFrontOf → in-front-of."""
    return re.sub(r"(?<!^)(?=[A-Z])", "-", head).lower()


def predicate(sym: str) -> str:
    """A kind, a property or an event class as a one-place predicate. A word that is one of the notation's ROLE names
    (patient, agent, time, place, result …) is refused there as a predicate of one thing, and one of its other words
    (``RESERVED``: a degree, a habit, equal, a hypothesis, nor) is read there as its own form, or refused: nothing is
    written for either."""
    w = word(sym)
    if w in TAUGHT_ROLES:
        raise Kept(f"'{w}' is a role name in the claim notation: a kind, a property or an event class of that name is refused there")
    if w in RESERVED or w in CONNECTIVES:
        raise Kept(f"'{w}' is one of the claim notation's own words: a kind, a property or an event class of that name is read there as its form, or refused")
    return w


#: the two attitude heads the notation itself names; every other attitude word — a verb or an adjective (know, aware,
#: sure) — heads its claim as the parse has it, a predicate of ours (marked ``attitude-word``)
ATTITUDES = {"believe": "believes", "say": "says"}


def firmness(strength: float) -> float:
    """Our strength, read as how firmly the text asserts the term (the module doc), on the consumer's scale."""
    return round(min(0.999, max(0.001, MIDDLE + (PLAIN - MIDDLE) * 2 * (strength - 0.5))), 3)


def _symbols(term):
    if isinstance(term, list):
        for x in term:
            yield from _symbols(x)
    elif isinstance(term, str) and not isinstance(term, Str):
        yield term


def _in_place(term, named: dict):
    """A term with each named symbol replaced by what stands for it (an event by its clause)."""
    if isinstance(term, list):
        return [_in_place(x, named) for x in term]
    return named[term] if isinstance(term, str) and not isinstance(term, Str) and term in named else term


def _state_read(atom: list, s, whole) -> list:
    """An atom that names a state after its first place, with what holds read in the state's place (in an atom
    already written as said OF another state, ``(OfState head s1 P1 …)``, after those four)."""
    k = 4 if atom[0] == "OfState" else 2
    return atom[:k] + [whole if not _is_clause(y) and _key(y) == _key(s) else y for y in atom[k:]]


def _holds_clause(term) -> bool:
    """A statement that holds a clause stated beside it: a particle said of a denial, ``(Still (Not …))`` (has not left
    yet, still has not left), or the speaker's judgment of a fact, ``(Evaluation P sadly)`` (sadly, the hut is not dry)."""
    if not isinstance(term, list) or not term:
        return False
    if term[0] == "Evaluation":
        return len(term) == 3 and isinstance(term[1], list) and isinstance(term[2], str)
    return len(term) == 2 and term[0] in PARTICLES and isinstance(term[1], list) and term[1][:1] == ["Not"]


def _denied_only(term, names: set) -> set:
    """The variables among ``names`` that a term mentions under a ``Not`` only: what a denied condition binds (the
    denied event, an indefinite that the denial alone mentions)."""
    inside, outside = set(), set()

    def walk(t, under: bool):
        if isinstance(t, list):
            for x in t:
                walk(x, under or t[:1] == ["Not"])
        elif isinstance(t, str) and t in names:
            (inside if under else outside).add(t)

    walk(term, False)
    return inside - outside


def _tenseless(rule):
    """A rule without the tenses on what its denied condition binds: the emitter writes a rule with a denied
    condition once more for a denial in the past and in the future ((Past $e) / (Future $e) among the denied parts),
    and all of them are this one rule."""
    closed = _denied_only(rule[1], {s for s in _symbols(rule[1]) if s.startswith("$")})

    def strip(t, under: bool):
        if not isinstance(t, list):
            return t
        under = under or t[:1] == ["Not"]
        parts = [strip(x, under) for x in t
                 if not (under and isinstance(x, list) and len(x) == 2 and x[0] in ("Past", "Future") and x[1] in closed)]
        return parts[1] if parts[:1] == ["And"] and len(parts) == 2 else parts

    return [rule[0], strip(rule[1], False), *rule[2:]]


def _is_skolem(term) -> bool:
    """A skolem function applied to a rule's variables: ``(sk_sleep $x)``."""
    return isinstance(term, list) and bool(term) and isinstance(term[0], str) and term[0].startswith("sk_")


def _is_clause(term) -> bool:
    """A proposition (a term under one of our heads), not a symbol and not a skolem term."""
    return isinstance(term, list) and bool(term) and isinstance(term[0], str) and term[0][:1].isupper() and term[0] != "Narrow"


def _of_ours(term) -> bool:
    """Does a claim's term still hold something of OUR notation — one of our heads (a CamelCase word at the head of
    an expression) or a symbol of the emitter's (``sk_…``)? A claim is written in the consumer's words throughout."""
    if isinstance(term, list):
        head = term[0] if term else None
        if isinstance(head, str) and not isinstance(head, Str) and head[:1].isupper():
            return True
        return any(_of_ours(x) for x in term)
    return isinstance(term, str) and not isinstance(term, Str) and term.startswith("sk_")


def refused_there(term, root: bool = True) -> str | None:
    """THE LAST LOOK AT A CLAIM: why that notation refuses a term by its own words alone, whatever the term says — a
    connective it takes in no shape; a form of its own with another number of parts; a binder with no list of what it
    binds; a role with nothing that fills it; its proposal wrapper inside a term; ``before`` over what is no event,
    thing or time; a degree with no position on its scale —, or None. Its admission refuses a WHOLE submission for
    one such term, so a claim that holds one is kept with this reason and the text's other claims go out. This
    follows that notation's rulebook for the words in ``RESERVED``; what a term SAYS (how a time is spelled, whether
    a key is held) is not looked at here."""
    if not isinstance(term, list) or not term:
        return None
    head, args = term[0], term[1:]
    if not isinstance(head, str) or isinstance(head, Str) or head.startswith("$"):
        return next((why for why in (refused_there(x, False) for x in term) if why), None)
    n = len(args)
    if head in RESERVED and RESERVED[head] is None:
        return f"'{head}' is a connective the claim notation refuses in any shape"
    if head == "hypothesis":
        if not (root and n == 2 and args[0] == PROPOSER and isinstance(args[1], list)):
            return "'hypothesis' is the claim notation's wrapper around a proposal of the parser's own: inside a term, or in another shape, it is refused there"
    elif head in CONNECTIVES:
        if n < 2:
            return f"'{head}' over fewer than two parts is refused in the claim notation"
    elif head in RESERVED and RESERVED[head] != n:
        return f"'{head}' with {n} part(s) is one of the claim notation's own forms in another shape"
    if head in BINDERS and args and not (isinstance(args[0], list) and args[0] and all(
            isinstance(v, str) and not isinstance(v, Str) and v.startswith("$") for v in args[0]) and len(set(args[0])) == len(args[0])):
        return f"'{head}' binds in the claim notation: with no list of what it binds it is refused there"
    if head in TAUGHT_ROLES and n == 1:
        return f"'{head}' is a role name in the claim notation: with nothing that fills it, it is refused there"
    if head == "before" and n == 2 and any(_number(x) or (isinstance(x, list) and (not x or x[0] not in TIME_FORMS)) for x in args):
        return "'before' orders events, things and times in the claim notation: over a clause or a number it is refused there"
    if head == "degree" and n == 4 and not (
            isinstance(args[2], list) and len(args[2]) == 3 and args[2][0] == "interval" and all(_number(x) for x in args[2][1:])
            and isinstance(args[3], list) and len(args[3]) == 2 and args[3][0] == "phrase" and isinstance(args[3][1], Str)):
        return "'degree' is the claim notation's own form (a position on a scale and the words that give it): another shape is refused there"
    return next((why for why in (refused_there(x, False) for x in (args[1:] if head in BINDERS else args)) if why), None)


def _occurs(text: str, stretch: str) -> int:
    """How many times a stretch is found in a text by a search that moves on one place at a time, as a search by
    bytes does: an occurrence may overlap the one before — "no no" is found twice in "no no no"."""
    n, at = 0, text.find(stretch)
    while at != -1:
        n, at = n + 1, text.find(stretch, at + 1)
    return n


def _number(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _key(term):
    if isinstance(term, tuple):
        return "raw:" + render(term[1])
    return render(term) if isinstance(term, list) else term


class _Clerk:
    def __init__(self, res: dict, em, *, speaker: str, utterance_time: str, text: str | None, addressee: str | None,
                 bindings: dict | None, improvise: bool = False):
        self.res, self.em, self.cat = res, em, em.cat
        self.improvise = improvise                    # a head with no form goes out under its own name (``own_form``)
        self.speaker, self.addressee, self.text = speaker, addressee, text
        self.bindings = dict(bindings or {})
        self.at = _dt.datetime.fromisoformat(utterance_time)
        if self.at.tzinfo is None:
            raise ValueError("utterance_time needs its UTC offset: 2026-12-02T09:00:00+08:00")
        self.now = self.at.isoformat(timespec="seconds")
        self.iid_of = {s: i for i, s in em.sym.items() if isinstance(s, str)}
        self.unknown = set(em.unknowns.values())             # what the program put in a slot the text left empty
        self.asked_inside = {s for i in em.embedded for s in [em.sym.get(i)] if isinstance(s, str)} \
            | {s for s, (i, _part) in em.asked_parts.items() if i in em.embedded}   # the asked words of an embedded question, and their units
        #: a narrowed class (rendered) -> the body over $y of the emitter's rule that defines its members, when it has one
        self.narrow_def = {render(n["term"]): n["body"] for n in (getattr(em, "narrow", None) or {}).values() if n.get("body") is not None}
        self.types = res["types"]
        self.resolved: dict[str, tuple] = {}          # a mention's symbol -> (its antecedent's symbol, the link's strength)
        self.time_of: dict[str, list] = {}            # an event or state symbol -> the time instances attached to it
        self.units: dict = {}                         # (bearer, dimension) -> the unit our link is sure of (ImpliedUnit)
        self.proposals, self.detail, self.kept, self.not_carried, self.folded = [], [], [], [], []
        self.twins: dict[str, list] = {}              # a state record with a time -> the flat records it covers
        self.weak: list = []                          # the coreference links below RESOLVED: the parser's own proposals
        self.built = ({}, [])                         # the events of the claim being built (``clause`` at the top level)
        self.plain = {(r["term"][1], r["term"][2]) for r in res["records"]      # (thing, class) stated plainly at the top
                      if r["term"][0] == "Member" and len(r["term"]) == 3 and all(isinstance(x, str) and not isinstance(x, Str) for x in r["term"][1:])}
        self.is_question = any((self.cat.get(r.get("t")) or {}).get("family") == "question" for r in em.insts)

    # ------------------------------------------------------------------ what a symbol is
    def inst(self, sym):
        """The instance that minted a symbol; for a skolem term ``(sk_have $x)``, the instance whose symbol it is made
        from (sk_have → sk_have_1, sk_pay_2 → sk_pay_2)."""
        if _is_skolem(sym):
            h = sym[0]
            sym = h if re.search(r"_\d+$", h) and h in self.iid_of else h + "_1"
        return self.em.by_id.get(self.iid_of.get(sym)) if isinstance(sym, str) else None

    def kind(self, sym) -> str:
        """event, state, named, definite, indefinite, mention, group, plural (a group the text gives no count for:
        ``bare``), time, asked, var, word or literal; a skolem term is what its instance is, and never rigid."""
        if isinstance(sym, tuple):
            return "raw"
        if not _is_skolem(sym):
            if not isinstance(sym, str) or isinstance(sym, Str):
                return "literal"
            if sym.startswith("$") and sym not in self.asked_inside:
                return "var"
            if sym.endswith("_unit") and sym[:-5] in self.iid_of and self.kind(sym[:-5]) == "asked":
                return "asked"                                    # the unit of an asked amount (how old: sk_how_old_1_unit)
        if isinstance(sym, str) and sym in self.unknown:
            return "unknown"                                      # what the text leaves out (a comparison's standard)
        r = self.inst(sym)
        if r is None:
            return "indefinite" if _is_skolem(sym) else "word"
        t = self.cat[r["t"]]
        m = t.get("mints") or {}
        if m.get("asked"):
            return "asked"
        if r["t"] == "named-entity":
            return "named"
        if r["t"] == "mention":
            return "mention"
        if r["t"] in ("group", "portion"):
            return "plural" if r["t"] == "group" and self.bare(r) else "group"
        if "TimeTerm" in str(m.get("id")) or r["t"] in ("time", "reference-time"):
            return "time"
        if m.get("id") == "Event":
            return "state" if m.get("on_demand") or r["t"] in STATE_TEMPLATES else "event"
        if r["t"] == "witness" and r.get("eventive"):
            return "event"                                        # a noun that names an event (the delay): bound as one
        if r["t"] == "witness" and r.get("quantity") and not self.em.is_rigid(r["id"]) and not _is_skolem(sym):
            return "amount"                                       # an amount of a kind (a lot of water): a quantity term
        return "definite" if self.em.is_rigid(r["id"]) and not _is_skolem(sym) else "indefinite"

    def bare(self, r: dict) -> bool:
        """A plural the text gives with no count, no quantity word and no article (lanterns, paper lanterns): nothing
        says how many and nothing points back. Bound like one thing of its kind (the module doc: how many)."""
        return not any(r.get(k) not in (None, "", [], False)
                       for k in ("count", "count_min", "count_max", "quantity", "hedge", "definite", "possessor", "former", "tags"))

    def target(self, sym):
        """What a mention stands for: its antecedent, through every link the parse is sure of."""
        seen = set()
        while isinstance(sym, str) and sym in self.resolved and self.resolved[sym][1] >= RESOLVED and sym not in seen:
            seen.add(sym)
            sym = self.resolved[sym][0]
        return sym

    def bound_here(self, sym) -> bool:
        """A symbol a claim binds with ``exists``: an event, a state on demand, an indefinite, a plural with no
        count, an asked referent."""
        return self.kind(sym) in ("event", "state", "indefinite", "plural", "asked")

    # ------------------------------------------------------------------ the words of an instance
    def span(self, r: dict | None):
        s = (r or {}).get("span")
        return s if isinstance(s, str) and s.strip() else None

    def phrase(self, r: dict) -> Str:
        """The words of a phrase nothing resolves, as they arrived; a capital that only starts a sentence is lowered."""
        s = self.span(r)
        if s is None:
            raise Kept(f"the {r['t']} {r['id']} has no span: its words cannot be kept")
        first = re.match(r"[A-Za-z]+", s)
        names = {str(i.get("name") or "").split()[0].lower() for i in self.em.insts if i.get("t") == "named-entity" and i.get("name")}
        at = self.text.find(s) if self.text else -1
        opens = at == 0 or (at > 0 and self.text[:at].rstrip()[-1:] in (".", "!", "?"))      # the phrase opens a sentence
        if opens and s[:1].isupper() and not s[:2].isupper() and r["t"] != "named-entity" \
                and not (first and (first.group(0).lower() in names or first.group(0) == "I")):
            s = s[:1].lower() + s[1:]                             # the capital only starts the sentence: no name's
        return Str(s)

    # ------------------------------------------------------------------ a symbol as the consumer's term
    def ident(self, sym: str) -> str:
        """The consumer's id for a named individual: its binding, else a new id from our symbol (sk_ilse_varga_1 →
        ilse-varga-1)."""
        if sym in self.bindings:
            return self.bindings[sym]
        return word(sym[3:] if sym.startswith("sk_") else sym)

    def ref(self, sym, env: dict):
        if isinstance(sym, list) and sym and sym[0] == "Narrow":     # a narrowed class in a thing's place: a kind variable
            return self.defined_kind(sym, env)
        sym = self.target(sym)
        k = self.kind(sym)
        if k == "unknown":                                        # no words of the text to keep, and no term of the consumer's
            raise Kept("a comparison with no stated standard has no form yet")
        if k == "raw":
            return sym[1]
        if k == "literal":
            return sym
        if k == "var":
            if sym not in env["bound"]:
                raise Kept(f"{sym} is used outside the rule that binds it")
            return sym
        if k in ("event", "state", "indefinite", "plural", "asked"):
            v = env["vars"].get(_key(sym))
            if v is None:
                raise Kept(f"{render(sym)} is used where nothing binds it")
            return v
        if isinstance(sym, str) and sym in self.bindings:          # (a skolem term is no key of the consumer's)
            return self.bindings[sym]
        r = self.inst(sym)
        if k == "word":
            return word(sym)
        if k == "named":
            return self.ident(sym)
        if k == "mention":
            w = str(r.get("word", "")).lower()
            if w in FIRST_PERSON:
                return self.speaker
            return ["unresolved", self.phrase(r) if self.span(r) else Str(w)]
        if k == "definite":
            owner = r.get("possessor")
            if E.is_ref(owner) and isinstance(r.get("class"), str) and not r.get("mods") and not r.get("props"):
                return [f"{word(r['class'])}-of", self.ref(self.em.sym[owner[1:]], env)]
            return ["unresolved", self.phrase(r)]
        if k == "amount":
            if r.get("mods") or r.get("props") or r.get("possessor") or not isinstance(r.get("class"), str):
                raise Kept(f"an amount of a described kind ({r['id']}) has no form yet")
            return ["quantity", self.quantity_word(r["quantity"]), word(r["class"])]
        if k == "group":
            if r["t"] == "portion":
                return self.portion(r, env)
            if r.get("definite") or E.is_ref(r.get("possessor")):   # the ferrets, Yusra's ferrets: in their own words
                return ["unresolved", self.phrase(r)]
            if r.get("tags"):
                raise Kept(f"a counted group with a tag ({r['id']}) has no form yet")
            lo, hi = r.get("count_min"), r.get("count_max")
            if r.get("former"):                               # two former potters: those who were potters and are not
                cls = self.group_class(r)
                def former(y, inner):
                    was = self.membership(y, cls, inner)
                    was = was[0] if len(was) == 1 else ["and", *was]
                    return [["truth-scope", was, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]], ["not", was]]
                kind = self.defined_kind(["Former", cls], env, cond_of=former)
            else:
                kind = self.kind_term(self.group_class(r), env)   # three paper lanterns: (quantity 3 $k)
            count = r.get("count")
            if isinstance(count, (int, float)) and not isinstance(count, bool):
                amount = ["quantity", count, kind]
            elif E.is_ref(count) and self.kind(self.em.sym.get(count[1:])) == "asked":
                amount = ["quantity", self.ref(self.em.sym[count[1:]], env), kind]   # how many quilts: the count asked
            elif r.get("quantity"):
                amount = ["quantity", self.quantity_word(r["quantity"]), kind]
            elif isinstance(lo, (int, float)) and isinstance(hi, (int, float)):
                amount = ["quantity", [self.ours("range", env), lo, hi], kind]
            elif isinstance(lo, (int, float)) and hi is None:
                amount = [self.ours("at-least", env), ["quantity", lo, kind]]
            elif isinstance(hi, (int, float)) and lo is None:
                amount = [self.ours("at-most", env), ["quantity", hi, kind]]
            else:                                             # (a plural with no count at all is bound: ``bare``)
                raise Kept(f"the count of a plural ({r['id']}) has no form yet: a hedge with no number")
            return self.hedged(amount, r.get("hedge"), env)
        if k == "time":
            return self.time_value(r)
        raise Kept(f"no term for {sym}")

    def hedged(self, amount, hedge, env):
        """An amount with the hedge word the instance records: about (the notation's own), else OURS, ``(nearly …)``."""
        hedge = str(hedge or "").strip().lower()
        if not hedge:
            return amount
        return ["about", amount] if hedge in ABOUT else [self.ours(word(hedge.replace(" ", "_")), env), amount]

    def group_class(self, r: dict):
        """A group's class with what its phrase says of its members, as the emitter's GroupOf states it: the class
        narrowed the most (three paper lanterns: (Narrow lantern (Mod paper)))."""
        found = [t[2] for t in (x["term"] for x in self.res["records"]) if t[0] == "GroupOf" and len(t) == 3
                 and t[1] == self.em.sym.get(r["id"]) and isinstance(t[2], list) and t[2][:1] == ["Narrow"]]
        def size(k):
            return len(k[2]) - 1 if isinstance(k[2], list) and k[2][:1] == ["And"] else 1
        return max(found, key=size) if found else r["class"]

    def quantity_word(self, q):
        """A count the text gives in words: one word as it is (several, many), more than one kept as words."""
        q = str(q).strip()
        return word(q) if re.fullmatch(r"[A-Za-z]+", q) else ["unresolved", Str(q)]

    def portion(self, r: dict, env: dict):
        """A part of a whole: a quantity OF the whole (twenty of the students, half of the loaf) — the whole a thing
        the text points to, or a kind it names by a word; a percentage is the share as the notation spells one,
        ``(quantity 41 percent)``, of that whole."""
        ref = r.get("whole")
        if E.is_ref(ref) and ref[1:] in self.em.sym:
            whole = self.ref(self.em.sym[ref[1:]], env)
        elif isinstance(ref, str) and ref.strip() and not E.is_ref(ref):
            whole = word(ref)                                     # a kind named by a word (41 % of population)
        else:
            raise Kept(f"a portion with no whole ({r['id']}) has no form")
        if isinstance(r.get("count"), (int, float)):
            return ["quantity", r["count"], whole]
        if r.get("quantity"):
            return ["quantity", self.quantity_word(r["quantity"]), whole]
        if isinstance(r.get("word"), str) and r["word"].lower() not in ("no", "none"):
            return ["quantity", word(r["word"]), whole]
        n, d = r.get("numerator"), r.get("denominator")
        if r.get("rest") is True:                                 # the rest of the loaf
            return ["quantity", "rest", whole]
        if all(isinstance(x, int) and not isinstance(x, bool) for x in (n, d)) and d not in (0, 100):
            return ["quantity", [self.ours("fraction", env), n, d], whole]   # a third: a fraction of ours
        if isinstance(r.get("numerator"), (int, float)) and not isinstance(r.get("numerator"), bool) and r.get("denominator") == 100 \
                and not r.get("rest"):
            return ["quantity", ["quantity", r["numerator"], "percent"], whole]      # a share: so many percent OF the whole
        raise Kept(f"a portion given as a fraction, as the rest or as none ({r['id']}) has no form yet")

    # ------------------------------------------------------------------ times
    def date(self, d: _dt.date) -> Str:
        return Str(d.isoformat())

    def time_value(self, r: dict):
        """A time instance as one of the consumer's time values: a date, a period, the utterance time, or its words."""
        deictic, off = r.get("deictic"), self.at.date()
        day = _dt.timedelta(days=1)
        if deictic == "now":
            return Str(self.now)
        if deictic in ("today", "yesterday", "tomorrow"):
            return self.date(off + {"today": 0, "yesterday": -1, "tomorrow": 1}[deictic] * day)
        if deictic == "tonight":
            return ["night-of", self.date(off)]
        if deictic in ("last_week", "this_week", "next_week"):
            monday = off - off.weekday() * day + {"last_week": -7, "this_week": 0, "next_week": 7}[deictic] * day
            return ["week-of", self.date(monday)]
        if deictic in ("last_month", "this_month", "next_month"):
            k = off.year * 12 + off.month - 1 + {"last_month": -1, "this_month": 0, "next_month": 1}[deictic]
            return ["month-of", Str(f"{k // 12:04d}-{k % 12 + 1:02d}")]
        if deictic in ("last_year", "this_year", "next_year"):
            return ["year-of", Str(str(off.year + {"last_year": -1, "this_year": 0, "next_year": 1}[deictic]))]
        if isinstance(r.get("offset"), int) and r.get("unit") == "day" and r.get("direction") in ("before", "after") \
                and r.get("anchor") in (None, "", "@now"):
            return self.date(off + (-1 if r["direction"] == "before" else 1) * r["offset"] * day)
        year, month, dayno = r.get("year"), r.get("month"), r.get("day")
        month = MONTHS.get(str(month).lower(), month) if month is not None else None
        rest = [k for k in ("weekday", "hour", "minute", "week", "decade", "century", "noun", "props", "relative", "offset")
                if r.get(k) not in (None, "", [], False)]
        if isinstance(year, int) and 1 <= year <= 9999 and not rest:    # a date there is a four-digit year: no BCE
            if isinstance(month, int) and isinstance(dayno, int):
                return Str(f"{year:04d}-{month:02d}-{dayno:02d}")
            if isinstance(month, int) and dayno is None:
                return ["month-of", Str(f"{year:04d}-{month:02d}")]
            if month is None and dayno is None:
                return ["year-of", Str(f"{year:04d}")]
        return ["unresolved", self.phrase(r)]

    def bounds(self, value):
        """A time value as the two bounds of a truth-scope: a date or a period gives its first and last moment."""
        off = self.at.strftime("%z")
        off = off[:3] + ":" + off[3:]
        if isinstance(value, Str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            return Str(f"{value}T00:00:00{off}"), Str(f"{value}T23:59:59{off}")
        if isinstance(value, list) and value[0] == "year-of":
            return Str(f"{value[1]}-01-01T00:00:00{off}"), Str(f"{value[1]}-12-31T23:59:59{off}")
        if isinstance(value, list) and value[0] == "month-of":
            year, month = (int(x) for x in str(value[1]).split("-"))
            last = (_dt.date(year + month // 12, month % 12 + 1, 1) - _dt.timedelta(days=1)).day
            return Str(f"{value[1]}-01T00:00:00{off}"), Str(f"{value[1]}-{last:02d}T23:59:59{off}")
        if isinstance(value, list) and value[0] == "week-of":
            sunday = _dt.date.fromisoformat(str(value[1])) + _dt.timedelta(days=6)
            return Str(f"{value[1]}T00:00:00{off}"), Str(f"{sunday.isoformat()}T23:59:59{off}")
        return None

    # ------------------------------------------------------------------ a clause: atoms at one level → one term
    def fresh(self, base: str, env: dict) -> str:
        name, k = f"${base}", 1
        while name in env["used"]:
            k += 1
            name = f"${base}{k}"
        env["used"].add(name)
        return name

    def bind(self, sym, env: dict, local: list):
        key = _key(sym)
        if key in env["vars"]:
            return
        k = self.kind(sym)
        base = "e" if k == "event" else "s" if k == "state" else "q" if k == "asked" else "a"
        env["vars"][key] = self.fresh(base, env)
        local.append(env["vars"][key])
        if k == "plural":                                         # nothing in the term says how many: the detail does
            note = f"a plural with no count ({(self.inst(sym) or {}).get('id')}) is bound as something of its kind: how many is not carried"
            if note not in env["notes"]:
                env["notes"].append(note)

    def clause(self, atoms: list, env: dict, top: bool = False):
        """The atoms of one level as one term: what is typed at this level is bound here; each event's atoms are
        gathered; tense and habit wrap the whole."""
        env = {**env, "vars": dict(env["vars"]), "top": top, "kinds": {}, "defs": []}
        flat = []
        for a in atoms:
            flat.extend(a[1:] if isinstance(a, list) and a and a[0] == "And" else [a])
        flat = [["Member", a[1], a[2]] if isinstance(a, list) and len(a) == 3 and a[0] == "GroupOf" and self.kind(a[1]) == "plural" else a
                for a in flat]                                    # a plural with no count: its kind, as an indefinite's
        flat = self.fold(flat)
        flat = self.focus_over_denials(flat)
        rules: list = []                                         # a rule held here and written once more for a denial in
        for a in list(flat):                                     # another tense (``_tenseless``): the claim states it once
            if isinstance(a, list) and len(a) == 3 and a[0] == "Implication":
                if _tenseless(a) in rules:
                    flat = [x for x in flat if x is not a]
                else:
                    rules.append(_tenseless(a))
        local: list = []
        for a in flat:                                           # what this level types, it binds
            if isinstance(a, list) and len(a) == 3 and a[0] == "Member" and self.bound_here(a[1]):
                self.bind(a[1], env, local)
            if isinstance(a, list) and len(a) == 2 and a[0] in ("Past", "Future") and isinstance(a[1], list) and len(a[1]) == 3 \
                    and a[1][0] == "Member" and self.kind(a[1][1]) in ("indefinite", "plural"):
                self.bind(a[1][1], env, local)                  # a former miller: typed only under a tense, it is here
            if isinstance(a, list) and len(a) == 3 and a[0] == "Holds" and self.bound_here(a[1]):
                self.bind(a[1], env, local)
        for a in flat:                                           # an asked word or an event typed nowhere: bound here too
            for s in ([a[1]] if isinstance(a, list) and len(a) > 1 and a[0] != "Question" else []):
                if self.kind(s) in ("asked", "event", "state") and _key(s) not in env["vars"]:
                    self.bind(s, env, local)
        for a in flat:                                           # an asked filler (who fed the stork: the agent)
            for s in (a[2:] if isinstance(a, list) else []):
                if self.kind(s) == "asked" and _key(s) not in env["vars"]:
                    self.bind(s, env, local)
            for s in (a[1:] if isinstance(a, list) else []):     # an asked owner (whose quilt): the asking binds it
                owner = self.asked_owner(s)
                if owner is not None and _key(owner) not in env["vars"]:
                    self.bind(owner, env, local)
        out, events, order = [], {}, []
        for a in flat:
            self.atom(a, env, out, events, order)
        local += list(env["kinds"].values())                     # the kind variables its atoms use (``defined_kind``)
        flags = set()
        for v in order:
            flags |= events[v]["flags"]
        body = []
        for v in order:                                          # each event's own conjuncts first …
            ev = events[v]
            body += ev["type"] + ev["roles"] + self.times(v, ev)
        body += [c for c in out if not isinstance(c, tuple)]     # … then what is said of the participants
        body += env["defs"]                                      # … and what defines its kind variables
        local.sort(key=lambda v: v not in events)
        if not body:
            raise Kept("nothing of this clause has a form")
        if top:
            self.built = (events, order)                         # for what the claim's verbs imply (``claim``)
        if "Habitual" in flags:
            return self.habit(body, local, events, order, env, flags)
        term = ["and", *body] if len(body) > 1 else body[0]
        if local:
            term = ["exists", list(local), term]
        if "Future" in flags or "Prospective" in flags:
            if len(order) != 1 or ("Past" in flags and "Future" in flags):
                raise Kept("a forecast beside another event has no form yet")
            term = ["will", term]
            if "Past" in flags:                                   # was about to: a forecast that held before now
                term = ["truth-scope", term, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]]
        return term

    def asked_owner(self, s):
        """The asked symbol a phrase holds — the owner of a definite (whose quilt), the count of a group (how many
        quilts) — else None."""
        if not (isinstance(s, str) and not isinstance(s, Str)) or self.kind(s) not in ("definite", "group"):
            return None
        r = self.inst(s) or {}
        ref = r.get("possessor") if self.kind(s) == "definite" else r.get("count")
        sym = self.em.sym.get(ref[1:]) if E.is_ref(ref) else None
        return sym if sym is not None and self.kind(sym) == "asked" else None

    def focus_over_denials(self, flat: list) -> list:
        """A focus word on an event that only a denial at this level states (not even Teodor laughed, only Lamine did
        not wait): one atom of ours over the denied clause, ``(FocusOver Even (Not …) teodor)``."""
        denied = {}
        for i, a in enumerate(flat):
            if isinstance(a, list) and len(a) == 2 and a[0] in ("Not", "Might") and _is_clause(a[1]):
                for s in self.typed(a[1], set()):
                    denied.setdefault(_key(s), i)
        here = {_key(a[1]) for a in flat if isinstance(a, list) and len(a) == 3 and a[0] in ("Member", "Holds")}
        out, taken = list(flat), set()
        for j, a in enumerate(flat):
            if isinstance(a, list) and len(a) == 3 and a[0] in FOCUS and not _is_clause(a[1]) and not _is_clause(a[2]) \
                    and _key(a[2]) in denied and _key(a[2]) not in here and denied[_key(a[2])] not in taken:
                i = denied[_key(a[2])]
                out[i], out[j] = ["FocusOver", a[0], flat[i], a[1]], None
                taken.add(i)
        return [a for a in out if a is not None]

    def intended(self, term):
        """An aim as the act alone: what is intended carries no modal and no tense of its own."""
        while isinstance(term, list) and len(term) == 2 and term[0] in AIM_WRAPPERS and _is_clause(term[1]):
            term = term[1]
        if isinstance(term, list) and term and term[0] == "And":
            return ["And"] + [x for x in term[1:] if not (isinstance(x, list) and len(x) == 2 and x[0] in ("Past", "Future", "Prospective")
                                                           and not _is_clause(x[1]))]
        return term

    def fold(self, flat: list) -> list:
        """The atoms of one level with three shapes of ours rewritten as ONE atom each, before anything is bound: a
        state our catalog writes as an event of its own — having: ``(Member s have) (Holder s x) (Theme s y)`` — as
        the relation the notation has for it, ``(Possession y x)``, under its tense; a state held by a symbol of
        its own, ``(Holds s P)`` with its tense and time, as ``(HoldsAt P flags times)`` — and an event's atom that
        NAMES that state, ``(Stimulus e s)``, with what holds in the state's place (``state_content``); and an attitude or a plain
        saying with nothing but its holder and its content, as ``(Attitude verb holder content)`` — written
        ``(believes x P)``, ``(says x P)``, ``(know x P)``; a felt state (a sensation) is the one-place predicate of who feels it. Having ONE thing no words name ("has a trowel") is a count there: the
        thing is written ``(quantity 1 trowel)``, its kind atom with it."""
        about: dict = {}
        for a in flat:
            if isinstance(a, list) and len(a) >= 2 and not _is_clause(a[1]):
                about.setdefault(_key(a[1]), []).append(a)
        mentions: dict = {}
        def count(x):
            if _is_skolem(x) or (isinstance(x, str) and not isinstance(x, Str)):
                mentions[_key(x)] = mentions.get(_key(x), 0) + 1
                return
            if isinstance(x, list):
                for y in x:
                    count(y)
        for a in flat:
            for x in (a[1:] if isinstance(a, list) else []):
                count(x)
        gone, new = set(), {}
        read: set = set()                                         # the states whose naming is written (once a state)
        here = {_key(a[1]) for a in flat                          # what this level binds by its kind (``clause``)
                if isinstance(a, list) and len(a) == 3 and a[0] == "Member" and self.bound_here(a[1])}
        for a in flat:
            if not (isinstance(a, list) and len(a) == 3):
                continue
            s = a[1]
            t = (self.inst(s) or {}).get("t")
            if a[0] == "Member" and self.kind(s) == "event" and t == "sensation" and isinstance(a[2], str):
                mine = about[_key(s)]
                heads = [x[0] for x in mine]
                if sorted(h for h in heads if h not in ("Past", "Future")) == ["Experiencer", "Member"] and mentions[_key(s)] == len(mine):
                    atom = ["Member", next(x[2] for x in mine if x[0] == "Experiencer"), a[2]]     # a felt state: (cold x)
                    for tense in ("Past", "Future"):
                        if tense in heads:
                            atom = [tense, atom]
                    gone.update(id(x) for x in mine)
                    new[id(a)] = atom
                continue
            if a[0] == "Member" and self.kind(s) == "event" and t in ("attitude", "communication") and isinstance(a[2], str):
                who = "Experiencer" if t == "attitude" else "Agent"
                mine = about[_key(s)]
                heads = [x[0] for x in mine]
                content = next((x[2] for x in mine if x[0] == "Theme"), None)
                if sorted(h for h in heads if h != "Past") == sorted(["Member", who, "Theme"]) and mentions[_key(s)] == len(mine) \
                        and _is_clause(content) and (t == "attitude" or a[2] == "say"):
                    atom = ["Attitude", a[2], next(x[2] for x in mine if x[0] == who), content]
                    if "Past" in heads and a[2] != "say":         # a saying keeps no tense: a report is past by its nature
                        atom = ["Past", atom]
                    gone.update(id(x) for x in mine)
                    new[id(a)] = atom
                elif t == "communication" and isinstance(content, list) and len(content) == 2 and content[0] == "Directive" \
                        and set(heads) <= {"Member", "Agent", "Recipient", "Theme", "Past"} and "Agent" in heads and mentions[_key(s)] == len(mine):
                    told = next((x[2] for x in mine if x[0] == "Recipient"), None)
                    if told is None or self.target(told) in {self.target(z) for z in _symbols(content[1])}:
                        gone.update(id(x) for x in mine)          # asked / told someone to: the requesting, the act theirs
                        new[id(a)] = ["Requested", next(x[2] for x in mine if x[0] == "Agent"), content[1]]
                elif t == "communication" and a[2] == "ask" and isinstance(content, list) \
                        and ((len(content) == 2 and content[0] == "Whether" and _is_clause(content[1]))
                             or (len(content) == 3 and content[0] == "Question")) and mentions[_key(s)] == len(mine) \
                        and sorted(h for h in heads if h != "Past") == ["Agent", "Member", "Theme"]:
                    gone.update(id(x) for x in mine)              # asked whether, or who, and no more is said of it: the asking
                    new[id(a)] = ["Asked", next(x[2] for x in mine if x[0] == "Agent"), content[1] if content[0] == "Whether" else content]
                continue
            if a[0] == "Member" and self.kind(s) == "state" and (self.inst(s) or {}).get("t") in STATE_TEMPLATES:
                head, first, second = STATE_TEMPLATES[self.inst(s)["t"]]
                mine = about[_key(s)]
                heads = [x[0] for x in mine]
                if sorted(h for h in heads if h not in ("Past", "Future")) != sorted(["Member", first, second]) or mentions[_key(s)] != len(mine):
                    continue                                      # something else hangs on the state: left as it is written
                owner = next(x[2] for x in mine if x[0] == first)
                thing = next(x[2] for x in mine if x[0] == second)
                r = self.inst(thing)
                if self.kind(thing) == "indefinite" and r and r["t"] == "witness" and isinstance(r.get("class"), str) \
                        and not any(r.get(k) not in (None, "", [], False) for k in ("props", "mods", "possessor", "quantity", "tags", "former")) \
                        and mentions.get(_key(thing)) == 2 and any(x[0] == "Member" and x[2] == r["class"] for x in about.get(_key(thing), [])):
                    gone.update(id(x) for x in about[_key(thing)])
                    thing = ("raw", ["quantity", 1, word(r["class"])])
                atom = ["Possession", thing, owner]
                for tense in ("Past", "Future"):
                    if tense in heads:
                        atom = [tense, atom]
                gone.update(id(x) for x in mine)
                new[id(a)] = atom
            elif a[0] == "Holds" and self.kind(s) == "state":
                mine = about[_key(s)]
                held, said, span = self.state_parts(s, mine, a[2])
                if _key(s) not in read:                           # once a state: whoever names it reads ALL that holds in it
                    read.add(_key(s))
                    whole = self.state_whole(s, mine)
                    named = [x for x in flat if self.names_state(x, s) and not any(x is m for m in mine)]   # the atoms that name the state
                    focused = [x for x in flat if isinstance(x, list) and len(x) == 3 and x[0] in FOCUS
                               and not _is_clause(x[1]) and not _is_clause(x[2]) and _key(x[2]) == _key(s)]
                    copied = named or focused or said             # what holds, written there too: it must bind nothing NEW
                    if mentions[_key(s)] != len(mine) + len(named) + len(focused) or (copied and not self.settled(whole, here)):
                        raise Kept(f"a state that something else refers to has no form yet ({render(s)})")
                    for x in named:                               # (an atom two states are named in is read for each)
                        new[id(x)] = _state_read(new.get(id(x), x), s, whole)
                    for x in focused:                             # only the ladder is crooked: the focus over what holds
                        new[id(x)] = ["FocusOver", x[0], whole, x[1]]
                    gone.update(id(x) for x in mine)
                    for x in said:                                # what our statements say of the state, said of what holds
                        new[id(x)] = ["OfState", x[0], s, whole, *new.get(id(x), x)[2:]]
                for x in flat:                                    # what holds, said again flat in the same clause: its twin
                    if x is not a and isinstance(x, list) and (render(x) == render(a[2]) or (
                            len(x) == 2 and x[0] in ("Past", "Future") and render(x[1]) == render(a[2]))):
                        gone.add(id(x))
                new[id(a)] = ["HoldsAt", held, sorted(x[0] for x in mine if x[0] in ("Past", "Future")), [x[2] for x in mine if x[0] == "Time"], span]
        return [new.get(id(a), a) for a in flat if id(a) in new or id(a) not in gone]

    def state_parts(self, s, mine: list, held):
        """A state, from the atoms said of its symbol (``mine``) and what one ``Holds`` atom of it says holds:
        (what holds — with where, said of its SUBJECT, and a noun predicate's own of-phrase —, the atoms said of the
        state that stay to be said of what holds, the span its dated start and end give: [start, end] bounds)."""
        r = self.inst(s) or {}
        noun = r.get("t") == "copular" and r.get("form") == "noun"
        subject = self.held_subject(held)
        placed, said, span = [], [], [None, None]
        for x in mine:
            if x[0] in ("Holds", "Past", "Future", "Time"):
                continue
            if len(x) == 3 and subject is not None and not _is_clause(x[2]) and (x[0] == "Location" or x[0] in SPATIAL or (x[0] == "Of" and noun)):
                placed.append(["LocatedIn" if x[0] == "Location" else x[0], subject, x[2]])
                continue
            if x[0] in SPANS and len(x) == 3 and self.kind(x[2]) == "time" and span[SPANS[x[0]]] is None:
                ends = self.bounds(self.time_value(self.inst(x[2])))
                if ends is not None:                              # until 1900: a bound of its truth-scope
                    span[SPANS[x[0]]] = ends[SPANS[x[0]]]
                    continue
            said.append(x)
        return (["And", held, *placed] if placed else held), said, (span if any(span) else None)

    def state_whole(self, s, mine: list):
        """ALL that holds in a state, for whoever names it: what its ``Holds`` atom says (``state_parts``: with where)
        — and when it holds more than one thing (a graded property: the property and its degree, one ``Holds`` per
        atom the text asserts), their conjunction."""
        parts: list = []
        for x in mine:
            if x[0] == "Holds":
                held = self.state_parts(s, mine, x[2])[0]
                for p in (held[1:] if isinstance(held, list) and held[:1] == ["And"] else [held]):
                    if not any(render(p) == render(q) for q in parts):
                        parts.append(p)
        return parts[0] if len(parts) == 1 else ["And", *parts]

    def held_subject(self, held):
        """Whom a state is about: the first argument of what holds, the first thing compared in a comparison."""
        if not (isinstance(held, list) and len(held) >= 3 and isinstance(held[0], str)):
            return None
        subject = held[2] if held[0] in COMPARISONS else held[1]
        return None if _is_clause(subject) else subject

    def closed(self, term) -> bool:
        """Does a term of ours name nothing a claim would have to BIND — no indefinite, no plural without a count, no
        event, no variable of a rule? Only such a term can stand in two claims and say the same in both."""
        return all(self.kind(self.target(x)) in CLOSED_KINDS for x in _symbols(term))

    def settled(self, term, here) -> bool:
        """``closed``, or whatever it names that a claim binds is bound at this level by its kind (``here``): written
        a second time inside this claim, the term binds nothing new."""
        return all(self.kind(self.target(x)) in CLOSED_KINDS or _key(self.target(x)) in here for x in _symbols(term))

    def coined(self, head) -> bool:
        """A head the reply coined (the improvise mode): none of the substrate's. ``own_form`` writes it, with a
        clause in any place."""
        return self.improvise and isinstance(head, str) and not isinstance(head, Str) and head[:1].isupper() \
            and head not in IM.known_heads()

    def names_state(self, x, s=None) -> bool:
        """``(Role e s)`` / ``(Preposition e s)``: an event's atom whose filler is a STATE (``s``, when given) in a
        place where a clause has a form — the state is written there as what holds. A head the reply coined has that
        form in every place: it names a state in any place after its first, whatever its first is. (Asked of a
        statement of ours as the emitter wrote it, never of an atom this module has rewritten.)"""
        if not (isinstance(x, list) and len(x) >= 3 and isinstance(x[0], str) and not _is_clause(x[1])):
            return False

        def state(y):
            return not _is_clause(y) and self.kind(y) == "state" and (s is None or _key(y) == _key(s))
        if self.coined(x[0]):
            return any(state(y) for y in x[2:])
        return len(x) == 3 and state(x[2]) and self.kind(x[1]) == "event" \
            and (x[0] in CLAUSE_ROLES or (x[0] in self.prepositions() and x[0] not in REASONS))

    def times(self, v: str, ev: dict) -> list:
        """An event's time roles: the times the text gives, and ``prior-to`` the utterance for a past event that no
        date fixes."""
        fixed = [t for t in ev["times"] if not (isinstance(t, list) and t[0] == "unresolved")]
        out = []
        if ev.get("span"):                                        # from … to …: an interval, an end the text leaves open unresolved
            fixed = fixed + [ev["span"]]
            out.append(["time", v, ["interval"] + [b if b is not None else ["unresolved"] for b in ev["span"]]])
        if "Past" in ev["flags"] and not fixed and "Prospective" not in ev["flags"]:
            out.append(["time", v, ["prior-to", Str(self.now)]])
        if "Ongoing" in ev["flags"] and "Past" not in ev["flags"] and "Future" not in ev["flags"] and not fixed:
            out.append(["time", v, Str(self.now)])                # happening as it is said
        out += [["time", v, t] for t in ev["times"]]
        if "Ongoing" in ev["flags"]:
            out.append(["ongoing", v])
        return out

    def habit(self, body, local, events, order, env, flags):
        if len(order) != 1:
            raise Kept("a habit of more than one event has no form yet")
        v = order[0]
        ev = events[v]
        if "Future" in flags:
            raise Kept("a future habit has no form yet")
        when = self.recurrence_times(ev.get("time_syms") or [], ev["times"])   # at noon, at night: part of the recurrence
        whose = next((c[2] for c in ev["roles"] if c[0] in ("agent", "experiencer", "holder", "bearer", "theme", "patient")), None)
        if whose is None or (isinstance(whose, str) and whose.startswith("$") and whose in local):
            raise Kept("a habit needs someone or something whose habit it is")
        act = [c for c in body if not (c[0] in ("time", "ongoing") and c[1] == v)]
        act = ["and", *act] if len(act) > 1 else act[0]
        recurrence = list(ev.get("recurrence") or ["usually"]) + when
        habit = ["habit", whose, ["exists", list(local), act], recurrence, "none", ["interval", "unspecified"]]
        if "Past" in flags:
            return ["truth-scope", habit, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]]
        return habit

    def recurrence_times(self, syms: list, values: list) -> list:
        """The times of a habit's act, as its recurrence says them: a clock time ``(at "12:00")``, a time in words
        ``(at (unresolved "at night"))``; a dated one, which no habit has, is kept."""
        clock = self.clock(syms)
        if clock is not None:
            return [["at", Str(clock)]]
        if any(not (isinstance(v, list) and v[:1] == ["unresolved"]) for v in values):
            raise Kept("a habit at a dated time has no form: a habit is no dated event")
        return [["at", v] for v in values]

    def clock(self, syms: list):
        """One time that is a clock time and nothing else (at noon: hour 12) as the notation writes it, "12:00"; else None."""
        if len(syms) != 1:
            return None
        r = self.inst(syms[0]) or {}
        rest = [k for k in ("year", "month", "day", "weekday", "week", "decade", "century", "noun", "props", "relative",
                            "offset", "deictic") if r.get(k) not in (None, "", [], False)]
        hour, minute = r.get("hour"), r.get("minute") or 0
        if rest or not (isinstance(hour, int) and 0 <= hour <= 23 and isinstance(minute, int) and 0 <= minute <= 59):
            return None
        return f"{hour:02d}:{minute:02d}"

    def event(self, sym, env, out, events, order):
        v = self.ref(sym, env)
        if not (isinstance(v, str) and v.startswith("$")):
            raise Kept(f"an event or a state the text names by a phrase ({render(sym)}) has no form yet")
        if v not in events:
            events[v] = {"type": [], "roles": [], "times": [], "flags": set()}
            order.append(v)
            out.append(("event", v))
        return v, events[v]

    def amount(self, h, bearer, dim, n, unit, *, env):
        """A measure's amount: ``(quantity n unit)``, a bound of ours on it (at least, at most), ``about`` when the
        measure instance records that word."""
        if self.kind(n) == "asked":                               # how old, how long: the amount asked, its unit too
            amount = ["quantity", self.ref(n, env), self.ref(unit, env)]
        elif isinstance(n, (int, float)) and not isinstance(n, bool) and unit == "unspecified":
            sure = self.units.get((_key(bearer), dim))            # a unit our link supplies, when the parse is sure of it
            amount = ["quantity", n, word(sure)] if sure else n
        elif isinstance(n, (int, float)) and not isinstance(n, bool) and isinstance(unit, str) and not isinstance(unit, Str):
            amount = ["quantity", n, word(unit)]
        else:
            raise Kept(f"no form yet for a measure of {n} {unit}")
        if h != "Measure":                                        # at least / at most: a bound of ours on the amount
            amount = [self.ours("at-least" if h == "MeasureAtLeast" else "at-most", env), amount]
        said = [r for r in self.em.insts if r.get("t") == "measure" and r.get("dimension") == dim and r.get("magnitude") == n
                and r.get("unit") == unit and any(E.is_ref(r.get(k)) and self.em.sym.get(r[k][1:]) == bearer for k in ("bearer", "event"))]
        return self.hedged(amount, said[0].get("hedge") if len(said) == 1 else None, env)

    def kinds(self, x, k, env, head: bool = True) -> list:
        """``(Member x k)`` for a thing: its kind as a one-place predicate; a class narrowed by adjectives is the
        noun and each adjective, and every other restriction says what it says of x (``narrowed_by``)."""
        if isinstance(k, list) and k and k[0] == "Narrow":
            parts = k[2][1:] if isinstance(k[2], list) and k[2][0] == "And" else [k[2]]
            if not isinstance(k[1], str) or isinstance(k[1], Str):
                raise Kept(f"no form yet for the class {render(k)}")
            out = [[predicate(k[1]), x]] if head else []
            for p in parts:
                if isinstance(p, list) and len(p) == 2 and p[0] == "Mod" and isinstance(p[1], str) and not isinstance(p[1], Str) \
                        and self.kind(p[1]) == "word":
                    self.ours("noun-compound", env)               # a noun before the noun: the compound, as the words arrived
                    out.append([f"{word(p[1])}-{word(k[1])}", x])
                else:
                    out += [c for c in self.narrowed_by(x, p, env) if c not in out]
            return out
        if self.kind(k) == "asked":                               # what is it: the thing's kind is what is asked
            return [[self.ref(k, env), x]]
        if not isinstance(k, str) or isinstance(k, Str):
            raise Kept(f"no form yet for the class {render(k)}")
        return [[predicate(k), x]]

    def narrowed_by(self, x, part, env) -> list:
        """What ONE restriction of a narrowed class says of a member ``x`` (the module doc: a narrowed class)."""
        if not (isinstance(part, list) and part and isinstance(part[0], str)):
            raise Kept(f"no form yet for a restriction {render(part)}")
        h = part[0]
        if h == "Member" and len(part) == 2 and isinstance(part[1], str) and not isinstance(part[1], Str):
            return [[predicate(part[1]), x]]                      # an adjective; a copular relative clause's property
        if h in ("Mod", "Within") and len(part) == 2:             # a name or a date before the noun; a period
            v = part[1]
            value = self.period_value(v, env) if isinstance(v, list) else self.ref(v, env)
            return [[self.ours(head_word(h), env), x, value]]
        if h == "Possession" and len(part) == 2:                  # an owner: having, as everywhere
            return [["has", self.ref(part[1], env), x]]
        if h == "Relation" and len(part) == 3 and isinstance(part[1], str):
            s = self.fresh("s", env)                              # a relational noun's relatum: the state x bears
            return [["exists", [s], ["and", [predicate(part[1]), s], [self.role_name("Bearer", env), s, x],
                                      ["theme", s, self.ref(part[2], env)]]]]
        if h == "Event" and len(part) >= 3 and isinstance(part[1], str) and isinstance(part[2], str):
            e = self.fresh("e", env)                              # a relative clause: its verb, x's role, the others
            bound, conj = [e], [[predicate(part[1]), e], [self.role_name(part[2], env), e, x]]
            for pair in part[3:]:
                if not (isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], str)):
                    raise Kept(f"no form yet for a relative clause {render(part)}")
                filler = pair[1]
                if isinstance(filler, list) and len(filler) == 2 and filler[0] == "Some":
                    z = self.fresh("a", env)                      # an indefinite: something of its kind
                    bound.append(z)
                    conj.append([self.role_name(pair[0], env), e, z])
                    conj += self.membership(z, filler[1], env)
                else:
                    conj.append([self.role_name(pair[0], env), e, self.ref(filler, env)])
            return [["exists", bound, ["and", *conj]]]
        if len(part) == 2 and not _is_clause(part[1]):           # a relation x bears to another: in, part of, by …
            return [[RELATIONS.get(h) or head_word(h), x, self.ref(part[1], env)]]
        raise Kept(f"no form yet for a restriction {render(part)}")

    def role_name(self, h: str, env: dict) -> str:
        """One of our role heads as the notation's role (``ROLES``), else ours under its own name, listed."""
        name = ROLES.get(h) or head_word(h)
        if name not in TAUGHT_ROLES and name not in env["own_roles"]:
            env["own_roles"].append(name)
        return name

    def period_value(self, desc, env):
        """A period as a class names it — ``(Year 1923)`` is the notation's ``(year-of "1923")``; a century or a
        decade has no time value there: OURS, ``(century 17)``."""
        if isinstance(desc, list) and len(desc) == 2 and desc[0] == "Year" and isinstance(desc[1], int) and not isinstance(desc[1], bool):
            return ["year-of", Str(f"{desc[1]:04d}")]
        if isinstance(desc, list) and len(desc) == 2 and isinstance(desc[0], str) and isinstance(desc[1], (int, str)):
            return [self.ours(head_word(desc[0]), env), desc[1] if isinstance(desc[1], int) else word(desc[1])]
        raise Kept(f"no form yet for the period {render(desc)}")

    def membership(self, x, k, env) -> list:
        """What it is for ``x`` to be of the class ``k``: its predicate; for a narrowed class the emitter's own
        definition of its members when it has one (``definition``), else what each restriction says (``kinds``)."""
        if isinstance(k, list) and k and k[0] == "Narrow":
            body = self.narrow_def.get(render(k))
            return [self.definition(x, body, env)] if body is not None else self.kinds(x, k, env)
        if isinstance(k, str) and not isinstance(k, Str) and self.kind(k) == "word":
            return [[predicate(k), x]]
        raise Kept(f"no form yet for the class {render(k)}")

    def definition(self, x, body, env):
        """The emitter's definition of a narrowed class's members (atoms over ``$y``) said of ``x``: its own
        variables renamed fresh and bound here, the atoms written as a clause."""
        names = sorted({s for s in _symbols(body) if s.startswith("$") and s != "$y"})
        fresh = {v: self.fresh(v[1:2] if v[1:2] in ("e", "s") else "a", env) for v in names}
        def put(t):
            if isinstance(t, list):
                return [put(u) for u in t]
            if isinstance(t, str) and not isinstance(t, Str):
                return x if t == "$y" else fresh.get(t, t)
            return t
        atoms = put(body)
        inner = self.clause([atoms], {**env, "bound": set(env["bound"]) | set(fresh.values()) | ({x} if str(x).startswith("$") else set()),
                                      "event_vars": set(env["event_vars"]) | set(fresh.values())})
        if isinstance(inner, list) and inner and inner[0] == "and":   # what each variable is, before what relates them
            inner = ["and", *sorted(inner[1:], key=lambda c: not (isinstance(c, list) and len(c) == 2))]
        return ["exists", [fresh[v] for v in names], inner] if names else inner

    def kind_term(self, k, env):
        """A class in a KIND's place (a superlative's, an ordinal's): its word, or the kind variable a narrowed class is."""
        if isinstance(k, str) and not isinstance(k, Str) and self.kind(k) == "word":
            return word(k)
        if isinstance(k, list) and k and k[0] == "Narrow":
            return self.defined_kind(k, env)
        raise Kept(f"no form yet for the class {render(k)}")

    def defined_kind(self, k, env, cond_of=None):
        """A narrowed class where a kind stands: a variable the clause binds, defined by its members both ways —
        what membership is, ``cond_of(y, env)`` when given (a former group's kind), else ``membership``."""
        if "kinds" not in env:
            raise Kept(f"a narrowed class in a kind's place outside a clause has no form yet: {render(k)}")
        key = render(k)
        if key in env["kinds"]:
            return env["kinds"][key]
        kv, y = self.fresh("k", env), self.fresh("y", env)
        inner = {**env, "bound": set(env["bound"]) | {y}}
        cond = cond_of(y, inner) if cond_of is not None else self.membership(y, k, inner)
        cond = cond[0] if len(cond) == 1 else ["and", *cond]
        env["kinds"][key] = kv
        env["defs"] += [["forall", [y], ["implies", [kv, y], cond]], ["forall", [y], ["implies", cond, [kv, y]]]]
        note = "a narrowed class in a kind's place is a kind variable the claim binds and defines by its members"
        if note not in env["notes"]:
            env["notes"].append(note)
        return kv

    def atom(self, a, env, out, events, order):
        """One of our atoms as conjuncts of the clause being built (``out``), an event's atoms into its entry."""
        if not (isinstance(a, list) and a and isinstance(a[0], str)):
            raise Kept(f"no form for {render(a)}")
        h = a[0]
        if h in TIME_FACTS and len(a) >= 2 and self.kind(a[1]) == "time":
            return                                                # a fact of a time: written as the time's value
        if h == "Recurrence":                                     # how often (``frequency``): the habit's recurrence
            _, ev = self.event(a[1], env, out, events, order)
            ev["flags"].add("Habitual")
            ev["recurrence"] = list(a[2])
            return
        if h == "OfState":                                        # what our statements say of a state, said of what holds
            head, s, held, args = a[1], a[2], a[3], a[4:]
            what = self.clause([held], env)
            if head in ("Measure", "MeasureAtLeast", "MeasureAtMost") and len(args) == 3 and isinstance(args[0], str):
                self.ours("equal-to-an-amount", env)
                out.append(["equal", [predicate(args[0]), what], self.amount(head, s, *args, env=env)])
            elif head == "Duration" and len(args) == 1 and isinstance(args[0], Str):   # idle for a long time: the amount's
                self.ours("equal-to-an-amount", env)                                  # place, the phrase in its own words
                out.append(["equal", [predicate("duration"), what], ["unresolved", args[0]]])
            else:                                                 # (a clause among them: another state, read as what holds)
                out.append([self.ours(head_word(head), env), what,
                            *[self.clause([x], env) if _is_clause(x) else self.ref(x, env) for x in args]])
            return
        if h == "DirectionFrom" and len(a) == 4 and isinstance(a[3], str) and not _is_clause(a[1]) and not _is_clause(a[2]):
            name = self.ours("direction-from", env)              # west of the river: a direction from a place
            if self.kind(a[1]) in ("event", "state") or (self.kind(a[1]) == "var" and a[1] in env["event_vars"]):
                v, ev = self.event(a[1], env, out, events, order)
                ev["roles"].append([name, v, self.ref(a[2], env), word(a[3])])
            else:
                out.append([name, self.ref(a[1], env), self.ref(a[2], env), word(a[3])])
            return
        if h == "FocusOver":                                      # a focus word over a denied clause (``focus_over_denials``)
            out.append([self.ours(head_word(a[1]), env), self.clause([a[2]], env), self.ref(a[3], env)])
            return
        if h in ("Implication", "Inheritance") and len(a) == 3:  # a rule held inside another clause
            inner = {**env, "bound": set(env["bound"]), "event_vars": set(env["event_vars"])}
            r = self.frequency_of(a)
            if r is None:
                out.append(self.rule_term(a, None, 1.0, inner))
            elif env.get("denied"):
                raise Kept("a habit denied sits low on its scale: the notation writes a position for it, which is not ours to give")
            else:
                out.append(self.frequency_term(r, a, inner))
            return
        if h == "Might" and len(a) == 2 and _is_clause(a[1]):   # might inside a clause: a possibility that is content
            out.append(["possibly", self.clause([a[1]], env)])
            return
        if h == "Whether" and len(a) == 2 and _is_clause(a[1]):   # what a yes / no question asks about: content, ours
            out.append([self.ours("whether", env), self.clause([a[1]], env)])
            return
        if h == "Question" and len(a) == 3:                      # what a wh-question asks: content, ours, its asked word bound here
            local, body, inner = self.asked_words(a, env)
            out.append([self.ours("question", env), local, self.clause([body], inner)])
            return
        if h in FOCUS and len(a) == 3 and self.kind(a[2]) == "event" and not _is_clause(a[1]):
            v, ev = self.event(a[2], env, out, events, order)
            ev["roles"].append([self.ours(head_word(h), env), v, self.ref(a[1], env)])
            return
        if _holds_clause(a):                                     # still not, not yet; sadly: said of the clause it holds
            out.append([self.ours(head_word(h), env), self.clause([a[1]], env), *a[2:]])
            return
        if h in PARTICLES and len(a) == 2 and self.kind(a[1]) == "event":
            v, ev = self.event(a[1], env, out, events, order)    # again, already: ours, on the event
            ev["roles"].append([self.ours(head_word(h), env), v])
            return
        if h == "Times" and len(a) == 3 and isinstance(a[2], (int, float)) and self.kind(a[1]) == "event":
            v, ev = self.event(a[1], env, out, events, order)    # knocked twice: how many such events, as the notation counts
            verb = (self.inst(a[1]) or {}).get("verb")
            if not isinstance(verb, str) or E.is_ref(verb):
                raise Kept("how many times an event happened, with no verb to count it by, has no form yet")
            ev["roles"].append(["quantity", v, ["quantity", a[2], word(verb)]])
            return
        if h == "TimesPhrase" and len(a) == 3 and isinstance(a[2], Str) and self.kind(a[1]) == "event":
            v, ev = self.event(a[1], env, out, events, order)    # knocked many times: a vague count, as the notation writes one
            verb = (self.inst(a[1]) or {}).get("verb")
            if not isinstance(verb, str) or E.is_ref(verb):
                raise Kept("how many times an event happened, with no verb to count it by, has no form yet")
            ev["roles"].append(["quantity", v, ["quantity", self.quantity_word(str(a[2])), word(verb)]])
            return
        if h == "Duration" and len(a) == 3 and isinstance(a[2], Str) and self.kind(a[1]) in ("event", "state"):
            v, ev = self.event(a[1], env, out, events, order)    # worked all day: how long, the phrase in its own words
            ev["roles"].append(["quantity", v, ["unresolved", a[2]]])
            return
        if h == "BeforeByPhrase" and len(a) == 4 and isinstance(a[3], Str) and not _is_clause(a[1]) and not _is_clause(a[2]):
            name, far = "before-by", ["unresolved", a[3]]         # long before: ours beside the ordering, the distance in its words
            if self.kind(a[1]) in ("event", "state") or (self.kind(a[1]) == "var" and a[1] in env["event_vars"]):
                v, ev = self.event(a[1], env, out, events, order)
                if name not in env["own_roles"]:
                    env["own_roles"].append(name)
                ev["roles"].append([name, v, self.ref(a[2], env), far])
            else:
                out.append([self.ours(name, env), self.ref(a[1], env), self.ref(a[2], env), far])
            return
        if h == "Tag" and len(a) == 3 and isinstance(a[2], str) and not _is_clause(a[1]):
            out.append([self.ours("tag", env), self.ref(a[1], env), Str(str(a[2]))])   # a code or a title, in its words
            return
        if h == "ClassProperty" and len(a) == 3 and isinstance(a[2], str) and not isinstance(a[2], Str):
            out.append([predicate(a[2]), self.kind_term(a[1], env)])   # what holds of a kind, said of the kind
            return
        if h == "ConditionalProperty" and len(a) == 4 and isinstance(a[2], str) and not isinstance(a[2], Str):
            out.append([predicate(a[2]), self.kind_term(a[1], env), self.ref(a[3], env)])   # (rare crane winter)
            return
        if h == "Reciprocal" and len(a) == 2 and self.kind(a[1]) == "event":
            v, ev = self.event(a[1], env, out, events, order)
            ev["roles"].append([self.ours("reciprocal", env), v])
            return
        if h in SUPERLATIVES and len(a) == 4 and isinstance(a[1], str) and not isinstance(a[1], Str):
            out.append([self.ours(SUPERLATIVES[h], env), predicate(a[1]), self.ref(a[2], env), self.kind_term(a[3], env)])
            return
        if h == "Ordinal" and len(a) in (4, 5) and ((isinstance(a[2], int) and not isinstance(a[2], bool)) or a[2] == "last"):
            out.append([self.ours("ordinal", env), self.ref(a[1], env), a[2], *[self.kind_term(c, env) for c in a[3:]]])
            return
        if h == "Requested":
            out.append(["requests", self.ref(a[1], env), self.clause([a[2]], env)])
            return
        if h == "Asked":
            local, body, inner = self.asked_words(a[2], env)
            term = self.clause([body], inner)
            if local:                                            # the asked words beside what the clause binds, as a question
                term = ["exists", term[1] + local, term[2]] if isinstance(term, list) and term[:1] == ["exists"] \
                    else ["exists", local, term]                 # of the text's own writes them
            out.append(["asks", self.ref(a[1], env), term])
            return
        if h == "Between" and len(a) == 4 and not any(_is_clause(x) for x in a[1:]):
            name = self.ours("between", env)
            if self.kind(a[1]) in ("event", "state"):
                v, ev = self.event(a[1], env, out, events, order)
                ev["roles"].append([name, v, self.ref(a[2], env), self.ref(a[3], env)])
            else:
                out.append([name, self.ref(a[1], env), self.ref(a[2], env), self.ref(a[3], env)])
            return
        if h == "Member" and len(a) == 3:
            x, k = a[1], a[2]
            if self.kind(x) in ("event", "state"):
                v, ev = self.event(x, env, out, events, order)
                if self.kind(k) == "asked":                       # what did she do, what is she to him: the kind is asked
                    ev["type"].append([self.ref(k, env), v])
                    return
                if isinstance(k, list) and k and k[0] == "Narrow":   # a narrowed class: the noun and what narrows it, as a thing's
                    twin = isinstance(x, str) and isinstance(k[1], str) and (x, k[1]) in self.plain and bool(env.get("top"))
                    for c in self.kinds(v, k, env, head=not twin):
                        if c not in ev["type"]:
                            ev["type"].append(c)
                    return
                if not isinstance(k, str) or isinstance(k, Str):
                    raise Kept(f"no form yet for the event class {render(k)}")
                ev["type"].append([predicate(k), v])
                return
            twin = isinstance(k, list) and k and k[0] == "Narrow" and isinstance(x, str) and (x, k[1]) in self.plain and bool(env.get("top"))
            for c in self.kinds(self.ref(x, env), k, env, head=not twin):     # beside its plain twin: only what it adds
                if c not in out:
                    out.append(c)
            return
        if h in TENSES and len(a) == 2 and not _is_clause(a[1]):
            _, ev = self.event(a[1], env, out, events, order)
            ev["flags"].add(h)
            return
        if h in IMPLIED and len(a) == 2 and not _is_clause(a[1]):
            if not env.get("top"):                                # under a scope or inside a report nothing is implied:
                note = f"what a verb implies ({h}) inside another clause is not asserted: the verb's event says it"
                if note not in env["notes"]:                      # the verb's event with its content stands for it
                    env["notes"].append(note)
                return
            _, ev = self.event(a[1], env, out, events, order)
            ev["flags"].add(h)
            return
        if h in PURPOSES and len(a) == 3 and _is_clause(a[2]):
            v, ev = self.event(a[1], env, out, events, order)
            ev["roles"].append(["purpose", v, self.clause([self.intended(a[2])], env)])
            return
        if h in REASONS and len(a) == 3 and not _is_clause(a[2]) and self.kind(a[1]) in ("event", "state"):
            v, ev = self.event(a[1], env, out, events, order)
            ev["roles"].append(["reason", v, self.ref(a[2], env)])
            return
        if h in SPANS and len(a) == 3 and self.kind(a[2]) == "time":
            v, ev = self.event(a[1], env, out, events, order)
            value = self.ref(a[2], env)
            ends = self.bounds(value)
            if ends is None:                                      # until dawn: the notation's relation, the time in words
                ev["roles"].append([self.role_name("Until" if SPANS[h] else "After", env), v, value])
                return
            ev.setdefault("span", [None, None])[SPANS[h]] = ends[SPANS[h]]
            return
        if h in ("MeasureBy", "MeasureFrom", "MeasureTo") and len(a) == 5 and isinstance(a[2], str) and self.kind(a[1]) in ("event", "state"):
            v, ev = self.event(a[1], env, out, events, order)    # a change by, from, to an amount: ours, on the event
            ev["roles"].append([self.role_name(h, env), v, word(a[2]), self.amount("Measure", *a[1:], env=env)])
            return
        if h in ("Measure", "MeasureAtLeast", "MeasureAtMost") and len(a) == 5 and isinstance(a[2], str) \
                and (isinstance(a[3], (int, float)) or self.kind(a[3]) == "asked") and isinstance(a[4], str) and not isinstance(a[4], Str):
            amount = self.amount(h, *a[1:], env=env)
            if self.kind(a[1]) in ("event", "state"):             # an amount of the event itself: its quantity role
                v, ev = self.event(a[1], env, out, events, order)
                ev["roles"].append(["quantity", v, amount])
            else:                                                 # of a thing: the dimension applied to it, equal to the amount
                self.ours("equal-to-an-amount", env)
                out.append(["equal", [predicate(a[2]), self.ref(a[1], env)], amount])
            return
        if h == "Every" and len(a) == 4 and isinstance(a[2], (int, float)) and isinstance(a[3], str):
            _, ev = self.event(a[1], env, out, events, order)
            ev["flags"].add("Habitual")
            ev["recurrence"] = ["every", word(a[3])] if a[2] == 1 else ["every", ["quantity", a[2], word(a[3])]]
            return
        if h in WRAPPERS and len(a) == 2 and _is_clause(a[1]):
            name = "should" if h == "Obligated" and self.weak_norm(a) else head_word(h)
            out.append([self.ours(name, env), self.clause([a[1]], env)])
            return
        if h == "Counterfactual" and len(a) == 3 and _is_clause(a[1]) and _is_clause(a[2]):
            out.append([self.ours("counterfactual", env), self.clause([a[1]], env), self.clause([a[2]], env)])
            return
        if h in PERCEPTION and len(a) == 2 and _is_clause(a[1]):   # looks pale: perceived, the manner of knowing
            out.append(["manner-of-knowing", self.clause([a[1]], env), head_word(h)])
            return
        if h in COMPARISONS and len(a) >= 4 and isinstance(a[1], str) and not any(_is_clause(x) for x in a[2:4]):
            term = [self.ours(head_word(h), env), predicate(a[1]), self.ref(a[2], env), self.ref(a[3], env)]
            if h == "MoreBy" and len(a) == 6 and isinstance(a[4], (int, float)) and isinstance(a[5], str) and a[5] != "unspecified":
                term.append(["quantity", a[4], word(a[5])])
            elif h == "TimesAs" and len(a) == 5 and isinstance(a[4], (int, float)):
                term.append(a[4])
            elif len(a) != 4:
                raise Kept(f"no form yet for {render(a)}")
            out.append(term)
            return
        if h == "Degree" and len(a) == 4 and isinstance(a[2], str) and isinstance(a[3], list) and len(a[3]) == 2 \
                and a[3][0] == "forClass":                        # short for a glazier: the degree for a class, ours
            out.append([self.ours("for-class", env), [predicate(a[2]), self.ref(a[1], env)], self.kind_term(a[3][1], env)])
            return
        if h == "Degree" and len(a) == 4 and all(isinstance(x, str) and not isinstance(x, Str) for x in a[2:]):
            out.append([word(a[3]), [predicate(a[2]), self.ref(a[1], env)]])     # how much a state holds: (very (tall x))
            return
        if h == "Time" and len(a) == 3:
            _, ev = self.event(a[1], env, out, events, order)
            if self.kind(a[2]) == "asked":                        # when …?: the time is what is asked
                ev["times"].append(self.ref(a[2], env))
                return
            if self.kind(a[2]) == "var" and a[2] in env["bound"]:   # on Sundays, in a rule over them: the occasion itself
                if a[2] not in ev["times"]:
                    ev["times"].append(a[2])
                return
            if self.kind(a[2]) != "time":
                raise Kept(f"a time that is no time instance has no form yet: {render(a)}")
            value = self.ref(a[2], env)
            if value not in ev["times"]:
                ev["times"].append(value)
                ev.setdefault("time_syms", []).append(a[2])
            return
        if h == "Attitude":
            head = ATTITUDES.get(a[1])
            if head is None:
                self.ours("attitude-word", env)
                head = predicate(a[1])
            holder, content = self.ref(a[2], env), a[3]
            if isinstance(content, list) and len(content) == 2 and content[0] == "Might" and _is_clause(content[1]):
                degree = ["degree", holder, self.clause([content[1]], env), ["interval", MIDDLE, MIDDLE], ["phrase", Str(self.modal_words(content))]]
                out.append(degree if head == "believes" else [head, holder, degree])   # how firmly the holder holds it
                return
            out.append([head, holder, self.clause([content], env)])
            return
        if h == "HoldsAt":
            held, flags = self.clause([a[1]], env), a[2]
            times = [t if self.kind(t) == "var" and t in env["bound"] else self.ref(t, env) for t in a[3]]   # an occasion as it is
            span = a[4] if len(a) > 4 else None
            if span:                                              # until 1900, since 1947: the truth-scope's bounds
                if times or "Future" in flags:
                    raise Kept("a state with a span and a time of its own, or a future one, has no form yet")
                end = span[1] or (["prior-to", Str(self.now)] if "Past" in flags else ["unresolved"])
                out.append(["truth-scope", held, ["interval", span[0] or ["unresolved"], end]])
            elif times:
                if len(times) != 1:
                    raise Kept("a state at more than one time has no form yet")
                fixed = self.bounds(times[0])
                if fixed is not None:
                    out.append(["truth-scope", held, ["interval", fixed[0], fixed[1]]])
                elif "Past" in flags:                             # a time in words or an occasion: ours, the tense around it
                    out.append(["truth-scope", [self.ours("holds-at", env), held, times[0]], ["interval", ["unresolved"], ["prior-to", Str(self.now)]]])
                else:
                    out.append([self.ours("holds-at", env), held, times[0]])
            elif "Past" in flags:
                out.append(["truth-scope", held, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]])
            elif "Future" in flags:
                out.append(["will", held])
            else:
                out.append(held)
            return
        if (h in ROLES or h in EVENT_HEADS) and len(a) == 3:
            v, ev = self.event(a[1], env, out, events, order)
            if _is_clause(a[2]):
                name = CLAUSE_ROLES.get(h)                        # what is held or said; what is liked or perceived
                if name is None:
                    raise Kept(f"a clause under {h} has no form yet")
                if name not in TAUGHT_ROLES and name not in env["own_roles"]:
                    env["own_roles"].append(name)
                said = a[2]
                holder = self.holder_of(a[1]) if h == "Theme" else None
                if holder is not None and isinstance(said, list) and len(said) == 2 and said[0] == "Might" and _is_clause(said[1]):
                    said = ["degree", self.ref(holder, env), self.clause([said[1]], env), ["interval", MIDDLE, MIDDLE],
                            ["phrase", Str(self.modal_words(said))]]   # might, as what someone says: their degree
                    ev["roles"].append([name, v, said])
                else:
                    ev["roles"].append([name, v, self.clause([a[2]], env)])
                if h == "Theme":
                    ev["content_src"] = a[2]
                return
            name = ROLES.get(h) or head_word(h)
            if name not in TAUGHT_ROLES and name not in env["own_roles"]:
                env["own_roles"].append(name)
            ev["roles"].append([name, v, self.ref(a[2], env)])
            return
        if h == "Result" and len(a) == 3 and _is_clause(a[2]):
            v, ev = self.event(a[1], env, out, events, order)
            ev["roles"].append(["result", v, self.clause([a[2]], env)])
            return
        if h == "Name" and len(a) == 3:
            out.append(["called", self.ref(a[1], env), Str(str(a[2]).lower())])
            return
        if h == "Past" and len(a) == 2 and _is_clause(a[1]):
            out.append(["truth-scope", self.clause([a[1]], env), ["interval", ["unresolved"], ["prior-to", Str(self.now)]]])
            return
        if h == "Future" and len(a) == 2 and _is_clause(a[1]):
            out.append(["will", self.clause([a[1]], env)])
            return
        if h == "Not" and len(a) == 2:
            closing = sorted(v for v in env.get("closing", ()) if v in set(_symbols(a[1])))   # what a denied condition binds
            inner = self.clause([a[1]], {**env, "denied": True, "bound": set(env["bound"]) | set(closing),
                                         "closing": set(env.get("closing", ())) - set(closing)})
            if closing:                                           # … is closed here, under the denial
                inner = ["exists", closing + inner[1], inner[2]] if inner[0] == "exists" else ["exists", closing, inner]
            out.append(["not", inner])
            return
        if h == "Possession" and len(a) == 3:
            out.append(["has", self.ref(a[2], env), self.ref(a[1], env)])
            return
        if h in RELATIONS and len(a) == 3 and not any(_is_clause(x) for x in a[1:]):
            out.append([RELATIONS[h], self.ref(a[1], env), self.ref(a[2], env)])
            return
        if h in self.prepositions() and len(a) == 3 and _is_clause(a[1]) and not _is_clause(a[2]):
            out.append([self.ours(head_word(h), env), self.clause([a[1]], env), self.ref(a[2], env)])   # except, of a rule
            return
        if h in self.prepositions() and len(a) == 3 and not _is_clause(a[2]):
            if self.kind(a[1]) in ("event", "state") or (self.kind(a[1]) == "var" and a[1] in env["event_vars"]):
                v, ev = self.event(a[1], env, out, events, order)
                name = head_word(h)
                if name not in env["own_roles"]:
                    env["own_roles"].append(name)
                ev["roles"].append([name, v, self.ref(a[2], env)])
            else:
                out.append([head_word(h), self.ref(a[1], env), self.ref(a[2], env)])
            return
        if (h in self.prepositions() or h in CONTENT_OF) and len(a) == 3 and _is_clause(a[2]) and not _is_clause(a[1]) \
                and self.kind(a[1]) not in ("event", "state", "var"):   # a plan to mend the mill, the claim that …: a thing and a clause, ours
            out.append([self.ours(head_word(h), env), self.ref(a[1], env), self.clause([a[2]], env)])
            return
        if h in self.prepositions() and len(a) == 3 and _is_clause(a[2]) and self.kind(a[1]) in ("event", "state"):
            v, ev = self.event(a[1], env, out, events, order)    # a clause after a preposition (by pressing the lever)
            name = head_word(h)
            if name not in env["own_roles"]:
                env["own_roles"].append(name)
            ev["roles"].append([name, v, self.clause([a[2]], env)])
            return
        if h == "Or" and len(a) >= 3 and all(_is_clause(x) for x in a[1:]):
            out.append(["or", *[self.clause([x], env) for x in a[1:]]])   # alternatives: that notation's own connective
            return
        if self.improvise:
            return self.own_form(a, env, out, events, order)
        raise Kept(f"no form yet for {h}")

    def own_form(self, a, env, out, events, order):
        """THE IMPROVISE MODE: an atom whose head has no form here goes out under its own name, marked as ours, each
        argument written as that kind of argument is written everywhere (the module doc: improvised). Said of an
        event or a state it is one more conjunct of that event, as a preposition is; else a term of its own. Never
        under one of that notation's own words (the module doc), but our And / Or and a role with what fills it."""
        h, args = a[0], a[1:]
        if not args:
            raise Kept(f"no form yet for {h}")

        def arg(x):
            return self.clause([x], env) if _is_clause(x) else self.ref(x, env)

        first = args[0]
        on_event = not _is_clause(first) and (self.kind(first) in ("event", "state")
                                              or (self.kind(first) == "var" and first in env["event_vars"]))
        name = head_word(h)
        if name in CONNECTIVES:                               # our And / Or ARE that notation's connectives: two parts or more
            if len(args) < 2:
                raise Kept(f"{h} over one part has no form")
        elif name in RESERVED:                                # any other word of that notation's own is never a head of ours:
            if RESERVED[name] is None:                        # a connective it refuses in any shape (OnlyIf, Unless, Nor), …
                raise Kept(f"{h} is a connective the claim notation refuses in any shape (it wants such a clause written out): no form")
            if RESERVED[name] != len(args):                   # … a form of its own in another shape (degree x increased), …
                raise Kept(f"{h} with {len(args)} parts is one of that notation's own forms in another shape: no form")
            raise Kept(f"{h} is one of that notation's own forms: a head with no form of its own here would be read there as that form")
        elif name in TAUGHT_ROLES and not (on_event and len(args) >= 2):   # … and a role with no event, or nothing that fills it
            raise Kept(f"{h} is a role name in the claim notation: with no event of its own, or nothing that fills it, it has no form")
        if on_event:
            v, ev = self.event(first, env, out, events, order)
            rest = [arg(x) for x in args[1:]]
            ev["roles"].append([self.ours(name, env), v, *rest])
        else:
            written = [arg(x) for x in args]
            out.append([self.ours(name, env), *written])

    _PREPOSITIONS = None

    def prepositions(self) -> set:
        """The heads our catalog names after a preposition (the substrate's open list): a place or a participant."""
        if _Clerk._PREPOSITIONS is None:
            import json
            from .lower import SUBSTRATE
            with open(SUBSTRATE, encoding="utf-8") as fh:
                _Clerk._PREPOSITIONS = set(json.load(fh)["open_class"]["oblique_prepositions"])
        return _Clerk._PREPOSITIONS

    # ------------------------------------------------------------------ rules
    def quantifier(self, rec: dict):
        """The quantity word of the rule a record states: the rule instance's own, or its range's."""
        r = self.em.by_id.get(rec["inst"]) or {}
        if r.get("quantifier"):
            return str(r["quantifier"]).lower()
        for ref in r.get("ranges") or []:
            q = (self.em.by_id.get(ref[1:]) or {}).get("quantifier") if E.is_ref(ref) else None
            if q:
                return str(q).lower()
        return None

    def rule(self, rec: dict, env: dict):
        """A rule the text states. Its range's variables are bound by ``forall`` (or ``most``); the events of its
        consequent exist for each member. A conditional with no range is ``(implies A B)``, each part closed."""
        q = self.quantifier(rec)
        if rec["owner"] == "frequency":
            return self.frequency(rec, env)
        return self.rule_term(rec["term"], q, rec["truth"][0], env)

    def rule_term(self, t, q, s, env: dict):
        """A rule as a term: ``q`` its quantity word, ``s`` our strength (a rule held inside another clause has the
        default); the variables bound here are added to what ``env`` already binds, and a variable that a rule around
        this one binds is not bound again: a per-member rule in a rule's consequence ranges over the parts of what
        that rule binds, ``(forall ($x) (implies (part-of $x $y) …))``."""
        if t[0] == "Inheritance":
            v = self.fresh("x", env)
            env["bound"] = set(env["bound"]) | {v}
            sides = [self.kinds(v, side, env) for side in (t[1], t[2])]
            ante, cons = (c[0] if len(c) == 1 else ["and", *c] for c in sides)
            variables = [v]
        else:
            if any(h == "Holds" for h in _symbols(t[1])):
                raise Kept("a rule over states that hold has no form yet")
            variables = sorted({s for s in _symbols(t[1]) if s.startswith("$")} - set(env["bound"]))   # (not what a rule around it binds)
            closed = _denied_only(t[1], set(variables))           # what a denied condition binds — the denied event, an indefinite
            variables = [v for v in variables if v not in closed]  # that the denial alone mentions — is closed under that denial
            env["used"].update(s for s in _symbols(t) if s.startswith("$"))
            ranges = [v for v in variables if self.var_is_range(v)]
            env["event_vars"] = set(env["event_vars"]) | (set(variables) - set(ranges)) | closed
            if not ranges:                                        # a condition on events alone: each part closed
                if s < 0.9:
                    raise Kept(f"a conditional at strength {s} has no form yet")
                if self.outside_skolems(t[2], set(variables)):    # the result is tied to the condition's own event
                    env["bound"] = set(env["bound"]) | set(variables)   # (during it): a rule over that event
                    return ["forall", variables, ["implies", self.clause([t[1]], {**env, "closing": closed}), self.clause([t[2]], env)]]
                ante = self.clause([t[1]], {**env, "bound": set(env["bound"]) | set(variables), "closing": closed})
                if ante[0] == "exists":                           # what the condition's own clause binds, with the rule's
                    ante = ["exists", variables + ante[1], ante[2]]
                elif variables:
                    ante = ["exists", variables, ante]
                return ["implies", ante, self.clause([t[2]], env)]
            env["bound"] = set(env["bound"]) | set(variables)
            ante = self.clause([t[1]], {**env, "closing": closed})
            cons = self.clause([t[2]], env)
        if q is None and s < 0.9 and self.weak_norm(t[2]):        # couriers should wear a badge: the norm's weakness
            s = 1.0                                               # is in the term (should), the rule is the generic's
        if q in UNIVERSAL and s >= 0.9:
            return ["forall", variables, ["implies", ante, cons]]
        if q == "most":
            if len(variables) != 1:
                raise Kept("most over more than one variable has no form")
            return ["most", variables, ante, cons]
        if q in DENIED or s < E.DENIAL_BELOW and q is None:
            return ["forall", variables, ["implies", ante, ["not", cons]]]
        raise Kept(f"a rule over {q or 'a quantity'} (strength {s}) has no form in the claim notation yet")

    def frequency(self, rec: dict, env: dict):
        """How often: the clause as a habit whose recurrence is the frequency expression in the text's own words."""
        return self.frequency_term(self.em.by_id.get(rec["inst"]) or {}, rec["term"], env)

    def denied_rule(self, t) -> bool:
        """A rule a denial holds whole — a class's inclusion, or a rule over a range: what our engine reads as no member
        being so (the inclusion at strength 0), which the notation writes as the rule over the denied consequent."""
        if not (isinstance(t, list) and len(t) == 3 and t[0] in ("Inheritance", "Implication")) or self.frequency_of(t) is not None:
            return False
        return t[0] == "Inheritance" or any(self.var_is_range(v) for v in {s for s in _symbols(t[1]) if s.startswith("$")})

    def frequency_of(self, t):
        """The frequency instance whose occasions a rule ranges over ((Implication (Member $x day) …): every day), or None."""
        if not (t[0] == "Implication" and isinstance(t[1], list) and len(t[1]) == 3 and t[1][0] == "Member"
                and isinstance(t[1][1], str) and t[1][1].startswith("$")):
            return None
        ranges = {"@" + i for i, s in self.em.sym.items() if s == t[1][1]}
        found = [r for r in self.em.insts if r.get("t") == "frequency" and ranges & set(r.get("occasion") or [])]
        return found[0] if len(found) == 1 else None

    def modal_words(self, term) -> str:
        """The words of the one modal instance a (Might P) term states — the instance whose clauses it holds — or might."""
        inside = set(_symbols(term))
        found = [r for r in self.em.insts if r.get("t") == "modal" and r.get("head") == "Might" and r.get("over")
                 and all(E.is_ref(x) and self.em.sym.get(x[1:]) in inside for x in r["over"] if self.em.sym.get(x[1:]))]
        words = [str(r.get("surface") or "").strip() for r in found]
        return words[0] if len(found) == 1 and words[0] else "might"

    def frequency_term(self, r: dict, t, env: dict):
        """``frequency`` for the frequency instance ``r`` and its rule ``t`` (a record's term, or a rule held inside a clause)."""
        simple = t[0] == "Implication" and not r.get("restrictor") and not r.get("ranges") and r.get("over") and isinstance(t[1], list) \
            and len(t[1]) == 3 and t[1][0] == "Member" and isinstance(t[1][1], str) and t[1][1].startswith("$")
        if not simple:
            if r.get("every") == 1 or str(r.get("level") or "").lower() == "always":   # on every occasion: the rule it states
                return self.rule_term(t, None, 1.0, env)
            return self.habit_over(r, t, env)
        occasion = t[1][1]
        acts = [x for x in (t[2][1:] if t[2][0] == "And" else [t[2]])
                if not (isinstance(x, list) and len(x) == 3 and x[0] in ("Time", "Times", "TimesPhrase")
                        and (x[2] == occasion or x[0] != "Time"))]   # the count, a number or a phrase: the recurrence's own words
        if self.outside_skolems(["And", *acts], {occasion}):
            if r.get("every") == 1 or str(r.get("level") or "").lower() == "always":   # on Sundays, inside a modal: the rule
                return self.rule_term(t, None, 1.0, env)
            raise Kept("how often, with the occasion used inside the clause, has no form yet")
        level = str(r.get("level") or "").lower()
        if level in SELDOM:
            raise Kept(f"a habit low on its scale ({level}): the notation writes a position for it, which is not ours to give")
        words = re.findall(r"[a-z0-9]+", str(r.get("word") or level.replace("_", " ")).lower())
        first = next((x[1] for x in acts if isinstance(x, list) and len(x) == 3 and x[0] == "Member" and self.kind(x[1]) == "event"), None)
        held = [x for x in acts if isinstance(x, list) and len(x) == 3 and x[0] == "Holds" and _is_skolem(x[1])]
        if words and first is None and len(held) == 1:            # a state's habit (often in the forge): its predicate
            return self.state_habit(held[0], acts, words, level, r, env)
        if not words or first is None:
            raise Kept("how often, with no word for it or no event, has no form yet")
        tenses = [x[0] for x in acts if isinstance(x, list) and len(x) == 2 and x[0] in TENSES and x[1] == first]
        acts = [x for x in acts if not (isinstance(x, list) and len(x) == 2 and x[0] in TENSES and x[1] == first)]
        if level in LOW_AS_NEVER:                                 # the habit low on its scale, at the rulebook's own position
            if tenses:
                raise Kept("a past or future 'never' has no form yet")
            habit = self.clause(acts + [["Recurrence", first, ("usually",)]], env)
            return ["degree", habit[1], habit, ["interval", NEVER_AT, NEVER_AT], ["phrase", Str(str(r.get("word") or "never"))]]
        return self.clause(acts + [["Recurrence", first, tuple(words)]] + [[x, first] for x in tenses if x == "Past"], env)

    def habit_over(self, r: dict, t, env):
        """How often, on some occasions only, over a when-clause or a class: the habit the rulebook writes (the module
        doc: how often) — of the when-clause's event with what the text adds to it; of another event, its recurrence
        ``(WORDS (when P))``; of each member of a class, a rule whose consequent is that habit."""
        level = str(r.get("level") or "").lower()
        words = tuple(re.findall(r"[a-z0-9]+", str(r.get("word") or level.replace("_", " ")).lower()))
        if not words or level in SELDOM or level in LOW_AS_NEVER or t[0] != "Implication":
            raise Kept("how often, over a when-clause or over a class, low on its scale or with no word for it, has no form yet")
        ante = t[1][1:] if isinstance(t[1], list) and t[1][:1] == ["And"] else [t[1]]
        cons = t[2][1:] if isinstance(t[2], list) and t[2][:1] == ["And"] else [t[2]]
        variables = sorted({s for s in _symbols(t[1]) if s.startswith("$")})
        ranges = [v for v in variables if self.var_is_range(v)]
        occasions = {v for v in ranges if any(isinstance(x, list) and len(x) == 3 and x[0] == "Member" and x[1] == v and x[2] == "occasion" for x in ante)}
        members = [v for v in ranges if v not in occasions]
        env = {**env, "bound": set(env["bound"]) | set(variables), "event_vars": set(env["event_vars"]) | (set(variables) - set(ranges))}
        env["used"].update(s for s in _symbols(t) if s.startswith("$"))
        def without_occasion(atoms):
            return [x for x in atoms if not (isinstance(x, list) and len(x) == 3 and x[0] in ("Time", "Times") and x[2] in occasions)]
        if members:                                               # ferrets often bite: each member's habit
            if not all(isinstance(x, list) and len(x) == 3 and x[0] == "Member" and x[1] in ranges for x in ante):
                raise Kept("how often, over a class narrowed by more than its kind, has no form yet")
            restriction = self.clause([x for x in ante if x[1] in members], env)
            act = without_occasion(cons)
            first = next((x[1] for x in act if isinstance(x, list) and len(x) == 3 and x[0] == "Member" and self.kind(x[1]) == "event"), None)
            if first is None:
                raise Kept("how often each member does something, with no event, has no form yet")
            habit = self.clause(act + [["Recurrence", first, words]], env)
            return ["forall", members, ["implies", restriction, habit]]
        events = [v for v in variables if v not in ranges]
        if len(events) != 1:
            raise Kept("how often, over a when-clause of more than one event, has no form yet")
        e = events[0]
        def whose(atoms, ev):
            return next((x[2] for x in atoms if isinstance(x, list) and len(x) == 3 and x[0] in ("Agent", "Experiencer", "Holder", "Bearer")
                         and render(x[1]) == render(ev)), None)
        def untimed(atoms):                                       # a habit's activity has no time role: its tense goes around it,
            return [x for x in atoms if not (isinstance(x, list) and len(x) == 2 and x[0] in ("Past", "Future") and not _is_clause(x[1]))
                    and not (isinstance(x, list) and len(x) == 3 and x[0] == "Time" and not _is_clause(x[1]))]   # its times the recurrence
        def when_of(atoms, ev):
            syms = [x[2] for x in atoms if isinstance(x, list) and len(x) == 3 and x[0] == "Time" and render(x[1]) == render(ev)]
            if any(self.kind(s) != "time" for s in syms):
                raise Kept("a habit at a time that is no time instance has no form yet")
            return self.recurrence_times(syms, [self.ref(s, env) for s in syms])
        def act_of(atoms, ev, inner):
            body = self.clause(untimed(atoms), inner)
            if isinstance(ev, str) and ev.startswith("$"):        # the restrictor's own event, bound here
                return ["exists", [ev] + body[1], body[2]] if body[0] == "exists" else ["exists", [ev], body]
            return body
        tense = {x[0] for x in ante + cons if isinstance(x, list) and len(x) == 2 and x[0] in ("Past", "Future")}
        others = {render(x[1]) for x in cons if isinstance(x, list) and len(x) == 3 and x[0] == "Member" and _is_skolem(x[1])}
        if not others:                                            # Ottoline sometimes waits at the gate: one event
            subject = whose(ante + cons, e)
            if subject is None:
                raise Kept("a habit needs someone or something whose habit it is")
            habit = ["habit", self.ref(subject, env), act_of(ante + cons, e, env), [*words, *when_of(ante + cons, e)], "none", ["interval", "unspecified"]]
        else:                                                     # when Lamine sings, Yusra usually leaves
            if len(others) != 1:
                raise Kept("how often, of more than one event after a when-clause, has no form yet")
            ev = next(x[1] for x in cons if isinstance(x, list) and len(x) == 3 and x[0] == "Member" and _is_skolem(x[1]))
            subject = whose(cons, ev)
            if subject is None or render(subject) == render(e):
                raise Kept("a habit needs someone or something whose habit it is")
            act = [x for x in cons if not (isinstance(x, list) and len(x) == 3 and x[0] in ("During", "Time") and render(x[1]) == render(ev) and x[2] == e)]
            when = act_of(ante, e, env)
            habit = ["habit", self.ref(subject, env), self.clause(untimed(act), env), [*words, *when_of(act, ev), ["when", when]], "none", ["interval", "unspecified"]]
        if "Future" in tense:
            raise Kept("a future habit has no form yet")
        if "Past" in tense:
            return ["truth-scope", habit, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]]
        return habit

    def state_habit(self, held, acts, words, level, r, env):
        """A habit of a state (often in the forge): the state's predicate is the activity, whom it is about whose
        habit it is; a past one in its truth-scope."""
        what = held[2]
        def tense_of(x, of):                                      # (Past s) of the state, (Past P) of what holds
            return isinstance(x, list) and len(x) == 2 and x[0] in ("Past", "Future") and render(x[1]) == render(of)
        tenses = {x[0] for x in acts if tense_of(x, held[1])}
        others = [x for x in acts if x is not held and not tense_of(x, held[1]) and not tense_of(x, what)]
        whose = self.held_subject(what)
        if others or whose is None or "Future" in tenses or level in SELDOM | LOW_AS_NEVER:
            raise Kept("how often a state holds, with more than the state, has no form yet")
        habit = ["habit", self.ref(whose, env), self.clause([what], env), list(words), "none", ["interval", "unspecified"]]
        if "Past" in tenses:
            return ["truth-scope", habit, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]]
        return habit

    def outside_skolems(self, term, names: set) -> bool:
        """Whether a term mentions one of the variables other than as the argument of a skolem function."""
        if _is_skolem(term):
            return False
        if isinstance(term, list):
            return any(self.outside_skolems(x, names) for x in term)
        return term in names

    def var_is_range(self, v: str) -> bool:
        """A rule variable that ranges over things (minted by a range), not over the events of a condition."""
        return any(s == v and (self.cat[self.em.by_id[i]["t"]].get("mints") or {}).get("variable") for i, s in self.em.sym.items())

    # ------------------------------------------------------------------ the parse → claims
    def region(self, insts: list) -> tuple[list, list]:
        """The words a claim came from, as that consumer matches them (the module doc): the spans of its instances as
        stretches of the text, in the text's order — a span inside another left out, stretches that meet joined, a
        stretch found more than once quoted with its neighbours until it is found once."""
        notes, spans, missing = [], [], []
        for r in insts:
            s = self.span(r)
            if s is None:
                continue
            at = self.text.find(s) if self.text else -1
            if self.text and at < 0:
                if s not in missing:
                    missing.append(s)                             # not the text's words: nothing of it can be quoted
                continue
            spans.append((at, at + len(s), s))
        if not self.text:                                         # no text to match the spans to: as they are
            if not spans:
                notes.append("no span to quote: the whole text is given as the region")
            return [s for _, _, s in spans], notes
        if missing:
            notes.append("not in the text word for word, so not quoted: " + ", ".join(repr(s) for s in missing))
        if not spans:                                             # nothing to quote: the whole text, never an empty region
            notes.append("no span to quote: the whole text is given as the region")
            return [self.text], notes

        def joined(stretches) -> list:
            """Stretches in the text's order, those that meet or overlap as one."""
            out = []
            for a, b in sorted(stretches):
                if out and a <= out[-1][1]:
                    out[-1][1] = max(out[-1][1], b)
                else:
                    out.append([a, b])
            return out
        wide = []
        for a, b in joined((a, b) for a, b, _ in spans):
            a0, b0 = a, b
            while _occurs(self.text, self.text[a:b]) > 1 and (b < len(self.text) or a > 0):
                if b < len(self.text):                            # one more word to the right, then to the left
                    m = re.match(r"\W*\w+", self.text[b:])
                    b = b + m.end() if m else len(self.text)
                else:
                    m = re.search(r"\w+\W*$", self.text[:a])
                    a = m.start() if m else 0
            if (a, b) != (a0, b0):
                notes.append(f"the stretch {self.text[a0:b0]!r} occurs more than once: quoted with its neighbours")
            wide.append((a, b))
        return [self.text[a:b] for a, b in joined(wide)], notes   # (quoted with its neighbours, a stretch may reach the next)

    def instances_of(self, recs: list) -> list:
        ids = []
        for r in recs:
            for i in [r["inst"]] + [self.iid_of[s] for s in [*_symbols(r["term"]), *(r.get("stands") or [])] if s in self.iid_of]:
                if i in self.em.by_id and i not in ids:
                    ids.append(i)
        for i in list(ids):                                       # what a scope or a rule holds, and what attaches
            for v in self.em.by_id[i].values():
                for x in (v if isinstance(v, list) else [v]):
                    if E.is_ref(x) and x[1:] in self.em.by_id and x[1:] not in ids:
                        ids.append(x[1:])
        return [self.em.by_id[i] for i in ids]

    def propose(self, term, recs: list, strength, env: dict, words=None):
        """One claim. ``recs``: the records it is made of; ``words``: the records whose words it quotes, when they
        are more than its own (a claim a verb implies quotes the verb's clause). A term that notation refuses by its
        own words is never proposed (``refused_there``): ``Kept``, for whoever builds the claim to keep its records."""
        why = refused_there(term)
        if why:
            raise Kept(why)
        region, notes = self.region(self.instances_of(words if words is not None else recs))
        text = render(term)
        if any(p["term"] == text for p in self.proposals):       # each claim is proposed once
            k = next(i for i, p in enumerate(self.proposals) if p["term"] == text)
            self.detail[k]["records"] += [r["name"] for r in recs]
            return
        self.proposals.append({"term": text, "parsed_region": region, "parsed_strength": strength, "rests_on": [],
                               "rival_interpretations": [], "revises": None})
        self.detail.append({"records": [r["name"] for r in recs], "own_roles": list(env["own_roles"]),
                            "own_heads": list(env["own_heads"]), "notes": notes + list(env["notes"])})

    def env(self) -> dict:
        return {"vars": {}, "used": set(), "bound": set(), "event_vars": set(), "own_roles": [], "own_heads": [], "notes": []}

    def asked_words(self, term, env: dict):
        """``(Question $w P)``, one such term a word → the words' variables, bound in a copy of the environment;
        P; that environment. A term with no asked word comes back as it is, with nothing bound."""
        inner, local = {**env, "vars": dict(env["vars"])}, []
        while isinstance(term, list) and len(term) == 3 and term[0] == "Question":
            self.bind(term[1], inner, local)
            term = term[2]
        return local, term, inner

    def ours(self, name: str, env: dict) -> str:
        """A predicate of our own choosing: noted on the claim that uses it."""
        if name not in env["own_heads"]:
            env["own_heads"].append(name)
        return name

    def fold_away(self, r: dict, why: str):
        self.folded.append({"record": r["name"], "term": render(r.get("said", r["term"])), "why": why})

    def keep(self, recs: list, why: str):
        for r in recs:
            self.kept.append({"record": r["name"], "term": render(r.get("said", r["term"])), "why": why})

    def leave(self, r: dict, why: str):
        self.not_carried.append({"record": r["name"], "term": render(r.get("said", r["term"])), "why": why})

    def run(self) -> dict:
        recs = list(self.res["records"])
        # 1. what the parse resolves: the links, read before anything is written
        rest = []
        for r in recs:
            t = r["term"]
            if r["owner"] == "coref" and t[0] == "Coref":
                if t[1] not in self.resolved or r["truth"][0] > self.resolved[t[1]][1]:
                    self.resolved[t[1]] = (t[2], r["truth"][0])
                if r["truth"][0] >= RESOLVED:
                    self.fold_away(r, "a link the parse is sure of: the later mention is written as its antecedent")
                else:
                    self.weak.append(r)
            else:
                rest.append(r)
        recs, rest = rest, []
        time_syms = {s for s in self.iid_of if self.kind(s) == "time"}
        held = {(r["inst"], render(r["term"][2])): r for r in recs if r["term"][0] == "Holds" and len(r["term"]) == 3}
        for r in recs:
            t = r["term"]
            first = t[1] if len(t) > 1 else None
            flat = t[1] if t[0] in ("Past", "Future", "Ongoing") and len(t) == 2 and _is_clause(t[1]) else t
            if (r["inst"], render(flat)) in held and held[(r["inst"], render(flat))] is not r:
                self.twins.setdefault(held[(r["inst"], render(flat))]["name"], []).append(r)   # said by the state's own record, with its time
            elif r["owner"] == "mention" and t[0] == "Member":
                self.leave(r, "a pronoun's gender is the word's own: the notation has no claim for it")
            elif r["owner"] in ("time", "reference-time") and not (t[0] == "Time" and self.kind(t[2]) == "time"):
                self.fold_away(r, "a fact of a time: written as the time value of what happens then")
            elif t[0] != "Time" and isinstance(first, str) and first in time_syms:
                self.fold_away(r, "a fact of a time: written as the time value of what happens then")
            elif r["owner"] == "portion" and self.kind(first) == "group" and \
                    t[0] in ("SubsetOf", "PartOf", "ProportionOf", "GroupOf", "Cardinality", "CardinalityPhrase", "RestOf"):
                self.fold_away(r, "a portion's whole and size: written as (quantity … <the whole>) where the portion is mentioned")
            elif t[0] == "GroupOf" and len(t) == 3 and self.kind(first) == "plural":
                rest.append({**r, "term": ["Member", first, t[2]], "said": t})   # a plural with no count: its kind, as an indefinite's
                if all(isinstance(x, str) and not isinstance(x, Str) for x in t[1:]):
                    self.plain.add((first, t[2]))
            elif t[0] in ("Past", "Not") and len(t) == 2 and isinstance(t[1], list) and len(t[1]) == 3 and t[1][0] == "GroupOf" \
                    and self.kind(t[1][1]) == "group" and (self.inst(t[1][1]) or {}).get("former"):
                self.fold_away(r, "what a group of former members was: written as the kind its count counts")
            elif t[0] in ("GroupOf", "Cardinality", "CardinalityPhrase", "CardinalityAtLeast", "CardinalityAtMost") and self.kind(first) == "group":
                self.fold_away(r, "a group's kind and count: written as (quantity …) where the group is mentioned")
            elif t[0] == "Possession" and r["owner"] == "group" and self.kind(first) == "group":
                self.fold_away(r, "the owner in a possessive plural: the phrase is kept in its own words")
            elif t[0] in ("Member", "QuantityPhrase") and self.kind(first) == "amount":
                self.fold_away(r, "an amount of a kind: written as (quantity … <the kind>) where it is mentioned")
            elif t[0] == "Member" and r["owner"] == "witness" and self.kind(first) == "definite" and first not in self.bindings:
                self.fold_away(r, "the kind a definite phrase names: the phrase is kept in its own words")
            elif t[0] == "Possession" and r["owner"] == "witness" and self.kind(first) == "definite" and first not in self.bindings:
                self.fold_away(r, "the owner in a possessive phrase: written as the relation applied to the owner")
            elif t[0] == "Implication" and self.defines_narrow(r):
                self.leave(r, "the definition of a narrowed class: the claims write such a class as what narrows it, so it adds nothing")
            elif t[0] == "Implication" and len(t) == 3 and any(
                    x["inst"] == r["inst"] and x["term"][0] == "Implication" and len(x["term"]) == 3 and _tenseless(x["term"]) == _tenseless(t)
                    for x in recs[:recs.index(r)]):
                self.leave(r, "the rule once more for a denial stated in another tense, which our engine matches part by part: the claim "
                              "states the rule")
            elif t[0] == "Implication" and "Holds" in set(_symbols(t[1])) and any(
                    x is not r and x["inst"] == r["inst"] and x["term"][0] == "Implication" and "Holds" not in set(_symbols(x["term"][1])) for x in recs):
                self.leave(r, "the twin of a rule that our engine reads over the states themselves: the claim states the rule")
            elif t[0] == "Implication" and not any(s.startswith("$") for s in _symbols(t)) and r["owner"] not in ("conditional",):
                self.leave(r, "the default a narrowed class brings (a careful weaver is careful): the claim states the adjective itself")
            elif r["owner"] == "distribution":
                self.leave(r, "our per-member rule beside a group's own claim: the notation states the group's claim alone")
            elif r["owner"] == "coref":
                self.keep([r], "a plural pronoun's antecedents as parts have no form yet")
            elif t[0] == "ImpliedUnit" and len(t) == 4 and r["truth"][0] >= RESOLVED:
                self.units[(_key(t[1]), t[2])] = t[3]             # a unit the parse is sure of: written in the amount
                self.fold_away(r, "a unit our link is sure of: written in the amount, as a sure pronoun is written as its antecedent")
            elif t[0] == "ImpliedUnit" and len(t) == 4:
                self.weak.append(r)                               # an unsure unit: the parser's own proposal
            else:
                rest.append(r)
        recs = [({**r, "term": ["Purpose"] + r["term"][1:]} if r["owner"] == "purpose" and r["term"][0] == "To" else r) for r in rest]
        recs = [({**r, "term": self.seeming(r["term"])} if r["owner"] == "evidential" and self.seeming(r["term"]) else r) for r in recs]
        # a relation the text states between two clauses joins no claim: it is one of its own, written last
        links = [r for r in recs if r["owner"] == "link" and r["term"][0] in LINKS and len(r["term"]) == 3
                 and all(isinstance(x, str) and not isinstance(x, Str) for x in r["term"][1:])]
        recs = [r for r in recs if r not in links]
        self.claim_of: dict = {}                                 # an event or a state -> (the term of its claim, its strength)
        # 2. the records that share something a claim binds are one claim
        def scope(r):
            return r["term"][0] in ("Not", "Implication", "Inheritance", "ClassProperty", "Might", "Directive", "Seeming")
        # an event that NAMES a state the text states on its own (saw the lantern lit, sang while the kiln was hot):
        # the state keeps its own claim, and wherever an event names it — in a record, under a scope, inside a clause
        # — what holds is read in the state's place, when that names nothing a claim would have to bind
        said: dict = {}
        for r in recs:
            t = r["term"]
            if not scope(r) and len(t) >= 2 and isinstance(t[1], str) and not isinstance(t[1], Str) and self.kind(t[1]) == "state":
                said.setdefault(t[1], []).append(t)
        holding: dict = {}
        for s, mine in said.items():
            if not any(x[0] == "Holds" for x in mine):
                continue
            try:
                content = self.state_whole(s, mine)               # (a state with a degree word holds twice: both)
            except Kept:
                continue                                          # more hangs on the state than has a form: kept with whatever names it
            if self.closed(content):
                holding[s] = content

        def stand(term, named: list):
            if not isinstance(term, list):
                return term
            if self.names_state(term):
                there = [y for y in term[2:] if isinstance(y, str) and not isinstance(y, Str) and y in holding]
                if there:
                    named.extend(there)
                    for y in there:
                        term = _state_read(term, y, holding[y])
                    return term
            return [stand(x, named) for x in term]
        for k, r in enumerate(recs if holding else []):
            named: list = []
            term = stand(r["term"], named)
            if named:                                             # (``stands``: whose words the claim quotes too)
                recs[k] = {**r, "term": term, "stands": named, "said": r.get("said", r["term"])}
        typing: dict = {}                                        # what a statement of its own types at the top -> those typings
        for r in recs:
            t = r["term"]
            if not scope(r) and t[0] in ("Member", "Holds") and len(t) == 3 and self.bound_here(t[1]):
                typing.setdefault(_key(t[1]), set()).add(render(t))
        typed_top = set(typing)
        def typed(x, acc):
            """The symbols a clause types itself (it binds them, whoever else mentions them)."""
            if isinstance(x, list):
                if len(x) == 3 and x[0] in ("Member", "Holds") and not isinstance(x[1], Str):
                    acc.add(_key(x[1]))
                for y in x:
                    typed(y, acc)
            return acc
        def typings(x, acc):
            """… and those typing atoms, as written."""
            if isinstance(x, list):
                if len(x) == 3 and x[0] in ("Member", "Holds") and not isinstance(x[1], Str):
                    acc.add(render(x))
                for y in x:
                    typings(y, acc)
            return acc
        def closes(x):
            """What a clause INSIDE a statement is closed over: the symbols it types — but not one that has its home
            at the top (a statement of its own types it there) when the clause only says something MORE of it: was
            damaged, of a crate the text brings in; damaged or expired, of the stock. That symbol is bound where its
            kind is, and the clause is part of that claim. A clause that says the top's typing itself again is a
            copy of that statement (what a factive's holder knows, stated beside it): closed, as any."""
            said = typings(x, set())
            return {s for s in typed(x, set()) if s not in typing or typing[s] & said}
        # what a record types only INSIDE itself (under its scope, in a clause it holds) has its home in that record:
        # whoever else mentions it — a focus word on that event, a link to it — is part of the same claim
        inside: set = set()
        for r in recs:
            inside |= {s for s in typed(r["term"], set()) if s not in typed_top and self.bound_here(s)}
        def mentioned(x, acc):
            if _is_skolem(x):
                return acc
            if isinstance(x, list):
                for y in x:
                    mentioned(y, acc)
            elif isinstance(x, str) and not isinstance(x, Str):
                acc.add(self.target(x))
            return acc
        def nodes(r):
            found = {s for s in mentioned(r["term"], set()) if s in inside}
            def walk(x, own, top):
                if _is_skolem(x):
                    return
                if isinstance(x, list):
                    if not top and _is_clause(x):                 # a clause inside the statement: closed over what it types
                        own = own | closes(x)                     # ITSELF (what the top types, it only mentions)
                    for y in x:
                        walk(y, own, False)
                elif isinstance(x, str) and not isinstance(x, Str):
                    x = self.target(x)
                    if isinstance(x, str) and x not in own and self.bound_here(x) and \
                            (x in typed_top or self.kind(x) in ("event", "state", "asked")):
                        found.add(x)
            walk(r["term"], set(), not scope(r))
            return found
        groups: list[dict] = []
        for r in recs:
            ns = nodes(r)
            hit = [g for g in groups if g["nodes"] & ns] if ns else []
            if not hit:
                groups.append({"nodes": set(ns), "recs": [r]})
                continue
            hit[0]["recs"].append(r)
            hit[0]["nodes"] |= ns
            for g in hit[1:]:
                hit[0]["recs"] += g["recs"]
                hit[0]["nodes"] |= g["nodes"]
                groups.remove(g)
        order = {r["name"]: k for k, r in enumerate(recs)}
        for g in groups:
            g["recs"].sort(key=lambda r: order[r["name"]])
        groups.sort(key=lambda g: order[g["recs"][0]["name"]])
        # 3. each group as a claim; the alternatives of a choice question as one asking
        options = [x[1:] for r in self.em.insts if (self.cat.get(r.get("t")) or {}).get("family") == "question"
                   for x in (r.get("options") or []) if E.is_ref(x)]
        chosen = [g for g in groups if any(r["inst"] in options for r in g["recs"])]
        if len(chosen) > 1:
            chosen.sort(key=lambda g: min(options.index(r["inst"]) for r in g["recs"] if r["inst"] in options))
            self.choice(chosen, scope)
            groups = [g for g in groups if g not in chosen]
        for g in groups:
            self.claim(g["recs"], scope)
        for r in links:
            self.link(r)
        # 4. a pronoun the parse links only weakly: the link as the parser's own proposal
        for link in self.weak:
            env = self.env()
            try:
                if link["term"][0] == "ImpliedUnit":              # the unit the parse supposes, for the bare number
                    _, x, dim, unit = link["term"]
                    term = ["hypothesis", PROPOSER, [self.ours("unit-of", env), [predicate(dim), self.ref(x, env)], word(unit)]]
                else:
                    term = ["hypothesis", PROPOSER, ["candidate-same", self.ref(link["term"][1], env), self.ref(link["term"][2], env)]]
                self.propose(term, [link], None, env)
            except Kept as why:
                self.keep([link], str(why))
        return {"proposals": self.proposals, "detail": self.detail, "folded": self.folded, "kept": self.kept,
                "not_carried": self.not_carried}

    def defines_narrow(self, r: dict) -> bool:
        """Is the record the emitter's rule that defines an instance's narrowed class, (Implication BODY (Member $y K))?"""
        n = (getattr(self.em, "narrow", None) or {}).get(r["inst"]) or {}
        t = r["term"]
        return n.get("body") is not None and len(t) == 3 and render(t[1]) == render(n["body"]) \
            and render(t[2]) == render(["Member", "$y", n["term"]])

    def claim(self, recs: list, scope, note: str | None = None):
        env = self.env()
        if note:
            env["notes"].append(note)
        held = [] if self.is_question else [r for r in recs if _holds_clause(r["term"])]
        if held and len(recs) > 1:                                # still not, not yet; sadly: a statement about a clause is
            self.claim([r for r in recs if not any(r is h for h in held)], scope)   # a claim of its own beside that clause
            for r in held:
                self.claim([r], scope)
            return
        scopes = [r for r in recs if scope(r)]
        try:
            if scopes and len(recs) > 1:
                rest = [r for r in recs if not scope(r)]
                named = self.named_from_outside(scopes, rest)
                if named:                                         # an event a denial holds, named from outside it:
                    for r in scopes:                              # the denial is a claim of its own, as ever, …
                        self.claim([r], scope)
                    there = "an event that a denial or a possibility holds is written here as what it is: that denial or possibility is a claim of its own"
                    self.claim([{**r, "term": _in_place(r["term"], named), "said": r.get("said", r["term"])} for r in rest], scope, there)
                    return                                        # … and what names the event says it of the event's clause
                if not all(r["term"][0] in ("Not", "Might") for r in scopes):
                    raise Kept("a rule or a modal that shares an indefinite with other statements has no form yet")
                scopes = []                                       # a denial or a possibility of PART of a larger claim: inside it
            strength = min([r["truth"][0] for r in recs if r["owner"] not in QUANTITY_DIALS
                            and not (r["owner"] == "norm" and self.weak_norm(r["term"]))] or [1.0])
            if not scopes:
                for r in recs:
                    if r["owner"] in QUANTITY_DIALS and r["truth"][0] < 1.0:
                        env["notes"].append(f"our strength {r['truth'][0]} for this {r['owner']} says how general it is, not how firmly it is said: not carried")
            if any(r["owner"] == "norm" and r["truth"][0] < 1.0 and not self.weak_norm(r["term"]) for r in recs):
                raise Kept("an obligation below full strength that is no weak one has no form yet")
            if scopes:
                r = recs[0]
                t = r["term"]
                if t[0] == "Not" and self.denied_rule(t[1]):         # ferrets are not rodents: no ferret is a rodent
                    term, strength = self.rule_term(t[1], "no", 1.0, env), PLAIN    # (a rule is plain, as at the top)
                elif t[0] == "Not" and self.seeming(t[1]):            # does not seem tired: leaned against, as an appearance
                    term, strength = self.clause([self.seeming(t[1])[1]], env), firmness(1.0 - min(SEEMS, strength))
                elif t[0] == "Not":
                    term, strength = self.clause([t[1]], {**env, "denied": True}), firmness(1.0 - strength)
                elif t[0] == "Might":
                    term, strength = self.clause([t[1]], env), MIDDLE
                elif t[0] == "Seeming":
                    term, strength = self.clause([t[1]], env), firmness(min(SEEMS, strength))
                elif t[0] in ("Implication", "Inheritance"):
                    term = self.rule(r, env)
                    strength = firmness(strength) if r["owner"] == "hedge" else PLAIN
                elif t[0] == "ClassProperty":
                    if not all(isinstance(x, str) for x in t[1:]):
                        raise Kept(f"a property of a narrowed class has no form yet: {render(t)}")
                    term, strength = [predicate(t[2]), word(t[1])], PLAIN
                elif t[0] == "Directive":
                    term, strength = self.request(t[1], env), PLAIN
                else:
                    raise Kept(f"no form yet for {t[0]}")
            else:
                raw = strength
                term = self.clause([r["term"] for r in recs], env, top=True)
                strength = firmness(strength)
                implied = self.implied(recs, raw)
            every = recs + [x for r in recs for x in self.twins.get(r["name"], [])]
            marks = [m for _, _, m in implied] if not scopes else []
            if self.is_question:
                if marks:
                    raise Kept("what a verb implies inside a question has no form yet")
                names = [r for r in recs if r["term"][0] == "Name"]
                if not (len(recs) == 1 and names):                # a name met in a question is still a fact of its own
                    term, strength = ["asks", self.speaker, term], PLAIN
            else:
                for r in recs:                                    # for a relation between this clause and another (``link``)
                    for s in self.typed(r["term"], set()):
                        self.claim_of[s] = (term, strength)
            if _of_ours(term):                                # a head in a shape no branch here knows (an own template
                raise Kept("part of this claim has no form: a term of ours would stand in it as it is")   # may write any)
            for second, _, _ in (implied if not scopes else []):  # (what a verb implies goes out with its clause, or neither does)
                why = refused_there(second)
                if why:
                    raise Kept(why)
            self.propose(term, [r for r in every if r not in marks], strength, env, words=every)
            for second, s2, mark in (implied if not scopes else []):
                self.propose(second, [mark], s2, self.env(), words=every)
        except Kept as why:
            self.keep(recs + [x for r in recs for x in self.twins.get(r["name"], [])], str(why))

    def named_from_outside(self, scopes: list, rest: list) -> dict:
        """The events that a denial or a possibility of the group holds and a record outside it names: ``{event: its
        clause}`` — empty when there is none. Kept when the two share more than those events: a thing both mention
        would have to be bound around both."""
        if self.is_question or not rest or not all(r["term"][0] in ("Not", "Might") for r in scopes):
            return {}                                             # (a question is one asking: never split)
        inner: dict = {}
        def clauses(x):                                           # an event's clause: the conjunction that types it
            if isinstance(x, list):
                atoms = x[1:] if x[:1] == ["And"] else [x]
                for a in atoms:
                    if isinstance(a, list) and len(a) == 3 and a[0] == "Member" and isinstance(a[1], str) \
                            and not isinstance(a[1], Str) and self.kind(a[1]) == "event":
                        inner.setdefault(a[1], x)
                for y in x:
                    clauses(y)
        for r in scopes:
            clauses(r["term"])
        focus = [r for r in rest if r["term"][0] in FOCUS and any(s in inner for s in _symbols(r["term"]))]
        outside = {s for r in rest if r not in focus for s in _symbols(r["term"])}
        named = {e: c for e, c in inner.items() if e in outside}
        if not named:                                             # (a focus word on such an event goes over the denial:
            return {}                                             # ``focus_over_denials``)
        if focus:
            raise Kept("an event that a denial or a possibility holds is named from outside it and has a focus word on it: no form yet")
        shared = {s for r in scopes for s in _symbols(r["term"])} & outside
        more = sorted(s for s in shared if s not in named and self.bound_here(s))
        if more:
            raise Kept(f"an event that a denial or a possibility holds is named from outside it, and the two share more ({', '.join(more)}): no form yet")
        return named

    def weak_norm(self, term) -> bool:
        """Does a term hold the obligation of one WEAK norm instance (should, ought to, supposed to): the instance whose
        clauses the term holds?"""
        inside = set()
        for u in _symbols(term):                                  # a skolem function (sk_wear $x) is its instance's symbol
            inside.add(u)
            if isinstance(u, str) and u.startswith("sk_"):
                inside.add(u if re.search(r"_\d+$", u) and u in self.iid_of else u + "_1")
        def holds(r):
            syms = [self.em.sym.get(x[1:]) for x in r.get("over") or [] if E.is_ref(x)]
            return bool(syms) and all(s in inside for s in syms if s)
        found = [r for r in self.em.insts if r.get("t") == "norm" and r.get("weak") and r.get("kind") in (None, "obligation") and holds(r)]
        return len(found) == 1

    def holder_of(self, ev):
        """Who an event of saying or holding is by: the filler of its Agent or Experiencer, wherever our statements say it."""
        found = []
        def walk(t):
            if isinstance(t, list):
                if len(t) == 3 and t[0] in ("Agent", "Experiencer") and t[1] == ev and not _is_clause(t[2]):
                    found.append(t[2])
                for x in t:
                    walk(x)
        for r in self.res["records"]:
            walk(r["term"])
        return found[0] if len(set(map(_key, found))) == 1 else None

    def seeming(self, term):
        """``(Seem P)`` / ``(Appear P)``, under a tense or not, as ``(Seeming <P under that tense>)``; None for another
        evidential (looks, sounds: a way of knowing, which this module has no form for)."""
        tenses, t = [], term
        while isinstance(t, list) and len(t) == 2 and t[0] in ("Past", "Future"):
            tenses.append(t[0])
            t = t[1]
        if not (isinstance(t, list) and len(t) == 2 and t[0] in ("Seem", "Appear") and _is_clause(t[1])):
            return None
        inner = t[1]
        for tense in reversed(tenses):
            inner = [tense, inner]
        return ["Seeming", inner]

    def typed(self, x, acc: set) -> set:
        """The events and states a term types (the symbols of its ``Member`` and ``Holds`` atoms, at any depth)."""
        if isinstance(x, list):
            if len(x) == 3 and x[0] in ("Member", "Holds") and isinstance(x[1], str) and not isinstance(x[1], Str) \
                    and self.kind(x[1]) in ("event", "state"):
                acc.add(x[1])
            for y in x:
                self.typed(y, acc)
        return acc

    def implied(self, recs: list, raw: float) -> list:
        """What the verbs of a claim imply: for each marked event the complement as a claim of its own, at the verb's
        tense — asserted (Entails, Continues) or denied (Precludes). → [(term, strength, the marker's record)]"""
        events, order = self.built
        out = []
        for v in order:
            ev = events[v]
            for mark in sorted(ev["flags"] & IMPLIED):
                src = ev.get("content_src")
                if src is None:
                    raise Kept(f"{mark} with no clause it is about")
                atoms = src[1:] if src[0] == "And" else [src]
                if mark != "Continues":                           # the complement happens when the verb's event does
                    first = next((x[1] for x in atoms if isinstance(x, list) and len(x) == 3 and x[0] == "Member"
                                  and self.kind(x[1]) in ("event", "state")), None)
                    if first is not None:                         # (kept the gate shut: the state, with its own tense)
                        atoms = atoms + [[t, first] for t in ("Past", "Future") if t in ev["flags"]]
                record = next((r for r in recs if r["term"][0] == mark), None)
                if record is None or sum(r["term"][0] in IMPLIED for r in recs) != 1:
                    raise Kept("two implying verbs in one claim have no form yet")
                out.append((self.clause(atoms, self.env()), firmness(1.0 - raw if mark == "Precludes" else raw), record))
        return out

    def link(self, r: dict):
        """A reason or a contrast between two clauses: ``(because REASON RESULT)`` / ``(although CONCESSION MAIN)``,
        each part the term of that clause's own claim, a denied part under ``not``; held no more firmly than the
        less firm part."""
        h, main, sub = r["term"]
        try:
            if self.is_question:
                raise Kept("a relation between clauses inside a question has no form yet")
            parts = []
            for s in (main, sub):
                s = self.target(s)
                if s not in self.claim_of:
                    raise Kept(f"{h} to a clause that has no claim of its own")
                term, strength = self.claim_of[s]
                parts.append((["not", term] if strength < MIDDLE else term, max(strength, round(1.0 - strength, 3))))
            (m, ms), (s, ss) = parts
            if m == s:
                raise Kept(f"{h} between two events of one claim has no form yet")
            term = ["because", s, m] if h in BECAUSE_SUB else ["because", m, s] if h in BECAUSE_MAIN else \
                ["although", s, m] if h in ALTHOUGH_SUB else ["although", m, s]
            self.propose(term, [r], min(firmness(r["truth"][0]), ms, ss), self.env())
        except Kept as why:
            self.keep([r], str(why))

    def choice(self, groups: list, scope):
        """A choice question: one asking over its alternatives."""
        env, recs = self.env(), [r for g in groups for r in g["recs"]]
        try:
            if any(scope(r) for r in recs):
                raise Kept("a choice between scoped clauses has no form yet")
            terms = [self.clause([r["term"] for r in g["recs"]], env) for g in groups]
            self.propose(["asks", self.speaker, ["or", *terms]], recs, PLAIN, env)
        except Kept as why:
            self.keep(recs, str(why))

    def request(self, over, env):
        """A command: the requesting, its act the addressee's."""
        you = self.addressee or ["unresolved", Str("you")]

        def acted(term):
            if isinstance(term, list) and term[0] == "not" and len(term) == 2:
                return ["not", acted(term[1])]
            if isinstance(term, list) and term[0] == "exists" and len(term[1]) >= 1:
                v, body = term[1][0], term[2]
                conj = body[1:] if body[0] == "and" else [body]
                if not any(c[0] == "agent" and c[1] == v for c in conj):
                    conj = conj[:1] + [["agent", v, you]] + conj[1:]
                return ["exists", term[1], ["and", *conj]]
            return term
        return ["requests", self.speaker, acted(self.clause([over], env))]


def proposals(item: dict, catalog: dict | None = None, *, speaker: str, utterance_time: str, text: str | None = None,
              addressee: str | None = None, bindings: dict | None = None, mode: str | None = None,
              notes: list | None = None) -> dict:
    """A parse's instances as claim proposals (the module doc). ``mode`` (else ``item["mode"]``; ``default`` when
    neither says): ``improvise`` for a parse made in that mode — the templates the reply declared itself
    (``item["templates"]``) are read with the catalog, what the emitter cannot write is left out and reported
    (``left_out`` in the result: ``tmpl.partial``), a head this module has no form for goes out under its own
    name, marked, and the parser's notes and the reply's own templates go with what is written from them (the module
    doc: improvised). ``notes``: the parser's notes when they have been taken out of the instances (a run record's
    ``improvised``; else ``item["improvised"]`` when it is such a list); a note still on an instance is read there.
    Raises ``EmitError`` on a parse the emitter refuses (in the improvise mode: a question it cannot write, a
    problem of no single piece)."""
    if catalog is None:
        catalog = CAT.load()
    improvise = (mode or item.get("mode") or "default") == "improvise"
    left: list = []
    if improvise:
        given = notes if notes is not None else item.get("improvised")
        noted = MK.notes_of(item.get("instances"), given if isinstance(given, list) else None)
        insts = [{k: v for k, v in r.items() if k != "improvised"} if isinstance(r, dict) else r for r in item.get("instances") or []]
        catalog, _problems, imagined = IM.catalog_for(item, catalog)
        _emitted, left, stated = P.emit({**item, "instances": insts}, catalog, unread=P.unread_templates(item.get("templates"), imagined))
        item = {**item, "instances": stated}
    res, em = E.run_emitter(item, catalog, well_formed_only=not improvise)   # that mode's statements: as they come
    out = _Clerk(res, em, speaker=speaker, utterance_time=utterance_time, text=text if text is not None else item.get("text"),
                 addressee=addressee, bindings=bindings, improvise=improvise).run()
    if improvise:                                             # what the parser said of its own parse, as fields (tmpl.marks)
        marks, loose = MK.of_statements(res["records"], res.get("holds"), stated, noted, IM.public(imagined))
        for detail in out["detail"]:
            detail.update(MK.together(marks, detail["records"]))
        for bucket in ("folded", "kept", "not_carried"):
            out[bucket] = [{**x, **marks[x["record"]]} if x.get("record") in marks else x for x in out[bucket]]
        out["left_out"], out["notes_without_statement"] = MK.on_left_out(left, loose)
    return out
