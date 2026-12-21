"""§5.3: the mutual-information step on toy corpora built by hand — someone juggles and a ball is there; someone naps;
a juggling of a thing; someone rests —, each family, share, dataset and template instance chosen to make one case.
Run from the repo root: ``python -m unittest discover -s fusenf/mine/tests``."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import os
import re
import sys
import tempfile
import unittest
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
sys.path.insert(0, REPO)

from fusenf.mine import __main__ as M, freq_pattern as S, generalize as G, mutual_information as MI, patterns as P  # noqa: E402

EVENT_HEADS = ("Agent", "Theme", "Experiencer", "Patient", "Location")
QUIET = dict(log=lambda *_: None)
TV = "(CTV (STV 1.0 0.99) (STV 0.0 0.001))"


def graph(gid: str, family: str, atoms: list, role: str = "mine", dataset: str | None = "toy") -> dict:
    """A graph of atoms as ``fusenf.mine.atoms`` builds them: ``(head, args, inst[, template])`` per atom; a symbol in
    the first place of a role is an Event, every other symbol an Entity. ``dataset`` ``None``: no dataset field."""
    out, types = [], {}
    for i, spec in enumerate(atoms):
        head, args, inst = spec[0], list(spec[1]), spec[2]
        out.append({"i": i, "head": head, "args": args, "scope": [], "tense": None, "name": f"{inst}_{i}", "inst": inst,
                    "template": spec[3] if len(spec) > 3 else "toy", "s": 1.0, "c": 0.99, "kind": "content"})
    for a in out:
        for k, x in enumerate(a["args"]):
            if isinstance(x, str) and x.startswith("sk_"):
                if k == 0 and a["head"] in EVENT_HEADS:
                    types[x] = ["Event"]
                else:
                    types.setdefault(x, ["Entity"])
    g = {"id": gid, "text": gid, "dataset": dataset, "family": family, "role": role, "manifest": "test", "types": types,
         "atoms": out, "unmapped": []}
    if dataset is None:
        del g["dataset"]
    return g


JUGGLE = [("Member", ["sk_e_1", "juggle"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1")]      # someone juggles
NAP = [("Member", ["sk_e_1", "nap"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1")]            # someone naps
TOSS = [("Member", ["sk_e_1", "juggle"], "q1"), ("Theme", ["sk_e_1", "sk_y_1"], "q1")]        # a juggling of a thing
REST = [("Member", ["sk_e_1", "rest"], "q1"), ("Experiencer", ["sk_e_1", "sk_x_1"], "q1")]    # someone rests
PATTERN = "|Agent($e1,$x1)|asserted & |Member($e1,juggle)|asserted"
AGENT, JUGGLING = "|Agent($e1,$x1)|asserted", "|Member($e1,juggle)|asserted"
NAPPING, RESTING = "|Member($e1,nap)|asserted", "|Member($e1,rest)|asserted"
SINGING, DANCING = "|Member($e1,sing)|asserted", "|Member($e1,dance)|asserted"
BALL = "|Member($x1,ball)|asserted"
CLOWN_JUGGLING = "|Agent($e1,$x1)|asserted & |Member($e1,juggle)|asserted & |Member($x1,clown)|asserted"


def ball(inst: str = "t1", template: str = "toy") -> tuple:
    return ("Member", ["sk_b_1", "ball"], inst, template)


KITE, CAP = ("Member", ["sk_k_1", "kite"], "t3"), ("Member", ["sk_h_1", "cap"], "t4")
U_KITE, U_CAP = "|Member($x1,kite)|asserted", "|Member($x1,cap)|asserted"


def probe_corpus(pt_held: int = 8, ball_inst: str = "t1", ball_template: str = "toy", ball_with_nap: bool = False,
                 ball_with_nap_held: bool = False, clowns: int = 0, own_ball: int = 0, more: bool = False,
                 held_ball_inst: str | None = None, second_ball_inst: str | None = None, nap_ball_inst: str = "t1",
                 twins: bool = False, loose: int = 0, held_bare: int = 0, tosses: int = 10, dataset: str | None = "toy") -> list[dict]:
    """The juggler and the ball: 10 mining families juggle with a ball (one of them in two sentences), 10 nap, 10 juggle a
    thing, 30 rest; held out: ``pt_held`` juggle with a ball (the first in two sentences), 8 nap, 8 juggle a thing, 6
    rest. The ball goes with the juggling and with none of its two atoms alone.

    ``ball_inst`` / ``held_ball_inst``: the instance that emits the juggling's ball (on the held-out share, when given,
    another). ``ball_with_nap`` / ``…_held``: the napper has a ball too, emitted by ``nap_ball_inst``. In the first
    ``clowns`` juggling families of each share the juggler is a clown, and so is the one who rests in as many resting
    families. In the first ``own_ball`` mining families the juggling's own instance emits the ball; ``second_ball_inst``:
    the instance of the ball in the second sentence of the first family. ``more``: a kite in every juggling family of the
    mining share, a cap in 8. ``twins``: in the mining share two people nap in each napping family, and the second nap's
    instance emits a ball. ``loose``: mining families where someone naps and a thing is juggled, with a ball of the nap's
    instance. ``held_bare``: held-out families of a juggling without a ball. ``tosses``: the mining families where a
    thing is juggled."""
    out = []
    clown = [("Member", ["sk_x_1", "clown"], "x1")]
    twin = [("Member", ["sk_e_2", "nap"], "q2"), ("Agent", ["sk_e_2", "sk_y_1"], "q2"), ("Member", ["sk_b_1", "ball"], "q2")]
    toss2 = [("Member", ["sk_e_2", "juggle"], "q2"), ("Theme", ["sk_e_2", "sk_z_1"], "q2")]
    for share, role, pt, rest in (("m", "mine", 10, 30), ("h", "evaluate", pt_held, 6)):
        nap_ball = ball_with_nap if role == "mine" else ball_with_nap_held
        here = ball_inst if role == "mine" or held_ball_inst is None else held_ball_inst
        for k in range(pt):
            inst = "q1" if role == "mine" and k < own_ball else here
            extra = ([KITE] + ([CAP] if k < 8 else [])) if more and role == "mine" else []
            out.append(graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [ball(inst, ball_template)] + (clown if k < clowns else []) + extra,
                             role, dataset))
        if role == "mine":
            second = second_ball_inst or ("q1" if own_ball else ball_inst)
            out.append(graph("mpt0b", "mPT0", JUGGLE + [ball(second, ball_template)], role, dataset))     # a second sentence
        elif pt:
            out.append(graph("hpt0b", "hPT0", JUGGLE + [ball(here, ball_template)], role, dataset))
        for k in range(held_bare if role != "mine" else 0):
            out.append(graph(f"hbare{k}", f"hBARE{k}", JUGGLE, role, dataset))
        for k in range(10 if role == "mine" else 8):
            naps = NAP + (twin if twins and role == "mine" else []) + ([ball(nap_ball_inst)] if nap_ball else [])
            out.append(graph(f"{share}a{k}", f"{share}A{k}", naps, role, dataset))
            if role != "mine" or k < tosses:
                out.append(graph(f"{share}b{k}", f"{share}B{k}", TOSS, role, dataset))
        for k in range(loose if role == "mine" else 0):
            out.append(graph(f"mu{k}", f"mU{k}", NAP + toss2 + [ball("q1")], role, dataset))
        for k in range(rest):
            out.append(graph(f"{share}f{k}", f"{share}F{k}", REST + (clown if k < clowns else []), role, dataset))
    return out


def tail_corpus() -> list[dict]:
    """Someone juggles with a ball in 5 mining families, naps in 1 more, a thing is juggled in 15, someone rests in 20;
    held out 5 of each of the first three. The part "someone …" has the ball in 5 of its 6 mining families: a gain of
    1/6 for the juggling, but 5 families drawn from those 6 hold the ball in all 5 one time in six."""
    out = []
    for share, role, sizes in (("m", "mine", (5, 1, 15, 20)), ("h", "evaluate", (5, 5, 5, 0))):
        for name, atoms, n in zip(("pt", "a", "b", "f"), (JUGGLE + [ball()], NAP, TOSS, REST), sizes):
            out += [graph(f"{share}{name}{k}", f"{share}{name.upper()}{k}", atoms, role) for k in range(n)]
    return out


def exclusion_corpus(role: str = "Agent") -> list[dict]:
    """Singing in families 0–19, dancing in 16–35 — 16 to 19 hold both, never in one sentence —, napping in 36–39;
    ``role`` is the role the singer and the dancer have."""
    sing = [("Member", ["sk_e_1", "sing"], "q1"), (role, ["sk_e_1", "sk_x_1"], "q1")]
    dance = [("Member", ["sk_e_1", "dance"], "q1"), (role, ["sk_e_1", "sk_x_1"], "q1")]
    out = []
    for k in range(40):
        fam = f"E{k:02d}"
        if k < 20:
            out.append(graph(f"s{k}", fam, sing))
        if 16 <= k < 36:
            out.append(graph(f"d{k}", fam, dance))
        if k >= 36:
            out.append(graph(f"n{k}", fam, NAP if role == "Agent" else [("Member", ["sk_e_1", "nap"], "q1"), (role, ["sk_e_1", "sk_x_1"], "q1")]))
    return out


def lines(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def label_corpus() -> list[dict]:
    """Where a pair's parts come from: running from one instance, walking from two, hopping both ways, waving through
    a derived rule's atom, and one dancer who also sings."""
    def verb(v, agent_inst, template="toy"):
        return [("Member", ["sk_e_1", v], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], agent_inst, template)]
    out = []
    for k in range(4):
        out.append(graph(f"run{k}", f"RUN{k}", verb("run", "q1")))
        out.append(graph(f"walk{k}", f"WALK{k}", verb("walk", "q2")))
        out.append(graph(f"hop{k}", f"HOP{k}", verb("hop", "q1" if k < 2 else "q2")))
        out.append(graph(f"wave{k}", f"WAVE{k}", verb("wave", "r1", "distribution")))
    for k in range(3):
        out.append(graph(f"two{k}", f"TWO{k}", [("Member", ["sk_e_1", "sing"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1"),
                                                ("Member", ["sk_e_2", "dance"], "q2"), ("Agent", ["sk_e_2", "sk_x_1"], "q2")]))
    return out


CARRY = [("Member", ["sk_e_1", "carry"], "q1"), ("Patient", ["sk_e_1", "sk_x_1"], "q1")]   # someone is carried
LIFT = [("Member", ["sk_e_1", "lift"], "q1"), ("Patient", ["sk_e_1", "sk_x_1"], "q1")]     # someone is lifted
HAUL = [("Member", ["sk_e_1", "carry"], "q1"), ("Theme", ["sk_e_1", "sk_y_1"], "q1")]      # a carrying of a thing
TOWEL = ("Member", ["sk_w_1", "towel"], "t2")


def grid_corpus() -> list[dict]:
    """Two patterns with a target each. The juggling with its ball: 10 mining families, the ball in all of them; each of
    its two atoms in 20, the ball in those 10; held out 4 with the ball, each atom alone in 4 more. The carrying with its
    towel: 10 mining families, the towel in 6; each atom in 20, the towel in those 6; held out 6 with the towel, each atom
    alone in 6 more. 90 mining families in all."""
    out = []
    for share, role, juggling, carrying, rest in (("m", "mine", 10, 10, 30), ("h", "evaluate", 4, 6, 6)):
        for k in range(juggling):
            out.append(graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [ball()], role))
            out.append(graph(f"{share}a{k}", f"{share}A{k}", NAP, role))
            out.append(graph(f"{share}b{k}", f"{share}B{k}", TOSS, role))
        for k in range(carrying):
            out.append(graph(f"{share}c{k}", f"{share}C{k}", CARRY + ([TOWEL] if role != "mine" or k < 6 else []), role))
            out.append(graph(f"{share}l{k}", f"{share}L{k}", LIFT, role))
            out.append(graph(f"{share}h{k}", f"{share}H{k}", HAUL, role))
        for k in range(rest):
            out.append(graph(f"{share}f{k}", f"{share}F{k}", REST, role))
    return out


def pair_label_corpus() -> list[dict]:
    """Juggling with a ball: in 4 families the ball is an atom of its own, in 4 only a derived rule's atom, in 2 both; held
    out, 3 families with a ball of its own."""
    own, derived = JUGGLE + [ball()], JUGGLE + [ball("r1", "distribution")]
    both = JUGGLE + [ball(), ball("r1", "distribution")]
    return ([graph(f"o{k}", f"O{k}", own) for k in range(4)] + [graph(f"d{k}", f"D{k}", derived) for k in range(4)]
            + [graph(f"w{k}", f"W{k}", both) for k in range(2)] + [graph(f"h{k}", f"H{k}", own, "evaluate") for k in range(3)])


def rare_corpus() -> list[dict]:
    """44 families: singing in 0–19, dancing in 20–39, humming in 19–43 — with the singing in one sentence of family 19 and
    with the dancing in one sentence of each of 20–39."""
    def verb(v, e, x, inst):
        return [("Member", [e, v], inst), ("Agent", [e, x], inst)]
    out = []
    for k in range(44):
        atoms = ((verb("sing", "sk_e_1", "sk_x_1", "q1") if k < 20 else []) + (verb("dance", "sk_e_1", "sk_x_1", "q1") if 20 <= k < 40 else [])
                 + (verb("hum", "sk_e_2", "sk_y_1", "q2") if k >= 19 else []))
        out.append(graph(f"r{k}", f"R{k:02d}", atoms))
    return out


def twice_corpus() -> list[dict]:
    """One who sings and dances, with a microphone (10 mining families, 5 held out); one who naps (10, 5 held out); 40
    who rest."""
    both = [("Member", ["sk_e_1", "sing"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1"), ("Member", ["sk_e_2", "dance"], "q2"),
            ("Agent", ["sk_e_2", "sk_x_1"], "q2"), ("Member", ["sk_m_1", "mic"], "t1")]
    out = []
    for share, role, n in (("m", "mine", 10), ("h", "evaluate", 5)):
        out += [graph(f"{share}s{k}", f"{share}S{k}", both, role) for k in range(n)] + [graph(f"{share}n{k}", f"{share}N{k}", NAP, role) for k in range(n)]
    return out + [graph(f"f{k}", f"F{k}", REST) for k in range(40)]


def within_corpus() -> list[dict]:
    """Two datasets of 60 mining families each. In `a` someone juggles (20 families), naps (20) or a thing is juggled
    (20); in `b` someone rests (60). Held out: 4 jugglings in `a`, 4 restings in `b`."""
    out = []
    for k in range(20):
        out += [graph(f"pt{k}", f"PT{k}", JUGGLE, "mine", "a"), graph(f"a{k}", f"A{k}", NAP, "mine", "a"),
                graph(f"b{k}", f"B{k}", TOSS, "mine", "a")]
    out += [graph(f"f{k}", f"F{k}", REST, "mine", "b") for k in range(60)]
    for k in range(4):
        out += [graph(f"hpt{k}", f"hPT{k}", JUGGLE, "evaluate", "a"), graph(f"hf{k}", f"hF{k}", REST, "evaluate", "b")]
    return out


def dataset_corpus(typical: bool) -> list[dict]:
    """Two datasets. In `a` someone juggles with a ball (10 mining families, 8 held out), someone naps (10, 8) and a thing
    is juggled (10, 8) — the napping and the juggled thing with a ball as well when ``typical``: then the ball belongs to
    dataset `a` rather than to the juggling. In `b` someone naps (10 mining families, 4 held out), a thing is juggled
    (10, 4) and someone rests (60, 6), never with a ball."""
    out = []
    for share, role, n, nb, rest in (("m", "mine", 10, 10, 60), ("h", "evaluate", 8, 4, 6)):
        extra = [ball()] if typical else []
        for k in range(n):
            out += [graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [ball()], role, "a"),
                    graph(f"{share}a{k}", f"{share}A{k}", NAP + extra, role, "a"), graph(f"{share}b{k}", f"{share}B{k}", TOSS + extra, role, "a")]
        for k in range(nb):
            out += [graph(f"{share}c{k}", f"{share}C{k}", NAP, role, "b"), graph(f"{share}d{k}", f"{share}D{k}", TOSS, role, "b")]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST, role, "b") for k in range(rest)]
    return out


