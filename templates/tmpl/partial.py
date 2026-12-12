"""GOING ON WITHOUT WHAT CANNOT BE WRITTEN — the improvise mode only.

The emitter writes a reply's statements or refuses the reply whole: one instance, one entry it cannot write, and
nothing of the reply is stated. In the DEFAULT mode that stays so: a refusal there shows where the parser or the
catalog falls short. THE IMPROVISE MODE NEVER WITHHOLDS WHAT IT COULD WRITE: the parser carries every word with the
nearest template or with one of its own, and now and then an instance is one the emitter cannot write (a time word
given a time instance as a noun's modifier; a phrase hung on a predication that has no symbol; an instance of a
template nobody declared). ``emit`` here then LEAVES THAT PIECE OUT, emits the rest and reports what it left out —
so one unusable piece no longer costs a sentence everything else the parser read. One thing is never given up for
that: WHAT IS STATED SAYS NO MORE THAN THE WHOLE REPLY WOULD HAVE SAID.

WHAT IS LEFT OUT is decided mechanically, by the rule the prompt gives the parser for words it cannot map ("Unmapped
spans": decide by entailment — a part goes by itself when the rest still follows; under a negation, a no or few
generalization or an only, and in the class a generalization ranges over, leaving a narrowing part out makes the
claim STRONGER, so the whole claim goes).

1. THE SMALLEST PIECE, when the rest still follows without it:
     · an ENTRY of a noun's word list (``WORD_LISTS``: the mods / props of a witness, a group, a name, a copular, an
       oblique's or a postmodifier's object, a time), with the instance that entry named when nothing else names it;
     · an ATTACHMENT or a LINK whose template only ADDS to what its head states (``ADDS``: when, where, how, with
       what or whom, of what; a resolution; a stated relation between two clauses) and that nothing refers to.
   "Still follows" = the host stands in an UPWARD place all the way up: at the top level, or in the body of a rule,
   under a verb of appearance or under a hedge whose own truth value is not a negative one (``UP``). An entry also
   goes by itself when its noun is a PARTICULAR thing (named, definite or possessed, and no function of a rule's
   range): its description is written at the top level wherever the thing is mentioned.
2. THE WHOLE CLAIM, everywhere else — under a negation, in a condition, in the class a rule ranges over, under a no,
   a few, a seldom or an unlikely, in what someone says, believes, wants, may or must, under "only", in a
   superlative's comparison class — and when the piece is a participant, a predication, a scope, or an attachment
   that says HOW FAR the claim holds (``QUALIFIES``: an extent, a habit, a reciprocal, a frequency; an exception, a
   rate): the instance; every instance that refers to it (the event with the unusable participant, the scope over
   that event, their attachments and links); everything those scopes held — a scope's content never stands without
   its scope, which would assert what the text only supposed, denied or reported; and then the things and loose
   descriptions that nothing kept mentions any more, unless the text presupposes them (a name, a definite).
   An ASKED WORD inside what someone knows or asks (knows who left, wondered why) is no such thing: it goes when its
   question goes, and when the word itself is the piece, the knowing or asking goes with it — a question without its
   asked word would ask something else (whether, for why).
3. NOTHING THAT IS KEPT MOVES. Leaving one mention of a thing out can change where the emitter writes the thing
   itself (a train seen and not caught: without the seeing it would be written under the negation, "no train was
   caught"). So the emitter's placement of every kept instance (``emit.placement``) is compared before and after;
   whatever would move goes too, with its own whole claim, until nothing moves. The same for a flat predication
   that would lose the state something left out had asked of it, where it does not stand in an upward place.

So what is stated is what the whole reply would have stated, less the conjuncts of what was left out — never a
stronger claim, never a scope's content without its scope, never a rule's variable outside its rule.

A STATEMENT THAT IS NOT WELL FORMED IS NO SUCH PIECE: the emitter CAN write it. The default mode refuses a reply one
of whose statements would not be well formed (``tmpl.wellformed``: a slot a shape needs left out — ``(BeforeBy
sk_now_1 sk_time_1 3 None)`` —, a clause with nothing left in it — ``(Not (And))``). Here the emitter is asked for the
statement as it comes (``well_formed_only=False``) and the type check reports it, a ``type`` finding beside the
statement: those who use this mode would rather have it so than lose the instance that states it, and what hangs
on that instance, for one malformed atom.

0. WHAT CANNOT BE PLACED AT ALL goes first, before anything is weighed: an instance of no template the reply is read
   with (not the catalog's, and not one the reply declares in a form that can be read), an instance with no id, two
   instances under one id. Nothing is known of what such an instance was — a description, a scope that only supposed
   its clauses, a qualification of the claim it names — so it takes with it everything of this reply that it names
   and everything that refers to any of that: the whole claim, as in 2. A thing the text PRESUPPOSES (a name, a
   definite) that it names stays, with the clauses that mention it — but what hangs on it goes, and whatever holds
   it as its content: a scope seals a thing it lists together with what is said of it. And of the things that only
   what has now gone mentioned, a NAMED one alone stays: any other may have been what it is through what went (each
   heron's wing is no wing of its own once the rule over herons is gone).

A LINK THAT TAKES A CLAIM BACK (an instance with a ``withdraws`` slot: ``catalog/revision.yaml``). What it took back is
never stated without it, so a claim of the reply's OWN that it names goes with it. A claim of an EARLIER sentence is
not this reply's to leave out: it stands again as its own sentence's record states it, and that is no move
(``released``) — the link is reported as left out, and the earlier claim stays. The instances that were to state the
claim anew are only NAMED by the link (``LOOSE``): when one of them is left out, its entry goes and the link stays —
the text still took the claim back, and what it put in its place is what could not be written.

NEVER DONE — the reply is refused exactly as the emitter refuses it: a question (whatever a question holds, its
answer must match: a question with a piece left out asks something else); a piece that would take or move an
instance that is not one of ``own`` (an earlier sentence's, in the sentence-by-sentence mode); a problem of no
single piece (a scope cycle).

``tests/test_partial.py`` fails when the catalog gains a list-of-references slot that is in neither ``UP`` nor
``NOT_UP``, or an attachment or link template that is in neither ``ADDS`` nor ``QUALIFIES``. Pure Python, no catalog
edit: every reply the emitter accepts gets the statements it always got.
"""
from __future__ import annotations

