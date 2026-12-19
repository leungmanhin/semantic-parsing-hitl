"""§5.2 ROLE-FILLER CLUSTERING — role correspondences as typed, contextual, directed mappings, never merges (the
decisions of 2026-11-04 and 2026-12-16).

THE QUESTION is when two role slots name the same participant. Similar fillers do not answer it: over the stored
parses the two slots of one verb that are filled most alike are who catches and what is caught — dogs and men do both —,
and who puts things away is filled like who removes them. So nothing is renamed and nothing is merged. What is mined
is a CORRESPONDENCE, and it is written as a rule from the start: the class it is for, the relation that becomes
another, its direction, and what must be present for it to apply.

    ride:   (And (Member $e ride) (Patient $e $p1))  →  (Theme $e $p1)
    hand:   (And (Member $x hand) (Possession $x $p1))  →  (PartOf $x $p1)
    sell → buy, the seller being the one bought from:
            (And (Member $e sell) (Agent $e $p1) (Recipient $e $p2) (Theme $e $p3))
            →  (And (Member (sk_p52_buy $e) buy) (Source (sk_p52_buy $e) $p1) (Recipient (sk_p52_buy $e) $p2) …)

THE UNIT is the SLOT: the class of an individual with a relation it bears to another (``ride.Patient``,
``hand.Possession``). A slot's relation holds between individuals (``is_slot``): a participant role of the substrate,
what one thing is to another (a part, a possession, a place it is in), or a preposition (``In``, ``With``) —
never a class, a time or a manner, so that a mapping stays inside one type. The slots of the mining share and what
fills them are the PROFILE (``slots.jsonl``): evidence beside a candidate, and never what proposes one.

THE SOURCE OF THE CANDIDATES is §5.4's alignment (``fusenf.mine.paraphrase``): two sentences of a pair whose
individuals correspond. Where the two describe the same individual and relate it to the same other one by DIFFERENT
relations, that is a candidate:

  * ONE CLASS (``ride`` on both sides): the relations that change. The roles an event's own template states change
    together, since they come from one choice (``catch``: Agent → Recipient with Patient → Theme); a relation that a
    template of its own adds (``Location``, ``In``) is a candidate apart.
  * TWO CLASSES (``sell`` / ``buy``): the whole mapping, with the roles that keep their name, which must be present
    too. Where the DOER is the same on both sides the two classes are said of one event. Where the doer changes, the
    other description is of a SECOND EVENT, made from the first one, with its time and its place (``CARRIED``): on
    one event whatever is said of the doing would cross over ("Priya eagerly sold" would give "Omar eagerly bought").
    The doer is the participant an event's template names first.

A candidate is a two-way UNIT, a mapping and its reverse, each direction a rule of its own with tests of its own.

    python -m fusenf.mine role_filler --run NAME --step propose    (our side: profile, candidates, the tests' questions)
    (engine)  --step engine1                                       (the contrast tests; the check set's own questions)
    … --step support                                               (the tests read; what the labels say of the passing ones)
    (engine)  --step engine2
    … --step admit                                                 (admission; the admitted ones together)
    (engine)  --step engine3
    … --step settle                                                (the final set; the evaluation and the check set)
    (engine)  --step engine4
    … --step evaluate                                              (the scores, the page)
    python -m fusenf.mine role_filler --run NAME --step all --engine-python <the chainer env's python>

The run NAME must hold §5.4's results (``paraphrase --step all``): its alignments, its round 1 and what it admitted.

A MANUAL EVALUATION may stand beside a run: ``fusenf/runs/NAME/role_filler.review.json``, written by hand once the rules
are there — for the rules of a direction a verdict, keep or remove, with its reason (``review_of``). It is no step, and
no step of the mining reads it: what is admitted, handed on and scored stays what the method found. ``--step evaluate``
reads it for the page alone, and prints it beside the admitted rules, or that there is none; a file that is no review
stops that step before it writes anything.
"""
from __future__ import annotations

import collections
import functools
import hashlib
import itertools
import json
import math
import os
import re
import subprocess
import sys
import time

from . import REPO, RUNS, align as AL, atoms as A, candidates as CD, chainer as CH, lift as L, paraphrase as PA
from tmpl import answers as ANS

DEFAULT = {
    **{k: PA.DEFAULT[k] for k in ("min_confidence", "polarity_cut", "coref_threshold", "beam", "loose_yes")},
    "steps": 1600,                     # the engine's steps per query: a question of several parts that one long rule concludes
    #                                    has no answer within 400 (measured on upstream master, 2026-12-16)
    "min_own_families": 1,             # admission, one class: yes pairs of this many families for the class itself …
    "min_change_families": 2,          # … and of this many for its change of relations, over every class
    "min_two_class_families": 2,       # admission, two classes: yes pairs of this many families of its own
}
DIRS = ("forward", "back")
ENTITY = {"Entity", "Instance"}
CLASS_HEADS = ("Member", "GroupOf")                                    # a thing's class, stated of one or of several
CARRIED = tuple(sorted(A.TENSE_HEADS)) + ("Time", "Location")          # what a second event has from the first: when and where


# ------------------------------------------------------------------------------------------------ the slots

def _declared_slots() -> set:
    """The declared relations that hold between individuals: the participant roles (a role whose second place takes an
    entity — not Manner, Direction or Time) and what one thing is to another (PartOf, Possession, LocatedIn …; an
    identity is no slot)."""
    out = set()
    for h, e in A.HEADS.items():
        t = [set(x.split("|")) for x in e.get("arg_types") or []]
        if len(t) == 2 and ((e.get("kind") == "role" and "Entity" in t[1]) or (e.get("kind") == "relation" and t[0] & ENTITY and t[1] & ENTITY)):
            out.add(h)
    return out - {"Same"}


DECLARED = _declared_slots()


def individual(t) -> bool:
    return isinstance(t, str) and t.startswith("sk_")


def is_slot(head: str, filler, types: dict) -> bool:
    """Does ``(head x filler)`` relate an individual to another participant — or to a word standing for one
    ("peel turnips")? A preposition's relation is a slot where no event fills it: ``To`` is also the connective of a purpose."""
    if head in DECLARED:
        return True
    e = A.HEADS.get(head) or {}
    return (e.get("kind") == "oblique" or "oblique_types" in e) and not (individual(filler) and "Event" in (types.get(filler) or ()))


def _emitted(template: dict) -> list[str]:
    return [e.get("atom") or "" for e in template.get("emits") or []]


def frames(catalog: dict) -> dict:
    """The event templates with the participant roles they state of their own event, in the order of their slots:
    ``{"acquisition": ["Recipient", "Theme", "Source"], "transfer": ["Agent", "Recipient", "Theme"], …}``. The first one
    is the DOER."""
    out = {}
    for name, t in catalog.items():
        texts = _emitted(t)
        if not any(x.startswith("(Member @id {") for x in texts):
            continue
        roles = [m.group(1) for m in (re.match(r"\((\w+) @id \{", x) for x in texts) if m and m.group(1) in DECLARED and A.KIND[m.group(1)] == "role"]
        if roles:
            out[name] = list(dict.fromkeys(roles))
    return out


def own_classes(catalog: dict) -> set:
    """``(template, head)`` where the template states the class of its OWN individual (``(Member @id {class})``), and
    not a property of another's ("the hand is cold": ``(Member {bearer} {property})``)."""
    return {(name, h) for name, t in catalog.items() for x in _emitted(t) for h in CLASS_HEADS if x.startswith(f"({h} @id ")}


class Catalog:
    """What this method reads off the template catalog: the event templates' frames, the roles an event template
    states itself (``own``; any other relation is added by a template of its own), and whose class a template states."""

    def __init__(self, catalog: dict):
        self.frames = frames(catalog)
        self.own = {r for roles in self.frames.values() for r in roles}
        self.own_class = own_classes(catalog)
        self.leads = {roles[0] for roles in self.frames.values()}

    def lead(self, d: dict) -> str | None:
        """The role of an event's doer: the first its template names. Inside a scope the atoms name the operator's
        template, so there the frames decide that can hold the event's own roles — ``None`` when they do not agree."""
        if d["template"] in self.frames:
            return self.frames[d["template"]][0]
        stated = {r for r, _t in d["slots"] if r in self.own}
        leads = {roles[0] for roles in self.frames.values() if stated and stated <= set(roles)}
        return leads.pop() if len(leads) == 1 else None


def descriptions(graph: dict, cat: Catalog) -> dict:
    """What a sentence says of each individual that has a class: ``{symbol: {"class", "by": "Member" | "GroupOf",
    "event", "template", "top", "slots": {(relation, filler): top}}}``. ``top``: stated at the top level, where a rule
    can meet it — not only under a negation, a modal, a reported clause or a tense. What stands under one of those is
    read all the same: a catching that is denied or only tried names its participants as a claimed one does. The sides
    of a rule are left out (a rule's own variables are no individuals), and so is an atom stated at a strength under 0.5."""
    types, out = graph.get("types") or {}, {}
    for a in graph["atoms"]:
        if a["kind"] != "content" or len(a["args"]) != 2 or a["s"] < 0.5 or L.rule_of(a["scope"]):
            continue
        s, t = a["args"]
        if not individual(s):
            continue
        top = not a["scope"] and not a.get("tense")
        d = out.setdefault(s, {"class": None, "by": None, "own": False, "event": "Event" in (types.get(s) or ()), "template": None,
                               "top": False, "slots": {}})
        if a["head"] in CLASS_HEADS:
            if not isinstance(t, str) or individual(t) or A.is_variable(t):
                continue                                          # a narrowed class: its noun is stated beside it
            own = (a.get("template"), a["head"]) in cat.own_class
            if d["class"] is None or (own and not d["own"]):
                d.update({"class": t, "by": a["head"], "own": own, "top": top, "template": a.get("template") if top else None})
            elif d["class"] == t and top and not d["top"]:
                d.update({"top": True, "template": a.get("template")})
        elif is_slot(a["head"], t, types):
            k = (a["head"], ANS.render(t))
            d["slots"][k] = d["slots"].get(k, False) or top
    return {s: d for s, d in out.items() if d["class"] is not None}


def fillers_of(graph: dict, described: dict) -> dict:
    """An individual → what it is as a filler: its class, or a name's ``<name>``."""
    out = {s: d["class"] for s, d in described.items()}
    for a in graph["atoms"]:
        if a["head"] == "Name" and a["args"] and individual(a["args"][0]):
            out.setdefault(a["args"][0], "<name>")
    return out


def profile(sentences) -> dict:
    """THE SLOT PROFILE over ``(graph, descriptions)`` of sentences: ``{(class, relation): {"event", "families",
    "sentences", "fillers": {filler: families}, "siblings": {relation: families}}}`` — everything counted by family."""
    slots: dict = {}
    for g, described in sentences:
        what, fam = fillers_of(g, described), g.get("family") or g["id"]
        for d in described.values():
            for (r, t), _top in d["slots"].items():
                p = slots.setdefault((d["class"], r), {"event": d["event"], "families": set(), "sentences": set(),
                                                       "fillers": collections.defaultdict(set), "siblings": collections.defaultdict(set)})
                p["families"].add(fam)
                p["sentences"].add(g["id"])
                p["fillers"][what.get(t, "<unnamed>") if individual(t) else t].add(fam)
                for r2, _t2 in d["slots"]:
                    if r2 != r:
                        p["siblings"][r2].add(fam)
    return slots


class Similarity:
    """How alike two slots are filled: the cosine of their fillers, each weighed by how much more often it fills the
    slot than its share of all fillings (positive pointwise mutual information). Evidence beside a candidate, and no
    sign of a correspondence (``most_alike``, on the page)."""

    def __init__(self, slots: dict):
        self.n = {s: {f: len(v) for f, v in p["fillers"].items() if not f.startswith("<")} for s, p in slots.items()}
        self.slot = {s: sum(v.values()) for s, v in self.n.items()}
        self.filler = collections.Counter()
        for v in self.n.values():
            self.filler.update(v)
        self.total = sum(self.slot.values())

    def vector(self, s) -> dict:
        return {f: w for f, n in self.n.get(s, {}).items()
                for w in [math.log(n * self.total / (self.slot[s] * self.filler[f]))] if w > 0}

    def of(self, s1, s2) -> tuple:
        """``(the cosine, the fillers both have)``; ``None`` for a slot that nothing with a class fills."""
        a, b = self.vector(s1), self.vector(s2)
        norm = math.sqrt(sum(w * w for w in a.values())) * math.sqrt(sum(w * w for w in b.values()))
        both = sorted(set(a) & set(b), key=lambda f: (-a[f] * b[f], f))
        return (round(sum(a[f] * b[f] for f in both) / norm, 2) if norm else None), both

    def most_alike(self, slots: dict, families: int = 5, keep: int = 8) -> dict:
        """The event slots of at least ``families`` families that are filled most alike: ``{"one_class": [...],
        "two_classes": [...]}``, each ``[similarity, slot, slot, the fillers both have]``."""
        big = sorted(s for s, p in slots.items() if p["event"] and len(p["families"]) >= families)
        rank = sorted(([*self.of(a, b), a, b] for k, a in enumerate(big) for b in big[k + 1:]), key=lambda x: (-(x[0] or 0), x[2], x[3]))
        out = {"slots": len(big), "families": families}
        for kind, same in (("one_class", True), ("two_classes", False)):
            out[kind] = [[v, ".".join(a), ".".join(b), both[:4]] for v, both, a, b in rank if (a[0] == b[0]) == same][:keep]
        return out


# --------------------------------------------------------------------------------------- the candidates of a pair

def _names(graph: dict) -> dict:
    """A name → the one individual of the graph that bears it (a name that two bear tells nobody apart)."""
    who: dict = collections.defaultdict(set)
    for a in graph["atoms"]:
        if a["head"] == "Name" and len(a["args"]) == 2 and individual(a["args"][0]):
            who[a["args"][1]].add(a["args"][0])
    return {n: next(iter(s)) for n, s in who.items() if len(s) == 1}


def correspondence(phi: dict, gx: dict, gy: dict) -> dict:
    """The individuals of two aligned sentences that are the same one: the aligner's ``phi``, and the bearers of THE SAME
    NAME that it left out. The aligner reads no names (they are surface records), so whoever is known by name alone
    corresponds through a shared role — and here the role is what changes: "Priya sold the canoe to Omar" / "Omar
    bought the canoe from Priya" leaves Priya out."""
    out, taken = dict(phi), set(phi.values())
    nx, ny = _names(gx), _names(gy)
    for n in sorted(set(nx) & set(ny)):
        if nx[n] not in out and ny[n] not in taken:
            out[nx[n]] = ny[n]
            taken.add(ny[n])
    return out


def _by_filler(d: dict, phi: dict | None = None) -> dict:
    """The relations a description gives each participant, the participant written as the OTHER side's (``phi``) where
    it corresponds; a word stands for itself."""
    out: dict = collections.defaultdict(set)
    for r, t in d["slots"]:
        u = t if phi is None or not individual(t) else phi.get(t)
        if u is not None:
            out[u].add((r, t))
    return out


def changes(X: dict, Y: dict, phi: dict) -> tuple[list, list, int]:
    """Two descriptions of one individual: ``(the relations that change, the relations that stay, how many could not be
    paired)``, each ``(relation in X, relation in Y, the participant in X, the same in Y)``. A change is ONE relation
    of X to a participant against ONE of Y: where several are left on a side nothing says which became which."""
    xs, ys = _by_filler(X, phi), _by_filler(Y)
    changed, kept, unpaired = [], [], 0
    for u in sorted(set(xs) & set(ys)):
        rx, ry = dict(xs[u]), dict(ys[u])
        kept += [(r, r, rx[r], ry[r]) for r in sorted(set(rx) & set(ry))]
        lx, ly = sorted(set(rx) - set(ry)), sorted(set(ry) - set(rx))
        if len(lx) == len(ly) == 1:
            changed.append((lx[0], ly[0], rx[lx[0]], ry[ly[0]]))
        elif lx and ly:
            unpaired += 1
    return changed, kept, unpaired


