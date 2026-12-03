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
                  are one claim, so that the sharing is not lost.
    a state       ``(Member x k)`` is the one-place predicate ``(k x)``; a relation keeps its two places,
                  ``(near a b)``; having is ``(has owner thing)``.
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
    a rule        the variables are bound: ``(forall ($x) (implies (badger $x) (exists ($e) (and (sleep $e) …))))``.
    what someone  a saying or an attitude with its content is ``(says x P)``, ``(believes x P)`` — the notation's own
    says or holds two heads — or, OURS, the attitude word as parsed, ``(know x P)``, ``(aware x P)``; a saying with an
                  addressee, a time or a manner keeps the event form, the clause as its ``content``. A question is
                  the asking, ``(asks <speaker> P)`` (the asked word a bound variable, a choice an ``or``), a command
                  the requesting, ``(requests <speaker> P)``, the act the addressee's. A kind that is asked for is
                  the variable in the predicate's place: what is he, ``(exists ($q) ($q lamine-1))``; what did she
                  do, ``(exists ($e $q) (and ($q $e) (agent $e yusra-1)))``.
    two clauses   a reason or a contrast the text states between two clauses is a claim of its own beside theirs,
                  each part written as it stands alone and a denied part under ``not``:
                  ``(because REASON RESULT)``, ``(although CONCESSION MAIN)``; an aim is the action's ``purpose``,
                  the intended act with no tense and no modal; a cause given as a thing is the event's ``reason``.
    an amount     on an event it is the event's ``quantity``: ``(quantity $e (quantity 6 hour))``; a measure of a thing
                  is the dimension applied to the thing, equal to the amount: ``(equal (weight x) (quantity 40
                  kilogram))`` (OURS: modelled on the rulebook's own comparison of two such terms); how often an event
                  recurs is its habit's recurrence, ``(every (quantity 2 week))``.
    how many      a group is a quantity of its kind, ``(quantity 3 badger)``, ``(quantity several badger)``,
                  ``(about (quantity 30 badger))``; a part of a definite whole is a quantity OF that whole,
                  ``(quantity 20 (unresolved "the students"))``, ``(quantity half (unresolved "the loaf"))``; an
                  amount the text gives in several words keeps them, ``(quantity (unresolved "a lot") water)``; a
                  definite or possessed plural stays in its words. A bound (at least, at most) is OURS:
                  ``(at-least (quantity 90 weaver))``.
    a noun that   names an event (the delay) is bound as an event of its class, with its tense and its roles. A noun
    names         before a noun (a river guide) is the head noun and, OURS, the compound as one kind: ``(guide x)
                  (river-guide x)``.
    how often     a frequency word makes the clause a habit whose recurrence is the word itself, as the text has
                  it: ``(habit S A (often) none (interval unspecified))``, ``(every morning)``, ``(twice a week)``;
                  "never" is the habit low on its scale, ``(degree S (habit S A (usually) …) (interval 0.03 0.03)
                  (phrase "never"))`` — that rulebook's own example and number; seldom and rarely need a position
                  of their own and are kept. "Seems" and "appears" are the speaker's hedge: the clause at the
                  strength of our hedge word "apparently".
    ours          an obligation, a permission, an ability and a comparison have no form there: they are written
                  with our own head, ``(obligated P)``, ``(can P)``, ``(more hard basalt chalk)``, and marked.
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
records of one event or state, of the indefinites they share, and whatever else mentions an event that another record
holds inside itself (a focus word on an event under a modal, on an event inside a report). A group is written as a
whole or kept as a whole: a claim never goes out without its tense, its time, its place or a word that qualifies it.
What a text states in SEVERAL claims is written claim by claim, and a claim with no form yet does not hold the others
back.

NOTHING IS DROPPED UNSEEN. Every record of the parse lands in exactly one place: in a proposal (``detail`` names the
records of each); under ``folded`` — what is written INSIDE the terms that mention its symbol (the facts of a time,
a group's count, the kind a definite phrase names in its own words); under ``kept`` with the reason this module has no
form for it; or under ``not_carried`` — what the other notation has no place for by design (a pronoun's gender, the
default of a narrowed class, our per-member rule beside a group's own claim), each with its reason. A claim is written
only when every record of it has a form: a claim with a part left out would say less than the text.

    proposals(item, catalog=None, *, speaker, utterance_time, text=None, addressee=None, bindings=None)
        -> {"proposals": [{"term", "parsed_region", "parsed_strength", "rests_on", "rival_interpretations",
                           "revises"}, …],                                  the consumer's record, nothing else in it
            "detail":    [{"records": [...], "own_roles": [...], "own_heads": [...], "notes": [...]}, …]   one per
                         proposal, ours: its records, the role names and predicates of OURS it uses, what to know
            "folded":    [{"record", "term", "why"}, …]
            "kept":      [{"record", "term", "why"}, …]
            "not_carried": [{"record", "term", "why"}, …]}

``speaker`` is the consumer's id for whoever the text comes from, ``utterance_time`` when it was said, as an ISO date
and clock time with its UTC offset ("2026-12-02T09:00:00+08:00").
"""
from __future__ import annotations

import datetime as _dt
import re

from . import catalog as CAT
from . import emit as E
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
#: NO TAUGHT FORM (ours, marked): a focus word on an event, ``(only $e lamine-1)``; the top of a class on a scale and a
#: rank in it, ``(superlative tall yusra-1 weaver)``, ``(ordinal teodor-1 2 tall locksmith)``; each other, ``(reciprocal $e)``
FOCUS = {"Only", "Also", "Even", "Cleft"}
SUPERLATIVES = {"Most": "superlative", "AmongMost": "among-superlative"}
#: frequency words that put a habit LOW on its scale: the notation writes them as a degree with a position, which is
#: not ours to give — except "never", whose position its own rulebook states (0.03)
SELDOM = {"seldom", "rarely", "hardly_ever"}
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
ALTHOUGH_SUB, ALTHOUGH_MAIN = {"Although", "EvenThough", "Despite"}, {"But", "Yet"}
LINKS = BECAUSE_SUB | BECAUSE_MAIN | ALTHOUGH_SUB | ALTHOUGH_MAIN
#: an action's aim (the purpose template; ``Purpose`` is what ``run`` calls a purpose record's own ``To``) → the purpose role
PURPOSES = {"SoThat", "InOrderTo", "InOrderThat", "SoAsTo", "Purpose"}
AIM_WRAPPERS = {"Can", "Would", "Might", "Past", "Future"}       # what is intended carries no modal and no tense
#: a cause the text gives as a thing, by a preposition → the reason role
REASONS = {"BecauseOf", "DueTo", "OnAccountOf", "OwingTo", "ThanksTo"}
#: NO TAUGHT FORM: a norm or an ability over a clause, and a comparison, are written under a predicate of OURS — our
#: head in the notation's spelling — and every claim that uses one says so in its detail (``own_heads``)
WRAPPERS = {"Obligated", "Permitted", "Can", "Must"}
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
    (patient, agent, time, place, result …) is refused there as a predicate of one thing: nothing is written for it."""
    w = word(sym)
    if w in TAUGHT_ROLES:
        raise Kept(f"'{w}' is a role name in the claim notation: a kind, a property or an event class of that name is refused there")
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


def _is_skolem(term) -> bool:
    """A skolem function applied to a rule's variables: ``(sk_sleep $x)``."""
    return isinstance(term, list) and bool(term) and isinstance(term[0], str) and term[0].startswith("sk_")


def _is_clause(term) -> bool:
    """A proposition (a term under one of our heads), not a symbol and not a skolem term."""
    return isinstance(term, list) and bool(term) and isinstance(term[0], str) and term[0][:1].isupper() and term[0] != "Narrow"


def _key(term):
    if isinstance(term, tuple):
        return "raw:" + render(term[1])
    return render(term) if isinstance(term, list) else term


class _Clerk:
    def __init__(self, res: dict, em, *, speaker: str, utterance_time: str, text: str | None, addressee: str | None,
                 bindings: dict | None):
        self.res, self.em, self.cat = res, em, em.cat
        self.speaker, self.addressee, self.text = speaker, addressee, text
        self.bindings = dict(bindings or {})
        self.at = _dt.datetime.fromisoformat(utterance_time)
        if self.at.tzinfo is None:
            raise ValueError("utterance_time needs its UTC offset: 2026-12-02T09:00:00+08:00")
        self.now = self.at.isoformat(timespec="seconds")
        self.iid_of = {s: i for i, s in em.sym.items() if isinstance(s, str)}
        self.types = res["types"]
        self.resolved: dict[str, tuple] = {}          # a mention's symbol -> (its antecedent's symbol, the link's strength)
        self.time_of: dict[str, list] = {}            # an event or state symbol -> the time instances attached to it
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
        """event, state, named, definite, indefinite, mention, group, time, asked, var, word or literal; a skolem term
        is what its instance is, and never rigid."""
        if isinstance(sym, tuple):
            return "raw"
        if not _is_skolem(sym):
            if not isinstance(sym, str) or isinstance(sym, Str):
                return "literal"
            if sym.startswith("$"):
                return "var"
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
            return "group"
        if "TimeTerm" in str(m.get("id")) or r["t"] in ("time", "reference-time"):
            return "time"
        if m.get("id") == "Event":
            return "state" if m.get("on_demand") or r["t"] in STATE_TEMPLATES else "event"
        if r["t"] == "witness" and r.get("eventive"):
            return "event"                                        # a noun that names an event (the delay): bound as one
        if r["t"] == "witness" and r.get("quantity") and not self.em.is_rigid(r["id"]) and not _is_skolem(sym):
            return "amount"                                       # an amount of a kind (a lot of water): a quantity term
        return "definite" if self.em.is_rigid(r["id"]) and not _is_skolem(sym) else "indefinite"

    def target(self, sym):
        """What a mention stands for: its antecedent, through every link the parse is sure of."""
        seen = set()
        while isinstance(sym, str) and sym in self.resolved and self.resolved[sym][1] >= RESOLVED and sym not in seen:
            seen.add(sym)
            sym = self.resolved[sym][0]
        return sym

    def bound_here(self, sym) -> bool:
        """A symbol a claim binds with ``exists``: an event, a state on demand, an indefinite, an asked referent."""
        return self.kind(sym) in ("event", "state", "indefinite", "asked")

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
        sym = self.target(sym)
        k = self.kind(sym)
        if k == "raw":
            return sym[1]
        if k == "literal":
            return sym
        if k == "var":
            if sym not in env["bound"]:
                raise Kept(f"{sym} is used outside the rule that binds it")
            return sym
        if k in ("event", "state", "indefinite", "asked"):
            v = env["vars"].get(_key(sym))
            if v is None:
                raise Kept(f"{render(sym)} is used where nothing binds it")
            return v
        if sym in self.bindings:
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
            if any(r.get(x) not in (None, "", [], False) for x in ("former", "tags")):
                raise Kept(f"a former or tagged group ({r['id']}) has no form yet")
            if r.get("definite") or E.is_ref(r.get("possessor")):   # the ferrets, Yusra's ferrets: in their own words
                return ["unresolved", self.phrase(r)]
            if r.get("mods") or r.get("props"):
                raise Kept(f"a described plural with no article ({r['id']}) has no form yet")
            lo, hi, kind = r.get("count_min"), r.get("count_max"), word(r["class"])
            if isinstance(r.get("count"), (int, float)):
                amount = ["quantity", r["count"], kind]
            elif r.get("quantity"):
                amount = ["quantity", self.quantity_word(r["quantity"]), kind]
            elif isinstance(lo, (int, float)) and hi is None:
                amount = [self.ours("at-least", env), ["quantity", lo, kind]]
            elif isinstance(hi, (int, float)) and lo is None:
                amount = [self.ours("at-most", env), ["quantity", hi, kind]]
            else:
                raise Kept(f"a plural with no count and no article ({r['id']}) has no form yet")
            hedge = str(r.get("hedge") or "").lower()
            if hedge in ABOUT:
                amount = ["about", amount]
            elif hedge:
                raise Kept(f"a count given as '{hedge}' has no form yet")
            return amount
        if k == "time":
            return self.time_value(r)
        raise Kept(f"no term for {sym}")

    def quantity_word(self, q):
        """A count the text gives in words: one word as it is (several, many), more than one kept as words."""
        q = str(q).strip()
        return word(q) if re.fullmatch(r"[A-Za-z]+", q) else ["unresolved", Str(q)]

    def portion(self, r: dict, env: dict):
        """A part of a definite whole: a quantity OF the whole (twenty of the students, half of the loaf)."""
        ref = r.get("whole")
        if not (E.is_ref(ref) and ref[1:] in self.em.sym):
            raise Kept(f"a portion with no whole ({r['id']}) has no form")
        whole = self.ref(self.em.sym[ref[1:]], env)
        if isinstance(r.get("count"), (int, float)):
            return ["quantity", r["count"], whole]
        if r.get("quantity"):
            return ["quantity", self.quantity_word(r["quantity"]), whole]
        if isinstance(r.get("word"), str) and r["word"].lower() not in ("no", "none"):
            return ["quantity", word(r["word"]), whole]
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

    def clause(self, atoms: list, env: dict, top: bool = False):
        """The atoms of one level as one term: what is typed at this level is bound here; each event's atoms are
        gathered; tense and habit wrap the whole."""
        env = {**env, "vars": dict(env["vars"]), "top": top}
        flat = []
        for a in atoms:
            flat.extend(a[1:] if isinstance(a, list) and a and a[0] == "And" else [a])
        flat = self.fold(flat)
        local: list = []
        for a in flat:                                           # what this level types, it binds
            if isinstance(a, list) and len(a) == 3 and a[0] == "Member" and self.bound_here(a[1]):
                self.bind(a[1], env, local)
            if isinstance(a, list) and len(a) == 3 and a[0] == "Holds" and self.bound_here(a[1]):
                self.bind(a[1], env, local)
        for a in flat:                                           # an asked word or an event typed nowhere: bound here too
            for s in ([a[1]] if isinstance(a, list) and len(a) > 1 else []):
                if self.kind(s) in ("asked", "event", "state") and _key(s) not in env["vars"]:
                    self.bind(s, env, local)
        for a in flat:                                           # an asked filler (who fed the stork: the agent)
            for s in (a[2:] if isinstance(a, list) else []):
                if self.kind(s) == "asked" and _key(s) not in env["vars"]:
                    self.bind(s, env, local)
        out, events, order = [], {}, []
        for a in flat:
            self.atom(a, env, out, events, order)
        flags = set()
        for v in order:
            flags |= events[v]["flags"]
        body = []
        for v in order:                                          # each event's own conjuncts first …
            ev = events[v]
            body += ev["type"] + ev["roles"] + self.times(v, ev)
        body += [c for c in out if not isinstance(c, tuple)]     # … then what is said of the participants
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
        its own, ``(Holds s P)`` with its tense and time, as ``(HoldsAt P flags times)``; and an attitude or a plain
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
                extra = [x for x in mine if x[0] not in ("Holds", "Past", "Future", "Time")]
                held = a[2]
                if extra:                                         # a place: said of the state's subject, beside the state
                    subject = held[1] if isinstance(held, list) and len(held) == 3 and held[0] == "Member" else None
                    if subject is None or not all(len(x) == 3 and (x[0] == "Location" or x[0] in SPATIAL) and not _is_clause(x[2]) for x in extra):
                        raise Kept(f"a state with more than a tense, a time and a place on it has no form yet ({render(s)})")
                    held = ["And", held] + [["LocatedIn" if x[0] == "Location" else x[0], subject, x[2]] for x in extra]
                if mentions[_key(s)] != len(mine):
                    raise Kept(f"a state that something else refers to has no form yet ({render(s)})")
                gone.update(id(x) for x in mine)
                new[id(a)] = ["HoldsAt", held, sorted(x[0] for x in mine if x[0] in ("Past", "Future")), [x[2] for x in mine if x[0] == "Time"]]
        return [new.get(id(a), a) for a in flat if id(a) in new or id(a) not in gone]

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
        if ev["times"] or "Future" in flags:
            raise Kept("a habit with a time of its own, or a future habit, has no form yet")
        whose = next((c[2] for c in ev["roles"] if c[0] in ("agent", "experiencer", "holder", "bearer", "theme", "patient")), None)
        if whose is None or (isinstance(whose, str) and whose.startswith("$") and whose in local):
            raise Kept("a habit needs someone or something whose habit it is")
        act = [c for c in body if not (c[0] in ("time", "ongoing") and c[1] == v)]
        act = ["and", *act] if len(act) > 1 else act[0]
        habit = ["habit", whose, ["exists", list(local), act], ev.get("recurrence") or ["usually"], "none", ["interval", "unspecified"]]
        if "Past" in flags:
            return ["truth-scope", habit, ["interval", ["unresolved"], ["prior-to", Str(self.now)]]]
        return habit

    def event(self, sym, env, out, events, order):
        v = self.ref(sym, env)
        if not (isinstance(v, str) and v.startswith("$")):
            raise Kept(f"an event or a state the text names by a phrase ({render(sym)}) has no form yet")
        if v not in events:
            events[v] = {"type": [], "roles": [], "times": [], "flags": set()}
            order.append(v)
            out.append(("event", v))
        return v, events[v]

    def kinds(self, x, k, env, head: bool = True) -> list:
        """``(Member x k)`` for a thing: its kind as a one-place predicate; a class narrowed by adjectives is the
        noun and each adjective."""
        if isinstance(k, list) and k and k[0] == "Narrow":
            parts = k[2][1:] if isinstance(k[2], list) and k[2][0] == "And" else [k[2]]
            if not isinstance(k[1], str) or isinstance(k[1], Str):
                raise Kept(f"no form yet for the class {render(k)}")
            out = [[predicate(k[1]), x]] if head else []
            for p in parts:
                if isinstance(p, list) and len(p) == 2 and p[0] == "Member" and isinstance(p[1], str):
                    out.append([predicate(p[1]), x])              # an adjective: its own predicate
                elif isinstance(p, list) and len(p) == 2 and p[0] == "Mod" and isinstance(p[1], str) and not isinstance(p[1], Str) \
                        and self.kind(p[1]) == "word":
                    self.ours("noun-compound", env)               # a noun before the noun: the compound, as the words arrived
                    out.append([f"{word(p[1])}-{word(k[1])}", x])
                else:
                    raise Kept(f"a class narrowed by a name, a date or a relation has no form yet: {render(k)}")
            return out
        if self.kind(k) == "asked":                               # what is it: the thing's kind is what is asked
            return [[self.ref(k, env), x]]
        if not isinstance(k, str) or isinstance(k, Str):
            raise Kept(f"no form yet for the class {render(k)}")
        return [[predicate(k), x]]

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
        if h in FOCUS and len(a) == 3 and self.kind(a[2]) == "event" and not _is_clause(a[1]):
            v, ev = self.event(a[2], env, out, events, order)
            ev["roles"].append([self.ours(head_word(h), env), v, self.ref(a[1], env)])
            return
        if h == "Reciprocal" and len(a) == 2 and self.kind(a[1]) == "event":
            v, ev = self.event(a[1], env, out, events, order)
            ev["roles"].append([self.ours("reciprocal", env), v])
            return
        if h in SUPERLATIVES and len(a) == 4 and all(isinstance(x, str) and not isinstance(x, Str) for x in (a[1], a[3])) and self.kind(a[3]) == "word":
            out.append([self.ours(SUPERLATIVES[h], env), predicate(a[1]), self.ref(a[2], env), word(a[3])])
            return
        if h == "Ordinal" and len(a) == 5 and all(isinstance(x, str) and not isinstance(x, Str) for x in a[3:]) \
                and (isinstance(a[2], int) or a[2] == "last") and self.kind(a[4]) == "word":
            out.append([self.ours("ordinal", env), self.ref(a[1], env), a[2], word(a[3]), word(a[4])])
            return
        if h == "Requested":
            out.append(["requests", self.ref(a[1], env), self.clause([a[2]], env)])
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
            if not env.get("top"):                                # under a scope or inside a report nothing is implied
                raise Kept(f"what a verb implies ({h}) inside another clause has no form yet")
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
            _, ev = self.event(a[1], env, out, events, order)
            ends = self.bounds(self.ref(a[2], env))
            if ends is None:
                raise Kept("a span of time whose end the text gives in words has no form yet")
            ev.setdefault("span", [None, None])[SPANS[h]] = ends[SPANS[h]]
            return
        if h in ("Measure", "MeasureAtLeast", "MeasureAtMost") and len(a) == 5 and isinstance(a[2], str) and isinstance(a[3], (int, float)) \
                and isinstance(a[4], str) and not isinstance(a[4], Str) and a[4] != "unspecified":
            amount = ["quantity", a[3], word(a[4])]
            if h != "Measure":                                    # at least / at most: a bound of ours on the amount
                amount = [self.ours("at-least" if h == "MeasureAtLeast" else "at-most", env), amount]
            said = [r for r in self.em.insts if r.get("t") == "measure" and r.get("dimension") == a[2] and r.get("magnitude") == a[3]
                    and r.get("unit") == a[4] and any(E.is_ref(r.get(k)) and self.em.sym.get(r[k][1:]) == a[1] for k in ("bearer", "event"))]
            hedge = str(said[0].get("hedge") or "").lower() if len(said) == 1 else ""
            if hedge in ABOUT:                                    # "about 40 years": the instance records the word
                amount = ["about", amount]
            elif hedge:
                raise Kept(f"an amount given as '{hedge}' has no form yet")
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
            out.append([self.ours(head_word(h), env), self.clause([a[1]], env)])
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
        if h == "Degree" and len(a) == 4 and all(isinstance(x, str) and not isinstance(x, Str) for x in a[2:]):
            out.append([word(a[3]), [predicate(a[2]), self.ref(a[1], env)]])     # how much a state holds: (very (tall x))
            return
        if h == "Time" and len(a) == 3:
            _, ev = self.event(a[1], env, out, events, order)
            if self.kind(a[2]) == "asked":                        # when …?: the time is what is asked
                ev["times"].append(self.ref(a[2], env))
                return
            if self.kind(a[2]) != "time":
                raise Kept(f"a time that is no time instance has no form yet: {render(a)}")
            value = self.ref(a[2], env)
            if value not in ev["times"]:
                ev["times"].append(value)
            return
        if h == "Attitude":
            head = ATTITUDES.get(a[1])
            if head is None:
                self.ours("attitude-word", env)
                head = predicate(a[1])
            out.append([head, self.ref(a[2], env), self.clause([a[3]], env)])
            return
        if h == "HoldsAt":
            held, flags, times = self.clause([a[1]], env), a[2], [self.ref(t, env) for t in a[3]]
            if times:
                fixed = self.bounds(times[0]) if len(times) == 1 else None
                if fixed is None:
                    raise Kept("a state at a time the text gives in words has no form yet")
                out.append(["truth-scope", held, ["interval", fixed[0], fixed[1]]])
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
                if h != "Theme":
                    raise Kept(f"a clause under {h} has no form yet")
                ev["roles"].append(["content", v, self.clause([a[2]], env)])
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
            out.append(["not", self.clause([a[1]], env)])
            return
        if h == "Possession" and len(a) == 3:
            out.append(["has", self.ref(a[2], env), self.ref(a[1], env)])
            return
        if h in RELATIONS and len(a) == 3 and not any(_is_clause(x) for x in a[1:]):
            out.append([RELATIONS[h], self.ref(a[1], env), self.ref(a[2], env)])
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
        if h in self.prepositions() and len(a) == 3 and _is_clause(a[2]) and self.kind(a[1]) in ("event", "state"):
            v, ev = self.event(a[1], env, out, events, order)    # a clause after a preposition (by pressing the lever)
            name = head_word(h)
            if name not in env["own_roles"]:
                env["own_roles"].append(name)
            ev["roles"].append([name, v, self.clause([a[2]], env)])
            return
        raise Kept(f"no form yet for {h}")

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
        t = rec["term"]
        q = self.quantifier(rec)
        if rec["owner"] == "frequency":
            return self.frequency(rec, env)
        if t[0] == "Inheritance":
            v = self.fresh("x", env)
            env["bound"] = {v}
            sides = [self.kinds(v, side, env) for side in (t[1], t[2])]
            ante, cons = (c[0] if len(c) == 1 else ["and", *c] for c in sides)
            variables = [v]
        else:
            if any(h == "Holds" for h in _symbols(t[1])):
                raise Kept("a rule over states that hold has no form yet")
            variables = sorted({s for s in _symbols(t[1]) if s.startswith("$")})
            env["used"].update(s for s in _symbols(t) if s.startswith("$"))
            ranges = [v for v in variables if self.var_is_range(v)]
            env["event_vars"] = set(variables) - set(ranges)
            if not ranges:                                        # a condition on events alone: each part closed
                if rec["truth"][0] < 0.9:
                    raise Kept(f"a conditional at strength {rec['truth'][0]} has no form yet")
                if self.outside_skolems(t[2], set(variables)):    # the result is tied to the condition's own event
                    env["bound"] = set(variables)                 # (during it): a rule over that event
                    return ["forall", variables, ["implies", self.clause([t[1]], env), self.clause([t[2]], env)]]
                ante = self.clause([t[1]], {**env, "bound": set(variables)})
                ante = ["exists", variables + ante[1], ante[2]] if ante[0] == "exists" else ["exists", variables, ante]
                return ["implies", ante, self.clause([t[2]], env)] if variables else ["implies", ante[2], self.clause([t[2]], env)]
            env["bound"] = set(variables)
            ante = self.clause([t[1]], env)
            cons = self.clause([t[2]], env)
        s = rec["truth"][0]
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
        r, t = self.em.by_id.get(rec["inst"]) or {}, rec["term"]
        simple = t[0] == "Implication" and not r.get("restrictor") and not r.get("ranges") and r.get("over") and isinstance(t[1], list) \
            and len(t[1]) == 3 and t[1][0] == "Member" and isinstance(t[1][1], str) and t[1][1].startswith("$")
        if not simple:
            raise Kept("how often, over a when-clause or over a class, is a habit there too: not written yet")
        occasion = t[1][1]
        acts = [x for x in (t[2][1:] if t[2][0] == "And" else [t[2]])
                if not (isinstance(x, list) and len(x) == 3 and x[0] in ("Time", "Times") and (x[2] == occasion or x[0] == "Times"))]
        if self.outside_skolems(["And", *acts], {occasion}):
            raise Kept("how often, with the occasion used inside the clause, has no form yet")
        level = str(r.get("level") or "").lower()
        if level in SELDOM:
            raise Kept(f"a habit low on its scale ({level}): the notation writes a position for it, which is not ours to give")
        words = re.findall(r"[a-z0-9]+", str(r.get("word") or level.replace("_", " ")).lower())
        first = next((x[1] for x in acts if isinstance(x, list) and len(x) == 3 and x[0] == "Member" and self.kind(x[1]) == "event"), None)
        if not words or first is None:
            raise Kept("how often, with no word for it or no event, has no form yet")
        tenses = [x[0] for x in acts if isinstance(x, list) and len(x) == 2 and x[0] in TENSES and x[1] == first]
        acts = [x for x in acts if not (isinstance(x, list) and len(x) == 2 and x[0] in TENSES and x[1] == first)]
        if level == "never":                                      # the habit low on its scale, at the rulebook's own position
            if tenses:
                raise Kept("a past or future 'never' has no form yet")
            habit = self.clause(acts + [["Recurrence", first, ("usually",)]], env)
            return ["degree", habit[1], habit, ["interval", NEVER_AT, NEVER_AT], ["phrase", Str(str(r.get("word") or "never"))]]
        return self.clause(acts + [["Recurrence", first, tuple(words)]] + [[x, first] for x in tenses if x == "Past"], env)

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
        """The words a claim came from: the spans of its instances, in the text's order, a span inside another left
        out and overlapping ones joined."""
        notes, spans = [], []
        for r in insts:
            s = self.span(r)
            if s is None:
                continue
            at = self.text.find(s) if self.text else -1
            spans.append((at, at + len(s), s))
        if not spans or (self.text and any(a < 0 for a, _, _ in spans)):
            if self.text is None or not spans:
                notes.append("no span to quote: the whole text is given as the region")
                return ([self.text] if self.text else []), notes
            spans = [x for x in spans if x[0] >= 0]
        if self.text is None:
            return [s for _, _, s in spans], notes
        spans.sort()
        merged = []
        for a, b, _ in spans:
            if merged and a <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        out = []
        for a, b in merged:
            a0, b0 = a, b
            while self.text.count(self.text[a:b]) > 1 and (b < len(self.text) or a > 0):
                if b < len(self.text):                            # one more word to the right, then to the left
                    m = re.match(r"\W*\w+", self.text[b:])
                    b = b + m.end() if m else len(self.text)
                else:
                    m = re.search(r"\w+\W*$", self.text[:a])
                    a = m.start() if m else 0
            if (a, b) != (a0, b0):
                notes.append(f"the stretch {self.text[a0:b0]!r} occurs more than once: quoted with its neighbours")
            out.append(self.text[a:b])
        return out, notes

    def instances_of(self, recs: list) -> list:
        ids = []
        for r in recs:
            for i in [r["inst"]] + [self.iid_of[s] for s in _symbols(r["term"]) if s in self.iid_of]:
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
        are more than its own (a claim a verb implies quotes the verb's clause)."""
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

    def ours(self, name: str, env: dict) -> str:
        """A predicate of our own choosing: noted on the claim that uses it."""
        if name not in env["own_heads"]:
            env["own_heads"].append(name)
        return name

    def fold_away(self, r: dict, why: str):
        self.folded.append({"record": r["name"], "term": render(r["term"]), "why": why})

    def keep(self, recs: list, why: str):
        for r in recs:
            self.kept.append({"record": r["name"], "term": render(r["term"]), "why": why})

    def leave(self, r: dict, why: str):
        self.not_carried.append({"record": r["name"], "term": render(r["term"]), "why": why})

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
            elif t[0] == "Implication" and "Holds" in set(_symbols(t[1])) and any(
                    x is not r and x["inst"] == r["inst"] and x["term"][0] == "Implication" and "Holds" not in set(_symbols(x["term"][1])) for x in recs):
                self.leave(r, "the twin of a rule that our engine reads over the states themselves: the claim states the rule")
            elif t[0] == "Implication" and not any(s.startswith("$") for s in _symbols(t)) and r["owner"] not in ("conditional",):
                self.leave(r, "the default a narrowed class brings (a careful weaver is careful): the claim states the adjective itself")
            elif r["owner"] == "distribution":
                self.leave(r, "our per-member rule beside a group's own claim: the notation states the group's claim alone")
            elif r["owner"] == "coref":
                self.keep([r], "a plural pronoun's antecedents as parts have no form yet")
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
        typed_top = set()
        for r in recs:
            t = r["term"]
            if not scope(r) and t[0] in ("Member", "Holds") and len(t) == 3 and self.bound_here(t[1]):
                typed_top.add(_key(t[1]))
        def typed(x, acc):
            """The symbols a clause types itself (it binds them, whoever else mentions them)."""
            if isinstance(x, list):
                if len(x) == 3 and x[0] in ("Member", "Holds") and not isinstance(x[1], Str):
                    acc.add(_key(x[1]))
                for y in x:
                    typed(y, acc)
            return acc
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
                        own = own | typed(x, set())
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
                term = ["hypothesis", PROPOSER, ["candidate-same", self.ref(link["term"][1], env), self.ref(link["term"][2], env)]]
            except Kept as why:
                self.keep([link], str(why))
                continue
            self.propose(term, [link], None, env)
        return {"proposals": self.proposals, "detail": self.detail, "folded": self.folded, "kept": self.kept,
                "not_carried": self.not_carried}

    def claim(self, recs: list, scope):
        env = self.env()
        scopes = [r for r in recs if scope(r)]
        try:
            if scopes and len(recs) > 1:
                if not all(r["term"][0] == "Not" for r in scopes):
                    raise Kept("a rule or a modal that shares an indefinite with other statements has no form yet")
                scopes = []                                       # a denial of PART of a larger claim: ``not`` inside it
            strength = min([r["truth"][0] for r in recs if r["owner"] not in QUANTITY_DIALS] or [1.0])
            if not scopes:
                for r in recs:
                    if r["owner"] in QUANTITY_DIALS and r["truth"][0] < 1.0:
                        env["notes"].append(f"our strength {r['truth'][0]} for this {r['owner']} says how general it is, not how firmly it is said: not carried")
            if any(r["owner"] == "norm" and r["truth"][0] < 1.0 for r in recs):
                raise Kept("a weak obligation (should, ought to) has no form yet: its strength is not the speaker's doubt")
            if scopes:
                r = recs[0]
                t = r["term"]
                if t[0] == "Not":
                    term, strength = self.clause([t[1]], env), firmness(1.0 - strength)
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
            self.propose(term, [r for r in every if r not in marks], strength, env, words=every)
            for second, s2, mark in (implied if not scopes else []):
                self.propose(second, [mark], s2, self.env(), words=every)
        except Kept as why:
            self.keep(recs + [x for r in recs for x in self.twins.get(r["name"], [])], str(why))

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
                    if first is None:
                        raise Kept(f"{mark} over a clause with no event of its own has no form yet")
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
              addressee: str | None = None, bindings: dict | None = None) -> dict:
    """A parse's instances as claim proposals (the module doc). Raises ``EmitError`` on a parse the emitter refuses."""
    if catalog is None:
        catalog = CAT.load()
    res, em = E.run_emitter(item, catalog)
    return _Clerk(res, em, speaker=speaker, utterance_time=utterance_time, text=text if text is not None else item.get("text"),
                  addressee=addressee, bindings=bindings).run()