import copy

from . import catalog as CAT, emit as E

ROUNDS = 8                                                # pieces left out of one reply before giving up

# a list-of-references slot whose content still follows when a narrowing part of it is left out: the body of a rule,
# what seems so, what is hedged (the rule's or the hedge's own truth value must not be a negative one: ``upward``),
# alternatives (one that says less leaves the whole saying less: from "A in the yard, or B", "A or B") …
UP = {("conditional", "over"), ("conditional-property", "over"), ("generic", "over"), ("distribution", "over"),
      ("frequency", "over"), ("evidential", "over"), ("hedge", "over"), ("alternative", "options")}
# … and those where it does not, or not with every verb: a condition, a class ranged over, a denial, a counterfactual,
# what is said, thought, wanted, feared, caused, begun or stopped, a command, a norm, a permission, an aim, options,
# what is asked or wondered about, the clause an act is
NOT_UP = {("act", "clause"), ("adjective-complement", "complement"), ("aspectual", "complement"), ("attitude", "content"),
          ("attitude", "question"), ("causative", "complement"), ("communication", "content"),
          ("communication", "question"), ("conditional", "condition"),
          ("conditional", "ranges"), ("conditional-property", "condition"), ("conditional-property", "ranges"),
          ("control", "complement"), ("counterfactual", "antecedent"), ("counterfactual", "consequent"), ("evaluation", "over"),
          ("frequency", "occasion"), ("frequency", "ranges"), ("frequency", "restrictor"), ("generic", "condition"),
          ("generic", "ranges"), ("imperative", "over"), ("modal", "over"), ("negation", "over"), ("norm", "over"),
          ("oblique", "complement"), ("particle", "over"), ("postmodifier", "complement"), ("psych", "complement"), ("purpose", "aim"),
          ("question", "options"), ("revision", "target"), ("stative-relation", "complement")}