def _one_to_one(m: list) -> bool:
    return len({r for r, _ in m}) == len({s for _, s in m}) == len(m)


def _flipped(m) -> tuple:
    return tuple(sorted((s, r) for r, s in m))


def doer_changes(mapping: dict, lead_a: str | None, lead_b: str | None, leads: set) -> bool:
    """Is the one who does the first class another participant than the one who does the second? ``lead_*``: the doer's
    role on each side where its template says it (``Catalog.lead``). Where one side's does not, the role its participant
    has there decides: an event role that no template leads with is not the doer's; a relation that is no event role
    (the possessor of "the skipper's arrival") does not say. Nothing known of either: the same doer."""
    def another(role, lead):
        return role != lead if lead else (A.KIND.get(role) == "role" and role not in leads)
    back = {s: r for r, s in mapping.items()}
    if lead_a in mapping:
        return another(mapping[lead_a], lead_b)
    return lead_b in back and another(back[lead_b], lead_a)


def candidates_of_pair(phi: dict, dx: dict, dy: dict, cat: Catalog) -> tuple[list, int]:
    """The correspondences that the descriptions of two sentences propose, their individuals paired by ``phi``, in the
    direction X → Y — ``[{"key": (class of X, class of Y, the mapping), "event", "second", "x": {"anchor", "fillers": {relation:
    [participants]}}, "y": …}]`` —, and how many relations could not be paired. The labels are not read."""
    out, unpaired = [], 0
    for e, f in sorted(phi.items()):
        X, Y = dx.get(e), dy.get(f)
        if X is None or Y is None:
            continue
        changed, kept, n = changes(X, Y, phi)
        unpaired += n
        if not changed:
            continue
        if X["class"] == Y["class"]:
            own = [c for c in changed if c[0] in cat.own and c[1] in cat.own]
            groups = ([own] if own else []) + [[c for c in changed if c[:2] == k] for k in sorted({c[:2] for c in changed if c not in own})]
            second = False
        else:
            groups = [changed + [c for c in kept if c[0] in cat.own]]
            m = {c[0]: c[1] for c in groups[0]}
            second = X["event"] and Y["event"] and doer_changes(m, cat.lead(X), cat.lead(Y), cat.leads)
        for g in groups:
            m = sorted({c[:2] for c in g})
            if not _one_to_one(m):
                unpaired += 1
                continue
            sides = [{"anchor": s, "fillers": {r: sorted({c[at] for c in g if c[k] == r}) for r in sorted({c[k] for c in g})}}
                     for s, k, at in ((e, 0, 2), (f, 1, 3))]
            out.append({"key": (X["class"], Y["class"], tuple(m)), "event": X["event"] or Y["event"], "second": second, "x": sides[0], "y": sides[1]})
    return out, unpaired


# ---------------------------------------------------------------------------------------------- units and rules

def unit_name(a: str, b: str, mapping) -> str:
    """``ride: Patient ⇄ Theme``; two classes: ``buy ⇄ sell: Recipient, Source ⇄ Agent, Theme`` (a relation that keeps
    its name once)."""
    return (a if a == b else f"{a} ⇄ {b}") + ": " + ", ".join(r if r == s else f"{r} ⇄ {s}" for r, s in mapping)


def units_of(pairs: list[dict], graphs: dict, described: dict, cat: Catalog) -> tuple[list[dict], int]:
    """The two-way units that aligned pairs propose, in the order of their keys, each ``{"name", "a", "b", "map":
    [[r, s], …] (the forward direction, a → b), "event", "second", "occurrences": [{"pair", "family", "dataset", "label":
    yes | loose | no, "forward": {"sentence", "anchor", "fillers"}, "back": {…}}]}`` — ``forward``: the side that
    describes it the first way; and how many relations could not be paired. The label is a field here."""
    units: dict = {}
    unpaired = 0
    for pr in pairs:
        phi = correspondence(pr["alignment"]["phi"], graphs[pr["x"]], graphs[pr["y"]])
        found, n = candidates_of_pair(phi, described[pr["x"]], described[pr["y"]], cat)
        unpaired += n
        for c in found:
            a, b, m = c["key"]
            back = (b, a, _flipped(m))
            key, sides = (c["key"], ("x", "y")) if c["key"] <= back else (back, ("y", "x"))
            u = units.setdefault(key, {"name": unit_name(*key), "a": key[0], "b": key[1], "map": [list(p) for p in key[2]],
                                       "event": False, "second": False, "occurrences": []})
            u["event"], u["second"] = u["event"] or c["event"], u["second"] or c["second"]
            u["occurrences"].append({"pair": pr["pair"], "family": pr["family"], "dataset": pr["dataset"],
                                     **{w: {"sentence": pr[s], **c[s]} for w, s in zip(DIRS, sides)}})
    return [units[k] for k in sorted(units)], unpaired


def label_word(pair: dict, loose: list) -> str:
    """The pair's yes / no as support reads it: ``yes``, ``loose`` (a yes of a set whose standard is looser than
    equivalence: kept apart), ``no``."""
    return "no" if not PA.yes_no(pair) else "loose" if pair["dataset"] in loose else "yes"


def _conj(atoms: list):
    return atoms[0] if len(atoms) == 1 else ["And"] + atoms


def _rule(premise: list, conclusion: list) -> str:
    """A rule named by its own text, so that the same rule has the same name in every run."""
    body = ANS.render(["Implication", _conj(premise), _conj(conclusion)])
    return f"(: p52_{hashlib.md5(body.encode('utf-8')).hexdigest()[:12]} {body} {AL.RULE_TV})"


def made_event(b: str) -> str:
    """The name of the second event, a function of the first: ``(sk_p52_buy $e)`` is the buying of that selling."""
    return f"sk_p52_{b}"


def directed(unit: dict, way: str) -> dict:
    """One direction of a unit, with its rules: ``{"unit", "way", "a", "b", "map", "event", "second", "concludes":
    [relations], "rules": [...], "carry": {head: rule}}``.

    ONE CLASS, or two classes of one event: the new relations (and the new class) are said of the same individual. A
    thing's class is stated of one or of several (``CLASS_HEADS``), so a thing has a rule for each. A SECOND EVENT: the
    whole description is said of the event the rule makes, and one rule for each of ``CARRIED`` gives it the first
    event's time and place — a job loads those whose statement its sentence has (``loaded``)."""
    a, b, m = (unit["a"], unit["b"], [tuple(p) for p in unit["map"]]) if way == "forward" \
        else (unit["b"], unit["a"], list(_flipped([tuple(p) for p in unit["map"]])))
    x = "$e" if unit["event"] else "$x"
    part = {r: f"$p{k}" for k, (r, _s) in enumerate(m, 1)}
    rules, carry = [], {}
    for by in ("Member",) if unit["event"] else CLASS_HEADS:
        premise = [[by, x, a]] + [[r, x, part[r]] for r, _s in m]
        if unit["second"]:
            e2 = [made_event(b), x]
            rules.append(_rule(premise, [[by, e2, b]] + [[s, e2, part[r]] for r, s in m]))
            for h in CARRIED:
                if h not in {s for _r, s in m} | {r for r, _s in m}:
                    more = [] if h in A.TENSE_HEADS else ["$c"]
                    carry[h] = _rule(premise + [[h, x] + more], [[h, e2] + more])
        else:
            rules.append(_rule(premise, ([[by, x, b]] if a != b else []) + [[s, x, part[r]] for r, s in m if r != s]))
    concludes = sorted({s for r, s in m if unit["second"] or r != s} | ({"Member"} if a != b else set()))
    return {"unit": unit["name"], "way": way, "a": a, "b": b, "map": m, "event": unit["event"], "second": unit["second"],
            "concludes": concludes, "rules": rules, "carry": carry}


def loaded(d: dict, statements: list[str]) -> list[str]:
    """The rules of a direction that a space can use: its own, and of those that carry the time and the place over the
    ones whose statement the space has (the others have nothing to carry)."""
    return d["rules"] + [r for h, r in d["carry"].items() if any(f"({h} " in st for st in statements)]


# ------------------------------------------------------------------------------------------- the contrast tests

#: What the tests bring into a scene: the third entity, an individual of another class that bears the mapping's
#: relations to it, and the modifier that is there and the one that is not.
THIRD, NAME = "sk_third_1", '"Noor"'
OTHER, OTHERS = "sk_other_1", {True: ("greet", "measure", "repair"), False: ("lantern", "basket", "ladder")}
THIRD_ROLES = {True: ("Beneficiary", "CoAgent", "Instrument", "Stimulus"), False: ("Near", "Beside", "With", "On")}
MODIFIERS = {True: ("Manner", "eagerly", "reluctantly"), False: ("Member", "striped", "spotted")}
TESTS = ("original", "swap", "third_entity", "negation", "modifier")


def scene(graph: dict, d: dict, e: str) -> list:
    """One match at the atom level: what the sentence states of the individual — its class, its relations, a manner,
    its tense — and the class or name of everyone it relates it to, each as if it were plainly stated (a catching that
    somebody only tried is a catching here: the tests are about the mapping, not about the sentence)."""
    about = {t for _r, t in d["slots"] if individual(t)}
    out: dict = {}
    for a in graph["atoms"]:
        args = a["args"]
        if a["kind"] == "scope" or not args or a["s"] < 0.5 or L.rule_of(a["scope"]):
            continue
        of_it = args[0] == e and (a["head"] in A.TENSE_HEADS or a["head"] == "Manner" or (a["head"] in CLASS_HEADS and args[1] == d["class"])
                                  or (len(args) == 2 and (a["head"], ANS.render(args[1])) in d["slots"]))
        of_them = args[0] in about and (a["head"] == "Name" or (a["head"] in CLASS_HEADS and isinstance(args[1], str)))
        if of_it or of_them:
            atom = [a["head"]] + args
            out.setdefault(ANS.render(atom), atom)
    return list(out.values())


def contrast(d: dict, match: dict, atoms: list) -> dict:
    """The contrast tests of one direction on one match (``{"anchor", "fillers": {relation: [participants]}}``) with its
    ``scene``: ``{"plain": statements, "denied": statements, "questions": [{"test", "in": plain | denied, "want": "+" | "none",
    "q"}]}``. The candidate's own rules are the only mined ones in the space.

      original       what the mapping concludes is derived, with everything below in the scene
      swap           no target relation takes another participant, and the sentence with two participants exchanged does
                     not follow (of a thing: the thing and the one it is related to)
      third_entity   one more of the same kind, in a relation the mapping does not name, does not come into the mapping;
                     and where an individual of another class bears the first description's relations to it, nothing
                     follows: the mapping is for its class
      negation       where the first description is denied, the second is not derived
      modifier       another modifier than the one that is there is not derived; of a second event, not even that one —
                     it is the first doer's — while the first event's time and place are
    """
    e, ev = match["anchor"], d["event"]
    at = "$q" if d["second"] else e
    stated = {ANS.render(x) for x in atoms}
    filled = [(r, s, x) for r, s in d["map"] for x in match["fillers"].get(r, [])]
    by = "Member" if ev else _class_head(atoms, e)                # (a group's new class is stated of several too)
    new = [[by, at, d["b"]]] if d["a"] != d["b"] else []
    target = new + [[s, at, x] for r, s, x in filled if d["second"] or r != s]
    related = [(x[0], ANS.render(x[2])) for x in atoms if x[0] not in CLASS_HEADS and len(x) == 3 and x[1] == e and x[0] not in ("Manner", "Name")]
    moved = [(r, s, x) for r, s, x in filled if d["second"] or r != s]
    qs: list = []

    def ask(test, want, q, where="plain"):
        entry = {"test": test, "in": where, "want": want, "q": f"(: $prf {ANS.render(_conj(q))} $tv)"}
        if entry not in qs:
            qs.append(entry)

    def wrong(test, atom):                                        # a statement that must not follow (of a second event: of that one)
        if d["second"] or ANS.render(atom) not in stated:
            ask(test, "none", ([["Member", at, d["b"]]] if d["second"] else []) + [atom])
    ask("original", "+", target)
    for r, s, x in moved:
        same = {y for r2, y in related if r2 == r}                # what fills the same relation moves with it
        for r2, y in related:
            if y in same:
                continue
            wrong("swap", [s, at, y])
            exchanged = [[r, e, y], [r2, e, x]]
            if not all(ANS.render(x2) in stated for x2 in exchanged):
                ask("swap", "none", exchanged)
        if not ev and individual(x):
            wrong("swap", [s, x, e])
            wrong("swap", [r, x, e])
        wrong("third_entity", [s, at, THIRD])
    used = {r for r, _ in related} | {x for p in d["map"] for x in p}
    role = next((h for h in THIRD_ROLES[ev] if h not in used), THIRD_ROLES[ev][0])
    like = next((x[2] for _r, _s, p in moved for x in atoms if x[0] in CLASS_HEADS and x[1] == p), None) \
        or next((p for _r, _s, p in moved if not individual(p) and re.fullmatch(r"\w+", p)), None)
    third = [["Member", THIRD, like]] if like else [["Name", THIRD, NAME]]
    theirs = [["Member", OTHER, next(c for c in OTHERS[ev] if c not in (d["a"], d["b"]))]] + [[r, OTHER, THIRD] for r, _s in d["map"]]
    if not d["second"]:                                           # (a second event of it would answer to $q above)
        for atom in ([["Member", OTHER, d["b"]]] if d["a"] != d["b"] else []) + [[s, OTHER, THIRD] for r, s in d["map"] if r != s]:
            if atom not in theirs:
                ask("third_entity", "none", [atom])
    head, there, other = MODIFIERS[ev]
    own = next((x[2] for x in atoms if x[0] == "Manner" and x[1] == e), None)
    there, other = own or there, other if own != other else there
    for m in [other] + ([there] if d["second"] else []):
        ask("modifier", "none", target + [[head, at, m]])
    if d["second"]:
        kept = [[x[0], at] + x[2:] for x in atoms if x[0] in d["carry"] and x[1] == e]
        if kept:
            ask("modifier", "+", target + kept)
    source = [[by, e, d["a"]]] + [[r, e, x] for r, _s, x in filled]
    ask("negation", "none", target, "denied")
    plain = atoms + third + [[role, e, THIRD]] + theirs + ([[head, e, there]] if not own else [])
    denied = [["Not", _conj(source)]] + [x for x in atoms if x[1] != e]
    return {w: [f"(: c{k} {ANS.render(x)} (STV 1.0 0.99))" for k, x in enumerate(xs, 1)] for w, xs in (("plain", plain), ("denied", denied))} \
        | {"questions": qs}


def _class_head(atoms: list, e: str) -> str:
    return next((x[0] for x in atoms if x[0] in CLASS_HEADS and x[1] == e), "Member")


# --------------------------------------------------------------------------------------------- the inputs of a run

KEY = {"slot": "class + relation", "alignment": "fusenf.mine.align + equal names"}
CHECK = {"dataset": "gluediag",            # the check set (the decision of 2026-12-16): expert labels, never mined
         "pairs": os.path.join(REPO, "datasets", "prepared", "gluediag.pairs.jsonl"),
         "parsed": os.path.join(REPO, "datasets", "sample", "gluediag.parsed.jsonl")}


def stamp(run: str, params: dict) -> str:
    """What every step after ``propose`` rests on: §5.4's results, the units proposed from them, the parameters. A step
    writes it beside what it works out and the next step compares (``output_of``), so that units proposed anew, or a
    looser parameter, are never read against what was asked of the old ones."""
    h = hashlib.md5(json.dumps(params, sort_keys=True).encode("utf-8"))
    for path in [os.path.join(PA._out(run), f) for f in ("pairs.jsonl", "verdicts1.json", "admitted.json")] + [_file(run, "proposed.jsonl")]:
        with open(path, "rb") as fh:
            h.update(hashlib.md5(fh.read()).digest())
    return h.hexdigest()


