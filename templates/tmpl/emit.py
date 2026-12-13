"""Generic emitter: template instances -> statements, driven by the catalog's ``emits`` shapes.

Nothing template-specific lives here.  A template file declares what its instances mint
(``mints``), the shapes it emits (``emits``), and the substrate class of each slot; this module
interprets those declarations.  Same instances in, byte-identical statements out: no clock,
no randomness, no set iteration reaching the output.  A statement is written once per item: a
shape that would state again, at the same truth value, what an earlier shape stated adds nothing.

Instances.  An item is ``{"id": …, "instances": [...], "unmapped": [...]}``; an instance is
``{"t": <template id>, "id": <label>, <slot>: <value>, …}`` — every instance has an id and may carry a ``span`` (the words of the text it is built from: provenance the emitter ignores).  A
filler value is a reference ``"@<label>"`` to another instance, a bare lemma, a number or a
string.  A ``refs`` slot holds a list of references to instances whose atoms the shape SCOPES
OVER (negation, modality, sealed complements): those instances' atoms are rendered inside the
shape, as one atom or an ``(And …)`` bundle, and are not emitted on their own.

A ``refs`` slot may carry ``consumes: false`` (the referenced instances' atoms are ALSO emitted
on their own: a rule that restates a predication per member), ``bind: <filler slot>`` (inside
this slot's bundle the symbol of the instance that filler names becomes the variable ``$x``, which the
template's own shapes write for it — the next free name, in the bundle and in those shapes, when the
bundle stands inside another such bundle: ``member_variables``)
and ``skolemize: true`` (inside the bundle every event symbol minted by a rendered instance
becomes the skolem function ``(sk_<stem> $x)``: each member has its own event). A template with
``distributed: members_only`` (a measure) is the exception to ``consumes: false``: named by such a
rule slot, its instance is rendered in the rule alone — a figure said of each member is not the
group's total.

Shapes.  ``@id`` is the symbol minted for the instance; ``{slot}`` substitutes the filler (the
minted symbol of a referenced instance, the lemma, the number, the quoted string, or the bundle
of a ``refs`` slot); ``"{slot}"`` inside quotes substitutes into the string.  ``if_filled``
emits the shape only when the slot is present, ``each`` emits one statement per element of a
list slot (``{slot}`` then stands for the element; over a ``refs`` slot the elements are the
conjuncts of the scoped bundle, so a sealed clause can also be stated flat), ``when`` tests
slot values with ``slot == value`` / ``slot != value`` clauses joined by ``and`` / ``or``
(case-insensitive, so ``factive == true`` tests a boolean) or a ``slot in name`` test against a
list of the template's ``lexicon`` (a fact about the words, applied here, never judged by the
parser), ``project: true`` emits the shape
at the top level whatever scope the instance sits in (a presupposition projects through
negation), ``resolves: <slot>`` on such a shape makes it the resolution of a slot that holds a word (the unit a
measure leaves out): a question is asked with the shape's ``if_filled`` word in that slot, at the shape's strength
(``tmpl.query``; the emitter itself does nothing with the key), ``if_stative`` / ``unless_stative: <refs slot>`` emit the shape only when every instance
the slot names is (or is not) a STATE predication — a template that mints its state on demand: a
copular, a locative, a degree … (a continuation of a state, remained closed, is marked apart from a
phase of an action, kept reading) —, and ``within: <refs slot>`` renders the shape INSIDE that slot's bundle, under the
same variable / skolem substitution as the bundle (a rule over occasions adds ``(Time
(sk_swim $t) $t)`` to its consequent); in such a shape a refs-slot placeholder stands for the
symbol of the first instance the slot names, not for the bundle.

A refs slot with ``as_variable: true`` names a predication whose EVENT becomes the bound
variable ``$e`` wherever the scope instance renders it, and whose non-rigid participants (an
indefinite object) become variables too; ``{slot|own}`` renders that predication's own atoms
and its participants' (the restrictor of a rule over the clause's events: ``(And (Member $e
arrive) (Agent $e sk_teodor_1))``), ``{slot|attachments}`` renders its attachments, skolemized
over ``$e`` (the nuclear scope: ``(And (Time $e (sk_time $e)) (Hour (sk_time $e) 12))``), and
``{slot|whole}`` renders both in one bundle: the antecedent of a rule whose consequent is another
clause, where the clause's place, time or manner says WHICH events the rule is about (``(And
(Member $e sing) (Agent $e sk_choir_1) (Location $e $x) (Member $x barn))``). There — and in
every bundle but ``|own`` and ``|attachments`` — what the attachments bring in (a time of their
own, an indefinite place or instrument) is a variable like an indefinite participant: a singing
in a barn is a singing in any barn; a name, a definite and a named time stay constants.

A denied condition.  With ``through_denial: true`` on such a slot, a DENIAL the slot names — an instance whose shape
is ``(Not {slot})``: if Yusra does not sing, unless Yusra sings — stays where it is, and the clauses it denies are
the slot's variable clauses in its place: the denied event is ``$e`` inside the ``Not``, an indefinite that the
denial alone mentions is a variable there as well (does not sing in a barn: no singing in any barn), and the
consequence is a function of the event as in the positive rule — ``(Implication (Not (And (Member $e sing) (Agent $e
sk_yusra_1))) (And (Member (sk_leave $e) leave) (Agent (sk_leave $e) sk_lamine_1)))``, the premise that a stated denial
of such a clause meets. An indefinite of the denied clause that the rule mentions again (if a ferret does not eat,
Wren feeds it) is homed in the rule: its own statement stands in the condition beside the ``Not``, not under it. A
denial seals its clause's tense among the denied parts (did not sing: ``(Past sk_sing_1)``), so a denied clause that
leaves its tense open — the present — is written once more for each tense the slot lists (``denied_tenses: [past,
future]``): one more rule of the same record with the denied clause in that tense and everything else as written; a
variant that reads like a rule already written is not written twice. A denied state has no state to bind: it is the
flat atom under the ``Not`` in every rule of the record, and it takes no other tense. ``denial_when`` on the slot is a
condition on the instance's own slots under which the slot must name a denial (``word == unless``): a reply that
records the word and names the clause itself would be read as the opposite rule, and is refused with that reason.

Alternatives.  A ``refs`` slot with ``alternatives: true`` lists ALTERNATIVES (… or …): each instance it names is a
bundle of its own, never one conjunction with the others, and ``{slot|apart}`` renders one term per alternative,
spliced into its shape — ``(Or {options|apart})``.  When the alternatives are ONE PREDICATION BUT FOR ONE FILLER (the
same template, every slot equal but at most one participant: either Yusra or Lamine will mend the net; or nothing but
what is attached to each: paid by cheque or paid in coin) their event is ONE symbol, and what they share is one part: ``{slot|shared}``, under ``each``, states it — one statement per atom — and
``|apart`` is then what differs: ``(Member sk_mend_1 mend)``, ``(Patient sk_mend_1 sk_net_1)`` and ``(Future
sk_mend_1)`` beside ``(Or (Agent sk_mend_1 sk_yusra_1) (Agent sk_mend_1 sk_lamine_1))``.  The two writings say the same
— the event is a witness of this text alone, so a mending by Yusra or a mending by Lamine is one mending whose agent
is Yusra or Lamine — and the factored one states outright what the sentence is sure of.  Alternatives that are other
clauses stay whole, ``(Or (And …) (And …))``, and ``|shared`` is empty.  The slot may instead list the ATTACHMENTS OF
ONE HEAD (on Friday or on Saturday; by barge or by cart), the one place where a refs slot lists an attachment: the
instance that holds them then stands where they stood — rendered wherever the head is, inside a scope too — and none
of them is rendered with the head itself.  An indefinite that only one alternative mentions is stated inside it.

Taking back.  A ``refs`` slot with ``withdraws: true`` names what its instance TAKES BACK: a claim the text made
before — a predication, a scope over one, a rule, or ONE ATTACHMENT of a head (the time, the place: the one other
place where a refs slot lists an attachment).  The slot may carry ``consumes_when: <condition on the instance's own
slots>``: it HOLDS what it names only while the condition is true (a resolution the parser is sure of) and otherwise
only points at it, and everything is then stated as it was.  What the slot holds is stated nowhere else, as under any
scope, and a shape of the instance may render it (a denial: ``(Not {target})``).  What NO shape renders is WITHDRAWN:
no statement is written from it, from its attachments, or from an indefinite that it alone mentions — the result
names those instances under ``withdrawn``, and they are not ``unstated``: nothing forgot them.  An attachment is taken
from its head, which stays as it is; of a presupposed referent that is the claim (the fair is on Thursday) only the
attachments that take it as an event are taken, as under a report.  A claim that something else holds — the content
of a report, a clause of a rule, an option of an alternative — is its holder's to state: the instance then takes
nothing and states nothing.  And taking back is the text's own doing: an instance with such a slot is never listed in
a scope (what somebody said, a condition); the emitter refuses that.  The result says what
happened under ``revisions``: per instance with such a slot ``{"inst", "slot", "names", "took", "untaken", "holds"}``
— what the slot names, what it took (none while its condition is false), what it could not take and why, and every
instance it holds with what it took.

A taking back that is itself taken back.  The slot may name an instance that takes back in its turn (that is not
true … forget that).  Three things follow, each from what the catalog declares.  (1) A list slot of the template
marked ``in_place_of: <the slot>`` names what stands IN THE PLACE of what the slot took (a correction's own clause):
taken back by an instance that writes nothing of it, the instance goes together with what it had put in place.
(2) The slot's ``restores_when: <condition on the instance's own slots>``: while it is true and no shape of the
instance writes the slot (a withdrawal: nothing is put in the place of what it takes), an instance it takes back
is UNDONE — it takes nothing back any more, and what it had taken stands as it stood (its entry under
``revisions`` says ``undone_by``, the taker's says ``undoes``) — and so is an instance ALL of whose in-place
instances it takes back: taking back what a correction stated takes the correction back, whichever of the two the
slot names.  The taking is computed to a fixed point, so that undoing what had undone a taking puts that taking
back.  (3) A shape that writes the slot (a denial) needs something to write: over an instance that takes back and
writes no statement of its own — a withdrawal, a correction, one that took nothing — the instance takes nothing and
states nothing (``untaken``), never a statement over nothing.

A claim taken back twice.  What an instance took back is in its hold: a later instance that names the same claim
takes nothing (``untaken``).  One case of that is no fault.  The earlier instance put nothing in the claim's place —
a denial holds it in its own statement, a withdrawal wrote nothing — and the later one states a claim there (its
``in_place_of`` slot is filled: that is untrue … in fact she left): nothing is left to take back, and what the two
sentences wrote stands side by side.  Each ``untaken`` entry then names that earlier instance under ``already``.
Only when it holds of EVERY claim the instance names, and only while the place is empty: not after a correction,
whose own claim would go on standing beside the later one; not when the earlier instance is itself in a hold (a
denial that was denied states the claim) or brought a claim back (it undid a taking); nor for an instance that
puts nothing in place (a second bare denial or withdrawal of the claim cannot be told from one that meant the
earlier instance). Those stay plain ``untaken``.

Narrowing.  A template may declare ``narrowing: {class, scale, subject, props, within}`` (slot
names): the class an instance compares its subject within is narrowed by the description its
noun phrase gives — the subject witness's own ``props`` and ``possessor``, the instance's
``props``, and each instance its ``within`` list names (a locative, a postmodifier, a part-whole
whose atom describes the subject).  ``predicated`` names a slot that is true when the instance is
predicated of its subject (the town is the largest walled town): the subject's own phrase then
says which thing is compared and narrows nothing.  The program builds the COMPARISON CLASS as a term from that
description, the restrictions in a fixed order — ``(Narrow city (LocatedIn sk_scotland_1))``,
``(Narrow album (And (Member studio) (Possession sk_ottoline_1)))`` — so every text that says
the same gets the same term, a pronoun replaced by its certain antecedent.  ``{class|narrowed}``
renders that term (the class itself when nothing narrows it, the ordering when there is no
class), ``{scale|narrowed}`` the term when the ordering is the counted class itself,
``{class|narrowing}`` the body over ``$y`` of the rule that defines the members (the class, then
each restriction), and ``if_narrowed: true`` emits a shape only for a narrowed instance (once per
text and term), ``defined`` only when the rule exists, ``opaque`` only when it cannot.  A
relational noun's relatum in ``within`` (a state the subject bears) is ``(Relation mayor
sk_calderwick_1)``, shown by the state itself, ``(Member $s mayor) (Bearer $s $y) (Theme $s
sk_calderwick_1)`` — no class atom on the member, since the relation shows it; a copular relative
clause is the property it states, ``(Member broken)``; an eventive one is ``(Event weave Patient
(Agent sk_lamine_1))`` — its verb, the subject's role and the other participants, an indefinite as
``(Some loom)`` — shown by ``(Member $e weave) (Patient $e $y) (Agent $e sk_lamine_1)``; a time instance
whose template declares a ``period`` (slot -> head) is ``(Within (Century 19))``, which no atom
of another member shows: such a class has no rule, its subject's membership is stated instead.

Nouns before nouns.  A lemma slot may declare ``narrowed_by: <list slot>``: the nouns, names and
years the text puts before that noun (a harbour pilot, a Calderwick quilt, a 1904 almanac).
``{slot|mod}`` renders the class they narrow, ``(Narrow pilot (Mod harbour))`` — several in an
And in a fixed order, a name as its symbol, a time by its description ``(Mod (Year 1904))`` —
or the class itself when nothing modifies it (a bare-lemma filler too, its adjectives in a list with
``restriction: Member`` as ``(Member flowering)``); a shape with ``with_head: <slot>`` is emitted
again with the class alone, so a harbour pilot is a pilot too. The term is the comparison
class's: a superlative over a modified noun narrows by the same ``(Mod …)`` restrictions, and a
class narrowed by its nouns alone needs no rule (its members say so themselves). ``{slot|opt}``
drops its position when the slot is empty: one shape for (Between x a) and (Between x a b).

Symbols.  A template that ``mints`` a symbol says its class and how it is named:
``symbol: name`` derives the symbol from the ``name`` slot (``"Ilse Varga"`` -> ``ilse_varga``,
duplicates numbered), otherwise a witness ``sk_<stem>_<n>`` whose stem is the ``stem`` slot's value, or the
``literal`` word (``literal: group`` -> ``sk_group_n``), else ``verb``, else ``kind``, else the
template id, numbered per stem in instance order.  A filler slot with ``when_empty: {stem, like}`` that an
instance leaves empty is filled by the program with an unknown of that instance's own, ``sk_<stem>_<n>`` (a
comparison with no stated standard: ``sk_standard_1``), declared with the kind of the ``like`` slot's filler; it is
no instance's symbol, so nothing can name it, and ``unknowns`` maps ``(instance, slot)`` to it.

Homes.  An instance's own atoms are emitted at the top level unless every instance that
mentions it sits inside one scope; then they are emitted inside that scope (an indefinite
witness under negation is existentially bound there).  Symbols named from a name are rigid and
stay at the top level, and so is any instance whose template lists ``presupposed`` slots when
one of them is filled (a definite or possessed witness exists whatever scope mentions it).

Constraints.  A template may declare ``one_of: [[a, b], …]``: exactly one slot of each group
must be filled (a message that is a thing or a clause).

Truth values.  Every statement carries ``(STV 1.0 0.99)`` unless the template declares
``truth: {strength: [<clause>, …], confidence: [<clause>, …]}``; each list is tried in order
and a clause is either a number (the default) or ``{slot: <name>, values: {<value>: <number>}}``
(the instance's own slot) or ``{from: <refs slot>, slot: <name>, values: …}`` (the first
referenced instance whose slot has a listed value).  A shape may carry its own ``stv: [s, c]``,
which overrides the instance's truth value for that statement (a surface record beside a rule),
or its own ``truth:`` in the same grammar when its strength follows a slot (a link stated beside
a fact: the unit a measure is understood in).

Variables.  ``mints: {variable: true}`` mints ``$x``, ``$y``, ``$z`` … in instance order: the
range of a quantified rule (from ``$y`` when the reply holds a distribution, whose member is ``$x``; a rule
nested with a distribution leaves ``$x`` to it in the same way: ``member_variable``; a distribution rendered inside
another's bundle takes the first name that no range and no distribution around it has: ``member_variables``).  ``skolemize: true`` on a ``refs`` slot replaces, inside that slot's
bundle, every non-rigid minted symbol (an event, an indefinite witness or group) by a skolem
function of the variables in scope — the bound variable of ``bind`` and the variables of the
ranges the instance references — so each instance of the range gets its own event and its own
dependent indefinite, while names and presupposed referents stay constants.

Declarations.  Every minted symbol is declared with its class, every bare filler with its slot's
class, every lemma with ``Class``; ``Entity`` / ``Event`` / ``TimeTerm`` also declare
``Instance``.

Questions.  A template of family ``question`` marks the item as a question (one at most per item), and a template
whose ``mints`` says ``asked: true`` is an ASKED referent (a wh-word: the thing the question asks for); asked
referents appear only in a question.  An asked referent may also fill a LEMMA slot, as a reference (``"relation":
"@w1"``: the question asks for the class, the relation, the verb); every other lemma slot holds a word.  The emitter
renders a question's instances like a statement's — the question's literal content, which ``tmpl.query`` turns into a
query — and declares an asked referent in a lemma slot with that slot's class.  An asked referent may fill a NUMBER
slot the same way (``"count": "@w1"``: how many); in a slot marked ``asked_apart: <part>`` (a measure's unit beside
its magnitude: how much, how long) it is rendered as ``<symbol>_<part>``, a variable of its own in the query, so the
amount and its unit are two answers.  AN ASKED WORD INSIDE A CLAUSE SOMEONE HOLDS, ASKS OR IS TOLD — a refs slot that a
shape renders as ``{slot|asked}`` (an attitude's ``question``: knows who fed the ferret) — belongs to that clause,
whatever the item is: it needs no question instance, and its symbol is a variable (``$who``).  It stands at the top of
its question, outside every scope inside it (knows which badger did not escape: of badgers), with its own atoms, and
``{slot|asked}`` writes the clause as ``(Question $who P)``, the term that binds it (one term a word; a unit
answered apart is a word of its own) — or as ``(Whether P)`` when the clause holds no asked word.  The innermost such
clause that reaches a word owns it (knows who asked what Pieter sold).  A ``lexicon`` test on a slot holding
an asked word has no word to look up: it fails, unless the emitter is built with ``unknown_lexicon=True`` (every list
then holds it); ``tmpl.query`` reads both outcomes.

Records and lowering.  The emitter decides WHAT is stated; a LOWERING decides how one consumer writes it:
``tmpl.lower_pettachainer`` for the engine, ``tmpl.lower_clerk`` for an intake of claims, over the term syntax
of ``tmpl.lower``.  ``emit`` returns the RECORDS — per statement ``{"name", "term", "truth": [s, c], "owner", "inst"}``,
the term a tree of heads, symbols, ``$`` variables, numbers and ``Str`` literals — and the symbols' types
as DATA (``types``: symbol → classes; ``functions``: a skolem function's stem, arity and classes), and,
for the callers that read text, the same in the emitter's own NOTATION (``tmpl.lower``) under the keys
``statements``, ``declarations`` and ``detail``; ``unstated`` lists the instances that reached no statement (held by a
scope, a rule or a head whose shape does not render them): empty unless a shape leaves something out;
``dropped_truth`` lists the truth values that reached no statement (an instance with a strength of its own — a
rule over "no …", "never", a weak norm — rendered inside a holder whose statement has another truth value:
``dropped_truth`` below); ``holds`` says, for a statement written from more instances than its own (``inst``),
which (statement name → their ids; a statement of one instance is not listed): the instances rendered INSIDE it — a
scope's clauses, a rule's range, an attachment under its head; a hedged clause, whose conjuncts are each a statement —,
a time written as the description of a noun or of a comparison class, an instance that states the same statement
again, and an instance no statement is written from, in the statements that name its symbol (a pronoun without
gender, a time named by a word). A negation, a modal and a rule have no symbol, so no statement names the one written
inside it: whoever says something of an INSTANCE (the parser's note on one, ``tmpl.marks``) finds its statements
here.  Another consumer's syntax is a lowering of its own, never a branch here.

Truth values inside a term.  A truth value exists on a statement only, and a statement's is its own instance's. So a
RULE whose strength is a denial (below ``DENIAL_BELOW``: no, few, never) is written, inside a statement that does not
have its truth value — a report's or a belief's content, a condition, a clause a reply's own template holds —, with
the denial in the term: ``(Implication A (Not B))``, the same claim for "no" as the rule at strength 0, and the term a
rule over a negation always had. At the top level the rule stays the positive term at its own strength, and a
negation or a modal over one clause passes that strength upward as before. A clause that a ``project: true`` shape
states at the top level (a factive's) is stated there at ITS OWN truth value, as the clause alone would be
(``stated_term``, ``keeps_truth``).
"""
from __future__ import annotations