# the templates whose word lists only describe their noun (never the class a rule ranges over or a comparison class)
WORD_LISTS = ("witness", "group", "named-entity", "copular", "oblique", "postmodifier", "time")
# an attachment or a link that only ADDS to what its head states: the rest follows without it (in an upward place) …
ADDS = {"time", "time-relation", "location", "direction", "manner", "adjunct", "particle", "oblique", "postmodifier", "depictive",
        "coref", "link", "focus", "purpose", "existential", "evaluation", "duration"}
# … but not under these heads (an exception, a rate), and not these, which say HOW FAR the claim holds
QUALIFYING_HEADS = ("Except", "Per")
QUALIFIES = {"extent", "habitual", "reciprocal", "frequency", "revision"}   # (a revision takes a claim back: it adds nothing)
# a list slot that only NAMES instances its holder does not hang on: when one of them goes, the entry goes and the holder
# stays (a revision still takes its claim back when what was to state the claim anew cannot be written)
LOOSE = {("revision", "by")}
# the referents that are what they are whatever else is said of them: never a function of a rule's range, never the
# thing of one scope (a definite or a possessed thing can be either: each heron's wing)
RIGID = ("named-entity", "reference-time")
META = ("t", "id", "span")
_ORDER = {"entry": 0, "instance": 1, "claim": 2}


def _refs(value):
    if E.is_ref(value):
        yield value[1:]
    elif isinstance(value, list):
        for v in value:
            yield from _refs(v)