def output_of(run: str, params: dict, step: str) -> dict:
    """What a step worked out, if it read the run as it stands now."""
    path = _file(run, f"{step}.json")
    out = PA._json(path) if os.path.exists(path) else {}
    if out.get("of") != stamp(run, params):
        raise RuntimeError(f"the step {step} has not run on the units as they are proposed now, with these parameters: run --step {step} "
                           "and the steps after it")
    return out


def params_of(**overrides) -> dict:
    p = dict(DEFAULT)
    p.update({k: v for k, v in overrides.items() if v is not None})
    return p


def _out(run: str) -> str:
    return os.path.join(RUNS, run, "role_filler")


def _file(run: str, name: str) -> str:
    return os.path.join(_out(run), name)


def _write_json(path: str, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


class Source:
    """§5.4's stored results of the run, and — for the steps that ask — the template catalog (``catalog``, ``cat``) and
    the run's sentences as this method reads them: on the resolved view (``graphs``), described (``described``)."""

    FILES = ("pairs.jsonl", "sentences.jsonl", "verdicts1.json", "background.json", "admitted.json", "candidates.jsonl")

    def __init__(self, run: str, params: dict):
        src = PA._out(run)
        lacks = [f for f in self.FILES if not os.path.exists(os.path.join(src, f))]
        if lacks:
            raise RuntimeError(f"run {run} has no finished paraphrase step ({', '.join(lacks)} missing): this step reads its results — "
                               f"python -m fusenf.mine paraphrase --run {run} --step all")
        self.run, self.params = run, params
        self.pairs = {p["pair"]: p for p in PA._jsonl(os.path.join(src, "pairs.jsonl"))}
        self.sentences = {s["id"]: s for s in PA._jsonl(os.path.join(src, "sentences.jsonl"))}
        self.first = PA._json(os.path.join(src, "verdicts1.json"))
        self.background = CH.background_of(PA._json(os.path.join(src, "background.json")))

    @functools.cached_property
    def catalog(self) -> dict:
        from tmpl import catalog as CAT                                   # noqa: PLC0415 (our side only)
        return CAT.load()

    @functools.cached_property
    def cat(self) -> Catalog:
        return Catalog(self.catalog)

    @functools.cached_property
    def graphs(self) -> dict:
        return {g["id"]: AL.resolve_graph(g, (self.sentences.get(g["id"]) or {}).get("canon") or {})
                for g in A.read_graphs(os.path.join(RUNS, self.run, "graphs.jsonl"))}

    @functools.cached_property
    def described(self) -> dict:
        return {i: descriptions(g, self.cat) for i, g in self.graphs.items()}

    def share(self, role: str) -> list[dict]:
        return [p for p in self.pairs.values() if p["role"] == role]


def check_set(params: dict, catalog: dict) -> tuple[list[dict], dict, dict]:
    """The check set's pairs aligned and asked as §5.4 asks a mining pair, with the experts' label of each direction as a
    field: ``(pairs, sides by sentence, counts)``. Nothing is mined from it."""
    from tmpl import coverage as C                                       # noqa: PLC0415 (our side only)
    for path in (CHECK["pairs"], CHECK["parsed"]):
        if not os.path.exists(path):
            raise RuntimeError(f"{os.path.relpath(path, REPO)} is missing: the check set's pairs are written by datasets/prepare.py, its parses are in datasets/sample/")
    by_doc = {str(r["doc"]): r for r in C.latest(PA._jsonl(CHECK["parsed"]))}
    sides: dict = {}

    def side(doc):
        if doc not in sides:
            sides[doc] = AL.Side.of_record(by_doc[doc], catalog, params["coref_threshold"]) if doc in by_doc else None
        return sides[doc]
    out, n = [], collections.Counter()
    for p in PA._jsonl(CHECK["pairs"]):
        X, Y = side(str(p["a"])), side(str(p["b"]))
        if X is None or Y is None:
            n["a sentence was not parsed or gives no statements"] += 1
            continue
        al = AL.align(X, Y, params["beam"])
        inv = {t: s for s, t in al["phi"].items()}
        pid = str(p["pair"])
        out.append({"pair": pid, "dataset": CHECK["dataset"], "family": p.get("family"), "role": "check", "x": X.id, "y": Y.id,
                    "texts": [X.text, Y.text], "labels": {k: p.get(k) for k in ("label", "ab", "ba")}, "domain": p.get("domain"), "tags": p.get("tags"),
                    "alignment": {"phi": al["phi"], "kinds": dict(collections.Counter(k for _, _, k, _ in al["pairs"]))},
                    "core_flip": AL.core_flip(X, Y, al),
                    "queries": {"x>y": PA.questions(Y, inv, f"{pid}|x>y", params["polarity_cut"]),
                                "y>x": PA.questions(X, al["phi"], f"{pid}|y>x", params["polarity_cut"])}})
        n["pairs"] += 1
    return out, {s.id: s for s in sides.values() if s is not None}, dict(n)


def direction_label(pr: dict, dr: str) -> str:
    """The human label of one direction: entails | neutral | contradicts (SICK and the check set), or MRPC's pair word."""
    if pr["dataset"] == CHECK["dataset"]:
        lab = pr["labels"].get("ab" if dr == "x>y" else "ba") or ""
        return "entails" if "entails" in lab else "contradicts" if "contradicts" in lab else "neutral"
    return PA.label_of(pr, dr)


def left(pr: dict, dr: str, first: dict) -> list[dict]:
    """The questions of a direction that a mined rule may still answer: those that a direction which FAILS misses
    (``first``: the verdicts without a mined rule). One that holds misses nothing, and one that contradicts stays so,
    whatever more is derived."""
    v = first[pr["pair"]]["directions"][dr]
    missing = set(v["missing"]) if v["verdict"] == "fails" else set()
    return [q for q in pr["queries"][dr] if q["id"] in missing]


def denied(pr: dict, dr: str) -> bool:
    """Does the label speak of this direction and deny it (a direction that must not come to hold)?"""
    return pr["dataset"] != "mrpc" and direction_label(pr, dr) != "entails"


# --------------------------------------------------------------------------------------------- step 1: propose

def clash(d: dict, described: dict, texts: dict) -> dict:
    """THE FIFTH TEST, read off the parses and not off the labels: does the rule ever give one relation two different
    participants? Where the mining share describes an individual of the direction's class with every relation its premise
    names, the relation it concludes must not already hold another participant than the one it would give — the parses
    tell those two apart, so the mapping would confuse them ("jumped into the pool in the garden": the pool it goes
    to is not the garden it is in). A second event is new and can clash with nothing. ``d["a"]`` None: every class."""
    out = {"sources": 0, "clashes": []}
    if d["second"]:
        return out
    for sid, ds in described.items():
        for e, x in sorted(ds.items()):
            if d["a"] not in (None, x["class"]):
                continue
            by: dict = collections.defaultdict(set)
            for r, t in x["slots"]:
                by[r].add(t)
            if not all(by.get(r) for r, _s in d["map"]):
                continue
            out["sources"] += 1
            for r, s in d["map"]:
                other = sorted(by.get(s, set()) - by[r]) if r != s else []
                if other:
                    out["clashes"].append({"sentence": sid, "anchor": e, "relation": s, "gives": sorted(by[r]), "holds": other,
                                           "text": texts.get(sid, "")})
    return out


def over_every_class(units: list[dict], described: dict, texts: dict, cat: Catalog) -> list[dict]:
    """A measurement and no admission: each change of relations that a yes pair shows within one class, read over every class
    of the mining share — ``{"map", "classes" (with a yes pair), "forward" / "back": {"sources", "n" (descriptions in which
    the parses tell the two relations apart), "example"}, "stated_together"}``. ``stated_together``: the event templates that
    state both relations of a pair of own roles of one event, ``None`` where one of the two is no such role; none at all
    means that the two names never stand side by side, whatever the event."""
    out: dict = {}
    for u in units:
        if u["a"] == u["b"] and any(o["label"] == "yes" for o in u["occurrences"]):
            key = json.dumps(u["map"])
            if key not in out:
                found = {w: clash({**directed(u, w), "a": None}, described, texts) for w in DIRS}
                own = all(r in cat.own and s in cat.own for r, s in u["map"])
                out[key] = {"map": u["map"], "classes": [],
                            **{w: {"sources": c["sources"], "n": len(c["clashes"]), "example": c["clashes"][0] if c["clashes"] else None} for w, c in found.items()},
                            "stated_together": sorted({n for n, roles in cat.frames.items() for p in u["map"] if set(p) <= set(roles)}) if own else None}
            out[key]["classes"].append(u["a"])
    return list(out.values())


def test_jobs(u: dict, number: int, prefix: str, graphs: dict, described: dict) -> list[dict]:
    """The contrast tests of a unit as engine jobs: both directions, on every sentence each was proposed from, a job for
    each scene with that direction's rules alone — ``<prefix>|<number>|<direction>|<occurrence>|<scene>``."""
    out = []
    for w in DIRS:
        d = directed(u, w)
        for i, o in enumerate(u["occurrences"]):
            m = o[w]
            t = contrast(d, m, scene(graphs[m["sentence"]], described[m["sentence"]][m["anchor"]], m["anchor"]))
            for where in ("plain", "denied"):
                jid = f"{prefix}|{number}|{w}|{i}|{where}"
                qs = [{"id": f"{jid}|{n}", "q": q["q"], "test": q["test"], "want": q["want"]}
                      for n, q in enumerate(q for q in t["questions"] if q["in"] == where)]
                if qs:
                    out.append({"id": jid, "statements": t[where], "extra": loaded(d, t[where]), "queries": qs})
    return out


def check_units(S: Source, params: dict) -> tuple[list[dict], dict, dict]:
    """The changes of relations in the check set itself, as units — never candidates: whether the tests refute the role
    swaps among them, which the experts call neutral or a contradiction, is a check of the tests. ``(units, graphs,
    descriptions)``; each occurrence with the experts' ``labels`` of its two directions, each unit with its ``clash``
    against the mining parses."""
    check, sides, _n = check_set(params, S.catalog)
    graphs = {s: x.graph for s, x in sides.items()}
    described = {s: descriptions(g, S.cat) for s, g in graphs.items()}
    units, _unpaired = units_of(check, graphs, described, S.cat)
    by = {pr["pair"]: pr for pr in check}
    mining = {i: S.described[i] for i, g in S.graphs.items() if g.get("role") == "mine"}
    for k, u in enumerate(units, 1):
        u["id"] = f"check-{k:04d}"
        u["clash"] = {w: clash(directed(u, w), mining, {}) for w in DIRS}
        for o in u["occurrences"]:
            pr = by[o["pair"]]
            first = "x>y" if o["forward"]["sentence"] == pr["x"] else "y>x"          # forward: from that side's space to the other's content
            o["labels"] = [direction_label(pr, first), direction_label(pr, "y>x" if first == "x>y" else "x>y")]
            o["texts"] = pr["texts"]
    return units, graphs, described


def step_propose(run: str, params: dict) -> dict:
    t0 = time.time()
    S = Source(run, params)
    units, unpaired = units_of(S.share("mine"), S.graphs, S.described, S.cat)
    mining = {i: S.described[i] for i, g in S.graphs.items() if g.get("role") == "mine"}
    texts = {i: g.get("text", "") for i, g in S.graphs.items()}
    slots = profile((S.graphs[i], d) for i, d in mining.items())
    like = Similarity(slots)
    jobs = []
    for k, u in enumerate(units):
        u["id"] = f"role-filler-U{k + 1:06d}"
        for o in u["occurrences"]:
            o["label"] = label_word(S.pairs[o["pair"]], params["loose_yes"])
        # tested: a unit that some pair labelled yes proposes; the others are noted, with the labels that deny them
        u["tested"] = any(o["label"] != "no" for o in u["occurrences"])
        u["clash"] = {w: clash(directed(u, w), mining, texts) for w in DIRS}
        u["similarity"] = {f"{u['a']}.{r} / {u['b']}.{s}": like.of((u["a"], r), (u["b"], s))
                           for r, s in u["map"] if (u["a"], r) != (u["b"], s)}
        if not u["tested"]:
            continue
        jobs += test_jobs(u, k + 1, "t", S.graphs, S.described)
    check, sides, counts = check_set(params, S.catalog)
    asked: dict = collections.defaultdict(list)
    for pr in check:
        for dr in PA.DIRS:
            asked[pr["x"] if dr == "x>y" else pr["y"]] += [{"id": q["id"], "q": q["q"]} for q in pr["queries"][dr]]
    jobs += [{"id": f"g|{s}", "statements": sides[s].statements, "queries": qs} for s, qs in sorted(asked.items())]
    PA._write_jsonl(_file(run, "slots.jsonl"),
                    ({"class": c, "relation": r, "event": p["event"], "families": len(p["families"]), "sentences": len(p["sentences"]),
                      "fillers": {f: len(v) for f, v in sorted(p["fillers"].items(), key=lambda kv: (-len(kv[1]), kv[0]))},
                      "siblings": {f: len(v) for f, v in sorted(p["siblings"].items(), key=lambda kv: (-len(kv[1]), kv[0]))}}
                     for (c, r), p in sorted(slots.items())))
    PA._write_jsonl(_file(run, "proposed.jsonl"), units)
    PA._write_jsonl(_file(run, "check.pairs.jsonl"), check)
    PA._write_jsonl(_file(run, "check.sentences.jsonl"), ({"id": s, "text": x.text, "statements": x.statements, "unmapped": x.graph.get("unmapped") or []}
                                                     for s, x in sorted(sides.items())))
    PA._write_jsonl(_file(run, "round1.jobs.jsonl"), jobs)
    _write_json(_file(run, "background.json"), {"target": S.background["target"], "statements": S.background["statements"]})
    info = {"pairs": len(S.share("mine")), "sentences": len(mining), "slots": len(slots), "units": len(units),
            "one_class": sum(1 for u in units if u["a"] == u["b"]), "second_event": sum(1 for u in units if u["second"]),
            "occurrences": sum(len(u["occurrences"]) for u in units), "unpaired_relations": unpaired, "tested": sum(1 for u in units if u["tested"]),
            "clashing_units": sum(1 for u in units if any(u["clash"][w]["clashes"] for w in DIRS)),
            "clashing_tested": sum(1 for u in units if u["tested"] and any(u["clash"][w]["clashes"] for w in DIRS)),
            "test_jobs": sum(1 for j in jobs if j["id"].startswith("t|")),
            "test_questions": sum(len(j["queries"]) for j in jobs if j["id"].startswith("t|")),
            "check": {**counts, "jobs": sum(1 for j in jobs if j["id"].startswith("g|"))},
            "most_alike": like.most_alike(slots), "over_every_class": over_every_class(units, mining, texts, S.cat),
            "seconds": round(time.time() - t0, 1), "params": params}
    _write_json(_file(run, "propose.json"), info)
    return info


# ----------------------------------------------------------------------------------- what a set of rules can reach

_CONNECTIVES = {"And", "Or", "Not", "Implication", "Equivalence", "BiImplication"}
_TOKENS = re.compile(r"[^\s()]+")


def tokens_of(texts) -> set:
    return {t for x in texts for t in _TOKENS.findall(x)}


def _sides(rule: str) -> list[tuple]:
    """``(premise, conclusion)`` of a rule, both ways where it is written both ways; ``[]`` for a fact."""
    t = ANS.parse(rule)[2]
    if not (isinstance(t, list) and len(t) == 3 and t[0] in ("Implication", "Equivalence", "BiImplication")):
        return []
    return [(t[1], t[2])] + ([(t[2], t[1])] if t[0] != "Implication" else [])


def _atoms(t) -> list:
    """The atoms under the connectives of a term; a variable that stands for a whole statement is one; what a premise
    computes is none (it finds nothing in a space)."""
    if isinstance(t, list) and t and t[0] in _CONNECTIVES:
        return [a for x in t[1:] for a in _atoms(x)]
    return [] if isinstance(t, list) and t[0] == "Compute" or isinstance(t, str) and not t.startswith("$") else [t]


def _shape(t, env: dict | None = None, depth: int = 5):
    """A term with ``$`` — it may be anything — for every variable that ``env`` does not fill, for an individual that a
    rule makes (``(sk_kin $w $x $y)``: the next step would make one of that one, and so on without end) and for
    whatever is nested deeper than ``depth``."""
    if isinstance(t, str):
        return (env or {}).get(t, "$") if t.startswith("$") else t
    if not depth or not t or isinstance(t[0], str) and t[0].startswith("sk_"):
        return "$"
    return tuple(_shape(x, env, depth - 1) for x in t)


def _meets(t, shape, env: dict) -> bool:
    """May this term of a rule or a question be the one the shape stands for? Its variables are filled into ``env``."""
    if isinstance(t, str) and t.startswith("$"):
        if env.get(t, "$") == "$":
            env[t] = shape
        return True
    if shape == "$" or isinstance(t, str) or isinstance(shape, str):
        return shape == "$" or t == shape
    return len(t) == len(shape) and all(_meets(x, y, env) for x, y in zip(t, shape))


class Reach:
    """Whether mined rules can change an answer at all, so that only those questions are asked again. A new answer has a
    proof with a mined rule in it: so something in the question is what that rule concludes, or what follows from it by
    the other rules, the background's and the sentence's own. What can follow is worked out here with every variable
    that the last step does not fill left open, and without truth values: this errs on the side of asking."""

    def __init__(self, background: list[str], rules: list[str]):
        self.steps = self._steps(background)
        self.mined = self._steps(rules)
        self.facts = [_shape(a) for r in background if not _sides(r) for a in _atoms(ANS.parse(r)[2])]
        self.known = tokens_of(r for r in background if not _sides(r))
        self._seen: dict = {}

    @staticmethod
    def _steps(rules) -> list[tuple]:
        return [(_atoms(p), _atoms(c)) for r in rules for p, c in _sides(r)]

    @staticmethod
    def _words(t) -> set:
        """The words of a term: what stands as an argument and is no variable."""
        if not isinstance(t, list):
            return set()
        return {x for x in t[1:] if isinstance(x, str) and not x.startswith(("$", "sk_"))}.union(*(Reach._words(x) for x in t[1:]))

    def words(self, tokens: set) -> set:
        """The tokens of a space with the words that the rules make of them."""
        out, sides = set(tokens), [tuple(set().union(*(self._words(a) for a in x)) for x in step) for step in self.mined]
        while True:
            more = {w for needs, gives in sides if needs <= out | self.known for w in gives} - out
            if not more:
                return out
            out |= more

    @staticmethod
    def _close(start: list, steps: list, there: dict | None) -> dict:
        """``{relation: shapes}``: what follows from ``start`` by the steps, with it. A step is taken from each shape that one of
        its premises may be, if each of the others has one ``there`` — by default among these themselves, where the last
        one to come finds the rest."""
        out: dict = collections.defaultdict(set)
        found = out if there is None else there
        by = collections.defaultdict(list)
        for premises, conclusions in steps:
            for k, a in enumerate(premises):
                by["$" if isinstance(a, str) else a[0]].append((a, premises[:k] + premises[k + 1:], conclusions))
        todo = list(start)
        while todo:
            n = todo.pop()
            head = n if isinstance(n, str) else n[0]
            if n in out[head]:
                continue
            out[head].add(n)
            for a, others, conclusions in (x for k in (by if head == "$" else (head, "$")) for x in by.get(k, ())):
                env: dict = {}
                if _meets(a, n, env) and all(Reach._has(found, b) for b in others):
                    todo += [_shape(c, env) for c in conclusions]
        return out

    @staticmethod
    def _has(shapes: dict, atom) -> bool:
        """Some shape may be this atom."""
        if shapes.get("$") or isinstance(atom, str):
            return bool(shapes)
        return any(_meets(atom, n, {}) for n in shapes.get(atom[0], ()))

    def follows(self, statements: list[str]) -> dict:
        """What a mined rule may add to a space, ``{relation: shapes}``."""
        key = tuple(statements)
        if key not in self._seen:
            tokens = self.words(tokens_of(statements)) | self.known
            mined = [(p, c) for p, c in self.mined if all(self._words(a) <= tokens for a in p)]
            got: dict = {}
            if mined:
                own = self._steps(statements)
                facts = self.facts + [_shape(a) for st in statements if not _sides(st) for a in _atoms(ANS.parse(st)[2])]
                there = self._close(facts, self.steps + own + mined, None)
                start = []
                for premises, conclusions in mined:
                    if all(self._has(there, a) for a in premises):
                        start += [_shape(c) for c in conclusions]
                got = self._close(start, self.steps + own + mined, there)
            self._seen[key] = got
        return self._seen[key]

    def touches(self, statements: list[str], questions: list[str]) -> bool:
        """May a rule change the answer to one of the questions, asked of these statements?"""
        got = self.follows(statements)
        return bool(got) and any(self._has(got, a) for q in questions for a in _atoms(ANS.parse(q)[2]))


def rules_for(ds: list[dict], words: set, statements: list[str], questions: list[str]) -> list[str]:
    """The rules of these directions that a job loads: those whose class the space names, or a rule can make there
    (``Reach.words``), and of a second event only the direction that concludes a class the questions name (both ways
    at once, each event makes another one, and the engine follows them until its steps are used up)."""
    asked = tokens_of(questions)
    return list(dict.fromkeys(r for d in ds if d["a"] in words and (not d["second"] or d["b"] in asked) for r in loaded(d, statements)))


def rules_of(d: dict) -> list[str]:
    """Every rule of a direction, whatever a space states."""
    return d["rules"] + list(d["carry"].values())


# ------------------------------------------------------------------------------- step 2: the tests read; support

def _round_answers(run: str, rnd: int, params: dict) -> dict:
    """A round's answers by question, read only if every job has the result computed from the job as it stands now."""
    jobs, res = _file(run, f"round{rnd}.jobs.jsonl"), _file(run, f"round{rnd}.results.jsonl")
    if not os.path.exists(jobs):
        raise RuntimeError(f"round {rnd} has no jobs yet: run the step before it")
    ids, _fp, valid, _stale = CH.settle(jobs, res, _file(run, "background.json"), params["steps"], dry=True)
    if len(valid) < len(ids):
        raise RuntimeError(f"round {rnd} has a current result for {len(valid)} of {len(ids)} jobs: run --step engine{rnd} first")
    return PA._results(res)


def read_test(q: dict, answers: dict, params: dict) -> tuple[str, list | None]:
    """``pass`` | ``fail`` | ``undecided`` for one test question. A question that the engine did not answer (an error, a
    stall, a job without a result) is undecided: never a pass, although a pass is often that nothing is derived. What
    must not follow counts against a correspondence where a rule of one is in the proof: the background may derive it on
    its own (a subset is a part, whatever is mined)."""
    if is_unanswered(q["id"], answers):
        return "undecided", None
    pol, best = PA.polarity(answers[q["id"]], params["min_confidence"], params["polarity_cut"])
    holds = pol in ("+", "±")
    if q["want"] != "+":
        holds = holds and any(n.startswith("p52_") for n in rules_used(answers, [q["id"]]))
    return ("pass" if holds == (q["want"] == "+") else "fail"), best


def is_unanswered(qid: str, answers: dict) -> bool:
    """The engine gave no answer to a question: an error, a stall, or a job without a result (``[]`` is an answer)."""
    lines = answers.get(qid)
    return lines is None or any(str(x).startswith("ERROR") for x in lines)


def unanswered(jobs: list[dict], answers: dict) -> int:
    return sum(is_unanswered(q["id"], answers) for j in jobs for q in j["queries"])


def test_results(units: list[dict], jobs: list[dict], answers: dict, params: dict, prefix: str = "t") -> dict:
    """``{(unit id, way): {"by": {test: {pass | fail | undecided: n}}, "problems": [{"test", "outcome", "want", "q", "sentence",
    "best", "proof"}], "ok": every question passed}}`` from the jobs of the contrast tests."""
    ids = {str(k): u for k, u in enumerate(units, 1)}
    out: dict = {}
    for j in jobs:
        if not j["id"].startswith(prefix + "|"):
            continue
        _p, k, way, i, _where = j["id"].split("|")
        u = ids[k]
        r = out.setdefault((u["id"], way), {"by": {t: collections.Counter() for t in TESTS}, "problems": [], "ok": True})
        for q in j["queries"]:
            outcome, best = read_test(q, answers, params)
            r["by"].setdefault(q["test"], collections.Counter())[outcome] += 1
            if outcome != "pass":
                r["ok"] = False
                r["problems"].append({"test": q["test"], "outcome": outcome, "want": q["want"], "q": q["q"], "best": best,
                                      "sentence": u["occurrences"][int(i)][way]["sentence"], "proof": (answers.get(q["id"]) or [])[:2]})
    return out


def support(u: dict, units: list[dict], params: dict, loose: bool = False) -> dict:
    """The families of yes pairs behind a unit: ``{"own", "change" (one class: of the same change of relations over every
    class), "classes" (those classes), "enough"}``. ``loose``: the side view, where a loose yes counts too."""
    want = ("yes", "loose") if loose else ("yes",)

    def families(x):
        return {o["family"] for o in x["occurrences"] if o["label"] in want}
    own = sorted(families(u))
    if u["a"] != u["b"]:
        return {"own": own, "change": None, "classes": None, "enough": len(own) >= params["min_two_class_families"]}
    same = [x for x in units if x["a"] == x["b"] and x["map"] == u["map"]]
    change = sorted(set().union(*(families(x) for x in same)))
    return {"own": own, "change": change, "classes": sorted(x["a"] for x in same if families(x)),
            "enough": len(own) >= params["min_own_families"] and len(change) >= params["min_change_families"]}


def asked_for(pr: dict, dr: str, behind: set) -> str | None:
    """What round 2 asks a direction of a mining pair for: ``support`` — a yes pair the unit was proposed from: does it
    make it equivalent? —, ``boundary`` — the labels deny it, or it is one half of an MRPC no: does it come to hold? —
    or nothing."""
    if pr["pair"] in behind:
        return "support"
    return "boundary" if denied(pr, dr) or (pr["dataset"] == "mrpc" and not PA.yes_no(pr)) else None


def step_support(run: str, params: dict) -> dict:
    """The contrast tests read, and round 2 written: each unit that passes and has support asked ALONE — of its own yes
    pairs (does it make them equivalent) and of every mining direction that the labels deny and its rules can reach."""
    t0 = time.time()
    S = Source(run, params)
    units = PA._jsonl(_file(run, "proposed.jsonl"))
    answers = _round_answers(run, 1, params)
    tests = test_results(units, PA._jsonl(_file(run, "round1.jobs.jsonl")), answers, params)
    _write_json(_file(run, "support.json"), {"of": stamp(run, params), "tests": {
        f"{uid} {w}": {**r, "by": {t: dict(c) for t, c in r["by"].items()}} for (uid, w), r in tests.items()}})
    mining = S.share("mine")
    jobs, checked, tally = [], [], collections.Counter()
    for k, u in enumerate(units, 1):
        if not u["tested"] or not support(u, units, params, loose=True)["enough"]:
            continue
        ds = [directed(u, w) for w in DIRS]
        if not any(tests[(u["id"], d["way"])]["ok"] and not u["clash"][d["way"]]["clashes"] for d in ds):
            continue
        checked.append(u["id"])
        reach = Reach(S.background["statements"], [r for d in ds for r in rules_of(d)])
        behind = {o["pair"] for o in u["occurrences"] if o["label"] != "no"}
        for pr in mining:
            for dr in PA.DIRS:
                qs, kind = left(pr, dr, S.first), asked_for(pr, dr, behind)
                if not qs or kind is None:
                    continue
                st = S.sentences[pr["x"] if dr == "x>y" else pr["y"]]["statements"]
                if not reach.touches(st, [q["q"] for q in qs]):
                    tally[f"{kind}: out of reach"] += 1
                    continue
                tally[kind] += 1
                jobs.append({"id": f"s|{k}|{pr['pair']}|{dr}", "kind": kind, "statements": st,
                             "extra": rules_for(ds, tokens_of(st), st, [q["q"] for q in qs]),
                             "queries": [{"id": f"s{k}:{q['id']}", "q": q["q"]} for q in qs]})
    PA._write_jsonl(_file(run, "round2.jobs.jsonl"), jobs)
    outcomes = collections.Counter(o for r in tests.values() for c in r["by"].values() for o, n in c.items() for _ in range(n))
    return {"tested_directions": len(tests), "passing": sum(1 for r in tests.values() if r["ok"]), "questions": dict(outcomes),
            "units_checked": len(checked), "jobs": len(jobs), "directions": dict(tally), "seconds": round(time.time() - t0, 1)}


# -------------------------------------------------------------------------------------------------- step 3: admit

def rules_used(answers: dict, qids) -> set:
    """The names of the mined rules in the proofs of these questions."""
    return {CH.rule_name(n) for q in qids for line in answers.get(q) or [] for n in ANS._TOKEN.findall(line) if n.startswith(("p52_", "p54_"))}


def boundary(units: list[dict], jobs: list[dict], answers: dict, pairs: dict, first: dict, params: dict) -> dict:
    """Round 2 read, per unit: ``{"asked": directions, "unanswered": directions the labels deny with a question that has
    no answer (so nobody knows whether they come to hold), "holds": directions, "applies": directions of the pairs
    behind it in which it answers a question they miss, "support": the yes pairs it makes equivalent alone,
    "violations": what it makes hold that the labels deny}``. A violation of SICK is a direction; of MRPC, whose labels
    have no direction, a no pair whose two directions hold. ``by``: the rules of the proof (of both directions' proofs
    where it is the pair), so that the direction of the unit that took part answers for it."""
    out: dict = {}
    for j in jobs:
        _p, k, pid, dr = j["id"].split("|", 3)
        u = units[int(k) - 1]
        pr = pairs[pid]
        sign = {q["id"]: q["sign"] for q in pr["queries"][dr]}
        qs = [{"id": q["id"], "kind": "fact", "sign": sign[q["id"].split(":", 1)[1]]} for q in j["queries"]]
        judged = PA.judge(qs, answers, params)
        b = out.setdefault(u["id"], {"asked": 0, "unanswered": 0, "holds": {}, "applies": 0, "support": [], "violations": []})
        b["asked"] += 1
        b["unanswered"] += j["kind"] == "boundary" and any(is_unanswered(q["id"], answers) for q in qs)
        b["applies"] += j["kind"] == "support" and bool(judged["held"])
        if judged["verdict"] == "holds":
            b["holds"][f"{pid}|{dr}"] = sorted(rules_used(answers, [q["id"] for q in qs]))
    for uid, b in out.items():
        seen = set()
        for key, used in sorted(b["holds"].items()):
            pid, dr = key.rsplit("|", 1)
            pr = pairs[pid]
            entry = {"pair": pid, "dir": dr, "family": pr["family"], "dataset": pr["dataset"], "label": direction_label(pr, dr), "by": used}
            if denied(pr, dr):
                b["violations"].append(entry)
                continue
            if pid in seen:
                continue
            both = all(first[pid]["directions"][d]["verdict"] == "holds" or f"{pid}|{d}" in b["holds"] for d in PA.DIRS)
            if not both:
                continue
            seen.add(pid)
            entry = {**entry, "dir": "both", "by": sorted(set(used).union(*(b["holds"].get(f"{pid}|{d}", []) for d in PA.DIRS)))}
            if PA.yes_no(pr):
                b["support"].append(entry)
            elif pr["dataset"] == "mrpc":
                b["violations"].append(entry)
        b["holds"] = len(b["holds"])
    return out


def blamed(d: dict, violations: list[dict]) -> list[dict]:
    """The violations that one direction's rules took part in (a proof that names no rule of the unit blames both)."""
    own = {r.split(" ", 2)[1] for r in rules_of(d)}
    return [v for v in violations if not any(n.startswith("p52_") for n in v["by"]) or own & set(v["by"])]


def status_of(u: dict, sup: dict, fails: dict, undecided: dict) -> tuple[str, list[str]]:
    """``(status, the directions admitted)``. ``fails`` / ``undecided``: a direction → the reasons it fails / was not
    decided. No yes pair: a NOTE. Both directions refuted: REJECTED. Enough support: ADMITTED in both directions, or
    SPLIT — the one direction that holds up, a rule of its own (nothing is weakened to save the other). Else a
    CANDIDATE: nothing speaks against it, too little for it."""
    if not sup["own"]:
        return "note", []
    good = [w for w in DIRS if not fails[w] and not undecided[w]]
    if all(fails[w] for w in DIRS):
        return "rejected", []
    if sup["enough"] and good:
        return ("admitted", good) if len(good) == 2 else ("split", good)
    return "candidate", []


def chains(accepted: list[dict]) -> list[dict]:
    """Two accepted directions of DIFFERENT units that meet: A → B of one, B → C of the other, for one class, so that A → C
    would follow and neither says it. A pairwise likeness must not become an equivalence class by the way: such a pair
    is reported, and ``step_admit`` holds back the unit with less support."""
    steps = [((d["a"], r), (d["b"], s), d) for d in accepted for r, s in d["map"] if d["a"] != d["b"] or r != s]
    said = {(x, y) for x, y, _d in steps}
    out = []
    for x, y, d in steps:
        for y2, z, d2 in steps:
            if y == y2 and x != z and d["unit"] != d2["unit"] and (x, z) not in said and x[1] != z[1]:
                out.append({"from": ".".join(x), "by_way_of": ".".join(y), "to": ".".join(z), "units": [d["unit"], d2["unit"]]})
    return out


def general_units(records: list[dict], admitted: list[str]) -> list[dict]:
    """§5.4's admitted rewrites that name no word at all: one relation rewritten as another whatever the two things are
    (``(Patient $v1 $v2) → (Theme $v1 $v2)``). They say of every class what a role correspondence says of one, so the
    evaluation puts this step's rules IN THEIR PLACE."""
    out = []
    for c in records:
        rules = [r for m in (c["pattern"].get("members") or []) for r in m["rules"]]
        if c["id"] in admitted and rules and not any(Reach._words(t) for r in rules for p, q in _sides(r) for t in (p, q)):
            out.append({"id": c["id"], "atoms": c["pattern"]["atoms"], "rules": rules})
    return out


def closure_of(atoms: list, e: str, accepted: list[dict]) -> set:
    """What the accepted directions conclude of one individual of a scene, worked out on our side: ``{(relation,
    participant)}``, the stated ones with them (of its second events, nothing: they are other individuals)."""
    said = {(x[0], ANS.render(x[2])) for x in atoms if len(x) == 3 and x[1] == e}
    while True:
        new = set()
        for d in accepted:
            heads = [h for h in (("Member",) if d["event"] else CLASS_HEADS) if (h, d["a"]) in said]
            by = {r: {t for r2, t in said if r2 == r} for r, _s in d["map"]}
            if heads and not d["second"] and all(by.values()):
                new |= {(s, t) for r, s in d["map"] for t in by[r]} | ({(h, d["b"]) for h in heads} if d["a"] != d["b"] else set())
        if new <= said:
            return said
        said |= new


def joint_jobs(units: list[dict], accepted: list[dict], S: Source, words: list[str]) -> list[dict]:
    """Round 3: the contrast tests of every accepted direction again, now with the rules of every accepted direction whose
    class the scene has and §5.4's rewrites of words (``words``) — as the evaluation loads them —, and beside them the
    question the single tests cannot ask ("together"): no relation that any accepted rule concludes takes a
    participant, or a class, that the mappings together do not give it."""
    number = {u["id"]: k for k, u in enumerate(units, 1)}
    by_name = {u["name"]: u for u in units}
    reach = Reach([], [r for d in accepted for r in rules_of(d)] + words)
    jobs = []
    for d in accepted:
        u = by_name[d["unit"]]
        for i, o in enumerate(u["occurrences"]):
            m = o[d["way"]]
            atoms = scene(S.graphs[m["sentence"]], S.described[m["sentence"]][m["anchor"]], m["anchor"])
            t = contrast(d, m, atoms)
            for where in ("plain", "denied"):
                st = t[where]
                space = tokens_of(st)
                qs = [q for q in t["questions"] if q["in"] == where]
                if where == "plain":
                    e, inside = m["anchor"], [ANS.parse(x)[2] for x in st]
                    expected = closure_of(inside, e, accepted)
                    people = sorted({ANS.render(x[2]) for x in inside if x[1] == e and len(x) == 3 and x[0] not in CLASS_HEADS + ("Manner",)})
                    one = [d2 for d2 in accepted if not d2["second"]]
                    wrong = [(s, x) for s in sorted({s for d2 in one for r, s in d2["map"] if r != s}) for x in people]
                    wrong += [(h, b) for b in sorted({d2["b"] for d2 in one if d2["a"] != d2["b"]}) for h in CLASS_HEADS]
                    qs += [{"test": "together", "want": "none", "q": f"(: $prf ({s} {e} {x}) $tv)"} for s, x in wrong if (s, x) not in expected]
                jid = f"j|{number[u['id']]}|{d['way']}|{i}|{where}"
                jobs.append({"id": jid, "statements": st, "extra": rules_for(accepted, reach.words(space), st, [q["q"] for q in qs]) + words,
                             "queries": [{"id": f"{jid}|{n}", "q": q["q"], "test": q["test"], "want": q["want"]} for n, q in enumerate(qs)]})
    return jobs


def decide(units: list[dict], tests: dict, found: dict, params: dict, loose: bool = False) -> dict:
    """``{unit id: {"status", "ways", "fails", "undecided", "support"}}`` from the tests (``test_results``), the clashes and the
    labels (``boundary``)."""
    out = {}
    for u in units:
        b = found.get(u["id"]) or {"violations": [], "unanswered": 0}
        fails, undecided = {}, {}
        for w in DIRS:
            r = tests.get((u["id"], w))
            fails[w] = sorted({f"test {p['test']}" for p in r["problems"] if p["outcome"] == "fail"}) if r else []
            undecided[w] = sorted({f"test {p['test']}" for p in r["problems"] if p["outcome"] == "undecided"}) if r else []
            if u["clash"][w]["clashes"]:
                fails[w].append("clash")
            if blamed(directed(u, w), b["violations"]):
                fails[w].append("labels")
            if b["unanswered"]:
                undecided[w].append("labels")
        sup = support(u, units, params, loose)
        status, ways = status_of(u, sup, fails, undecided)
        out[u["id"]] = {"status": status, "ways": ways, "fails": fails, "undecided": undecided, "support": sup,
                        "tests": {w: {t: dict(c) for t, c in tests[(u["id"], w)]["by"].items()} for w in DIRS if (u["id"], w) in tests}}
    return out


def hold_back_chains(main: dict, by_id: dict) -> list[dict]:
    """The units held back because a direction admitted of theirs meets one of another unit (``chains``): the one with
    fewer families first, until no two meet. ``main`` (``decide``) is changed."""
    by_name, held = {u["name"]: uid for uid, u in by_id.items()}, []
    while True:
        met = chains([directed(by_id[uid], w) for uid in sorted(main) for w in main[uid]["ways"]])
        if not met:
            return held
        weakest = min({by_name[n] for c in met for n in c["units"]},
                      key=lambda uid: (len(main[uid]["support"]["change"] or main[uid]["support"]["own"]), len(main[uid]["support"]["own"]), uid))
        held.append({"unit": weakest, "chains": [c for c in met if by_id[weakest]["name"] in c["units"]]})
        main[weakest].update({"status": "candidate", "ways": [], "held_back": held[-1]["chains"]})


def fail_together(together: dict, decided: dict, owner: dict) -> dict:
    """``{unit id: the questions}``: what the joint round holds back. A question that came out otherwise than wanted is put
    down to one unit: of the OTHER units whose rules are in its proof the one with the fewest families of its own, and
    the tested unit itself where the proof names no other. ``owner``: a rule's name → its unit."""
    out: dict = {}
    for (uid, _way), r in sorted(together.items()):
        for p in r["problems"]:
            names = {CH.rule_name(n) for line in p["proof"] for n in ANS._TOKEN.findall(str(line))}
            others = {owner[n] for n in names if n in owner} - {uid}
            worst = min(others or {uid}, key=lambda x: (len(decided[x]["support"]["own"]), x))
            out.setdefault(worst, []).append({"with": uid, "problem": p})
    return out


def step_admit(run: str, params: dict) -> dict:
    """The units decided; those accepted kept apart where they chain; round 3, all of them together, written."""
    S = Source(run, params)
    output_of(run, params, "support")
    units = PA._jsonl(_file(run, "proposed.jsonl"))
    by_id = {u["id"]: u for u in units}
    tests = test_results(units, PA._jsonl(_file(run, "round1.jobs.jsonl")), _round_answers(run, 1, params), params)
    found = boundary(units, PA._jsonl(_file(run, "round2.jobs.jsonl")), _round_answers(run, 2, params), S.pairs, S.first, params)
    main, side = decide(units, tests, found, params), decide(units, tests, found, params, loose=True)
    held = hold_back_chains(main, by_id)
    accepted = [directed(by_id[uid], w) for uid in sorted(main) for w in main[uid]["ways"]]
    paraphrase = PA._out(run)
    record = PA._json(os.path.join(paraphrase, "admitted.json"))
    general = general_units(PA._jsonl(os.path.join(paraphrase, "candidates.jsonl")), record["admitted"])
    words = [r for r in record["rules"] if r not in {x for g in general for x in g["rules"]}]
    _write_json(_file(run, "admit.json"), {"of": stamp(run, params), "units": main, "loose_yes_counted": side, "boundary": found,
                                           "held_back": held, "general": general, "words": words})
    jobs = joint_jobs(units, accepted, S, words)
    theirs, graphs, described = check_units(S, params)
    PA._write_jsonl(_file(run, "check.units.jsonl"), theirs)
    for k, u in enumerate(theirs, 1):
        jobs += test_jobs(u, k, "k", graphs, described)
    PA._write_jsonl(_file(run, "round3.jobs.jsonl"), jobs)
    return {"status": dict(collections.Counter(d["status"] for d in main.values())), "accepted": [f"{by_id[uid]['name']} ({', '.join(d['ways'])})"
            for uid, d in sorted(main.items()) if d["ways"]], "held_back": len(held),
            "loose_yes_counted": dict(collections.Counter(d["status"] for d in side.values())),
            "general_of_5.4": [g["id"] for g in general], "jobs": len(jobs), "questions": sum(len(j["queries"]) for j in jobs),
            "check_units": len(theirs)}


# ------------------------------------------------------------------------------------- step 4: the final set asked

#: The letter of round 4's questions: the share they are of, the view they are asked under.
LETTER = {("evaluate", "in_place"): "e", ("evaluate", "general"): "f", ("check", "in_place"): "c", ("check", "general"): "p"}


def step_settle(run: str, params: dict) -> dict:
    """Round 3 read: what fails together is held back (fewer rules derive no more, so the rest stands as tested). Round 4
    written: the evaluation share and the check set, each asked twice with the same steps a question — with what §5.4
    admitted, and with these rules in place of its general rewrites —, where the rules can change an answer (``Reach``)."""
    S = Source(run, params)
    adm = output_of(run, params, "admit")
    units = PA._jsonl(_file(run, "proposed.jsonl"))
    by_id, decided = {u["id"]: u for u in units}, adm["units"]
    together = test_results(units, PA._jsonl(_file(run, "round3.jobs.jsonl")), _round_answers(run, 3, params), params, prefix="j")
    drop = fail_together(together, decided, {r.split(" ", 2)[1]: uid for uid, d in decided.items() for w in d["ways"]
                                             for r in rules_of(directed(by_id[uid], w))})
    for uid, why in drop.items():
        decided[uid].update({"status": "candidate", "ways": [], "together": [{**x, "with": by_id[x["with"]]["name"]} for x in why[:10]]})
    final = [directed(by_id[uid], w) for uid, d in sorted(decided.items()) for w in d["ways"]]
    _write_json(_file(run, "settle.json"), {
        "of": stamp(run, params), "units": decided, "rules": [r for d in final for r in rules_of(d)],
        "together": {f"{uid} {w}": {**r, "by": {t: dict(c) for t, c in r["by"].items()}} for (uid, w), r in together.items()}})
    check = PA._jsonl(_file(run, "check.pairs.jsonl"))
    asked = check_verdicts(check, _round_answers(run, 1, params), params)
    _write_json(_file(run, "check.verdicts.json"), asked)
    first = {**S.first, **asked}
    spaces = {x["id"]: x["statements"] for x in list(S.sentences.values()) + PA._jsonl(_file(run, "check.sentences.jsonl"))}
    rules = {"in_place": [r for d in final for r in rules_of(d)] + adm["words"],
             "general": [r for g in adm["general"] for r in g["rules"]] + adm["words"]}
    reach = {v: Reach(S.background["statements"], rs) for v, rs in rules.items()}
    jobs: dict = collections.defaultdict(list)
    n = collections.Counter()
    for pr in S.share("evaluate") + check:
        for dr in PA.DIRS:
            premise, qs = pr["x"] if dr == "x>y" else pr["y"], left(pr, dr, first)
            for which, r in reach.items():
                if qs and r.touches(spaces[premise], [q["q"] for q in qs]):
                    k = LETTER[pr["role"], which]
                    jobs[f"{k}|{premise}"] += [{"id": f"{k}:{q['id']}", "q": q["q"]} for q in qs]
                    n[f"{pr['role']}, {which}"] += 1
    out = []
    for jid, qs in sorted(jobs.items()):
        st = spaces[jid.split("|", 1)[1]]
        own = jid[0] in (LETTER["evaluate", "in_place"], LETTER["check", "in_place"])
        out.append({"id": jid, "statements": st, "queries": qs, "extra": rules["general"] if not own else
                    rules_for(final, reach["in_place"].words(tokens_of(st)), st, [q["q"] for q in qs]) + adm["words"]})
    PA._write_jsonl(_file(run, "round4.jobs.jsonl"), out)
    return {"held_back_together": [by_id[u]["name"] for u in drop], "final": [f"{by_id[uid]['name']} ({', '.join(d['ways'])})"
            for uid, d in sorted(decided.items()) if d["ways"]], "directions": dict(n), "jobs": len(out),
            "questions": sum(len(j["queries"]) for j in out)}


def _paraphrase_answers(run: str) -> dict | None:
    """The answers behind §5.4's own evaluation of its admitted rewrites (its round 3), if they are current; ``None``
    where it admitted nothing, so that nothing was asked."""
    out = PA._out(run)
    if not PA._json(os.path.join(out, "admitted.json"))["rules"]:
        return None
    stored = os.path.join(RUNS, run, "paraphrase.report.json")
    return PA._round_answers(out, PA.ROUNDS["after"], PA._json(stored)["params"] if os.path.exists(stored) else PA.DEFAULT)


def _verdict(pr: dict, dr: str, first: dict, answers: dict | None, prefix: str, params: dict) -> str:
    """One direction's verdict in a view: round 1's, and where that fails, what the answers under the view's rules make
    of the questions it missed. A direction that the view did not ask again keeps its verdict (``Reach``)."""
    qs = left(pr, dr, first)
    if answers is None or not qs:
        return first[pr["pair"]]["directions"][dr]["verdict"]
    return PA.judge([{"id": prefix + q["id"], "kind": "fact", "sign": q["sign"]} for q in qs], answers, params)["verdict"]


def check_verdicts(check: list[dict], answers: dict, params: dict) -> dict:
    out = {}
    for pr in check:
        d = {dr: PA.judge(pr["queries"][dr], answers, params) for dr in PA.DIRS}
        out[pr["pair"]] = {"directions": d, "verdict": PA.pair_verdict(d, 0, pr["alignment"]["kinds"].get("exact", 0), pr.get("core_flip", False))}
    return out


# --------------------------------------------------------------------------------------------- step 5: evaluate

VIEWS = ("before", "general", "in_place")             # no mined rule · §5.4's admitted rewrites · these rules in place of its general ones


def is_yes(pr: dict) -> bool:
    if pr["dataset"] == CHECK["dataset"]:
        return all(direction_label(pr, dr) == "entails" for dr in PA.DIRS)
    return PA.yes_no(pr)


def block(prs: list[dict], verdict) -> dict:
    """One share in one view, ``verdict(pair, direction)``: its directions and pairs by label and verdict, §5.4's scores."""
    table, pv, pe = collections.Counter(), collections.Counter(), collections.Counter()
    for p in prs:
        vv = {dr: verdict(p, dr) for dr in PA.DIRS}
        for dr in PA.DIRS:
            table[(direction_label(p, dr), vv[dr])] += 1
        pverd = PA.pair_verdict({dr: {"verdict": vv[dr]} for dr in PA.DIRS}, 0, p["alignment"]["kinds"].get("exact", 0), p.get("core_flip", False))
        pv[(direction_label(p, "x>y") if p["dataset"] == "mrpc" else p["labels"].get("label"), pverd)] += 1
        pe[(is_yes(p), pverd == "equivalence")] += 1
    return {"directions": {f"{a} / {b}": n for (a, b), n in sorted(table.items(), key=str)},
            "scores": PA._scores(prs[0]["dataset"] != "mrpc" if prs else False, table, pv, pe)}


def below(prs: list[dict], first: dict, answers: dict, which: str, names: set, params: dict) -> dict:
    """Below the verdicts, where a pair that differs in three things does not show that one of them is met: of the
    questions that a share's failing directions miss, those that a view answers with one of the rules ``names`` in the
    proof — ``{label: {"questions", "directions" (that have one)}}``."""
    out: dict = {}
    for pr in prs:
        for dr in PA.DIRS:
            ids = {f"{LETTER[pr['role'], which]}:{q['id']}": q["sign"] for q in left(pr, dr, first)}
            n = sum(PA.polarity(answers.get(i) or [], params["min_confidence"], params["polarity_cut"])[0] == sign and bool(names & rules_used(answers, [i]))
                    for i, sign in ids.items())
            if n:
                d = out.setdefault(direction_label(pr, dr), {"questions": 0, "directions": 0})
                d["questions"], d["directions"] = d["questions"] + n, d["directions"] + 1
    return out


def step_evaluate(run: str, params: dict) -> dict:
    review = review_of(run)                                               # a file that is no review stops the step here, before it writes
    S = Source(run, params)
    units = PA._jsonl(_file(run, "proposed.jsonl"))
    adm, final = output_of(run, params, "admit"), output_of(run, params, "settle")
    r4 = _round_answers(run, 4, params)
    check = PA._jsonl(_file(run, "check.pairs.jsonl"))
    in_part = {x["id"] for x in list(S.graphs.values()) + PA._jsonl(_file(run, "check.sentences.jsonl")) if x["unmapped"]}     # they state less than they say
    first = {**S.first, **PA._json(_file(run, "check.verdicts.json"))}
    names = {r.split(" ", 2)[1]: f"{u['name']} ({w})" for u in units for w in DIRS
             for r in rules_of(directed(u, w))}
    for c in PA._jsonl(os.path.join(PA._out(run), "candidates.jsonl")):
        for m in c["pattern"].get("members") or []:
            for r in m["rules"]:
                premise, conclusion = ANS.parse(r)[2][1:]
                names[r.split(" ", 2)[1]] = f"{m['from']} → {m['to']}" if "from" in m else f"{ANS.render(premise)} → {ANS.render(conclusion)}"

    def view(pr: dict, dr: str, which: str) -> str:
        return _verdict(pr, dr, first, None if which == "before" else r4, "" if which == "before" else f"{LETTER[pr['role'], which]}:", params)
    shares = {"sick": [p for p in S.share("evaluate") if p["dataset"] == "sick"],
              "mrpc": [p for p in S.share("evaluate") if p["dataset"] == "mrpc"], CHECK["dataset"]: check}
    report = {"run": run, "params": params, "propose": PA._json(_file(run, "propose.json")), "shares": {}, "moves": {}}
    stored = _paraphrase_answers(run)                                     # §5.4's own evaluation, at its own steps a question
    report["apart_from_5.4"] = [f"{pr['pair']} {dr}" for pr in S.share("evaluate") for dr in PA.DIRS
                                if _verdict(pr, dr, S.first, stored, "r3:", params) != view(pr, dr, "general")]
    relations = {"general": {r.split(" ", 2)[1] for g in adm["general"] for r in g["rules"]}, "in_place": {r.split(" ", 2)[1] for r in final["rules"]}}
    for name, prs in shares.items():
        whole = {p["pair"]: not {p["x"], p["y"]} & in_part for p in prs}
        report["shares"][name] = {
            "pairs": len(prs), "missed_questions": sum(len(left(pr, dr, first)) for pr in prs for dr in PA.DIRS),
            **{v: block(prs, lambda p, dr, v=v: view(p, dr, v)) for v in VIEWS},
            **{part: {"pairs": sum(w == want for w in whole.values()),
                      **{v: block([p for p in prs if whole[p["pair"]] == want], lambda p, dr, v=v: view(p, dr, v)) for v in VIEWS}}
               for part, want in (("whole", True), ("in_part", False))}}
        for v, own in relations.items():
            report["shares"][name][v]["relation_rules_answer"] = below(prs, first, r4, v, own, params)
        moves = []
        for pr in prs:
            for dr in PA.DIRS:
                vv = {v: view(pr, dr, v) for v in VIEWS}
                if len(set(vv.values())) == 1:
                    continue
                used: dict = {"general": [], "in_place": []}
                for v in used:
                    if vv[v] != vv["before"]:
                        asked = [f"{LETTER[pr['role'], v]}:{q['id']}" for q in pr["queries"][dr]]
                        used[v] = sorted({names.get(n, n) for n in rules_used(r4, asked)})
                moves.append({"pair": pr["pair"], "dir": dr, "label": direction_label(pr, dr), "denied": denied(pr, dr), "whole": whole[pr["pair"]],
                              **vv, "rules": used, "texts": pr["texts"]})
        report["moves"][name] = moves
    report["unanswered"] = {f"round{k}": unanswered(PA._jsonl(_file(run, f"round{k}.jobs.jsonl")), _round_answers(run, k, params))
                            for k in (1, 2, 3, 4)}
    records = [record(u, units, S, final["units"][u["id"]], adm, final["together"], params, run) for u in units]
    CD.write(records, _file(run, "candidates.jsonl"))
    report["status"] = dict(collections.Counter(r["status"] for r in records))
    report["loose_yes_counted"] = dict(collections.Counter(r["side"]["loose_yes_counted"] for r in records))
    report["general_of_5.4"] = adm["general"]
    report["final_rules"] = final["rules"]
    report["check_changes"] = check_changes(PA._jsonl(_file(run, "check.units.jsonl")),
                                             test_results(PA._jsonl(_file(run, "check.units.jsonl")), PA._jsonl(_file(run, "round3.jobs.jsonl")),
                                                          _round_answers(run, 3, params), params, prefix="k"))
    report["held_back"] = {"chains": adm["held_back"], "together": [uid for uid, d in final["units"].items() if d.get("together")]}
    report["review"] = reviewed(records, review, report["moves"])
    with open(os.path.join(RUNS, run, "role_filler.report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(RUNS, run, "role_filler.md"), "w", encoding="utf-8") as fh:
        fh.write(page(run, report, records))
    return {n: {v: b[v]["scores"] for v in VIEWS} for n, b in report["shares"].items()}


# ------------------------------------------------------------------------------------- the manual evaluation

REVIEW = "role_filler.review.json"                     # beside the page: written by hand, read by the page's step alone
VERDICTS = ("keep", "remove")
_REVIEW_FIELDS = {"date", "read", "judged", "verdicts"}
_VERDICT_FIELDS = {"correspondence", "direction", "rules", "verdict", "conclusions", "wrong", "reason", "remark", "comes_back_with", "examples"}
_OF_A_VERDICT = {"keep": ("remark",), "remove": ("reason", "comes_back_with", "examples")}        # what only the one or the other has
_EXAMPLE_FIELDS = {"sentence", "concludes", "then"}
_NO_LINE = re.compile(r"[\x00-\x08\x0a-\x1f\x7f\x85\u2028\u2029]")   # a line break, or another character that is no text


def review_of(run: str) -> dict | None:
    """THE MANUAL EVALUATION of a run, where somebody has written one — ``fusenf/runs/<run>/role_filler.review.json``:

        {"date": the day, "read": how the rules were read, "judged": what counted as right,
         "verdicts": [{"rules": [the names of all the rules of one direction], "verdict": "keep" | "remove",
                       "correspondence", "direction": that direction in the page's own words,
                       "conclusions": how many were read, "wrong": how many of them,
                       "remark" — of a keep —,
                       "reason", "comes_back_with": what the rule lacks,
                       "examples": [{"sentence", "concludes", "then": what follows from that}] — of a remove —}]}

    A verdict has its rules and its word, a remove its reason; the rest may be left out, ``wrong`` with ``conclusions``
    and an example with its sentence and what the rule concludes there. Every text is one line, and the page prints it
    as it prints its own text (``_review``); the day is written 2026-12-18. The rules bind a verdict, the words say
    which direction was meant: where they are given, they are the words of the direction that the rules are, or the
    verdict binds nothing (``reviewed``).

    The file is written by hand after the mining and is no step of it: the page's step alone reads it, and prints it
    beside what the method admitted (``reviewed``). ``None`` where there is no such file. A file that is not of this
    form is refused whole: a verdict that was mistyped is not guessed at."""
    path = os.path.join(RUNS, run, REVIEW)
    if not os.path.lexists(path):
        return None

    def no(why: str) -> RuntimeError:
        return RuntimeError(f"{os.path.relpath(path, REPO)} is no review: {why}")

    def once(pairs: list) -> dict:
        d = dict(pairs)
        if len(d) < len(pairs):                              # (the second would silently be the one that counts)
            n = collections.Counter(k for k, _ in pairs)
            raise ValueError("a field is written twice: " + ", ".join(sorted(k for k in n if n[k] > 1)))
        return d

    def fields(x, known: set, where: str) -> None:
        if not isinstance(x, dict):
            raise no(f"{where} is no object")
        if set(x) - known:
            raise no(f"{where} has a field that a review does not have: {', '.join(sorted(set(x) - known))}")

    def words(x: dict, keys, where: str) -> None:
        for k in keys:
            if k not in x:
                continue
            if not (isinstance(x[k], str) and x[k].strip()):
                raise no(f'{where}: "{k}" is no text')
            try:
                x[k].encode("utf-8")
            except UnicodeEncodeError:
                raise no(f'{where}: "{k}" holds half a character, which cannot be written') from None
            if _NO_LINE.search(x[k]):
                raise no(f'{where}: "{k}" is one line of text')
    try:
        with open(path, encoding="utf-8") as fh:
            review = json.load(fh, object_pairs_hook=once)
    except (ValueError, RecursionError, OSError) as e:
        raise no(f"it cannot be read as JSON ({e})") from None
    fields(review, _REVIEW_FIELDS, "the file")
    words(review, ("date", "read", "judged"), "the file")
    if "date" in review and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", review["date"]):
        raise no('"date" is a day, written as 2026-12-18')
    if not isinstance(review.get("verdicts"), list):
        raise no('it has no list "verdicts"')
    seen: dict = {}
    for k, v in enumerate(review["verdicts"], 1):
        at = f"verdict {k}"
        fields(v, _VERDICT_FIELDS, at)
        rules = v.get("rules")
        if not isinstance(rules, list) or not rules or not all(isinstance(r, str) and re.fullmatch(r"p52_[0-9a-f]{12}", r) for r in rules):
            raise no(f'{at}: "rules" are the names of one direction\'s rules (p52_…), one or more')
        if len(set(rules)) < len(rules):
            raise no(f"{at} names a rule twice")
        if v.get("verdict") not in VERDICTS:
            raise no(f'{at}: "verdict" is {" or ".join(VERDICTS)}')
        words(v, ("correspondence", "direction", "reason", "remark", "comes_back_with"), at)
        for word, theirs in _OF_A_VERDICT.items():
            for key in theirs:
                if key in v and word != v["verdict"]:
                    raise no(f'{at}: "{key}" is said of a {word}, and this is a {v["verdict"]}')
        if v["verdict"] == "remove" and "reason" not in v:
            raise no(f"{at}: a rule to remove has a reason")
        for key in ("conclusions", "wrong"):
            if key in v and (not isinstance(v[key], int) or isinstance(v[key], bool) or v[key] < 0):
                raise no(f'{at}: "{key}" is a count')
        if "wrong" in v and v["wrong"] > v.get("conclusions", -1):
            raise no(f'{at}: "wrong" is how many of the "conclusions" read')
        if not isinstance(v.get("examples", []), list):
            raise no(f'{at}: "examples" is a list')
        for e in v.get("examples", []):
            fields(e, _EXAMPLE_FIELDS, f"an example of {at}")
            words(e, _EXAMPLE_FIELDS, f"an example of {at}")
            if not {"sentence", "concludes"} <= set(e):
                raise no(f"an example of {at} is a sentence and what the rule concludes there")
        for r in rules:
            if r in seen:
                raise no(f"{r} is under two verdicts ({seen[r]} and {k})")
            seen[r] = k
    return review


def way_words(pattern: dict, way: str) -> str:
    """A direction of a unit in words: ``Possession → PartOf``; between two classes ``sell → buy: Agent → Source, Theme``."""
    a, b, m = (pattern["a"], pattern["b"], [tuple(x) for x in pattern["map"]]) if way == "forward" \
        else (pattern["b"], pattern["a"], list(_flipped([tuple(x) for x in pattern["map"]])))
    return (f"{a} → {b}: " if a != b else "") + ", ".join(r if r == t else f"{r} → {t}" for r, t in m)


def reviewed(records: list[dict], review: dict | None, moves: dict) -> dict:
    """The admitted directions with what a review says of each: ``{"file": is there one, "date", "read", "judged",
    "directions": [{"id", "correspondence", "way", "direction" (in words), "rules", "verdict": keep | remove | None (not
    reviewed), and the verdict's own fields}], "unmatched": the verdicts that bind nothing, each with ``rules_of`` — the
    admitted direction that its rules are, if they are one's —, "counts", "to_remove": [rule names],
    "holding_with_a_rule_to_remove": {share: [directions]}}``.

    A verdict is a direction's where it names exactly that direction's rules — and, where it says in words which
    direction it means, means that one: rule names are not read by eye, and a name pasted under the wrong words would
    remove another rule than the one that was read. A rule is named by its text (``_rule``), so a verdict stays with a
    rule for as long as the run admits it unchanged: in a run made anew, a direction with other rules is not reviewed,
    and the verdict on the old ones is shown as binding nothing. ``moves``: the directions of the evaluation whose
    verdict a view changes (``step_evaluate``) — of those that come to hold with these rules, the ones with a rule to
    remove in a proof. Whether they would hold without it, only the engine can say."""
    verdicts = (review or {}).get("verdicts") or []
    by = {frozenset(v["rules"]): v for v in verdicts}
    out, met, named = [], set(), {}
    for r in records:
        if r["status"] not in ("admitted", "split"):
            continue
        p = r["pattern"]
        for w in p["admitted"]:
            key = frozenset(x.split(" ", 2)[1] for x in p["rules"][w])
            mine = {"correspondence": p["atoms"][0], "direction": way_words(p, w)}
            named.setdefault(key, f"{mine['correspondence']}, {mine['direction']}")
            v = by.get(key)
            if v and any(k in v and v[k] != mine[k] for k in mine):
                v = None                                                  # its words mean another direction: it says nothing of this one
            if v:
                met.add(id(v))
            out.append({"id": r["id"], **mine, "way": w, "rules": p["rules"][w], "verdict": v["verdict"] if v else None,
                        **{k: v[k] for k in ("conclusions", "wrong", "reason", "remark", "comes_back_with", "examples") if v and k in v}})
    gone = {f"{d['correspondence']} ({d['way']})" for d in out if d["verdict"] == "remove"}        # as a proof's rules are named in ``moves``
    n = collections.Counter(d["verdict"] or "not_reviewed" for d in out)
    return {"file": review is not None, **{k: (review or {}).get(k) for k in ("date", "read", "judged")},
            "directions": out, "unmatched": [{**v, "rules_of": named.get(frozenset(v["rules"]))} for v in verdicts if id(v) not in met],
            "counts": {"admitted": len(out), **{k: n[k] for k in ("keep", "remove", "not_reviewed")}},
            "to_remove": list(dict.fromkeys(x.split(" ", 2)[1] for d in out if d["verdict"] == "remove" for x in d["rules"])),
            "holding_with_a_rule_to_remove": {share: [f"{m['pair']} {m['dir']}" for m in ms
                                                       if m["in_place"] == "holds" and gone & set(m["rules"]["in_place"])]
                                              for share, ms in moves.items()}}


def check_changes(units: list[dict], tests: dict) -> list[dict]:
    """The check set's own changes of relations, one entry an occurrence: what the experts say of its two directions, and
    which tests refute the mapping — ``refuted``: the tests that fail in either direction, and the clash."""
    out = []
    for u in units:
        refuted = sorted({p["test"] for w in DIRS for p in (tests.get((u["id"], w)) or {"problems": []})["problems"] if p["outcome"] == "fail"})
        undecided = any(p["outcome"] == "undecided" for w in DIRS for p in (tests.get((u["id"], w)) or {"problems": []})["problems"])
        if any(u["clash"][w]["clashes"] for w in DIRS):
            refuted.append("clash")
        for o in u["occurrences"]:
            out.append({"change": u["name"], "pair": o["pair"], "labels": o["labels"], "refuted": refuted, "undecided": undecided,
                        "texts": o["texts"]})
    return out


def record(u: dict, units: list[dict], S: Source, d: dict, adm: dict, together: dict, params: dict, run: str) -> dict:
    """The unit as a shared candidate record (``fusenf.mine.candidates``)."""
    ds = {w: directed(u, w) for w in DIRS}
    rec = CD.new("role-filler", int(u["id"][-6:]), [u["name"]], "lexicalized", KEY, run, params, tag="U")
    rec["pattern"].update({"a": u["a"], "b": u["b"], "map": u["map"], "event": u["event"], "second_event": u["second"], "two_way": True,
                           "rules": {w: rules_of(ds[w]) for w in DIRS}, "admitted": d["ways"]})
    sup = support(u, units, params)
    b = adm["boundary"].get(u["id"]) or {}
    loose = {o["family"] for o in u["occurrences"] if o["label"] == "loose"}
    behind = sorted({o["pair"] for o in u["occurrences"] if o["label"] != "no"})
    rec["support"] = {"families": len(sup["own"]), "change": len(sup["change"]) if sup["change"] is not None else None, "classes": sup["classes"],
                      "loose": len(loose), "enough": sup["enough"], "made_equivalent_alone": len({v["family"] for v in b.get("support") or []}),
                      "applies": [b.get("applies", 0), sum(bool(left(S.pairs[p], dr, S.first)) for p in behind for dr in PA.DIRS)],
                      "datasets": dict(collections.Counter(o["dataset"] for o in u["occurrences"]))}
    order = {"yes": 0, "loose": 1, "no": 2}
    side = ("sentence", "anchor", "fillers")
    seen = set()
    for o in sorted(u["occurrences"], key=lambda o: (order[o["label"]], o["pair"])):
        if o["pair"] in seen or len(rec["matches"]) == 12:
            continue
        seen.add(o["pair"])
        pr = S.pairs[o["pair"]]
        rec["matches"].append({"id": o["pair"], "family": o["family"], "dataset": o["dataset"], "label": o["label"], "texts": pr["texts"],
                               **{w: {k: o[w][k] for k in side} for w in DIRS}})
    rec["evidence"] = {"similarity": u["similarity"], "families": sorted({o["family"] for o in u["occurrences"]}),
                       "labels": dict(collections.Counter(o["label"] for o in u["occurrences"]))}
    rec["tests"], violations = {}, b.get("violations") or []
    for w in DIRS:
        c, own = u["clash"][w], blamed(ds[w], violations)
        rec["tests"][w] = {"outcomes": (d.get("tests") or {}).get(w), "fails": d["fails"][w], "undecided": d["undecided"][w],
                           "clash": {"sources": c["sources"], "n": len(c["clashes"]), "clashes": c["clashes"][:10]},
                           "labels": {"n": len(own), "violations": own[:10]}}
    rec["tests"]["boundary"] = {"asked": b.get("asked", 0), "unanswered": b.get("unanswered", 0), "n": len(violations)}
    rec["tests"]["together"] = {"held_back": d.get("together") or d.get("held_back") or [],
                                **{w: together[f"{u['id']} {w}"]["by"] for w in DIRS if f"{u['id']} {w}" in together}}
    rec["status"] = d["status"]
    rec["side"] = {"loose_yes_counted": adm["loose_yes_counted"][u["id"]]["status"]}
    return rec


# ------------------------------------------------------------------------------------------------- driver

def engine(run: str, rnd: int, python: str, workers: int, steps: int, chunk: int | None = None) -> int:
    """One engine round, as the runner's own command: its jobs, each with the mined rules it loads, over the background."""
    jobs, results = _file(run, f"round{rnd}.jobs.jsonl"), _file(run, f"round{rnd}.results.jsonl")
    if not os.path.exists(jobs):
        print(f"round {rnd} has no jobs yet: run the step before it", file=sys.stderr)
        return 2
    if os.path.getsize(jobs) == 0:
        open(results, "a", encoding="utf-8").close()
        return 0
    env = dict(os.environ)
    env["PYTHONPATH"] = REPO + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    cmd = [python, "-m", "fusenf.mine.chainer", "run", jobs, results, "--background", _file(run, "background.json"), "--workers", str(workers),
           "--steps", str(steps)] + (["--chunk", str(chunk)] if chunk else [])
    print("engine:", " ".join(os.path.relpath(c, os.getcwd()) if os.path.isabs(c) and c.startswith(REPO) else c for c in cmd), flush=True)
    return subprocess.call(cmd, env=env)


STEPS = ("propose", "engine1", "support", "engine2", "admit", "engine3", "settle", "engine4", "evaluate")


def main(args) -> int:
    params = params_of(steps=args.steps, min_own_families=args.min_own_families, min_change_families=args.min_change_families,
                       min_two_class_families=args.min_two_class_families)
    ours = {"propose": step_propose, "support": step_support, "admit": step_admit, "settle": step_settle, "evaluate": step_evaluate}
    for st in STEPS if args.step == "all" else (args.step,):
        t0 = time.time()
        if st in ours:
            res = ours[st](args.run, params)
            print(f"[{st}] {time.time() - t0:.1f} s", json.dumps(res, ensure_ascii=False, default=str)[:3000], flush=True)
            continue
        if not args.engine_python:
            print(f"the engine step {st[-1]} needs --engine-python (the chainer environment's python)", file=sys.stderr)
            return 2
        rc = engine(args.run, int(st[-1]), args.engine_python, args.workers, params["steps"], args.chunk)
        if rc:
            return rc
    if args.step in ("evaluate", "all"):
        print(f"→ fusenf/runs/{args.run}/role_filler.md, role_filler.report.json", flush=True)
    return 0


# --------------------------------------------------------------------------------------------------- the page

VIEW_TITLE = {"before": "no mined rule", "general": "§5.4's admitted rewrites", "in_place": "these rules in place of §5.4's general rewrites"}
SHARE_TITLE = {"sick": "SICK, evaluation share", "mrpc": "MRPC, evaluation share", CHECK["dataset"]: "GLUE, check set"}
SCORES = (("equivalent", "pairs made equivalent"), ("non_paraphrase_equivalent", "of these, no paraphrase by the label"),
          ("equivalence_recall", "the share of the paraphrases"), ("holds", "directions that hold"),
          ("neutral_or_contradicts_holding", "of these, denied by the label"), ("holds_recall", "the share of the entailed directions"))
MUST = {"original": "give the mapping's conclusion",
        "swap": "not give a relation to another participant, nor the sentence with two participants exchanged",
        "third_entity": "not draw an added participant in, nor apply to an individual of another class",
        "negation": "give nothing where the first description is denied",
        "modifier": "not give a modifier that is not there; of a second event, its time and place, not the first doer's manner"}


def _cell(s: str, n: int = 160) -> str:
    return PA._cell(s, n)


def _tally(c: dict) -> str:
    return ", ".join(f"{k} {v}" for k, v in sorted(c.items())) or "none"


def _many(n: int, one: str, more: str | None = None) -> str:
    return f"{n} {one if n == 1 else more or one + 's'}"


def _rules_text(rules: list[str]) -> list[str]:
    """Rules as MeTTa, one a line: the name and the implication (the truth value is the same for all)."""
    return [f"(: {r.split(' ', 2)[1]} {ANS.render(ANS.parse(r)[2])})" for r in rules]


def _why(r: dict) -> str:
    """Why a unit is not admitted whole, in words."""
    tests, sup, out = r["tests"], r["support"], []
    for w in DIRS:
        for f in tests[w]["fails"]:
            if f == "clash":
                c = tests[w]["clash"]["clashes"][0]
                out.append(f"{w}: the parses tell the two apart in {tests[w]['clash']['n']} of {tests[w]['clash']['sources']} descriptions "
                           f"({_cell(c['text'], 90)} — {c['relation']} is {', '.join(c['holds'])}, not {', '.join(c['gives'])})")
            elif f == "labels":
                denied_, first = tests[w]["labels"]["n"], tests[w]["labels"]["violations"][0]
                out.append(f"{w}: the labels deny {denied_} of the directions that come to hold ({first['pair']} {first['dir']}: {first['label']})")
            else:
                out.append(f"{w}: the {f} gives what it must not")
        if tests[w]["undecided"]:
            out.append(f"{w}: not decided ({', '.join(tests[w]['undecided'])})")
    for h in tests["together"]["held_back"]:
        if "by_way_of" in h:
            out.append(f"held back: {h['from']} → {h['by_way_of']} → {h['to']} would be a chain that nothing attests")
        else:
            out.append(f"held back: beside {h['with']} a question has an answer that the mappings do not give")
    if not out and not sup["enough"]:
        mine = f"{_many(sup['families'], 'yes family', 'yes families')} of its own"
        out.append("too little support: " + mine + (f", {sup['change']} for its change over {_many(len(sup['classes']), 'class', 'classes')}"
                                                    if sup["change"] is not None else ""))
    return "; ".join(dict.fromkeys(out)) or "—"


def _reviewed_in_short(rv: dict) -> str:
    if not rv.get("file"):
        return "none is recorded for this run"
    n = rv["counts"]
    return (f"of the {n['admitted']} admitted directions keep {n['keep']}, remove for now {n['remove']}"
            + (f", not reviewed {n['not_reviewed']}" if n["not_reviewed"] else ""))


def _sentence(s: str) -> str:
    s = s.strip()
    return s if s.rstrip("\"'”’)")[-1:] in (".", "!", "?", "…") else s + "."


def _whole(s: str) -> str:
    """A table cell with nothing cut: a review's texts are one line each (``review_of``)."""
    return _cell(s.strip(), len(s))


def _code(s: str) -> str:
    """An atom as code in a table cell, whatever it holds: between one backtick more than its longest run of them."""
    s = _whole(s)
    ticks = "`" * (max((len(m) for m in re.findall("`+", s)), default=0) + 1)
    pad = " " if s.startswith("`") or s.endswith("`") else ""
    return f"{ticks}{pad}{s}{pad}{ticks}"


def _review(report: dict) -> list[str]:
    """The manual evaluation as it is recorded beside the page (``review_of``, ``reviewed``), or that there is none — and
    in either case the admitted directions with the names of their rules, which is what a verdict is written with."""
    rv, run = report.get("review") or {}, report["run"]
    n, L_ = rv.get("counts") or {}, ["## Manual evaluation", ""]
    if rv.get("file"):
        L_ += [f"A reading of the admitted rules by hand{', of ' + rv['date'] if rv.get('date') else ''}, printed from `{REVIEW}` beside this page. It changes nothing above or below: the",
               "statuses, the rules handed on and every score are the method's own. A verdict is tied to a direction by the names of its rules, and a rule is named by",
               "its text: it stays with the rule for as long as the run admits it unchanged.", ""]
        for title, key in (("How the rules were read", "read"), ("What counted as right", "judged")):
            if rv.get(key):
                L_ += [f"{title}: {rv[key].strip()}", ""]
        held = {s: ds for s, ds in rv["holding_with_a_rule_to_remove"].items() if ds}
        L_ += [f"- admitted directions: {n['admitted']} — keep {n['keep']}, remove for now {n['remove']}, not reviewed {n['not_reviewed']}",
               "- directions that come to hold below with a rule to remove in a proof: "
               + ("; ".join(f"{SHARE_TITLE.get(s, s)} {len(ds)} ({', '.join(ds[:6])}{' …' if len(ds) > 6 else ''})" for s, ds in held.items())
                  + " — whether they would hold without it, only the engine can say" if held else "none")]
        if rv["unmatched"]:
            L_.append(f"- verdicts in the file that bind nothing: {len(rv['unmatched'])}, listed last")
    else:
        L_ += [f"None is recorded for this run: `fusenf/runs/{run}/{REVIEW}` is not there. The rules above are as the method admitted them; what they conclude in",
               "the run's sentences has not been read by a person. A review is written by hand after the mining — its form is in `fusenf/runs/README.md`, and a",
               f"verdict names a direction's rules as this table does — and this page prints it once `python -m fusenf.mine role_filler --run {run} --step evaluate`",
               "is run again, which asks the engine nothing."]
    L_ += ["", "| correspondence | direction | rules | verdict | conclusions read | of these wrong | why, or a remark |", "|---|---|---|---|---|---|---|"]
    word = {"keep": "keep", "remove": "**remove for now**", None: "not reviewed"}

    def names(rules: list) -> str:
        return ", ".join(f"`{x if x.startswith('p52_') else x.split(' ', 2)[1]}`" for x in rules)
    for d in rv.get("directions") or []:
        L_.append(f"| {d['correspondence']} | {d['direction']} | {names(d['rules'])} | {word[d['verdict']]} | {d.get('conclusions', '—')} | {d.get('wrong', '—')} | "
                  f"{_whole(d.get('reason') or d.get('remark') or '—')} |")
    gone = [d for d in rv.get("directions") or [] if d["verdict"] == "remove"]
    if gone:
        L_ += ["", "### To remove for now"]
    for d in gone:
        L_ += ["", f"**{d['correspondence']}, {d['direction']}.** {_sentence(d['reason'])}"
               + (f" It would come back with: {_sentence(d['comes_back_with'])}" if d.get("comes_back_with") else ""), "", "```"]
        L_ += _rules_text(d["rules"]) + ["```"]
        examples = d.get("examples") or []
        then = any(e.get("then") for e in examples)                       # what follows through another rule: a column where some example has it
        if examples:
            L_ += ["", "| in the sentence | the rule concludes |" + (" and then, through another rule |" if then else ""), "|---|---|" + ("---|" if then else "")]
            L_ += [f"| {_whole(e['sentence'])} | {_code(e['concludes'])} |" + (f" {_code(e['then']) if e.get('then') else '—'} |" if then else "") for e in examples]
    if rv.get("unmatched"):
        L_ += ["", "### Verdicts that bind nothing", "",
               "Their rules are no admitted direction's — a direction that was not admitted, the rules of another run, a name that was mistyped — or their words mean",
               "another direction than their rules are. Of such a verdict the page prints this much; the rest is in the file.", "",
               "| correspondence, as written | direction, as written | verdict | rules | in this run, the rules of | why, or a remark |", "|---|---|---|---|---|---|"]
        L_ += [f"| {_whole(v.get('correspondence', '—'))} | {_whole(v.get('direction', '—'))} | {v['verdict']} | {names(v['rules'])} | {v.get('rules_of') or '—'} | "
               f"{_whole(v.get('reason') or v.get('remark') or '—')} |" for v in rv["unmatched"]]
    return L_ + [""]


def _result(records: list[dict], report: dict) -> list[str]:
    P, prop = report["params"], report["propose"]
    good = [r for r in records if r["status"] in ("admitted", "split")]
    L_ = ["## The result", "",
          f"- proposed by the {prop['pairs']} aligned mining pairs: {prop['units']} correspondences — {prop['one_class']} within one class, "
          f"{prop['units'] - prop['one_class']} between two, {prop['second_event']} of these with a second event",
          f"- tested: the {prop['tested']} that some pair labelled yes proposes ({prop['test_jobs']} scenes, {prop['test_questions']} questions)",
          f"- statuses: {_tally(report['status'])}",
          f"- the same with a loose yes ({', '.join(P['loose_yes'])}: a looser standard than equivalence) counted as support: {_tally(report['loose_yes_counted'])}",
          f"- the support asked for: within one class, yes pairs of {_many(P['min_own_families'], 'family', 'families')} for the class itself and of "
          f"{P['min_change_families']} for its change of relations over every class; between two, {P['min_two_class_families']}",
          "- the manual evaluation, below: " + _reviewed_in_short(report.get("review") or {}),
          "",
          "| pairs made equivalent / directions that hold | " + " | ".join(SHARE_TITLE[n] for n in report["shares"]) + " |", "|---|" + "---|" * len(report["shares"]),
          *(f"| {VIEW_TITLE[v]} | " + " | ".join(" / ".join(str(b[v]["scores"][k]) for k in ("equivalent", "holds") if k in b[v]["scores"])
                                                 for b in report["shares"].values()) + " |" for v in VIEWS), "",
          "| correspondence | status | its yes families | its change over classes | loose | answers | pairs made equivalent alone | fillers alike |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted(good, key=lambda r: (r["status"], str(r["pattern"]["map"]), r["pattern"]["atoms"][0])):
        sup = r["support"]
        ways = f" ({', '.join(r['pattern']['admitted'])})" if r["status"] == "split" else ""
        over = "—" if sup["change"] is None else f"{sup['change']}: {', '.join(sup['classes'])}"
        alike = ", ".join(str(v[0]) if v[0] is not None else "—" for v in r["evidence"]["similarity"].values()) or "—"
        L_.append(f"| {r['pattern']['atoms'][0]} | {r['status']}{ways} | {sup['families']} | {over} | {sup['loose']} | "
                  f"{sup['applies'][0]} of {sup['applies'][1]} | {sup['made_equivalent_alone']} | {alike} |")
    L_ += ["", "Loose: yes families of a looser standard. Answers: in how many of the directions that fail between the pairs behind it the rule, alone in the",
           "space, answers a question that they miss. Such a pair may differ in more than the relation, and a rule cannot change what is said inside another",
           "event's clause (\"is trying to do it\"). Fillers alike: each relation beside the one it becomes; — where one has too few fillers to tell.",
           "", f"Their rules, each at {AL.RULE_TV}. A second event's rules for its time and place are loaded only where the sentence states them.", "", "```"]
    for r in good:
        L_.append(f"; {r['pattern']['atoms'][0]}")
        L_ += _rules_text([x for w in r["pattern"]["admitted"] for x in r["pattern"]["rules"][w]])
    L_ += ["```", "", "## The others with a strict yes behind them", "", "| correspondence | status | its yes families | loose | why |", "|---|---|---|---|---|"]
    others = [r for r in records if r["status"] in ("rejected", "candidate", "split")]
    for r in sorted(others, key=lambda r: (r["status"], r["pattern"]["atoms"][0])):
        L_.append(f"| {r['pattern']['atoms'][0]} | {r['status']} | {r['support']['families']} | {r['support']['loose']} | {_cell(_why(r), 420)} |")
    return L_ + [""]


def _tests(records: list[dict], report: dict) -> list[str]:
    outcomes: dict = collections.defaultdict(collections.Counter)
    for r in records:
        for w in DIRS:
            for t, c in (r["tests"][w]["outcomes"] or {}).items():
                outcomes[t].update(c)
    L_ = ["## The contrast tests", "",
          "Each on a scene built from the sentence a direction was proposed from, its facts plainly stated, with one more participant of the",
          "same kind in an unrelated relation, an individual of another class that bears the same relations to it, and one more modifier.",
          "Only that direction's rules are loaded.", "",
          "| test | the rule must | questions passed | failed | undecided |", "|---|---|---|---|---|"]
    for t in TESTS:
        L_.append(f"| {t} | {MUST[t]} | " + " | ".join(str(outcomes[t].get(k, 0)) for k in ("pass", "fail", "undecided")) + " |")
    clashes = [r for r in records if any(r["tests"][w]["clash"]["n"] for w in DIRS)]
    L_ += ["", "The fifth test reads the parses of the mining share: does the rule ever give one relation two different participants?",
           f"{len(clashes)} of the {len(records)} correspondences do, {sum(1 for r in clashes if r['support']['families'])} of them with a strict yes.", ""]
    alike = report["propose"]["most_alike"]
    L_ += ["## Similar fillers", "",
           f"The {alike['slots']} event slots with {alike['families']} families of fillers or more, the most alike first (the weighed cosine of their fillers):",
           "a filler says what could stand there, and only a paraphrase that it is the same participant.", "",
           "| within one class | | between two classes | |", "|---|---|---|---|"]
    for pair in itertools.zip_longest(alike["one_class"], alike["two_classes"]):
        L_.append("| " + " | ".join(f"{x[1]} / {x[2]}: {x[0]} | {', '.join(x[3])}" if x else " | " for x in pair) + " |")
    held = report["held_back"]
    return L_ + ["", "## The admitted rules together", "",
                 "Round 3 asked the same tests with the rules of every admitted correspondence whose class the scene has, and §5.4's rewrites of words beside",
                 "them, and whether any relation gets a participant that the mappings together do not give it. Held back: "
                 f"{len(held['chains'])} for a chain, {len(held['together'])} for a failed question.", ""]


def _share(title: str, b: dict, moves: list[dict], note: str) -> list[str]:
    L_ = [f"## {title}", "", note, ""]
    keys = [(k, t) for k, t in SCORES if k in b["before"]["scores"]]
    L_ += ["| the pairs | the rules | " + " | ".join(t for _k, t in keys) + " |", "|---|---|" + "---|" * len(keys)]
    for part, words in ((b["whole"], "both sentences parsed whole"), (b["in_part"], "one or both parsed in part"), (b, "all")):
        L_ += [f"| {str(part['pairs']) + ', ' + words if v == VIEWS[0] else ''} | {VIEW_TITLE[v]} | "
               + " | ".join(str(part[v]["scores"].get(k, "—")) for k, _t in keys) + " |" for v in VIEWS]
    L_.append("")
    for v in ("general", "in_place"):
        gained = collections.Counter(m["label"] for m in moves if m["before"] != "holds" and m[v] == "holds")
        L_.append(f"- {VIEW_TITLE[v]}: {_many(sum(gained.values()), 'direction')} come{'s' if sum(gained.values()) == 1 else ''} to hold ({_tally(gained)})")
    for v, rules in (("general", "§5.4's general rewrites answer"), ("in_place", "these rules answer")):
        by = b[v]["relation_rules_answer"]
        each = "; ".join(f"{lab} {x['questions']} in {x['directions']}" for lab, x in sorted(by.items())) or "none"
        L_.append(f"- whether or not the direction then holds, {rules} {sum(x['questions'] for x in by.values())} of the "
                  f"{b['missed_questions']} questions that the failing directions miss (by label, questions in directions: {each})")
    bare = [m for m in moves if any(m[v] != m["before"] and not m["rules"][v] for v in ("general", "in_place"))]
    if bare:
        L_.append(f"- {len(bare)} of these directions change with no mined rule in the proof: the steps a question has, not the rules")
    apart = [m for m in moves if m["general"] != m["in_place"] or (m["denied"] and m["in_place"] == "holds")]
    if not apart:
        return L_ + ["- the two agree on every direction, and no denied one comes to hold", ""]
    L_ += ["", f"To be read, {_many(len(apart), 'direction')}: the two differ on it, or the label denies it and it comes to hold.", "",
           "| pair | label | parsed | §5.4 | in place | the rules of the one that holds | sentences |", "|---|---|---|---|---|---|---|"]
    for m in apart:
        used = m["rules"]["in_place"] if m["in_place"] == "holds" else m["rules"]["general"]
        texts = f"{_cell(m['texts'][0], 130)} ‖ {_cell(m['texts'][1], 130)}"
        L_.append(f"| {m['pair']} {m['dir']} | {m['label']} | {'whole' if m['whole'] else 'in part'} | {m['general']} | {m['in_place']} | {_cell('; '.join(used), 160)} | {texts} |")
    return L_ + [""]


def _check(changes_: list[dict]) -> list[str]:
    both = [c for c in changes_ if c["labels"] == ["entails", "entails"]]
    none = [c for c in changes_ if "entails" not in c["labels"]]
    one = [c for c in changes_ if c not in both and c not in none]

    def refuted(cs):
        return f"{sum(1 for c in cs if c['refuted'])} of {len(cs)}"
    L_ = [f"### The {len(changes_)} changes of a relation in the check set, put to the tests", "",
          f"Refuted by a contrast test or the clash test: {refuted(none)} where the experts let neither direction follow, {refuted(one)} where one follows,",
          f"{refuted(both)} where both do. The tests guard the form of a mapping: they catch two participants exchanged, not a change that is well formed",
          "and says something else (that only a label or a paraphrase tells), and they also refuse an exchange that the verb allows (\"met with\").", "",
          "| the change | the experts | refuted by | sentences |", "|---|---|---|---|"]
    for c in sorted(changes_, key=lambda c: (not c["refuted"], c["change"])):
        L_.append(f"| {c['change']} | {' / '.join(c['labels'])} | {', '.join(c['refuted']) or ('undecided' if c['undecided'] else '—')} | "
                  f"{_cell(c['texts'][0], 110)} ‖ {_cell(c['texts'][1], 110)} |")
    return L_ + [""]


def _everywhere(records: list[dict], report: dict) -> list[str]:
    """The admitted changes of relations read over every class (``over_every_class``), beside what §5.4 admits of them."""
    heads = {tuple(t[0] for t in ANS.parse(r)[2][1:]) for g in report["general_of_5.4"] for r in g["rules"]}
    good = {json.dumps(r["pattern"]["map"]) for r in records if r["status"] in ("admitted", "split") and r["pattern"]["a"] == r["pattern"]["b"]}
    L_ = ["## The admitted changes over every class", "",
          "A measurement, no admission: a correspondence is admitted for its class. How many descriptions of the mining share, whatever the class, have the",
          "first relation, and in how many of these the second is somebody else's — there the parses tell the two apart, and a rule for every class would",
          "confuse them. The last column: the event templates of the catalog that state both roles of one event (— where one of the two is no role of the event's own).", "",
          "| the change | admitted for | §5.4 admits it for every class | told apart, → | told apart, ← | an example | stated together by |", "|---|---|---|---|---|---|---|"]
    for c in sorted(report["propose"]["over_every_class"], key=lambda c: -len(c["classes"])):
        if json.dumps(c["map"]) not in good:
            continue
        mine = sorted(r["pattern"]["a"] for r in records if r["status"] in ("admitted", "split") and r["pattern"]["a"] == r["pattern"]["b"]
                      and r["pattern"]["map"] == c["map"])
        told = [f"{c[w]['n']} of {c[w]['sources']}" for w in DIRS]
        ex = next((c[w]["example"] for w in DIRS if c[w]["example"]), None)
        together = "—" if c["stated_together"] is None else ", ".join(c["stated_together"]) or "none"
        L_.append(f"| {', '.join(f'{r} ⇄ {s}' for r, s in c['map'])} | {', '.join(mine)} | {'yes' if all(tuple(p) in heads for p in c['map']) else 'no'} | "
                  f"{told[0]} | {told[1]} | {_cell(ex['text'], 130) if ex else '—'} | {together} |")
    return L_ + [""]


def page(run: str, report: dict, records: list[dict]) -> str:
    L_ = [f"# §5.2 role-filler clustering — run `{run}` — {time.strftime('%Y-%m-%d %H:%M')}", "",
          "When do two role slots name the same participant? Nothing is renamed and no roles are merged. What is mined is a CORRESPONDENCE: a rule for",
          "one class, or from one class to another, that turns one relation into another, with its direction and its conditions. It is proposed where the",
          "two sentences of a paraphrase pair describe the same individual and relate it to the same participant by different relations; a direction is",
          "admitted if every contrast test passes on every sentence it was proposed from, the parses never tell the two relations apart, no label denies",
          "what it makes hold, and the admitted rules together still pass. The human labels are fields: they decide support and the boundary, never a",
          "proposal or a test.", ""]
    L_ += _result(records, report) + _tests(records, report) + _review(report)
    shares, moves, check, steps = report["shares"], report["moves"], CHECK["dataset"], report["params"]["steps"]
    same = (f"Both rule sets are asked with {steps} steps a question, wherever one of their rules can change the answer. A sentence is parsed IN PART "
            "where the parser left\nsomething of it unmapped: it states less than it says, and what it does not state is not asked either, so that a "
            "direction to it holds too easily.")
    L_ += _share("The evaluation share: SICK", shares["sick"], moves["sick"], same)
    L_ += _share("The evaluation share: MRPC", shares["mrpc"], moves["mrpc"], same)
    L_ += [f"§5.4's own evaluation of its rewrites differs from the one here on {len(report['apart_from_5.4'])} directions of the two shares"
           + (f" ({', '.join(report['apart_from_5.4'][:8])})" if report["apart_from_5.4"] else "") + ".", ""]
    L_ += _share("The check set: the GLUE diagnostic pairs", shares[check], moves[check],
                 "Expert labels; nothing is mined from these pairs. A denied direction that comes to hold is an error of the rule or of a parse that does "
                 "not state\nwhat tells the two sentences apart, so each is listed.")
    L_ += _check(report["check_changes"]) + _everywhere(records, report)
    L_ += ["## Parameters", "", f"`{json.dumps(report['params'])}`", "",
           f"Questions the engine did not answer (an error or a stall; undecided in a test, not derived elsewhere): {_tally(report['unanswered'])}.", ""]
    return "\n".join(L_) + "\n"