import re
import unicodedata

from . import catalog as CAT
from . import lower as NOTATION
from . import wellformed as WF
from .lower import Str, fmt_num, render  # noqa: F401  (the term syntax, shared by the lowerings; re-exported)

DEFAULT_STV = (1.0, 0.99)
#: A strength below this is a DENIAL (no, none, few, never, seldom, rarely, unlikely): the statement says that its
#: term does not hold. Inside another statement's term there is no strength, so a rule is written there with the
#: denial in the term (``_Emitter.stated_term``); ``validate`` fails a reply whose denial is in no statement.
DENIAL_BELOW = 0.5
VARIABLES = ["$x", "$y", "$z", "$u", "$v", "$w"]
INSTANCE_SUBTYPES = ("Entity", "Event", "TimeTerm", "Statement", "Context")

_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')


class EmitError(Exception):
    """A reply the emitter cannot write. ``args[0]``: the problems, as text. ``pieces``: for each problem the piece
    of the reply it is about, as far as the emitter knows it — ``{"index", "id", "slot", "entry", "detail"}``: the
    instance's place in the list and its id, the slot, the entry of a list slot or the slot's value — for a caller
    that goes on without that piece (``tmpl.partial``, the improvise mode). A problem of no single piece (a scope
    cycle) has ``detail`` alone."""

    def __init__(self, problems, pieces=None):
        super().__init__(problems)
        first = problems[0] if isinstance(problems, list) and problems else str(problems)
        self.pieces = [{**p, "detail": p.get("detail", first)} for p in (pieces or [])]


class _Problems(list):
    """The problems a check finds, each with the piece the check was on (``at``) when it found it."""

    def __init__(self):
        super().__init__()
        self.at: dict = {}
        self.pieces: dict = {}                               # problem text -> the piece

    def append(self, text):
        super().append(text)
        self.pieces.setdefault(text, dict(self.at))


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------


def is_ref(v) -> bool:
    return isinstance(v, str) and v.startswith("@") and len(v) > 1