class _Reply:
    """One reply's instances as a graph: who refers to whom, through which slot, and where the emitter writes each."""

    def __init__(self, insts: list, catalog: dict, own=None):
        self.insts, self.cat = insts, catalog
        self.by_id = {r["id"]: r for r in insts if isinstance(r, dict) and isinstance(r.get("id"), str)}
        self.own = set(self.by_id) if own is None else set(own)
        self.placed = E.placement(insts, catalog)             # None: the reply cannot be placed
        self.asked_in = E.embedded_asked(insts, catalog)[0]   # an asked word -> the instance that seals the question it stands in

    def template(self, r: dict) -> dict:
        t = r.get("t")
        return (self.cat.get(t) if isinstance(t, str) else None) or {}

    def family(self, r: dict):
        return self.template(r).get("family")

    def asks(self) -> bool:
        return any(self.family(r) == "question" for r in self.insts if isinstance(r, dict) and r.get("id") in self.own)

    def holders(self, iid: str) -> list[tuple]:
        """``(instance, slot, slot spec or None)`` for every reference to ``iid``."""
        out = []
        for r in self.by_id.values():
            if r["id"] == iid:
                continue
            slots = self.template(r).get("slots") or {}
            for key, val in r.items():
                if key not in META and iid in set(_refs(val)):
                    out.append((r, key, slots.get(key)))
        return out

    def head(self, r: dict):
        """The instance ``r`` is written with: the emitter's own table when the reply can be placed (an attachment's
        head; the thing a tying instance follows into a rule), else the instance its ``attaches`` slot names."""
        h = (self.placed or {}).get(r.get("id"), (None, None))[1]
        if h in self.by_id:
            return h
        for sname, spec in (self.template(r).get("slots") or {}).items():
            if spec["type"] == "filler" and spec.get("attaches") and E.is_ref(r.get(sname)) and r[sname][1:] in self.by_id:
                return r[sname][1:]
        return E.carried(list(self.by_id.values()), self.cat).get(r.get("id"))   # what an attachment carries stands with it

    def presupposed(self, r: dict, _seen: tuple = ()) -> bool:
        """A referent the text takes for granted — a name, a definite, a possessed thing, a pronoun, a time named by
        a word. (Not a rule's variable: a class ranged over states nothing once its rule is gone. Nor an asked
        word: it lives in the question that asks it and goes when that goes.)"""
        t = self.template(r)
        if (t.get("mints") or {}).get("asked"):
            return False
        sym_slot = (t.get("mints") or {}).get("symbol")
        if t.get("family") == "referent" and t.get("made_of") and r.get("id") not in _seen:   # made of others: as they all are
            members = [x[1:] for x in (r.get(t["made_of"]) or []) if E.is_ref(x)] if isinstance(r.get(t["made_of"]), list) else []
            if members and all(m in self.by_id and self.presupposed(self.by_id[m], _seen + (r.get("id"),)) for m in members):
                return True
        return t.get("family") == "referent" and (
            (bool(sym_slot) and r.get(sym_slot) not in (None, "", []))
            or any(r.get(s) not in (None, False, [], "") for s in t.get("presupposed") or []))

    def named(self, r: dict) -> bool:
        """A referent that is what it is whatever else is said of it (``RIGID``): a name, the reference time."""
        return r.get("t") in RIGID

    def particular(self, r: dict) -> bool:
        """A particular thing: presupposed, held by no scope and no function of a rule's range — the emitter writes
        its description at the top level, wherever the thing is mentioned — unless a superlative takes the thing's
        own words as its comparison class (their first home game: not their first game)."""
        where = (self.placed or {}).get(r.get("id"))
        return self.presupposed(r) and where is not None and where[0] is None and where[3] is None \
            and not any(self.template(p).get("narrowing") for p, _s, _sp in self.holders(r["id"]))   # its words are a comparison class

    def denies(self, r: dict) -> bool:
        """One of the instance's own shapes denies something (a former mayor: no mayor now), so a word left out of
        its noun's phrase would widen the denial."""
        t = self.template(r)
        for e in t.get("emits") or []:
            if "(Not" not in str(e.get("atom", "")) or ("if_filled" in e and r.get(e["if_filled"]) in (None, "", [])):
                continue
            if "when" not in e or E.holds(e["when"], r, t.get("lexicon")):
                return True
        return False

    def adds(self, r: dict) -> bool:
        """An attachment or a link that only adds to what its head states (``ADDS``, but for an exception or a rate)."""
        return r.get("t") in ADDS and str(r.get("head")) not in QUALIFYING_HEADS

    def strength(self, iid: str) -> float:
        try:
            return float(E.truth_value(iid, self.insts, self.cat)[0])
        except (KeyError, TypeError, ValueError, IndexError):
            return 0.0

    def upward(self, iid: str, seen: tuple = ()) -> bool:
        """Does every claim ``iid`` is part of still follow when a part that narrows ``iid`` is left out?"""
        r = self.by_id.get(iid)
        if r is None or iid in seen:
            return False
        seen += (iid,)
        head = self.head(r)
        if head is not None and not self.upward(head, seen):  # an attachment stands where its head stands
            return False
        for p, slot, spec in self.holders(iid):
            t = self.template(p)
            if spec is None or t.get("narrowing"):           # an unknown slot; a superlative's comparison class
                return False
            if spec["type"] == "filler" and spec.get("attaches"):
                continue                                     # p hangs on it: where it stands is not p's doing
            if t.get("family") == "link" and spec["type"] != "refs":
                if p.get("t") == "focus" and str(p.get("head")) in ("Only", "OnlyCount"):
                    return False                             # "only" excludes: the test turns round
                continue                                     # a resolution, a relation between two stated clauses
            if spec["type"] not in ("refs", "list", "filler"):
                return False
            if spec["type"] == "refs" and (p.get("t"), slot) not in UP:
                return False
            if spec["type"] == "list" and p.get("t") not in WORD_LISTS:
                return False
            if self.strength(p["id"]) < 0.5:                 # a no, a few, a never, a seldom, an unlikely
                return False
            if not self.upward(p["id"], seen):
                return False
        return True

    # ------------------------------------------------------------------ what one problem costs
    def find(self, piece: dict):
        """The instance a problem's piece is about — None when it is not one instance of this reply's own."""
        i = piece.get("index")
        x = self.insts[i] if isinstance(i, int) and 0 <= i < len(self.insts) else self.by_id.get(piece.get("id"))
        if not isinstance(x, dict) or x.get("id") not in self.own \
                or [r for r in self.insts if isinstance(r, dict) and r.get("id") == x["id"]] != [x]:   # one id, two instances
            return None
        return x

    def cut(self, piece: dict) -> dict | None:
        """What to leave out for one problem's piece — ``{"kind": "entry", "of", "slot", "entry", "ids"}``,
        ``{"kind": "instance", "ids"}`` or ``{"kind": "claim", "ids"}`` (the module doc: 1 and 2) — or None."""
        x = self.find(piece)
        if x is None:
            return None
        slots = self.template(x).get("slots") or {}
        entry, head = piece.get("entry"), self.head(x)
        lists = [s for s, sp in slots.items() if sp["type"] == "list" and isinstance(x.get(s), list) and entry in x[s]]
        if entry is not None and lists and piece.get("slot") in (None, *lists) and x.get("t") in WORD_LISTS \
                and not self.denies(x) and (self.upward(x["id"]) or self.particular(x)):
            return {"kind": "entry", "of": x["id"], "slot": piece.get("slot") or lists[0], "entry": entry, "ids": []}
        alone = self.adds(x) and not self.holders(x["id"]) and (head is None or self.upward(head))
        ids = self.closure({x["id"]})
        return {"kind": "instance" if alone and head not in ids else "claim", "ids": ids}

    def closure(self, seed: set) -> list:
        """The seed; everything that refers to it; everything a scope among them held; the head of every attachment
        among them that did more than add to it, or added to it where the claim does not follow without (the module
        doc: 2) — to a fixed point — and then what nothing kept mentions any more (``orphans``)."""
        gone = set(seed)
        changed = True
        while changed:
            changed = False
            for r in self.by_id.values():
                if r["id"] not in gone and any(x in gone for k, v in r.items()
                                                 if k not in META and (r.get("t"), k) not in LOOSE for x in _refs(v)):
                    gone.add(r["id"])                        # it cannot be written without it, or it hung on it
                    changed = True
                if r["id"] not in gone:
                    continue
                host = self.asked_in.get(r["id"])
                if host is not None and host not in gone:    # an asked word left out: what is left of its question asks
                    gone.add(host)                           # something else, so the knowing or asking goes
                    changed = True
                for sname, spec in (self.template(r).get("slots") or {}).items():
                    if E.consumes(spec, r, self.template(r).get("lexicon")):
                        held = {x for x in _refs(r.get(sname)) if x in self.by_id} - gone
                        if spec.get("withdraws"):            # what it took back of an EARLIER sentence stands again as
                            held &= self.own                 # that sentence's record has it (``released``)
                        if held:                             # a scope's content never stands without its scope
                            gone |= held
                            changed = True
                head = self.head(r)
                if head is not None and head not in gone and not (self.adds(r) and self.upward(head)):
                    gone.add(head)                           # what it qualified, or narrowed where that matters
                    changed = True
        return self.orphans(gone)

    def orphans(self, gone: set, named: set = frozenset()) -> list:
        """``gone`` and, with it, what only ``gone`` (or a removed entry: ``named``) mentioned: a referent that is not
        presupposed, a description that hangs on nothing. In the order of the reply."""
        gone = set(gone)
        mentioned = set(named)
        for iid in gone:
            mentioned |= {x for k, v in (self.by_id.get(iid) or {}).items() if k not in META for x in _refs(v)}
        changed = True
        while changed:
            changed = False
            for iid in sorted(mentioned - gone):
                r = self.by_id.get(iid)
                if r is None or iid not in self.own:
                    continue
                fam = self.family(r)
                if fam not in ("referent", "attachment") or self.presupposed(r) or self.head(r) is not None:
                    continue
                if any(p["id"] not in gone for p, _s, _sp in self.holders(iid)):
                    continue
                gone.add(iid)
                mentioned |= {x for k, v in r.items() if k not in META for x in _refs(v)}
                changed = True
        return [r["id"] for r in self.insts if isinstance(r, dict) and r.get("id") in gone]

    def without_entry(self, cut: dict) -> list:
        insts = copy.deepcopy(self.insts)
        for r in insts:
            if isinstance(r, dict) and r.get("id") == cut["of"]:
                r[cut["slot"]] = [v for v in r[cut["slot"]] if v != cut["entry"]]
                if not r[cut["slot"]]:
                    del r[cut["slot"]]
        return insts

    def loosened(self, r, gone: set):
        """A kept instance without the entries of its ``LOOSE`` slots that name what is gone."""
        if not isinstance(r, dict):
            return r
        loose = [k for k in r if (r.get("t"), k) in LOOSE and isinstance(r[k], list) and any(x in gone for x in _refs(r[k]))]
        if not loose:
            return r
        out = dict(r)
        for k in loose:
            out[k] = [v for v in r[k] if not (E.is_ref(v) and v[1:] in gone)]
            if not out[k]:
                del out[k]
        return out

    def released(self, gone: set, kept: list, after: dict) -> set:
        """The instances of EARLIER sentences that a link now gone had taken back, with what the emitter wrote with
        them (their attachments, what they hold, a thing homed with them): they stand again as their own sentences'
        records state them, which is no move. And those of which the link had UNDONE a taking back (it had taken back
        the earlier link that took them): once ``kept`` is all that is left they are placed (``after``) as the
        earlier sentences alone place them, which is as those records state them too."""
        takers = {i for i in gone if any(isinstance(sp, dict) and sp.get("withdraws")
                                         for sp in (self.template(self.by_id.get(i) or {}).get("slots") or {}).values())}
        if not takers or not self.placed:
            return set()
        out = {i for i, w in self.placed.items() if i not in self.own and (w[0] in takers or w[2] in takers or w[6] in takers)}
        changed = True
        while changed:
            changed = False
            for i, w in self.placed.items():
                if i not in out and i not in self.own and (w[0] in out or w[1] in out or w[2] in out):
                    out.add(i)
                    changed = True
        alone = E.placement([r for r in kept if isinstance(r, dict) and r.get("id") not in self.own], self.cat)
        return out | {i for i, where in after.items() if i not in self.own and (alone or {}).get(i) == where}

    def moves(self, iid: str, before: tuple, after: tuple) -> bool:
        """Would the emitter write a kept instance elsewhere — or, where less does not follow, without the state
        that something now gone had asked of it (the last field of ``emit.placement``)?"""
        return before[:-1] != after[:-1] or (before[-1] != after[-1] and not self.upward(iid))

    def settle(self, cut: dict) -> tuple[list, list, str] | None:
        """``(the instances once the cut is made, the ids that went, the kind it came to)`` — with whatever the
        emitter would then write somewhere else left out as well (the module doc: 3), to a fixed point. None when
        that takes an instance that is not this reply's own, or when the reply cannot be placed."""
        graph, gone, kind = self, set(cut["ids"]), cut["kind"]
        if kind == "entry":                                  # the rest is worked out on the reply without the entry:
            graph = _Reply(self.without_entry(cut), self.cat, self.own)
            gone = set(graph.orphans(set(), set(_refs(cut["entry"]))))     # what that entry alone named goes with it
        while True:
            if self.placed is None or gone - self.own:
                return None
            kept = [self.loosened(r, gone) for r in graph.insts if not (isinstance(r, dict) and r.get("id") in gone)]
            after = E.placement(kept, self.cat)
            if after is None:
                return None
            free = self.released(gone, kept, after)          # (an earlier sentence's claim, stated again as it was)
            moved = {i for i, where in after.items()
                     if i in self.placed and i not in free and self.moves(i, self.placed[i], where)} - gone
            if not moved:
                return kept, [r["id"] for r in self.insts if isinstance(r, dict) and r.get("id") in gone], kind
            gone, kind = set(graph.closure(gone | moved)), "claim"