FIRST = [("Member", ["sk_e_1", "juggle"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1"), ("Member", ["sk_b_1", "ball"], "q1")]
SECOND = [("Member", ["sk_e_2", "juggle"], "q2"), ("Agent", ["sk_e_2", "sk_y_1"], "q2"), ("Member", ["sk_y_1", "clown"], "c1")]


def two_jugglers_corpus(clown_first: bool, bare: int = 0, kites: int = 0) -> list[dict]:
    """Two jugglings in one sentence: someone juggles and that juggling's own instance emits a ball, while a clown
    juggles too — the two written in either order (10 families a share). Someone juggles with a ball of its own (10);
    someone naps (10); a thing is juggled (10); a clown naps (10); ``bare``: someone juggles without a ball, and
    someone rests in 40 families more. ``kites``: a kite as well in the first so many families of the two jugglings."""
    out = []
    for share, role in (("m", "mine"), ("h", "evaluate")):
        for k in range(10):
            out += [graph(f"{share}j{k}", f"{share}J{k}", (SECOND + FIRST if clown_first else FIRST + SECOND) + ([KITE] if k < kites else []), role),
                    graph(f"{share}o{k}", f"{share}O{k}", JUGGLE + [ball("t1")], role),
                    graph(f"{share}n{k}", f"{share}N{k}", NAP, role), graph(f"{share}t{k}", f"{share}T{k}", TOSS, role),
                    graph(f"{share}k{k}", f"{share}K{k}", NAP + [("Member", ["sk_x_1", "clown"], "c1")], role)]
        out += [graph(f"{share}z{k}", f"{share}Z{k}", JUGGLE, role) for k in range(bare)]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST, role) for k in range(40 if bare else 0)]
    return out


def explained_corpus() -> list[dict]:
    """A clown juggles with a ball (10 mining families, 4 held out); someone naps (10, 4); a thing is juggled (10, 4); a
    clown naps (10, 4); a clown rests (60, 4). The ball goes with the juggling, which is a part of the clown's juggling in
    its second cut only."""
    clown = ("Member", ["sk_x_1", "clown"], "x1")
    out = []
    for share, role, n, rest in (("m", "mine", 10, 60), ("h", "evaluate", 4, 4)):
        for k in range(n):
            out += [graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [clown, ball()], role), graph(f"{share}a{k}", f"{share}A{k}", NAP, role),
                    graph(f"{share}b{k}", f"{share}B{k}", TOSS, role), graph(f"{share}k{k}", f"{share}K{k}", NAP + [clown], role)]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST + [clown], role) for k in range(rest)]
    return out


def apart_corpus() -> list[dict]:
    """A juggling, its juggler and the juggler a clown, from three template instances (6 families); a clown rests in 30
    families, someone rests in 6."""
    three = [("Member", ["sk_e_1", "juggle"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q2"), ("Member", ["sk_x_1", "clown"], "q3")]
    return ([graph(f"j{k}", f"J{k}", three) for k in range(6)] + [graph(f"c{k}", f"C{k}", REST + [("Member", ["sk_x_1", "clown"], "x1")])
                                                                  for k in range(30)]
            + [graph(f"f{k}", f"F{k}", REST) for k in range(6)])


def many_corpus(k: int, confirmed: bool = True, held_more: bool = False) -> list[dict]:
    """``k`` made-up activities, each with a tool of its own: someone does activity i with tool i (the doer from another
    template instance than the activity) in m families of the mining share, and a thing undergoes activity i in as many —
    m = 5, or 5 to 8 by i when not ``confirmed`` —; held out 4 and 4 (5 and 5 for an odd i when ``held_more``), the tool
    there only when ``confirmed``. 40 families of someone resting."""
    out = []
    for i in range(k):
        m = 5 if confirmed else 5 + i % 4
        doing = [("Member", ["sk_e_1", f"act{i}"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "a1"), ("Member", ["sk_t_1", f"tool{i}"], "t1")]
        done = [("Member", ["sk_e_1", f"act{i}"], "q1"), ("Theme", ["sk_e_1", "sk_y_1"], "q1")]
        for share, role, n in (("m", "mine", m), ("h", "evaluate", 4 + (held_more and i % 2))):
            for j in range(n):
                out += [graph(f"{share}d{i}_{j}", f"{share}D{i}_{j}", doing if role == "mine" or confirmed else doing[:2], role),
                        graph(f"{share}u{i}_{j}", f"{share}U{i}_{j}", done, role)]
    return out + [graph(f"f{j}", f"F{j}", REST) for j in range(40)]


def hidden_corpus(kite: bool = True) -> list[dict]:
    """Someone juggles with a ball in 24 mining families, with a kite in 9 of them and a cap in 15; someone naps in 10 and
    a thing is juggled in 10, each with the ball in 7 and the cap in 2; someone rests in 10. Held out: 6 jugglings with the
    ball, the kite in 5 of them; 6 nappings; 6 juggled things. Each part has 34 mining families. The ball has the smallest
    tail, C(31,24)/C(34,24) = 0.020, and the gain 3/34, under the run's margin; the cap the largest gain, 1/8, and the
    tail 0.0285, over the run's alpha; the kite alone passes the run's rule — the gain 15/136, the tail C(25,15)/C(34,24)
    = 0.0249. ``kite`` false: no kite."""
    out = []
    for k in range(24):
        out.append(graph(f"mpt{k}", f"mPT{k}", JUGGLE + [ball()] + ([KITE] if kite and k < 9 else []) + ([CAP] if k >= 9 else [])))
    for k in range(10):
        extra = ([ball()] if k < 7 else []) + ([CAP] if k >= 8 else [])
        out += [graph(f"ma{k}", f"mA{k}", NAP + extra), graph(f"mb{k}", f"mB{k}", TOSS + extra), graph(f"mf{k}", f"mF{k}", REST)]
    for k in range(6):
        out += [graph(f"hpt{k}", f"hPT{k}", JUGGLE + [ball()] + ([KITE] if kite and k < 5 else []), "evaluate"),
                graph(f"ha{k}", f"hA{k}", NAP, "evaluate"), graph(f"hb{k}", f"hB{k}", TOSS, "evaluate")]
    return out


def several_corpus() -> list[dict]:
    """Someone juggles with a ball and a kite (10 mining families, 5 held out); someone naps (20, 5), with the ball in 5 of
    the mining ones; a thing is juggled (10, 5), with the kite in 1 of the mining ones; someone rests (30). Both pass the
    run's rule. The kite has the smaller tail — 10 drawn from the juggling's 20 mining families, 11 with the kite:
    11/C(20,10) = 5.95e-05 — and the gain 0.45; the ball the larger gain, 0.5, and the tail C(15,10)/C(30,10) = 9.99e-05
    (10 drawn from the 30 of "someone …", 15 with the ball)."""
    out = []
    for share, role, n, nap, toss, rest in (("m", "mine", 10, 20, 10, 30), ("h", "evaluate", 5, 5, 5, 0)):
        out += [graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [ball(), KITE], role) for k in range(n)]
        out += [graph(f"{share}a{k}", f"{share}A{k}", NAP + ([ball()] if role == "mine" and k < 5 else []), role) for k in range(nap)]
        out += [graph(f"{share}b{k}", f"{share}B{k}", TOSS + ([KITE] if role == "mine" and k < 1 else []), role) for k in range(toss)]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST, role) for k in range(rest)]
    return out


def tied_corpus(kite_tossed: bool) -> list[dict]:
    """Someone juggles with a ball and a kite (20 mining families, 5 held out); someone naps (80, 5), with both in 60 of
    the mining ones; a thing is juggled (4, 5), in one mining family with the ball — with the kite when ``kite_tossed``;
    someone rests (30). Against "someone …" (both in 80 of its 100) the two have one tail, C(80,20)/C(100,20) = 0.0066,
    the largest of each; against the juggling the one juggled once has the rate 21/24, the other 20/24: the gains 1/8
    and 1/6."""
    out = []
    once = KITE if kite_tossed else ball()
    for share, role, n, nap, toss, rest in (("m", "mine", 20, 80, 4, 30), ("h", "evaluate", 5, 5, 5, 0)):
        out += [graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [ball(), KITE], role) for k in range(n)]
        out += [graph(f"{share}a{k}", f"{share}A{k}", NAP + ([ball(), KITE] if role == "mine" and k < 60 else []), role) for k in range(nap)]
        out += [graph(f"{share}b{k}", f"{share}B{k}", TOSS + ([once] if role == "mine" and k < 1 else []), role) for k in range(toss)]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST, role) for k in range(rest)]
    return out


def scene_corpus(mining: tuple, held: tuple, balls: int = 0) -> list[dict]:
    """``mining`` / ``held``: the families of the share where someone juggles with a ball, someone naps, a thing is
    juggled and someone rests; ``balls``: the mining families of the napping and of the juggled thing with a ball too."""
    out = []
    for share, role, (pt, nap, toss, rest) in (("m", "mine", mining), ("h", "evaluate", held)):
        out += [graph(f"{share}pt{k}", f"{share}PT{k}", JUGGLE + [ball()], role) for k in range(pt)]
        out += [graph(f"{share}a{k}", f"{share}A{k}", NAP + ([ball()] if role == "mine" and k < balls else []), role) for k in range(nap)]
        out += [graph(f"{share}b{k}", f"{share}B{k}", TOSS + ([ball()] if role == "mine" and k < balls else []), role) for k in range(toss)]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST, role) for k in range(rest)]
    return out


CLOWN = ("Member", ["sk_x_1", "clown"], "c1")
CLOWN_TOSS = [("Agent", ["sk_e_1", "sk_x_1"], "q1"), ("Member", ["sk_e_1", "juggle"], "q1"), CLOWN, ("Theme", ["sk_e_1", "sk_y_1"], "q1"),
              ball()]                                                     # a clown juggles a thing, with a ball