def slug(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "x"


def parse_shape(atom: str):
    toks = _TOKEN.findall(atom)
    pos = 0

    def read():
        nonlocal pos
        tok = toks[pos]
        pos += 1
        if tok == "(":
            items = []
            while toks[pos] != ")":
                items.append(read())
            pos += 1
            return items
        return tok

    expr = read()
    if pos != len(toks):
        raise EmitError(f"bad shape: {atom}")
    return expr


class Phrase(str):
    """The slot that holds the noun of a phrase narrowing a class (``restriction_head``): a narrower that is no word
    of a list."""


def holds(cond: str, inst: dict, lists: dict | None = None) -> bool:
    """``slot == value`` clauses joined by ``and`` / ``or`` (``or`` binds loosest); ``slot in
    name`` / ``slot not in name`` tests the slot's value against a list of the template's
    ``lexicon`` (``lists``), case-insensitively."""
    def clause(c: str) -> bool:
        c = c.strip()
        neg = c.startswith("not ")
        if neg:
            c = c[4:].strip()
        if "!=" in c:
            k, v = [x.strip() for x in c.split("!=", 1)]
            res = str(inst.get(k)).lower() != v.lower()
        elif "==" in c:
            k, v = [x.strip() for x in c.split("==", 1)]
            res = str(inst.get(k)).lower() == v.lower()
        elif " not in " in c or " in " in c:
            k, name = [x.strip() for x in re.split(r" not in | in ", c, 1)]
            member = str(inst.get(k)).lower() in {str(x).lower() for x in (lists or {}).get(name, [])}
            res = (not member) if " not in " in c else member
        else:
            res = inst.get(c) not in (None, False, [], "")
        return (not res) if neg else res

    return any(all(clause(c) for c in part.split(" and ")) for part in cond.split(" or "))


def consumes(spec: dict, inst: dict, lists: dict | None = None) -> bool:
    """Does a refs slot HOLD what it names, for this instance? A refs slot does, unless it says ``consumes: false``,
    or its ``consumes_when`` condition on the instance's own slots is false: it then only names it."""
    if spec.get("type") != "refs" or spec.get("consumes", True) is False:
        return False
    cond = spec.get("consumes_when")
    return not cond or holds(str(cond), inst, lists)


# --------------------------------------------------------------------------
# the emitter
# --------------------------------------------------------------------------


OMIT = object()          # an empty {slot|opt}: the position is dropped from its term


class _Splice(list):
    """The terms of a ``{slot|apart}``: each becomes a part of the term the placeholder stands in."""

MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def reference_fields(reference_time) -> dict:
    """Calendar fields of an ISO ``YYYY-MM-DD`` or ``YYYY-MM-DDTHH:MM`` reference time, for the anchor."""
    if not reference_time:
        return {}
    import datetime
    text = str(reference_time).strip()
    try:
        if "T" in text:
            dt = datetime.datetime.fromisoformat(text)
            d, clock = dt.date(), (dt.hour, dt.minute)
        else:
            d, clock = datetime.date.fromisoformat(text), None
    except ValueError as exc:
        raise EmitError([f"reference_time {reference_time!r} is not an ISO date (YYYY-MM-DD[THH:MM]): {exc}"])
    out = {"year": d.year, "month": MONTHS[d.month - 1], "day": d.day, "weekday": WEEKDAYS[d.weekday()]}
    if clock:
        out["hour"], out["minute"] = clock
    return out


def named_in(r: dict, catalog: dict) -> list[str]:
    """The instances an instance names in its slots."""
    out = []
    for sname in (catalog.get(r.get("t")) or {}).get("slots") or {}:
        v = r.get(sname)
        out.extend(x[1:] for x in (v if isinstance(v, list) else [v]) if isinstance(x, str) and is_ref(x))
    return out


def embedded_asked(insts: list, catalog: dict) -> tuple[dict, dict]:
    """The asked words that stand inside a clause which an instance lists in a slot rendered ``{slot|asked}`` (what
    someone knows, wonders, asks or is told): ``(asked instance -> that instance, that instance -> the ids its
    question lists)``. The clause reaches what its instances name and what attaches to them (knows WHERE Lamine
    lives: the place of the living), and an asked word that itself names something of the clause (knows WHY Teodor
    left: the reason of the leaving). Of two such clauses, one inside the other, the inner one owns the word. The
    words come back with those of an outer question first (the emitter names them in that order, whatever order a
    reply lists them in). It reads the instances as they come: a malformed one is skipped here and reported by the
    emitter's check."""
    insts = [r for r in insts if isinstance(r, dict) and isinstance(r.get("id"), str) and isinstance(r.get("t"), str)
             and r["t"] in catalog]
    by_id = {r["id"]: r for r in insts}
    asked = {r["id"] for r in insts if (catalog[r["t"]].get("mints") or {}).get("asked")}
    if not asked:
        return {}, {}
    hangs: dict[str, list[str]] = {}
    for r in insts:
        for sname, spec in (catalog[r["t"]].get("slots") or {}).items():
            if spec.get("type") == "filler" and spec.get("attaches") and isinstance(r.get(sname), str) and is_ref(r[sname]):
                hangs.setdefault(r[sname][1:], []).append(r["id"])
    owner: dict[str, tuple] = {}
    clauses: dict[str, list] = {}
    reached: dict[str, int] = {}                             # an asked word -> how many such clauses reach it (its depth)
    for host in insts:
        asking = {m.group(1) for e in catalog[host["t"]].get("emits") or [] if isinstance(e, dict)
                  for m in CAT._PLACEHOLDER.finditer(str(e.get("atom") or "")) if m.group(2) == "asked"}
        for sname in sorted(asking):
            clause = host.get(sname)
            todo = [x[1:] for x in clause if isinstance(x, str) and is_ref(x)] if isinstance(clause, list) else []
            listed, seen = list(todo), []
            while todo:
                i = todo.pop(0)
                if i in seen or i == host["id"] or i not in by_id:
                    continue
                seen.append(i)
                todo.extend(named_in(by_id[i], catalog))
                todo.extend(hangs.get(i, []))
                if not todo:                                 # … and the asked words that name what was reached
                    todo.extend(w for w in sorted(asked) if w not in seen and any(x in seen for x in named_in(by_id[w], catalog)))
            for i in seen:
                if i in asked:
                    reached[i] = reached.get(i, 0) + 1
                if i in asked and (i not in owner or len(seen) < owner[i][0]):
                    owner[i] = (len(seen), host["id"])
                    clauses[host["id"]] = listed
    place = {r["id"]: n for n, r in enumerate(insts)}
    return {w: owner[w][1] for w in sorted(owner, key=lambda w: (reached[w], place[w]))}, clauses


def rigid(r: dict, t: dict) -> bool:
    """A referent that is never scoped or skolemized: a symbol taken from a filled slot (a named
    time), a variable, or a presupposed slot filled (a name, a definite, a possessed witness)."""
    m = t.get("mints") or {}
    sym_slot = m.get("symbol")
    return (bool(sym_slot) and r.get(sym_slot) not in (None, "", [])) or bool(m.get("variable")) or \
        any(r.get(s) not in (None, False, [], "") for s in t.get("presupposed") or [])


_LEXICON_TEST = re.compile(r"([a-z_0-9]+)\s+(?:not\s+)?in\s+[a-z_]+")


class _Emitter:
    def __init__(self, item: dict, catalog: dict, unknown_lexicon: bool | None = None, well_formed_only: bool = True):
        self.unknown_lexicon = unknown_lexicon           # a lexicon test on an asked word: True puts it in every list
        self.well_formed_only = well_formed_only         # False (the improvise mode): a statement that is not well formed is
                                                         # written as it comes, for the type check to report (``tmpl.wellformed``)
        self.pending_within: list = []
        self.bare: set = set()                           # (instance, slot) pairs rendered with the class alone (a twin)
        self.mod_pick: dict = {}                         # (instance, slot) -> the one modifier a pass renders
        self.antecedent: dict = {}                       # a mention's symbol -> its certain antecedent's
        self.state_mode = 0                             # > 0 while a `states: true` shape renders: on-demand predications are state binders / state functions
        self.retensed: dict[str, str] = {}              # while a rule is written once more in a tense (denied_tenses): a denied clause -> that tense
        self._denied_flat: set | None = None            # the flat predications a rule's through_denial slot denies (denied_flat)
        self._member_variables: dict | None = None      # each distribution's member variable (member_variables)
        self.item, self.cat = item, catalog
        self.insts = [dict(r) if isinstance(r, dict) else r for r in (item.get("instances") or [])]   # never mutate the caller's records
        self.by_id = {r["id"]: r for r in self.insts if "id" in r}
        self.sym: dict[str, str] = {}
        self.out: list[dict] = []
        self.types: dict[str, set] = {}
        self.sk_functions: dict[tuple, str] = {}        # (stem, arity) -> the class of the skolemized symbol
        self._names: dict[str, int] = {}
        self._written: set[tuple] = set()               # (statement, strength, confidence) already in the output
        self.head_of: dict[str, str] = {}               # attachment instance -> the instance it attaches to
        self.carried_by: dict[str, str] = carried(self.insts, self.cat)   # a carried instance -> the attachment that names it
        self.attachments_of: dict[str, list[str]] = {}  # head instance -> its attachments, in order
        self.alias: dict[str, str] = {}                 # an alternative that is the same predication as the first -> the first (one event)
        self.option_of: dict[str, str] = {}             # an attachment listed as an alternative -> the instance that lists it
        self._within_of: dict[str, list] = {}           # an instance of alternatives -> the outer scope's within terms it took, while its shapes render
        self.narrow: dict[str, dict] = {}               # instance -> its comparison class: {"term": …, "body": …}
        self.asked_parts: dict[str, tuple] = {}         # a part of an asked word answered apart (a measure's unit) -> (wh, part)
        self.embedded: dict[str, str] = {}              # an asked word inside a clause someone holds or asks -> the instance that lists the clause
        self.asked_clause: dict[str, list] = {}         # that instance -> the ids its question lists (the bundle its asked words are written in)
        self.stated: set = set()                        # the instances some shape was rendered for (run() starts it afresh)
        self._outer = None                              # the statement being rendered: (its instance, its shape), set by the outermost shapes_of
        self._inside = None                             # … and the instances rendered inside its term so far (``holds``)
        self._holds: dict = {}                          # id(a statement's term) -> those instances, until ``add`` takes the term
        self._record_of: dict = {}                      # (statement, strength, confidence) -> its record in ``out``
        self.narrowed_from: dict = {}                   # instance -> the periods its comparison class is described by
        self.taken: dict = {}                           # an instance that takes back -> the claims it took (compute_homes)
        self.undone: dict = {}                          # … whose own taking is undone -> the instance that took it back
        self.untaken: dict = {}                         # … -> the claims it could not take, with the reason
        self.withdrawn: list = []                       # the instances taken back and rendered nowhere (run)
        self.denial_written: set = set()                # the rules written with their denial in the term (stated_term)
        self.clause_truth: dict = {}                    # (a projecting instance, a rendered term) -> the truth value of the clause the term states

    # ---------------------------------------------------------------- questions
    def asked_part(self, ref, spec: dict) -> str | None:
        """The symbol of an asked word in a slot answered APART (``asked_apart: <part>``: a measure's unit beside its
        magnitude, one asked amount): the word's own symbol with the part's name, a variable of its own in the query."""
        part = spec.get("asked_apart")
        if not (part and is_ref(ref) and self.is_asked(ref[1:]) and ref[1:] in self.sym):
            return None
        s = f"{self.sym[ref[1:]]}_{part}"
        self.asked_parts[s] = (ref[1:], part)
        return s

    def is_asked(self, iid: str) -> bool:
        """An asked referent: the thing a question asks for (its template mints ``asked: true``)."""
        r = self.by_id.get(iid)
        return bool(r) and bool((self.cat.get(r.get("t")) or {}).get("mints", {}).get("asked"))

    def asked_term(self, inst: dict, slot: str, spec: dict):
        """A clause as WHAT IS ASKED (``{slot|asked}``): ``(Whether P)`` for a yes / no question; with asked words
        inside, ``(Question $w P)`` — each word a variable this term binds, one term a word, the first outermost; the
        unit of an asked amount (how long: ``$how_long_unit``) is bound right inside its amount."""
        body = self.bundle(inst.get(slot), inst["id"], spec, slot)
        words: list[str] = []
        for w, h in self.embedded.items():
            if h == inst["id"] and isinstance(self.sym.get(w), str):
                words.append(self.sym[w])
                words.extend(s for s, (iid, _part) in sorted(self.asked_parts.items()) if iid == w)
        if not words:
            return ["Whether", body]
        for v in reversed(words):
            body = ["Question", v, body]
        return body

    def lexicon_of(self, r: dict, t: dict):
        """The template's lexicon lists as this instance's tests read them: a slot holding an asked word is in no
        list, unless ``unknown_lexicon`` is True, when every list holds it."""
        lists = t.get("lexicon")
        if not self.unknown_lexicon or not lists:
            return lists
        asked = [v for v in r.values() if is_ref(v) and self.is_asked(v[1:])]
        return {name: list(vals) + asked for name, vals in lists.items()} if asked else lists

    def asks_lexicon(self) -> bool:
        """Some lexicon test (a shape's ``when``, a slot's ``only_when``) reads a slot that holds an asked word."""
        for r in self.insts:
            t = self.cat.get(r.get("t")) or {}
            if not t.get("lexicon"):
                continue
            tests = [e.get("when") or "" for e in t.get("emits") or []] + \
                    [sp.get("only_when") or "" for sp in (t.get("slots") or {}).values()]
            for cond in tests:
                for slot in _LEXICON_TEST.findall(cond):
                    v = r.get(slot)
                    if is_ref(v) and self.is_asked(v[1:]):
                        return True
        return False

    # ---------------------------------------------------------------- checks
    def check(self) -> list[str]:
        problems = _Problems()                               # each problem with its piece: ``problems.at`` as the check moves
        seen = set()
        questions = [r for r in self.insts if isinstance(r, dict) and (self.cat.get(r.get("t")) or {}).get("family") == "question"]
        if len(questions) > 1:
            problems.append(f"{len(questions)} question instances: a question TEXT has exactly one")
        for i, r in enumerate(self.insts):
            t = self.cat.get(r.get("t"))
            where = f"instance {i} ({r.get('t')})"
            piece = {"index": i, "id": r.get("id")}
            problems.at = piece
            if t is None:
                problems.append(f"{where}: unknown template")
                continue
            if "id" not in r:
                problems.append(f"{where}: every instance needs an id")
            elif r["id"] in seen:
                problems.append(f"{where}: duplicate id {r['id']}")
            else:
                seen.add(r["id"])
            if (t.get("mints") or {}).get("asked") and not questions and r.get("id") not in self.embedded:
                problems.append(f"{where}: an asked word belongs to a question, and this item has no question instance")
            for sname, spec in (t.get("slots") or {}).items():
                v = r.get(sname)
                problems.at = {**piece, "slot": sname}
                if v is None or v == [] or v == "":
                    if spec.get("required"):
                        problems.append(f"{where}: missing required slot {sname}")
                    continue
                if isinstance(v, bool) and spec["type"] != "bool":
                    problems.append(f"{where}: {sname}={v!r} is a boolean where a word is expected (an unquoted On / Off / Yes / No in YAML?)")
                    continue
                if spec["type"] == "lemma" and is_ref(v):        # a word, or the word a question asks for (any other
                    if v[1:] not in self.by_id:                  # reference here is the validator's lemma-reference lint)
                        problems.append(f"{where}: {sname} references unknown instance {v}")
                    continue
                if spec["type"] == "enum" and str(v) not in [str(x) for x in spec.get("values") or []]:
                    problems.append(f"{where}: {sname}={v!r} is not one of {spec.get('values')}")
                refs = v if spec["type"] == "refs" else [v] if spec["type"] == "filler" else []
                if spec["type"] == "filler" and spec.get("attaches") and not is_ref(v):
                    problems.append(f"{where}: {sname} must reference the instance it attaches to")
                if spec["type"] == "refs" and not isinstance(v, list):
                    problems.append(f"{where}: {sname} must be a list of references")
                    refs = []
                for ref in refs:
                    problems.at = {**piece, "slot": sname, "entry": ref}
                    if not is_ref(ref):
                        if spec["type"] == "refs":
                            problems.append(f"{where}: {sname} holds {ref!r}, not a reference")
                        continue
                    target = self.by_id.get(ref[1:])
                    if target is None:
                        problems.append(f"{where}: {sname} references unknown instance {ref}")
                    elif spec["type"] == "filler" and not (self.cat.get(target.get("t")) or {}).get("mints"):
                        problems.append(f"{where}: {sname} references {ref}, which mints no symbol")
                    elif spec["type"] == "refs" and target.get("id") in self.carried_by \
                            and not (spec.get("alternatives") or spec.get("withdraws")):
                        problems.append(f"{where}: {sname} lists {ref}, which @{self.carried_by[target['id']]} carries: it follows "
                                        f"that instance's event into a scope and is never listed in one (list the clause alone)")
                    elif spec["type"] == "filler" and spec.get("carries") and (
                            self.carried_by.get(ref[1:]) != r.get("id") or self.is_attachment(target)
                            or not ((self.cat.get(target.get("t")) or {}).get("mints") or {}).get("on_demand")):
                        problems.append(f"{where}: {sname} names {ref}, which must be a state predication of its own that nothing "
                                        f"else carries (what the subject or the object is: a copular or a degree instance)")
                    elif spec["type"] == "refs" and self.is_attachment(target):
                        # (alternatives may be the attachments of one head: below; a slot that takes back may take
                        # one attachment from its head)
                        if not (spec.get("alternatives") or spec.get("withdraws")):
                            problems.append(f"{where}: {sname} lists {ref}, an attachment, which follows its head into a scope and is never listed in one")
                    elif spec["type"] == "refs" and consumes(spec, r, self.lexicon_of(r, t)) and not spec.get("withdraws") \
                            and any(sp.get("withdraws") for sp in ((self.cat.get(target.get("t")) or {}).get("slots") or {}).values()):
                        problems.append(f"{where}: {sname} lists {ref}, which takes a claim of the text back: that is the text's own "
                                        f"doing, never the content of a scope (what somebody said, a condition, a denial)")
                    elif spec["type"] == "refs" and "Proposition" in str(spec.get("class", "")) \
                            and (self.cat.get(target.get("t")) or {}).get("family") == "referent" and not target.get("eventive") \
                            and not ((self.cat.get(target.get("t")) or {}).get("mints") or {}).get("variable") \
                            and self.is_rigid(ref[1:]):                        # an indefinite witness is an existential claim, sealed whole
                        problems.append(f"{where}: {sname} lists {ref}, a presupposed referent: the content is a predication, a scope operator, "
                                        f"an eventive witness whose place and time state the clause, or an indefinite witness whose existence is the claim")
                    elif self.well_formed_only and spec["type"] == "refs" and not spec.get("withdraws") \
                            and (self.cat.get(target.get("t")) or {}).get("family") == "referent" and target.get("eventive") \
                            and self.is_rigid(ref[1:]) and not self.said_of_event(ref[1:]):
                        # the clause would be an empty conjunction; said here by its slot, before the statement is made
                        # (a claim that is taken back has its own refusal: ``held_elsewhere``)
                        problems.append(f"{where}: {sname} lists {ref}, an event noun's referent standing as a clause, and nothing states that "
                                        f"clause: no time, place or phrase attaches to {ref} as its event")
            for sname, spec in (t.get("slots") or {}).items():
                v = r.get(sname)
                if spec["type"] == "refs" and spec.get("alternatives") and isinstance(v, list) and v:
                    problems.at = {**piece, "slot": sname}
                    listed = [x for x in v if is_ref(x)]
                    known = [self.by_id[x[1:]] for x in listed if x[1:] in self.by_id]
                    if len(v) < 2:
                        problems.append(f"{where}: {sname} lists one alternative: an alternative is between two or more")
                    elif len(set(listed)) != len(listed):
                        problems.append(f"{where}: {sname} lists the same instance twice: each alternative is an instance of its own")
                    attached = [x for x in known if self.is_attachment(x)]
                    if attached and (len(attached) != len(known) or len({self.attach_head(x) for x in attached}) != 1):
                        problems.append(f"{where}: {sname} lists attachments of different heads, or attachments beside clauses: "
                                        f"the alternatives are clauses, or the attachments of ONE head")
                    heads = {self.attach_head(x) for x in self.insts if isinstance(x, dict) and self.is_attachment(x)}
                    for k, one in enumerate(known):          # two that say the same: one template, every slot equal, nothing attached to either
                        for other in known[k + 1:]:
                            slots = (self.cat.get(one.get("t")) or {}).get("slots")   # (a template nobody knows: this check's other finding)
                            if slots and one.get("t") == other.get("t") and one["id"] != other["id"] and not {one["id"], other["id"]} & heads \
                                    and all(one.get(s) == other.get(s) for s, sp in slots.items() if sp["type"] != "id"):
                                problems.append(f"{where}: {sname} lists @{one['id']} and @{other['id']}, which say the same: "
                                                f"each alternative differs from the others")
                    for x in known:                          # stated nowhere else: another scope lists the alternative instance, not its options
                        for holder in self.insts:
                            if not isinstance(holder, dict) or holder is r or holder.get("id") is None:
                                continue
                            for s2, sp2 in ((self.cat.get(holder.get("t")) or {}).get("slots") or {}).items():
                                if consumes(sp2, holder, self.lexicon_of(holder, self.cat.get(holder.get("t")) or {})) \
                                        and "@" + x["id"] in (holder.get(s2) or []):
                                    problems.append(f"{where}: {sname} lists @{x['id']}, which {holder.get('t')} @{holder['id']} lists too: "
                                                    f"an alternative is stated nowhere else — list @{r.get('id')} there")
                if spec["type"] == "list" and spec.get("ids") and isinstance(v, list):   # a name or a year before a noun
                    members = t.get("made_of") == sname                                  # … or the members of a referent made of them
                    if members and len(v) < 2:
                        problems.append(f"{where}: {sname} lists {len(v)} instance: a referent made of its members has two or more")
                    for x in sorted({x for x in v if is_ref(x) and v.count(x) > 1}) if members else ():
                        problems.append(f"{where}: {sname} lists {x} more than once: each member once")
                    for x in v:
                        problems.at = {**piece, "slot": sname, "entry": x}
                        if not is_ref(x):
                            if members:
                                problems.append(f"{where}: {sname} holds {x!r}: a member is the id of its own instance, never a lemma")
                            continue
                        target = self.by_id.get(x[1:])
                        if target is None:
                            problems.append(f"{where}: {sname} references unknown instance {x}")
                        elif target.get("t") not in spec["ids"] and members:
                            problems.append(f"{where}: {sname} names {x}, a {target.get('t')} instance — a member is "
                                            f"an instance only of {', '.join(spec['ids'])}")
                        elif target.get("t") not in spec["ids"]:
                            problems.append(f"{where}: {sname} names {x}, a {target.get('t')} instance — a noun is its lemma; "
                                            f"an instance only of {', '.join(spec['ids'])}")
                problems.at = {**piece, "slot": sname}
                if spec.get("only_when") and v not in (None, "", []) and not holds(spec["only_when"], r, self.lexicon_of(r, t)):
                    problems.append(f"{where}: {sname} is filled only when {spec['only_when']}")
                if spec.get("denial_when") and isinstance(v, list) and holds(str(spec["denial_when"]), r, self.lexicon_of(r, t)) and not any(
                        is_ref(x) and self.denied_by(x[1:]) is not None for x in v):
                    problems.append(f"{where}: {sname} names a negation when {spec['denial_when']} — the negation instance over the "
                                    f"clause, never the clause itself")
                rh = spec.get("restriction_head")                 # a phrase that narrows a class: its noun here, its head there
                if rh and (v in (None, "")) != (r.get(rh) in (None, "")):
                    problems.append(f"{where}: {sname} and {rh} are the noun and the head of one phrase: both are filled, or neither")
                nb = spec.get("narrowed_by")
                alone = spec.get("stands_alone") or []           # narrowers whose own shapes take them with no base
                for lname in ([nb] if isinstance(nb, str) else nb or []):
                    if r.get(lname) not in (None, [], ""):
                        if v in (None, ""):
                            if lname not in alone:
                                problems.append(f"{where}: {lname} narrows {sname}, which is empty")
                        elif is_ref(v):
                            problems.append(f"{where}: {lname} narrows {sname}, which names {v} — a referent's words go on its own instance")
            for sname in r:
                problems.at = {**piece, "slot": sname}
                if sname not in ("t", "id", "span") and sname not in (t.get("slots") or {}):
                    problems.append(f"{where}: unknown slot {sname}")
            problems.at = piece
            for group in t.get("one_of") or []:
                filled = [s for s in group if r.get(s) not in (None, [], "")]
                if len(filled) != 1:
                    problems.append(f"{where}: exactly one of {', '.join(group)} must be filled ({len(filled)} are)")
            for group in t.get("any_of") or []:
                if not any(r.get(s) not in (None, [], "") for s in group):
                    problems.append(f"{where}: at least one of {', '.join(group)} must be filled")
            for group in t.get("at_most_one") or []:
                filled = [s for s in group if r.get(s) not in (None, [], "")]
                if len(filled) > 1:
                    problems.append(f"{where}: at most one of {', '.join(group)} may be filled ({len(filled)} are)")
        self.problem_pieces = problems.pieces
        problems.extend(self.scope_cycles())                 # of no single piece
        return list(dict.fromkeys(problems))

    def scope_cycles(self) -> list[str]:
        """A scope over itself, directly or through other scopes, could never be rendered — nor could an instance
        that is written inside itself: a scope writes its content and a head is written with its attachments
        (and an attachment with what it carries), so a clause listed by the very phrase that hangs on it has no
        end (``written``: the second graph)."""
        edges: dict[str, list[str]] = {}
        written: dict[str, list[str]] = {}
        for r in self.insts:
            t = self.cat.get(r.get("t"))
            if t is None or "id" not in r:
                continue
            for sname, spec in (t.get("slots") or {}).items():
                if spec["type"] == "refs" and isinstance(r.get(sname), list):
                    edges.setdefault(r["id"], []).extend(x[1:] for x in r[sname] if is_ref(x))
                    written.setdefault(r["id"], []).extend(x[1:] for x in r[sname] if is_ref(x))
                if spec["type"] == "filler" and spec.get("attaches") and is_ref(r.get(sname)):
                    edges.setdefault(r["id"], []).append(r[sname][1:])
                    written.setdefault(r[sname][1:], []).append(r["id"])
                if spec["type"] == "filler" and spec.get("carries") and is_ref(r.get(sname)):
                    written.setdefault(r["id"], []).append(r[sname][1:])
        problems, state = [], {}

        def visit(node, path):
            state[node] = "open"
            path.append(node)
            for nxt in edges.get(node, []):
                if state.get(nxt) == "open":
                    problems.append("scope cycle: " + " -> ".join(path[path.index(nxt):] + [nxt]))
                elif nxt not in state:
                    visit(nxt, path)
            path.pop()
            state[node] = "done"

        for node in edges:
            if node not in state:
                visit(node, [])
        found = {frozenset(p.split(": ", 1)[1].split(" -> ")) for p in problems}
        edges, state, first = written, {}, len(problems)     # … and the same walk over what is written inside what
        for node in list(edges):
            if node not in state:
                visit(node, [])
        return problems[:first] + [p for p in problems[first:] if frozenset(p.split(": ", 1)[1].split(" -> ")) not in found]

    # ---------------------------------------------------------------- symbols
    def demanded(self) -> set:
        """The instances some other instance names as an EVENT (a filler slot of class Event: a
        time's, a location's, a measure's, a relation's, a link's or a focus's) or quantifies over
        as one (a ``skolemize`` refs slot whose plain ``within`` shapes name the slot's symbol: a
        frequency's rule puts the episode of a state at the occasion's time — was often in the
        hall; a conditional's state shapes are its state rule's, handled apart), or names in a
        slot that takes a flat predication ``as_state`` (a comparison's side: had been in Aldmoor
        longer than Teodor). A template that
        mints ``on_demand`` gets its symbol only for these: a copular or locative predication is a
        flat atom until something attaches to it, and then also the state of that fact holding."""
        out = set()
        for r in self.insts:
            t = self.cat.get(r.get("t")) or {}
            for sname, spec in (t.get("slots") or {}).items():
                if spec["type"] == "filler" and ("Event" in str(spec.get("class", "")) or spec.get("as_state")) and is_ref(r.get(sname)):
                    out.add(r[sname][1:])
                elif spec["type"] == "refs" and spec.get("skolemize") and any(
                        e.get("within") == sname and not e.get("states") and re.search(r"\{%s\}" % re.escape(sname), e.get("atom") or "")
                        for e in t.get("emits") or []):
                    out.update(x[1:] for x in (r.get(sname) or []) if is_ref(x))
        return out

    def mint_stem(self, r: dict) -> str:
        """The stem a minting template gives an instance's symbol (sk_<stem>_n)."""
        m = self.cat[r["t"]].get("mints") or {}
        stem_slot = m.get("stem")
        stem = r.get(stem_slot) if stem_slot else m.get("literal") or r.get("verb") or r.get("class") or self.cat[r["t"]]["id"]
        if is_ref(stem) and self.is_asked(stem[1:]):      # the asked word of a question (What did Lamine do?): no word to name it by
            stem = "wh"
        return slug(stem)

    def all_stative(self, refs) -> bool:
        """Every instance a refs value names is a state predication (its template mints on demand)."""
        ids = [x[1:] for x in (refs or []) if is_ref(x) and x[1:] in self.by_id]
        return bool(ids) and all(self.is_on_demand(i) for i in ids)

    def is_on_demand(self, iid: str) -> bool:
        """A predication whose template mints its state only on demand (a copular, a locative, a degree …)."""
        return bool((self.cat[self.by_id[iid]["t"]].get("mints") or {}).get("on_demand"))

    def state_binders(self, iid: str) -> list[str]:
        """The on-demand predications a rule's state-variable slots (``as_variable`` / ``state_variable``
        refs) reference: the binders of its state rule; none, and the rule has no state rule."""
        r = self.by_id[iid]
        t = self.cat[r["t"]]
        return [x[1:] for sn, sp in (t.get("slots") or {}).items()
                if sp["type"] == "refs" and (sp.get("as_variable") or sp.get("state_variable"))
                for x in (r.get(sn) or []) if is_ref(x) and x[1:] in self.by_id and self.is_on_demand(x[1:])]

    def denied_by(self, iid: str) -> list[str] | None:
        """The instances a DENIAL denies — an instance whose own shape is ``(Not {slot})`` over a refs slot: the ids
        that slot names. ``None`` for any other instance."""
        r = self.by_id.get(iid)
        if r is None:
            return None
        t = self.cat.get(r.get("t")) or {}             # (an instance of no template is no denial)
        for e in t.get("emits") or []:
            m = re.fullmatch(r"\(Not \{([a-z_0-9]+)\}\)", str(e.get("atom") or "").strip())
            if m and ((t.get("slots") or {}).get(m.group(1)) or {}).get("type") == "refs":
                return [x[1:] for x in r.get(m.group(1)) or [] if is_ref(x)]
        return None

    def condition_clauses(self, scope_iid: str, sname: str) -> list[tuple[str, str | None]]:
        """The clauses a rule's variable slot stands for, each with the denial it is read through (or ``None``): the
        instances the slot names and — on a ``through_denial`` slot — in the place of a denial it names, the clauses
        that denial denies (if Yusra does not sing: the singing)."""
        inst = self.by_id[scope_iid]
        sp = self.cat[inst["t"]]["slots"][sname]
        out: list[tuple[str, str | None]] = []
        for ref in inst.get(sname) or []:
            if not is_ref(ref):
                continue
            denied = self.denied_by(ref[1:]) if sp.get("through_denial") else None
            if denied is None:
                out.append((ref[1:], None))
            else:
                out.extend((d, ref[1:]) for d in denied)
        return out

    def open_denied(self, iid: str) -> dict[str, list[str]]:
        """``{denied clause: the tenses it is written in once more}`` for a rule instance: the events its
        ``through_denial`` slots deny whose clause leaves the tense open (the present), each with the slot's
        ``denied_tenses``. A denied state takes none."""
        r = self.by_id[iid]
        out: dict[str, list[str]] = {}
        for sname, sp in (self.cat[r["t"]].get("slots") or {}).items():
            if sp["type"] == "refs" and sp.get("through_denial") and sp.get("denied_tenses"):
                for rid, denial in self.condition_clauses(iid, sname):
                    if denial is not None and rid in self.sym and str(self.by_id[rid].get("tense") or "present") == "present":
                        out[rid] = list(sp["denied_tenses"])
        return out

    def denied_flat(self) -> set:
        """The flat predications (a state that no Event filler names: no symbol) that a rule's ``through_denial`` slot
        denies. Under the ``Not`` they are the flat atom in every rule of the record — in its state rule too, where any
        other flat predication is a state binder or a state function — and no shape names one as an occasion."""
        if self._denied_flat is None:
            self._denied_flat = {rid for r in self.insts for sname, sp in (self.cat[r["t"]].get("slots") or {}).items()
                                 if sp["type"] == "refs" and sp.get("through_denial")
                                 for rid, denial in self.condition_clauses(r["id"], sname)
                                 if denial is not None and rid in self.by_id and rid not in self.sym and self.is_on_demand(rid)}
        return self._denied_flat

    def attach_head(self, r: dict) -> str | None:
        """The id of the instance an attachment attaches to (its filled ``attaches: true`` slot)."""
        t = self.cat.get(r.get("t")) or {}
        return next((r[sname][1:] for sname, spec in (t.get("slots") or {}).items()
                     if spec["type"] == "filler" and spec.get("attaches") and is_ref(r.get(sname))), None)

    def alternative_slots(self):
        """``(instance, slot name, the ids it lists)`` for every filled refs slot of alternatives, in instance order."""
        for r in self.insts:
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items():
                if spec["type"] == "refs" and spec.get("alternatives") and r.get(sname):
                    yield r, sname, [x[1:] for x in r[sname] if is_ref(x)]

    def one_predication(self) -> dict:
        """ALTERNATIVES THAT ARE ONE PREDICATION BUT FOR ONE FILLER — the same template, every slot equal but at most
        one participant slot, which each fills with something else (either Yusra or Lamine will mend the net; with
        every slot equal they differ by what is attached to them: paid by cheque or paid in coin) — mapped, each after
        the first, to the first: their event is ONE, and the later ones take the first one's symbol. The event is a
        witness of this text alone, so "a mending by Yusra, or a mending by Lamine" and "a mending whose agent is
        Yusra or Lamine" say the same; with one symbol the emitter can state once what the alternatives share
        (``alternatives``). A predication that mints its state only on demand (a copular), a variable or a named
        thing is never merged, and neither are attachments (they share their head already)."""
        out: dict[str, str] = {}
        for _r, _sname, ids in self.alternative_slots():
            options = [self.by_id[i] for i in ids if i in self.by_id]
            if len(options) < 2 or len(options) != len(ids) or any(o["id"] in out for o in options):
                continue
            first = options[0]
            t = self.cat[first["t"]]
            m = t.get("mints") or {}
            if not m or m.get("variable") or m.get("on_demand") or m.get("symbol") or m.get("asked") \
                    or t.get("family") == "referent" or any(o["t"] != first["t"] or self.is_attachment(o) for o in options):
                continue
            slots = {s: sp for s, sp in (t.get("slots") or {}).items() if sp["type"] != "id"}
            differing = {s for s in slots for o in options[1:] if o.get(s) != first.get(s)}
            if len(differing) > 1:
                continue
            for slot in differing:                        # the one participant: each alternative its own
                fillers = [o.get(slot) for o in options]
                if slots[slot]["type"] != "filler" or slots[slot].get("attaches") or any(v in (None, "", []) for v in fillers) \
                        or len({str(v) for v in fillers}) != len(fillers):
                    break
            else:
                for o in options[1:]:
                    out[o["id"]] = first["id"]
        return out

    def assign_symbols(self):
        named: dict[str, list[str]] = {}
        counters: dict[str, int] = {}
        n_vars = 0
        if any(sp.get("bind") for r in self.insts for sp in (self.cat[r["t"]].get("slots") or {}).values()):
            n_vars = 1          # a distribution binds its member to $x in its own shape: the ranges start at $y (a generic under a distribution)
        demanded = self.demanded()
        self.alias = self.one_predication()
        for iid in self.embedded:                         # an asked word inside what someone asks: a variable, bound there;
            base = "$" + slug(str(self.by_id[iid].get("word") or "wh"))   # an outer question's words are named first
            var, k = base, 1
            while var in self.sym.values():
                k += 1
                var = f"{base}_{k}"
            self.sym[iid] = var
        self.unknowns = {}                                # (instance, slot) -> the unknown the program puts in an empty slot
        for r in self.insts:
            t = self.cat[r["t"]]
            for sname, spec in (t.get("slots") or {}).items():    # a slot the text leaves empty and the program fills
                if spec.get("when_empty") and r.get(sname) in (None, "", []):   # (a comparison's standard): this instance's own
                    stem = slug(str(spec["when_empty"]["stem"]))
                    counters[stem] = counters.get(stem, 0) + 1
                    self.unknowns[(r["id"], sname)] = f"sk_{stem}_{counters[stem]}"
            m = t.get("mints")
            if not m or r["id"] in self.embedded:
                continue
            if r["id"] in self.alias:
                continue                                  # the same event as the first alternative: its symbol, below
            if m.get("on_demand") and r["id"] not in demanded:
                continue                                  # a flat predication nothing attaches to: no state symbol
            if m.get("variable"):
                self.sym[r["id"]] = VARIABLES[n_vars] if n_vars < len(VARIABLES) else f"$v{n_vars}"
                n_vars += 1
            elif m.get("symbol") and r.get(m["symbol"]) not in (None, "", []):
                base = slug(str(r[m["symbol"]]))
                if m.get("constant"):                     # the same word is the same symbol (yesterday, noon)
                    self.sym[r["id"]] = base
                else:
                    named.setdefault(base, []).append(r["id"])
            else:
                stem = self.mint_stem(r)
                counters[stem] = counters.get(stem, 0) + 1
                self.sym[r["id"]] = f"sk_{stem}_{counters[stem]}"
        for base, ids in named.items():
            for k, i in enumerate(ids, 1):
                self.sym[i] = base if len(ids) == 1 else f"{base}_{k}"
        for i, first in self.alias.items():
            if first in self.sym:
                self.sym[i] = self.sym[first]

    def is_attachment(self, r: dict) -> bool:
        """An instance whose template attaches it to a head (a filled slot with ``attaches: true``)."""
        t = self.cat.get(r.get("t")) or {}
        return any(spec["type"] == "filler" and spec.get("attaches") and is_ref(r.get(sname))
                   for sname, spec in (t.get("slots") or {}).items())

    def attaches_as_event(self, aid: str) -> bool:
        """An attachment whose attaching slot takes its head as an EVENT (a time's, a location's, an
        oblique's event slot), not as an entity (a postmodifier's noun)."""
        r = self.by_id[aid]
        return any(spec["type"] == "filler" and spec.get("attaches") and is_ref(r.get(sname)) and "Event" in str(spec.get("class", ""))
                   for sname, spec in (self.cat[r["t"]].get("slots") or {}).items())

    def said_of_event(self, rid: str) -> bool:
        """Whether some instance attaches to ``rid`` as its EVENT (``attaches_as_event``): what a presupposed event
        noun states when it stands as a clause. Read from the instances as they come, so the check can ask it
        before the homes are computed."""
        return any(spec["type"] == "filler" and spec.get("attaches") and r.get(sname) == "@" + rid and "Event" in str(spec.get("class", ""))
                   for r in self.insts if isinstance(r, dict)
                   for sname, spec in ((self.cat.get(r.get("t")) or {}).get("slots") or {}).items())

    # ---------------------------------------------------------------- homes
    def is_rigid(self, iid: str, _seen: tuple = ()) -> bool:
        """A name, a presupposed referent (definite, possessed) or a variable: never scoped or skolemized —
        unless the referent is owned by a rule's range (``dependent``): her hair, of no woman. A referent MADE OF
        others (``made_of``: coordinated names that act as one) is presupposed exactly when all of them are."""
        if iid in getattr(self, "dependent", ()):
            return False
        r = self.by_id[iid]
        t = self.cat[r["t"]]
        if rigid(r, t):
            return True
        made_of = t.get("made_of")
        if not made_of or iid in _seen or not isinstance(r.get(made_of), list):
            return False
        members = [x[1:] for x in r[made_of] if is_ref(x)]
        return bool(members) and all(m in self.by_id and self.by_id[m].get("t") in self.cat and self.is_rigid(m, _seen + (iid,))
                                     for m in members)

    def members_of(self, iid: str, _seen: tuple = ()) -> list:
        """The instances a referent is MADE OF (``made_of``), and theirs, in the order written: what binds the
        referent in a rule binds them with it."""
        r = self.by_id.get(iid) or {}
        made_of = (self.cat.get(r.get("t")) or {}).get("made_of")
        out: list = []
        if made_of and iid not in _seen and isinstance(r.get(made_of), list):
            for x in r[made_of]:
                if is_ref(x) and x[1:] in self.by_id and x[1:] != iid and x[1:] not in out:
                    out.append(x[1:])
                    out += [m for m in self.members_of(x[1:], _seen + (iid,)) if m not in out]
        return out

    def bound_with(self, iid: str, scope_iid: str, taken: dict) -> list:
        """The members a referent made of others brings into a rule as variables: those that are indefinite and
        homed in the rule (if a farmer and a glazier meet: the two, with their referent). A name or a definite
        among them is rigid, and a member the text also states outside the rule keeps its constant there and here."""
        homed = self.homed_in.get(scope_iid, [])
        return [m for m in self.members_of(iid)
                if isinstance(self.sym.get(m), str) and not self.sym[m].startswith("$") and m not in taken and m in homed
                and not self.is_rigid(m)]

    def stated_outside(self, iid: str, scope_iid: str) -> bool:
        """A referent that a clause of this rule mentions and the text ALSO mentions outside the rule (a link to it,
        another clause about it): it is homed elsewhere, where its statements are written under its constant — so
        the rule keeps the constant too. One symbol is never a variable in a rule and a constant outside it."""
        r = self.by_id.get(iid) or {}
        return (self.cat.get(r.get("t")) or {}).get("family") == "referent" and iid not in self.homed_in.get(scope_iid, [])

    def condition_bound(self, scope_iid: str, mapping: dict) -> set:
        """The referents a rule's CONDITION binds: the participants of its ``as_variable`` clauses that are variables
        of the rule, and the members bound with one made of others. Their own statements stand in the condition."""
        inst = self.by_id[scope_iid]
        out: set = set()
        for sname, sp in (self.cat[inst["t"]].get("slots") or {}).items():
            if sp["type"] != "refs" or not sp.get("as_variable"):
                continue
            for rid, _denial in self.condition_clauses(scope_iid, sname):
                r = self.by_id.get(rid)
                for s2, sp2 in ((self.cat[r["t"]].get("slots") or {}).items() if r else ()):
                    if sp2["type"] == "filler" and is_ref(r.get(s2)) and not sp2.get("attaches") and r[s2][1:] in mapping:
                        out.add(r[s2][1:])
                        out.update(m for m in self.members_of(r[s2][1:]) if m in mapping)
        return out

    def bind_participants(self, rid: str, scope_iid: str, mapping: dict, free: list, denial: str | None = None) -> list:
        """Map the non-rigid participants of a clause of a rule's condition (an indefinite, a group), and the
        members bound with one made of others, to free variables; the participants' own variables, in order. A
        participant the text also mentions outside the rule is no variable of it (``stated_outside``); one that only
        the ``denial`` the clause is read through mentions is homed in that denial, and is a variable under it."""
        taken: list = []
        r = self.by_id[rid]
        for s2, sp2 in (self.cat[r["t"]].get("slots") or {}).items():
            if sp2["type"] == "filler" and is_ref(r.get(s2)) and not sp2.get("attaches"):
                pid = r[s2][1:]
                if pid in self.sym and pid not in mapping and not self.is_rigid(pid) \
                        and not (self.stated_outside(pid, scope_iid) and (denial is None or self.stated_outside(pid, denial))):
                    mapping[pid] = free.pop(0) if free else f"$p{len(mapping)}"
                    taken.append(mapping[pid])
                    for m in self.bound_with(pid, scope_iid, mapping):       # made of others: they are bound with it
                        mapping[m] = free.pop(0) if free else f"$p{len(mapping)}"
        return taken

    def compute_homes(self):
        # content instance -> the scope instance whose refs slot names it. A PRESUPPOSED REFERENT named as a
        # scope's content (an eventive witness — the audit was in the hall on Sunday, Marisol said) is not
        # consumed: it stays at the top level and only the attachments that take it as an EVENT (its place,
        # its time, an oblique predicated of it by be) are sealed; an indefinite one (a fire was at the mill,
        # Pieter said) is consumed whole, as a predication is.
        self.scope_of: dict[str, str] = {}
        self.referent_content: dict[str, str] = {}
        self.members_only: set[str] = set()              # named by a rule slot, and its template says the rule alone states it
        self.referent_over: dict[str, str] = {}          # the same under a NON-consuming slot (a distribution's over): the
        for r in self.insts:                              # group-level atoms stay at the top, the sealed attachments distribute
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items():
                if spec["type"] != "refs" or spec.get("withdraws"):
                    continue                              # (what takes back: further down)
                for ref in r.get(sname) or []:
                    rid = ref[1:]
                    target = self.by_id.get(rid)
                    eventive = bool(target and self.cat[target["t"]].get("family") == "referent" and target.get("eventive") and self.is_rigid(rid))
                    if spec.get("consumes", True):
                        if eventive:
                            self.referent_content[rid] = r["id"]
                        else:
                            self.scope_of[rid] = r["id"]
                    elif eventive:
                        self.referent_over[rid] = r["id"]
                    if spec.get("consumes", True) is False and spec.get("bind") and target \
                            and self.cat[target["t"]].get("distributed") == "members_only":
                        self.members_only.add(rid)

        # attachment instance -> its head (a slot with ``attaches: true``); rendered wherever the head is
        self.head_of = {}
        for r in self.insts:
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items():
                if spec["type"] == "filler" and spec.get("attaches") and is_ref(r.get(sname)):
                    self.head_of[r["id"]] = r[sname][1:]
        # … and a CARRIED instance (``carries: true``: a depictive's state) with the attachment that names it: where
        # the event is denied, supposed or reported, so is the state — it is no clause of its own
        self.carried_by = carried(self.insts, self.cat)
        for c, a in self.carried_by.items():
            self.head_of.setdefault(c, a)
        self.attachments_of = {}
        for a, h in self.head_of.items():
            self.attachments_of.setdefault(h, []).append(a)
        self.sealed_attachments: set = {a for a, h in self.head_of.items()
                                        if (h in self.referent_content or h in self.referent_over) and self.attaches_as_event(a)}
        # ALTERNATIVES THAT ARE THE ATTACHMENTS OF ONE HEAD (on Friday or on Saturday): the instance that lists them
        # stands where they stood — it follows the head wherever the head is rendered — and none of them is rendered
        # with the head itself. Each stays enclosed by that instance (``scope_of``, above) and through it by whatever
        # encloses the head, so an indefinite that one alternative alone mentions is stated inside that alternative.
        self.option_of = {}
        for r, _sname, ids in self.alternative_slots():
            if not ids or any(i not in self.head_of for i in ids) or len({self.head_of[i] for i in ids}) != 1:
                continue
            head = self.head_of[ids[0]]
            siblings = self.attachments_of.get(head, [])
            at = min(siblings.index(i) for i in ids)
            self.attachments_of[head] = [x for x in siblings[:at] if x not in ids] + [r["id"]] + [x for x in siblings[at:] if x not in ids]
            self.head_of[r["id"]] = head
            if any(i in self.sealed_attachments for i in ids):   # sealed with a presupposed referent: the alternative is, in their place
                self.sealed_attachments = (self.sealed_attachments - set(ids)) | {r["id"]}
            for i in ids:
                self.option_of[i] = r["id"]

        def enclosing(iid):
            chain = []
            while True:
                if iid in self.scope_of:
                    iid = self.scope_of[iid]
                    chain.append(iid)
                elif iid in self.head_of:               # an attachment is enclosed by whatever encloses its head …
                    a, iid = iid, self.head_of[iid]
                    if a in self.sealed_attachments and iid in self.referent_content:   # … or, sealed with a presupposed referent content, by that scope
                        iid = self.referent_content[iid]
                        chain.append(iid)
                else:
                    return chain

        # TAKING BACK (the module doc). A slot with ``withdraws`` that holds what it names encloses each claim it
        # names: an attachment is taken from its head, and of a presupposed referent that is the claim only the
        # attachments that take it as an event (as under a report). All or nothing: when one of the claims cannot
        # be taken, the instance takes none and states nothing (``untaken``: which, and why).
        takers = [(r, sname, spec, [x for x in dict.fromkeys(y[1:] for y in (r.get(sname) or []) if is_ref(y)) if x in self.by_id])
                  for r in self.insts for sname, spec in (self.cat[r["t"]].get("slots") or {}).items()
                  if spec["type"] == "refs" and spec.get("withdraws") and consumes(spec, r, self.lexicon_of(r, self.cat[r["t"]]))]
        # an instance that takes back ANOTHER such instance comes after it, wherever the two stand in the item: the
        # earlier one has then taken its claim, and the later one takes it together with what it holds (a denial of
        # a denial is a double denial)
        order, waiting = [], list(range(len(takers)))
        while waiting:
            ids = {takers[n][0]["id"] for n in waiting}
            ready = [n for n in waiting if not any(x in ids and x != takers[n][0]["id"] for x in takers[n][3])] or waiting[:1]
            order += ready
            waiting = [n for n in waiting if n not in ready]
        # A TAKING BACK THAT IS ITSELF TAKEN BACK (the module doc): which instances' taking is undone depends on what
        # was taken, and what is taken on whose taking is undone — so the pass runs, each time from the homes as they
        # stand here, until the undone are those it was run with (a chain of n settles within n + 1 passes).
        before = (dict(self.scope_of), dict(self.referent_content), dict(self.head_of),
                  {h: list(a) for h, a in self.attachments_of.items()}, set(self.sealed_attachments))

        def take():
            self.scope_of, self.referent_content, self.head_of = dict(before[0]), dict(before[1]), dict(before[2])
            self.attachments_of, self.sealed_attachments = {h: list(a) for h, a in before[3].items()}, set(before[4])
            return self.take_back([takers[n] for n in order], enclosing)

        self.undone: dict[str, str] = {}                 # an instance whose taking is undone -> the instance that took it back
        for _ in range(len(takers) + 2):
            undone = take()
            if undone == self.undone:
                break
            self.undone = undone
        else:                                            # (no fixed point: the homes are those of the undone as they stand)
            take()

        mentions: dict[str, list[str]] = {}
        for r in self.insts:
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items():
                # an attachment's own head slot is not a mention that places the head: the
                # attachment follows the head wherever the head's other mentions put it
                if spec["type"] == "filler" and is_ref(r.get(sname)) and not spec.get("attaches"):
                    mentions.setdefault(r[sname][1:], []).append(r["id"])
        # a referent MADE OF others (coordinated names that act as one) is placed by its own mentions, and its members with
        # it: what mentions the referent mentions them (in the order of the reply, so a member that is itself made of others
        # passes them on)
        for r in self.insts:
            made_of = self.cat[r["t"]].get("made_of")
            if made_of and isinstance(r.get(made_of), list) and mentions.get(r["id"]):
                for x in r[made_of]:
                    if is_ref(x) and x[1:] in self.by_id:
                        mentions.setdefault(x[1:], []).extend(m for m in mentions[r["id"]] if m not in mentions.get(x[1:], []))
        self.mentions = mentions

        # A REFERENT OWNED BY A RULE'S RANGE (no woman combing HER hair; each child's hut; no boy playing with HIS
        # mother): tied to the range by its own slot (a possessor) or by a predication or a link outside every scope
        # (a part-whole, a kinship state, a coreference), and used inside the rule. It is no top-level thing: it is
        # homed in the rule, whose skolemizing slot makes it a function of the range, and the tying instance follows it
        # there like an attachment. A referent the rule's content never uses stays where it is, and the range's
        # variable in its tie is reported (validate: free-variable).
        self.dependent: dict[str, str] = {}              # referent -> the rule binding the range it depends on
        self.ties: dict[str, str] = {}                   # tying instance -> the dependent referent it follows
        source = {r["id"]: self.scope_of[r["id"]] for r in self.insts
                  if (self.cat[r["t"]].get("mints") or {}).get("variable") and r["id"] in self.scope_of}

        def free_referent(iid):                          # a referent a rule may turn into a function: no name, no variable
            r = self.by_id[iid]
            m = self.cat[r["t"]].get("mints") or {}
            return self.cat[r["t"]].get("family") == "referent" and bool(m) and not m.get("variable") \
                and not (m.get("symbol") and r.get(m["symbol"]) not in (None, "", []))

        def used_inside(iid, rule, but=None):
            return any(rule in enclosing(m) for m in mentions.get(iid, []) if m != but and m not in self.ties)

        changed = bool(source)
        while changed:
            changed = False
            for r in self.insts:
                iid = r["id"]
                t = self.cat[r["t"]]
                named = [r[s][1:] for s, sp in (t.get("slots") or {}).items()
                         if sp["type"] == "filler" and is_ref(r.get(s)) and not sp.get("attaches") and r[s][1:] in self.by_id]
                rules = [source[x] for x in named if x in source]
                if not rules or iid in source or iid in self.ties:
                    continue
                if t.get("family") == "referent":
                    if free_referent(iid) and used_inside(iid, rules[0]):
                        source[iid] = self.dependent[iid] = rules[0]
                        changed = True
                elif t.get("family") in ("predication", "link") and iid not in self.scope_of and iid not in self.head_of:
                    tied = [x for x in named if x not in source and free_referent(x) and used_inside(x, rules[0], but=iid)]
                    if tied:
                        for x in tied:
                            source[x] = self.dependent[x] = rules[0]
                        self.ties[iid] = tied[0]
                        changed = True
                elif t.get("family") == "rule" and iid not in self.scope_of and iid not in self.head_of:
                    owned = [x for x in named if x in self.dependent]      # a distribution over a group the range owns (his
                    if owned:                                             # eyes): the rule lives where its group lives
                        self.ties[iid] = owned[0]
                        changed = True
        for tie, ref in self.ties.items():               # rendered wherever its referent is
            self.head_of[tie] = ref
            self.attachments_of.setdefault(ref, []).append(tie)

        # referent instance -> the innermost scope enclosing every mention, or None (top level);
        # only a REFERENT is placed by its mentions: a predication named by a link or a focus atom
        # stays where its own scope puts it (a negated focus leaves the prejacent asserted)
        self.home: dict[str, str | None] = {}

        def follows(m, ref):
            # a mention made from INSIDE one of the referent's own attachments (a quilt to mend: the mending is
            # sealed under the quilt's phrase and names the quilt) follows the referent, as the attachment does
            seen = set()
            while m not in seen:
                seen.add(m)
                if m in self.scope_of:
                    m = self.scope_of[m]
                elif m in self.head_of:
                    m = self.head_of[m]
                    if m == ref:
                        return True
                else:
                    break
            return False

        for r in self.insts:
            iid = r["id"]
            if iid in self.scope_of or not mentions.get(iid) or self.is_rigid(iid) or self.cat[r["t"]].get("family") != "referent":
                self.home[iid] = None
                continue
            # a tie follows, and so does a mention from inside the referent's own attachment: neither places anything
            chains = [enclosing(m) for m in mentions[iid] if m not in self.ties and not follows(m, iid)] or [[]]
            self.home[iid] = next((c for c in chains[0] if all(c in ch for ch in chains)), None)
        for w, host in self.embedded.items():               # an asked word inside what someone asks: at the top of that question,
            if w not in self.head_of:                       # outside every scope inside it — as a direct question's is of the text
                self.home[w] = host                         # (when: the asked time attaches to its event and goes where it goes)
        self.homed_in: dict[str, list[str]] = {}
        for iid, h in self.home.items():
            if h is not None:
                self.homed_in.setdefault(h, []).append(iid)

    def take_back(self, takers: list, enclosing) -> dict:
        """One pass of the taking back (``compute_homes``; the module doc), the instances of ``self.undone`` taking
        nothing: ``self.taken`` / ``self.untaken`` and the homes, from each ``(instance, slot, its spec, the
        instances it names)`` in turn. All or nothing: when one of the claims cannot be taken, the instance takes
        none and states nothing. Returns ``{an instance whose own taking this pass undid: the one that took it}``."""
        self.taken: dict[str, list] = {}                 # the instance that takes back -> the claims it took
        self.untaken: dict[str, list] = {}               # … -> those it could not take: {"id", "reason"}
        undone: dict[str, str] = {}
        pending: dict[str, list] = {}                    # an instance that took nothing -> every claim it was to take
        for r, sname, spec, named in takers:
            if r["id"] in self.undone:                   # its own taking is undone: it takes nothing
                continue
            writes = self.writes_slot(r, sname)
            restores = (not writes and bool(spec.get("restores_when"))
                        and holds(str(spec["restores_when"]), r, self.lexicon_of(r, self.cat[r["t"]])))
            claims = list(named)
            if not writes:                               # what a taken instance had put in its claim's place goes with it
                claims = list(dict.fromkeys(claims + [x for rid in named for x in self.in_place(rid)]))
            if restores:                                 # … and an instance goes with ALL that it had put in place (taking a
                claims += [x["id"] for x in self.insts   # correction's clause back takes the correction back), where it can
                           if x["id"] != r["id"] and x["id"] not in claims and self.in_place(x["id"])
                           and all(y in claims for y in self.in_place(x["id"]))
                           and not self.held_elsewhere(x["id"], r["id"], enclosing)]
            held = [{"id": rid, "reason": why} for rid in claims for why in [self.held_elsewhere(rid, r["id"], enclosing)] if why]
            if writes:                                   # a statement over what it names needs something to stand on
                held += [{"id": rid, "reason": f"{self.by_id[rid]['t']} {rid} writes no statement of its own: a statement "
                                               f"over it would hold nothing — name the clause that is meant"}
                         for rid in named if self.takes_back(rid) and not self.states_taken(rid)]
            if held:
                self.untaken.setdefault(r["id"], []).extend(held)
                pending.setdefault(r["id"], []).extend(claims)
                continue
            for rid in claims:
                if self.is_claim_referent(rid):           # the fair (is on Thursday): its time and place are the claim
                    self.referent_content[rid] = r["id"]
                    self.sealed_attachments |= {a for a in self.attachments_of.get(rid, []) if self.attaches_as_event(a)}
                    continue
                if rid in self.head_of:                   # one attachment: taken from its head
                    head = self.head_of.pop(rid)
                    self.attachments_of[head] = [a for a in self.attachments_of.get(head, []) if a != rid]
                    self.sealed_attachments.discard(rid)
                self.scope_of[rid] = r["id"]
            self.taken.setdefault(r["id"], []).extend(claims)
            if restores:                                 # nothing is put in the place of what it takes: their taking is undone
                undone.update({rid: r["id"] for rid in claims if self.takes_back(rid)})
        for iid, claims in pending.items():              # A CLAIM TAKEN BACK TWICE (the module doc), judged when every taking
            earlier = [self.taken_already(rid, iid, enclosing) for rid in claims]   # of the pass is known, whatever the order
            if all(earlier):                             # nothing is left to take, and nothing is wrong
                self.untaken[iid] = [{"id": rid, "reason": f"{self.by_id[e]['t']} {e} has taken it back already and put "
                                                           f"nothing in its place", "already": e}
                                     for rid, e in zip(claims, earlier)]
        return undone

    def taken_already(self, rid: str, taker: str, enclosing) -> str | None:
        """The instance that took the claim ``rid`` back before ``taker`` and left its place empty, where
        ``taker`` for its part states a claim there — else None (the module doc: a claim taken back twice). The
        holder is found as ``held_elsewhere`` finds it: the claim's own, a presupposed thing's, or that of the head
        the claim is attached to. The place is empty when that instance stands at the top (nothing holds it in
        turn: a denial that was denied states the claim), put nothing there (no ``in_place_of``) and brought
        nothing back (it undid no taking)."""
        if rid == taker or taker in self.scope_of:
            return None
        if rid in self.scope_of:
            earlier = self.scope_of[rid]
        elif rid in self.referent_content:
            earlier = self.referent_content[rid]
        elif self.is_claim_referent(rid):
            return None
        else:
            chain = enclosing(rid)
            earlier = chain[0] if chain else None
        if earlier is None or not self.taken.get(earlier):   # held by a scope, a report, a rule: not the text's to take
            return None
        if earlier in self.scope_of or earlier in self.undone.values() or self.in_place(earlier):
            return None
        return earlier if self.in_place(taker) else None

    def takes_back(self, iid: str) -> bool:
        """An instance with a slot that takes back (``withdraws``), whatever it took."""
        return any(spec["type"] == "refs" and spec.get("withdraws") for spec in (self.cat[self.by_id[iid]["t"]].get("slots") or {}).values())

    def writes_slot(self, r: dict, slot: str) -> bool:
        """Does a shape that fires for the instance write what the slot holds (``{slot}``, with a filter or none)?"""
        t = self.cat[r["t"]]
        for e in t.get("emits") or []:
            if not re.search(r"\{" + re.escape(slot) + r"(\|[a-z_]+)?\}", e.get("atom", "")):
                continue
            if "if_filled" in e and r.get(e["if_filled"]) in (None, [], ""):
                continue
            if "when" in e and not holds(e["when"], r, self.lexicon_of(r, t)):
                continue
            return True
        return False

    def states_taken(self, iid: str) -> bool:
        """An instance that takes back, took what it names in this pass and writes it (a denial: ``(Not {target})``)
        — a statement over it then holds that statement."""
        r = self.by_id[iid]
        return iid not in self.undone and bool(self.taken.get(iid)) and any(
            spec["type"] == "refs" and spec.get("withdraws") and self.writes_slot(r, sname)
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items())

    def in_place(self, iid: str) -> list:
        """What the instance put in the place of what it took back: the instances its ``in_place_of`` slots name."""
        r = self.by_id[iid]
        return [x[1:] for sname, spec in (self.cat[r["t"]].get("slots") or {}).items() if spec.get("in_place_of")
                for x in (r.get(sname) if isinstance(r.get(sname), list) else []) if is_ref(x) and x[1:] in self.by_id]

    def is_claim_referent(self, iid: str) -> bool:
        """A presupposed referent that stands as a clause (an eventive witness — the audit, the fair): named as a
        scope's content it stays at the top level, and the attachments that take it as an event are the claim."""
        r = self.by_id[iid]
        return self.cat[r["t"]].get("family") == "referent" and bool(r.get("eventive")) and self.is_rigid(iid)

    def held_elsewhere(self, rid: str, taker: str, enclosing) -> str | None:
        """Why the instance ``taker`` cannot take the claim ``rid`` back — what else holds it —, or None."""
        def name(iid):
            return f"{self.by_id[iid]['t']} {iid}"
        if rid == taker:
            return "it names itself"
        if taker in self.scope_of:
            return f"{name(taker)} is itself held by {name(self.scope_of[taker])}: what a scope holds takes nothing back"
        if rid in self.scope_of:
            return f"{name(self.scope_of[rid])} holds it"
        if rid in self.referent_content:
            return f"{name(self.referent_content[rid])} holds what is said of it"
        if self.is_claim_referent(rid):
            if not any(self.attaches_as_event(a) for a in self.attachments_of.get(rid, [])):
                return "a presupposed thing with no time or place stated of it: there is no claim to take"
            return None
        chain = enclosing(rid)
        if chain:
            return f"{name(chain[0])} holds what it is attached to"
        return None

    # ---------------------------------------------------------------- narrowing
    def compute_antecedents(self):
        """A mention's symbol -> its certain antecedent's: a term built from the text's words (a
        comparison class, a class narrowed by a name) names the individual, not the pronoun."""
        for r in self.insts:
            if r.get("t") == "coref" and str(r.get("certainty")) == "certain" and not r.get("part") \
                    and is_ref(r.get("mention")) and is_ref(r.get("antecedent")):       # a part link is no identity
                m, a = self.sym.get(r["mention"][1:]), self.sym.get(r["antecedent"][1:])
                if m and a:
                    self.antecedent[m] = a

    def compute_narrowing(self):
        """The comparison class of every instance whose template declares a ``narrowing``: the
        class with the restrictions the noun phrase states, as a term that is the same in every
        text saying the same (see the module notes), and the body of the rule that defines its
        members — None when a restriction (a period) states nothing a member's own atoms show,
        or when only the noun's own modifiers narrow it (its members state that class)."""
        antecedent = self.antecedent

        def canon(v):
            if is_ref(v):
                if v[1:] not in self.sym:
                    raise EmitError([f"a narrowing names {v}, which mints no symbol"])
                v = self.sym[v[1:]]
            return antecedent.get(v, v) if isinstance(v, str) else v

        for r in self.insts:
            spec = self.cat[r["t"]].get("narrowing")
            if not spec:
                continue
            cls, subj = r.get(spec["class"]), r.get(spec["subject"])
            if cls in (None, "") or not is_ref(subj) or subj[1:] not in self.sym:
                continue
            subj_sym = self.sym[subj[1:]]
            pats, bodies, opaque, covered = [], {}, False, False
            def restrict(pat, body):
                pats.append(pat)
                bodies[render(pat)] = body
            own = set()                                   # restrictions the subject's own phrase states: its members say them
            def own_modifiers(inst, slot):
                nonlocal covered
                for head, m in self.mods_of(inst, slot):  # each adjective and noun on the class noun: its own narrowed class
                    rterm = [head, self.mod_desc(inst, m) if head == "Mod" else m]
                    self.mod_pick[(inst["id"], slot)] = (head, m)
                    try:
                        restrict(rterm, [["Member", "$y", self.mod_term(inst, slot)]])
                    finally:
                        self.mod_pick.pop((inst["id"], slot), None)
                    own.add(render(rterm))
                    covered = True
            phrase = self.by_id.get(subj[1:]) or {}
            # Predicated of its subject (Joost's town is the largest walled town), the subject's own phrase says
            # which thing is compared, not what it is compared within: only the phrase that HOLDS the superlative
            # (the largest walled town left) narrows the class by its own modifiers and possessor.
            predicated = bool(spec.get("predicated")) and holds(spec["predicated"], r)
            if phrase.get("t") == "witness" and not predicated:
                own_modifiers(phrase, "class")
                if phrase.get("possessor") not in (None, ""):
                    owner = canon(phrase["possessor"])
                    restrict(["Possession", owner], [["Possession", "$y", owner]])
            own_modifiers(r, spec["class"])               # the predicative form's adjectives and nouns on the class noun
            for n_ref, ref in enumerate(r.get(spec.get("within", ""), None) or []):
                if not is_ref(ref) or ref[1:] not in self.by_id:
                    raise EmitError([f"{r['t']} {r['id']}: within names {ref!r}, not an instance"],
                                    [{"id": r["id"], "slot": spec.get("within"), "entry": ref}])
                rid, rr = ref[1:], self.by_id[ref[1:]]
                period = self.cat[rr["t"]].get("period")
                if period:                                # a dated period: named by its description, shown by no atom of a member
                    desc = next(([head, rr[slot]] for slot, head in period.items() if rr.get(slot) not in (None, "")), None)
                    if desc is None:
                        raise EmitError([f"{r['t']} {r['id']}: within names {ref}, a time that names no {', '.join(period)}"],
                                        [{"id": r["id"], "slot": spec.get("within"), "entry": ref}])
                    restrict(["Within", desc], None)
                    self.narrowed_from.setdefault(r["id"], []).append(rid)   # (written wherever that class is: ``holds``)
                    opaque = True
                    continue
                rel = self.relation_of(rid, subj_sym)
                if rel:                                   # the relatum of a relational noun: a state the subject bears
                    lemma, role, other = rel
                    other = canon(other)
                    state = "$s" if n_ref == 0 else f"$s{n_ref + 1}"
                    restrict(["Relation", lemma, other], [["Member", state, lemma], ["Bearer", state, "$y"], [role, state, other]])
                    covered = covered or str(lemma) == str(cls)
                    continue
                sealed = self.sealed_event_of(rid, subj_sym, n_ref, canon)
                if sealed is not None:                    # a clause sealed under the subject's phrase, the subject in a role
                    restrict(*sealed)
                    continue
                found = self.restriction_of(rid, subj_sym)
                if found is not None:
                    other = canon(found[1])
                    restrict([found[0], other], [[found[0], "$y", other]])
                    continue
                prop = self.property_of(rid, subj_sym)
                if prop is not None:                      # a copular relative clause: a property of the subject
                    restrict(["Member", prop], [["Member", "$y", prop]])
                    continue
                event = self.event_of(rid, subj_sym, n_ref, canon)
                if event is not None:                     # an eventive relative clause: its verb and its participants
                    restrict(*event)
                    continue
                raise EmitError([f"{r['t']} {r['id']}: within names {ref}, whose atoms say nothing of the subject"],
                                [{"id": r["id"], "slot": spec.get("within"), "entry": ref}])
            if not pats:
                continue
            pats = [p for _k, p in sorted({render(p): p for p in pats}.items())]
            term = ["Narrow", cls, pats[0] if len(pats) == 1 else ["And", *pats]]
            if all(render(p) in own for p in pats):        # the noun's own modifiers alone: the class its members state
                self.narrow[r["id"]] = {"term": term, "body": None, "stated": True}
                continue
            body = None
            if not opaque:
                conj = [] if covered else [["Member", "$y", cls]]   # a relation of the class's own noun shows the class
                for p in pats:
                    for b in bodies[render(p)]:
                        if b not in conj:
                            conj.append(b)
                body = conj[0] if len(conj) == 1 else ["And", *conj]
            self.narrow[r["id"]] = {"term": term, "body": body}

    def relation_of(self, iid: str, subj_sym: str):
        """``(relation, role, other)`` when the instance is a state the subject bears — (Member s
        mayor) (Bearer s subject) (Theme s other), or a second Bearer for a symmetric relation."""
        terms = [t for t, _e in self.shapes_of(iid)]
        flat = [t for t in terms if isinstance(t, list) and len(t) == 3]
        state = next((t[1] for t in flat if t[0] == "Bearer" and t[2] == subj_sym), None)
        if state is None:
            return None
        lemma = next((t[2] for t in flat if t[0] == "Member" and t[1] == state), None)
        other = next(((t[0], t[2]) for t in flat if t[1] == state and (t[0] == "Theme" or (t[0] == "Bearer" and t[2] != subj_sym))), None)
        if lemma is None or other is None:
            return None
        return lemma, other[0], other[1]

    def property_of(self, iid: str, subj_sym: str):
        """The property a copular instance states of the subject, (Member subject p), a tense or a
        state around it looked through."""
        def find(term):
            if not isinstance(term, list):
                return None
            if len(term) == 3 and term[0] == "Member" and term[1] == subj_sym:
                return term[2]
            for x in term[1:]:
                hit = find(x)
                if hit is not None:
                    return hit
            return None
        for term, _e in self.shapes_of(iid):
            hit = find(term)
            if hit is not None:
                return hit
        return None

    def event_of(self, iid: str, subj_sym: str, n: int, canon):
        """``(term, body)`` for a clause whose event has the subject in a role: the term
        ``(Event verb Role (Role2 filler) …)`` — an indefinite filler as ``(Some class)``, a name
        or a definite as its symbol — and the body over ``$y``, the event a variable, an
        indefinite a variable of its class. Tense and aspect describe no member: they stay out."""
        ev = self.sym.get(iid)
        if ev is None:
            return None
        by_sym = {v: k for k, v in self.sym.items()}
        flat = [t for t, _e, _o in self.rendered(iid) if isinstance(t, list) and len(t) == 3 and t[1] == ev]
        verb = next((t[2] for t in flat if t[0] == "Member"), None)
        role = next((t[0] for t in flat if t[0] != "Member" and t[2] == subj_sym), None)
        if verb is None or role is None:
            return None
        var = "$e" if n == 0 else f"$e{n + 1}"
        pairs, body, k = [], [["Member", var, verb], [role, var, "$y"]], 0
        for head, _ev, filler in flat:
            if head == "Member" or filler == subj_sym:
                continue
            src = self.by_id.get(by_sym.get(filler, "")) or {}
            if src.get("t") == "witness" and not src.get("definite") and src.get("possessor") in (None, ""):
                k += 1
                z = f"$z{n + 1}_{k}"
                kind = self.mod_term(src, "class")         # a jazz loom: (Some (Narrow loom (Mod jazz)))
                pairs.append([head, ["Some", kind]])
                body += [[head, var, z], ["Member", z, kind]]
            else:
                f = canon(filler)
                pairs.append([head, f])
                body.append([head, var, f])
        pairs = [p for _k, p in sorted((render(p), p) for p in pairs)]
        return ["Event", verb, role, *pairs], body

    def sealed_event_of(self, iid: str, subj_sym: str, n: int, canon):
        """``(term, body)`` for an attachment of the subject that SEALS a clause in which the subject has a role (the
        best person to ask: (To subject (And (Member e ask) (Recipient e subject)))): the clause described as a
        relative clause is (``event_of``) under the attachment's head — the term ``(To (Event ask Recipient))``, the
        body ``(To $y (And (Member $e ask) (Recipient $e $y)))``. None when the attachment seals no such clause."""
        found = self.restriction_of(iid, subj_sym)
        if not found or not isinstance(found[1], list):
            return None
        r = self.by_id[iid]
        for sname, sp in (self.cat[r["t"]].get("slots") or {}).items():
            if sp["type"] != "refs":
                continue
            for ref in r.get(sname) or []:
                event = self.event_of(ref[1:], subj_sym, n, canon) if is_ref(ref) and ref[1:] in self.by_id else None
                if event is not None:
                    return [found[0], event[0]], [[found[0], "$y", ["And", *event[1]]]]
        return None

    def restriction_of(self, iid: str, subj_sym: str):
        """``(head other)`` from the first two-place atom of an instance whose first argument is
        the subject (a tense or a state around it is looked through): (LocatedIn x place) ->
        (LocatedIn place)."""
        def find(term):
            if not isinstance(term, list):
                return None
            if len(term) == 3 and isinstance(term[0], str) and term[1] == subj_sym and term[0] != "Member":
                return term[0], term[2]
            for x in term[1:]:
                hit = find(x)
                if hit:
                    return hit
            return None
        for term, _e in self.shapes_of(iid):
            hit = find(term)
            if hit:
                return hit
        return None

    def mods_of(self, inst: dict, slot: str) -> list:
        """``(head, value)`` for each word that narrows the class in ``slot``, from its
        ``narrowed_by`` list(s): a noun, a name or a year as ``Mod``, an adjective (a list with
        ``restriction: Member``) as ``Member``. Nothing for an empty slot or a referent."""
        slots = (self.cat.get(inst.get("t")) or {}).get("slots") or {}
        names = (slots.get(slot) or {}).get("narrowed_by")
        if not names or inst.get(slot) in (None, "") or is_ref(inst.get(slot)):
            return []
        out = []
        for name in ([names] if isinstance(names, str) else names):
            nspec = slots.get(name) or {}
            if nspec.get("restriction_head"):             # a phrase on the noun (a threat to the mill): its head another slot's value
                head = inst.get(nspec["restriction_head"])
                if head not in (None, "") and inst.get(name) not in (None, ""):
                    head = ((slots.get(nspec["restriction_head"]) or {}).get("emit_as") or {}).get(str(head), str(head))
                    out.append((head, Phrase(name)))               # the head as its slot writes it (Past: PastPlace)
                continue
            head = nspec.get("restriction", "Mod")
            out += [(head, v) for v in inst.get(name) or []]
        return out

    def phrase_desc(self, inst: dict, name: str):
        """What a phrase puts in the narrowed class — (To sk_mill_1), (Of timber): a referent as its symbol (a pronoun
        its certain antecedent), a bare lemma as its own class, narrowed by its own words when it has any (a genus of
        water ferns: (Of (Narrow fern (Mod water))))."""
        v = inst.get(name)
        if is_ref(v):
            return self.mod_desc(inst, v)
        self.declare(v, "Class")
        return self.mod_term(inst, name) if (self.cat[inst["t"]]["slots"][name].get("narrowed_by")) else v

    def mod_desc(self, inst: dict, value):
        """What one modifier puts in the narrowed class: a lemma itself, a name its symbol (a
        pronoun its certain antecedent), a time its description — (Year 1904), the period as a
        comparison class names it — or, for a time named by a word, that word."""
        if not is_ref(value):
            return value
        rid = value[1:]
        rr = self.by_id.get(rid)
        if rr is None:
            raise EmitError([f"{inst['t']} {inst['id']}: a modifier names {value}, not an instance"],
                            [{"id": inst["id"], "entry": value}])
        period = self.cat[rr["t"]].get("period")
        if period:
            desc = next(([head, rr[s]] for s, head in period.items() if rr.get(s) not in (None, "")), None)
            if desc is not None:
                if self._inside is not None:             # the time is written HERE, as its description (``holds``)
                    self._inside.append(rid)
                return desc
            mints = self.cat[rr["t"]].get("mints") or {}
            if mints.get("constant") and rr.get(mints.get("symbol", "")) not in (None, ""):
                return self.sym[rid]
            raise EmitError([f"{inst['t']} {inst['id']}: a modifier names {value}, a time with no {', '.join(period)} and no name"],
                            [{"id": inst["id"], "entry": value}])
        if rid not in self.sym:
            raise EmitError([f"{inst['t']} {inst['id']}: a modifier names {value}, which mints no symbol"],
                            [{"id": inst["id"], "entry": value}])
        sym = self.sym[rid]
        return self.antecedent.get(sym, sym)

    def mod_term(self, inst: dict, slot: str):
        """The class in ``slot`` narrowed by the nouns before it — (Narrow pilot (Mod harbour)),
        several restrictions in an And in a fixed order — or the class itself when none does,
        or while the shape's head-only twin is being rendered."""
        cls = inst.get(slot)
        mods = self.mods_of(inst, slot)
        if not mods or (inst["id"], slot) in self.bare:
            return cls
        pick = self.mod_pick.get((inst["id"], slot))
        if pick is not None:                            # one modifier alone: its own narrowed class
            mods = [pick]
        self.declare(cls, "Class")                     # a bare filler narrowed is a class too
        rs = [[head, self.phrase_desc(inst, v) if isinstance(v, Phrase) else self.mod_desc(inst, v) if head == "Mod" else v]
              for head, v in mods]
        rs = [r for _k, r in sorted({render(x): x for x in rs}.items())]
        return ["Narrow", cls, rs[0] if len(rs) == 1 else ["And", *rs]]

    def narrowed_fill(self, inst: dict, slot: str, part: str):
        spec = self.cat[inst["t"]].get("narrowing") or {}
        n = self.narrow.get(inst["id"])
        if part == "narrowing":
            return n["body"] if n else None
        v = inst.get(slot)
        if slot == spec.get("class"):
            if n:
                return n["term"]
            return v if v not in (None, "") else inst.get(spec.get("scale"))   # no class (the first to V): the ordering's own
        if slot == spec.get("scale") and n and str(v) == str(inst.get(spec.get("class"))):
            return n["term"]                              # a counted ordinal: the ordering is the class
        return v

    # ---------------------------------------------------------------- rendering
    def fill(self, inst: dict, slot: str, spec: dict, element=None, within: bool = False, part: str | None = None):
        staged = spec.get("staged_by")
        if staged and part is None and inst.get(staged) not in (None, "") and str(inst[staged]) != str(inst.get("tense") or "present"):
            # THE THING AS IT WAS AT ANOTHER TIME than its clause's (taller than Marisol was): (Stage thing tense).
            # An event or a state carries its own tense and is no thing to stage.
            v = inst.get(slot)
            target = self.by_id.get(v[1:]) if is_ref(v) else None
            if not target or self.cat[target["t"]].get("family") != "referent":
                raise EmitError([f"{inst['t']} {inst['id']}: {staged} is the tense of a THING named in {slot} (the standard as it was then); "
                                 f"{slot} holds {v!r}, which is none — an event or a state carries its own tense"],
                                [{"id": inst["id"], "slot": staged}])
            plain = {k: x for k, x in spec.items() if k != "staged_by"}
            return ["Stage", self.fill(inst, slot, plain, element, within, part), str(inst[staged])]
        if part in ("narrowed", "narrowing"):
            return self.narrowed_fill(inst, slot, part)
        if part == "mod" and not is_ref(inst.get(slot)):   # a referent is its own symbol: its nouns sit on its instance
            return self.mod_term(inst, slot)
        if part == "opt" and inst.get(slot) in (None, "", []):   # an optional position: absent, it is not there
            return OMIT
        v = element if element is not None else inst.get(slot)
        if v in (None, "") and (inst["id"], slot) in self.unknowns:
            sym = self.unknowns[(inst["id"], slot)]      # what the text leaves out: an unknown of this instance's own,
            self.declare(sym, self.kind_beside(inst, spec["when_empty"]["like"]))   # of the kind of what it stands beside
            return sym
        if spec["type"] == "refs":
            if part == "apart":                          # alternatives: one term each (what differs, when they share a part)
                return _Splice(self.alternatives(inst["id"], slot)[1])
            if within:                                   # inside a bundle: the first referenced instance's symbol, through any scope over it
                first = next((x for x in ([element] if element is not None else (v or [])) if is_ref(x)), None)
                return self.content_symbol(first[1:], inst, slot) if first else None
            if part == "asked" and element is None:      # the clause as what is asked: (Whether P) or (Question $w P)
                return self.asked_term(inst, slot, spec)
            return element if element is not None else self.bundle(v, inst["id"], spec, slot, part)
        apart = self.asked_part(v, spec)
        if apart is not None:                            # the asked amount's unit: a symbol (a variable) of its own
            return apart
        if is_ref(v):
            if v[1:] not in self.sym:
                raise EmitError([f"{inst['t']} {inst['id']}: slot {slot} names {v}, which mints no symbol of its own "
                                 f"(a flat predication is named only by an Event filler, which mints its state)"],
                                [{"id": inst["id"], "slot": slot, "entry": v}])
            return self.sym[v[1:]]
        if spec["type"] == "string":
            return Str(str(v))
        if isinstance(v, str) and v in (spec.get("emit_as") or {}):
            return spec["emit_as"][v]                     # the word as written, emitted under another symbol (past: PastPlace)
        return v

    def kind_beside(self, inst: dict, slot: str) -> str:
        """The class of an unknown the program puts in an empty slot: that of the filler of ``slot`` (a comparison's
        unstated standard beside its subject) — a thing's, an event's or a state's when that filler is an instance,
        ``Class`` when it is a bare lemma."""
        v = inst.get(slot)
        if is_ref(v) and v[1:] in self.by_id:
            return str((self.cat[self.by_id[v[1:]]["t"]].get("mints") or {}).get("id") or "Entity")
        return "Class"

    def is_scope(self, iid: str) -> bool:
        """An instance that mints no symbol and holds a clause in a refs slot: a negation, a modal,
        a norm, an evidential — an operator over content, not content."""
        r = self.by_id[iid]
        t = self.cat[r["t"]]
        return iid not in self.sym and any(sp["type"] == "refs" and r.get(sn) for sn, sp in (t.get("slots") or {}).items())

    def content_symbol(self, iid: str, holder: dict | None = None, slot: str | None = None):
        """The symbol of an instance, or of the content under it when it is a scope operator
        (the act under a norm): what a within-shape such as (Time {over} {occasion}) names. Content that mints no
        symbol (a part-whole, a copular clause no Event filler names) has no event to name: refused, with the
        ``holder`` and its ``slot`` in the reason."""
        seen = set()
        while iid not in self.sym and iid not in seen:
            seen.add(iid)
            r = self.by_id[iid]
            t = self.cat[r["t"]]
            nxt = next((x for sn, sp in (t.get("slots") or {}).items() if sp["type"] == "refs"
                        for x in (r.get(sn) or []) if is_ref(x)), None)
            if nxt is None:
                break
            iid = nxt[1:]
        if iid not in self.sym:
            where = f"{holder['t']} {holder['id']}: slot {slot} reaches" if holder else "a shape reaches"
            raise EmitError([f"{where} @{iid}, which mints no symbol of its own, and a shape names its event "
                             f"(a flat predication is named only by an Event filler, which mints its state)"])
        return self.sym[iid]

    def substitute(self, expr, inst: dict, slots: dict, element_slot=None, element=None, within: bool = False):
        if isinstance(expr, list):
            out = []
            for y in (self.substitute(x, inst, slots, element_slot, element, within) for x in expr):
                if isinstance(y, _Splice):               # one term per alternative: each a part of this term
                    out.extend(y)
                elif y is not OMIT:
                    out.append(y)
            if out and out[0] == "And":                 # a shape's own conjunction absorbs a bundle that is one
                flat = ["And"]
                for x in out[1:]:
                    flat.extend(x[1:] if isinstance(x, list) and x and x[0] == "And" else [x])
                return flat
            return out
        tok = expr
        if tok == "@id":
            return self.sym[inst["id"]]
        if tok.startswith('"') and tok.endswith('"'):
            def rep(m):
                s = m.group(1)
                return str(element if s == element_slot else inst.get(s, ""))
            return Str(CAT._PLACEHOLDER.sub(rep, tok[1:-1]))
        m = CAT._PLACEHOLDER.fullmatch(tok)
        if m:
            s = m.group(1)
            return self.fill(inst, s, slots[s], element if s == element_slot else None, within, m.group(2))
        if tok == "$x" and inst.get("id") in self.member_variables():
            return self.member_variables()[inst["id"]]   # the member a shape writes $x for: named apart inside another's bundle
        return tok

    def atoms_of(self, iid: str, projecting: bool = False) -> list:
        """The atom terms an instance emits (scoped content rendered inside), its attachments' after its own."""
        return [term for term, _e, _owner in self.rendered(iid, projecting)]

    def rendered(self, iid: str, projecting: bool = False) -> list:
        """``(term, shape, instance)`` for an instance's own shapes followed by those of its
        attachments: an attachment (a filler slot with ``attaches: true``) is rendered wherever its
        head is — at the top level, inside a scope's bundle or inside a rule."""
        out = [(term, e, iid) for term, e in self.shapes_of(iid, projecting)]
        if not projecting:
            for a in self.attachments_of.get(iid, []):
                if a in self.sealed_attachments and iid in self.referent_content:
                    continue                             # rendered inside the scope whose content its head is
                out.extend(self.rendered(a))
        return out

    def shapes_of(self, iid: str, projecting: bool = False) -> list:
        """``(term, shape)`` pairs for an instance's own shapes; ``projecting`` selects the
        ``project: true`` shapes instead of the ordinary ones."""
        r = self.by_id[iid]
        if iid in self.retensed:                         # a denied condition, in one of the tenses its clause leaves open
            r = {**r, "tense": self.retensed[iid]}
        t = self.cat[r["t"]]
        terms = []
        self._within_of.pop(iid, None)                   # (alternatives: what this rendering takes from the scope over it)
        if not projecting:
            self.stated.add(iid)
            if self._inside is not None:                 # … inside the statement that is being written (``holds``)
                self._inside.append(iid)
        if iid in getattr(self, "description_only", ()):   # a time that is only a modifier's description
            return terms
        if iid in getattr(self, "untaken", ()):          # it could not take back what it names: it states nothing
            return terms
        on_demand = self.state_mode and self.is_on_demand(iid) and iid not in self.denied_flat()
        open_denied = {} if projecting else self.open_denied(iid)
        again = list(dict.fromkeys(tn for tenses in open_denied.values() for tn in tenses))
        for e, tense in [(e, tn) for e in t.get("emits") or [] for tn in [None] + again]:
            if e.get("within"):                          # rendered inside that slot's bundle, see within_terms
                continue
            if bool(e.get("project")) != projecting:
                continue
            if on_demand and not e.get("state"):         # inside a state rule a predication is its state binder, nothing else
                continue
            if e.get("states") and not self.state_binders(iid):   # a state rule needs a stative condition to bind
                continue
            if e.get("if_minted") and iid not in self.sym:   # the state of an anchored predication: only when minted
                continue
            if e.get("if_narrowed"):                     # a comparison class: true when narrowed; defined / opaque: its rule, or none
                n = self.narrow.get(iid)
                if n is None or (e["if_narrowed"] == "defined" and n["body"] is None) \
                        or (e["if_narrowed"] == "opaque" and (n["body"] is not None or n.get("stated"))):
                    continue
            if "if_filled" in e and r.get(e["if_filled"]) in (None, [], ""):
                continue
            if "when" in e and not holds(e["when"], r, self.lexicon_of(r, t)):
                continue
            if "if_stative" in e and not self.all_stative(r.get(e["if_stative"])):
                continue
            if "unless_stative" in e and self.all_stative(r.get(e["unless_stative"])):
                continue
            shape = parse_shape(e["atom"])
            for sym, cls in (e.get("declare") or {}).items():
                self.declare(sym, cls)
            if e.get("states"):
                self.state_mode += 1
            if e.get("top_level") and (iid in self.scope_of or self.home.get(iid) is not None):
                continue                                 # a lexical derivation only beside a stated fact, never inside a scope or a rule
            head = e.get("with_head") or e.get("mod_each")
            mods = self.mods_of(r, head) if head else []
            # a modified noun: with_head renders the class alone, then one narrowed class per modifier, then
            # (for two or more) all of them together; mod_each renders one per modifier and nothing else
            if mods and e.get("with_head"):
                passes = [("bare", None)]
                for m in mods:
                    if isinstance(m[1], Phrase) and self.mods_of(r, str(m[1])):
                        passes.append(("plain", m))      # a phrase whose own noun is narrowed: first with that noun alone
                    passes.append(("pick", m))
                passes += [("all", None)] if len(mods) > 1 else []
            elif mods and e.get("mod_each"):
                passes = [("pick", m) for m in mods]
            else:
                passes = [("all", None)]
            narrowing_lists = {}                          # each over a list that narrows a slot: that element alone narrows it
            if "each" in e:
                for sname, sspec in (t.get("slots") or {}).items():
                    nb = sspec.get("narrowed_by")
                    if e["each"] in ([nb] if isinstance(nb, str) else nb or []):
                        narrowing_lists[sname] = (t["slots"][e["each"]].get("restriction", "Mod"))
            outermost = self._outer is None              # this shape becomes a statement; what is rendered inside it
            if outermost:                                # asks whether that statement has its truth value (stated_term)
                self._outer = (iid, e)
            retensed = self.retensed
            if tense is not None:                        # the rule once more, its denied clauses in that tense
                self.retensed = {**retensed, **{d: tense for d, tenses in open_denied.items() if tense in tenses}}
            try:
                for kind, pick in passes:
                    if kind == "bare":
                        self.bare.add((iid, head))
                    elif kind in ("pick", "plain"):
                        self.mod_pick[(iid, head)] = pick
                        if kind == "plain":
                            self.bare.add((iid, str(pick[1])))
                    try:
                        if "each" in e:
                            slot = e["each"]
                            bundled = []                  # what the bundle is written from: each element's statement is, too
                            if t["slots"][slot]["type"] == "refs" and "{%s|shared}" % slot in e["atom"]:
                                self._open(outermost)                # what alternatives that are one predication share
                                elements = self.alternatives(iid, slot)[0]
                                bundled = self._taken(outermost)
                            elif t["slots"][slot]["type"] == "refs":
                                self._open(outermost)
                                b = self.bundle(r.get(slot) or [], iid)
                                bundled = self._taken(outermost)
                                elements = b[1:] if isinstance(b, list) and b and b[0] == "And" else [b]
                            else:
                                elements = r.get(slot) or []
                            for element in elements:
                                for sname, rhead in narrowing_lists.items():
                                    self.mod_pick[(iid, sname)] = (rhead, element)
                                try:
                                    self._open(outermost)
                                    term = self.stated_term(iid, e, self.substitute(shape, r, t["slots"], slot, element))
                                    term = self._close(outermost, iid, term, bundled)
                                    if tense is None or render(term) not in {render(x) for x, _e in terms}:
                                        terms.append((term, e))
                                finally:
                                    for sname in narrowing_lists:
                                        self.mod_pick.pop((iid, sname), None)
                        else:
                            self._open(outermost)
                            term = self.stated_term(iid, e, self.substitute(shape, r, t["slots"]))
                            term = self._close(outermost, iid, term)
                            if tense is None or render(term) not in {render(x) for x, _e in terms}:
                                terms.append((term, e))
                    finally:
                        self.bare.discard((iid, head))
                        if kind in ("pick", "plain"):
                            self.mod_pick.pop((iid, head), None)
                        if kind == "plain":
                            self.bare.discard((iid, str(pick[1])))
            finally:
                if outermost:
                    self._outer = None
                    self._inside = None
                if e.get("states"):
                    self.state_mode -= 1
                self.retensed = retensed
        return terms

    def _open(self, outermost: bool):
        """The outermost shape starts the term of a statement: what is rendered inside it is noted afresh."""
        if outermost:
            self._inside = []

    def _taken(self, outermost: bool) -> list:
        """… what has been rendered since (a bundle whose elements each become a statement), the noting closed."""
        inside, self._inside = (self._inside or [], None) if outermost else ([], self._inside)
        return inside

    def _close(self, outermost: bool, iid: str, term, also=()):
        """… and that term is done: the instances rendered inside it, beside its own, wait for ``add`` (``holds``) —
        with ``also`` (the bundle one of whose elements it is) and the periods that describe its comparison class,
        when the term holds that class."""
        if outermost:
            inside = [*also, *self._taken(True)]
            narrowed = self.narrow.get(iid)
            if self.narrowed_from.get(iid) and narrowed and render(narrowed["term"]) in render(term):
                inside += self.narrowed_from[iid]
            self._holds[id(term)] = [i for i in dict.fromkeys(inside) if i != iid]
        return term

    def within_terms(self, iid: str, slot: str) -> list:
        """The instance's ``within: <slot>`` shapes, rendered while that slot's bundle is being
        built (the caller has the bundle's overlay in place)."""
        r = self.by_id[iid]
        t = self.cat[r["t"]]
        terms = []
        for e in t.get("emits") or []:
            if e.get("within") != slot:
                continue
            if bool(e.get("states")) != bool(self.state_mode):   # a state rule's within shapes belong to it alone
                continue
            if "if_filled" in e and r.get(e["if_filled"]) in (None, [], ""):
                continue
            if "when" in e and not holds(e["when"], r, self.lexicon_of(r, t)):
                continue
            for sym, cls in (e.get("declare") or {}).items():
                self.declare(sym, cls)
            if "each" in e:                              # one shape per element of the slot (a During per condition)
                for element in r.get(e["each"]) or []:
                    if t["slots"][e["each"]].get("through_denial") and is_ref(element) and self.denied_by(element[1:]) is not None:
                        continue                         # a denied clause is no event or state for the shape to name
                    terms.append(self.substitute(parse_shape(e["atom"]), r, t["slots"], e["each"], element, within=True))
            else:
                terms.append(self.substitute(parse_shape(e["atom"]), r, t["slots"], within=True))
        return terms

    def attached(self, refs: list, scope_iid: str) -> list[str]:
        """The referents homed at this scope that belong to THIS slot's bundle: those mentioned by
        an instance the slot's references reach (a rule's premise bundle does not carry the
        conclusion's indefinites) — and, in the bundle of the question this scope seals, that question's
        asked words (a word in a lemma or a number slot is mentioned by nothing, and why names its event
        itself; no other bundle of the scope takes them: a factive's empty claim states nothing)."""
        core = set(self.inside(refs, scope_iid, with_homed=False))
        out: list[str] = []
        changed = True
        while changed:
            changed = False
            for iid in self.homed_in.get(scope_iid, []):
                if iid in out:
                    continue
                if any(m in core or m in out for m in self.mentions.get(iid, [])) or \
                        (self.embedded.get(iid) == scope_iid
                         and any(is_ref(x) and x[1:] in self.asked_clause.get(scope_iid, ()) for x in refs)):
                    out.append(iid)
                    changed = True
        return out

    def inside(self, refs: list, scope_iid: str, with_homed: bool = True) -> list[str]:
        """Every instance rendered within a bundle: the references, transitively, and the homed."""
        out, todo = [], [ref[1:] for ref in refs] + (self.attached(refs, scope_iid) if with_homed else [])
        while todo:
            iid = todo.pop(0)
            if iid in out:
                continue
            out.append(iid)
            r = self.by_id[iid]
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items():
                if spec["type"] == "refs" and spec.get("withdraws"):   # what it took, with what went along — no more
                    todo.extend(self.taken.get(iid, ()))
                elif spec["type"] == "refs":
                    todo.extend(x[1:] for x in (r.get(sname) or []) if is_ref(x))
            todo.extend(self.homed_in.get(iid, []))
            atts = self.attachments_of.get(iid, [])
            if iid in self.referent_content or iid in self.referent_over:
                atts = [a for a in atts if a in self.sealed_attachments]
            todo.extend(atts)
        return out

    def reach(self, iid: str) -> set:
        """Every instance rendered within the bundles of an instance's refs slots."""
        r = self.by_id[iid]
        refs = [x for s, sp in (self.cat[r["t"]].get("slots") or {}).items() if sp["type"] == "refs"
                for x in (r.get(s) or []) if is_ref(x) and x[1:] in self.by_id]
        return set(self.inside(refs, iid))

    def member_variables(self) -> dict:
        """Each distribution's member variable, by instance id. A distribution's shape names each member ``$x``. One
        rendered INSIDE another's bundle (the wardens said they will sing: each warden said it, and what each said
        holds of each of them) takes the next name that no range of the reply and no distribution around it has: with
        one name for both, the outer member would be read as the inner one too — each warden saying that HE, if one
        of them, will sing. An instance keeps its name wherever it is rendered. Taken once, from the reply's own
        symbols (``run``), before any bundle overlays them."""
        if self._member_variables is None:
            binders = [r["id"] for r in self.insts if any(sp.get("bind") for sp in (self.cat[r["t"]].get("slots") or {}).values())]
            reach = {b: self.reach(b) for b in binders}
            taken = {str(s) for s in self.sym.values() if isinstance(s, str) and s.startswith("$")}
            names = ["$x"] + [v for v in VARIABLES[1:] if v not in taken]
            self._member_variables = {}
            for b in binders:
                depth = sum(1 for o in binders if o != b and b in reach[o])
                self._member_variables[b] = names[depth] if depth < len(names) else f"$m{depth + 1}"
        return self._member_variables

    def member_variable(self, scope_iid: str) -> set:
        """The member variables of the distributions whose rule and this scope's rule are NESTED — the distribution is
        rendered inside the scope (if a ferret escapes, the wardens leave: the per-member rule is part of the
        consequence) or the scope inside the distribution's bundle (each warden leaves if a ferret escapes) — and the
        empty set when there is none. A rule nested with a distribution takes its own variables from the names its
        member does not have, or the two would be read as one: (PartOf $x <group>) said of the ferret."""
        names = self.member_variables()
        binders = [b for b in names if b != scope_iid]
        if not binders:
            return set()
        mine = self.reach(scope_iid)
        return {names[b] for b in binders if b in mine or scope_iid in self.reach(b)}

    def event_variables(self, scope_iid: str) -> tuple[dict, list]:
        """The scope instance's ``as_variable`` predications mapped to the event variables ``$e``,
        ``$e2`` …, and their non-rigid participants (an indefinite object, a group) mapped to free
        variables: the universally bound terms of a rule restricted to the clause's events. The
        predication's attachments are not participants: under ``|attachments`` they are skolemized over
        the event, elsewhere their symbols are the variables of ``attachment_variables``. A participant the text
        also mentions outside the rule is no variable of it (``stated_outside``). A STATE condition (if a ferret is
        hungry) has no event: in the state rule its state is the variable ``$s``, and in both of its rules what it
        is said of is bound as an event's participant is. The list returned holds the binders a consequence is a
        function of."""
        inst = self.by_id[scope_iid]
        mapping: dict[str, str] = {}
        evars: list[str] = []
        used = {str(s) for s in self.sym.values() if isinstance(s, str) and s.startswith("$")} | self.member_variable(scope_iid)
        free = [v for v in VARIABLES if v not in used]
        svars: list[str] = []
        pvars: list[str] = []
        for sname, sp in (self.cat[inst["t"]].get("slots") or {}).items():
            if sp["type"] != "refs" or not (sp.get("as_variable") or (self.state_mode and sp.get("state_variable"))):
                continue
            for rid, denial in self.condition_clauses(scope_iid, sname):
                if rid not in self.sym:
                    if rid in self.by_id and self.is_on_demand(rid):
                        if self.state_mode and denial is None:        # (a denied state is no state: it binds none)
                            sv = "$s" if not svars else f"$s{len(svars) + 1}"     # a stative condition: its state is the bound variable
                            mapping[rid] = sv
                            svars.append(sv)
                        if sp.get("as_variable"):         # … and what it is said of, when indefinite, a variable as an event's participant is
                            pvars.extend(self.bind_participants(rid, scope_iid, mapping, free, denial))
                    continue
                if not sp.get("as_variable"):
                    continue
                ev = "$e" if not evars else f"$e{len(evars) + 1}"
                mapping[rid] = ev
                evars.append(ev)
                self.bind_participants(rid, scope_iid, mapping, free, denial)
        # THE CLAUSE SEALED UNDER A PHRASE OF A RANGE (every barrow to mend; every plan to sell the granary) is described
        # of each member: its event is a variable of the premise, as a relative clause's is, and so is an indefinite it
        # alone brings in. It is no event of the rule — nothing in the consequent is a function of it (not in ``evars``).
        sealed = 0
        for sname, sp in (self.cat[inst["t"]].get("slots") or {}).items():
            if sp["type"] != "refs":
                continue
            for ref in inst.get(sname) or []:
                if not is_ref(ref) or ref[1:] not in self.by_id or not (self.cat[self.by_id[ref[1:]]["t"]].get("mints") or {}).get("variable"):
                    continue
                for a in self.under(ref[1:])[1:]:         # the range's attachments, and theirs
                    ar = self.by_id.get(a)
                    for s2, sp2 in ((self.cat[ar["t"]].get("slots") or {}).items() if ar else ()):
                        if sp2["type"] != "refs":
                            continue
                        for c in ar.get(s2) or []:
                            cid = c[1:] if is_ref(c) else None
                            sym = self.sym.get(cid)
                            if not isinstance(sym, str) or sym.startswith("$") or cid in mapping or self.is_rigid(cid):
                                continue
                            sealed += 1
                            mapping[cid] = "$e" if len(evars) + sealed == 1 else f"$e{len(evars) + sealed}"
                            r = self.by_id[cid]
                            for s3, sp3 in (self.cat[r["t"]].get("slots") or {}).items():
                                if sp3["type"] == "filler" and is_ref(r.get(s3)) and not sp3.get("attaches"):
                                    pid = r[s3][1:]
                                    psym = self.sym.get(pid)
                                    if isinstance(psym, str) and not psym.startswith("$") and pid not in mapping and not self.is_rigid(pid) \
                                            and not self.stated_outside(pid, scope_iid):
                                        mapping[pid] = free.pop(0) if free else f"$p{len(mapping)}"
                                        for m in self.bound_with(pid, scope_iid, mapping):
                                            mapping[m] = free.pop(0) if free else f"$p{len(mapping)}"
        # the binders a consequence is a function of: the events and, in a state rule, the states. In the flat rule of a
        # state condition there is neither, and the indefinites the condition is said of are the binders themselves
        return mapping, evars + svars + ([] if self.state_mode else pvars)

    def attachment_variables(self, scope_iid: str, mapping: dict) -> dict:
        """The symbols that the ATTACHMENTS of the scope instance's event-variable predications bring into the
        rule — an attachment's own (a time with no name) and the indefinite referents homed in this rule that
        only the attachments mention (a place, an instrument) — mapped to free variables. Where the clause is a
        rule's antecedent they are universally bound, like an indefinite participant: a singing in a barn is a
        singing in ANY barn, one on a Sunday a singing on any Sunday. A name, a definite and a named time are
        rigid and stay constants, and so does whatever the text also mentions outside the rule (a referent not
        homed here, a time another clause is anchored to): one symbol must not be a variable here and a constant
        there."""
        inst = self.by_id[scope_iid]
        out: dict[str, str] = {}
        used = {str(s) for s in self.sym.values() if isinstance(s, str) and s.startswith("$")} | {str(v) for v in mapping.values()} \
            | self.member_variable(scope_iid)
        free = [v for v in VARIABLES if v not in used]
        homed = list(self.homed_in.get(scope_iid, []))

        def take(iid):
            sym = self.sym.get(iid)
            if isinstance(sym, str) and not sym.startswith("$") and iid not in mapping and iid not in out and not self.is_rigid(iid):
                out[iid] = free.pop(0) if free else f"$a{len(out) + 1}"
                for m in self.bound_with(iid, scope_iid, {**mapping, **out}):       # made of others: they are bound with it
                    out[m] = free.pop(0) if free else f"$a{len(out) + 1}"

        chain: list[str] = []                             # the attachments, and theirs, in instance order
        for sname, sp in (self.cat[inst["t"]].get("slots") or {}).items():
            if sp["type"] != "refs" or not sp.get("as_variable"):
                continue
            clauses = self.condition_clauses(scope_iid, sname)
            homed += [h for d in dict.fromkeys(d for _c, d in clauses if d) for h in self.homed_in.get(d, [])]   # … and in a denial read through
            todo = [a for rid, _d in clauses if rid in mapping for a in self.attachments_of.get(rid, [])]
            while todo:
                a = todo.pop(0)
                if a in chain or a not in self.by_id or a in self.ties:
                    continue
                chain.append(a)
                todo.extend(self.attachments_of.get(a, []))
        for a in list(chain):                             # each attachment: its own symbol, then the referents it brings in
            if all(m in chain for m in self.mentions.get(a, [])):
                take(a)
            r = self.by_id[a]
            for sname, sp in (self.cat[r["t"]].get("slots") or {}).items():
                if sp["type"] == "filler" and not sp.get("attaches") and is_ref(r.get(sname)) and r[sname][1:] in homed:
                    take(r[sname][1:])
        changed = bool(out)
        while changed:                                    # and what those referents bring in themselves (a possessor)
            changed = False
            for iid in homed:
                if iid in out or iid in mapping:
                    continue
                if any(m in out for m in self.mentions.get(iid, [])):
                    before = len(out)
                    take(iid)
                    changed = changed or len(out) > before
        return out

    def under(self, iid: str) -> list:
        """An instance and its attachments, and theirs."""
        out, todo = [], [iid]
        while todo:
            x = todo.pop(0)
            if x not in out:
                out.append(x)
                todo.extend(self.attachments_of.get(x, []))
        return out

    def bundle(self, refs: list, scope_iid: str, spec: dict | None = None, slot: str | None = None, part: str | None = None):
        """The content of a scope: its referenced instances' atoms plus the referents homed here,
        plus the scope instance's own ``within: <slot>`` shapes. With ``bind`` / ``skolemize`` on
        the slot, symbols are overlaid while rendering; with ``as_variable`` predications in the
        scope, their events are variables, and ``part`` selects a predication's own atoms, its
        attachments (skolemized over the event) or both (``whole``: the attachments' symbols variables)."""
        refs = refs or []                                  # a list slot the reply leaves out lists nothing
        overlay = None
        mapping, evars = self.event_variables(scope_iid)
        participants = list(mapping)                     # the events and their participants, before the attachments' symbols
        if mapping and part not in ("own", "attachments"):   # there the attachments are the nuclear scope: skolemized, not bound
            mapping = {**mapping, **self.attachment_variables(scope_iid, mapping)}
        skolemize = bool(spec and spec.get("skolemize")) or part == "attachments"
        if mapping or (spec and (spec.get("bind") or skolemize)):
            overlay = dict(self.sym)
            overlay.update(mapping)
            inst = self.by_id[scope_iid]
            if spec.get("bind"):
                target = inst.get(spec["bind"])
                if is_ref(target):
                    overlay[target[1:]] = self.member_variables()[scope_iid]
            if skolemize:
                variables = []
                if spec and spec.get("bind") and is_ref(inst.get(spec["bind"])):
                    variables.append(self.member_variables()[scope_iid])
                slots = self.cat[inst["t"]].get("slots") or {}
                all_refs = [x for s2, sp2 in slots.items() if sp2["type"] == "refs" for x in (inst.get(s2) or []) if is_ref(x)]
                reached = set(self.inside(all_refs, scope_iid))
                for r2 in self.insts:
                    if r2["id"] in reached and (self.cat[r2["t"]].get("mints") or {}).get("variable"):
                        binder = self.scope_of.get(r2["id"])
                        if binder is not None and binder != scope_iid and binder in reached:
                            continue              # bound by a scope nested inside this bundle (a generic under a reported clause): not this bundle's variable
                        variables.append(self.sym[r2["id"]])
                variables.extend(evars)
                taken: dict[str, str] = {}                # a function term -> the instance it names, in this bundle
                for iid in self.inside(refs, scope_iid):
                    m = self.cat[self.by_id[iid]["t"]].get("mints") or {}
                    if not m or self.is_rigid(iid) or iid in mapping or not variables:
                        continue                              # no variable in scope: the constant stays
                    if self.alias.get(iid) in overlay and iid in self.sym:
                        overlay[iid] = overlay[self.alias[iid]]   # the same event as the first alternative: the same function
                        continue
                    outer: list = []
                    if iid in self.sym and isinstance(self.sym[iid], list):   # already a function of an outer scope's variables
                        stem, outer = self.sym[iid][0], list(self.sym[iid][1:])   # (a distribution over a conditional over the same event)
                    elif iid in self.sym:
                        stem = self.sym[iid].rsplit("_", 1)[0]
                    elif self.state_mode and m.get("on_demand"):
                        stem = "sk_" + self.mint_stem(self.by_id[iid])   # a stative consequence: its state, a function of the binders
                    else:
                        continue
                    args = outer + [v for v in variables if v not in outer]
                    if taken.get(render([stem] + args), iid) != iid and isinstance(self.sym.get(iid), str):
                        stem = self.sym[iid]              # two things of one stem under one rule (his mother: the person, and
                    taken[render([stem] + args)] = iid    # the state of being it): the later one keeps its number, sk_mother_2
                    overlay[iid] = [stem] + args
                    self.sk_functions[(stem, len(args))] = m.get("id", "Entity")
        saved = self.sym
        if overlay is not None:
            self.sym = overlay
        pushed = False
        try:
            terms = []
            ref_ids = [ref[1:] for ref in refs if is_ref(ref)]
            if slot and part is None and any(self.is_scope(rid) for rid in ref_ids):
                # a scope operator under this slot (a norm under a frequency): the within shapes belong
                # inside the operator's own bundle, beside the act they describe, not beside the operator
                self.pending_within.append(self.within_terms(scope_iid, slot))
                pushed = True
            if part in ("own", "whole"):                 # the predication's own atoms and its participants'
                for rid in ref_ids:
                    terms.extend(term for term, _e in self.shapes_of(rid))
                for pid in participants:
                    if pid not in ref_ids and pid in self.homed_in.get(scope_iid, []):
                        terms.extend(self.atoms_of(pid))
            if part in ("attachments", "whole"):         # the predication's attachments, and what only they mention
                rest = [iid for iid in self.attached(refs, scope_iid) if iid not in participants]
                for rid in ref_ids:
                    for a in self.attachments_of.get(rid, []):
                        terms.extend(self.atoms_of(a))
                        if part == "whole":              # what an attachment brings in is read right after it
                            under = self.under(a)
                            for iid in [i for i in rest if any(m in under for m in self.mentions.get(i, []))]:
                                terms.extend(self.atoms_of(iid))
                                rest.remove(iid)
                for iid in rest:
                    terms.extend(self.atoms_of(iid))
            if part not in ("own", "attachments", "whole"):
                for ref in refs:
                    rid = ref[1:]
                    if rid in self.referent_content or rid in self.referent_over:   # a presupposed referent: its sealed attachments state the clause
                        for a in self.attachments_of.get(rid, []):
                            if a in self.sealed_attachments:
                                terms.extend(self.atoms_of(a))
                    else:
                        terms.extend(self.atoms_of(rid))
                # what the rule's condition binds is stated there, once: the consequence that speaks of it again (if a
                # ferret escapes, Wren catches it) does not conclude what the condition already requires
                stated = self.condition_bound(scope_iid, mapping) if mapping and spec and spec.get("skolemize") else set()
                for iid in self.attached(refs, scope_iid):
                    if iid not in stated:
                        terms.extend(self.atoms_of(iid))
            if slot and part is None and not pushed:
                terms.extend(self.within_terms(scope_iid, slot))
                if self.pending_within and not any(self.is_scope(rid) for rid in ref_ids):
                    terms.extend(self.pending_within.pop())         # the innermost bundle takes the outer scope's within shapes
        finally:
            self.sym = saved
            if pushed and self.pending_within:
                self.pending_within.pop()                            # never consumed (no content bundle under the operator)
        return terms[0] if len(terms) == 1 else ["And"] + terms

    def alternatives(self, iid: str, slot: str) -> tuple[list, list]:
        """``(shared, apart)`` for a refs slot of alternatives (the module doc): ``apart`` one term per alternative —
        its own bundle: its atoms, its attachments', and the indefinites homed here that it alone mentions —, and
        ``shared`` the atoms every alternative holds, taken out of ``apart``, when the alternatives are one predication
        (``one_predication``: one event symbol) and each still differs from the others by something. Otherwise
        ``shared`` is empty and the alternatives are whole. Rendered afresh at every call, under whatever symbols the
        enclosing bundle has put in place: nothing here is kept between two shapes."""
        r = self.by_id[iid]
        spec = self.cat[r["t"]]["slots"][slot]
        refs = [x for x in (r.get(slot) or []) if is_ref(x)]
        merged = any(x[1:] in self.alias for x in refs)
        # the within shapes of a scope over this instance (a frequency's time of each occasion) name the act: with one
        # event they are part of what the alternatives share, otherwise the first alternative's, whose event they name.
        # Taken once a rendering of the instance (``shapes_of`` starts it afresh): its shapes all read the same.
        if iid not in self._within_of:
            self._within_of[iid] = self.pending_within.pop() if self.pending_within else []
        outer = self._within_of[iid]
        lists = []
        for k, ref in enumerate(refs):
            b = self.bundle([ref], iid, spec)
            atoms = list(b[1:]) if isinstance(b, list) and b and b[0] == "And" else [b]
            lists.append(atoms + (outer if merged or k == 0 else []))
        whole = [atoms[0] if len(atoms) == 1 else ["And"] + atoms for atoms in lists]
        if not merged:
            return [], whole
        keys = [{render(a) for a in atoms} for atoms in lists]
        shared = [a for a in lists[0] if all(render(a) in k for k in keys[1:])]
        held = {render(a) for a in shared}
        rest = [[a for a in atoms if render(a) not in held] for atoms in lists]
        if not shared or not all(rest):
            return [], whole
        return shared, [atoms[0] if len(atoms) == 1 else ["And"] + atoms for atoms in rest]

    def truth_of(self, inst: str, rule: dict | None = None) -> tuple:
        """The instance's truth value from its template's layered ``truth`` rules — or from ``rule``, a shape's
        own — else the default."""
        r = self.by_id[inst]
        rule = rule or self.cat[r["t"]].get("truth")
        if not rule:
            return DEFAULT_STV
        if rule.get("inherit"):                     # a scope operator asserts nothing of its own
            refs = [x for x in (r.get(rule["inherit"]) or []) if is_ref(x) and x[1:] in self.by_id]
            return self.truth_of(refs[0][1:]) if len(refs) == 1 else DEFAULT_STV

        def lookup(clause, source):
            v = source.get(clause["slot"])
            if v is None:
                return None
            values = {str(k).lower(): x for k, x in (clause.get("values") or {}).items()}
            return values.get(str(v).lower())

        def pick(clauses, fallback):
            for c in clauses if isinstance(clauses, list) else [clauses]:
                if isinstance(c, (int, float)):
                    return float(c)
                if not isinstance(c, dict):
                    continue
                if c.get("from"):
                    for ref in r.get(c["from"]) or []:
                        tgt = self.by_id.get(ref[1:]) if is_ref(ref) else None
                        got = lookup(c, tgt) if tgt is not None else None
                        if got is not None:
                            return float(got)
                else:
                    got = lookup(c, r)
                    if got is not None:
                        return float(got)
            return fallback

        return (pick(rule.get("strength", []), DEFAULT_STV[0]), pick(rule.get("confidence", []), DEFAULT_STV[1]))

    def fallback_strength(self, tid: str) -> float | None:
        """The strength a template's ``truth`` rule gives when no field of the instance sets one — None for a
        template with no truth value of its own (no rule, or ``inherit``: the truth value of what it holds)."""
        rule = self.cat[tid].get("truth")
        if not rule or rule.get("inherit"):
            return None
        clauses = rule.get("strength", [])
        for c in clauses if isinstance(clauses, list) else [clauses]:
            if isinstance(c, (int, float)):
                return float(c)
        return DEFAULT_STV[0]

    def held_in(self, holder: dict, iid: str) -> str | None:
        """The consuming refs slot of ``holder`` that lists the instance."""
        return next((s for s, spec in (self.cat[holder["t"]].get("slots") or {}).items()
                     if consumes(spec, holder, self.lexicon_of(holder, self.cat[holder["t"]]))
                     and "@" + iid in (holder.get(s) or [])), None)

    def takes_strength(self, holder: dict, slot: str | None, strength: float, rule: dict | None = None) -> str | None:
        """How the holder's truth value — its template's rule, or ``rule``, a shape's own — takes over the strength of
        what ``slot`` holds: "inherit" (the holder asserts nothing itself and passes the value upward), "from" (it
        reads the value into its own), None (it does not: that strength is in no statement of this holder)."""
        if slot is None:
            return None
        own = rule is None
        rule = (self.cat[holder["t"]].get("truth") or {}) if own else rule
        if self.truth_of(holder["id"], None if own else rule)[0] != strength:
            return None
        if rule.get("inherit") == slot:
            return "inherit"
        clauses = rule.get("strength", [])
        if any(isinstance(c, dict) and c.get("from") == slot for c in (clauses if isinstance(clauses, list) else [clauses])):
            return "from"
        return None

    def keeps_truth(self, iid: str) -> bool:
        """Does the statement being rendered (``self._outer``: its instance and its shape) have the truth value of
        this instance? The instance's own statement has; so has the statement of a holder that takes the value over,
        link by link upward (``takes_strength``: a negation or a modal over one clause, a rule reading its weak norm);
        and so has a PROJECTED copy — a factive's clause at the top level — which ``run`` states at the clause's own
        truth value."""
        owner, e = self._outer
        strength = self.truth_of(iid)[0]
        cur = iid
        while cur != owner:
            holder = self.by_id.get(self.scope_of.get(cur))
            if holder is None:
                return False                             # written here without being held: another statement's truth value
            slot = self.held_in(holder, cur)
            if holder["id"] == owner:
                if e.get("project"):
                    return True
                if e.get("stv") or not self.takes_strength(holder, slot, strength, e.get("truth")):
                    return False
            elif not self.takes_strength(holder, slot, strength):
                return False
            cur = holder["id"]
        return True

    def stated_term(self, iid: str, e: dict, term):
        """A shape's term AS THE STATEMENT BEING RENDERED CAN STATE IT. A truth value exists on a statement only; an
        instance rendered inside another's term brings its term and nothing else. For an instance whose truth value
        is not the default, in a shape that takes the instance's truth value (no ``stv`` / ``truth`` of the shape's
        own):
        * the statement HAS that truth value (``keeps_truth``) — the term stands; under a ``project: true`` shape the
          truth value is remembered for the term, and ``run`` states the projected copy at it;
        * it has not, the strength is a DENIAL (below ``DENIAL_BELOW``) and the term is a rule — the denial is written
          into the term, ``(Implication A (Not B))``: "Ottoline said that nobody has a key" states
          ``(Theme sk_say_1 (Implication (Member $x person) (Not (And …))))``. For "no" the same claim as the rule at
          strength 0; for few / seldom the bare rule over Not, as "they do not …" is written;
        * it has not, and there is no consequent to negate (a hedge's clause, a class statement) or the strength is
          no denial — the term stands and ``dropped_truth`` reports the strength as in no statement."""
        if self._outer is None or e.get("stv") or e.get("truth"):
            return term
        truth = self.truth_of(iid)
        if truth == DEFAULT_STV:
            return term
        if self.keeps_truth(iid):
            if self._outer[1].get("project") and self._outer[0] != iid:
                self.clause_truth[(self._outer[0], render(term))] = truth
            return term
        if (truth[0] < DENIAL_BELOW and self.fallback_strength(self.by_id[iid]["t"]) is not None
                and isinstance(term, list) and len(term) == 3 and term[0] == "Implication"):
            self.denial_written.add(iid)
            return ["Implication", term[1], ["Not", term[2]]]
        return term

    def dropped_truth(self) -> list[dict]:
        """THE TRUTH VALUES THIS EMISSION WROTE INTO NO STATEMENT. A statement's truth value is its top instance's;
        an instance rendered INSIDE another's term brings its term only. So when a template gives an instance a
        truth value of its own — a rule its quantifier's, a frequency its adverb's, a hedge its word's, a norm its
        weakness — and a scope holds the instance, that value is written only where the holder takes it over: a
        scope operator that asserts nothing itself (``truth: {inherit: <slot>}`` — a negation, a modal, an
        evidential over ONE clause) passes it upward, and a rule reads fields of what it holds (``from: <slot>``: a
        weak norm under a bare generic). Under every other holder — the content of a report or a belief, a
        condition, a purpose — the statement has the holder's truth value and the instance's own is in none:
        "nobody has a key" is a rule at strength 0.0, and "Ottoline said that nobody has a key" states
        ``(Theme sk_say_1 (Implication (Member $x person) …))`` at (1.0, 0.99), the rule without its denial.

        One entry per such instance whose strength is not its template's fall-back (the value it has when nothing
        is stated: a bare generic, a plain norm): ``{"inst", "strength", "fallback", "holder", "slot", "denied"}`` —
        the holder is the first one, from the instance upward, that does not take the strength over. A holder that
        takes it into a truth value of its own (the rule over a weak norm) answers for it from there on, with an
        entry of its own if it is dropped in turn. ``denied``: the strength is a denial and the instance a rule, so
        the denial WAS written — into the term (``stated_term``); what no statement carries then is how strong the
        denial is. The confidence is not looked at (``validate``: denial-not-stated, strength-not-stated)."""
        out = []
        for r in self.insts:
            fallback = self.fallback_strength(r["t"])
            if fallback is None or r["id"] not in self.scope_of or r["id"] in self.withdrawn:
                continue                                    # (what was taken back has no statement to carry a strength)
            strength = self.truth_of(r["id"])[0]
            if strength == fallback:
                continue
            cur = r["id"]
            while cur in self.scope_of:
                holder = self.by_id[self.scope_of[cur]]
                slot = self.held_in(holder, cur)
                how = self.takes_strength(holder, slot, strength)
                if how == "inherit":
                    cur = holder["id"]                      # asserts nothing itself: the value goes up with it
                    continue
                if how is None:
                    out.append({"inst": r["id"], "strength": strength, "fallback": fallback, "holder": holder["id"],
                                "slot": slot, "denied": r["id"] in self.denial_written})
                break                                       # "from": taken into the holder's own truth value
        return out

    def add(self, term, owner: str, inst: str, stv=None):
        """One statement of the output, named after the instance that states it. A statement the text has already
        stated at the same truth value is written ONCE: two names for one statement would reach a reasoner as two
        pieces of evidence (Joost's town is the largest walled town says once that the thing is a town, although
        the noun phrase and the predicate both hold the word). At another truth value it is another claim: kept.
        The record keeps ``holds``: the instances rendered inside the statement (``shapes_of``), and the instance of
        a second writing of it — the one statement is written from that instance too."""
        stv = (float(stv[0]), float(stv[1])) if stv else self.truth_of(inst)
        if self.well_formed_only:                         # the default mode: what is not well formed is not written
            wrong = WF.problems(term) + WF.truth_problems(stv)   # (``tmpl.wellformed``: an empty bundle, a leaked None, a
            if wrong:                                     # dropped argument — whatever produced it)
                raise EmitError([f"{owner} {inst}: the statement {WF.shown(term)} is not well formed — {'; '.join(wrong)}"],
                                [{"id": inst}])
        head = term[0] if isinstance(term, list) else str(term)
        key = (render(term), stv[0], stv[1])
        holds = self._holds.pop(id(term), [])
        if key in self._written:
            first = self._record_of[key]
            first["holds"] += [i for i in dict.fromkeys([inst, *holds]) if i != first["inst"] and i not in first["holds"]]
            return
        self._written.add(key)
        base = slug(f"{inst}_{head}")
        n = self._names.get(base, 0) + 1
        self._names[base] = n
        name = base if n == 1 else f"{base}_{n}"
        self._record_of[key] = {"name": name, "term": term, "truth": [stv[0], stv[1]], "owner": owner, "inst": inst,
                                "holds": holds}
        self.out.append(self._record_of[key])

    def held(self) -> dict:
        """``holds`` (the module doc): statement name → the instances it is written from beside its own. An instance
        that no statement is written from — it has no shape of its own to state and nothing renders it — is held by
        the statements that name its symbol: nowhere else does it show. An ATTACHMENT no statement is written from
        (it has no symbol, and every atom of its shape waits for a slot or a tense this instance does not have: an
        existential of a thing, or in the present) reads a clause that has no content but its head's: it is held by
        the statements that name its HEAD's symbol."""
        reached = {s["inst"] for s in self.out} | {i for s in self.out for i in s["holds"]}
        def names(term, sym) -> bool:
            return term == sym or (isinstance(term, list) and any(names(x, sym) for x in term))
        for r in self.insts:
            iid = r.get("id")
            if iid in reached or iid not in self.stated:
                continue
            sym = self.sym.get(iid) or self.sym.get(self.attach_head(r) or "")
            if sym is None:
                continue
            for s in self.out:
                if names(s["term"], sym):
                    s["holds"].append(iid)
        return {s["name"]: list(s["holds"]) for s in self.out if s["holds"]}

    # ---------------------------------------------------------------- declarations
    def declare(self, sym, cls):
        if isinstance(sym, (list, Str)) or sym is None or is_ref(str(sym)) or str(sym).startswith("$"):
            return
        self.types.setdefault(str(sym), set()).add(cls)

    def type_table(self) -> tuple[dict, list]:
        """The symbols' types as data: ``types`` symbol → classes (sorted; ``Instance`` beside an instance
        subtype), ``functions`` the skolem functions' ``{"stem", "arity", "classes"}`` — the lowering writes them."""
        for r in self.insts:
            if r["id"] in getattr(self, "description_only", ()):   # emits nothing, so declares nothing
                continue
            t = self.cat[r["t"]]
            m = t.get("mints")
            if m and r["id"] in self.sym:
                self.declare(self.sym[r["id"]], m["id"])
                also = m.get("also") or {}                  # extra classes: a list, or {class: slot} when the slot is filled
                for cls, slot in (also.items() if isinstance(also, dict) else [(c, None) for c in also]):
                    if slot is None or r.get(slot) not in (None, False, "", []):
                        self.declare(self.sym[r["id"]], cls)
            for sname, spec in (t.get("slots") or {}).items():
                v = r.get(sname)
                if spec["type"] == "number" and is_ref(v) and self.is_asked(v[1:]) and v[1:] in self.sym:
                    self.declare(self.sym[v[1:]], "Number")         # the asked word stands for a number (how many, how much)
                    continue
                if v is None or (spec["type"] not in ("filler", "lemma", "list")
                                 and not (spec["type"] == "enum" and spec.get("class"))):   # an enum of words that are symbols (a compass word)
                    continue
                cls = spec.get("class")
                if cls == "String":                         # words as written (an alias): quoted strings, not symbols
                    continue
                for x in (v if isinstance(v, list) else [v]):
                    if is_ref(x) and spec["type"] == "lemma" and cls and self.is_asked(x[1:]) and x[1:] in self.sym:
                        apart = self.asked_part(x, spec)            # a part answered apart (a unit) has a symbol of its own
                        self.declare(apart or self.sym[x[1:]], cls)  # the asked word stands for a word of the slot's class
                        continue
                    if is_ref(x) or isinstance(x, (int, float)) or not cls:
                        continue
                    self.declare(x, cls)
        types = {}
        for sym in sorted(self.types):
            full = set(self.types[sym])
            if full & set(INSTANCE_SUBTYPES):
                full.add("Instance")
            types[sym] = sorted(full)
        functions = [{"stem": stem, "arity": arity,                   # skolem functions: (sk_letter $x) is an Entity
                      "classes": sorted({cls, "Instance"} if cls in INSTANCE_SUBTYPES else {cls})}
                     for (stem, arity), cls in sorted(self.sk_functions.items())]
        return types, functions

    def declarations(self) -> list[str]:
        """The type declarations, in the notation (``tmpl.lower``)."""
        types, functions = self.type_table()
        return NOTATION.declarations(types, functions)

    # ---------------------------------------------------------------- run
    def prepare(self):
        """Slot defaults, and the text's reference time: an instance referencing the reserved id
        ``now`` gets a ``reference-time`` instance, with calendar fields when the item carries a
        ``reference_time`` (ISO date, optionally with a clock time)."""
        for r in self.insts:
            t = self.cat.get(r.get("t")) or {}
            for sname, spec in (t.get("slots") or {}).items():
                if "default" in spec and r.get(sname) in (None, "", []) and self.shape_uses(t, sname, r, spec["default"]):
                    r[sname] = spec["default"]
        if "now" in self.by_id or "reference-time" not in self.cat:
            return
        referenced = any(is_ref(v) and v[1:] == "now" for r in self.insts for v in r.values() if isinstance(v, str))
        if not referenced:
            return
        anchor = {"t": "reference-time", "id": "now"}
        anchor.update(reference_fields(self.item.get("reference_time")))
        self.insts.append(anchor)
        self.by_id["now"] = anchor

    def revisions(self) -> list[dict]:
        """Per instance with a slot that takes back (``withdraws``), in instance order: ``{"inst", "slot", "names",
        "took", "untaken", "holds"}`` — the claims the slot names, those it took (none while its ``consumes_when``
        is false, and none when one of them could not be taken), those it could not take with the reason (and,
        where another instance had taken every one of them back and nothing is left to take, that instance under
        ``already``), and every instance the taking encloses: the claims, what they hold in turn, their attachments,
        the indefinites that they alone mention, and what a taken instance had put in its claim's place. Where a
        taking was undone (the module doc), also ``"undoes"`` — the instances whose own taking this one undid — and
        ``"undone_by"``."""
        out = []
        for r in self.insts:
            for sname, spec in (self.cat[r["t"]].get("slots") or {}).items():
                if spec["type"] != "refs" or not spec.get("withdraws"):
                    continue
                names = list(dict.fromkeys(x[1:] for x in (r.get(sname) or []) if is_ref(x)))
                all_taken = self.taken.get(r["id"], [])
                took = [x for x in all_taken if x in names]
                holds = [i for i in self.inside(["@" + x for x in all_taken], r["id"]) if i != r["id"]] if took else []
                holds = [i for i in holds if not (i in all_taken and self.is_claim_referent(i))]   # the thing itself stays stated
                entry = {"inst": r["id"], "slot": sname, "names": names, "took": took,
                         "untaken": [u for u in self.untaken.get(r["id"], [])
                                     if u["id"] in names or any(u["id"] in self.in_place(n) for n in names)], "holds": holds}
                undoes = [x for x in all_taken if self.undone.get(x) == r["id"]]
                if undoes:
                    entry["undoes"] = undoes
                if r["id"] in self.undone:
                    entry["undone_by"] = self.undone[r["id"]]
                out.append(entry)
        return out

    def shape_uses(self, t: dict, slot: str, r: dict, default=None) -> bool:
        """Would some shape that mentions the slot -- as ``{slot}`` in its atom, or by name in its
        ``when`` -- fire for this instance with the default in place (its other conditions given)?
        A default is applied only then, so an unused anchor is not conjured."""
        filled = dict(r, **{slot: default})
        for e in t.get("emits") or []:
            in_atom = "{" + slot + "}" in e.get("atom", "")
            in_when = bool(re.search(r"(?<![a-z_])" + re.escape(slot) + r"(?![a-z_])", e.get("when", "")))
            if not (in_atom or in_when):
                continue
            if "if_filled" in e and e["if_filled"] != slot and r.get(e["if_filled"]) in (None, [], ""):
                continue
            if "when" in e and not holds(e["when"], filled, self.lexicon_of(r, t)):
                continue
            return True
        return False

    def compute_description_only(self):
        """The times that are only a description: a year before a noun (a 1923 tractor narrows to
        ``(Narrow tractor (Mod (Year 1923)))``) or a period as a comparison class (``Within``), with
        no event of their own and named by no other slot. Their own atoms would describe a time
        nothing refers to, so they emit none."""
        desc_uses, sym_uses = {}, {}
        for r in self.insts:
            t = self.cat[r["t"]]
            within = (t.get("narrowing") or {}).get("within")
            for sname, spec in (t.get("slots") or {}).items():
                vals = r.get(sname)
                for v in (vals if isinstance(vals, list) else [vals]):
                    if is_ref(v):
                        uses = desc_uses if (spec.get("type") == "list" and spec.get("ids")) or sname == within else sym_uses
                        uses[v[1:]] = uses.get(v[1:], 0) + 1
        self.description_only = {r["id"] for r in self.insts
                                 if self.cat[r["t"]].get("period") and r.get("event") in (None, "")
                                 and desc_uses.get(r["id"]) and not sym_uses.get(r["id"])}

    def run(self) -> dict:
        self.prepare()
        self.embedded, self.asked_clause = embedded_asked(self.insts, self.cat)
        problems = self.check()
        if problems:
            raise EmitError(problems, [{**self.problem_pieces.get(p, {}), "detail": p} for p in problems])
        self.assign_symbols()
        self.compute_homes()
        self._member_variables = None
        self.member_variables()                             # from the reply's own symbols, before a bundle overlays them
        self.compute_description_only()
        self.compute_antecedents()
        self.compute_narrowing()
        self.stated = set()                                 # from here on: what the statements are rendered from
        self.denial_written, self.clause_truth = set(), {}  # … and what stated_term decides for them
        for r in self.insts:
            iid = r["id"]
            if iid in self.scope_of or self.home.get(iid) is not None or iid in self.head_of:
                continue                                    # rendered inside a scope, or with its head
            if iid in self.members_only:
                continue                                    # a measure under a distribution: each member's, in the rule alone
            for term, e, owner in self.rendered(iid):
                self.add(term, self.by_id[owner]["t"], owner, e.get("stv") or (self.truth_of(owner, e["truth"]) if e.get("truth") else None))
        defined = set()
        for r in self.insts:                                    # presuppositions: top level, any scope
            for term, e in self.shapes_of(r["id"], projecting=True):
                if e.get("if_narrowed"):                        # one definition per comparison class and text
                    if render(term) in defined:
                        continue
                    defined.add(render(term))
                # a projected clause is stated at its own truth value, as the clause alone would be (stated_term);
                # a shape with a truth value of its own (a link at its certainty) at that one
                self.add(term, r["t"], r["id"], e.get("stv") or (self.truth_of(r["id"], e["truth"]) if e.get("truth") else None)
                         or self.clause_truth.get((r["id"], render(term))))
        fired: dict[str, int] = {}
        for r in self.insts:
            fired[r["t"]] = fired.get(r["t"], 0) + 1
        types, functions = self.type_table()
        emitted = {"records": [{"name": s["name"], "term": s["term"], "truth": s["truth"], "owner": s["owner"],
                                "inst": s["inst"]} for s in self.out],
                   "types": types, "functions": functions}
        text = NOTATION.notation(emitted)                       # the records as text, for the callers that read text
        # what was TAKEN BACK and rendered by no shape: withdrawn on purpose, with whatever its instance holds beside
        revisions = self.revisions()
        gone = {i for v in revisions for i in v["holds"] if i not in self.stated}
        self.withdrawn = [r["id"] for r in self.insts if r["id"] in gone and r["id"] not in self.description_only]
        # an instance no shape was rendered for: the scope, the rule or the head that holds it left it out. Nothing
        # of a parse may vanish unseen, so the result names it (``validate``: instance-not-stated).
        unstated = [r["id"] for r in self.insts if r["id"] not in self.stated and r["id"] not in self.description_only
                    and r["id"] not in gone]
        return {"id": self.item.get("id"), **emitted, "unstated": unstated, "dropped_truth": self.dropped_truth(),
                "withdrawn": list(self.withdrawn), "revisions": revisions,
                "holds": self.held(),
                "statements": text["statements"],
                "detail": [{"name": s["name"], "term": render(s["term"]), "owner": s["owner"], "inst": s["inst"]}
                           for s in self.out],
                "declarations": text["declarations"],
                "fired": {k: fired[k] for k in sorted(fired)},
                "unmapped": self.item.get("unmapped") or []}


def carried(insts: list, catalog: dict) -> dict:
    """``{a carried instance: the instance that carries it}`` — a filler slot with ``carries: true`` (a depictive's
    state: arrived tired) names a predication that is no clause of its own: it is rendered wherever the instance that
    names it is, hence wherever that one's head is, and like an attachment it is never listed in a scope. It reads
    the instances as they come: a malformed one is skipped here and reported by the emitter's check."""
    ids = {r.get("id") for r in insts if isinstance(r, dict)}
    out: dict = {}
    for r in insts:
        if not isinstance(r, dict) or not isinstance(r.get("id"), str) or r.get("t") not in catalog:
            continue
        for sname, spec in (catalog[r["t"]].get("slots") or {}).items():
            v = r.get(sname)
            if spec.get("type") == "filler" and spec.get("carries") and isinstance(v, str) and is_ref(v) and v[1:] in ids:
                out.setdefault(v[1:], r["id"])
    return out


def emit(item: dict, catalog: dict | None = None, well_formed_only: bool = True) -> dict:
    """Instances -> statements + declarations. Raises EmitError on malformed instances — and on a statement that
    would not be well formed (``tmpl.wellformed``: an empty bundle, a slot a shape needs left out), naming the
    instance that would have stated it. ``well_formed_only=False`` is the improvise mode's (``tmpl.partial``): such a
    statement is written as it comes, and the type check reports it."""
    if catalog is None:
        catalog = CAT.load()
    return _Emitter(item, catalog, well_formed_only=well_formed_only).run()


def run_emitter(item: dict, catalog: dict | None = None, unknown_lexicon: bool | None = None, well_formed_only: bool = True):
    """``(result, emitter)``: the emission and the emitter that made it, for a caller that reads its tables — the
    symbols, the attachments, the scopes (``tmpl.query`` turns a question's records into a query). Raises EmitError."""
    if catalog is None:
        catalog = CAT.load()
    em = _Emitter(item, catalog, unknown_lexicon, well_formed_only)
    return em.run(), em


def truth_value(inst_id: str, instances: list, catalog: dict) -> tuple:
    """The truth value the statement of one instance gets — its template's layered ``truth`` rules, a scope
    operator's from the clause it scopes — read without emitting anything (``tmpl.partial`` asks whether a rule or
    a hedge is a negative one)."""
    return _Emitter({"instances": instances}, catalog).truth_of(inst_id)


def placement(instances: list, catalog: dict) -> dict | None:
    """Where the emitter would write each instance — ``{id: (the scope that holds it, the instance it follows, the
    scope a referent is homed in, the rule it is a function of, the referent a tying instance follows, stated by
    its rule alone, a presupposed referent's sealing scope, the same under a distribution, sealed with it, a time
    that is only a description, a flat predication whose state something asks for)}`` — read without emitting
    anything; None when the instances cannot be placed at all (an unknown template, an instance with no id).
    ``tmpl.partial`` compares it before and after leaving a piece out: nothing that is kept may be written
    anywhere else, or otherwise, than the whole reply would have written it. None, too, for a reply with an
    instance written inside itself (``scope_cycles``): its homes have no end."""
    em = _Emitter({"instances": instances}, catalog)
    try:
        em.prepare()
        if em.scope_cycles():
            return None
        em.compute_homes()
        em.compute_description_only()
        asked_for = {i for i in em.demanded() if i in em.by_id and (em.cat[em.by_id[i]["t"]].get("mints") or {}).get("on_demand")}
    except (KeyError, TypeError, AttributeError):
        return None
    return {i: (em.scope_of.get(i), em.head_of.get(i), em.home.get(i), em.dependent.get(i), em.ties.get(i),
                i in em.members_only, em.referent_content.get(i), em.referent_over.get(i), i in em.sealed_attachments,
                i in em.description_only, i in asked_for)
            for i in em.by_id}