def _report(reply: _Reply, cut: dict, ids: list, kind: str, reason: str) -> dict:
    taken = [reply.by_id[i] for i in ids]
    spans = list(dict.fromkeys(r["span"] for r in taken if isinstance(r.get("span"), str) and r["span"]))
    report = {"kind": kind, "reason": reason, "ids": ids, "spans": spans,
              "span": max(spans, key=len) if spans else None, "instances": copy.deepcopy(taken)}
    if cut["kind"] == "entry":                               # the entry went, whatever else had to go with it
        report.update({"of": cut["of"], "slot": cut["slot"], "entry": cut["entry"]})
    return report


def describe(left: dict) -> str:
    """One line for a finding or a log."""
    names = ", ".join(f"{r.get('t')} {r.get('id')}" for r in left["instances"])
    what = {"entry": f"the entry {left.get('entry')} of {left.get('of')}.{left.get('slot')}" + (f" (with {names})" if names else ""),
            "instance": names, "claim": f"a whole claim ({names})"}[left["kind"]]
    words = f" «{left['span']}»" if left.get("span") else ""
    return f"left out {what}{words}: {left['reason']}"


def unplaceable(insts: list, catalog: dict, own=None, unread=()) -> dict:
    """``{position: why}`` for the instances the emitter cannot place at all (the module doc: 0), among the reply's
    own: one of no template the reply is read with, one with no id, each of two under one id. ``unread``: the names
    of the templates the reply declared in a form that could not be read — an instance of one is an instance of no
    template, also where the catalog has a template of that name (what the reply meant by it is not known)."""
    why, under = {}, {}
    for n, r in enumerate(insts):
        if not isinstance(r, dict):
            continue
        iid = r.get("id")
        if not (isinstance(iid, str) and iid):
            why[n] = "an instance with no id"
            continue
        under.setdefault(iid, []).append(n)
        if own is not None and iid not in own:
            continue
        t = r.get("t")
        if not isinstance(t, str) or t not in catalog or t in unread:
            why[n] = (f"no template {t!r}: neither one of the catalog nor one the reply declares in a form that can be read"
                      if isinstance(t, str) else "an instance that names no template")
    for iid, where in under.items():
        if len(where) > 1 and (own is None or iid in own):
            for n in where:
                why.setdefault(n, f"{len(where)} instances have the id {iid}")
    return why