CARRIER = [("Member", ["sk_e_1", "carry"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1"), ("Theme", ["sk_e_1", "sk_y_1"], "q1")]
TOSSER = "|Agent($e1,$x1)|asserted & |Member($e1,juggle)|asserted & |Theme($e1,$x2)|asserted"


def capped_corpus(tosses: int = 10, clowns: tuple = (10, 10)) -> list[dict]:
    """Someone juggles a thing, with a ball (10 families a share), a clown in the first ``clowns`` of them on the mining
    and on the held-out share. With at most 3 atom sets at one size the miner stops before the pair "a thing is juggled"
    in a sentence with the clown, and still finds "someone juggles a thing" there. A thing is juggled in ``tosses``
    families a share, with the ball in 8; a clown juggles (10); someone carries a thing (10); someone rests (40 mining
    families)."""
    out = []
    plain = [a for a in CLOWN_TOSS if a is not CLOWN]
    for share, role, rest, n in (("m", "mine", 40, clowns[0]), ("h", "evaluate", 0, clowns[1])):
        out += [graph(f"{share}c{k}", f"{share}C{k}", CLOWN_TOSS if k < n else plain, role) for k in range(10)]
        out += [graph(f"{share}b{k}", f"{share}B{k}", TOSS + ([ball()] if k < 8 else []), role) for k in range(tosses)]
        out += [graph(f"{share}j{k}", f"{share}J{k}", JUGGLE + [CLOWN], role) for k in range(10)]
        out += [graph(f"{share}k{k}", f"{share}K{k}", CARRIER, role) for k in range(10)]
        out += [graph(f"{share}f{k}", f"{share}F{k}", REST, role) for k in range(rest)]
    return out


def section(text: str, head: str, view: str = "lexicalized") -> str:
    """The lines of a page between a heading and the next one of its level or above, from the view's block on."""
    start = text.index(head)
    depth = len(head.split(" ")[0])
    later = [m.start() for m in re.finditer(r"\n(#+) ", text[start + len(head):]) if len(m.group(1)) <= depth]
    body = text[start:start + len(head) + later[0] if later else len(text)]
    return body[body.index(f"**{view}**"):] if f"**{view}**" in body else body


def row_ids(text: str, prefix: str = "| mutual-information-") -> list[str]:
    return [line.split(" | ")[0][2:] for line in text.splitlines() if line.startswith(prefix)]


def run(graphs: list[dict], **params) -> dict:
    return MI.run("toy", MI.params_of(**params), graphs=graphs, write=False, **QUIET)


def record(res: dict, pattern: str, view: str = "lexicalized") -> dict:
    return next(r for r in res["views"][view]["records"] if P.SEP.join(r["pattern"]["atoms"]) == pattern)


def pair(res: dict, a: str, b: str, view: str = "lexicalized") -> dict:
    a, b = min(a, b), max(a, b)
    return next(p for p in res["views"][view]["pairs"] if (p["a"], p["b"]) == (a, b))


def part(share: dict, unit: str) -> dict:
    return next(q for q in share["parts"] if q["part"] == unit)


# ---------------------------------------------------------------------------------------------- the arithmetic

class ArithmeticTests(unittest.TestCase):
    def test_pmi_and_minus_infinity(self):
        self.assertAlmostEqual(MI.pmi(10, 60, 20, 20), math.log2(1.5))
        self.assertAlmostEqual(MI.pmi(12, 760, 21, 60), 2.8556, places=4)       # log2(9120 / 1260)
        self.assertIsNone(MI.pmi(0, 60, 20, 20))                                 # never together: minus infinity
        self.assertEqual(MI.sign(5, 60, 20, 15), "none")                         # 300 = 300: a pmi of exactly zero
        self.assertEqual(MI.sign(0, 60, 20, 15), "negative")

    def test_the_score_within_datasets(self):
        # 20 families together, 40 · 40 / 60 expected within the one dataset both live in: log2(0.75), negative
        value, way = MI.within(20, Fraction(40 * 40, 60))
        self.assertAlmostEqual(value, math.log2(0.75))
        self.assertEqual(way, "negative")
        self.assertEqual(MI.within(20, Fraction(20)), (0.0, "none"))              # exactly as expected: zero, decided exactly
        self.assertEqual(MI.within(0, Fraction(3)), (None, "negative"))           # never together

    def test_a_tail_by_hand(self):
        # one dataset: 3 families drawn from 60, 20 of them with the target; all 3 with it: C(20,3) / C(60,3)
        self.assertEqual(MI.tail_of(((60, 20, 3),), 3), Fraction(1140, 34220))
        self.assertEqual(MI.tail_of(((60, 20, 3),), 2), Fraction(190 * 40 + 1140, 34220))
        self.assertEqual(MI.tail_of(((60, 20, 3),), 0), 1)
        # two datasets: 2 drawn from 4 with 2 marked (weights 1, 4, 1 over 6) and 2 from 5 with 3 marked (1, 6, 3 over 10):
        # the sum has the weights 1, 10, 28, 18, 3 over 60, and 3 or more has (18 + 3) / 60
        self.assertEqual(MI.distribution(((4, 2, 2), (5, 3, 2))), (0, (1, 10, 28, 18, 3), 60))
        self.assertEqual(MI.tail_of(((4, 2, 2), (5, 3, 2)), 3), Fraction(21, 60))
        self.assertEqual(MI.tail_of(((4, 2, 2), (5, 3, 2)), 1), Fraction(59, 60))
        self.assertEqual(MI.tail_of(((4, 2, 2), (5, 3, 2)), 5), 0)
        # the draws: the pattern's families of each dataset where it stands, out of the part's, with the target
        self.assertEqual(MI.draws((3, 0, 2), (60, 7, 4), (20, 1, 2)), ((60, 20, 3), (4, 2, 2)))

    def test_a_tail_equal_to_alpha_passes(self):
        tail = MI.tail_of(((6, 3, 3),), 3)                                        # 3 of 3 drawn from 6 with 3 marked
        self.assertEqual(tail, Fraction(1, 20))
        self.assertEqual((MI.alpha_of(0.90), MI.alpha_of(0.95)), (Fraction(1, 20), Fraction(1, 40)))
        self.assertFalse(tail <= (1 - 0.90) / 2)                                  # in floats the alpha is 0.04999…
        self.assertTrue(MI.passes(Fraction(1, 2), tail, MI.exact(0.10), MI.alpha_of(0.90)))
        self.assertFalse(MI.passes(Fraction(1, 2), tail, MI.exact(0.10), MI.alpha_of(0.95)))
        gain = Fraction(3, 5) - Fraction(1, 2)                                    # a gain equal to the margin passes
        self.assertTrue(MI.passes(gain, tail, MI.exact(0.10), MI.alpha_of(0.90)))
        self.assertTrue(MI.gain_reaches(3, 5, Fraction(1, 2), MI.exact(0.10)))
        self.assertFalse(MI.gain_reaches(3, 5, Fraction(51, 100), MI.exact(0.10)))

    def test_the_standard_rate_by_hand(self):
        # the pattern: 6 families in one dataset, 2 in another; the part: 9 of its 12 there with the target, 4 of its 20
        # here: 6/8 · 9/12 + 2/8 · 4/20 = 49/80 — where its rate over the whole share is 13/32
        self.assertEqual(MI.standard((6, 2), (12, 20), (9, 4)), Fraction(49, 80))
        self.assertEqual(MI.standard((6, 0), (12, 20), (9, 4)), Fraction(3, 4))   # a dataset without the pattern weighs nothing
        self.assertIsNone(MI.standard((0, 0), (12, 20), (9, 4)))
        # the pattern with the target in all 8: the gain 1 − 49/80; the tail all 6 of 12 with 9 marked and both of 20 with 4
        # marked: C(9,6)/C(12,6) · C(4,2)/C(20,2) = 84/924 · 6/190
        gain, tail, rows = MI.judged((6, 2), (6, 2), [((12, 20), (9, 4))])
        self.assertEqual((gain, tail), (Fraction(31, 80), Fraction(84, 924) * Fraction(6, 190)))
        self.assertEqual(rows, [(Fraction(49, 80), tail)])

    def test_luck_by_hand(self):
        # 6 held-out families drawn from the best part's 12, 6 of them with the target: k = 6 has 1/924, k = 5 has 36/924.
        # At level 0.90 (a tail of at most 1/20) the tail lets k >= 5 pass (37/924), the margin 0.1 k >= 4 (4/6 − 1/2):
        # luck 37/924. The margin 0.4 needs k = 6 (5/6 − 1/2 < 0.4), and so does the level 0.95 (37/924 > 1/40): 1/924.
        part_ = [("X", (12,), (6,))]
        self.assertEqual(MI.luck_of((6,), (6,), part_, MI.exact(0.1), MI.alpha_of(0.90)), Fraction(37, 924))
        self.assertEqual(MI.luck_of((6,), (6,), part_, MI.exact(0.4), MI.alpha_of(0.90)), Fraction(1, 924))
        self.assertEqual(MI.luck_of((6,), (6,), part_, MI.exact(0.1), MI.alpha_of(0.95)), Fraction(1, 924))
        # a part of 8 families, 4 with the target, has the same standard rate: X has more families and gives the draws (6 of
        # 8 drawn could never hold 5 with the target, so the other way the luck would be 0); its own tail lets k >= 5 pass
        two = [("Z", (8,), (4,))] + part_
        self.assertEqual(MI.luck_of((6,), (6,), two, MI.exact(0.1), MI.alpha_of(0.90)), Fraction(37, 924))
        self.assertIsNone(MI.luck_of((0,), (0,), part_, MI.exact(0.1), MI.alpha_of(0.90)))
        # 3 drawn from 6 with 3 marked: k = 3 has a tail of 1/20, exactly the alpha at level 0.90, and passes
        self.assertEqual(MI.luck_of((3,), (3,), [("X", (6,), (3,))], MI.exact(0.1), MI.alpha_of(0.90)), Fraction(1, 20))
        # a part with a smaller standard rate (2 of 12): the draws come from X, the larger (from it k could not pass: 0)
        self.assertEqual(MI.luck_of((6,), (6,), [("Y", (12,), (2,))] + part_, MI.exact(0.1), MI.alpha_of(0.90)), Fraction(37, 924))
        # equal standard rates (1/2) and families (12), two datasets: the smaller part gives the draws. Drawn 1 and 3 from A's
        # 4 (2 marked) and 8 (4 marked), all four hold the target with 1/2 · 4/56 = 1/28; from B's 6 (3) and 6 (3), 1/2 · 1/20
        tied = [("B", (6, 6), (3, 3)), ("A", (4, 8), (2, 4))]
        self.assertEqual(MI.luck_of((1, 3), (1, 3), tied, MI.exact(0.1), MI.alpha_of(0.90)), Fraction(1, 28))
        # 30 held-out families drawn from 40 with 36 marked: at k = 30 the gain 1 − 9/10 equals the margin and passes; the
        # tail C(36,30)/C(40,30) is at most 1/40 there and not at k = 29
        self.assertEqual(MI.luck_of((30,), (30,), [("X", (40,), (36,))], MI.exact(0.1), MI.alpha_of(0.95)),
                         Fraction(math.comb(36, 30), math.comb(40, 30)))

    def test_the_order_of_passing_targets(self):
        keys = [MI.target_key(False, Fraction(1, 100), Fraction(1, 2), "z"), MI.target_key(False, Fraction(1, 50), Fraction(9, 10), "a"),
                MI.target_key(False, Fraction(1, 100), Fraction(3, 5), "z"), MI.target_key(False, Fraction(1, 100), Fraction(1, 2), "a"),
                MI.target_key(True, Fraction(1, 1000), Fraction(9, 10), "a")]
        # those that pass the run's own rule, then the tail, then the larger gain, then the unit
        self.assertEqual(sorted(keys), [keys[2], keys[3], keys[0], keys[1], keys[4]])

    def test_percentile_positions(self):
        self.assertEqual(MI.positions(1000, 0.95), (25, 974))
        self.assertEqual(MI.positions(1000, 0.90), (50, 949))                    # not 49: (1 − 0.9) / 2 · 1000 in floats

    def test_the_bootstrap_counts_a_family_by_its_multiplicity(self):
        boot = MI.Bootstrap(5, 50, 7, 0.95)
        one, two = boot.counts([0]), boot.counts([0, 3])
        self.assertEqual(len(one), 50)
        self.assertTrue(all(a <= b for a, b in zip(one, two)))
        self.assertEqual(sum(boot.counts(range(5))), 5 * 50)                    # every resample draws N families
        self.assertEqual(list(MI.Bootstrap(5, 50, 7, 0.95).counts([0, 3])), list(two))   # the seed fixes the resamples


class ParamsTests(unittest.TestCase):
    def test_a_value_the_step_cannot_use_is_refused_by_name(self):
        for bad, name in ((dict(bootstrap=0), "bootstrap"), (dict(level=1.0), "level"), (dict(level=0), "level"),
                          (dict(margin=-0.05), "margin"), (dict(exclusion_expected=0), "exclusion_expected"),
                          (dict(views=["lexicalized", "tree"]), "views"), (dict(probe_min_families=0), "probe_min_families"),
                          (dict(probe_min_held_out=0), "probe_min_held_out"), (dict(min_target_families=0), "min_target_families"),
                          (dict(keep=-1), "keep")):
            with self.assertRaises(ValueError) as said:
                MI.params_of(**bad)
            self.assertTrue(str(said.exception).startswith(name + ":"), str(said.exception))
        ok = MI.params_of(bootstrap=1, level=0.5, margin=0, exclusion_expected=0.1, probe_min_families=1, probe_min_held_out=1,
                          min_target_families=1, keep=0)                                         # the edges allowed
        self.assertEqual((ok["bootstrap"], ok["margin"], ok["probe_min_held_out"], ok["keep"]), (1, 0, 1, 0))

    def test_a_view_named_twice_is_taken_once(self):
        self.assertEqual(MI.params_of(views=["shape", "lexicalized", "shape"])["views"], ["shape", "lexicalized"])

    def test_the_command_refuses_a_bad_value(self):
        with contextlib.redirect_stderr(io.StringIO()) as said:
            self.assertEqual(M.main(["mutual_information", "--run", "toy", "--level", "1.5"]), 2)
        self.assertIn("level", said.getvalue())


# --------------------------------------------------------------------------------------------------- the cuts

class CutTests(unittest.TestCase):
    def test_a_path_is_cut_between_neighbours_only(self):
        path = ["|Near($x1,$x2)|asserted", "|Near($x2,$x3)|asserted", "|Near($x3,$x4)|asserted", "|Near($x4,$x5)|asserted"]
        self.assertEqual(MI.cuts_of(path), [((0,), (1, 2, 3)), ((0, 1), (2, 3)), ((0, 1, 2), (3,))])

    def test_a_star_is_cut_at_its_leaves(self):
        star = ["|Between($x1,$x2,$x3)|asserted", "|Member($x1,cat)|asserted", "|Member($x2,hat)|asserted", "|Member($x3,mat)|asserted"]
        cuts = MI.cuts_of(star)
        self.assertEqual(cuts, [((1,), (0, 2, 3)), ((2,), (0, 1, 3)), ((0, 1, 2), (3,))])        # each leaf alone, once
        for a, b in cuts:                                                         # only connected parts
            self.assertTrue(MI.connected([star[i] for i in a]) and MI.connected([star[i] for i in b]))

    def test_each_split_once_and_a_class_variable_does_not_connect(self):
        triangle = ["|Near($x1,$x2)|asserted", "|Near($x2,$x3)|asserted", "|Near($x3,$x1)|asserted"]
        cuts = MI.cuts_of(triangle)
        self.assertEqual(len(cuts), 3)                                           # 2^(3−1) − 1, every one connected
        self.assertEqual(len({frozenset((a, b)) for a, b in cuts}), 3)
        self.assertFalse(MI.connected(["|Member($x1,$c1)|asserted", "|Member($x2,$c1)|asserted"]))
        self.assertEqual(MI.cuts_of(["|Member($x1,cat)|asserted"]), [])

    def test_same_pattern_and_the_shared_variables(self):
        res = run(label_corpus(), views=["lexicalized"], bootstrap=200)
        twice = record(res, "|Agent($e1,$x1)|asserted & |Agent($e2,$x1)|asserted")      # one dancer who also sings
        cut = twice["cuts"][0]
        self.assertTrue(cut["same_pattern"])
        self.assertEqual((cut["a"]["pattern"], cut["b"]["pattern"]), ("|Agent($e1,$x1)|asserted",) * 2)
        self.assertEqual(cut["shared"], ["$x1"])
        self.assertEqual(cut["where"], "apart")                                  # two events, two instances
        larger = [r for r in res["views"]["lexicalized"]["records"] if r["pattern"]["size"] >= 3]
        self.assertTrue(any(r["pattern"]["size"] == 4 for r in larger))
        for r in larger:                                                         # the alignment: what both parts hold
            atoms = r["pattern"]["atoms"]
            for c in r["cuts"]:
                va = {v for i in c["a"]["atoms"] for v in P.variables(atoms[i])}
                vb = {v for i in c["b"]["atoms"] for v in P.variables(atoms[i])}
                self.assertEqual(set(c["shared"]), {v for v in va & vb if v[1] != "c"})
                self.assertTrue(c["shared"])                                     # connected parts of a connected pattern meet

    def test_the_classes_both_parts_hold(self):
        twice = [("Member", ["sk_e_1", "juggle"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1"),
                 ("Member", ["sk_e_2", "juggle"], "q2"), ("Agent", ["sk_e_2", "sk_x_1"], "q2")]     # one person juggles twice
        res = run([graph(f"j{k}", f"J{k}", twice) for k in range(4)] + [graph(f"n{k}", f"N{k}", NAP) for k in range(4)],
                  views=["shape"], bootstrap=50)
        r = next(x for x in res["views"]["shape"]["records"] if x["pattern"]["size"] == 4)
        cut = next(c for c in r["cuts"] if c["same_pattern"])                    # each juggling with its juggler
        self.assertEqual((cut["shared"], cut["shared_classes"]), (["$x1"], ["$c1"]))

    def test_the_cuts_of_a_record_are_ranked(self):
        res = run(label_corpus() + apart_corpus(), views=["lexicalized"], bootstrap=200)
        moved = 0
        for r in res["views"]["lexicalized"]["records"]:
            keys = [MI._cut_order(c) for c in r["cuts"]]
            self.assertEqual(keys, sorted(keys))
            listed = [frozenset((a, b)) for a, b in MI.cuts_of(r["pattern"]["atoms"])]
            moved += [frozenset((tuple(c["a"]["atoms"]), tuple(c["b"]["atoms"]))) for c in r["cuts"]] != listed
        self.assertGreater(moved, 0)                                             # the ranking moved some cuts

    def test_a_cut_s_parts_and_its_held_out_score(self):
        res = run(probe_corpus(), views=["lexicalized"])
        cut = record(res, PATTERN)["cuts"][0]
        self.assertEqual((cut["a"]["families"], cut["b"]["families"]), (20, 20))
        self.assertEqual((cut["a"]["held_out"], cut["b"]["held_out"]), (16, 16))   # 8 juggle and 8 nap; 8 juggle and 8 toss
        self.assertEqual(res["views"]["lexicalized"]["N_held"], 30)
        self.assertAlmostEqual(cut["held_out"]["pmi"], math.log2(8 * 30 / (16 * 16)), places=6)

    def test_a_cut_s_exclusion_reads_the_upper_end(self):
        cut = record(run(dataset_corpus(False), views=["lexicalized"]), PATTERN)["cuts"][0]
        lo, hi = cut["interval"]
        self.assertTrue(lo is None or lo < 0)
        self.assertGreater(hi, 0)
        self.assertFalse(cut["exclusion"])


# ------------------------------------------------------------------------------------------------ the counting

class CountingTests(unittest.TestCase):
    def setUp(self):
        self.res = run(probe_corpus(), views=["lexicalized"])
        self.exc = run(exclusion_corpus(), views=["lexicalized"])

    def test_a_family_counts_once(self):
        r = record(self.res, PATTERN)
        self.assertEqual(r["support"]["families"], 10)                            # family mPT0 has two sentences
        self.assertEqual(r["support"]["sentences"], 11)
        self.assertEqual(r["support"]["held_out"], {"families": 8, "sentences": 9, "datasets": {"toy": 8}})
        self.assertEqual(r["support"]["roles"], {"evaluate": 8, "mine": 10})
        self.assertEqual(r["support"]["datasets"], {"toy": 10})
        cut = r["cuts"][0]
        self.assertAlmostEqual(cut["pmi"], math.log2(10 * 60 / (20 * 20)), places=6)
        self.assertEqual(self.res["views"]["lexicalized"]["N"], 60)
        self.assertEqual(pair(self.res, AGENT, JUGGLING)["support"]["families"], 10)

    def test_two_units_in_different_sentences_of_a_family_are_not_together(self):
        p = pair(self.exc, SINGING, DANCING)
        self.assertEqual(p["support"]["families"], 0)                            # never in one sentence …
        self.assertEqual(p["support"]["across"], 4)                              # … though families 16 to 19 hold both
        self.assertEqual((p["support"]["a"], p["support"]["b"]), (20, 20))
        self.assertIsNone(p["pmi"])
        self.assertEqual(p["interval"], [None, None])
        agent = pair(self.exc, AGENT, SINGING)
        self.assertEqual(agent["support"]["families"], 20)                       # family 16 holds two agents: counted once
        self.assertEqual(agent["support"]["across"], 0)                          # together wherever both stand
        self.assertEqual((agent["support"]["a"], agent["support"]["b"]), (40, 20))

    def test_a_pair_s_held_out_score(self):
        p = pair(self.res, AGENT, JUGGLING)
        self.assertEqual(p["support"]["held_out"], {"families": 8, "a": 16, "b": 16})
        self.assertAlmostEqual(p["held_out_pmi"], math.log2(8 * 30 / (16 * 16)), places=6)   # over the 30 held-out families

    def test_the_evidence_and_the_sample(self):
        r = record(self.res, PATTERN)
        self.assertEqual(r["evidence"]["instances"], {"one": 11, "several": 0})  # one instance emits both atoms
        want = sorted((f"mPT{k}" for k in range(10)), key=lambda f: (S._rank(f), f))[:2]
        self.assertEqual([m["family"] for m in r["matches"]], want)              # the smallest family hashes, as §5.1


# -------------------------------------------------------------------------------------------------- the labels

class LabelTests(unittest.TestCase):
    def setUp(self):
        self.res = run(label_corpus(), views=["lexicalized", "shape"], bootstrap=200)

    def test_where_the_parts_come_from(self):
        where = {v: record(self.res, f"|Agent($e1,$x1)|asserted & |Member($e1,{v})|asserted")["cuts"][0] for v in ("run", "walk", "hop")}
        self.assertEqual(where["run"]["where"], "one")
        self.assertEqual(where["run"]["instances"], {"shared": 4, "apart": 0})
        self.assertEqual(where["walk"]["where"], "apart")
        self.assertEqual(where["hop"]["where"], "mixed")
        self.assertEqual(where["hop"]["instances"], {"shared": 2, "apart": 2})

    def test_the_derived_rule_flag(self):
        wave = record(self.res, "|Agent($e1,$x1)|asserted & |Member($e1,wave)|asserted")
        run_ = record(self.res, "|Agent($e1,$x1)|asserted & |Member($e1,run)|asserted")
        self.assertEqual((wave["evidence"]["derived_rule"], run_["evidence"]["derived_rule"]), (4, 0))
        self.assertEqual(wave["evidence"]["templates"], {"distribution + toy": 4})

    def test_nothing_is_dropped(self):
        for view in ("lexicalized", "shape"):
            v = self.res["views"][view]
            frequent = sum(lv["frequent"] for lv in v["miner"]["levels"])
            self.assertEqual(len(v["records"]), frequent)                        # a record a frequent pattern
            self.assertEqual(v["patterns"], frequent)
            self.assertEqual(sum(len(r["cuts"]) for r in v["records"]), sum(len(MI.cuts_of(r["pattern"]["atoms"])) for r in v["records"]))
            self.assertEqual(v["cuts"]["all"], sum(len(r["cuts"]) for r in v["records"]))
            self.assertEqual(v["cuts"]["not_scored"], 0)
            negative = [c for r in v["records"] for c in r["cuts"] if c["association"] == "negative"]
            self.assertEqual(len(negative), v["cuts"]["by_association"]["negative"])     # kept, labelled

    def test_match_classes_as_in_freq_pattern(self):
        lex = S.run("toy", P.params_of(), graphs=label_corpus(), write=False, tests="none", log=lambda *_: None)["views"]["lexicalized"]["records"]
        ours = {P.SEP.join(r["pattern"]["atoms"]): r for r in self.res["views"]["lexicalized"]["records"]}
        ids = {c["id"]: P.SEP.join(c["pattern"]["atoms"]) for c in lex}
        for c in lex:
            mine = ours[P.SEP.join(c["pattern"]["atoms"])]
            self.assertEqual(mine["id"].split("-")[-1], c["id"].split("-")[-1])          # numbered as §5.1 numbers
            self.assertEqual(ids[c["pattern"]["match_class"]["largest"]],
                             next(P.SEP.join(r["pattern"]["atoms"]) for r in ours.values() if r["id"] == mine["pattern"]["match_class"]["largest"]))

    def test_a_pair_in_exactly_min_families_is_recorded(self):
        p = pair(self.res, DANCING, SINGING)                                     # the singing dancer: 3 families
        self.assertEqual((p["support"]["families"], self.res["patterns"]["min_families"]), (3, 3))

    @staticmethod
    def counted(cuts: list[tuple]) -> dict:
        """The report's strongest over records of one cut each: ``(pmi, where, through a derived rule)``."""
        counts = MI.Counts(MI.params_of())
        tests = {MI.TEST[r]: MI.not_probed(r) for r in MI.READINGS}
        for pmi, where, derived in cuts:
            cut = {"scored": True, "where": where, "association": "positive", "interval": [None, None], "exclusion": False,
                   "pmi": pmi, "a": {"pattern": "a", "atoms": [0]}, "b": {"pattern": "b", "atoms": [1]}}
            counts.add({"evidence": {"derived_rule": int(derived)}, "support": {"families": 9}, "pattern": {"atoms": ["x", "y"]},
                        "cuts": [cut], "tests": tests})
        return counts.result(0)["strongest"]

    def test_the_strongest_in_the_classes_of_how_many(self):
        top = self.counted([(1.5, "mixed", True), (1.5, "apart", True), (1.5, "apart", False), (1.5, "one", False)])["100"]
        self.assertEqual(top, {"pmi": 1.5, "cuts": 4, "one": 1, "apart_derived_rule": 1, "apart": 1, "mixed": 1})   # mixed with the rule too

    def test_a_tie_at_the_place_is_counted_whole(self):
        # 90 cuts above, then 60 tied at the 100th place's pmi across two classes: all 150 reach it; 500 is more than the pool
        cuts = [(3.0, "one", False)] * 90 + [(2.0, "one", False)] * 30 + [(2.0, "apart", True)] * 30 + [(1.0, "apart", False)] * 5
        top = self.counted(cuts)
        self.assertEqual(top["100"], {"pmi": 2.0, "cuts": 150, "one": 120, "apart_derived_rule": 30, "apart": 0, "mixed": 0})
        self.assertEqual(top["500"], {"pmi": 1.0, "cuts": 155, "one": 120, "apart_derived_rule": 30, "apart": 5, "mixed": 0})
        self.assertEqual(top["among"], 155)
        self.assertEqual(self.counted([])["100"], {"pmi": None, "cuts": 0, "one": 0, "apart_derived_rule": 0, "apart": 0, "mixed": 0})


# ------------------------------------------------------------------------------------------------ the interval

class IntervalTests(unittest.TestCase):
    def test_deterministic_for_a_seed_and_another_seed_changes_it(self):
        one = run(probe_corpus(), views=["lexicalized"], seed=1)
        again = run(probe_corpus(), views=["lexicalized"], seed=1)
        other = run(probe_corpus(), views=["lexicalized"], seed=2)
        cuts = lambda res: [c["interval"] for r in res["views"]["lexicalized"]["records"] for c in r["cuts"]]   # noqa: E731
        self.assertEqual(cuts(one), cuts(again))
        self.assertNotEqual(cuts(one), cuts(other))
        self.assertEqual([p["interval"] for p in one["views"]["lexicalized"]["pairs"]], [p["interval"] for p in again["views"]["lexicalized"]["pairs"]])

    def test_the_score_lies_in_its_interval(self):
        res = run(probe_corpus(), views=["lexicalized"])
        checked = 0
        for r in res["views"]["lexicalized"]["records"]:
            for c in r["cuts"]:
                lo, hi = c["interval"]
                if lo is not None:
                    self.assertLessEqual(lo, c["pmi"] + 1e-9)
                    checked += 1
                if hi is not None:
                    self.assertLessEqual(c["pmi"], hi + 1e-9)
        self.assertGreater(checked, 3)

    def test_a_pair_in_very_few_families_has_no_lower_bound_and_ranks_last(self):
        res = run(label_corpus(), views=["lexicalized"])
        twice = record(res, "|Agent($e1,$x1)|asserted & |Agent($e2,$x1)|asserted")    # 3 of 19 families
        self.assertEqual(twice["support"]["families"], 3)
        self.assertIsNone(twice["cuts"][0]["interval"][0])
        self.assertIsNotNone(twice["cuts"][0]["interval"][1])
        keys = [MI.rank_key(None, 4.0, 3, "a"), MI.rank_key(0.2, 0.5, 10, "b"), MI.rank_key(1.0, 1.0, 4, "c")]
        self.assertEqual(sorted(keys), [keys[2], keys[1], keys[0]])                  # by the lower bound, minus infinity last


# ------------------------------------------------------------------------------------------------ the datasets

class WithinTests(unittest.TestCase):
    """The score against the chance within datasets, beside every score."""

    def setUp(self):
        self.res = run(within_corpus(), views=["lexicalized"])

    def test_two_units_of_one_dataset(self):
        r = record(self.res, PATTERN)
        cut = r["cuts"][0]
        # both parts live in dataset a only (60 of the 120 mining families): the score within datasets is the score less
        # log2(120 / 60), one bit — log2(1.5) − 1 = log2(0.75)
        self.assertAlmostEqual(cut["pmi"], math.log2(1.5), places=6)
        self.assertAlmostEqual(cut["pmi_within"], math.log2(0.75), places=6)
        self.assertEqual((r["support"]["datasets"], r["support"]["held_out"]["datasets"]), ({"a": 20}, {"a": 4}))
        p = pair(self.res, AGENT, JUGGLING)
        self.assertEqual((p["support"]["expected"], p["support"]["expected_within"]), (13.3333, 26.6667))   # 1600/120, 1600/60
        self.assertAlmostEqual(p["pmi_within"], math.log2(0.75), places=6)
        self.assertEqual(self.res["corpus"]["datasets"], {"a": {"mining": 60, "held_out": 4}, "b": {"mining": 60, "held_out": 4}})

    def test_a_positive_score_not_above_the_chance_within_datasets(self):
        v = self.res["views"]["lexicalized"]
        rest = record(self.res, "|Experiencer($e1,$x1)|asserted & |Member($e1,rest)|asserted")["cuts"][0]
        self.assertEqual((rest["association"], rest["pmi_within"]), ("positive", 0.0))     # one bit over the share, none within
        # the juggling (log2 1.5, within log2 0.75) and the resting are counted; the napping (log2 3, within log2 1.5) not
        self.assertEqual(v["cuts"]["positive_not_within"], 2)
        self.assertEqual(v["sentence_pairs"]["positive_not_within"], 2)

    def test_two_units_of_two_datasets_stay_apart_by_their_datasets_alone(self):
        v = self.res["views"]["lexicalized"]
        cross = pair(self.res, NAPPING, RESTING)                                 # 20 · 60 / 120 = 10 expected, none within
        one = pair(self.res, NAPPING, JUGGLING)                                  # 20 · 40 / 120 = 6.7 expected, 13.3 within
        self.assertTrue(cross["exclusion"] and one["exclusion"])
        self.assertEqual((cross["support"]["expected"], cross["support"]["expected_within"]), (10.0, 0.0))
        self.assertEqual((one["support"]["expected"], one["support"]["expected_within"]), (6.6667, 13.3333))
        self.assertIsNone(cross["pmi_within"])
        self.assertEqual(v["sentence_pairs"]["exclusion_within_below"], 8)      # each of the 4 units of a with each of the 2 of b
        # those 8 meet as often as the datasets expect (never: nothing expected); the 2 pairs of dataset a less often
        self.assertEqual(v["sentence_pairs"]["exclusion_not_below_within"], 8)
        rows = row_ids(section(self.res["page"], "## Exclusion candidates"), "| mutual-information-pair-")
        self.assertLess(rows.index(one["id"]), rows.index(cross["id"]))         # less expected over the share, listed first
        # between two pairs that never meet and that the datasets expect nowhere together, the one chance expects in more
        # families over the share first: the agent (40 families) with the resting before the napping (20) with it
        agent = pair(self.res, AGENT, RESTING)
        self.assertEqual((agent["support"]["expected"], agent["support"]["expected_within"], cross["support"]["expected"]), (20.0, 0.0, 10.0))
        self.assertLess(rows.index(agent["id"]), rows.index(cross["id"]))

    def test_a_corpus_without_datasets(self):
        res = run(probe_corpus(dataset=None), views=["lexicalized"])
        v = res["views"]["lexicalized"]
        for r in v["records"]:
            for c in r["cuts"]:
                self.assertEqual(c["pmi_within"], c["pmi"])
        for p in v["pairs"]:
            self.assertEqual((p["pmi_within"], p["support"]["expected_within"]), (p["pmi"], p["support"]["expected"]))
        self.assertEqual(list(res["corpus"]["datasets"]), ["-"])
        self.assertEqual(v["cuts"]["positive_not_within"], 0)
        self.assertIn("The corpus has one dataset (`-`): the score against the chance within datasets (*within*) equals the score.",
                      res["page"])

    def test_a_family_of_two_datasets_is_refused(self):
        with self.assertRaises(ValueError) as said:
            run(probe_corpus() + [graph("mpt0c", "mPT0", JUGGLE, "mine", "other")], views=["lexicalized"])
        self.assertIn("mPT0", str(said.exception))

    def test_a_dataset_named_as_the_sentences_without_one_are(self):
        with self.assertRaises(ValueError) as said:                             # the two would merge into one dataset
            run(probe_corpus(dataset=None) + [graph("x0", "X0", NAP, "mine", "-")], views=["lexicalized"])
        self.assertIn('a dataset is named "-"', str(said.exception))
        self.assertIn("sentences have no dataset", str(said.exception))
        res = run(probe_corpus(dataset=7), views=["lexicalized"])               # a name read as the string it is written as
        self.assertEqual(list(res["corpus"]["datasets"]), ["7"])
        self.assertEqual(record(res, PATTERN)["support"]["datasets"], {"7": 10})

    def test_a_candidate_expected_within_datasets_in_exactly_the_threshold(self):
        sing = [("Member", ["sk_e_1", "sing"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1")]
        dance = [("Member", ["sk_e_1", "dance"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1")]
        res = run([graph(f"s{k}", f"S{k}", sing) for k in range(10)] + [graph(f"d{k}", f"D{k}", dance) for k in range(10)],
                  views=["lexicalized"])
        p = pair(res, SINGING, DANCING)                                         # 10 · 10 / 20: 5 expected, never together
        self.assertEqual((p["exclusion"], p["support"]["expected_within"]), (True, 5.0))
        sp = res["views"]["lexicalized"]["sentence_pairs"]
        self.assertEqual((sp["exclusion"], sp["exclusion_within_below"], sp["exclusion_not_below_within"]), (1, 0, 0))

    def test_the_page(self):
        page = self.res["page"]
        self.assertIn("The corpus mixes 2 datasets (`a` with 60 mining families, `b` with 60 mining families)", page)
        self.assertIn("by at most log2(N / N_d) bits: 1.00 for `a`, 1.00 for `b`", page)
        self.assertIn("2 of the 4 positive bound pairs of the lexicalized view are not above it.", page)
        self.assertIn("Against the chance within datasets: 8 of the 10 candidates are expected in fewer than 5.0 families and "
                      "would not be listed, and 8 stand together at least as often as it expects.", page)
        cross = pair(self.res, NAPPING, RESTING)
        row = next(line for line in page.splitlines() if line.startswith(f"| {cross['id']} |"))
        self.assertIn("| 20 · 60 | 10.0 | 0.0 | 0 |", row)                       # expected, expected within, together
        self.assertIn("| −∞ | — | [−∞, −∞] |", row)               # within datasets nothing expected together: undefined
        one = pair(self.res, NAPPING, JUGGLING)
        row = next(line for line in page.splitlines() if line.startswith(f"| {one['id']} |"))
        self.assertIn("| −∞ | −∞ | [−∞, −∞] |", row)                            # never together, though expected within: −∞
        bound = pair(self.res, AGENT, JUGGLING)
        row = next(line for line in page.splitlines() if line.startswith(f"| {bound['id']} |"))
        self.assertIn(f"| {bound['pmi']:.2f} | {bound['pmi_within']:.2f} |", row)                   # 0.58 and -0.42
        cut = record(self.res, PATTERN)
        line = next(x for x in section(page, "### The raw top 10").splitlines() if x.startswith(f"| {cut['id']} |"))
        self.assertIn(f"| {cut['cuts'][0]['pmi']:.2f} | {cut['cuts'][0]['pmi_within']:.2f} |", line)


# --------------------------------------------------------------------------------------------------- the probe

class GridTests(unittest.TestCase):
    """The sensitivity grid cell by cell, the tails and the luck computed by hand."""

    def test_the_cells_and_the_funnel(self):
        res = run(grid_corpus(), views=["lexicalized"], margin=0.45)
        v = res["views"]["lexicalized"]
        # The juggling: 10 of 10 against 10 of 20 for each part — the gain 1/2, the tail 1/C(20,10) = 1/184756: it passes
        # on the mining share everywhere. Held out 4 of 4 against 4 of 8, the tail 1/C(8,4) = 1/70 = 0.014: admitted at the
        # levels 0.90 and 0.95 (tails up to 1/20 and 1/40), not at 0.99 (1/200). The carrying: 6 of 10 against 6 of 20 —
        # the gain 0.3, the tail C(14,4)/C(20,10) = 1001/184756 = 0.0054: tested at 0.90 and 0.95 up to the margin 0.20,
        # never at 0.45; held out 6 of 6 against 6 of 12, the tail 1/924.
        want = {(m, lv): cell for m in (0.05, 0.10, 0.20) for lv, cell in ((0.90, (2, 2)), (0.95, (2, 2)), (0.99, (1, 0)))}
        want.update({(0.45, 0.90): (1, 1), (0.45, 0.95): (1, 1), (0.45, 0.99): (1, 0)})
        # Luck, the held-out families drawn from the best part's. The juggling, 4 of 8: k = 4 (1/70) passes at 0.90 and
        # 0.95 and nothing at 0.99. The carrying, 6 of 12: k >= 5 at 0.90 (37/924; the margin 0.20 needs k >= 5 too), k = 6
        # at 0.95 (1/924).
        carrying = {0.90: Fraction(37, 924), 0.95: Fraction(1, 924)}
        luck = {(m, lv): round(float((Fraction(1, 70) if lv < 0.99 else 0) + (carrying[lv] if tested == 2 else 0)), 6)
                for (m, lv), (tested, _) in want.items()}
        for reading in ("plain", "free"):
            probe = v["probe"][reading]
            self.assertEqual({(g["margin"], g["level"]): (g["tested"], g["admitted"]) for g in probe["sensitivity"]}, want)
            self.assertEqual({(g["margin"], g["level"]): g["luck"] for g in probe["sensitivity"]}, luck)
            here = want[(0.45, 0.95)]                                             # the run's own setting
            self.assertEqual((probe["funnel"]["tested"], probe["funnel"]["admitted"], probe["funnel"]["luck"]), here + (luck[(0.45, 0.95)],))
            self.assertEqual((probe["statuses"]["not confirmed"] + probe["statuses"]["admitted"], probe["statuses"]["admitted"]), here)
            self.assertEqual((probe["funnel"]["with_target"], probe["funnel"]["testable"]), (2, 2))
        carry = next(r for r in v["records"] if r["pattern"]["atoms"] == ["|Member($e1,carry)|asserted", "|Patient($e1,$x1)|asserted"])
        t = carry["tests"]["residual_free"]
        # its target passes the loosest setting only: no target for the status, its counts kept
        self.assertEqual((t["status"], t["target"]), ("no target", "|Member($x1,towel)|asserted"))
        self.assertEqual((t["mining"]["with_target"], t["mining"]["families"], t["mining"]["tail"]), (6, 10, MI._sig(Fraction(1001, 184756))))
        # its luck at the run's setting: only k = 6 (5/6 − 1/2 < 0.45) — not the loosest setting's 37/924
        self.assertEqual(t["held_out"]["luck"], MI._sig(Fraction(1, 924)))
        self.assertIn("| tested: the target passes on the mining share | 1 | 1 |", res["page"])
        self.assertIn("| testable: with a target, enough held-out families | 2 | 2 |", res["page"])


class ProbeTests(unittest.TestCase):
    def residual(self, graphs, reading="residual_free", **params):
        rec = record(run(graphs, views=["lexicalized"], **params), PATTERN)
        return rec["tests"][reading], rec

    def test_a_pattern_that_predicts_what_no_part_does_is_admitted(self):
        t, rec = self.residual(probe_corpus())
        self.assertEqual(t["status"], "admitted")
        self.assertEqual(t["target"], BALL)
        self.assertEqual(rec["status"], "admitted")
        m, h = t["mining"], t["held_out"]
        self.assertEqual((m["families"], m["with_target"], m["rate"], m["datasets"]), (10, 10, 1.0, {"toy": [10, 10]}))
        # each part has the ball in 10 of its 20 families: the gain 1/2, the tail 1/C(20,10)
        self.assertEqual([(q["part"], q["families"], q["with_target"], q["standard"], q["datasets"]) for q in m["parts"]],
                         [(AGENT, 20, 10, 0.5, {"toy": [20, 10]}), (JUGGLING, 20, 10, 0.5, {"toy": [20, 10]})])
        self.assertEqual((m["gain"], m["tail"]), (0.5, 5.41254e-06))
        # held out 8 of 8 against 8 of 16: the tail 1/C(16,8); luck: k >= 7 has a tail of at most 1/40 (65/12870) and the
        # gain reaches the margin from k = 5 on — 65/12870
        self.assertEqual((h["families"], h["with_target"], h["tail"]), (8, 8, 7.77001e-05))
        self.assertEqual(h["luck"], 0.00505051)
        self.assertEqual(t["atoms_saved"], {"mining": 11, "held_out": 9})
        self.assertEqual(t["unbound"]["mining"], {"families": 0, "with_target": 0})   # both parts never stand unbound here
        # the pattern's own two atoms stand in all its families and are not looked at: the ball alone, in either reading
        self.assertEqual((t["targets_scanned"], rec["tests"]["residual"]["targets_scanned"]), (1, 1))

    def test_the_gain_and_the_tail_against_the_best_part(self):
        # a thing is juggled in 5 mining families only: the juggling part has the ball in 10 of its 15 (2/3), the other part
        # in 10 of 20 — the gain 1 − 2/3 and the tail 1/C(15,10) = 1/3003 come from the second part
        t, _ = self.residual(probe_corpus(tosses=5))
        m = t["mining"]
        self.assertEqual([q["part"] for q in m["parts"]], [AGENT, JUGGLING])
        self.assertEqual([q["standard"] for q in m["parts"]], [0.5, 0.666667])
        self.assertEqual((m["gain"], m["tail"]), (0.333333, 0.000333))
        self.assertEqual(t["status"], "admitted")

    def test_a_part_that_fails_the_tail_alone_is_fatal(self):
        rec = record(run(tail_corpus(), views=["lexicalized"]), PATTERN)
        for reading in ("residual", "residual_free"):
            t = rec["tests"][reading]
            self.assertEqual((t["status"], t["target"], t["targets_scanned"]), ("no target", None, 1))

    def test_the_thresholds_at_their_exact_values(self):
        # the juggling in exactly 10 mining families, the ball in exactly 10 of them, exactly 8 held-out families
        res = run(probe_corpus(), views=["lexicalized"], probe_min_families=10, min_target_families=10, probe_min_held_out=8)
        t = record(res, PATTERN)["tests"]["residual_free"]
        self.assertEqual((t["status"], t["targets_scanned"], t["target"]), ("admitted", 1, BALL))
        probe = res["views"]["lexicalized"]["probe"]["free"]
        self.assertEqual((probe["funnel"]["testable"], probe["funnel"]["tested"]), (1, 1))     # testable in the funnel
        here = next(g for g in probe["sensitivity"] if (g["margin"], g["level"]) == (0.1, 0.95))
        self.assertEqual((here["tested"], here["admitted"]), (1, 1))                            # and tested in the grid

    def test_a_part_that_predicts_it_as_well(self):
        t, rec = self.residual(probe_corpus(ball_with_nap=True))                  # the napper has a ball too
        self.assertEqual(t["status"], "no target")
        self.assertEqual(rec["status"], "note")
        t, rec = self.residual(probe_corpus(ball_with_nap_held=True))             # … only on the held-out share
        self.assertEqual(t["status"], "not confirmed")
        self.assertEqual(t["target"], BALL)                                       # the target is chosen on the mining share

    def test_the_target_is_chosen_on_the_mining_share_only(self):
        base, _ = self.residual(probe_corpus())
        moved, _ = self.residual(probe_corpus(ball_with_nap_held=True))
        fewer, _ = self.residual(probe_corpus(pt_held=2))
        self.assertEqual((base["target"], base["mining"]), (moved["target"], moved["mining"]))
        self.assertEqual(fewer["target"], base["target"])
        self.assertNotEqual(base["held_out"], moved["held_out"])

    def test_too_few_held_out_families(self):
        t, rec = self.residual(probe_corpus(pt_held=2))
        self.assertEqual(t["status"], "not testable")
        self.assertEqual(rec["status"], "candidate")
        self.assertEqual(t["held_out"]["families"], 2)

    def test_every_part_of_every_cut_is_compared(self):
        res = run(explained_corpus(), views=["lexicalized"])
        clown = record(res, CLOWN_JUGGLING)
        first = {clown["cuts"][0]["a"]["pattern"], clown["cuts"][0]["b"]["pattern"]}
        self.assertEqual(first, {JUGGLING, "|Agent($e1,$x1)|asserted & |Member($x1,clown)|asserted"})
        # the first cut's two parts have the ball in half their families; the juggling — a part of the second cut only —
        # in all of them
        for reading in ("residual", "residual_free"):
            self.assertEqual((clown["tests"][reading]["status"], clown["tests"][reading]["targets_scanned"]), ("no target", 1))
        self.assertEqual(record(res, PATTERN)["tests"]["residual_free"]["status"], "admitted")

    def test_of_several_passing_targets_the_smallest_tail_wins(self):
        rec = record(run(probe_corpus(more=True), views=["lexicalized"]), PATTERN)
        for reading in ("residual", "residual_free"):
            t = rec["tests"][reading]
            self.assertEqual(t["targets_scanned"], 3)                            # the ball, the kite, the cap
            self.assertEqual(t["target"], BALL)
        # the kite ties with the ball in tail and gain, and the smaller unit wins; the cap, 8 of 10 against 8 of 20, passes
        # with a larger tail (C(12,2)/C(20,10))
        rec = record(run(several_corpus(), views=["lexicalized"]), PATTERN)
        for reading in ("residual", "residual_free"):
            t = rec["tests"][reading]
            # the kite: the smaller tail and the smaller gain; the ball, the larger gain, is not the target
            self.assertEqual((t["target"], t["targets_scanned"], t["status"]), (U_KITE, 2, "admitted"))
            self.assertEqual((t["mining"]["gain"], t["mining"]["tail"]), (0.45, MI._sig(Fraction(11, 184756))))

    def test_a_target_that_passes_the_run_s_rule_comes_first(self):
        # The ball (the smallest tail) and the cap (the largest gain) pass only the loosest setting of the grid; the kite
        # passes the run's own rule and is the target, tested and admitted.
        rec = record(run(hidden_corpus(), views=["lexicalized"]), PATTERN)
        for reading in ("residual", "residual_free"):
            t = rec["tests"][reading]
            self.assertEqual((t["target"], t["targets_scanned"], t["status"]), (U_KITE, 3, "admitted"))
            m = t["mining"]
            self.assertEqual((m["with_target"], m["gain"], m["tail"]),
                             (9, MI._r(float(Fraction(15, 136))), MI._sig(Fraction(math.comb(25, 15), math.comb(34, 24)))))
        self.assertEqual(rec["status"], "admitted")

    def test_no_atom_passes_the_run_s_rule(self):
        # without the kite neither atom passes the run's rule: the one with the smallest tail under the loosest setting is
        # recorded, with its counts, and the status is "no target"
        rec = record(run(hidden_corpus(kite=False), views=["lexicalized"]), PATTERN)
        for reading in ("residual", "residual_free"):
            t = rec["tests"][reading]
            self.assertEqual((t["target"], t["targets_scanned"], t["status"]), (BALL, 2, "no target"))
            self.assertEqual((t["mining"]["with_target"], t["mining"]["tail"]),
                             (24, MI._sig(Fraction(math.comb(31, 24), math.comb(34, 24)))))
        self.assertEqual(rec["status"], "note")

    def test_on_equal_tails_the_larger_gain_wins(self):
        # the ball and the kite have one tail; the one not juggled once has the larger gain, whichever it is
        for kite_tossed, want in ((False, U_KITE), (True, BALL)):
            rec = record(run(tied_corpus(kite_tossed), views=["lexicalized"]), PATTERN)
            for reading in ("residual", "residual_free"):
                t = rec["tests"][reading]
                self.assertEqual((t["target"], t["targets_scanned"]), (want, 2))
                self.assertEqual((t["mining"]["gain"], t["mining"]["tail"]),
                                 (0.166667, MI._sig(Fraction(math.comb(80, 20), math.comb(100, 20)))))

    def test_the_held_out_test_at_the_run_s_setting(self):
        # held out 3 of 3 with the ball against 3 of 6 for each part: the tail 1/20 passes the loosest setting, not the
        # run's level (at most 1/40)
        t, rec = self.residual(scene_corpus((10, 10, 10, 20), (3, 3, 3, 0)))
        self.assertEqual((t["held_out"]["tail"], t["held_out"]["gain"], t["status"]), (0.05, 0.5, "not confirmed"))
        self.assertEqual(rec["status"], "note")

    def test_the_loosest_setting_at_its_exact_values(self):
        # 3 of 3 mining families with the ball against 3 of 6 for each part: the tail 1/20, the loosest alpha. It is the
        # target, not tested at the run's level
        t, _ = self.residual(scene_corpus((3, 3, 3, 7), (3, 3, 3, 0)), probe_min_families=3, min_target_families=3)
        self.assertEqual((t["target"], t["mining"]["tail"], t["status"]), (BALL, 0.05, "no target"))
        # 34 of 34 against 38 of 40 for each part: the gain 0.05, the loosest margin; the tail C(38,34)/C(40,34) = 0.019
        t, _ = self.residual(scene_corpus((34, 6, 6, 20), (0, 0, 0, 0), balls=4))
        self.assertEqual((t["target"], t["mining"]["gain"], t["status"]), (BALL, 0.05, "no target"))
        self.assertEqual(t["mining"]["tail"], MI._sig(Fraction(math.comb(38, 34), math.comb(40, 34))))

    def test_unbound_reads_a_cut_with_two_different_parts(self):
        twice = record(run(twice_corpus(), views=["lexicalized"]), "|Agent($e1,$x1)|asserted & |Agent($e2,$x1)|asserted")
        for reading in ("residual", "residual_free"):
            self.assertIsNotNone(twice["tests"][reading]["target"])
            self.assertIsNone(twice["tests"][reading]["unbound"])                # its one cut has the same part twice
        ub = record(run(probe_corpus(), views=["lexicalized"]), PATTERN)["tests"]["residual"]["unbound"]
        self.assertEqual((ub["a"], ub["b"]), (AGENT, JUGGLING))
        self.assertEqual(ub["held_out"], {"families": 0, "with_target": 0})

    def test_not_eligible(self):
        res = run(label_corpus(), views=["lexicalized"], bootstrap=200)
        r = record(res, "|Agent($e1,$x1)|asserted & |Member($e1,run)|asserted")     # 4 families, fewer than 5
        self.assertEqual(r["tests"]["residual"]["status"], "not eligible")
        self.assertEqual(r["status"], "candidate")


class DatasetProbeTests(unittest.TestCase):
    """The probe's test made within datasets."""

    def test_a_pattern_of_one_dataset_against_its_parts_in_that_dataset(self):
        t = record(run(dataset_corpus(False), views=["lexicalized"]), PATTERN)["tests"]["residual_free"]
        self.assertEqual(t["status"], "admitted")
        m = t["mining"]
        self.assertEqual((m["datasets"], m["gain"]), ({"a": [10, 10]}, 0.5))
        agent = part(m, AGENT)
        self.assertEqual((agent["families"], agent["with_target"], agent["datasets"]), (30, 10, {"a": [20, 10], "b": [10, 0]}))
        self.assertEqual((agent["rate"], agent["standard"]), (0.333333, 0.5))    # over the whole share; in the pattern's dataset
        self.assertEqual(agent["tail"], MI._sig(Fraction(1, 184756)))            # 10 drawn from the 20 of dataset a, 10 marked
        self.assertEqual(part(t["held_out"], AGENT)["datasets"], {"a": [16, 8], "b": [4, 0]})
        # the cut's score within datasets of 30 and 80 families: 10 together, 20 · 20 / 30 + 10 · 10 / 80 expected
        cut = record(run(dataset_corpus(False), views=["lexicalized"]), PATTERN)["cuts"][0]
        self.assertAlmostEqual(cut["pmi_within"], math.log2(10 / (400 / 30 + 100 / 80)), places=6)

    def test_a_target_typical_of_the_pattern_s_dataset_is_not_admitted(self):
        t = record(run(dataset_corpus(True), views=["lexicalized"]), PATTERN)["tests"]["residual_free"]
        self.assertEqual((t["status"], t["target"], t["targets_scanned"]), ("no target", None, 1))
        # over the whole share each part would have the ball in 20 of 30 families, a gain of 1/3; in the pattern's dataset
        # it has it in 20 of 20, a gain of 0
        self.assertEqual(MI.standard((10,), (30,), (20,)), Fraction(2, 3))
        self.assertEqual(MI.standard((10, 0), (20, 10), (20, 0)), 1)

    def test_a_part_counts_the_target_wherever_the_pattern_does(self):
        # The ball comes from the first juggling's own instance, and the clown juggles the second: the ball is free of the
        # clown's juggling. Its part "someone juggles", read on its own first embedding, is the first juggling when that is
        # written first. Counted with the pattern's families, the part has the ball in every family whatever the order.
        got = []
        for clown_first in (False, True):
            rec = record(run(two_jugglers_corpus(clown_first), views=["lexicalized"]), CLOWN_JUGGLING)
            got.append((rec["tests"]["residual"]["status"], rec["tests"]["residual_free"]["status"]))
        self.assertEqual(got, [("no target", "no target")] * 2)
        for clown_first in (False, True):                                        # with 10 more jugglings without a ball
            t = record(run(two_jugglers_corpus(clown_first, bare=10), views=["lexicalized"]), CLOWN_JUGGLING)["tests"]["residual_free"]
            self.assertEqual(t["status"], "admitted")
            self.assertEqual(part(t["mining"], PATTERN)["datasets"], {"toy": [30, 20]})
            self.assertEqual(part(t["held_out"], PATTERN)["datasets"], {"toy": [30, 20]})

    def test_the_target_is_chosen_with_the_part_s_counts_as_tested(self):
        # The first juggling written first: "someone juggles", read on its own embedding, never has the ball free in the
        # two jugglings' families, and on its own counts the ball would pass with the smallest tail; counted wherever the
        # clown's juggling has it free, the part has it in all 20 of its families and the ball fails. A kite in 5 of the
        # two jugglings' families passes either way (5 of 10 against 5 of 20) and is the target.
        rec = record(run(two_jugglers_corpus(False, kites=5), views=["lexicalized"]), CLOWN_JUGGLING)
        t = rec["tests"]["residual_free"]
        self.assertEqual((t["target"], t["targets_scanned"], t["status"]), (U_KITE, 2, "admitted"))
        self.assertEqual(part(t["mining"], PATTERN)["with_target"], 5)
        self.assertEqual(t["mining"]["tail"], MI._sig(Fraction(math.comb(15, 5), math.comb(20, 10))))


class EchoTests(unittest.TestCase):
    """The probe's two readings: a pattern that predicts only what the representation derives from it."""

    def readings(self, graphs):
        res = run(graphs, views=["lexicalized"])
        rec = record(res, PATTERN)
        return rec["tests"]["residual"], rec["tests"]["residual_free"], rec, res

    def test_an_atom_of_the_pattern_s_own_instance_is_an_echo(self):
        plain, free, rec, res = self.readings(probe_corpus(ball_inst="q1"))      # the juggling's instance emits the ball
        self.assertEqual((plain["status"], plain["target"]), ("admitted", BALL))
        self.assertEqual(plain["echo"], {"free": 0, "derived": 0, "instance": 10})
        self.assertEqual(plain["echo_label"], "echo")
        self.assertNotEqual(free["status"], "admitted")
        self.assertIsNone(free["target"])
        self.assertEqual(rec["status"], "note")                                  # the status follows the echo-free reading
        self.assertEqual(res["views"]["lexicalized"]["probe"]["plain"]["admitted_by_echo"], {"echo": 1, "mixed": 0, "free": 0})

    def test_an_atom_of_a_derived_rule_is_an_echo(self):
        plain, free, _, _ = self.readings(probe_corpus(ball_inst="r1", ball_template="distribution"))
        self.assertEqual((plain["status"], plain["echo_label"]), ("admitted", "echo"))
        self.assertEqual(plain["echo"], {"free": 0, "derived": 10, "instance": 0})
        self.assertEqual(free["status"], "no target")

    def test_the_echo_label_mixed(self):
        plain, _, _, res = self.readings(probe_corpus(own_ball=5))               # the juggling's own instance emits the ball
        self.assertEqual((plain["status"], plain["target"]), ("admitted", BALL))  # in 5 of the 10 families
        self.assertEqual((plain["echo"], plain["echo_label"]), ({"free": 5, "derived": 0, "instance": 5}, "mixed"))
        self.assertEqual(res["views"]["lexicalized"]["probe"]["plain"]["admitted_by_echo"], {"echo": 0, "mixed": 1, "free": 0})

    def test_a_family_s_echo_label_when_its_sentences_differ(self):
        # the first sentence of a family has the ball from the juggling's own instance, the second a ball of its own
        plain, _, _, _ = self.readings(probe_corpus(own_ball=1, second_ball_inst="t1"))
        self.assertEqual((plain["echo"], plain["echo_label"]), ({"free": 10, "derived": 0, "instance": 0}, "free"))

    def test_a_free_target_is_admitted_in_both_readings(self):
        plain, free, rec, res = self.readings(probe_corpus())
        self.assertEqual((plain["status"], free["status"]), ("admitted", "admitted"))
        self.assertEqual(plain["target"], free["target"])
        self.assertEqual((plain["echo"], plain["echo_label"]), ({"free": 10, "derived": 0, "instance": 0}, "free"))
        self.assertEqual(plain["mining"], free["mining"])
        self.assertEqual(res["views"]["lexicalized"]["probe"]["plain"]["admitted_by_echo"], {"echo": 0, "mixed": 0, "free": 1})

    def test_the_held_out_side_of_the_echo_free_reading(self):
        # on the held-out share the juggling's own instance emits the ball
        plain, free, rec, _ = self.readings(probe_corpus(held_ball_inst="q1"))
        self.assertEqual((plain["status"], free["status"], rec["status"]), ("admitted", "not confirmed", "note"))
        self.assertEqual((plain["held_out"]["with_target"], free["held_out"]["with_target"]), (8, 0))

    def test_a_part_s_echo_free_count_is_its_own(self):
        # the napper's own instance emits the napper's ball: an echo of the part "someone …", not a free atom
        plain, free, _, _ = self.readings(probe_corpus(ball_with_nap=True, nap_ball_inst="q1"))
        self.assertEqual((plain["status"], free["status"]), ("no target", "admitted"))
        self.assertEqual(part(free["mining"], AGENT)["with_target"], 10)

    def test_a_single_unit_is_read_atom_by_atom_in_the_probe(self):
        # two people nap in one sentence and the second nap's instance emits a ball: free of the unit Agent, since the
        # first napper's atom comes from another instance — so the Agent alone has the ball wherever the juggling has it
        plain, free, _, _ = self.readings(probe_corpus(twins=True))
        self.assertEqual((plain["status"], free["status"]), ("no target", "no target"))

    def test_the_echo_free_unbound(self):
        # someone naps and a thing is juggled in one sentence, with a ball of the nap's instance
        plain, free, _, _ = self.readings(probe_corpus(loose=3))
        self.assertEqual((plain["unbound"]["mining"], free["unbound"]["mining"]),
                         ({"families": 3, "with_target": 3}, {"families": 3, "with_target": 0}))

    def test_a_single_unit_is_read_atom_by_atom(self):
        view = MI.View(P.Corpus([graph("x", "X", [("Member", ["sk_e_1", "nap"], "q1"), ("Agent", ["sk_e_1", "sk_x_1"], "q1"),
                                                   ("Member", ["sk_e_2", "nap"], "q2"), ("Agent", ["sk_e_2", "sk_y_1"], "q2"),
                                                   ("Member", ["sk_b_1", "ball"], "q2")])]), "lexicalized", P.params_of())
        agent = view.single[AGENT]
        own = view.inst_mask[0][agent.text]                                       # both agents: instances q1 and q2
        self.assertTrue(view.free(agent, 0, own, BALL))                           # the ball's q2 differs from the first agent's q1
        lone = MI.View(P.Corpus([graph("y", "Y", [("Member", ["sk_e_1", "nap"], "q2"), ("Agent", ["sk_e_1", "sk_x_1"], "q2"),
                                                  ("Member", ["sk_b_1", "ball"], "q2")])]), "lexicalized", P.params_of())
        a = lone.single[AGENT]
        self.assertFalse(lone.free(a, 0, lone.inst_mask[0][a.text], BALL))      # one instance emits both

    def test_an_atom_emitted_twice_stands_for_both_instances(self):
        # the ball's instance emits the juggling's class a second time: the two come from one instance
        twice = JUGGLE + [ball("t1"), ("Member", ["sk_e_1", "juggle"], "t1")]
        res = run([graph(f"j{k}", f"J{k}", twice) for k in range(3)], views=["lexicalized"], bootstrap=50)
        p = pair(res, BALL, JUGGLING)
        self.assertEqual((p["support"]["families"], p["support"]["one_instance"]), (3, 3))


# ------------------------------------------------------------------------------------------------- exclusion

class ExclusionTests(unittest.TestCase):
    def test_two_widespread_units_never_together(self):
        res = run(exclusion_corpus(), views=["lexicalized"])
        p = pair(res, SINGING, DANCING)
        self.assertTrue(p["exclusion"])
        self.assertEqual(p["support"]["expected"], 10.0)                         # 20 · 20 / 40
        self.assertEqual(p["association"], "negative")
        ex = p["examples"][0]
        self.assertIn(ex["family"], {"E16", "E17", "E18", "E19"})
        self.assertEqual({ex["a"]["id"][0], ex["b"]["id"][0]}, {"s", "d"})     # a sentence of each, one family
        self.assertEqual(ex["a"]["id"][1:], ex["b"]["id"][1:])
        self.assertTrue(p["id"].startswith("mutual-information-pair-L"))
        self.assertEqual(res["views"]["lexicalized"]["sentence_pairs"]["never_together"], 1)
        together = pair(res, AGENT, SINGING)
        self.assertFalse(together["exclusion"])
        self.assertEqual(together["support"]["bound"], 20)                       # the agent of the singing: one variable
        self.assertEqual(together["support"]["one_instance"], 20)
        first = section(res["page"], "## Same sentence, not bound")
        self.assertNotIn(p["id"], first[:first.index("The 10 strongest of any kind")])   # never together: not in that table


class PairLabelTests(unittest.TestCase):
    def test_the_three_labels_of_a_sentence_pair(self):
        res = run(pair_label_corpus(), views=["lexicalized"], bootstrap=200)
        bound = pair(res, AGENT, JUGGLING)["support"]
        loose = pair(res, BALL, JUGGLING)["support"]
        self.assertEqual([bound[k] for k in ("families", "bound", "one_instance", "derived_rule")], [10, 10, 10, 0])
        self.assertEqual([loose[k] for k in ("families", "bound", "one_instance", "derived_rule")], [10, 0, 0, 4])
        #                    the ball only a derived rule's atom in 4 families; not in the 2 where its own atom stands too
        self.assertEqual(loose["held_out"], {"families": 3, "a": 3, "b": 3})
        self.assertEqual(res["views"]["lexicalized"]["sentence_pairs"]["by_label"], {"bound": 1, "one_instance": 1, "derived_rule": 2, "none": 0})
        page = section(res["page"], "## Same sentence, not bound")
        self.assertIn("**0 with none of the three**", page)
        self.assertNotIn("| mutual-information-pair-", page[:page.index("The 10 strongest of any kind")])   # no first table
        self.assertIn("| one instance | derived rule |", page)

    def test_a_pair_that_meets_rarely_and_the_order_of_the_exclusion_table(self):
        res = run(rare_corpus(), views=["lexicalized"])
        rare = pair(res, "|Member($e1,hum)|asserted", SINGING)                  # one family together
        never = pair(res, DANCING, SINGING)
        self.assertEqual((rare["support"]["families"], rare["exclusion"]), (1, True))
        self.assertLess(rare["interval"][1], -1)
        self.assertGreater(rare["support"]["expected"], never["support"]["expected"])          # 20 · 25 / 44 against 20 · 20 / 44
        self.assertEqual(res["views"]["lexicalized"]["sentence_pairs"]["exclusion_below_minus_one"], 2)
        rows = row_ids(section(res["page"], "## Exclusion candidates"), "| mutual-information-pair-")
        self.assertEqual(rows, [never["id"], rare["id"]])                                       # the upper bound first


class CappedTests(unittest.TestCase):
    """A pattern with a part that a capped sentence hides: the probe is not made for it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for module in (MI, S):
            self.addCleanup(setattr, module, "RUNS", module.RUNS)
            module.RUNS = self.tmp.name
        os.makedirs(os.path.join(self.tmp.name, "toy"))
        with open(os.path.join(self.tmp.name, "toy", S.REPORT), "w", encoding="utf-8") as fh:   # the miner's limits
            json.dump({"params": P.params_of(max_embeddings=3, max_atoms=3)}, fh)

    def capped(self, graphs) -> tuple[dict, dict]:
        res = MI.run("toy", MI.params_of(views=["lexicalized"]), graphs=graphs, write=False, **QUIET)
        rec = record(res, TOSSER)
        block = {"status": "capped", "target": None, "targets_scanned": 0, "mining": None, "held_out": None, "unbound": None,
                 "atoms_saved": None}
        self.assertEqual(rec["tests"]["residual"], {**block, "echo": None, "echo_label": None})
        self.assertEqual(rec["tests"]["residual_free"], block)
        self.assertEqual(rec["status"], "note")
        return res, rec

    def test_a_part_that_a_capped_sentence_hides(self):
        # "a thing is juggled" stands in the 10 families where a thing is juggled, not in the 10 of "someone juggles a
        # thing": drawn from the part's families, the pattern's would come from families it is not in
        res, rec = self.capped(capped_corpus())
        v = res["views"]["lexicalized"]
        self.assertTrue(all(c["scored"] for c in rec["cuts"]))
        tossed = next(c[s] for c in rec["cuts"] for s in ("a", "b") if c[s]["pattern"] == "|Member($e1,juggle)|asserted & |Theme($e1,$x1)|asserted")
        self.assertEqual((tossed["families"], rec["support"]["families"]), (10, 10))   # its 10 families are not the pattern's
        for reading in ("plain", "free"):
            probe = v["probe"][reading]
            self.assertEqual(probe["statuses"]["capped"], 1)
            counted = sum(n for s, n in probe["statuses"].items() if s not in ("not eligible", "capped"))
            self.assertEqual(probe["funnel"]["eligible"], counted)                # a capped pattern is not among them
        capped = {s for lv in v["miner"]["levels"] for s in lv["capped_sentences"]}
        self.assertIn(f"CAPPED (lexicalized): {len(capped)} sentences reached the limit of 3 atom sets at one size; their counts "
                      "are a lower bound. 1 pattern has a part that these sentences hide where the pattern stands: the probe is "
                      "not made for it (status `capped`).", res["page"])
        self.assertIn("| status `capped` | 1 | 1 |", res["page"])
        for head in ("### Admitted in the plain reading", "### Admitted in the echo-free reading"):
            self.assertNotIn(rec["id"], row_ids(section(res["page"], head)))     # never admitted

    def test_a_cut_that_cannot_be_scored(self):
        # no thing is juggled elsewhere: "a thing is juggled" is no unit of the view, and the cut through it has no score
        _, rec = self.capped(capped_corpus(tosses=0))
        self.assertEqual([c["scored"] for c in rec["cuts"]].count(False), 1)

    def test_a_part_hidden_on_one_share_or_in_some_families(self):
        # the sentences with the clown are capped: only on the held-out share, only on the mining share, or in half the
        # families of each, where the part stands in the other half
        for clowns in ((0, 10), (10, 0), (5, 5)):
            res, _ = self.capped(capped_corpus(clowns=clowns))
            capped = {s for lv in res["views"]["lexicalized"]["miner"]["levels"] for s in lv["capped_sentences"]}
            self.assertEqual(capped, {f"mc{k}" for k in range(clowns[0])} | {f"hc{k}" for k in range(clowns[1])})

    def test_no_row_for_capped_patterns_without_any(self):
        res = run(probe_corpus(), views=["lexicalized"])
        self.assertEqual(res["views"]["lexicalized"]["probe"]["free"]["statuses"]["capped"], 0)
        self.assertNotIn("status `capped`", res["page"])


# ---------------------------------------------------------------------------------------------------- the pack

class PackTests(unittest.TestCase):
    def test_the_rules_of_a_pack(self):
        ok, why, pack = MI.pack_of(PATTERN)
        h = hashlib.md5(PATTERN.encode("utf-8")).hexdigest()[:12]
        self.assertTrue(ok)
        self.assertIsNone(why)
        self.assertEqual(pack["name"], f"p53_{h}")
        self.assertEqual(pack["fold"], f"(: p53_{h} (Implication (And (Agent $e1 $x1) (Member $e1 juggle)) (Pack_{h} $e1 $x1)) {TV})")
        self.assertEqual(pack["unfold"], f"(: p53_{h}_parts (Implication (Pack_{h} $e1 $x1) (And (Agent $e1 $x1) (Member $e1 juggle))) {TV})")
        shape = "|Agent($e1,$x1)|asserted & |Member($e1,$c1)|asserted & |Patient($e1,$x2)|asserted"
        self.assertEqual(MI.pack_of(shape)[2]["arguments"], ["$e1", "$x1", "$c1", "$x2"])   # every variable, a class one too

    def test_a_pattern_that_is_not_executable_says_why(self):
        self.assertEqual(MI.pack_of("Implication:premise:$r1|PartOf($x1,$x2)|asserted & |Agent($e1,$x2)|asserted"),
                         (False, "an atom on a side of a rule", None))
        self.assertEqual(MI.pack_of("Theme:$e1|Agent($e2,$x1)|asserted & |Member($e1,say)|asserted")[1], "an atom inside a clause")
        self.assertEqual(MI.pack_of("Not|Agent($e1,$x1)|denied & |Member($e1,nap)|asserted")[1], "an atom under a negation; a graded or denied atom")
        self.assertEqual(MI.pack_of("|Experiencer($e1,$x1)|asserted & |Theme($e1,§1)|asserted")[1], "a clause place")

    def test_a_key_with_a_tense_or_without_a_band(self):
        self.assertEqual(MI.pack_of("|Agent($e1,$x1)|asserted|Past & |Member($e1,nap)|asserted"), (False, "a tense on the atom", None))
        self.assertEqual(MI.pack_of("|Agent($e1,$x1) & |Member($e1,nap)"), (False, "no band in the key", None))
        self.assertEqual(MI.pack_of("|Agent($e1,$x1)|Past & |Member($e1,nap)|band1")[1],
                         "a graded or denied atom; a tense on the atom; no band in the key")
        self.assertTrue(MI.pack_of("|Agent($e1,$x1)|asserted & |Member($e1,nap)|asserted")[0])

    def test_the_name_does_not_depend_on_the_sentence_s_symbols(self):
        graphs = probe_corpus()
        renamed = [G.rename_graph(g, seed=5)[0] for g in graphs]
        names = lambda res: {P.SEP.join(r["pattern"]["atoms"]): r["pattern"]["pack"]["name"]                  # noqa: E731
                             for r in res["views"]["lexicalized"]["records"] if r["pattern"]["pack"]}
        a, b = names(run(graphs, views=["lexicalized"], bootstrap=50)), names(run(renamed, views=["lexicalized"], bootstrap=50))
        self.assertTrue(a)
        self.assertEqual(a, b)
        self.assertNotIn("sk_", json.dumps(a))


# ---------------------------------------------------------------------------------------------------- the page

class PageTests(unittest.TestCase):
    SECTIONS = ("## The result", "## How many", "## The strongest pairs: lexicalized", "## The strongest pairs: shape",
                "## The residual probe", "### Sensitivity, plain reading", "### Sensitivity, echo-free reading",
                "### Admitted in the plain reading", "### Admitted in the echo-free reading", "### A pack as a rule",
                "### Tested and not confirmed, echo-free reading", "### What a pack predicts", "## Same sentence, not bound",
                "## Exclusion candidates", "## Decisions made in this step", "## Limits", "## Reading the tables")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for module in (MI, S):
            self.addCleanup(setattr, module, "RUNS", module.RUNS)
            module.RUNS = self.tmp.name

    def test_the_page_has_its_sections_and_the_decisions(self):
        res = run(probe_corpus() + exclusion_corpus("Patient"))                 # the singers have no part in the juggling
        text = res["page"]
        at = [text.index(s) for s in self.SECTIONS]
        self.assertEqual(at, sorted(at))
        for d in MI.DECISIONS + MI.LIMITS:
            self.assertIn(d, text)
        self.assertEqual((len(MI.DECISIONS), len(MI.LIMITS)), (16, 9))
        starts = ("THE FURTHER PATTERN", "THE PROBE HAS TWO READINGS", "AN ATOM EMITTED TWICE", "The target is chosen", "THE TEST is exact",
                  "LUCK is computed", "A PACK ATOM", "An EXCLUSION candidate", "CHANCE is taken")
        self.assertEqual([MI.DECISIONS[i][:len(s)] for i, s in zip(range(6, 15), starts)], list(starts))
        self.assertTrue(MI.LIMITS[6].startswith("Inside a dataset") and MI.LIMITS[7].startswith("Where the two parts of a pair")
                        and MI.LIMITS[8].startswith("Where the miner capped a sentence"))
        self.assertIn("an atom that passes only a looser setting of the grid is recorded when none passes the run's own", MI.DECISIONS[9])
        self.assertIn("The rules of the admitted packs stand under their tables above.", text)      # an executable admission
        self.assertIn(f"`{S.pretty(P.atoms_of(PATTERN))}` ⇒ `{S.pretty([BALL])}`: 1.00 (8 of 8 held-out families)", text)
        self.assertIn(MI.pack_of(PATTERN)[2]["fold"], text)
        never = next(p for p in res["views"]["lexicalized"]["pairs"] if p["exclusion"] and not p["support"]["families"])
        row = next(line for line in section(text, "## Exclusion candidates").splitlines() if line.startswith(f"| {never['id']} |"))
        self.assertIn("| −∞ | −∞ | [−∞, −∞] |", row)                            # never together: minus infinity in each cell
        self.assertIn("have two parts that share a template instance", section(text, "## The result"))

    def test_a_pack_as_a_rule_shows_a_pattern_not_confirmed(self):
        res = run(probe_corpus(ball_with_nap_held=True))                         # nothing admitted, the juggling not confirmed
        text = res["page"]
        part_ = text[text.index("### A pack as a rule"):text.index("### Tested and not confirmed, echo-free reading")]
        rec = record(res, PATTERN)
        self.assertEqual(rec["tests"]["residual_free"]["status"], "not confirmed")
        self.assertIn(f"the rules of {rec['id']}, `{S.pretty(P.atoms_of(PATTERN))}` — tested and NOT confirmed:", part_)
        self.assertIn(rec["pattern"]["pack"]["fold"] + "\n" + rec["pattern"]["pack"]["unfold"], part_)
        self.assertIn("(no tested pattern is of plain asserted atoms)", run(label_corpus(), views=["lexicalized"], bootstrap=50)["page"])

    def test_what_a_pack_predicts_reads_the_held_out_rate(self):
        text = run(probe_corpus(held_bare=1), views=["lexicalized"])["page"]   # one held-out juggling without a ball
        self.assertIn(f"`{S.pretty(P.atoms_of(PATTERN))}` ⇒ `{S.pretty([BALL])}`: 0.89 (8 of 9 held-out families)", text)

    def test_the_echo_free_table_shows_the_echo_free_admissions(self):
        res = run(probe_corpus(ball_inst="q1"), views=["lexicalized"])         # admitted in the plain reading only
        rec = record(res, PATTERN)
        self.assertIn(rec["id"], row_ids(section(res["page"], "### Admitted in the plain reading")))
        free = section(res["page"], "### Admitted in the echo-free reading")
        self.assertIn("**lexicalized**: 0 admitted", free)
        self.assertEqual(row_ids(free), [])

    def test_the_derived_rule_columns_of_how_many(self):
        res = run(label_corpus(), views=["lexicalized"], bootstrap=50)
        w = res["views"]["lexicalized"]["cuts"]["by_where"]
        self.assertNotEqual(w["apart"]["derived_rule"], w["apart"]["no_derived_rule"])
        row = next(line for line in section(res["page"], "## How many").splitlines() if line.startswith("| lexicalized |"))
        cells = [c.strip() for c in row.strip("|").split("|")]
        self.assertEqual(cells[5:7], [f"{w['apart']['derived_rule']:,}", f"**{w['apart']['no_derived_rule']:,}**"])

    def test_the_best_apart_cut_of_the_largest_pattern_of_its_class(self):
        res = run(apart_corpus(), views=["lexicalized"])
        clown = record(res, CLOWN_JUGGLING)
        self.assertEqual([c["where"] for c in clown["cuts"]], ["apart", "apart"])
        table = section(res["page"], "### Different template instances, without a")
        row = next(line for line in table.splitlines() if line.startswith(f"| {clown['id']} |"))
        atoms = clown["pattern"]["atoms"]
        best, other = ([S.pretty([atoms[i] for i in c["a"]["atoms"]]) + " ‖ " + S.pretty([atoms[i] for i in c["b"]["atoms"]])
                        for c in clown["cuts"]])
        self.assertIn(f"`{best}`", row)
        self.assertNotIn(f"`{other}`", row)
        smaller = [r["id"] for r in res["views"]["lexicalized"]["records"]
                   if r["pattern"]["match_class"]["largest"] == clown["id"] and r["id"] != clown["id"]]
        self.assertEqual(len(smaller), 2)                                         # its two parts of two atoms, same sentences
        self.assertFalse(set(smaller) & set(row_ids(table)))

    def test_the_rows_of_each_table(self):
        res = run(many_corpus(26), views=["lexicalized"], bootstrap=100, exclusion_expected=1.0)
        text = res["page"]
        v = res["views"]["lexicalized"]
        self.assertEqual(v["probe"]["free"]["funnel"]["admitted"], 26)
        for head, n in (("### Different template instances, without a", 25), ("### The raw top 10", 10),
                        ("### Admitted in the plain reading", 15), ("### Admitted in the echo-free reading", 26)):
            self.assertEqual(len(row_ids(section(text, head))), n, head)
        same = section(text, "## Same sentence, not bound")
        first, rest = same[:same.index("The 10 strongest of any kind")], same[same.index("The 10 strongest of any kind"):]
        self.assertEqual((len(row_ids(first)), len(row_ids(rest))), (20, 10))
        self.assertEqual(len(row_ids(section(text, "## Exclusion candidates"))), 20)
        self.assertGreater(v["sentence_pairs"]["exclusion"], 20)
        self.assertEqual(len([line for line in section(text, "### What a pack predicts").splitlines() if line.startswith("- `")]), 26)

    def test_the_admitted_tables_by_the_held_out_tail(self):
        # an odd activity has 5 held-out families of each kind (the tail 1/C(10,5)), an even one 4 (1/C(8,4)): the odd
        # ones first in both tables, each kind in the order of the ids
        res = run(many_corpus(4, held_more=True), views=["lexicalized"], bootstrap=100)
        ids = {P.SEP.join(r["pattern"]["atoms"]): r["id"] for r in res["views"]["lexicalized"]["records"]}
        want = [ids[f"|Agent($e1,$x1)|asserted & |Member($e1,act{i})|asserted"] for i in (1, 3, 0, 2)]
        for head in ("### Admitted in the plain reading", "### Admitted in the echo-free reading"):
            self.assertEqual(row_ids(section(res["page"], head)), want, head)

    def test_the_order_of_a_probe_table(self):
        rows = [{"id": i, "test": {"held_out": {"tail": tail, "gain": gain}}}
                for i, tail, gain in (("d", 0.01, 0.2), ("c", 0.001, 0.1), ("b", 0.01, 0.3), ("a", 0.01, 0.2))]
        # the smallest tail, then the larger gain, then the id
        self.assertEqual([x["id"] for x in sorted(rows, key=MI._by_tail("held_out"))], ["c", "b", "a", "d"])

    def test_the_not_confirmed_rows_on_a_tied_tail(self):
        rows = MI.Rows()
        for i, tail, gain in (("d", 0.01, 0.2), ("c", 0.001, 0.1), ("b", 0.01, 0.3), ("a", 0.01, 0.2)):
            test = {"status": "not confirmed", "mining": {"tail": tail, "gain": gain}}
            rows.add("lexicalized", {"id": i, "pattern": {"atoms": [AGENT, JUGGLING], "match_class": {"is_largest": True}, "pack": None,
                                                          "not_executable": None},
                                     "support": {"families": 9, "held_out": {"families": 3}}, "evidence": {"derived_rule": 0},
                                     "matches": [], "cuts": [], "tests": {"residual": {"status": "no target"}, "residual_free": test}})
        self.assertEqual([x["id"] for _, x in rows.of("lexicalized")["free_note"]], ["c", "b", "a", "d"])

    def test_the_not_confirmed_rows_by_the_smallest_tail(self):
        res = run(many_corpus(16, confirmed=False), views=["lexicalized"], bootstrap=100)
        recs = {r["id"]: r for r in res["views"]["lexicalized"]["records"]}
        self.assertEqual(res["views"]["lexicalized"]["probe"]["free"]["statuses"]["not confirmed"], 16)
        rows = row_ids(section(res["page"], "### Tested and not confirmed, echo-free reading"))
        tails = [recs[i]["tests"]["residual_free"]["mining"]["tail"] for i in rows]
        self.assertEqual(len(rows), 15)
        self.assertEqual(tails, sorted(tails))
        self.assertLess(tails[0], tails[-1])

    def test_the_capped_line(self):
        os.makedirs(os.path.join(self.tmp.name, "toy"))
        with open(os.path.join(self.tmp.name, "toy", S.REPORT), "w", encoding="utf-8") as fh:
            json.dump({"params": P.params_of(max_embeddings=1)}, fh)
        res = MI.run("toy", MI.params_of(views=["lexicalized"], bootstrap=50), graphs=probe_corpus(clowns=10), write=False, **QUIET)
        capped = {s for lv in res["views"]["lexicalized"]["miner"]["levels"] for s in lv["capped_sentences"]}
        self.assertTrue(capped)
        self.assertIn(f"CAPPED (lexicalized): {len(capped)} sentences reached the limit of 1 atom sets at one size; their counts "
                      "are a lower bound.", res["page"])

    def test_resummarize_gives_the_page_of_the_run(self):
        os.makedirs(os.path.join(self.tmp.name, "toy"))
        res = MI.run("toy", MI.params_of(bootstrap=200), graphs=probe_corpus() + exclusion_corpus("Patient"), write=True, **QUIET)
        again = MI.resummarize("toy")
        self.assertEqual(res["page"].split("\n", 1)[1], again.split("\n", 1)[1])         # all but the title's time
        recs = lines(os.path.join(self.tmp.name, "toy", "mutual_information", "packs.lexicalized.jsonl"))
        self.assertEqual(len(recs), res["views"]["lexicalized"]["patterns"])
        self.assertTrue(any(r["status"] == "admitted" for r in recs))
        with open(os.path.join(self.tmp.name, "toy", MI.REPORT), encoding="utf-8") as fh:
            self.assertNotIn("records", json.load(fh)["views"]["lexicalized"])

    def test_the_command_line_on_a_run_folder(self):
        out = os.path.join(self.tmp.name, "t")
        os.makedirs(out)
        with open(os.path.join(out, "graphs.jsonl"), "w", encoding="utf-8") as fh:
            for g in probe_corpus():
                fh.write(json.dumps(g) + "\n")
        S.run("t", P.params_of(), graphs=probe_corpus(), write=True, tests="none", log=lambda *_: None)   # §5.1 first: the sources
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(M.main(["mutual_information", "--run", "t", "--views", "lexicalized", "--bootstrap", "100", "--keep", "1"]), 0)
        self.assertIn("1 admitted", said.getvalue())
        for name in (os.path.join("mutual_information", "packs.lexicalized.jsonl"), os.path.join("mutual_information", "sentence_pairs.lexicalized.jsonl"),
                     MI.REPORT, MI.PAGE):
            self.assertTrue(os.path.exists(os.path.join(out, name)), name)
        recs = lines(os.path.join(out, "mutual_information", "packs.lexicalized.jsonl"))
        ours = next(r for r in recs if P.SEP.join(r["pattern"]["atoms"]) == PATTERN)
        theirs = next(c for c in lines(os.path.join(out, "patterns.lexicalized.jsonl")) if P.SEP.join(c["pattern"]["atoms"]) == PATTERN)
        self.assertEqual(ours["source"], theirs["id"])
        self.assertEqual(len(ours["matches"]), 1)
        with open(os.path.join(out, MI.REPORT), encoding="utf-8") as fh:
            report = json.load(fh)
        self.assertEqual(report["params"]["bootstrap"], 100)
        self.assertEqual(report["patterns"], P.params_of())                      # the miner's, kept apart
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(M.main(["mutual_information", "--run", "t", "--summary-only"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