def _without_unplaceable(insts: list, catalog: dict, own, unread=()) -> tuple[list, list]:
    """``(the instances that can be placed, the reports)``: what cannot be placed goes with everything of the reply
    that it names — a presupposed thing stays, what hangs on it goes — and everything that refers to any of that; and
    then, as for any piece, with whatever the emitter would otherwise write somewhere else (the module doc: 0, 3).
    The instances unchanged and no report when that cannot be done (it would take or move what is not the reply's
    own): the emitter then refuses the reply as it always did."""
    why = unplaceable(insts, catalog, own, unread)
    if not why:
        return insts, []
    dropped = [insts[n] for n in sorted(why)]
    graph = _Reply([x for m, x in enumerate(insts) if m not in why and isinstance(x, dict)], catalog, own)
    seed = set()
    for r in dropped:
        if isinstance(r.get("id"), str) and r["id"]:
            seed.add(r["id"])                                # whatever refers to it cannot be written without it
        for i in {x for k, v in r.items() if k not in META for x in _refs(v)}:
            if i not in graph.by_id or i not in graph.own:
                continue
            if not graph.presupposed(graph.by_id[i]):
                seed.add(i)                                  # a clause, a scope, an indefinite thing: it may have held it
                continue
            # a thing the text presupposes stays, with the clauses that mention it; what HANGS on it goes (a scope
            # seals a thing it lists together with what is said of it), and so does whatever holds it as its content
            seed |= {x["id"] for x in graph.by_id.values() if x["id"] in graph.own and graph.head(x) == i}
            seed |= {p["id"] for p, _slot, spec in graph.holders(i) if p["id"] in graph.own and (spec is None or spec["type"] == "refs")}
    gone = set(graph.closure(seed))
    while True:                                              # a thing that something now gone mentioned may have been
        loose = {x for i in gone for k, v in (graph.by_id.get(i) or {}).items() if k not in META for x in _refs(v)}   # tied to it
        loose = {i for i in loose - gone if i in graph.by_id and i in graph.own and not graph.named(graph.by_id[i])}
        if not loose:                                        # (each heron's wing: no wing of its own) — only a name stands
            break
        gone = set(graph.closure(gone | loose))
    done = graph.settle({"kind": "claim", "ids": [i for i in graph.closure(gone) if i in graph.own]})
    if done is None:
        return insts, []
    kept, gone, _kind = done
    reports = []
    for k, n in enumerate(sorted(why)):
        taken = [insts[n]] + ([graph.by_id[i] for i in gone] if k == 0 else [])    # what went with them: on the first report
        spans = list(dict.fromkeys(x["span"] for x in taken if isinstance(x.get("span"), str) and x["span"]))
        reports.append({"kind": "claim", "reason": why[n], "ids": [x["id"] for x in taken if isinstance(x.get("id"), str)],
                        "spans": spans, "span": max(spans, key=len) if spans else None, "instances": copy.deepcopy(taken)})
    return kept, reports


def unread_templates(declared, imagined) -> set:
    """The names of the templates a reply declared (``templates``) that were not read (``tmpl.imagine.catalog_for``'s
    ``imagined``: the ones that were)."""
    read = {t.get("id") for t in imagined or []}
    return {d["id"] for d in (declared if isinstance(declared, list) else []) if isinstance(d, dict) and isinstance(d.get("id"), str)} - read


def emit(item: dict, catalog: dict | None = None, own=None, unread=()) -> tuple[dict, list, list]:
    """``E.emit`` that goes on without what it cannot write (the module doc): ``(the emission of what is kept, what
    was left out, the kept instances)``. ``own``: the ids that may be left out (default: every instance; in the
    sentence-by-sentence mode the sentence's own, never an earlier sentence's). ``unread``: ``unplaceable``. Raises the ``E.EmitError`` the
    emitter raises for the whole reply when it cannot go on (the module doc: NEVER DONE; more than ``ROUNDS``)."""
    catalog = catalog or CAT.load()
    insts = copy.deepcopy(item.get("instances") or [])
    first = None
    asks = _Reply([r for r in insts if isinstance(r, dict)], catalog, own).asks()
    left: list = []
    if not asks:                                             # (a question is never cut)
        insts, left = _without_unplaceable(insts, catalog, own, set(unread))
    placed_first = len(left)
    for _ in range(ROUNDS + 1):
        try:
            return E.emit({**item, "instances": insts}, catalog, well_formed_only=False), left, insts
        except E.EmitError as exc:
            first = first or exc
            reply = _Reply(insts, catalog, own)
            problems = exc.args[0] if exc.args and isinstance(exc.args[0], list) else []
            pieces = getattr(exc, "pieces", None) or []
            if reply.asks() or not pieces or len(pieces) != len(problems) or len(left) - placed_first >= ROUNDS:
                raise first from None
            cuts = [reply.cut(p) for p in pieces]
            if any(c is None for c in cuts):                 # a problem that is no piece of this reply's own
                raise first from None
            i = min(range(len(cuts)), key=lambda n: (_ORDER[cuts[n]["kind"]], len(cuts[n]["ids"]), n))   # the smallest first
            done = reply.settle(cuts[i])
            if done is None:
                raise first from None
            insts, ids, kind = done
            left.append(_report(reply, cuts[i], ids, kind, pieces[i]["detail"]))
    raise first
