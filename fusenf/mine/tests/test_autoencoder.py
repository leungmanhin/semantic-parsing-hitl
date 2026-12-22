"""§5.5: the autoencoder step on toy corpora built by hand — someone bakes or roasts, a pot or a pan is stirred, someone
dozes, a cup and a mug stand together —, each family, share and dataset chosen to make one case; the model's arithmetic on
matrices written in the test; and the step's wiring, from the trained arrays to the records, the report and the page, on
hand-made weights whose every consequence is written out (``WiringTests``; ``CountWiringTests`` and ``PlaceOrderTests``
for the page's counts and the order of its tables). Run from the repo root:
``python -m unittest discover -s fusenf/mine/tests``.

The tests that train, or need numpy or scipy, are skipped on a Python without numpy, torch and scipy."""
from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
sys.path.insert(0, REPO)

from fusenf.mine import __main__ as M, autoencoder as AE, lift as L, mutual_information as MI, patterns as P  # noqa: E402

HAVE = {m: importlib.util.find_spec(m) is not None for m in ("numpy", "torch", "scipy")}
NUMERIC = all(HAVE.values())
needs_all = unittest.skipUnless(NUMERIC, "numpy, torch and scipy are needed")
needs_numpy = unittest.skipUnless(HAVE["numpy"], "numpy is needed")
needs_scipy = unittest.skipUnless(HAVE["numpy"] and HAVE["scipy"], "numpy and scipy are needed")
QUIET = dict(log=lambda *_: None)
EVENT_HEADS = ("Agent", "Theme", "Experiencer", "Patient")
SMALL = dict(passes=60, seeds=2, workers=1, threads=1, hidden=8)


def graph(gid: str, family: str, atoms: list, role: str = "mine", dataset: str | None = "toy") -> dict:
    """A graph of atoms as ``fusenf.mine.atoms`` builds them: ``(head, args, inst)`` per atom; a symbol in the first place of
    a role is an Event, every other symbol an Entity."""
    out, types = [], {}
    for i, (head, args, inst) in enumerate(atoms):
        out.append({"i": i, "head": head, "args": list(args), "scope": [], "tense": None, "name": f"{inst}_{i}", "inst": inst,
                    "template": "toy", "s": 1.0, "c": 0.99, "kind": "content"})
    for a in out:
        for k, x in enumerate(a["args"]):
            if isinstance(x, str) and x.startswith("sk_"):
                if k == 0 and a["head"] in EVENT_HEADS:
                    types[x] = ["Event"]
                else:
                    types.setdefault(x, ["Entity"])
    return {"id": gid, "text": f"toy sentence {gid}", "dataset": dataset, "family": family, "role": role, "manifest": "test",
            "types": types, "atoms": out, "unmapped": []}


def act(verb: str, role: str = "Agent", e: str = "sk_e_1", x: str = "sk_x_1", inst: str = "q1") -> list:
    return [("Member", [e, verb], inst), (role, [e, x], inst)]


def thing(word: str, x: str = "sk_x_1", inst: str = "t1") -> tuple:
    return ("Member", [x, word], inst)


def feature(text: str, fams=(), hfams=()) -> SimpleNamespace:
    """A feature as the step reads it, without a corpus."""
    return SimpleNamespace(text=text, size=len(P.atoms_of(text)), fams=list(fams), hfams=list(hfams), n=len(fams), h=len(hfams))


def canon(*atoms: str) -> str:
    return P.canon(list(atoms))[0]


AGENT, EXPERIENCER = "|Agent($e1,$x1)|asserted", "|Experiencer($e1,$x1)|asserted"
PATIENT, THEME = "|Patient($e1,$x1)|asserted", "|Theme($e1,$x1)|asserted"


def word(w: str, v: str = "$e1") -> str:
    return f"|Member({v},{w})|asserted"


def reading_corpus() -> list[dict]:
    """Three mining families of each: someone bakes; someone roasts; someone bakes twice; someone roasts twice; a chef bakes;
    a cook roasts; someone dozes."""
    twice = lambda v: act(v) + act(v, e="sk_e_2", inst="q2")             # noqa: E731
    scenes = {"bake": act("bake"), "roast": act("roast"), "bake2": twice("bake"), "roast2": twice("roast"),
              "chef": act("bake") + [thing("chef", inst="c1")], "cook": act("roast") + [thing("cook", inst="c1")],
              "doze": act("doze", "Experiencer")}
    return [graph(f"{k}{n}", f"{k.upper()}{n}", atoms) for k, atoms in scenes.items() for n in range(3)]


def alternation_corpus(datasets: bool = False, held: bool = False) -> list[dict]:
    """A: someone bakes and, in another sentence of the family, someone roasts; B: a pot is stirred (its patient); C: a pan
    is stirred; D: a pot is stirred (its theme); E: a cup and a mug stand in one sentence — three mining families each.
    ``datasets``: A, B and E in dataset `a`, C and D in `b`. ``held``: two held-out families of each, the second of A
    without its roasting."""
    out = []
    stir = lambda role, w: act("stir", role) + [thing(w)]                  # noqa: E731
    for share, role, n in (("m", "mine", 3), ("h", "evaluate", 2 if held else 0)):
        for k in range(n):
            ds = lambda fam: ("a" if fam in "ABE" else "b") if datasets else "toy"   # noqa: E731
            out.append(graph(f"{share}a{k}x", f"{share}A{k}", act("bake"), role, ds("A")))
            if role == "mine" or k == 0:
                out.append(graph(f"{share}a{k}y", f"{share}A{k}", act("roast"), role, ds("A")))
            out.append(graph(f"{share}b{k}", f"{share}B{k}", stir("Patient", "pot"), role, ds("B")))
            out.append(graph(f"{share}c{k}", f"{share}C{k}", stir("Patient", "pan"), role, ds("C")))
            out.append(graph(f"{share}d{k}", f"{share}D{k}", stir("Theme", "pot"), role, ds("D")))
            out.append(graph(f"{share}e{k}", f"{share}E{k}", [thing("cup"), thing("mug", "sk_x_2", "t2")], role, ds("E")))
    return out


def dataset_corpus() -> list[dict]:
    """Two datasets of three mining families each, `a` (families a0–a2) and `b` (b0–b2): someone bakes in a0, a1 and b0;
    someone dozes in a0, a1 and b1; a pot is there in b0 and b2; held out, someone bakes in one family of each."""
    out = []
    where = {"bake": ("a0", "a1", "b0"), "doze": ("a0", "a1", "b1"), "pot": ("b0", "b2")}
    for fam in ("a0", "a1", "a2", "b0", "b1", "b2"):
        atoms = []
        if fam in where["bake"]:
            atoms += act("bake")
        if fam in where["doze"]:
            atoms += act("doze", "Experiencer", e="sk_e_2", x="sk_x_2", inst="q2")
        if fam in where["pot"]:
            atoms += [thing("pot", "sk_p_1", "t3")]
        if not atoms:
            atoms = [thing("cup", "sk_c_1", "t4")]
        out.append(graph(f"s{fam}", fam.upper(), atoms, "mine", fam[0]))
    out += [graph("ha", "hA", act("bake"), "evaluate", "a"), graph("hb", "hB", act("bake"), "evaluate", "b")]
    return out


def step_of(graphs: list[dict], view: str = "lexicalized", **params) -> AE.Step:
    corpus = P.Corpus(graphs, None, [])
    return AE.Step("toy", corpus, view, AE.params_of(**{**SMALL, **params}), P.params_of())


def by_text(step: AE.Step) -> dict:
    return {u.text: u for u in step.features}


def class_of(step: AE.Step, text: str) -> int:
    return next(j for j, c in enumerate(step.classes) if any(u.text == text for u in c.members))


NOT_RUN = {"mutual_information": {}, "paraphrase": None, "role_filler": None}


# ------------------------------------------------------------------------------------------------ parameters

class ParamsTests(unittest.TestCase):
    def test_every_refusal_by_name(self):
        for bad, name in ((dict(views=["lexicalized", "tree"]), "views"), (dict(views=[]), "views"),
                          (dict(hidden=0), "hidden"), (dict(passes=0), "passes"), (dict(seeds=0), "seeds"),
                          (dict(threads=0), "threads"), (dict(workers=0), "workers"), (dict(keep=0), "keep"),
                          (dict(sparsity=-0.1), "sparsity"), (dict(target=0), "target"), (dict(target=1), "target"),
                          (dict(weight_decay=-1e-4), "weight_decay"), (dict(rate=0), "rate"), (dict(cosine=0), "cosine"),
                          (dict(cosine=1.01), "cosine"), (dict(record_floor=0), "record_floor"),
                          (dict(record_floor=0.9, cosine=0.85), "record_floor"), (dict(floor="mean"), "floor"),
                          (dict(weight="twice"), "weight")):
            with self.assertRaises(AE.Refusal) as said:
                AE.params_of(**bad)
            self.assertTrue(str(said.exception).startswith(name + ":"), str(said.exception))

    def test_a_number_must_be_finite_and_a_cosine_has_six_decimals(self):
        for name in ("sparsity", "target", "weight_decay", "rate", "cosine", "record_floor"):
            for bad in (float("nan"), float("inf")):
                with self.assertRaises(AE.Refusal) as said:
                    AE.params_of(**{name: bad})
                self.assertEqual(str(said.exception), f"{name}: a finite number, not {bad}")
        p = AE.params_of(cosine=0.8500001, record_floor=0.8000004)
        self.assertEqual((p["cosine"], p["record_floor"]), (0.85, 0.8))
        self.assertEqual([AE.tkey(t) for t in AE.cosine_grid(p)], ["0.8", "0.85", "0.9", "0.95"])   # no second key beside 0.85
        self.assertEqual(AE.params_of(cosine=0.85, record_floor=0.8500004)["record_floor"], 0.85)  # rounded before it is checked
        p = AE.params_of(cosine=0.850004, record_floor=0.800004)               # six decimals, not five
        self.assertEqual((p["cosine"], p["record_floor"]), (0.850004, 0.800004))

    def test_the_ranges_of_a_number_of_families(self):
        self.assertEqual([AE.range_of(n) for n in (1, 2, 3, 4, 5, 9, 10, 40)], ["1", "2", "3-4", "3-4", "5-9", "5-9", "10+", "10+"])
        self.assertEqual(AE.RANGES, ("1", "2", "3-4", "5-9", "10+"))

    def test_the_defaults_and_the_edges(self):
        p = AE.params_of()
        self.assertEqual(p, {**AE.DEFAULT, "views": ["lexicalized", "shape"]})
        self.assertEqual((p["hidden"], p["passes"], p["seeds"], p["cosine"], p["record_floor"], p["floor"], p["weight"]),
                         (32, 10000, 5, 0.85, 0.80, "init", "members"))
        ok = AE.params_of(cosine=1.0, record_floor=1.0, sparsity=0, weight_decay=0, hidden=1, keep=1, views=["shape", "shape"])
        self.assertEqual((ok["cosine"], ok["record_floor"], ok["views"]), (1.0, 1.0, ["shape"]))
        self.assertIsNot(AE.params_of()["views"], AE.DEFAULT["views"])

    def test_the_grids(self):
        self.assertEqual(AE.cosine_grid(AE.params_of()), [0.80, 0.85, 0.90, 0.95])
        self.assertEqual(AE.cosine_grid(AE.params_of(cosine=0.88)), [0.80, 0.85, 0.88, 0.90, 0.95])
        self.assertEqual(AE.hidden_twins(AE.params_of()), [64, 128])
        self.assertEqual(AE.hidden_twins(AE.params_of(hidden=64)), [128])
        self.assertEqual(AE.hidden_twins(AE.params_of(hidden=128)), [64])               # the smaller size is a twin too
        self.assertEqual(AE.hidden_twins(AE.params_of(hidden=100)), [64, 128])
        self.assertEqual([AE.tkey(t) for t in AE.cosine_grid(AE.params_of())], ["0.8", "0.85", "0.9", "0.95"])


# --------------------------------------------------------------------------------------------------- classes

class ClassTests(unittest.TestCase):
    FEATURES = [feature(word("bake"), [0, 1, 2], [0, 1]), feature(AGENT, [0, 1, 2], [0]),
                feature(canon(AGENT, word("bake")), [0, 1, 2], [0]),
                feature(EXPERIENCER, [3, 4, 5], [1]), feature(word("doze"), [3, 4, 5], []),
                feature(word("pot", "$x1"), [6]), feature(word("pan", "$x1"), [0, 6]), feature(word("cup", "$x1"), [0, 6])]

    def test_grouped_by_families_ordered_and_named(self):
        cls = AE.classes_of(self.FEATURES)
        self.assertEqual([c.fams for c in cls], [(0, 1, 2), (3, 4, 5), (0, 6), (6,)])   # more families first, then the tuple
        self.assertEqual([c.number for c in cls], [1, 2, 3, 4])
        self.assertEqual([u.text for u in cls[0].members], [AGENT, word("bake"), canon(AGENT, word("bake"))])   # (size, text)
        self.assertEqual(cls[0].name.text, canon(AGENT, word("bake")))      # the most atoms
        self.assertEqual(cls[1].name.text, word("doze"))                    # then the fewest variables, before |Experiencer…
        self.assertEqual(cls[2].name.text, word("cup", "$x1"))              # then the smallest string
        self.assertEqual(AE.counts_of(cls, "members"), [3, 2, 2, 1])
        self.assertEqual(AE.counts_of(cls, "once"), [1, 1, 1, 1])
        self.assertEqual(AE.classes_of([feature(word("bake"), [])]), [])    # a feature with no family is none

    def test_a_dataset_s_classes_are_formed_again(self):
        inside = {0, 6}
        cls = AE.classes_of(self.FEATURES, lambda u: [f for f in u.fams if f in inside])
        self.assertEqual([c.fams for c in cls], [(0, 6), (0,), (6,)])
        self.assertEqual(sorted(u.text for u in cls[1].members), sorted([AGENT, word("bake"), canon(AGENT, word("bake"))]))

    @needs_numpy
    def test_the_matrices(self):
        import numpy as np
        cls = AE.classes_of(self.FEATURES)
        X, S, m = AE.matrices(cls, list(range(7)), [0, 1], "members")
        self.assertEqual((X.dtype, S.dtype, m.dtype), (np.float32, np.float32, np.float32))
        self.assertEqual(X[:, 0].tolist(), [1, 1, 1, 0, 0, 0, 0])
        self.assertEqual(X[:, 2].tolist(), [1, 0, 0, 0, 0, 0, 1])
        # the held-out counts: in family 0 all three features of the first class, in family 1 only the baking
        self.assertEqual(S[:, 0].tolist(), [3, 1])
        self.assertEqual(S[:, 1].tolist(), [0, 1])
        self.assertEqual(m.tolist(), [3, 2, 2, 1])
        _, S1, m1 = AE.matrices(cls, list(range(7)), [0, 1], "once")
        self.assertEqual(S1[:, 0].tolist(), [1, 0])                           # the name stands in family 0 only
        self.assertEqual(S1[:, 1].tolist(), [0, 0])                           # the dozing is held out nowhere
        self.assertEqual(m1.tolist(), [1, 1, 1, 1])
        Xd, Sd, _ = AE.matrices(AE.classes_of(self.FEATURES, lambda u: [f for f in u.fams if f in (0, 6)]), [0, 6], None, "members")
        self.assertIsNone(Sd)
        self.assertEqual(Xd.tolist(), [[1, 1, 0], [1, 0, 1]])               # a row a family of the dataset, ascending

    def test_a_view_without_a_feature_is_refused(self):
        with self.assertRaises(AE.Refusal) as said:
            step_of([graph("h0", "H0", act("bake"), "evaluate")])             # held-out families only: no row
        self.assertEqual(str(said.exception), "lexicalized: no feature stands in a family of the mining share")

    def test_a_step_s_classes_and_held_out_counts(self):
        step = step_of(alternation_corpus(held=True))
        texts = by_text(step)
        bake = step.classes[class_of(step, word("bake"))]
        self.assertEqual(sorted(u.text for u in bake.members),
                         sorted([AGENT, word("bake"), word("roast"), canon(AGENT, word("bake")), canon(AGENT, word("roast"))]))
        self.assertEqual(texts[word("bake")].hfams, [0, 1])                   # the held-out share: the roasting only in the first
        self.assertEqual(texts[word("roast")].hfams, [0])
        if HAVE["numpy"]:
            j = class_of(step, word("bake"))
            _, S, _ = AE.matrices(step.classes, list(range(step.V.N)), list(range(step.V.N_held)), "members")
            self.assertEqual(S[:2, j].tolist(), [5, 3])


class ImportTests(unittest.TestCase):
    def test_the_module_imports_no_numerical_module(self):
        code = ("import sys; import fusenf.mine.autoencoder, fusenf.mine.__main__; "
                "print(sorted(m for m in ('numpy', 'torch', 'scipy') if m in sys.modules))")
        out = subprocess.run([sys.executable, "-B", "-c", code], cwd=REPO, capture_output=True, text=True,
                             env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "[]")


# ------------------------------------------------------------------------------------------------- the model

def literal_model(X, m, hidden, sparsity, target, weight_decay, rate, passes, start):
    """The model over every feature, written out: a column a feature (a class's column repeated for each of its features),
    the repeated columns started with the class's weights, plain Adam, no division of the gradient."""
    import numpy as np
    import torch
    cols = [j for j in range(X.shape[1]) for _ in range(int(m[j]))]
    x = torch.tensor(X[:, cols], dtype=torch.float32)
    W = torch.nn.Parameter(torch.tensor(start[:, cols], dtype=torch.float32))
    b = torch.nn.Parameter(torch.zeros(hidden))
    d = torch.nn.Parameter(x.mean(0).clone())
    opt = torch.optim.Adam([W, b, d], lr=rate)
    for _ in range(passes):
        opt.zero_grad()
        h = torch.sigmoid(x @ W.t() + b)
        xhat = h @ W + d
        loss = ((xhat - x) ** 2).sum(1).mean() + weight_decay * (W ** 2).sum()
        if sparsity > 0:
            rh = h.mean(0).clamp(1e-6, 1 - 1e-6)
            loss = loss + sparsity * (target * torch.log(target / rh) + (1 - target) * torch.log((1 - target) / (1 - rh))).sum()
        loss.backward()
        opt.step()
    return W.detach().numpy().astype(np.float64), cols


@needs_all
class TrainTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        rng = np.random.RandomState(3)
        self.X = (rng.rand(12, 5) < 0.4).astype(np.float32)
        self.X[0] = 1.0
        self.m = np.array([3, 1, 2, 1, 4], dtype=np.float32)

    def test_two_trainings_give_identical_arrays(self):
        import numpy as np
        a = AE.train(self.X, self.m, 6, 0.5, 0.1, 1e-4, 0.01, 40, 0, 1)
        b = AE.train(self.X, self.m, 6, 0.5, 0.1, 1e-4, 0.01, 40, 0, 1)
        for x, y in zip(a[:3], b[:3]):
            self.assertEqual(x.dtype, np.float32)
            self.assertTrue(np.array_equal(x, y))
        self.assertEqual(a[3], b[3])
        self.assertEqual([p for p, _ in a[3]], [4, 8, 12, 16, 20, 24, 28, 32, 36, 40])
        c = AE.train(self.X, self.m, 6, 0.5, 0.1, 1e-4, 0.01, 40, 1, 1)
        self.assertFalse(np.array_equal(a[0], c[0]))                         # another seed, another start

    def test_the_class_model_is_the_model_over_every_feature(self):
        import numpy as np
        for sparsity in (0.0, 0.5):
            start = AE.train(self.X, self.m, 6, sparsity, 0.1, 1e-4, 0.01, 0, 0, 1)[0]     # no pass: the start
            W = AE.train(self.X, self.m, 6, sparsity, 0.1, 1e-4, 0.01, 50, 0, 1)[0]
            lit, cols = literal_model(self.X, self.m, 6, sparsity, 0.1, 1e-4, 0.01, 50, start)
            self.assertLess(float(np.abs(lit - W[:, cols].astype(np.float64)).max()), 1e-5, sparsity)
            # the control: the class model counting each class once is another model
            once = AE.train(self.X, np.ones_like(self.m), 6, sparsity, 0.1, 1e-4, 0.01, 50, 0, 1)[0]
            self.assertGreater(float(np.abs(lit - once[:, cols].astype(np.float64)).max()), 1e-3, sparsity)

    def test_a_pool_gives_the_arrays_of_one_process(self):
        import numpy as np
        kw = {"hidden": 4, "sparsity": 0.5, "target": 0.1, "weight_decay": 1e-4, "rate": 0.01, "passes": 20, "threads": 1}
        tasks = [(f"s{s}", self.X, self.m, {**kw, "seed": s}) for s in range(3)]
        one, pool = AE.train_all(tasks, 1), AE.train_all(tasks, 2)
        self.assertEqual(list(one), ["s0", "s1", "s2"])
        for name in one:
            for a, b in zip(one[name][:3], pool[name][:3]):
                self.assertTrue(np.array_equal(a, b), name)


@needs_numpy
class FitTests(unittest.TestCase):
    def test_the_fit_by_hand_feature_by_feature(self):
        import numpy as np
        W = np.array([[0.5, -1.0, 0.25], [1.5, 0.5, -0.75]], dtype=np.float32)
        b = np.array([0.1, -0.2], dtype=np.float32)
        d = np.array([0.3, 0.6, 0.2], dtype=np.float32)
        X = np.array([[1, 0, 1], [1, 1, 0], [0, 1, 1], [1, 0, 0]], dtype=np.float32)
        m = np.array([2, 1, 3], dtype=np.float32)
        # held out, feature by feature: class 0 has two features (in h0 and h1; in h0 only), class 1 one (in h1), class 2
        # three (one in h0; all three in h1)
        held = [(0, [1, 1]), (0, [1, 0]), (1, [0, 1]), (2, [1, 1]), (2, [0, 1]), (2, [0, 1])]
        S = np.array([[sum(p[h] for j2, p in held if j2 == j) for j in range(3)] for h in range(2)], dtype=np.float32)
        self.assertEqual(S.tolist(), [[2, 0, 1], [1, 1, 3]])
        fit = AE.fit_of(W, b, d, X, m, S, [[1, 0.5]])
        sig = lambda z: 1.0 / (1.0 + math.exp(-z))                         # noqa: E731
        w, bb, dd = W.astype(float).tolist(), b.astype(float).tolist(), d.astype(float).tolist()
        mining = [(j, X[:, j].tolist()) for j in range(3) for _ in range(int(m[j]))]
        mean = [sum(X[:, j].tolist()) / 4 for j in range(3)]

        def rebuilt(present):                                               # the features present → each class rebuilt
            hid = [sig(sum(w[k][j] for j, _ in present) + bb[k]) for k in range(2)]
            return [sum(hid[k] * w[k][j] for k in range(2)) + dd[j] for j in range(3)], hid
        sse = sst = 0.0
        active = output = 0.0
        for r in range(4):
            e, hid = rebuilt([(j, p) for j, p in mining if p[r]])
            active += sum(h > 0.5 for h in hid)
            output += sum(hid)
            for j, p in mining:
                sse += (p[r] - e[j]) ** 2
                sst += (p[r] - mean[j]) ** 2
        self.assertAlmostEqual(fit["recon"], sse / 4, delta=6e-5)
        self.assertAlmostEqual(fit["r2"], 1 - sse / sst, delta=6e-5)
        self.assertAlmostEqual(fit["active"], active / 4, delta=6e-3)
        self.assertAlmostEqual(fit["mean_activation"], output / (4 * 2), delta=6e-5)     # every row, every hidden unit
        sse_h = sst_h = 0.0
        for h in range(2):
            e, _ = rebuilt([(j, p) for j, p in held if p[h]])
            for j, p in held:
                sse_h += (p[h] - e[j]) ** 2
                sst_h += (p[h] - mean[j]) ** 2
        self.assertAlmostEqual(fit["r2_held"], 1 - sse_h / sst_h, delta=6e-5)
        self.assertEqual(fit["curve"], [[1, 0.5]])
        self.assertEqual(list(fit), ["recon", "r2", "mean_activation", "active", "curve", "r2_held"])
        self.assertIsNone(AE.fit_of(W, b, d, X, m, None, [])["r2_held"])          # a dataset model: no held-out fit


# --------------------------------------------------------------------------------------- norms, cosines, ties

@needs_numpy
class TieTests(unittest.TestCase):
    def test_norms_floors_and_entering(self):
        import numpy as np
        W = np.array([[3.0, 0.6, 0.003, -4.0], [4.0, 0.8, 0.004, 3.0]], dtype=np.float32)
        norm, C = AE.cosines_of(W)
        self.assertTrue(np.allclose(norm, [5.0, 1.0, 0.005, 5.0]))
        self.assertAlmostEqual(C[0, 1], 1.0, places=6)
        self.assertAlmostEqual(C[0, 2], 1.0, places=6)
        self.assertAlmostEqual(C[0, 3], 0.0, places=6)
        fl = AE.floors_of(norm, 6.0, 2)
        self.assertAlmostEqual(fl["init"], math.sqrt(6.0 / 8) * math.sqrt(2 / 3.0))
        self.assertAlmostEqual(fl["median"], 3.0, places=6)
        self.assertEqual(fl["none"], 0.0)
        self.assertEqual(AE.enters_of(norm, fl["init"]).tolist(), [True, True, False, True])
        self.assertEqual(AE.enters_of(norm, fl["median"]).tolist(), [True, False, False, True])
        self.assertEqual(AE.enters_of(norm, fl["none"]).tolist(), [True] * 4)
        enters = AE.enters_of(norm, fl["init"])
        self.assertTrue(AE.passes(C, enters, 0, 1, 0.85))
        self.assertFalse(AE.passes(C, enters, 0, 2, 0.85))                    # the same direction, but too short to enter
        self.assertFalse(AE.passes(C, enters, 0, 3, 0.85))

    def test_a_cosine_at_the_threshold_passes(self):
        import numpy as np
        e = np.array([True, True])
        for value, want in ((0.85, True), (0.85 - 0.5e-9, True), (0.85 - 2e-9, False), (0.86, True)):
            C = np.array([[1.0, value], [value, 1.0]])
            self.assertEqual(AE.passes(C, e, 0, 1, 0.85), want, value)
        self.assertTrue(AE.enters_of(np.array([0.5]), 0.5)[0])                 # a norm equal to the floor enters

    def test_stable_at_over_seed_matrices(self):
        import numpy as np
        I, J = np.array([0, 0, 1]), np.array([1, 2, 2])
        values = [np.array([0.96, 0.86, 0.90]), np.array([0.91, 0.84, 0.95]), np.array([0.80, 0.99, 0.95])]
        enters = [np.array([True, True, True]), np.array([True, True, False]), np.array([True, True, True])]
        st = AE.stable_at(values, enters, I, J, [0.80, 0.85, 0.90, 0.95])
        self.assertEqual(st[0.80].tolist(), [3, 2, 2])                        # the seed in which class 2 does not enter
        self.assertEqual(st[0.85].tolist(), [2, 2, 2])
        self.assertEqual(st[0.90].tolist(), [2, 1, 2])
        self.assertEqual(st[0.95].tolist(), [1, 1, 1])

    def test_scan_codes_kept_and_jaccard(self):
        import numpy as np
        C = np.array([[1.0, 0.9, 0.79, 0.86], [0.9, 1.0, 0.95, 0.2], [0.79, 0.95, 1.0, 0.81], [0.86, 0.2, 0.81, 1.0]])
        I, J = AE.scan(C, 0.80)
        self.assertEqual(list(zip(I.tolist(), J.tolist())), [(0, 1), (0, 3), (1, 2), (2, 3)])
        enters = np.array([True, True, False, True])
        self.assertEqual(AE.tied_codes(C, enters, 0.85).tolist(), [0 * 4 + 1, 0 * 4 + 3])
        self.assertEqual(AE.kept_jaccard(np.array([1, 3, 9]), np.array([1, 3, 6, 7])), (3, 0.5, 0.4))
        self.assertEqual(AE.kept_jaccard(np.array([], dtype=np.int64), np.array([], dtype=np.int64)), (0, None, None))

    def test_relations_common_families_and_components(self):
        import numpy as np
        self.assertEqual([AE.relation_of(*x) for x in ((0, 3, 4), (3, 3, 5), (2, 3, 5))], ["exclusive", "nested", "overlapping"])
        X = np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1], [1, 1, 1]], dtype=np.float32)
        I, J = np.array([0, 0, 1]), np.array([1, 2, 2])
        self.assertEqual(AE.common(X, I, J, block=1).tolist(), [2, 2, 2])
        self.assertEqual(AE.components([0, 1, 5, 7], [1, 2, 6, 8]), [3, 2, 2])
        self.assertEqual(AE.components([], []), [])


@needs_scipy
class LinkageTests(unittest.TestCase):
    def test_complete_linkage_on_a_hand_made_matrix(self):
        import numpy as np
        # a–b 0.95, b–c 0.90, a–c 0.60: a chain; d is like a but does not enter; e stands alone with two features
        C = np.full((5, 5), 0.1)
        np.fill_diagonal(C, 1.0)
        for (i, j), v in {(0, 1): 0.95, (1, 2): 0.90, (0, 2): 0.60, (0, 3): 0.99}.items():
            C[i, j] = C[j, i] = v
        enters = np.array([True, True, True, False, True])
        members = [1, 1, 3, 1, 2]
        idx, Z = AE.linkage_of(C, enters)
        self.assertEqual(idx.tolist(), [0, 1, 2, 4])
        clusters = AE.clusters_at(idx, Z, 0.85)
        self.assertNotIn([0, 1, 2], clusters)                                 # the chain does not make one group
        groups = AE.groups_of(clusters, members)
        self.assertEqual(groups, [[0, 1], [2], [4]])                          # learned first, then by features, then by class
        self.assertFalse(any(3 in g for g in groups))                         # a class that does not enter is in no group
        self.assertEqual(AE.pairs_not_tied(groups, C, enters, 0.85), 0)
        self.assertEqual(sorted(len(c) for c in AE.clusters_at(idx, Z, 0.5)), [1, 3])    # looser: the chain is one cluster
        self.assertEqual(AE.groups_of([[1]], [1, 1]), [])                     # one class of one feature: no group
        self.assertTrue(AE.group_passes(C, enters, [0, 1], 0.85))
        self.assertFalse(AE.group_passes(C, enters, [0, 1, 2], 0.85))
        self.assertFalse(AE.group_passes(C, enters, [3], 0.85))
        pair = np.array([[1.0, 0.875], [0.875, 1.0]])                          # exactly at the cosine: joined
        self.assertEqual(AE.clusters_at(*AE.linkage_of(pair, np.array([True, True])), 0.875), [[0, 1]])
        one, none = AE.linkage_of(C, np.array([True, False, False, False, False]))
        self.assertIsNone(none)
        self.assertEqual(AE.clusters_at(one, none, 0.85), [[0]])


# ------------------------------------------------------------------------------------- parts, tops, readings

class PartTests(unittest.TestCase):
    CHEF = canon(AGENT, word("bake"), word("chef", "$x1"))

    def test_the_parts_of_a_pattern(self):
        self.assertEqual(AE.parts(self.CHEF), frozenset({AGENT, word("bake"), word("chef", "$x1"), canon(AGENT, word("bake")),
                                                          canon(AGENT, word("chef", "$x1"))}))   # the two words are not connected
        self.assertEqual(AE.parts(word("bake")), frozenset())

    def test_tops_and_part_of(self):
        feats = [feature(self.CHEF, [0, 1]), feature(canon(AGENT, word("bake")), [0, 1, 2]), feature(word("bake"), [0, 1, 2, 3]),
                 feature(word("pot", "$x1"), [5])]
        self.assertEqual([u.text for u in AE.tops(feats)], [self.CHEF, word("pot", "$x1")])
        # one size: more families first, then the text
        one = [feature(word("bake"), [0]), feature(word("roast"), [0, 1, 2]), feature(word("stew"), [0, 1, 2])]
        self.assertEqual([u.text for u in AE.tops(one)], [word("roast"), word("stew"), word("bake")])
        self.assertTrue(AE.part_of(feats[:1], feats[2:3]))
        self.assertTrue(AE.part_of(feats[2:3], feats[:1]))                    # either way round
        self.assertFalse(AE.part_of(feats[:3], feats[3:]))
        # a feature of several atoms that holds no part of the other list's features is no part, on either side
        self.assertFalse(AE.part_of(feats[3:], feats[:1]))
        self.assertFalse(AE.part_of(feats[:1], feats[3:]))


class ReadingTests(unittest.TestCase):
    def setUp(self):
        self.step = step_of(reading_corpus())
        self.f = by_text(self.step)

    def test_one_top_reads_as_that_pattern(self):
        top = canon(AGENT, word("bake"))
        r = self.step.reading([self.f[AGENT], self.f[word("bake")], self.f[top]])
        self.assertEqual(r, {"kind": "pattern", "pattern": top, "tops": [top], "tops_count": 1})

    def test_two_single_atoms_that_differ_in_a_class_word(self):
        r = self.step.reading([self.f[word("roast")], self.f[word("bake")]])
        self.assertEqual((r["kind"], r["pattern"], r["slots"], r["constants"]), ("frame", "|Member($e1,$c1)|asserted", [["bake", "roast"]], []))
        self.assertEqual(r["tops"], [word("bake"), word("roast")])

    def test_one_word_at_two_places_is_one_slot(self):
        two = lambda v: canon(AGENT, "|Agent($e2,$x1)|asserted", word(v), word(v, "$e2"))   # noqa: E731
        r = self.step.reading([self.f[two("bake")], self.f[two("roast")]])
        self.assertEqual((r["kind"], r["slots"]), ("frame", [["bake", "roast"]]))
        self.assertEqual(r["pattern"], canon(AGENT, "|Agent($e2,$x1)|asserted", word("$c1"), word("$c1", "$e2")))

    def test_two_words_are_two_slots(self):
        chef, cook = canon(AGENT, word("bake"), word("chef", "$x1")), canon(AGENT, word("roast"), word("cook", "$x1"))
        r = self.step.reading([self.f[cook], self.f[chef]])
        self.assertEqual((r["kind"], r["slots"]), ("frame", [["bake", "roast"], ["chef", "cook"]]))
        self.assertEqual(r["tops"], [chef, cook])

    def test_a_top_without_a_fragment_gives_no_reading(self):
        # the shape lift of the roasting's sentence loses the roasting's atom: that top has no fragment, the other has one
        roast, bake = self.f[word("roast")], self.f[word("bake")]
        n, src = AE.instance_of(self.step.V, roast)
        del self.step.corpus.sentences["shape"][n].local[src[0]]
        r = self.step.reading([roast, bake])
        self.assertEqual((r["kind"], r["tops"]), (None, [word("bake"), word("roast")]))
        self.assertEqual(self.step.no_fragment, {word("roast")})

    def test_tops_of_two_shapes_have_no_reading(self):
        r = self.step.reading([self.f[canon(AGENT, word("bake"))], self.f[canon(EXPERIENCER, word("doze"))]])
        self.assertIsNone(r["kind"])
        self.assertEqual(r["tops_count"], 2)

    def test_the_shape_view_reads_no_frame(self):
        step = step_of(reading_corpus(), "shape")
        f = by_text(step)
        r = step.reading([f[canon(AGENT, word("$c1"))], f[canon(EXPERIENCER, word("$c1"))]])
        self.assertIsNone(r["kind"])

    def test_the_tests_of_a_reading(self):
        packs = {canon(AGENT, word("bake")): {"id": "mutual-information-L000007", "status": "note", "plain": "no target", "free": "not confirmed"}}
        reading = {"kind": "pattern", "pattern": canon(AGENT, word("bake"))}
        self.assertEqual(AE.group_tests(reading, packs, None),
                         ({"residual": {"source": "mutual-information-L000007", "status": "note", "free": "not confirmed", "plain": "no target"}}, "note"))
        self.assertEqual(AE.group_tests({"kind": "pattern", "pattern": word("bake")}, packs, None), ({"residual": {"status": "untested"}}, "candidate"))
        self.assertEqual(AE.group_tests(reading, None, None), ({"residual": {"status": "untested"}}, "candidate"))   # not run
        self.assertEqual(AE.group_tests({"kind": None}, packs, None), ({}, "note"))


# ------------------------------------------------------------------------------------------- the alternations

class AlternationTests(unittest.TestCase):
    def test_a_relation_alternation_and_its_orientation(self):
        x, y = feature(canon(THEME, word("stir"))), feature(canon(PATIENT, word("stir")))
        got = AE.relation_alternations(x, y)
        self.assertEqual(len(got), 1)
        one = got[0]
        self.assertEqual(one["key"], (PATIENT, THEME))                        # by (head, atom): the features swapped
        self.assertEqual((one["x"], one["y"]), (y, x))
        self.assertEqual(one["frame"], canon("|_($e1,$x1)|asserted", word("stir")))
        self.assertEqual(AE.relation_alternations(feature(PATIENT), feature(PATIENT.replace("Patient", "Theme")))[0]["key"], (PATIENT, THEME))

    def test_two_atoms_of_one_head_are_no_relation_alternation(self):
        self.assertEqual(AE.relation_alternations(feature(PATIENT), feature(PATIENT)), [])
        self.assertEqual(len(AE.relation_alternations(feature(PATIENT), feature(THEME))), 1)

    def test_the_key_of_a_feature_of_two_events_is_canonical(self):
        # someone stirs and someone else mixes what was stirred: the alternating atom is the second event's
        two = lambda role: canon(AGENT, word("stir"), f"|{role}($e2,$x1)|asserted", word("mix", "$e2"))   # noqa: E731
        x, y = feature(two("Patient")), feature(two("Theme"))
        self.assertIn("|Patient($e2,$x1)|asserted", P.atoms_of(x.text))
        got = AE.relation_alternations(x, y)
        self.assertEqual([one["key"] for one in got], [(PATIENT, THEME)])     # the key a single atom of each would have

    def test_head_and_argument_order_both_changed_is_none(self):
        near = feature(canon(word("pot", "$x1"), "|Near($x1,$x2)|asserted", word("pan", "$x2")))
        under = feature(canon(word("pot", "$x1"), "|Under($x2,$x1)|asserted", word("pan", "$x2")))
        self.assertEqual(AE.relation_alternations(near, under), [])
        self.assertEqual(AE.relation_alternations(feature(PATIENT), feature(canon(PATIENT, word("stir")))), [])   # two sizes

    def test_the_key_of_a_class_word_alternation(self):
        self.assertEqual(AE.orient([["roast", "bake"]]), ((("bake", "roast"),), True))
        self.assertEqual(AE.orient([["bake", "roast"], ["cook", "chef"]]), ((("bake", "roast"), ("cook", "chef")), False))
        self.assertEqual(AE.orient([["roast", "bake"], ["chef", "cook"]]), ((("bake", "roast"), ("cook", "chef")), True))

    def test_two_atoms_of_one_head_are_paired_with_the_fewest_slots(self):
        # a red cup and a red mug: the two class atoms of one thing pair either colour with colour (one slot) or each with
        # the other's (two slots); the alignment keeps the one with one slot
        step = step_of([graph(f"r{k}{w}", f"R{k}", [thing("red"), thing(w)]) for k in range(3) for w in ("cup", "mug")])
        u = by_text(step)
        red = word("red", "$x1")
        one = step.class_alternation(u[canon(red, word("cup", "$x1"))], u[canon(red, word("mug", "$x1"))])
        self.assertEqual((one["key"], one["frame"]), ((("cup", "mug"),), canon(red, word("$c1", "$x1"))))
        cup, mug = (step.fragment(u[canon(red, word(w, "$x1"))])[0] for w in ("cup", "mug"))
        self.assertIsNone(AE.align(cup, cup, 1))                              # nothing differs: no slot, no alignment
        frame = AE.frame_of([cup, mug], 1)
        self.assertEqual((frame["pattern"], frame["slots"]), (canon(red, word("$c1", "$x1")), [["cup", "mug"]]))   # red: no slot

    def test_the_words_a_relation_alternation_looks_up(self):
        def at(x, head):
            return next(i for i, a in enumerate(P.atoms_of(x.text)) if P.head_of(a) == head)
        x = feature(canon(word("stir"), PATIENT, word("pot", "$x1"), "|Member($x2,lid)|asserted", "|On($x2,$x1)|asserted"))
        self.assertEqual(AE.words_of(x, at(x, "Patient")), {"stir"})          # the class of the first argument only, not the pot's
        # an atom inside a clause: its own first argument, not the event that holds the clause nor its participant
        clause = feature(canon(word("say"), "|Theme($e1,$p1)|asserted", "Theme:$e1|Agent($e2,$x1)|asserted", word("cook", "$e2"),
                               word("chef", "$x1")))
        self.assertEqual(AE.words_of(clause, at(clause, "Agent")), {"cook"})
        constant = feature(canon("|Rate(5,$x1)|asserted", word("pot", "$x1")))
        self.assertEqual(AE.words_of(constant, at(constant, "Rate")), set())   # a first argument that is no variable: no word


class AlternationSetTests(unittest.TestCase):
    """The corpus's classes: 1 the stirring (B, C, D); 2 a patient (B, C); 3 the pot (B, D); 4 the baking and the roasting
    (A); 5 the stirred pot's patient (B); 6 the pan (C); 7 the theme (D); 8 the cup and the mug (E)."""

    def setUp(self):
        self.step = step_of(alternation_corpus())
        self.cl = self.step.classes

    def test_the_classes_of_the_corpus(self):
        names = [c.name.text for c in self.cl]
        self.assertEqual(len(names), 8)
        self.assertEqual(self.cl[0].name.text, word("stir"))
        self.assertEqual({len(c.fams) for c in self.cl[3:]}, {3})
        self.assertEqual(class_of(self.step, word("bake")), 3)
        self.assertEqual(class_of(self.step, word("cup", "$x1")), 7)

    def run_set(self, tied=(True, False, True), sources=NOT_RUN, enters=None, cosine=(0.91, 0.83, 0.88)):
        RI, RJ = [1, 4, 4], [6, 5, 6]                                          # the pairs 2·7, 5·6, 5·7
        facts = {"enters": enters or [True] * 8, "enters_seeds": [5, 4, 3, 2, 1, 3, 4, 5], "tied": list(tied),
                 "cosine": list(cosine), "stable": [3, 1, 2]}
        return self.step.alternation_set(RI, RJ, facts, sources)

    def test_inside_a_class_and_across_a_tie(self):
        recs, by_class, by_pair = self.run_set()
        keys = [(r["kind"], r.get("slots"), r.get("atoms")) for r in recs]
        self.assertEqual(keys, [("class", [["bake", "roast"]], None), ("class", [["cup", "mug"]], None),
                                ("class", [["pan", "pot"]], None), ("relation", None, [PATIENT, THEME])])
        self.assertEqual([r["id"] for r in recs], [f"autoencoder-alternation-L00000{k}" for k in range(1, 5)])
        bake, cup, pan, rel = recs
        self.assertEqual(bake["where"], {"classes": [4], "ties": []})
        self.assertEqual((bake["frames"], bake["x"], bake["y"]), (2, word("bake"), word("roast")))   # the smallest pair
        self.assertEqual((bake["tied"], bake["learned"], bake["pair"], bake["cosine"], bake["stable"]),
                         (True, False, None, None, {"pair": None, "class": 2}))   # only a class shows it: no pair, its class's seeds
        self.assertEqual(pan["where"], {"classes": [], "ties": [[5, 6]]})
        self.assertEqual((pan["frames"], pan["tied"], pan["learned"], pan["pair"], pan["cosine"], pan["stable"]),
                         (2, False, False, [5, 6], 0.83, {"pair": 1, "class": None}))
        self.assertEqual(pan["x"], canon(PATIENT, word("pan", "$x1")))       # the features swapped to the key: pan first
        self.assertEqual(rel["where"], {"classes": [], "ties": [[2, 7], [5, 7]]})
        self.assertEqual((rel["frames"], rel["tied"], rel["learned"], rel["pair"], rel["cosine"], rel["stable"]),
                         (4, True, True, [2, 7], 0.91, {"pair": 3, "class": None}))
        self.assertEqual((rel["x"], rel["y"], rel["heads"]), (PATIENT, THEME, ["Patient", "Theme"]))
        self.assertEqual(list(rel), ["id", "kind", "level", "heads", "atoms", "frame", "x", "y", "frames", "support", "example", "where",
                                     "tied", "learned", "pair", "cosine", "stable", "place", "lookup", "status"])
        self.assertEqual([r["place"] for r in recs], [{"class": 4}, {"class": 8}, {"pair": [5, 6]}, {"pair": [2, 7]}])
        self.assertEqual(by_class, {4: {bake["id"]}, 8: {cup["id"]}})
        self.assertEqual(by_pair, {(2, 7): {rel["id"]}, (5, 6): {pan["id"]}, (5, 7): {rel["id"]}})

    def test_an_alternation_names_its_best_pair(self):
        # the relation alternation is shown by 2·7 (cosine 0.91) and 5·7 (0.88): a TIED pair comes before a larger cosine
        rel = self.run_set(tied=(False, False, True))[0][3]
        self.assertEqual((rel["tied"], rel["learned"], rel["pair"], rel["cosine"], rel["stable"]),
                         (True, True, [5, 7], 0.88, {"pair": 2, "class": None}))
        # the row shows it AT that pair: the smallest feature pair of 5 · 7 (the stirred pot's patient, its theme), not the
        # smaller one of 2 · 7 (a patient, a theme), with the families of 5's and 7's features
        pot = word("pot", "$x1")
        self.assertEqual((rel["place"], rel["x"], rel["y"], rel["frame"]),
                         ({"pair": [5, 7]}, canon(pot, PATIENT), canon(pot, THEME), canon(pot, "|_($e1,$x1)|asserted")))
        self.assertEqual((rel["support"], rel["example"]), ({"x": 3, "y": 3, "both": 0, "together": 0, "across": 0}, None))
        self.assertEqual(rel["frames"], 4)                                    # the frames of every place
        # the page names that pair, with its cosine and seeds, not the first of where.ties
        self.assertIn("| pair 5 · 7, cosine 0.880 (+1) | 2 |", AE._relation_row(rel))
        rel = self.run_set(tied=(False, False, False))[0][3]                   # none tied: the larger cosine
        self.assertEqual((rel["tied"], rel["pair"], rel["cosine"], rel["stable"]["pair"]), (False, [2, 7], 0.91, 3))
        self.assertEqual((rel["place"], rel["x"], rel["support"]["x"]), ({"pair": [2, 7]}, PATIENT, 6))
        rel = self.run_set(cosine=[0.88, 0.83, 0.88])[0][3]                   # both tied at one cosine: the smaller pair
        self.assertEqual((rel["pair"], rel["cosine"], rel["stable"]["pair"]), ([2, 7], 0.88, 3))

    def test_tied_and_learned(self):
        recs, _, _ = self.run_set(tied=(False, True, False), enters=[True, True, True, False, True, True, True, True])
        bake, _, pan, rel = recs
        self.assertEqual((bake["tied"], bake["learned"]), (False, False))     # its class does not enter
        self.assertEqual((pan["tied"], pan["learned"]), (True, True))
        self.assertEqual((rel["tied"], rel["learned"]), (False, False))

    def test_support_and_examples(self):
        recs, _, _ = self.run_set()
        bake, cup, pan, _ = recs
        self.assertEqual(bake["support"], {"x": 3, "y": 3, "both": 3, "together": 0, "across": 3})
        fam = min(("mA0", "mA1", "mA2"), key=lambda f: (MI.S._rank(f), int(f[-1])))
        self.assertEqual(bake["example"]["family"], fam)
        self.assertEqual((bake["example"]["x"]["id"], bake["example"]["y"]["id"]), (f"ma{fam[-1]}x", f"ma{fam[-1]}y"))
        self.assertEqual(cup["support"], {"x": 3, "y": 3, "both": 3, "together": 3, "across": 0})
        self.assertEqual(cup["example"]["x"], cup["example"]["y"])            # one sentence holds both, given as both
        self.assertEqual(pan["support"], {"x": 3, "y": 3, "both": 0, "together": 0, "across": 0})
        self.assertIsNone(pan["example"])
        ex = bake["example"]                                                  # the page's examples: two sentences, or one
        self.assertEqual(AE._example(bake), f"x: {ex['x']['text']} / y: {ex['y']['text']}")
        self.assertEqual(AE._example(cup), f"one sentence holds both: {cup['example']['x']['text']}")
        self.assertEqual(AE._example(pan), "(no example)")

    def test_a_pattern_stands_on_its_first_sample_match(self):
        # the baking pattern stands in A0–A2; of its sample matches, the one of the family whose name ranks first
        u = by_text(self.step)[canon(AGENT, word("bake"))]
        self.assertEqual(len(u.sample), 2)
        n, atoms = AE.instance_of(self.step.V, u)
        fam = min(("mA0", "mA1", "mA2"), key=lambda f: (MI.S._rank(f), int(f[-1])))
        self.assertEqual(self.step.V.sents[n].id, f"ma{fam[-1]}x")
        self.assertEqual(len(atoms), 2)

    def test_a_relation_alternation_with_units_of_two_classes(self):
        # the units of the two classes of its first argument: one admitted, one a note; it counts as admitted
        role = {("stir", frozenset(("Patient", "Theme"))): {"id": "role-filler-U000001", "status": "admitted"},
                ("mix", frozenset(("Patient", "Theme"))): {"id": "role-filler-U000002", "status": "note"}}
        lookup, _ = AE.alternation_lookup("relation", (PATIENT, THEME), {"stir", "mix"}, "lexicalized", None, role)
        self.assertEqual(lookup["role_filler"], [{"id": "role-filler-U000001", "status": "admitted", "class": "stir"},
                                                 {"id": "role-filler-U000002", "status": "note", "class": "mix"}])
        rec = {"kind": "relation", "tied": True, "learned": True, "lookup": lookup}
        counts = self.step.alternation_counts([rec])["relation"]
        self.assertEqual((counts["role_filler"]["learned"], counts["without_unit"]["learned"]), ({"with a unit": 1, "admitted": 1}, 0))

    def test_the_look_ups_of_the_records(self):
        paraphrase = ({frozenset(("bake", "roast")): {"id": "paraphrase-E000001", "status": "admitted"}},
                      {(L.canonical("|_($e1,$x1)|asserted"), frozenset(("Patient", "Theme"))): {"id": "paraphrase-E000009", "status": "note"}})
        role = {("stir", frozenset(("Patient", "Theme"))): {"id": "role-filler-U000002", "status": "admitted"},
                ("pot", frozenset(("Patient", "Theme"))): {"id": "role-filler-U000001", "status": "rejected"}}
        recs, _, _ = self.run_set(sources={"mutual_information": {}, "paraphrase": paraphrase, "role_filler": role})
        bake, cup, _, rel = recs
        self.assertEqual((bake["lookup"], bake["status"]), ({"paraphrase": {"id": "paraphrase-E000001", "status": "admitted"}}, "admitted"))
        self.assertEqual((cup["lookup"], cup["status"]), ({"paraphrase": None}, "candidate"))      # never proposed: untested
        # the role-filler units of the class of the alternating atom's first argument, the stirring — not of the pot
        self.assertEqual(rel["lookup"], {"paraphrase": {"id": "paraphrase-E000009", "status": "note"},
                                         "role_filler": [{"id": "role-filler-U000002", "status": "admitted", "class": "stir"}]})
        self.assertEqual(rel["status"], "note")
        recs, _, _ = self.run_set()
        self.assertEqual((recs[0]["lookup"], recs[0]["status"]), ({"paraphrase": "not run"}, "candidate"))
        self.assertEqual(recs[3]["lookup"], {"paraphrase": "not run", "role_filler": "not run"})

    def test_the_shape_view_has_relation_alternations_only(self):
        step = step_of(alternation_corpus(), "shape")
        n = len(step.classes)
        i, j = sorted((class_of(step, PATIENT), class_of(step, THEME)))
        role = {("stir", frozenset(("Patient", "Theme"))): {"id": "role-filler-U000002", "status": "admitted"}}
        recs, _, by_pair = step.alternation_set([i], [j], {"enters": [True] * n, "enters_seeds": [1] * n, "tied": [True],
                                                           "cosine": [0.9], "stable": [2]},
                                                {"mutual_information": {}, "paraphrase": None, "role_filler": role})
        self.assertTrue(recs)
        self.assertEqual({r["kind"] for r in recs}, {"relation"})          # no class word to alternate: they are variables
        self.assertTrue(all(r["id"].startswith("autoencoder-alternation-S") for r in recs))
        rel = next(r for r in recs if r["atoms"] == [PATIENT, THEME])
        self.assertEqual(rel["lookup"]["role_filler"], [])                   # the shape view looks up no class word
        self.assertEqual(by_pair, {(i + 1, j + 1): {r["id"] for r in recs}})


def places_corpus() -> list[dict]:
    """Nine mining families: someone bakes and something is roasted (F0–F2, two sentences); someone roasts and something
    is baked (F3–F5); a thing is baked and a thing is roasted (F6–F8: in one sentence in F6, apart in F7 and F8). Its
    classes: 1 the baking and the roasting (F0–F8), 2 an agent and a patient (F0–F5), 3 the agent baking and the patient
    roasted (F0–F2), 4 the agent roasting and the patient baked (F3–F5), 5 the theme, baked or roasted (F6–F8). The baking
    and the roasting alternate inside classes 1 and 5 and across 3 · 4; an agent and a patient inside class 2 and across
    3 · 4."""
    out = []
    for f in range(9):
        if f < 3:
            scenes = [act("bake"), act("roast", "Patient")]
        elif f < 6:
            scenes = [act("roast"), act("bake", "Patient")]
        elif f == 6:
            scenes = [act("bake", "Theme") + act("roast", "Theme", e="sk_e_2", x="sk_x_2", inst="q2")]
        else:
            scenes = [act("bake", "Theme"), act("roast", "Theme")]
        out += [graph(f"p{f}s{k}", f"P{f}", atoms) for k, atoms in enumerate(scenes)]
    return out


class PlaceTests(unittest.TestCase):
    """An alternation shown at several places — inside two classes and across a recorded pair — and its record's PLACE,
    with the representative pair taken there; the recorded pair is 3 · 4 (class indices 2 and 3), the facts by hand."""

    def setUp(self):
        self.step = step_of(places_corpus())
        self.families = {c.number: len(c.fams) for c in self.step.classes}

    def records(self, tied: bool, enters, seeds=(1, 5, 4, 4, 4), sources=NOT_RUN) -> list[dict]:
        facts = {"enters": list(enters), "enters_seeds": list(seeds), "tied": [tied], "cosine": [0.9], "stable": [3 if tied else 0]}
        return self.step.alternation_set([2], [3], facts, sources)[0]

    def test_the_classes_of_the_toy(self):
        texts = [sorted(u.text for u in c.members) for c in self.step.classes]
        self.assertEqual(texts, [sorted([word("bake"), word("roast")]), sorted([AGENT, PATIENT]),
                                 sorted([canon(AGENT, word("bake")), canon(PATIENT, word("roast"))]),
                                 sorted([canon(AGENT, word("roast")), canon(PATIENT, word("bake"))]),
                                 sorted([THEME, canon(THEME, word("bake")), canon(THEME, word("roast"))])])
        self.assertEqual([len(c.fams) for c in self.step.classes], [9, 6, 3, 3, 3])
        recs = self.records(True, [True] * 5)
        self.assertEqual([(r["kind"], r["where"]) for r in recs], [("class", {"classes": [1, 5], "ties": [[3, 4]]}),
                                                                   ("relation", {"classes": [2], "ties": [[3, 4]]})])

    def test_a_learned_alternation_is_shown_at_its_pair(self):
        bake, rel = self.records(True, [True] * 5)
        # not the smallest pair anywhere (the baking and the roasting themselves, in class 1): the smallest at 3 · 4
        self.assertEqual((bake["learned"], bake["place"], bake["x"], bake["y"], bake["frame"], bake["frames"]),
                         (True, {"pair": [3, 4]}, canon(AGENT, word("bake")), canon(AGENT, word("roast")), canon(AGENT, word("$c1")), 4))
        self.assertEqual((bake["support"], bake["example"]), ({"x": 3, "y": 3, "both": 0, "together": 0, "across": 0}, None))
        self.assertEqual((rel["place"], rel["x"], rel["y"]), ({"pair": [3, 4]}, canon(AGENT, word("bake")), canon(PATIENT, word("bake"))))
        self.assertEqual(AE._where(bake), "pair 3 · 4, cosine 0.900; class 1 (+1)")   # classes 1 and 5 show it too

    def test_a_class_only_alternation_is_shown_in_its_first_class_that_enters(self):
        # class 1 does not enter s0 and enters one seed model; class 5 enters, and four seed models
        bake, rel = self.records(False, [False, True, True, True, True])
        self.assertEqual((bake["tied"], bake["learned"], bake["place"], bake["stable"]), (True, False, {"class": 5}, {"pair": 0, "class": 4}))
        self.assertEqual((bake["x"], bake["y"], bake["frame"]), (canon(THEME, word("bake")), canon(THEME, word("roast")), canon(THEME, word("$c1"))))
        self.assertEqual(bake["support"], {"x": 3, "y": 3, "both": 3, "together": 1, "across": 2})   # one sentence of F6 holds both
        self.assertIn(bake["example"]["family"], ("P7", "P8"))
        self.assertIn(f"| class 5, 3 families (+1) |", AE._class_row(bake, self.families))
        self.assertEqual((rel["place"], rel["stable"]), ({"class": 2}, {"pair": 0, "class": 5}))
        counts = self.step.alternation_counts([bake, rel])["class"]
        self.assertEqual(counts["class_only_families"], {"1": 0, "2": 0, "3-4": 1, "5-9": 0, "10+": 0})     # class 5's, not class 1's
        self.assertEqual(counts["never_proposed"]["class_only"], {"across_only": 0, "together": 0, "no_family": 0})   # not looked up
        read = {"mutual_information": {}, "paraphrase": ({}, {}), "role_filler": None}                   # read: never proposed
        counts = self.step.alternation_counts(self.records(False, [False, True, True, True, True], sources=read))["class"]
        self.assertEqual(counts["never_proposed"], {"learned": {"across_only": 0, "together": 0, "no_family": 0},
                                                    "class_only": {"across_only": 0, "together": 1, "no_family": 0}})
        unit = {"mutual_information": {}, "role_filler": None,
                "paraphrase": ({frozenset(("bake", "roast")): {"id": "paraphrase-E000001", "status": "admitted"}}, {})}
        counts = self.step.alternation_counts(self.records(False, [False, True, True, True, True], sources=unit))["class"]
        self.assertEqual(counts["never_proposed"]["class_only"], {"across_only": 0, "together": 0, "no_family": 0})   # proposed

    def test_an_alternation_that_is_not_tied_is_shown_at_its_pair(self):
        bake, rel = self.records(False, [False] * 5)
        self.assertEqual((bake["tied"], bake["place"], bake["x"]), (False, {"pair": [3, 4]}, canon(AGENT, word("bake"))))
        self.assertEqual((rel["tied"], rel["place"]), (False, {"pair": [3, 4]}))
        alone = self.step.alternation_set([], [], {"enters": [False] * 5, "enters_seeds": [0] * 5, "tied": [], "cosine": [],
                                                  "stable": []}, NOT_RUN)[0]
        self.assertEqual([(r["place"], r["x"]) for r in alone], [({"class": 1}, word("bake")), ({"class": 2}, AGENT)])   # no pair: the first class


# ----------------------------------------------------------------------------------------------- the look-ups

class LookupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for module in (AE, MI):
            self.addCleanup(setattr, module, "RUNS", module.RUNS)
            module.RUNS = self.tmp.name
        self.run_dir = os.path.join(self.tmp.name, "toy")

    def write(self, rel: str, recs: list[dict]):
        path = os.path.join(self.run_dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    def test_the_three_sources_read_from_their_files(self):
        pattern = canon(AGENT, word("bake"))
        self.write("mutual_information/packs.lexicalized.jsonl",
                   [{"id": "mutual-information-L000003", "pattern": {"atoms": P.atoms_of(pattern)}, "status": "admitted",
                     "tests": {"residual": {"status": "admitted"}, "residual_free": {"status": "admitted"}}}])
        self.write("paraphrase/candidates.jsonl", [
            {"id": "paraphrase-E000001", "status": "rejected", "pattern": {"kind": "class", "atoms": ["bake ↔ roast"]}},
            {"id": "paraphrase-E000002", "status": "note", "pattern": {"kind": "substitution",
                                                                     "atoms": ["L:|Patient($e1,$x1)|asserted", "R:|Theme($e1,$x1)|asserted"]}},
            {"id": "paraphrase-E000003", "status": "note", "pattern": {"kind": "substitution",
                                                                     "atoms": ["L:Not|At($e1,$x1)|asserted", "R:|To($e1,$x1)|asserted"]}},
            {"id": "paraphrase-E000004", "status": "note", "pattern": {"kind": "substitution",
                                                                     "atoms": ["L:|Near($e1,$x1)|asserted", "R:|Near($e1,$x1)|asserted",
                                                                               "R:|Member($x1,pot)|asserted"]}},
            {"id": "paraphrase-E000005", "status": "admitted", "pattern": {"kind": "class", "atoms": ["roast ↔ bake"]}}])   # 2nd
        self.write("role_filler/candidates.jsonl", [
            {"id": "role-filler-U000001", "status": "admitted", "pattern": {"a": "stir", "b": "stir", "map": [["Patient", "Theme"]]}},
            {"id": "role-filler-U000002", "status": "note", "pattern": {"a": "stir", "b": "mix", "map": [["Patient", "Theme"]]}},
            {"id": "role-filler-U000003", "status": "note", "pattern": {"a": "bake", "b": "bake", "map": [["Agent", "Theme"], ["Patient", "Of"]]}},
            {"id": "role-filler-U000004", "status": "admitted", "pattern": {"a": "pot", "b": "pan", "map": [["Near", "On"]]}}])
        src = AE.sources_of("toy", ["lexicalized", "shape"])
        self.assertEqual(src["mutual_information"]["lexicalized"],
                         {pattern: {"id": "mutual-information-L000003", "status": "admitted", "plain": "admitted", "free": "admitted"}})
        self.assertIsNone(src["mutual_information"]["shape"])                 # a source not run
        classes, relations = src["paraphrase"]
        self.assertEqual(classes, {frozenset(("bake", "roast")): {"id": "paraphrase-E000001", "status": "rejected"}})
        self.assertEqual(relations, {(L.canonical("|_($e1,$x1)|asserted"), frozenset(("Patient", "Theme"))):
                                     {"id": "paraphrase-E000002", "status": "note"}})   # other scopes, three atoms: none
        self.assertEqual(src["role_filler"], {("stir", frozenset(("Patient", "Theme"))): {"id": "role-filler-U000001", "status": "admitted"}})
        reading = {"kind": "pattern", "pattern": pattern}
        self.assertEqual(AE.group_tests(reading, src["mutual_information"]["lexicalized"], src["paraphrase"])[1], "admitted")
        lk, status = AE.alternation_lookup("class", (("bake", "roast"),), set(), "lexicalized", src["paraphrase"], src["role_filler"])
        self.assertEqual((lk, status), ({"paraphrase": {"id": "paraphrase-E000001", "status": "rejected"}}, "rejected"))
        lk, status = AE.alternation_lookup("relation", (PATIENT, THEME), {"stir"}, "lexicalized", src["paraphrase"], src["role_filler"])
        self.assertEqual(lk["role_filler"], [{"id": "role-filler-U000001", "status": "admitted", "class": "stir"}])
        lk, _ = AE.alternation_lookup("relation", (PATIENT, THEME), {"stir"}, "shape", src["paraphrase"], src["role_filler"])
        self.assertEqual(lk["role_filler"], [])                               # the shape view looks up no class word

    def test_missing_sources_are_not_run(self):
        src = AE.sources_of("toy", ["lexicalized"])
        self.assertEqual(src, {"mutual_information": {"lexicalized": None}, "paraphrase": None, "role_filler": None})
        self.assertEqual(AE.alternation_lookup("class", (("a", "b"), ("c", "d")), set(), "lexicalized", None, None),
                         ({"paraphrase": "not run"}, "candidate"))
        self.assertEqual(AE.alternation_lookup("class", (("a", "b"),), set(), "lexicalized", None, None),
                         ({"paraphrase": "not run"}, "candidate"))
        self.assertEqual(AE.outcome("not run"), "not run")                     # a source not run is not "never proposed"
        self.assertEqual(AE.outcome(None), "never proposed")                   # read, and no such unit
        self.assertEqual(AE.outcome({"id": "u1", "status": "rejected"}), "rejected")
        self.assertEqual(AE.OUTCOMES[-2:], ("never proposed", "not run"))

    def test_a_relation_unit_written_with_other_variables(self):
        self.write("paraphrase/candidates.jsonl", [
            {"id": "paraphrase-E000005", "status": "admitted", "pattern": {"kind": "substitution",
                                                                         "atoms": ["L:|Patient($e2,$x3)|asserted", "R:|Theme($e2,$x3)|asserted"]}}])
        src = AE.sources_of("toy", ["lexicalized"])
        lk, _ = AE.alternation_lookup("relation", (PATIENT, THEME), set(), "lexicalized", src["paraphrase"], None)
        self.assertEqual(lk, {"paraphrase": {"id": "paraphrase-E000005", "status": "admitted"}, "role_filler": "not run"})

    def test_the_status_rules(self):
        units = {frozenset(("bake", "roast")): {"id": "u1", "status": "admitted"}, frozenset(("bake", "stew")): {"id": "u2", "status": "admitted"},
                 frozenset(("roast", "stew")): {"id": "u3", "status": "rejected"}}
        frame = {"kind": "frame", "slots": [["bake", "roast", "stew"]]}
        tests, status = AE.group_tests(frame, None, (units, {}))
        self.assertEqual([p["words"] for p in tests["contrast"]["pairs"]], [["bake", "roast"], ["bake", "stew"], ["roast", "stew"]])
        self.assertEqual(status, "candidate")                                  # two statuses
        units[frozenset(("roast", "stew"))]["status"] = "admitted"
        self.assertEqual(AE.group_tests(frame, None, (units, {}))[1], "admitted")   # every pair found, one status
        # one pair with a unit is not every pair, even when that unit's status is the one a missing unit is listed with
        lone = {frozenset(("bake", "roast")): {"id": "u4", "status": "untested"}}
        self.assertEqual(AE.group_tests({"kind": "frame", "slots": [["bake", "roast", "stew"]]}, None, (lone, {}))[1], "candidate")
        tests, status = AE.group_tests({"kind": "frame", "slots": [["bake", "pan"]]}, None, (units, {}))
        self.assertEqual((tests["contrast"]["pairs"], status), ([{"words": ["bake", "pan"], "source": None, "status": "untested"}], "candidate"))
        # every unordered pair once, in the order of first appearance over the sorted slots
        tests, _ = AE.group_tests({"kind": "frame", "slots": [["bake", "roast", "bake"], ["roast", "bake", "pan"]]}, None, (units, {}))
        self.assertEqual([p["words"] for p in tests["contrast"]["pairs"]], [["bake", "roast"], ["roast", "pan"], ["bake", "pan"]])
        lk, status = AE.alternation_lookup("class", (("bake", "roast"), ("chef", "cook")), set(), "lexicalized", (units, {}), {})
        self.assertEqual((lk, status), ({"paraphrase": [{"id": "u1", "status": "admitted"}, None]}, "candidate"))
        self.assertEqual(AE.alternation_lookup("relation", (PATIENT, THEME), set(), "lexicalized", (units, {}), {})[1], "note")


# ------------------------------------------------------------------------------------------------- datasets

class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.step = step_of(dataset_corpus())

    def test_the_dataset_model_s_classes(self):
        if not HAVE["numpy"]:
            self.skipTest("numpy is needed")
        X, S, _, cls, rows = self.step.data("a", "members")
        self.assertEqual((rows, S), (3, None))
        self.assertEqual(X.shape, (3, len(cls)))
        bake, doze = word("bake"), word("doze", "$e1")
        # in `a` the baking and the dozing stand in the same two families: one class there, two in the view
        self.assertNotEqual(class_of(self.step, bake), class_of(self.step, doze))
        joint = next(c for c in cls if bake in {u.text for u in c.members})
        self.assertIn(doze, {u.text for u in joint.members})
        self.assertFalse(any(word("pot", "$x1") in {u.text for u in c.members} for c in cls))   # the pot has no family in `a`
        rows_b = self.step.data("b", "members")[4]
        self.assertEqual(rows_b, 3)
        self.assertEqual(self.step.models()[-2:], [("d-a", {**self.step.models()[0][1], "source": "a"}),
                                                   ("d-b", {**self.step.models()[0][1], "source": "b"})])

    @needs_numpy
    def test_within_a_dataset(self):
        import numpy as np
        C = np.array([[1.0, 0.9, 0.2], [0.9, 1.0, 0.86], [0.2, 0.86, 1.0]])
        enters = np.array([True, True, False])
        kx, ky = np.array([-1, 0, 0, 1]), np.array([1, 0, 1, 2])
        absent, same, cos, ok = AE.within_of(kx, ky, C, enters, 0.85)
        got = [AE.within_entry(2, 1, *x) for x in zip(absent, same, cos, ok)]
        self.assertEqual(got[0], {"families": [2, 1], "cosine": None, "same": False, "passes": None})     # a name absent there
        self.assertEqual(got[1], {"families": [2, 1], "cosine": 1.0, "same": True, "passes": True})      # one class there
        self.assertEqual(got[2], {"families": [2, 1], "cosine": 0.9, "same": False, "passes": True})     # the ordinary case
        self.assertEqual(got[3]["passes"], False)                              # the cosine reaches it, a class does not enter

    def test_no_dataset_model_with_one_dataset_or_without_twins(self):
        self.assertFalse([n for n, _ in step_of(alternation_corpus()).models() if n.startswith("d-")])
        self.assertEqual([n for n, _ in step_of(dataset_corpus(), twins=False).models()], ["s0", "s1"])
        names = [n for n, _ in step_of(dataset_corpus(), sparsity=0).models()]
        self.assertEqual(names, ["s0", "s1", "once", "h64", "h128", "x2", "d-a", "d-b"])   # no plain twin without sparsity

    @needs_numpy
    def test_a_model_s_stored_parameters_name_its_own_matrix(self):
        import numpy as np
        specs = dict(self.step.models())
        got = {}
        for name in ("s0", "once", "d-a", "d-b"):
            X, _, m, _, _ = self.step.data(specs[name]["source"], specs[name]["weight"])
            if name == "once":
                self.assertEqual(m.tolist(), [1.0] * len(m))
            stored = self.step.stored_params(specs[name])
            self.assertEqual(stored["matrix"], hashlib.sha256(bytes(int(v) for v in X.ravel())
                                                              + b"".join(struct.pack("=q", int(v)) for v in m)).hexdigest(), name)
            self.assertEqual((stored["rows"], stored["classes"]), X.shape)
            self.assertEqual(list(stored), ["hidden", "sparsity", "target", "weight_decay", "rate", "passes", "seed", "weight",
                                            "threads", "rows", "classes", "matrix"])
            self.assertEqual(stored["threads"], self.step.params["threads"])  # the run's threads: the weights can depend on them
            got[name] = stored["matrix"]
        self.assertEqual(len(set(got.values())), 4)                           # each model's own matrix
        self.assertNotIn("matrix", self.step.stored_params(specs["s0"], matrix=False))   # the report's parameters
        self.assertEqual(AE.matrix_hash(np.array([[1, 0], [1, 1]], dtype=np.float32), np.array([3, 1], dtype=np.float32)),
                         hashlib.sha256(bytes([1, 0, 1, 1]) + struct.pack("=2q", 3, 1)).hexdigest())


@needs_numpy
class StoredWeightsTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.X = np.array([[1, 0, 1], [0, 1, 1]], dtype=np.float32)
        self.m = np.array([2, 1, 1], dtype=np.float32)
        self.W, self.b, self.d = np.ones((2, 3), dtype=np.float32), np.zeros(2, dtype=np.float32), np.zeros(3, dtype=np.float32)
        self.want = {"hidden": 2, "sparsity": 0.5, "target": 0.1, "weight_decay": 1e-4, "rate": 0.01, "passes": 5, "seed": 0,
                     "weight": "members", "threads": 2, "rows": 2, "classes": 3, "matrix": AE.matrix_hash(self.X, self.m)}

    def load(self, stored: dict):
        AE.save_model(self.tmp.name, "shape", "s0", stored, self.W, self.b, self.d, [[5, 0.25]], 0.1)
        return AE.load_model(self.tmp.name, "toy", "shape", "s0", self.want)

    def test_weights_of_another_matrix_of_the_same_shape_are_refused(self):
        other = self.X.copy()
        other[0, 0] = 0.0                                                      # one cell: the same shape, another matrix
        for stored, said in (({**self.want, "matrix": AE.matrix_hash(other, self.m)}, "were trained on another matrix"),
                             ({**self.want, "matrix": AE.matrix_hash(self.X, self.m * 0 + 1)}, "were trained on another matrix"),
                             ({k: v for k, v in self.want.items() if k != "matrix"}, "do not say which matrix they were trained on")):
            with self.assertRaises(AE.Refusal) as got:
                self.load(stored)
            self.assertEqual(str(got.exception), f"from-weights: model shape.s0: the stored weights {said}")
        W, _, _, curve, seconds = self.load(dict(self.want))                  # its own matrix: read
        self.assertTrue((W == self.W).all())
        self.assertEqual((curve, seconds), ([[5, 0.25]], 0.1))

    def test_a_missing_file_or_another_parameter_is_refused(self):
        with self.assertRaises(AE.Refusal) as got:
            AE.load_model(self.tmp.name, "toy", "shape", "s1", self.want)
        self.assertEqual(str(got.exception), "from-weights: model shape.s1: fusenf/runs/toy/autoencoder/weights/shape.s1.json is missing")
        with self.assertRaises(AE.Refusal) as got:
            self.load({**self.want, "passes": 6})
        self.assertEqual(str(got.exception), "from-weights: model shape.s0: passes is 6 in the stored weights, the run would train 5")

    def test_weights_of_another_shape_are_refused(self):
        import numpy as np
        self.W = np.ones((2, 4), dtype=np.float32)                             # the parameters agree, the array does not
        with self.assertRaises(AE.Refusal) as got:
            self.load(dict(self.want))
        shown = "from-weights: model shape.s0: fusenf/runs/toy/autoencoder/weights/shape.s0"
        self.assertEqual(str(got.exception), f"{shown}.W.npy has the shape (2, 4), the run needs (2, 3)")
        for name, wrong, said in (("b", np.zeros(3, dtype=np.float32), ".b.npy has the shape (3,), the run needs (2,)"),
                                  ("d", np.zeros(4, dtype=np.float32), ".d.npy has the shape (4,), the run needs (3,)")):
            self.W, self.b, self.d = np.ones((2, 3), dtype=np.float32), np.zeros(2, dtype=np.float32), np.zeros(3, dtype=np.float32)
            setattr(self, name, wrong)                                         # W agrees, this vector does not: it is named
            with self.assertRaises(AE.Refusal, msg=name) as got:
                self.load(dict(self.want))
            self.assertEqual(str(got.exception), shown + said)

    def test_weights_of_another_number_of_threads_are_refused(self):
        for stored, said in (({**self.want, "threads": 4}, "threads is 4 in the stored weights, the run would train 2"),
                             ({k: v for k, v in self.want.items() if k != "threads"},
                              "threads is None in the stored weights, the run would train 2")):
            with self.assertRaises(AE.Refusal) as got:
                self.load(stored)
            self.assertEqual(str(got.exception), f"from-weights: model shape.s0: {said}")


# ------------------------------------------------------------------------------------------------ end to end

def strip_seconds(x):
    if isinstance(x, dict):
        return {k: strip_seconds(v) for k, v in x.items() if k != "seconds"}
    if isinstance(x, list):
        return [strip_seconds(v) for v in x]
    return x


def but_time(page: str) -> list[str]:
    return [line for line in page.splitlines()[1:] if not line.startswith("- time (s):")]


@needs_all
class EndToEndTests(unittest.TestCase):
    PARAMS = dict(passes=80, seeds=2, workers=1, threads=1, hidden=6, record_floor=0.5, cosine=0.6)

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for module in (AE, MI):
            self.addCleanup(setattr, module, "RUNS", module.RUNS)
            module.RUNS = self.tmp.name
        self.out = os.path.join(self.tmp.name, "toy")
        os.makedirs(self.out)
        self.graphs = alternation_corpus(datasets=True, held=True) + dataset_corpus()
        with open(os.path.join(self.out, "graphs.jsonl"), "w", encoding="utf-8") as fh:
            for g in self.graphs:
                fh.write(json.dumps(g) + "\n")

    def files(self) -> dict[str, bytes]:
        out = {}
        for root, _, names in os.walk(os.path.join(self.out, AE.OUT)):
            for n in names:
                path = os.path.join(root, n)
                with open(path, "rb") as fh:
                    out[os.path.relpath(path, self.out)] = fh.read()
        return out

    def report(self) -> dict:
        with open(os.path.join(self.out, AE.REPORT), encoding="utf-8") as fh:
            return json.load(fh)

    def page(self) -> str:
        with open(os.path.join(self.out, AE.PAGE), encoding="utf-8") as fh:
            return fh.read()

    def test_a_run_its_repeat_its_weights_and_its_page(self):
        res = AE.run("toy", AE.params_of(**self.PARAMS), write=True, **QUIET)
        first, report1, page1 = self.files(), self.report(), self.page()
        for view in ("lexicalized", "shape"):
            for kind in AE.KINDS:
                self.assertIn(os.path.join(AE.OUT, f"{kind}.{view}.jsonl"), first)
            for model in ("s0", "s1", "plain", "once", "h64", "h128", "x2", "d-a", "d-b"):
                for suffix in (".W.npy", ".b.npy", ".d.npy", ".json"):
                    self.assertIn(os.path.join(AE.OUT, "weights", f"{view}.{model}{suffix}"), first)
        self.assertFalse({"records", "arrays"} & set(report1["views"]["lexicalized"]))   # the report holds counts only
        self.assertNotIn("page", report1)
        self.assertEqual(res["page"], page1)
        v = report1["views"]["lexicalized"]
        self.assertEqual(list(v["ties"]), ["recorded", "tied", "in_groups", "group_pairs_not_tied", "by_cosine", "by_floor",
                                           "by_entering", "by_seeds", "by_shared", "labels", "no_part_of", "seeds"])
        self.assertEqual(list(v["classes"])[-2:], ["entering_by_families", "entering_by_seeds"])
        self.assertEqual(v["ties"]["group_pairs_not_tied"], 0)
        self.assertEqual(list(v["groups"])[-3:], ["no_fragment", "single_ties", "frames_without_unit"])
        self.assertEqual(list(v["alternations"]["class"])[-2:], ["class_only_families", "never_proposed"])
        with open(os.path.join(self.out, AE.OUT, "weights", "lexicalized.d-a.json"), encoding="utf-8") as fh:
            stored = json.load(fh)["params"]
        self.assertEqual(list(stored), ["hidden", "sparsity", "target", "weight_decay", "rate", "passes", "seed", "weight", "threads",
                                        "rows", "classes", "matrix"])
        self.assertEqual((stored["threads"], v["models"]["d-a"]["params"]["threads"]), (1, 1))
        self.assertNotIn("matrix", v["models"]["d-a"]["params"])              # the report gives the training's parameters only
        self.assertEqual(v["groups"]["no_fragment"], 0)
        self.assertEqual(list(v["models"]), ["s0", "s1", "plain", "once", "h64", "h128", "x2", "d-a", "d-b"])
        self.assertEqual(set(v["datasets"]), {"a", "b"})
        self.assertEqual(list(v["classes"]["by_families"]), ["1", "2", "3-4", "5-9", "10+"])
        self.assertEqual(sum(v["classes"]["by_families"].values()), v["classes"]["total"])

        AE.run("toy", AE.params_of(**self.PARAMS), write=True, **QUIET)       # again: the same records and weights
        second = self.files()
        self.assertEqual(sorted(first), sorted(second))
        for name, data in first.items():
            if name.endswith(".json"):
                self.assertEqual(strip_seconds(json.loads(data)), strip_seconds(json.loads(second[name])), name)
            else:
                self.assertEqual(data, second[name], name)
        report2 = self.report()
        self.assertEqual(strip_seconds(report1), strip_seconds(report2))
        self.assertEqual(but_time(page1), but_time(self.page()))

        AE.run("toy", AE.params_of(**self.PARAMS), write=True, from_weights=True, **QUIET)   # nothing trained
        third = self.files()
        self.assertEqual(sorted(second), sorted(third))
        for name, data in second.items():
            self.assertEqual(data, third[name], name)                       # the same records; the weights read, not written
        report3 = self.report()
        self.assertEqual(strip_seconds(report1), strip_seconds(report3))
        for view in ("lexicalized", "shape"):                              # a loaded model's seconds are the stored ones
            self.assertEqual({k: m["seconds"] for k, m in report3["views"][view]["models"].items()},
                             {k: m["seconds"] for k, m in report2["views"][view]["models"].items()})
        self.assertEqual(but_time(page1), but_time(self.page()))

        before = self.page()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(M.main(["autoencoder", "--run", "toy", "--summary-only"]), 0)
        again = self.page()
        self.assertEqual(again.split("\n", 1)[1], before.split("\n", 1)[1])       # the same page but for its first line
        self.assertTrue(again.startswith("# Autoencoder baseline of run `toy` — "))

    def test_the_records_hold_together(self):
        res = AE.run("toy", AE.params_of(**self.PARAMS), write=False, **QUIET)
        self.assertFalse(os.path.exists(os.path.join(self.out, AE.OUT)))     # without write nothing is written
        self.assertFalse(os.path.exists(os.path.join(self.out, AE.REPORT)))
        for view in ("lexicalized", "shape"):
            v = res["views"][view]
            recs = v["records"]
            classes, ties, groups, alts = recs["classes"], recs["ties"], recs["groups"], recs["alternations"]
            self.assertEqual(set(v["arrays"]), set(v["models"]))
            self.assertEqual(v["ties"]["recorded"], len(ties))                 # the counts stay beside the lists
            self.assertEqual(v["classes"]["total"], len(classes))
            self.assertEqual([c["class"] for c in classes], list(range(1, len(classes) + 1)))
            members = {c["class"]: c["members"] for c in classes}
            cosines = [t["cosine"] for t in ties]
            self.assertEqual(cosines, sorted(cosines, reverse=True))
            for t in ties:
                self.assertTrue(t["a"] < t["b"])
                self.assertGreaterEqual(t["cosine"], 0.5 - 1e-6)
                self.assertEqual(len(t["cosines"]), 2)
                if abs(t["cosine"] - 0.6) > 2e-6:
                    self.assertEqual(t["passes"], t["cosine"] >= 0.6 and all(t["enters"]))
                feats = lambda c: [SimpleNamespace(text=x, size=len(P.atoms_of(x))) for x in members[c]]   # noqa: E731
                self.assertEqual(t["part_of"], AE.part_of(feats(t["a"]), feats(t["b"])))
                self.assertEqual(t["sentences"]["across"], t["families"]["both"] - t["sentences"]["together"])
                self.assertEqual(t["alternations"], sorted(set(t["alternations"])))
                self.assertEqual(set(t["within"]), {"a", "b"})
            self.assertEqual([g["id"] for g in groups], [f"autoencoder-{view[0].upper()}{k:06d}" for k in range(1, len(groups) + 1)])
            order = [(-len(g["group"]["classes"]), -g["group"]["features"], g["group"]["classes"][0]) for g in groups]
            self.assertEqual(order, sorted(order))
            in_group = {c: g["id"] for g in groups for c in g["group"]["classes"]}
            self.assertEqual({c["class"]: c["group"] for c in classes if c["group"]}, in_group)
            for g in groups:
                self.assertEqual(list(g), ["id", "method", "pattern", "key", "group", "support", "matches", "evidence", "tests",
                                           "provenance", "status"])
                self.assertEqual(g["method"], "autoencoder")
                self.assertTrue(all(c in in_group for c in g["group"]["classes"]))
                self.assertLessEqual(len(g["matches"]), 3)
            self.assertEqual([a["id"] for a in alts], [f"autoencoder-alternation-{view[0].upper()}{k:06d}" for k in range(1, len(alts) + 1)])
            shown = {i for c in classes for i in c["alternations"]} | {i for t in ties for i in t["alternations"]}
            self.assertEqual(shown, {a["id"] for a in alts})
            self.assertEqual(v["ties"]["in_groups"], sum(1 for t in ties if t["passes"] and t["group"]))
            self.assertEqual(v["ties"]["tied"], sum(1 for t in ties if t["passes"]))
            self.assertEqual(v["groups"]["total"], len(groups))
            self.assertEqual(v["alternations"]["class"]["total"] + v["alternations"]["relation"]["total"], len(alts))
        self.assertIn("## Decisions made in this step", res["page"])
        for d in AE.DECISIONS + AE.LIMITS:
            self.assertIn(d, res["page"])

    def test_the_page_s_sections(self):
        text = AE.run("toy", AE.params_of(**self.PARAMS), write=False, **QUIET)["page"]
        heads = ["# Autoencoder baseline of run `toy` — ", "## The result", "## The model", "## Ties",
                 "### TIED pairs with no feature of one class a part of a feature of the other: lexicalized", "## Groups",
                 "### Read as a pattern: lexicalized",
                 "### Read as a frame: lexicalized", "### No reading: lexicalized", "## Class-word alternations",
                 "## Relation alternations", "## What only the autoencoder proposes", "## Sensitivity", "## Datasets",
                 "## Decisions made in this step", "## Limits", "## Reading the tables"]
        at = [text.index(h) for h in heads]
        self.assertEqual(at, sorted(at))
        self.assertRegex(text, r"\d+ joins? two classes of one group; the others join classes of different groups")
        self.assertIn("Grouping by single ties instead (a class joins a group when it is tied to one of its classes) gives", text)
        no_twins = AE.run("toy", AE.params_of(**{**self.PARAMS, "twins": False}), write=False, **QUIET)
        self.assertEqual(list(no_twins["views"]["shape"]["models"]), ["s0", "s1"])
        self.assertIn("The twins were not trained.", no_twins["page"])
        self.assertNotIn("weighs a class differently from the run", no_twins["page"])   # no twin: no line on its scale
        self.assertIn("No dataset model: the mining share has one dataset, or the twins were not trained.", no_twins["page"])

    def test_from_weights_refuses_what_it_cannot_use(self):
        params = {**self.PARAMS, "views": ["shape"], "twins": False}
        AE.run("toy", AE.params_of(**params), write=True, **QUIET)
        with self.assertRaises(AE.Refusal) as said:
            AE.run("toy", AE.params_of(**{**params, "passes": 81}), write=False, from_weights=True, **QUIET)
        self.assertIn("shape.s0", str(said.exception))
        self.assertIn("passes is 80", str(said.exception))
        with self.assertRaises(AE.Refusal) as said:
            AE.run("toy", AE.params_of(**{**params, "seeds": 3}), write=False, from_weights=True, **QUIET)
        self.assertIn("shape.s2", str(said.exception))
        self.assertIn("missing", str(said.exception))
        with self.assertRaises(AE.Refusal) as said:                         # trained with one thread, read for two
            AE.run("toy", AE.params_of(**{**params, "threads": 2}), write=False, from_weights=True, **QUIET)
        self.assertEqual(str(said.exception), "from-weights: model shape.s0: threads is 1 in the stored weights, the run would train 2")
        # weights of another matrix of the same shape, and weights that do not name theirs
        path = os.path.join(self.out, AE.OUT, "weights", "shape.s1.json")
        with open(path, encoding="utf-8") as fh:
            meta = json.load(fh)
        for matrix, said_ in (("0" * 64, "the stored weights were trained on another matrix"),
                              (None, "the stored weights do not say which matrix they were trained on")):
            meta["params"].pop("matrix", None)
            if matrix:
                meta["params"]["matrix"] = matrix
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(meta, fh)
            with self.assertRaises(AE.Refusal) as said:
                AE.run("toy", AE.params_of(**params), write=False, from_weights=True, **QUIET)
            self.assertEqual(str(said.exception), f"from-weights: model shape.s1: {said_}")
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            code = M.main(["autoencoder", "--run", "toy", "--views", "shape", "--no-twins", "--from-weights", "--passes", "81",
                           "--seeds", "2", "--hidden", "6", "--workers", "1", "--threads", "1", "--cosine", "0.6", "--record-floor", "0.5"])
        self.assertEqual(code, 2)
        self.assertEqual(len(err.getvalue().strip().splitlines()), 1)
        self.assertTrue(err.getvalue().startswith("autoencoder: from-weights: model shape.s0: passes is 80"))


# ------------------------------------------------------------------------------------ the wiring, by hand

NEAR, ON, BELOW, UNDER = (f"|{h}($x1,$x2)|asserted" for h in ("Near", "On", "Below", "Under"))


def wiring_corpus() -> list[dict]:
    """Ten mining families, F0–F4 in dataset `a` and F5–F9 in `b`, and four held-out ones (H0, H1 in `a`; H2, H3 in `b`),
    each sentence a graph of its own: someone bakes and someone roasts (F0–F2); something is stirred — its patient
    (F3–F5), its theme (F6–F8); a cup (F0, F3, F6), a mug (F1, F4, F7), a lid (F2, F9), a jar beside the lid (F9); a thing
    near another and a thing on another (F0, F5); below (F1, F8), under (F2, F7). Held out: baking and a cup (H0), baking
    and roasting (H1), a stirred patient (H2), a stirred theme (H3)."""
    rel = lambda head: [(head, ["sk_a_1", "sk_b_1"], "r1")]                 # noqa: E731
    scenes = {"bake": act("bake"), "roast": act("roast"), "stirP": act("stir", "Patient"), "stirT": act("stir", "Theme"),
              "cup": [thing("cup")], "mug": [thing("mug")], "lid": [thing("lid")], "lidjar": [thing("lid"), thing("jar", "sk_x_2", "t2")],
              "near": rel("Near"), "on": rel("On"), "below": rel("Below"), "under": rel("Under")}
    mining = [("bake", "roast", "cup", "near", "on"), ("bake", "roast", "mug", "below"), ("bake", "roast", "lid", "under"),
              ("stirP", "cup"), ("stirP", "mug"), ("stirP", "near", "on"), ("stirT", "cup"), ("stirT", "mug", "under"),
              ("stirT", "below"), ("lidjar",)]
    held = [("bake", "cup"), ("bake", "roast"), ("stirP",), ("stirT",)]
    out = []
    for share, role, families, in_a in (("F", "mine", mining, 5), ("H", "evaluate", held, 2)):
        for f, names in enumerate(families):
            out += [graph(f"{share}{f}{n}", f"{share}{f}", scenes[n], role, "a" if f < in_a else "b") for n in names]
    return out


def write_file(folder: str, rel: str, data):
    """A file of a run: a list as JSON lines, anything else as one JSON document."""
    path = os.path.join(folder, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        if isinstance(data, list):
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in data)
        else:
            json.dump(data, fh)


def between(text: str, start: str, end: str) -> str:
    """The part of a page from ``start`` to the first ``end`` after it."""
    i = text.index(start)
    return text[i:text.index(end, i)]


def r5(x):
    """A record with its floats rounded to 5 decimals: the cosines are computed from float32 weights."""
    if isinstance(x, float):
        return round(x, 5)
    if isinstance(x, dict):
        return {k: r5(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [r5(v) for v in x]
    return x


class WiringToy:
    """The wiring corpus with HAND-MADE weights: ``Step.train`` hands over the matrices of ``weights`` as the trained
    models — three seeds that differ, the twins, a model of each dataset. The classes, in order: 1 the stirring (F3–F8),
    2 the baking and the roasting (F0–F2: five features, the roasting held out in H1 only), 3 the cup, 4 the mug, 5 a
    patient, 6 a theme, 7 near and on (F0, F5), 8 below, 9 under, 10 the lid, 11 the jar; 18 features. The parameters do
    not coincide: the cosine 0.88 is not the grid's first value (the grid: 0.8, 0.85, 0.88, 0.9, 0.95), the record floor
    0.83 lies above it, three seeds; the miner asks a pattern for two families."""
    PARAMS = dict(views=["lexicalized"], hidden=6, seeds=3, cosine=0.88, record_floor=0.83, workers=1, threads=1)
    ORDER = ("stir", "bake", "cup", "mug", "Patient", "Theme", "NearOn", "Below", "Under", "lid", "jar")
    GRID = ("0.8", "0.85", "0.88", "0.9", "0.95")
    G, A = "autoencoder-L00000", "autoencoder-alternation-L00000"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for module in (AE, MI):
            self.addCleanup(setattr, module, "RUNS", module.RUNS)
            module.RUNS = self.tmp.name
        self.out = os.path.join(self.tmp.name, "toy")
        self.write("patterns.report.json", {"params": {"min_families": 2}})
        self.write("mutual_information/packs.lexicalized.jsonl", [
            {"id": "mutual-information-L000009", "pattern": {"atoms": P.atoms_of(canon(PATIENT, word("stir")))}, "status": "admitted",
             "tests": {"residual": {"status": "admitted"}, "residual_free": {"status": "note"}}}])
        self.write("paraphrase/candidates.jsonl", [
            {"id": "paraphrase-E000001", "status": "admitted", "pattern": {"kind": "class", "atoms": ["bake ↔ roast"]}},
            {"id": "paraphrase-E000002", "status": "note", "pattern": {"kind": "substitution", "atoms": ["L:" + NEAR, "R:" + ON]}}])
        self.W = self.weights()
        self.addCleanup(setattr, AE.Step, "train", AE.Step.train)
        AE.Step.train = lambda step, from_weights, write: self.trained(step)

    def write(self, rel: str, data):
        write_file(self.out, rel, data)

    @classmethod
    def weights(cls) -> dict:
        """Each class's column: a NORM times a unit DIRECTION. In s0 the directions give these cosines, every other pair
        below 0.80: stir·Patient 0.936, stir·cup 0.91, stir·mug 0.8736, stir·bake 0.82355, bake·cup 0.905, cup·mug 0.96,
        cup·Patient 0.8236, Below·Under 0.94, Theme·lid 0.92, Theme·jar 0.97, lid·jar 0.98768; the norms are 1.0, 1.1, …,
        1.8 in class order, the lid's 0.3 and the jar's 0.2, under the floor √(6 / (18 + 6)) · √(6 / 3) = 0.707107. s1: the
        mug turned towards the stirring (stir·mug 0.93047, cup·mug 0.96883). s2: the patient's norm 0.5, so it does not
        enter; the mug and the baking turned (cup·mug 0.86, bake·cup 0.86, stir·mug and stir·bake 0.7826). `plain` and `x2`
        are s0; `once` is s0 with the stirring's norm 0.8, which reaches the run's floor but not the twin's own,
        √(6 / (11 + 6)) · √2 = 0.840168 (eleven classes counted once); `h64` and `h128` are s0 in 64 and 128 hidden units,
        with the floors 1.249390 and 1.324169."""
        import numpy as np
        E = np.eye(6)
        unit = lambda v: v / np.linalg.norm(v)                               # noqa: E731
        side = lambda c: math.sqrt(1 - c * c)                                # noqa: E731
        cup = unit(np.array([0.91, -0.08, math.sqrt(0.1655), 0, 0, 0]))
        s0 = {"stir": E[0], "bake": unit(0.905 * cup - side(0.905) * E[3]), "cup": cup, "mug": unit(0.96 * cup + 0.28 * E[3]),
              "Patient": unit(0.936 * E[0] + 0.352 * E[1]), "Theme": E[4], "NearOn": -E[0], "Below": unit(side(0.94) * E[4] + 0.94 * E[5]),
              "Under": E[5], "lid": unit(0.92 * E[4] + side(0.92) * E[5]), "jar": unit(0.97 * E[4] + side(0.97) * E[5])}
        norms = dict(zip(cls.ORDER, (1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 0.3, 0.2)))

        def W(directions: dict, norm: dict, rows: int = 6):
            out = np.zeros((rows, len(cls.ORDER)), dtype=np.float32)
            for j, k in enumerate(cls.ORDER):
                out[:6, j] = norm[k] * directions[k]
            return out
        s1 = {**s0, "mug": unit(np.array([0.93, 0, 0.3, 0.21, 0, 0]))}
        s2 = {**s0, "mug": unit(0.86 * cup + side(0.86) * E[3]), "bake": unit(0.86 * cup - side(0.86) * E[3])}
        out = {"s0": W(s0, norms), "s1": W(s1, norms), "s2": W(s2, {**norms, "Patient": 0.5}), "plain": W(s0, norms),
               "once": W(s0, {**norms, "stir": 0.8}), "h64": W(s0, norms, 64), "h128": W(s0, norms, 128), "x2": W(s0, norms)}
        # the dataset models, their classes as ``test_the_models_the_twins_and_the_datasets`` lists them. In `a` (floor
        # √(6 / (15 + 6)) · √2 = 0.755929) the cup·mug 0.96 and below·(under, lid) 0.94 pass, and the class of the stirring
        # and the patient does not enter (0.3); in `b` (√(6 / (13 + 6)) · √2 = 0.794719) the stirring·(the patient, near, on)
        # 0.936 passes, the cup·(mug, under) is 0.6, and the class of the lid and the jar does not enter (0.3)
        out["d-a"] = np.array([E[0], E[1], unit(0.96 * E[1] + 0.28 * E[2]), 0.3 * E[3], E[4], E[5],
                               unit(side(0.94) * E[4] + 0.94 * E[5])], dtype=np.float32).T
        out["d-b"] = np.array([E[0], E[1], unit(0.936 * E[0] + 0.352 * E[2]), E[3], unit(0.6 * E[3] + 0.8 * E[4]), E[5],
                               0.3 * E[2]], dtype=np.float32).T
        return out

    def trained(self, step) -> dict:
        import numpy as np
        self.step = step
        out = {}
        for name, spec in step.models():
            C = step.data(spec["source"], spec["weight"])[0].shape[1]
            W = self.W[name]
            self.assertEqual(W.shape, (spec["hidden"], C), name)
            out[name] = (W, np.zeros(spec["hidden"], dtype=np.float32), np.zeros(C, dtype=np.float32), [[1, 0.5]], 0.0)
        return out

    def run_step(self) -> tuple[dict, dict]:
        res = AE.run("toy", AE.params_of(**self.PARAMS), graphs=wiring_corpus(), write=False, **QUIET)
        return res, res["views"]["lexicalized"]


@needs_scipy
class WiringTests(WiringToy, unittest.TestCase):
    """How the step puts its parts together, on the wiring toy: every value below is written out from the definitions."""

    def test_the_classes(self):
        _, v = self.run_step()
        cup, mug, lid, jar = (word(w, "$x1") for w in ("cup", "mug", "lid", "jar"))
        self.assertEqual([c.name.text for c in self.step.classes],
                         [word("stir"), canon(AGENT, word("bake")), cup, mug, canon(PATIENT, word("stir")), canon(THEME, word("stir")),
                          NEAR, BELOW, UNDER, lid, jar])
        G, A = self.G, self.A
        got = [(c["class"], c["features"], c["families"], c["datasets"], c["held_out"], c["enters"], c["enters_seeds"], c["group"],
                c["alternations"]) for c in v["records"]["classes"]]
        self.assertEqual(got, [
            (1, 1, 6, {"a": 2, "b": 4}, {"families": 2, "differ": 0}, True, 3, G + "1", []),
            (2, 5, 3, {"a": 3}, {"families": 2, "differ": 2}, True, 3, G + "4", [A + "1"]),    # the roasting: H1 only
            (3, 1, 3, {"a": 2, "b": 1}, {"families": 1, "differ": 0}, True, 3, G + "2", []),
            (4, 1, 3, {"a": 2, "b": 1}, {"families": 0, "differ": 0}, True, 3, G + "2", []),
            (5, 2, 3, {"a": 2, "b": 1}, {"families": 1, "differ": 0}, True, 2, G + "1", []),   # s2: it does not enter
            (6, 2, 3, {"b": 3}, {"families": 1, "differ": 0}, True, 3, G + "5", []),
            (7, 2, 2, {"a": 1, "b": 1}, {"families": 0, "differ": 0}, True, 3, G + "6", [A + "5"]),
            (8, 1, 2, {"a": 1, "b": 1}, {"families": 0, "differ": 0}, True, 3, G + "3", []),
            (9, 1, 2, {"a": 1, "b": 1}, {"families": 0, "differ": 0}, True, 3, G + "3", []),
            (10, 1, 2, {"a": 1, "b": 1}, {"families": 0, "differ": 0}, False, 0, None, []),
            (11, 1, 1, {"b": 1}, {"families": 0, "differ": 0}, False, 0, None, [])])
        self.assertEqual(r5([c["norm"] for c in v["records"]["classes"]]), [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 0.3, 0.2])
        self.assertEqual(v["classes"], {"total": 11, "several_members": 4, "largest": 5, "held_out_differ": 1,
                                        "by_families": {"1": 1, "2": 4, "3-4": 5, "5-9": 1, "10+": 0},
                                        "entering_by_families": {"1": 0, "2": 3, "3-4": 5, "5-9": 1, "10+": 0},
                                        "entering_by_seeds": {"0": 2, "1": 0, "2": 1, "3": 8}})
        self.assertEqual((v["N"], v["N_held"], v["features"]), (10, 4, {"single": 14, "patterns": 4, "total": 18}))

    def test_the_ties(self):
        _, v = self.run_step()
        G, A = self.G, self.A

        def within(nx, ny, cos=None, ok=None, same=False):
            return {"families": [nx, ny], "cosine": cos, "same": same, "passes": ok}

        def st(*k):
            return dict(zip(self.GRID, k))
        # a, b; the cosine in s0, s1, s2; entering; TIED; stable_at; relation; families a · b · both; sentences together ·
        # across · one instance; part of; group; within `a`, within `b`; alternations
        want = [
            (10, 11, [0.987677] * 3, [False, False], False, st(0, 0, 0, 0, 0), "nested", [2, 1, 1], [1, 0, 0], False, None,
             within(1, 0), within(1, 1, 1.0, False, True), [A + "3"]),
            (6, 11, [0.97] * 3, [True, False], False, st(0, 0, 0, 0, 0), "exclusive", [3, 1, 0], [0, 0, 0], False, None,
             within(0, 0), within(3, 1, 0.0, False), []),
            (3, 4, [0.96, 0.96883, 0.86], [True, True], True, st(3, 3, 2, 2, 2), "exclusive", [3, 3, 0], [0, 0, 0], False, G + "2",
             within(2, 2, 0.96, True), within(1, 1, 0.6, False), [A + "2"]),
            (8, 9, [0.94] * 3, [True, True], True, st(3, 3, 3, 3, 0), "exclusive", [2, 2, 0], [0, 0, 0], False, G + "3",
             within(1, 1, 0.94, True), within(1, 1, 0.0, False), [A + "4"]),
            (1, 5, [0.936] * 3, [True, True], True, st(2, 2, 2, 2, 0), "nested", [6, 3, 3], [3, 0, 3], True, G + "1",
             within(2, 2, 1.0, False, True), within(4, 1, 0.936, True), []),
            (6, 10, [0.92] * 3, [True, False], False, st(0, 0, 0, 0, 0), "exclusive", [3, 2, 0], [0, 0, 0], False, None,
             within(0, 1), within(3, 1, 0.0, False), []),
            (1, 3, [0.91] * 3, [True, True], True, st(3, 3, 3, 3, 0), "overlapping", [6, 3, 2], [0, 2, 0], False, None,
             within(2, 2, 0.0, False), within(4, 1, 0.0, False), []),
            (2, 3, [0.905, 0.905, 0.86], [True, True], True, st(3, 3, 2, 2, 0), "overlapping", [3, 3, 1], [0, 1, 0], False, None,
             within(3, 2, 0.0, False), within(0, 1), []),
            (1, 4, [0.8736, 0.930465, 0.7826], [True, True], False, st(2, 2, 1, 1, 0), "overlapping", [6, 3, 2], [0, 2, 0], False, None,
             within(2, 2, 0.0, False), within(4, 1, 0.0, False), [])]
        got = [(t["a"], t["b"], t["cosines"], t["enters"], t["passes"], t["stable_at"], t["relation"],
                [t["families"][k] for k in ("a", "b", "both")], [t["sentences"][k] for k in ("together", "across", "one_instance")],
                t["part_of"], t["group"], t["within"]["a"], t["within"]["b"], t["alternations"]) for t in v["records"]["ties"]]
        self.assertEqual(r5(got), r5(want))
        self.assertEqual([t["cosine"] for t in v["records"]["ties"]], [t["cosines"][0] for t in v["records"]["ties"]])
        ti = v["ties"]
        self.assertEqual(list(ti), ["recorded", "tied", "in_groups", "group_pairs_not_tied", "by_cosine", "by_floor", "by_entering",
                                    "by_seeds", "by_shared", "labels", "no_part_of", "seeds"])

        def cut(pairs, nested, overlapping, exclusive, every):
            return {"pairs": pairs, "nested": nested, "overlapping": overlapping, "exclusive": exclusive, "in_every_seed": every}
        self.assertEqual(ti, {
            "recorded": 9, "tied": 5, "in_groups": 3, "group_pairs_not_tied": 0,
            # at 0.8 the two pairs below the record floor count too: stir·bake 0.82355, cup·Patient 0.8236
            "by_cosine": {"0.8": cut(8, 1, 4, 3, 4), "0.85": cut(6, 1, 3, 2, 4), "0.88": cut(5, 1, 2, 2, 2), "0.9": cut(5, 1, 2, 2, 2),
                          "0.95": cut(1, 0, 0, 1, 0)},
            # the median floor is the mug's norm, 1.3: only below·under has both classes there
            "by_floor": {"none": st(11, 9, 8, 8, 3), "median": st(1, 1, 1, 1, 0), "init": st(8, 6, 5, 5, 1)},
            # at 0.88 in s0: five pairs with both classes entering, theme·lid and theme·jar with one, lid·jar with none; in
            # every seed at 0.88 (entering not asked): not bake·cup nor cup·mug (0.86 in s2)
            "by_entering": {"both": {"pairs": 5, "every_seed": 3}, "one": {"pairs": 2, "every_seed": 2},
                            "neither": {"pairs": 1, "every_seed": 1}},
            "by_seeds": {"1": 0, "2": 3, "3": 2},
            # the five TIED pairs by the families both classes stand in: cup·mug and below·under none, bake·cup one, stir·cup
            # two, stir·Patient three — the recorded pairs that are not tied (lid·jar one, theme·jar and theme·lid none,
            # stir·mug two) are not counted
            "by_shared": {"0": 2, "1": 1, "2": 1, "3-4": 1, "5-9": 0, "10+": 0},
            "labels": {"part_of": 1, "one_instance": 1, "across_only": 2, "with_alternation": 2},
            # stir·cup shares two families (the miner's threshold), bake·cup one, cup·mug and below·under none
            "no_part_of": {"pairs": 4, "shared": 1, "fewer": 1, "exclusive": 2},
            "seeds": {"s1": {"tied": 6, "kept": 1.0, "jaccard": 0.8333}, "s2": {"tied": 2, "kept": 0.4, "jaccard": 0.4}}})

    def test_the_models_the_twins_and_the_datasets(self):
        _, v = self.run_step()
        texts = lambda cls: [sorted(u.text for u in c.members) for c in cls]             # noqa: E731
        cup, mug, lid, jar = (word(w, "$x1") for w in ("cup", "mug", "lid", "jar"))
        bake = sorted([AGENT, word("bake"), word("roast"), canon(AGENT, word("bake")), canon(AGENT, word("roast"))])
        patient, theme = [PATIENT, canon(PATIENT, word("stir"))], [THEME, canon(THEME, word("stir"))]
        self.assertEqual(texts(self.step.data("a", "members")[3]),
                         [bake, [cup], [mug], sorted([word("stir")] + patient), [NEAR, ON], [BELOW], sorted([UNDER, lid])])
        self.assertEqual(texts(self.step.data("b", "members")[3]),
                         [[word("stir")], sorted(theme), sorted(patient + [NEAR, ON]), [cup], sorted([mug, UNDER]), [BELOW], sorted([jar, lid])])
        m = v["models"]
        self.assertEqual(list(m), ["s0", "s1", "s2", "plain", "once", "h64", "h128", "x2", "d-a", "d-b"])
        self.assertEqual({k: x["entering"] for k, x in m.items()},
                         {"s0": 9, "s1": 9, "s2": 8, "plain": 9, "once": 8, "h64": 6, "h128": 5, "x2": 9, "d-a": 6, "d-b": 6})
        self.assertEqual(r5({k: x["floor"] for k, x in m.items()}),
                         r5({"s0": 0.707107, "s1": 0.707107, "s2": 0.707107, "plain": 0.707107, "once": 0.840168, "h64": 1.24939,
                             "h128": 1.324169, "x2": 0.707107, "d-a": 0.755929, "d-b": 0.794719}))
        self.assertEqual({k: (x["params"]["rows"], x["params"]["classes"], x["params"]["weight"]) for k, x in m.items()},
                         {**{k: (10, 11, "members") for k in m}, "once": (10, 11, "once"), "d-a": (5, 7, "members"), "d-b": (5, 7, "members")})
        # each twin differs from the run's parameters in one: `plain` has no sparsity term, `h64` and `h128` their hidden
        # layers, `x2` twice the passes; the seed models differ in their seeds
        p = AE.params_of(**self.PARAMS)
        sp, n = p["sparsity"], p["passes"]
        self.assertEqual({k: (x["params"]["seed"], x["params"]["hidden"], x["params"]["sparsity"], x["params"]["passes"])
                          for k, x in m.items()},
                         {**{k: (0, 6, sp, n) for k in m}, "s1": (1, 6, sp, n), "s2": (2, 6, sp, n), "plain": (0, 6, 0.0, n),
                          "h64": (0, 64, sp, n), "h128": (0, 128, sp, n), "x2": (0, 6, sp, 2 * n)})
        self.assertEqual(v["twins"], {"plain": {"entering": 9, "tied": 5, "groups": 3, "kept": 1.0, "jaccard": 1.0},
                                      "once": {"entering": 8, "tied": 3, "groups": 2, "kept": 0.6, "jaccard": 0.6},
                                      "h64": {"entering": 6, "tied": 1, "groups": 1, "kept": 0.2, "jaccard": 0.2},
                                      "h128": {"entering": 5, "tied": 1, "groups": 1, "kept": 0.2, "jaccard": 0.2},
                                      "x2": {"entering": 9, "tied": 5, "groups": 3, "kept": 1.0, "jaccard": 1.0}})
        self.assertEqual(v["datasets"], {"a": {"rows": 5, "features": 15, "classes": 7, "entering": 6, "holds": 2, "fails": 3, "absent": 0},
                                         "b": {"rows": 5, "features": 13, "classes": 7, "entering": 6, "holds": 1, "fails": 3, "absent": 1}})

    def test_the_groups(self):
        _, v = self.run_step()
        G, A = self.G, self.A

        def rel(n, o, e):
            return {"nested": n, "overlapping": o, "exclusive": e}
        got = [(g["id"], g["group"]["learned"], g["group"]["classes"], g["group"]["features"], g["group"]["relations"], g["group"]["cosine"],
                g["group"]["stable_seeds"], g["group"]["families"], g["group"]["datasets"], g["pattern"]["reading"]["kind"], g["status"],
                g["evidence"]["alternations"]) for g in v["records"]["groups"]]
        self.assertEqual(r5(got), r5([
            (G + "1", True, [1, 5], 3, rel(1, 0, 0), {"min": 0.936, "mean": 0.936}, 2, {"union": 6, "common": 3}, {"a": 2, "b": 4},
             "pattern", "admitted", []),
            (G + "2", True, [3, 4], 2, rel(0, 0, 1), {"min": 0.96, "mean": 0.96}, 2, {"union": 6, "common": 0}, {"a": 4, "b": 2},
             "frame", "candidate", [A + "2"]),
            (G + "3", True, [8, 9], 2, rel(0, 0, 1), {"min": 0.94, "mean": 0.94}, 3, {"union": 4, "common": 0}, {"a": 2, "b": 2},
             None, "note", [A + "4"]),
            (G + "4", False, [2], 5, rel(0, 0, 0), None, 3, {"union": 3, "common": 3}, {"a": 3}, "frame", "admitted", [A + "1"]),
            (G + "5", False, [6], 2, rel(0, 0, 0), None, 3, {"union": 3, "common": 3}, {"b": 3}, "pattern", "candidate", []),
            (G + "6", False, [7], 2, rel(0, 0, 0), None, 3, {"union": 2, "common": 2}, {"a": 1, "b": 1}, None, "note", [A + "5"])]))
        g1, g2, _, g4 = v["records"]["groups"][:4]
        self.assertEqual(g1["tests"], {"residual": {"source": "mutual-information-L000009", "status": "admitted", "free": "note",
                                                    "plain": "admitted"}})
        self.assertEqual(g1["support"], {"families": 6, "common": 3, "datasets": {"a": 2, "b": 4}})
        self.assertEqual((g2["pattern"]["reading"]["slots"], g2["tests"]), ([["cup", "mug"]], {"contrast": {"pairs": [
            {"words": ["cup", "mug"], "source": None, "status": "untested"}]}}))
        self.assertEqual(g4["tests"]["contrast"]["pairs"], [{"words": ["bake", "roast"], "source": "paraphrase-E000001", "status": "admitted"}])
        self.assertEqual(v["groups"], {
            "total": 6, "learned": 3, "by_construction": 3, "classes_covered": 9, "sizes": {"1": 3, "2": 3},
            "by_cosine": {"0.8": 3, "0.85": 3, "0.88": 3, "0.9": 3, "0.95": 1},          # at 0.95 only the cup and the mug
            "in_every_seed": {"learned": 1, "by_construction": 3},
            "readings": {"learned": {"pattern": 1, "frame": 1, "none": 1}, "by_construction": {"pattern": 1, "frame": 1, "none": 1}},
            "status": {"learned": {"admitted": 1, "candidate": 1, "note": 1}, "by_construction": {"admitted": 1, "candidate": 1, "note": 1}},
            "no_fragment": 0, "single_ties": {"groups": 2, "classes": 7, "largest": 5},
            "frames_without_unit": {"learned": 1, "by_construction": 0}})

    def test_the_alternations(self):
        _, v = self.run_step()
        A = self.A
        got = [(a["id"], a["kind"], a.get("slots") or a.get("atoms"), a["where"], a["tied"], a["learned"], a["pair"], a["cosine"],
                a["stable"], a["lookup"], a["status"]) for a in v["records"]["alternations"]]
        self.assertEqual(r5(got), r5([
            # only inside the class of the baking: tied by construction, CLASS-ONLY
            (A + "1", "class", [["bake", "roast"]], {"classes": [2], "ties": []}, True, False, None, None, {"pair": None, "class": 3},
             {"paraphrase": {"id": "paraphrase-E000001", "status": "admitted"}}, "admitted"),
            (A + "2", "class", [["cup", "mug"]], {"classes": [], "ties": [[3, 4]]}, True, True, [3, 4], 0.96, {"pair": 2, "class": None},
             {"paraphrase": None}, "candidate"),
            (A + "3", "class", [["jar", "lid"]], {"classes": [], "ties": [[10, 11]]}, False, False, [10, 11], 0.987677,
             {"pair": 0, "class": None}, {"paraphrase": None}, "candidate"),
            (A + "4", "relation", [BELOW, UNDER], {"classes": [], "ties": [[8, 9]]}, True, True, [8, 9], 0.94, {"pair": 3, "class": None},
             {"paraphrase": None, "role_filler": "not run"}, "note"),
            (A + "5", "relation", [NEAR, ON], {"classes": [7], "ties": []}, True, False, None, None, {"pair": None, "class": 3},
             {"paraphrase": {"id": "paraphrase-E000002", "status": "note"}, "role_filler": "not run"}, "note")]))
        alts = v["records"]["alternations"]
        self.assertEqual([a["support"] for a in alts], [{"x": 3, "y": 3, "both": 3, "together": 0, "across": 3},
                                                        {"x": 3, "y": 3, "both": 0, "together": 0, "across": 0},
                                                        {"x": 1, "y": 2, "both": 1, "together": 1, "across": 0},
                                                        {"x": 2, "y": 2, "both": 0, "together": 0, "across": 0},
                                                        {"x": 2, "y": 2, "both": 2, "together": 0, "across": 2}])
        self.assertEqual([(a["x"], a["frames"]) for a in alts], [(word("bake"), 2), (word("cup", "$x1"), 1), (word("jar", "$x1"), 1),
                                                                 (BELOW, 1), (NEAR, 1)])
        # the place: the class of a class-only one, the pair of a learned one, the pair of one that is not tied
        self.assertEqual([a["place"] for a in alts], [{"class": 2}, {"pair": [3, 4]}, {"pair": [10, 11]}, {"pair": [8, 9]}, {"class": 7}])
        self.assertEqual(v["alternations"], {
            "class": {"total": 3, "one_slot": 3, "tied": 2, "learned": 1,
                      "lookup": {"learned": {"never proposed": 1}, "class_only": {"admitted": 1}},
                      "class_only_families": {"1": 0, "2": 0, "3-4": 1, "5-9": 0, "10+": 0},
                      # the cup and the mug share no family; the baking and the roasting were proposed (admitted)
                      "never_proposed": {"learned": {"across_only": 0, "together": 0, "no_family": 1},
                                         "class_only": {"across_only": 0, "together": 0, "no_family": 0}}},
            "relation": {"total": 2, "tied": 2, "learned": 1,
                         "paraphrase": {"learned": {"never proposed": 1}, "class_only": {"note": 1}},
                         "role_filler": {"learned": {"with a unit": 0, "admitted": 0}, "class_only": {"with a unit": 0, "admitted": 0}},
                         "without_unit": {"learned": 1, "class_only": 0}}})

    def test_the_page(self):
        res, _ = self.run_step()
        page, A = res["page"], self.A

        def part(start: str, end: str) -> str:
            return page[page.index(start):page.index(end)]
        learned = part("## Class-word alternations", "### Only inside a class: tied by construction")
        only = part("### Only inside a class: tied by construction", "## Relation alternations")
        self.assertNotIn(A + "1", learned)                                     # class-only: in no table of the learned ones
        self.assertIn(f"| {A}1 | bake / roast |", only)
        self.assertIn("| class 2, 3 families | paraphrase-E000001 (admitted) |", only)
        self.assertIn("By the families of that class: 1: 0 · 2: 0 · 3-4: 1 · 5-9: 0 · 10+: 0 — in a class of one family", only)
        self.assertIn(f"| {A}2 | cup / mug |", learned)
        self.assertIn("| pair 3 · 4, cosine 0.960 | 2 | — |", learned)         # the pair's own cosine and seeds
        self.assertIn("### Never proposed by the paraphrase step: untested\n\n1 in all: by the seeds of the pair, then by the families "
                      "the two features share, then by the two words.", learned)
        self.assertIn("Two features of one shape that differ in class words only, inside a class or across a recorded pair. An "
                      "alternation is counted once for its words, whatever the frames that show it: 3 alternations, 3 of them in one "
                      "pair of words; tied: 2, of which 1 is shown by a TIED pair (LEARNED) and 1 only inside a class that enters s0: "
                      "two features with the same families, tied by construction and not by the model (CLASS-ONLY). The other 1 is "
                      "shown only by recorded pairs that are not tied or inside classes that do not enter s0.", learned)   # the jar·lid
        self.assertIn("The 1 learned one with one pair of words, by what the paraphrase step said of the two words:", learned)
        relation = part("## Relation alternations", "## What only the autoencoder proposes")
        self.assertIn("| pair 8 · 9, cosine 0.940 | 3 |", relation)
        self.assertIn("| class 7, 2 families | paraphrase paraphrase-E000002 (note); role-filler not run |", relation)
        self.assertIn("The role-filler step was not run on this run: nothing was looked up there.", relation)
        self.assertIn("The other learned ones, at most 15: the pairs tied in the most seeds first, then the two features that share "
                      "the most families, then by the two atoms as the records spell them.", relation)
        self.assertIn("with what the paraphrase step (its unit that puts the one relation name for the other in that atom, whatever "
                      "the frame around it) and the role-filler step (a unit with the two relations for the class of the atom's first "
                      "argument; lexicalized view) say of them.", relation)
        self.assertIn("1 class-word alternation is shown by a TIED pair; of the 1 with one pair of words, by what the paraphrase step "
                      "said of the two words: admitted 0, rejected 0, candidate 0, note 0, split 0, never proposed 1. Another 1 is tied "
                      "only inside a class: by construction.", page)
        # how many families the tied classes share: in the result (one or two: bake·cup, stir·cup) and in the ties section
        self.assertIn("5 pairs of classes are TIED at cosine 0.88 (in every seed: 2; between classes that share one or two families: 2)",
                      page)
        self.assertIn("The TIED pairs by the families both classes stand in: 0: 2 · 1: 1 · 2: 1 · 3-4: 1 · 5-9: 0 · 10+: 0.",
                      part("## Ties", "### TIED pairs with no feature of one class a part of a feature of the other"))
        self.assertIn("two tied classes may share many of their families, only one or two, or none — the ties section counts them.", page)
        only_ae = part("## What only the autoencoder proposes", "## Sensitivity")
        self.assertIn("1 class-word alternation of one pair of words shown by a TIED pair was never proposed there;", only_ae)
        self.assertIn("Of this 1 alternation never proposed there, by the two features shown: in common families and never in one "
                      "sentence 0 · in one sentence 0 · sharing no family 1.", only_ae)
        self.assertNotIn("that only a class shows: never in one sentence", only_ae)    # the class-only one was proposed
        # the role-filler step was not run: the sentence names the paraphrase step alone
        self.assertIn("1 relation alternation shown by a TIED pair has no unit of the paraphrase step.", only_ae)
        frames = part("### Read as a frame: lexicalized", "### No reading: lexicalized")
        self.assertIn("Every learned group read as a frame (at most 30), in the order of their ids: the generalization", frames)
        self.assertIn("| cup ↔ mug: never proposed |", frames)                # no unit; the group record says "untested"
        strong = part("### TIED pairs with no feature of one class a part of a feature of the other: lexicalized", "## Groups")
        for caption in ("Sharing at least 2 families — at most 20: those tied in the most seeds first, then the largest cosine (before "
                        "rounding), then by the two classes' numbers:",
                        "Sharing no family — at most 10: those whose smaller class has the most families first, then those tied in "
                        "the most seeds, then the largest cosine (before rounding), then by the two classes' numbers:"):
            self.assertIn(caption, strong)
        self.assertIn("Of the 4 TIED pairs with no feature of the one class a part of a feature of the other: 1 shares at least 2 "
                      "families — as many as the miner asks of a pattern —, 1 shares fewer than that but at least one, 2 share none.",
                      strong)
        shared = strong[strong.index("Sharing at least 2 families"):strong.index("Sharing no family")]
        self.assertEqual(re.findall(r"^\| (\d+): .*? \| (\d+): ", shared, re.M), [("1", "3")])
        exclusive = strong[strong.index("Sharing no family"):]
        self.assertEqual(re.findall(r"^\| (\d+): .*? \| (\d+): ", exclusive, re.M), [("3", "4"), ("8", "9")])   # more families first
        self.assertIn("The learned groups read as a pattern, at most 15: those found in the most seeds first, then those with the most "
                      "classes, then with the most families, then in the order of their ids; 1 in all.",
                      part("### Read as a pattern: lexicalized", "### Read as a frame"))
        self.assertIn("The learned groups without a reading, at most 10, in the order of their ids — the most classes first, then the "
                      "most features, then the smallest class number in the group; 1 in all.",
                      part("### No reading: lexicalized", "## Class-word alternations"))
        self.assertIn("| view | kind | read as a pattern | their statuses | as a frame | their statuses | no reading |", page)
        self.assertIn("Of the 5 TIED pairs, 3 join two classes of one group;", page)
        self.assertIn("`h64` and `h128` have a hidden layer of 64 and of 128 units,", page)
        self.assertIn("The pairs of s0 that would be TIED at each cosine under each floor:", page)
        self.assertIn("| dataset | rows | features | classes | R², mining | classes entering | TIED pairs: passes · fails · absent |", page)
        for entry in ("- *the first three tops*: the group's largest features that are a part of no other feature of the group.",
                      "- *x*, *y*: the two features a row shows; x holds the first of the row's two words (or atoms), y the other.",
                      "- *the two words*: a class-word alternation's pair of words, x's word first — the first in character order "
                      "(a hyphen, digits and \"_\" before lowercase letters);",
                      "- *admitted*, *rejected*, *candidate*, *note*, *split*: the status another step gave its unit or its record — "
                      "the paraphrase step and the role-filler step for a unit, the mutual-information step for a pattern's record "
                      "(their pages explain them); *untested* (a pattern's status): the mutual-information step has no record of the "
                      "pattern; *never proposed*, and — in a unit column: that step has no unit for it; — in another column: none; *not "
                      "run*: the step was not run on this run.",
                      "- *passes · fails · absent*: the TIED pairs that pass in the dataset's model,",
                      "- *the two atoms*: a relation alternation's atoms; *as the records spell them*: a record writes an atom as "
                      "`scope|Relation(arguments)|band` — the scope first, a rule's side as `Implication:consequent:$r1`, and "
                      "nothing before the first `|` outside any scope — and `|` comes after every letter in character order, so "
                      "the atoms inside a scope stand before those outside any; *support*: of the two features the row shows, at "
                      "the pair of classes (or the class) it names;"):
            self.assertIn(entry, page)
        # the grid of cosines: the run's mark on the run's cosine and on no other row; the groups' sizes
        self.assertEqual(table_rows(page, "| cosine at least | pairs tied |"),
                         ["| 0.8 | 8 | 1 | 4 | 3 | 4 |", "| 0.85 | 6 | 1 | 3 | 2 | 4 |", "| 0.88 **(the run's)** | 5 | 1 | 2 | 2 | 2 |",
                          "| 0.9 | 5 | 1 | 2 | 2 | 2 |", "| 0.95 | 1 | 0 | 0 | 1 | 0 |"])
        self.assertEqual(table_rows(page, "| view | groups | learned | by construction |"),
                         ["| lexicalized | 6 | 3 | 3 | 9 | 1 | 3 | 1: 3, 2: 3 |"])
        self.assertIn("- the reconstruction error of s0 (lexicalized), pass by pass: 1: 0.5000 (the error before the step of each "
                      "marked pass; the table's error is after the last step)", page)   # four decimals, as the model table
        self.assertIn("*R², mining*: one minus that error over the error of predicting each class's mean;", page)
        sensitivity = part("## Sensitivity", "## Datasets")
        self.assertIn("Classes by the number of seed models they enter: 0: 2 · 1: 0 · 2: 1 · 3: 8", sensitivity)
        for row in ("| none | 11 | 9 | 8 | 8 | 3 |\n| median | 1 | 1 | 1 | 1 | 0 |\n| init **(the run's)** | 8 | 6 | 5 | 5 | 1 |",
                    "| of the pair's two classes, enter s0 | pairs at the run's cosine in s0 | of them at that cosine in every seed, "
                    "whether or not the classes enter there |", "| both | 5 | 3 |", "| one | 2 | 2 |", "| neither | 1 | 1 |",
                    "The run's floor keeps the first row."):
            self.assertIn(row, sensitivity)
        self.assertIn("A class ENTERS a model when the norm of its weights reaches the floor of that model. With `init` the floor is "
                      "batch 1's: the norm a column starts with on average.", part("## The model", "## Ties"))
        self.assertIn("and a class that shows it too, (+ how many more classes show it);", between(page, "## Reading the tables", "*the class*"))
        self.assertIsNone(re.search(r"\bgrown\b|\bshrunk\b", page))
        self.assertIn("The twin `once` weighs a class differently from the run", page)

    def test_a_source_not_run_is_not_run(self):
        os.remove(os.path.join(self.out, "paraphrase", "candidates.jsonl"))
        res, v = self.run_step()
        page = res["page"]
        self.assertEqual(v["alternations"]["class"]["lookup"], {"learned": {"not run": 1}, "class_only": {"not run": 1}})
        self.assertEqual(v["alternations"]["relation"]["paraphrase"], {"learned": {"not run": 1}, "class_only": {"not run": 1}})
        self.assertEqual(v["alternations"]["relation"]["without_unit"], {"learned": 1, "class_only": 1})
        self.assertEqual([a["status"] for a in v["records"]["alternations"] if a["kind"] == "class"], ["candidate"] * 3)
        self.assertIsNone(v["groups"]["frames_without_unit"])               # not a count of every frame
        self.assertIn("The paraphrase step was not run on this run: nothing was looked up there.", page)
        groups = between(page, "## Groups", "### Read as a pattern")
        for row in ("| lexicalized | learned | 1 | admitted 1 | 1 | not run | 1 |",
                    "| lexicalized | by construction | 1 | candidate 1 | 1 | not run | 1 |"):
            self.assertIn(row, groups)                                        # the patterns' statuses, not the frames'
        self.assertIn("| cup ↔ mug: not run |", between(page, "### Read as a frame: lexicalized", "### No reading"))
        self.assertIn("At most 15, those in the classes with the most families first, then by the two words:", page)
        self.assertIn("The learned ones, at most 15: the pairs tied in the most seeds first, then the two features that share the "
                      "most families, then by the two atoms as the records spell them.", page)      # nothing looked up: no "other"
        self.assertIsNone(re.search(r"never proposed \d|shown by a TIED pair (was|were) never proposed|Never proposed by the paraphrase",
                                    page))
        self.write("paraphrase/candidates.jsonl", [])                         # read, and no unit: the counts are there
        res, v = self.run_step()
        self.assertIsNotNone(re.search(r"never proposed 1\.", res["page"]))
        self.assertEqual(v["groups"]["frames_without_unit"], {"learned": 1, "by_construction": 1})
        # now the baking and the roasting, only inside a class, were never proposed either: two features of the same three
        # families, never in one sentence
        self.assertEqual(v["alternations"]["class"]["never_proposed"], {"learned": {"across_only": 0, "together": 0, "no_family": 1},
                                                                        "class_only": {"across_only": 1, "together": 0, "no_family": 0}})
        self.assertIn("Of the 1 class-word alternation never proposed there that only a class shows: never in one sentence 1 · in one "
                      "sentence 0.", res["page"])


# --------------------------------------------------------------------- the page's counts and orders, by hand

ABOVE, LEFT, RIGHT = (f"|{h}($x1,$x2)|asserted" for h in ("Above", "Left", "Right"))


def counts_corpus() -> list[dict]:
    """Twenty-two mining families, each sentence a graph of its own: someone bakes, someone roasts and someone stews
    (P0–P2); a chef fries and a cook boils (Q0, Q1); a box is near, on and under a thing (B0, B1); a cup (C0–C2) and a
    mug (D0–D2); a thing is above another (U0–U3) and below another (U1–U4); left of another (W0–W2) and right of
    another (W1–W3)."""
    rel = lambda head: [(head, ["sk_a_1", "sk_b_1"], "r1")]                 # noqa: E731
    families = [(f"P{f}", [act("bake"), act("roast"), act("stew")]) for f in range(3)]
    families += [(f"Q{f}", [act("fry") + [thing("chef")], act("boil") + [thing("cook")]]) for f in range(2)]
    families += [(f"B{f}", [[thing("box", "sk_a_1")] + rel(h) for h in ("Near", "On", "Under")]) for f in range(2)]
    families += [(f"{k}{f}", [[thing(w)]]) for k, w in (("C", "cup"), ("D", "mug")) for f in range(3)]
    families += [(f"U{f}", ([rel("Above")] if f < 4 else []) + ([rel("Below")] if f > 0 else [])) for f in range(5)]
    families += [(f"W{f}", ([rel("Left")] if f < 3 else []) + ([rel("Right")] if f > 0 else [])) for f in range(4)]
    return [graph(f"{family}s{k}", family, atoms) for family, sentences in families for k, atoms in enumerate(sentences)]


def aid(k: int, tag: str = "L") -> str:
    return f"autoencoder-alternation-{tag}{k:06d}"


class ByName:
    """A run on a toy corpus whose models are handed over by class NAME: ``directions[model][name]`` is a class's unit
    direction in that model; a class without one has no weight, so it does not enter and ties to nothing."""
    PARAMS: dict = {}

    def start(self, files: dict, directions: dict):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        for module in (AE, MI):
            self.addCleanup(setattr, module, "RUNS", module.RUNS)
            module.RUNS = self.tmp.name
        self.out = os.path.join(self.tmp.name, "toy")
        for rel, data in files.items():
            write_file(self.out, rel, data)
        self.directions, self.steps = directions, {}
        self.addCleanup(setattr, AE.Step, "train", AE.Step.train)
        AE.Step.train = lambda step, from_weights, write: self.trained(step)

    def trained(self, step) -> dict:
        import numpy as np
        self.steps[step.view] = step
        out = {}
        for name, spec in step.models():
            C = step.data(spec["source"], spec["weight"])[0].shape[1]
            W = np.zeros((spec["hidden"], C), dtype=np.float32)
            for j, c in enumerate(step.classes):
                if c.name.text in self.directions[name]:
                    W[:, j] = self.directions[name][c.name.text]
            out[name] = (W, np.zeros(spec["hidden"], dtype=np.float32), np.zeros(C, dtype=np.float32), [[1, 0.5]], 0.0)
        return out

    def run_on(self, graphs: list[dict]) -> dict:
        return AE.run("toy", AE.params_of(**self.PARAMS), graphs=graphs, write=False, **QUIET)


@needs_scipy
class CountWiringTests(ByName, unittest.TestCase):
    """The page's counts and the order of its tables, on a second toy with HAND-MADE weights, in both views, two seeds,
    no twins: the counts that the page sets side by side all differ — class-word alternations 1 learned and 6
    class-only (5 with one slot, 1 with two), relation alternations 2 learned and 3 class-only — and every ordered
    table has rows that one term of its order alone puts in place. The lexicalized classes, in order: 1 an agent (P, Q),
    2 above, 3 below, 4 the cup, 5 the mug, 6 the baking, the roasting and the stewing, 7 left, 8 right, 9 the box near,
    on and under a thing, 10 the chef frying and the cook boiling; the shape classes: 1 a thing of a class, 2 an agent
    and its event of a class, 3 above, 4 below, 5 left, 6 right, 7 near, on and under a thing of a class, 8 an agent of
    a class. A class that takes part has a unit direction, so it enters (the floors are 0.679366 and 0.848528); every
    other class has no weight: it does not enter and ties to nothing. In both views and both seeds the cup·mug is 0.96
    and left·right 0.93; above·below is 0.97 in s0 and 0.85 in s1, below the run's cosine 0.9. The paraphrase step has
    units for three pairs of words of the first view's classes and for two relation alternations; the role-filler step
    one admitted unit and one note for the box."""
    PARAMS = dict(hidden=9, seeds=2, cosine=0.9, record_floor=0.85, twins=False, workers=1, threads=1)

    def setUp(self):
        self.start({
            "patterns.report.json": {"params": {"min_families": 2}},
            "paraphrase/candidates.jsonl": [
                {"id": "paraphrase-E000001", "status": "rejected", "pattern": {"kind": "class", "atoms": ["bake ↔ roast"]}},
                {"id": "paraphrase-E000002", "status": "admitted", "pattern": {"kind": "class", "atoms": ["bake ↔ stew"]}},
                {"id": "paraphrase-E000003", "status": "rejected", "pattern": {"kind": "class", "atoms": ["chef ↔ cook"]}},
                {"id": "paraphrase-E000004", "status": "note", "pattern": {"kind": "substitution", "atoms": ["L:" + NEAR, "R:" + ON]}},
                {"id": "paraphrase-E000005", "status": "admitted", "pattern": {"kind": "substitution",
                                                                             "atoms": ["L:" + ABOVE, "R:" + BELOW]}}],
            "role_filler/candidates.jsonl": [
                {"id": "role-filler-U000001", "status": "admitted", "pattern": {"a": "box", "b": "box", "map": [["Near", "On"]]}},
                {"id": "role-filler-U000002", "status": "note", "pattern": {"a": "box", "b": "box", "map": [["On", "Under"]]}}]},
            self.weights())

    @staticmethod
    def weights() -> dict:
        """The unit direction of each class that takes part, by its name, in each seed model."""
        import numpy as np
        E = np.eye(9)
        unit = lambda v: v / np.linalg.norm(v)                               # noqa: E731
        side = lambda c: math.sqrt(1 - c * c)                                # noqa: E731
        s0 = {canon(AGENT, word("bake")): E[0], canon(AGENT, word("boil"), word("cook", "$x1")): E[1],
              canon(word("box", "$x1"), NEAR): E[2], canon(word("$c1", "$x1"), NEAR): E[2],
              word("cup", "$x1"): E[3], word("mug", "$x1"): unit(0.96 * E[3] + 0.28 * E[4]),
              ABOVE: E[5], BELOW: unit(0.97 * E[5] + side(0.97) * E[6]), LEFT: E[7], RIGHT: unit(0.93 * E[7] + side(0.93) * E[8])}
        return {"s0": s0, "s1": {**s0, BELOW: unit(0.85 * E[5] + side(0.85) * E[6])}}

    def run_step(self) -> dict:
        return self.run_on(counts_corpus())

    def test_the_classes_and_the_ties(self):
        res = self.run_step()
        lex, shape = (res["views"][v]["records"] for v in ("lexicalized", "shape"))
        self.assertEqual([(c.number, len(c.fams), c.name.text) for c in self.steps["lexicalized"].classes], [
            (1, 5, AGENT), (2, 4, ABOVE), (3, 4, BELOW), (4, 3, word("cup", "$x1")), (5, 3, word("mug", "$x1")),
            (6, 3, canon(AGENT, word("bake"))), (7, 3, LEFT), (8, 3, RIGHT), (9, 2, canon(word("box", "$x1"), NEAR)),
            (10, 2, canon(AGENT, word("boil"), word("cook", "$x1")))])
        self.assertEqual([(c.number, len(c.fams), c.name.text) for c in self.steps["shape"].classes], [
            (1, 10, word("$c1", "$x1")), (2, 5, canon(AGENT, word("$c1"))), (3, 4, ABOVE), (4, 4, BELOW), (5, 3, LEFT), (6, 3, RIGHT),
            (7, 2, canon(word("$c1", "$x1"), NEAR)), (8, 2, canon(AGENT, word("$c1"), word("$c2", "$x1")))])
        self.assertEqual([c["enters"] for c in lex["classes"]], [False] + [True] * 9)
        self.assertEqual([c["enters"] for c in shape["classes"]], [False, False] + [True] * 5 + [False])
        self.assertEqual(r5([res["views"][v]["models"]["s0"]["floor"] for v in ("lexicalized", "shape")]), r5([0.679366, 0.848528]))
        # every recorded pair is TIED in s0: above·below (0.97, in one seed), the cup·mug (0.96), left·right (0.93)
        self.assertEqual(r5([(t["a"], t["b"], t["cosine"], t["stable_at"]["0.9"], t["families"]) for t in lex["ties"]]),
                         r5([(2, 3, 0.97, 1, {"a": 4, "b": 4, "both": 3}), (4, 5, 0.96, 2, {"a": 3, "b": 3, "both": 0}),
                             (7, 8, 0.93, 2, {"a": 3, "b": 3, "both": 2})]))
        self.assertEqual(r5([(t["a"], t["b"], t["cosine"], t["stable_at"]["0.9"]) for t in shape["ties"]]),
                         r5([(3, 4, 0.97, 1), (5, 6, 0.93, 2)]))

    def test_the_counts(self):
        res = self.run_step()
        lex, shape = res["views"]["lexicalized"], res["views"]["shape"]
        alts = lex["records"]["alternations"]
        self.assertEqual([(a["id"], a.get("slots") or a.get("atoms"), a["tied"], a["learned"], a["place"]) for a in alts], [
            (aid(1), [["bake", "roast"]], True, False, {"class": 6}), (aid(2), [["bake", "stew"]], True, False, {"class": 6}),
            (aid(3), [["boil", "fry"]], True, False, {"class": 10}),
            (aid(4), [["boil", "fry"], ["cook", "chef"]], True, False, {"class": 10}),          # two slots
            (aid(5), [["chef", "cook"]], True, False, {"class": 10}), (aid(6), [["cup", "mug"]], True, True, {"pair": [4, 5]}),
            (aid(7), [["roast", "stew"]], True, False, {"class": 6}), (aid(8), [ABOVE, BELOW], True, True, {"pair": [2, 3]}),
            (aid(9), [LEFT, RIGHT], True, True, {"pair": [7, 8]}), (aid(10), [NEAR, ON], True, False, {"class": 9}),
            (aid(11), [NEAR, UNDER], True, False, {"class": 9}), (aid(12), [ON, UNDER], True, False, {"class": 9})])
        self.assertEqual([a["lookup"] for a in alts[7:]], [
            {"paraphrase": {"id": "paraphrase-E000005", "status": "admitted"}, "role_filler": []},
            {"paraphrase": None, "role_filler": []},
            # the box is the class of the first argument of near, on and under: the role-filler step's units for it
            {"paraphrase": {"id": "paraphrase-E000004", "status": "note"},
             "role_filler": [{"id": "role-filler-U000001", "status": "admitted", "class": "box"}]},
            {"paraphrase": None, "role_filler": []},
            {"paraphrase": None, "role_filler": [{"id": "role-filler-U000002", "status": "note", "class": "box"}]}])
        self.assertEqual(alts[3]["lookup"], {"paraphrase": [None, {"id": "paraphrase-E000003", "status": "rejected"}]})
        self.assertEqual(lex["alternations"], {
            # the two-slot alternation is in the totals, not in the one-slot counts
            "class": {"total": 7, "one_slot": 6, "tied": 7, "learned": 1,
                      "lookup": {"learned": {"never proposed": 1}, "class_only": {"admitted": 1, "rejected": 2, "never proposed": 2}},
                      "class_only_families": {"1": 0, "2": 2, "3-4": 3, "5-9": 0, "10+": 0},
                      # the cup and the mug share no family; roast·stew and boil·fry stand in common families, never in one
                      # sentence
                      "never_proposed": {"learned": {"across_only": 0, "together": 0, "no_family": 1},
                                         "class_only": {"across_only": 2, "together": 0, "no_family": 0}}},
            "relation": {"total": 5, "tied": 5, "learned": 2,
                         "paraphrase": {"learned": {"admitted": 1, "never proposed": 1}, "class_only": {"note": 1, "never proposed": 2}},
                         # a unit that is not admitted counts as a unit, not as admitted
                         "role_filler": {"learned": {"with a unit": 0, "admitted": 0}, "class_only": {"with a unit": 2, "admitted": 1}},
                         # on and under: a unit of the role-filler step only, so it is not without a unit
                         "without_unit": {"learned": 1, "class_only": 1}}})
        self.assertEqual(shape["alternations"]["relation"], {
            "total": 5, "tied": 5, "learned": 2,
            "paraphrase": {"learned": {"admitted": 1, "never proposed": 1}, "class_only": {"note": 1, "never proposed": 2}},
            "role_filler": {"learned": {"with a unit": 0, "admitted": 0}, "class_only": {"with a unit": 0, "admitted": 0}},
            "without_unit": {"learned": 1, "class_only": 2}})
        groups = lex["records"]["groups"]
        frames = [(g["group"]["classes"], g["tests"]["contrast"]["pairs"]) for g in groups if g["pattern"]["reading"]["kind"] == "frame"]
        self.assertEqual(frames, [
            ([4, 5], [{"words": ["cup", "mug"], "source": None, "status": "untested"}]),
            ([10], [{"words": ["boil", "fry"], "source": None, "status": "untested"},
                    {"words": ["cook", "chef"], "source": "paraphrase-E000003", "status": "rejected"}]),
            ([6], [{"words": ["bake", "roast"], "source": "paraphrase-E000001", "status": "rejected"},
                   {"words": ["bake", "stew"], "source": "paraphrase-E000002", "status": "admitted"},
                   {"words": ["roast", "stew"], "source": None, "status": "untested"}])])
        g = lex["groups"]
        # a frame with a unit for one of its pairs of words is not without a unit
        self.assertEqual((g["readings"], g["status"], g["frames_without_unit"]), (
            {"learned": {"pattern": 0, "frame": 1, "none": 2}, "by_construction": {"pattern": 0, "frame": 2, "none": 1}},
            {"learned": {"candidate": 1, "note": 2}, "by_construction": {"candidate": 2, "note": 1}},
            {"learned": 1, "by_construction": 0}))
        self.assertEqual(shape["groups"]["frames_without_unit"], {"learned": 0, "by_construction": 0})
        self.assertEqual((lex["ties"]["by_shared"], lex["ties"]["by_seeds"]),
                         ({"0": 1, "1": 0, "2": 1, "3-4": 1, "5-9": 0, "10+": 0}, {"1": 1, "2": 2}))

    def test_the_page(self):
        page = self.run_step()["page"]
        self.assertIn("3 pairs of classes are TIED at cosine 0.9 (in every seed: 2; between classes that share one or two families: 1)",
                      page)
        self.assertIn("1 class-word alternation is shown by a TIED pair; of the 1 with one pair of words, by what the paraphrase step "
                      "said of the two words: admitted 0, rejected 0, candidate 0, note 0, split 0, never proposed 1. Another 6 are tied "
                      "only inside a class: by construction.", page)
        relation = between(page, "## Relation alternations", "## What only the autoencoder proposes")
        self.assertIn("**lexicalized**: 5 relation alternations; tied: 5 — 2 shown by a TIED pair (learned), 3 only inside a class "
                      "(class-only). The paraphrase step has a unit for 1 (admitted 1) of the learned ones and for 1 (note 1) of the "
                      "class-only ones. The role-filler step has a unit for 0 of the learned ones (0 admitted) and for 2 of the "
                      "class-only ones (1 admitted).\n", relation)
        self.assertIn("**shape**: 5 relation alternations; tied: 5 — 2 shown by a TIED pair (learned), 3 only inside a class "
                      "(class-only). The paraphrase step has a unit for 1 (admitted 1) of the learned ones and for 1 (note 1) of the "
                      "class-only ones.\n", relation)
        only_ae = between(page, "## What only the autoencoder proposes", "## Sensitivity")
        self.assertIn("\n- **lexicalized**: By the model: 1 of the 1 learned group read as a frame has no unit of the paraphrase step "
                      "for any of its pairs of words; 1 class-word alternation of one pair of words shown by a TIED pair was never "
                      "proposed there; 1 relation alternation shown by a TIED pair has no unit of the paraphrase or the role-filler step. "
                      "Of this 1 alternation never proposed there, by the two features shown: in common families and never in one "
                      "sentence 0 · in one sentence 0 · sharing no family 1. By construction, not by the model: 0 of the 2 groups by "
                      "construction read as a frame have no unit; 2 class-word alternations of one pair of words and 1 relation "
                      "alternation that only a class shows have none. Of the 2 class-word alternations never proposed there that only a "
                      "class shows: "
                      "never in one sentence 2 · in one sentence 0.\n", only_ae)
        self.assertIn("\n- **shape**: This view has no class word: no frame and no class-word alternation. 1 relation alternation shown "
                      "by a TIED pair has no unit of the paraphrase step; 2 that only a class shows have none.\n", only_ae)
        # the orders: the pair in more seeds before the larger cosine; the admitted before the rejected; the class with
        # more families first
        strong = between(page, "### TIED pairs with no feature of one class a part of a feature of the other: lexicalized",
                         "### TIED pairs with no feature of one class a part of a feature of the other: shape")
        pairs = lambda text: re.findall(r"^\| (\d+): .*? \| (\d+): ", text, re.M)          # noqa: E731
        self.assertEqual(pairs(between(strong, "Sharing at least 2 families", "Sharing no family")), [("7", "8"), ("2", "3")])
        self.assertEqual(pairs(strong[strong.index("Sharing no family"):]), [("4", "5")])
        only = between(page, "### Only inside a class: tied by construction", "## Relation alternations")
        words = lambda text: re.findall(r"^\| autoencoder-alternation-L\d+ \| (\w+ / \w+) \|.*\| class (\d+), ", text, re.M)   # noqa: E731
        self.assertEqual(words(between(only, "Those the paraphrase step admitted or rejected", "The others, at most 15")),
                         [("bake / stew", "6"), ("bake / roast", "6"), ("chef / cook", "10")])
        self.assertEqual(words(only[only.index("The others, at most 15: those in the classes with the most families first, then by "
                                               "the two words:"):]),
                         [("roast / stew", "6"), ("boil / fry", "10")])
        self.assertIn("The twins were not trained.", page)
        self.assertNotIn("weighs a class differently from the run", page)
        rows = between(page, "The class-only ones with a unit (at most 15):", "**shape**")             # the lexicalized view's
        self.assertIn("| paraphrase paraphrase-E000004 (note); role-filler role-filler-U000001 (admitted, box) |", rows)
        self.assertIn("| paraphrase —; role-filler role-filler-U000002 (note, box) |", rows)

    def test_what_only_the_autoencoder_proposes_names_the_steps_that_were_run(self):
        os.remove(os.path.join(self.out, "paraphrase", "candidates.jsonl"))
        page = self.run_step()["page"]
        only_ae = between(page, "## What only the autoencoder proposes", "## Sensitivity")
        self.assertIn("\n- **lexicalized**: By the model: 2 relation alternations shown by a TIED pair have no unit of the role-filler "
                      "step. By construction, not by the model: 1 relation alternation that only a class shows has none. The paraphrase "
                      "step was not run on this run: nothing was looked up there.\n", only_ae)


def order_corpus() -> list[dict]:
    """Sixteen mining families, each sentence a graph of its own: a dog and a cat (A0–A4), each of them running in A0 and
    A1; a cup and a mug (B0–B2); a thing near another and a thing on another (C0–C4), a box in C0 and C1; a thing above
    another and a thing below another (D0–D2)."""
    rel = lambda head: [(head, ["sk_a_1", "sk_b_1"], "r1")]                 # noqa: E731
    families = [(f"A{f}", [act("run") + [thing(w)] if f < 2 else [thing(w)] for w in ("dog", "cat")]) for f in range(5)]
    families += [(f"B{f}", [[thing("cup")], [thing("mug")]]) for f in range(3)]
    families += [(f"C{f}", [([thing("box", "sk_a_1")] if f < 2 else []) + rel(h) for h in ("Near", "On")]) for f in range(5)]
    families += [(f"D{f}", [rel("Above"), rel("Below")]) for f in range(3)]
    return [graph(f"{family}s{k}", family, atoms) for family, sentences in families for k, atoms in enumerate(sentences)]


@needs_scipy
class PlaceOrderTests(ByName, unittest.TestCase):
    """The class-only rows are ordered by the families of the class of their PLACE, not of the first class that shows
    them. The classes, in order: 1 the dog and the cat (A0–A4), 2 near and on (C0–C4), 3 the cup and the mug (B0–B2), 4
    above and below (D0–D2), 5 the running dog and cat (A0, A1), 6 the box near and on (C0, C1). Classes 1 and 2 have
    no weight and do not enter s0; the other four enter and tie to nothing. So the dog and the cat alternate inside
    classes 1 and 5 and are shown in class 5 (2 families), the cup and the mug in class 3 (3 families); near and on
    inside classes 2 and 6, shown in class 6, above and below in class 4. The paraphrase step has a unit for each of the
    two relation alternations and none for the two pairs of words."""
    PARAMS = dict(views=["lexicalized"], hidden=4, seeds=1, cosine=0.9, record_floor=0.85, twins=False, workers=1, threads=1)

    def setUp(self):
        import numpy as np
        E = np.eye(4)
        self.start({
            "patterns.report.json": {"params": {"min_families": 2}},
            "paraphrase/candidates.jsonl": [
                {"id": "paraphrase-E000001", "status": "note", "pattern": {"kind": "substitution", "atoms": ["L:" + NEAR, "R:" + ON]}},
                {"id": "paraphrase-E000002", "status": "note", "pattern": {"kind": "substitution", "atoms": ["L:" + ABOVE, "R:" + BELOW]}}]},
            {"s0": {word("cup", "$x1"): E[0], ABOVE: E[1], canon(AGENT, word("run"), word("cat", "$x1")): E[2],
                    canon(word("box", "$x1"), NEAR): E[3]}})

    def test_a_class_only_row_takes_the_families_of_the_class_of_its_place(self):
        res = self.run_on(order_corpus())
        recs = res["views"]["lexicalized"]["records"]
        self.assertEqual([(c["class"], c["families"], c["name"], c["enters"]) for c in recs["classes"]], [
            (1, 5, word("cat", "$x1"), False), (2, 5, NEAR, False), (3, 3, word("cup", "$x1"), True), (4, 3, ABOVE, True),
            (5, 2, canon(AGENT, word("run"), word("cat", "$x1")), True), (6, 2, canon(word("box", "$x1"), NEAR), True)])
        self.assertEqual([(a.get("slots") or a.get("atoms"), a["where"]["classes"], a["place"], a["learned"]) for a in recs["alternations"]], [
            ([["cat", "dog"]], [1, 5], {"class": 5}, False), ([["cup", "mug"]], [3], {"class": 3}, False),
            ([ABOVE, BELOW], [4], {"class": 4}, False), ([NEAR, ON], [2, 6], {"class": 6}, False)])
        page = res["page"]
        # the cup and the mug (class 3, three families) before the dog and the cat (class 5, two), although the first class
        # that shows the dog and the cat has five
        only = between(page, "The others, at most 15: those in the classes with the most families first,", "## Relation alternations")
        self.assertEqual(re.findall(r"^\| autoencoder-alternation-L\d+ \| (\w+ / \w+) \|.*\| (class \d+, [^|]+) \|", only, re.M),
                         [("cup / mug", "class 3, 3 families"), ("cat / dog", "class 5, 2 families (+1)")])
        # likewise above and below (class 4) before near and on (class 6, though class 2 shows them too)
        rel = between(page, "The class-only ones with a unit (at most 15):", "## What only the autoencoder proposes")
        self.assertEqual(re.findall(r"^\| autoencoder-alternation-L\d+ \| `(\w+)\(.*\| (class \d+, [^|]+) \|", rel, re.M),
                         [("Above", "class 4, 3 families"), ("Near", "class 6, 2 families (+1)")])


@needs_scipy
class GridToleranceTests(ByName, unittest.TestCase):
    """The counts of the cosine grid take a pair whose cosine in s0 lies within the tolerance below a value of the grid at
    that value: the order toy, one seed model, in which only the cup and the thing above another have a weight — the cup
    at (1, 0, 0, 0), above at (4, 3, z, 0) with z = 0.000177, so that their cosine 4 / √(25 + z²) is 0.8 less 5.0e-10."""
    PARAMS = dict(views=["lexicalized"], hidden=4, seeds=1, cosine=0.9, record_floor=0.85, twins=False, workers=1, threads=1)

    def test_a_pair_within_the_tolerance_below_a_grid_value_counts_at_that_value(self):
        import numpy as np
        cup, above = np.array([1, 0, 0, 0], dtype=np.float32), np.array([4, 3, 0.000177, 0], dtype=np.float32)
        _, C = AE.cosines_of(np.stack([cup, above], axis=1))
        self.assertTrue(0.8 - AE.EPS < C[0, 1] < 0.8, C[0, 1])
        self.start({"patterns.report.json": {"params": {"min_families": 2}}}, {"s0": {word("cup", "$x1"): cup, ABOVE: above}})
        v = self.run_on(order_corpus())["views"]["lexicalized"]
        self.assertEqual([(c["class"], c["name"], c["enters"]) for c in v["records"]["classes"]][2:4],
                         [(3, word("cup", "$x1"), True), (4, ABOVE, True)])
        self.assertEqual({t: b["pairs"] for t, b in v["ties"]["by_cosine"].items()}, {"0.8": 1, "0.85": 0, "0.9": 0, "0.95": 0})
        self.assertEqual(v["records"]["ties"], [])                            # under the record floor 0.85: no record


def clone(x):
    return json.loads(json.dumps(x))


def table_rows(text: str, caption: str) -> list[str]:
    """The rows of the first table after ``caption``: the lines after the header's rule, up to the first that is not a
    row."""
    lines = text[text.index(caption):].split("\n")
    start = next(k for k, line in enumerate(lines) if line.startswith("|---"))
    rows = []
    for line in lines[start + 1:]:
        if not line.startswith("| "):
            break
        rows.append(line)
    return rows


def example_lines(text: str, heading: str) -> list[str]:
    """The examples listed under ``heading``."""
    lines = text[text.index(heading):].split("\n")
    start = lines.index("Examples:") + 2                                      # a blank line, then the list
    return lines[start:lines.index("", start)]


def copy_of(template: dict, k: int, status: str | None = None, seeds: int = 0, both: int = 0, x: int = 0, words=None, atoms=None,
            place: int | None = None) -> dict:
    """A copy of an alternation record with the id ``k`` and its keys set by hand: the paraphrase step's unit with
    ``status`` (none: never proposed); for a learned one the seeds of its pair, the families its two features share and
    x's; its two words (by default two of its own) or its two atoms; the class of its place."""
    a = clone(template)
    a["id"] = aid(100000 + k)
    a["lookup"]["paraphrase"] = None if status is None else {"id": f"paraphrase-E9{k:05d}", "status": status}
    if a["learned"]:
        a["stable"]["pair"], a["support"]["both"], a["support"]["x"] = seeds, both, x
    if a["kind"] == "class":
        a["slots"] = [list(words or (f"w{k:03d}", f"z{k:03d}"))]
    if atoms:
        a["atoms"] = list(atoms)
    if place is not None:
        a["place"], a["where"]["classes"] = {"class": place}, [place]
    return a


@needs_scipy
class PageTableTests(WiringToy, unittest.TestCase):
    """The page rendered from the wiring toy's result with its rows multiplied — copies with new numbers and ids, their
    keys set by hand. Every capped table gets more rows than it shows: the two tables of TIED pairs with no part, each
    with more than the 200 rows the page keeps while it reads the records; the learned groups read as a pattern, as a
    frame and without a reading; the learned class-word alternations the paraphrase step rejected, left as a candidate
    or a note, or never proposed; the two tables of the class-only ones; the three tables of relation alternations. And
    every term of a table's order but the last puts rows in place alone: the seeds of the pairs that share families; the
    smaller class's families and the seeds of those that share none; the seeds, the classes and the families of the
    patterns; the seeds, the families the two features share and the two words of the learned class-word alternations
    (in the table of those never proposed: the four tables share one order); the admitted first, the class's families
    and the two words of the class-only ones (the last two in both their tables); the seeds, the families the two
    features share and the two atoms as the records spell them (a scoped atom before an unscoped one) of the learned
    relation alternations, in both their tables, and the class's families and the two atoms of the class-only ones.
    Counts of their own stand in these places: in the result, the readings of the learned groups, s0's two R² and the
    learned class-word outcomes; s0's row of the models' table; the ties' labels, the TIED pairs in groups and those
    with no part; the seed models' table; the class-word outcomes of the learned and of the class-only alternations,
    with their never-proposed splits; the units of the paraphrase and the role-filler steps for the learned and the
    class-only relation alternations, and those without a unit; the datasets' TIED pairs that pass, fail or are absent."""

    def result(self) -> tuple[dict, dict]:
        res, _ = self.run_step()
        records = {v: r.pop("records") for v, r in res["views"].items()}
        for r in res["views"].values():
            r.pop("arrays")
        res.pop("page")
        return clone(res), records

    def test_the_tables_of_ties_show_their_limit_in_their_order(self):
        report, records = self.result()
        recs = records["lexicalized"]
        tied = [t for t in recs["ties"] if t["passes"] and not t["part_of"]]
        shared, apart = next(t for t in tied if t["families"]["both"] >= 2), next(t for t in tied if t["families"]["both"] == 0)

        def tie(template, a, seeds, families=None):
            t = clone(template)
            t["a"], t["b"], t["stable_at"]["0.88"] = a, a + 1000, seeds
            if families:
                t["families"] = {"a": families[0], "b": families[1], "both": 0}
            return t
        # 250 pairs that share two families, every twelfth tied in all three seeds: more than the 200 the page keeps
        # while it reads the records
        ties = [tie(shared, 100 + i, 3 if i % 12 == 0 else 1) for i in range(250)]
        # 246 pairs that share no family, the best of them first and last: the smaller class's families first, then the
        # seeds, then the order of the records
        ties += [tie(apart, 699, 1, (6, 5))] + [tie(apart, 800 + k, 1, (1, 1)) for k in range(240)]
        ties += [tie(apart, 700, 3, (2, 9)), tie(apart, 701, 1, (3, 3)), tie(apart, 702, 1, (4, 4)), tie(apart, 703, 2, (4, 5)),
                 tie(apart, 710, 2, (1, 1))]
        recs["ties"] = ties
        known = {c["class"] for c in recs["classes"]}
        recs["classes"] += [dict(clone(recs["classes"][0]), **{"class": n}) for t in ties for n in (t["a"], t["b"]) if n not in known]
        page = AE.summary("toy", report, records)
        part = between(page, "### TIED pairs with no feature of one class a part of a feature of the other: lexicalized", "## Groups")
        first = lambda rows: [int(re.match(r"\| (\d+): ", row).group(1)) for row in rows]      # noqa: E731
        self.assertEqual(first(table_rows(part, "Sharing at least 2 families")), [100 + i for i in range(0, 240, 12)])
        self.assertEqual(first(table_rows(part, "Sharing no family")), [699, 703, 702, 701, 700, 710, 800, 801, 802, 803])

    def test_the_tables_of_groups_show_their_limit_in_their_order(self):
        report, records = self.result()
        recs = records["lexicalized"]
        learned = [g for g in recs["groups"] if g["group"]["learned"]]
        pattern, frame, none = (next(g for g in learned if g["pattern"]["reading"]["kind"] == k) for k in ("pattern", "frame", None))

        def group(template, k, seeds=2, classes=2, union=2):
            g = clone(template)
            g["id"] = f"autoencoder-L1{k:05d}"
            g["group"]["stable_seeds"], g["group"]["classes"] = seeds, list(range(1, classes + 1))
            g["group"]["families"]["union"] = union
            return g
        # the seeds first, then the classes, then the families of the union, then the ids: 2 before 4 by its classes, 4
        # before 1 by its families, 1 before 10 by its seeds; 3, of the most classes and families, after them all by its
        # seeds
        patterns = [group(pattern, 1, 3, 2, 9), group(pattern, 2, 3, 3, 4), group(pattern, 3, 1, 9, 9), group(pattern, 4, 3, 2, 12)]
        patterns += [group(pattern, 10 + k) for k in range(17)]
        # the mutual-information record of a pattern: the wiring toy's, with the statuses of both readings of its probe;
        # one with the plain reading's alone (11); none (12)
        patterns[5]["tests"] = {"residual": {"source": "mutual-information-L000777", "status": "candidate", "plain": "note"}}
        patterns[6]["tests"] = {}
        recs["groups"] = patterns + [group(frame, 100 + k) for k in range(35)] + [group(none, 200 + k) for k in range(12)]
        page = AE.summary("toy", report, records)
        ids = lambda rows: [int(re.match(r"\| autoencoder-L1(\d+) \| ", row).group(1)) for row in rows]   # noqa: E731
        rows = table_rows(page, "The learned groups read as a pattern, at most 15:")
        self.assertEqual(ids(rows), [2, 4, 1] + list(range(10, 22)))
        record = lambda row: re.search(r"\| ([^|]*) \| ([^|]*) \| ([^|]*) \|$", row).groups()             # noqa: E731
        self.assertEqual([record(row) for row in rows[3:6]], [
            ("mutual-information-L000009", "admitted", "admitted · note"), ("mutual-information-L000777", "candidate", "note · —"),
            ("—", "—", "— · —")])
        self.assertEqual(ids(table_rows(page, "Every learned group read as a frame (at most 30)")), list(range(100, 130)))
        self.assertEqual(ids(table_rows(page, "The learned groups without a reading, at most 10")), list(range(200, 210)))

    @staticmethod
    def ids(rows: list[str]) -> list[int]:
        """The numbers of the copies a table shows, in its order."""
        return [int(re.match(r"\| autoencoder-alternation-L1(\d+) \| ", row).group(1)) for row in rows]

    @staticmethod
    def with_classes(recs: dict, families: dict):
        """Classes of the numbers and the families given, for the places of the class-only copies."""
        recs["classes"] += [dict(clone(recs["classes"][0]), **{"class": c, "families": n}) for c, n in families.items()]

    def test_the_tables_of_class_word_alternations_show_their_limit_in_their_order(self):
        report, records = self.result()
        recs = records["lexicalized"]
        alts = recs["alternations"]
        cup = next(a for a in alts if a["kind"] == "class" and a["learned"])
        bake = next(a for a in alts if a["kind"] == "class" and a["tied"] and not a["learned"])
        self.with_classes(recs, {901: 9, 902: 5, 903: 2})
        # never proposed: the seeds of the pair first, then the families the two features share — not x's —, then the
        # two words: 2 before 1 by its families, 1 before 4 by its seeds, 4 before 3 by its words
        never = [copy_of(cup, 1, None, 2, 1, 9, ("ab", "ac")), copy_of(cup, 2, None, 2, 3, 1, ("ba", "bc")),
                 copy_of(cup, 3, None, 1, 9, 9, ("ca", "cc")), copy_of(cup, 4, None, 1, 9, 0, ("bb", "cc"))]
        never += [copy_of(cup, 10 + k) for k in range(42)]
        recs["alternations"] = never + [copy_of(cup, 100 + k, "rejected") for k in range(45)]
        recs["alternations"] += [copy_of(cup, 200 + k, "candidate") for k in range(25)] + [copy_of(cup, 300 + k, "admitted") for k in range(7)]
        # class-only, admitted or rejected: the admitted first, then the class's families, then the two words — 706 before
        # 702 as admitted, 706 before 701 by its class, 705 before 703 by its words
        recs["alternations"] += [
            copy_of(bake, 701, "admitted", words=("ya", "yb"), place=903), copy_of(bake, 702, "rejected", words=("ab", "ac"), place=901),
            copy_of(bake, 703, "rejected", words=("xa", "xb"), place=901), copy_of(bake, 704, "rejected", words=("aa", "ab"), place=902),
            copy_of(bake, 705, "rejected", words=("ma", "mb"), place=901), copy_of(bake, 706, "admitted", words=("za", "zb"), place=901)]
        recs["alternations"] += [copy_of(bake, 710 + k, "rejected", place=903) for k in range(30)]
        # the other class-only ones: the class's families first, then the two words — 802 before 801 by its class, 803
        # before 802 by its words
        recs["alternations"] += [
            copy_of(bake, 801, "candidate", words=("ab", "ac"), place=903), copy_of(bake, 802, "note", words=("yb", "yc"), place=901),
            copy_of(bake, 803, None, words=("xb", "xc"), place=901), copy_of(bake, 804, "split", words=("aa", "ab"), place=902)]
        recs["alternations"] += [copy_of(bake, 810 + k, "note", place=903) for k in range(15)]
        page = AE.summary("toy", report, records)
        ids = self.ids
        self.assertEqual(ids(table_rows(page, "### Never proposed by the paraphrase step")), [2, 1, 4, 3] + list(range(10, 46)))
        self.assertEqual(ids(table_rows(page, "### The paraphrase step rejected")), list(range(100, 140)))
        self.assertEqual(ids(table_rows(page, "### The paraphrase step left as a candidate or a note")), list(range(200, 220)))
        self.assertEqual(ids(table_rows(page, "### The paraphrase step admitted")), list(range(300, 307)))
        for heading, first in (("### The paraphrase step admitted", 300), ("### The paraphrase step rejected", 100),
                               ("### The paraphrase step left as a candidate or a note", 200)):
            self.assertEqual([line.split(":")[0] for line in example_lines(page, heading)],
                             [f"- {aid(100000 + first + k)}" for k in range(5)], heading)
        only = between(page, "### Only inside a class: tied by construction", "## Relation alternations")
        self.assertEqual(ids(table_rows(only, "Those the paraphrase step admitted or rejected (at most 30)")),
                         [706, 701, 702, 705, 703, 704] + list(range(710, 734)))
        self.assertEqual(ids(table_rows(only, "The others, at most 15")), [803, 802, 804, 801] + list(range(810, 821)))
        self.assertIn("| class 901, 9 families | paraphrase-E900706 (admitted) |", only)

    def test_the_tables_of_relation_alternations_show_their_limit_in_their_order(self):
        report, records = self.result()
        recs = records["lexicalized"]
        alts = recs["alternations"]
        below = next(a for a in alts if a["kind"] == "relation" and a["learned"])
        near = next(a for a in alts if a["kind"] == "relation" and not a["learned"])
        self.with_classes(recs, {901: 9, 903: 2})
        scoped = [f"Not|{h}($x1,$x2)|asserted" for h in ("Below", "Under")]   # inside a scope: before any atom outside one

        def learned(base: int, status: str | None) -> list[dict]:
            # the seeds first, then the families the two features share, then the two atoms as the records spell them:
            # 2 before 1 by its seeds, 4 before 3 by its families, 5 before 3 by its atoms — the scoped ones, though a
            # reader puts `Above` before `Not ▸ Below`
            keyed = [(1, 2, 5, (ABOVE, BELOW)), (2, 3, 0, (BELOW, UNDER)), (3, 2, 1, (ABOVE, BELOW)), (4, 2, 5, (BELOW, UNDER)),
                     (5, 2, 1, scoped)]
            return [copy_of(below, base + k, status, seeds, both, atoms=atoms) for k, seeds, both, atoms in keyed]
        recs["alternations"] = learned(400, "note") + [copy_of(below, 410 + k, "note") for k in range(30)]
        recs["alternations"] += learned(500, None) + [copy_of(below, 510 + k) for k in range(15)]
        # class-only, with a unit: the class's families first, then the two atoms — 602 before 601 by its class, 603
        # before 602 by its atoms
        recs["alternations"] += [copy_of(near, 601, "note", atoms=(ABOVE, BELOW), place=903),
                                 copy_of(near, 602, "note", atoms=(BELOW, UNDER), place=901),
                                 copy_of(near, 603, "note", atoms=scoped, place=901)]
        recs["alternations"] += [copy_of(near, 610 + k, "note") for k in range(17)]
        page = AE.summary("toy", report, records)
        ids, keyed = self.ids, [2, 1, 4, 5, 3]
        self.assertEqual(ids(table_rows(page, "The learned ones with a unit (at most 30)")), [400 + k for k in keyed] + list(range(410, 435)))
        self.assertEqual(ids(table_rows(page, "The other learned ones, at most 15")), [500 + k for k in keyed] + list(range(510, 520)))
        self.assertEqual(ids(table_rows(page, "The class-only ones with a unit (at most 15)")), [603, 602, 601] + list(range(610, 622)))
        self.assertIn("| `Not ▸ Below($x1,$x2)` ⇄ `Not ▸ Under($x1,$x2)` |", page)

    def test_each_count_stands_in_its_place(self):
        self.write("role_filler/candidates.jsonl", [])                       # read, without a unit: its counts are there
        report, records = self.result()
        v = report["views"]["lexicalized"]
        ac, ar, ti = v["alternations"]["class"], v["alternations"]["relation"], v["ties"]
        ac["lookup"]["learned"] = {"admitted": 11, "rejected": 12, "candidate": 13, "note": 14, "split": 15, "never proposed": 16}
        ac["never_proposed"]["learned"] = {"across_only": 3, "together": 4, "no_family": 5}
        ac["lookup"]["class_only"] = {"admitted": 71, "rejected": 72, "candidate": 73, "note": 74, "split": 75, "never proposed": 76}
        ac["never_proposed"]["class_only"] = {"across_only": 37, "together": 39, "no_family": 0}
        ar["paraphrase"] = {"learned": {"admitted": 81, "note": 82, "never proposed": 83},
                            "class_only": {"rejected": 84, "split": 85, "never proposed": 86}}
        ar["role_filler"] = {"learned": {"with a unit": 88, "admitted": 87}, "class_only": {"with a unit": 90, "admitted": 89}}
        ar["without_unit"] = {"learned": 91, "class_only": 92}
        s0 = v["models"]["s0"]
        s0["fit"].update(recon=0.123456, r2=0.234567, r2_held=0.345678, mean_activation=0.456789, active=1.5678)
        s0["params"]["passes"] = 1234
        v["groups"]["readings"]["learned"] = {"pattern": 51, "frame": 52, "none": 53}
        ti["labels"] = {"part_of": 21, "one_instance": 22, "across_only": 23, "with_alternation": 24}
        ti["no_part_of"] = {"pairs": 30, "shared": 31, "fewer": 32, "exclusive": 33}
        ti["tied"], ti["in_groups"] = 35, 34
        ti["seeds"] = {"s1": {"tied": 61, "kept": 0.1, "jaccard": 0.2}, "s2": {"tied": 62, "kept": 0.3, "jaccard": 0.4}}
        for d, counts in zip(sorted(v["datasets"]), ((41, 42, 43), (44, 45, 46))):
            v["datasets"][d].update(zip(("holds", "fails", "absent"), counts))
        page = AE.summary("toy", report, records)
        for text in (
                "complete linkage makes 3 learned groups (51 read as a pattern, 52 as a frame, 53 without a reading)",
                "The 81 learned ones with one pair of words, by what the paraphrase step said of the two words: admitted 11, rejected "
                "12, candidate 13, note 14, split 15, never proposed 16.",
                "1 class-word alternation is shown by a TIED pair; of the 81 with one pair of words, by what the paraphrase step "
                "said of the two words: admitted 11, rejected 12, candidate 13, note 14, split 15, never proposed 16.",
                "Of the TIED pairs: 21 have a feature of the one class that is a part of a feature of the other (part of); 22 have a "
                "sentence in which one template instance emitted an atom of each name (one instance); 23 stand in common families "
                "but never in one sentence (across only); 24 show an alternation.",
                "Of the 35 TIED pairs, 34 join two classes of one group;",
                "Of the 30 TIED pairs with no feature of the one class a part of a feature of the other: 31 share at least 2 "
                "families — as many as the miner asks of a pattern —, 32 share fewer than that but at least one, 33 share none.",
                "16 class-word alternations of one pair of words shown by a TIED pair were never proposed there;",
                "Of these 16 alternations never proposed there, by the two features shown: in common families and never in one "
                "sentence 3 · in one sentence 4 · sharing no family 5.",
                "| s1 | 61 | 0.1000 | 0.2000 |", "| s2 | 62 | 0.3000 | 0.4000 |",
                "| 41 · 42 · 43 |", "| 44 · 45 · 46 |",
                "The reference model rebuilds the mining share with R² 0.23 and the held-out share with R² 0.35,",
                "\n| lexicalized | s0 | 18 | 11 | 6 | 1,234 | 0.1235 | 0.2346 | 0.3457 | 0.4568 | 1.57 | 9 |\n",
                "By what the paraphrase step said of the two words: admitted 71, rejected 72, candidate 73, note 74, split 75, "
                "never proposed 76.",
                "Of the 76 class-word alternations never proposed there that only a class shows: never in one sentence 37 · in one "
                "sentence 39.",
                "The paraphrase step has a unit for 163 (admitted 81, note 82) of the learned ones and for 169 (rejected 84, split "
                "85) of the class-only ones. The role-filler step has a unit for 88 of the learned ones (87 admitted) and for 90 "
                "of the class-only ones (89 admitted).",
                "; 91 relation alternations shown by a TIED pair have no unit of the paraphrase or the role-filler step.",
                "; 76 class-word alternations of one pair of words and 92 relation alternations that only a class shows have none."):
            self.assertIn(text, page)
        # the result sentence's parts, the split included, add up to its total
        said = re.search(r"of the (\d+) with one pair of words, by what the paraphrase step said of the two words: ([^.]*)\.", page)
        self.assertEqual(sum(int(n) for n in re.findall(r"\d+", said.group(2))), int(said.group(1)))


# --------------------------------------------------------------------------------------------- the command line

class CommandTests(unittest.TestCase):
    def test_a_refusal_is_one_line_and_exit_code_2(self):
        for argv, name in ((["--cosine", "1.5"], "cosine"), (["--floor", "mean"], "floor"), (["--views", "tree"], "views"),
                           (["--record-floor", "0.9"], "record_floor")):
            with contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(M.main(["autoencoder", "--run", "toy"] + argv), 2)
            lines_ = err.getvalue().strip().splitlines()
            self.assertEqual(len(lines_), 1)
            self.assertTrue(lines_[0].startswith(f"autoencoder: {name}:"), lines_[0])

    def test_a_python_without_the_numerical_modules(self):
        self.addCleanup(setattr, AE, "missing_modules", AE.missing_modules)
        AE.missing_modules = lambda torch=True: ["torch"] if torch else []
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(M.main(["autoencoder", "--run", "toy"]), 2)
        self.assertEqual(len(err.getvalue().strip().splitlines()), 1)
        self.assertIn("torch", err.getvalue())

    def patch_run(self, run):
        for name in ("run", "missing_modules", "resummarize"):
            self.addCleanup(setattr, AE, name, getattr(AE, name))
        AE.run, AE.missing_modules = run, lambda torch=True: []

    def test_every_flag_reaches_its_parameter(self):
        got = []

        def run(name, params=None, from_weights=False, **_):
            got.append((name, params, from_weights))
            raise AE.Refusal("stopped before any work")
        self.patch_run(run)
        argv = ["autoencoder", "--run", "toy2", "--views", "shape", "--hidden", "7", "--sparsity", "0.25", "--passes", "33", "--seeds",
                "4", "--cosine", "0.9000001", "--record-floor", "0.82", "--floor", "median", "--weight", "once", "--no-twins",
                "--threads", "3", "--workers", "2", "--keep", "5", "--from-weights"]
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(M.main(argv), 2)
            self.assertEqual(M.main(["autoencoder", "--run", "toy3"]), 2)
        self.assertEqual(err.getvalue().splitlines(), ["autoencoder: stopped before any work"] * 2)
        self.assertEqual(got[0], ("toy2", {"views": ["shape"], "hidden": 7, "sparsity": 0.25, "target": 0.1, "weight_decay": 1e-4,
                                           "rate": 0.01, "passes": 33, "seeds": 4, "cosine": 0.9, "record_floor": 0.82,
                                           "floor": "median", "weight": "once", "twins": False, "threads": 3, "workers": 2,
                                           "keep": 5}, True))
        self.assertEqual(got[1], ("toy3", AE.params_of(), False))             # no flag: the defaults, and the models are trained
        written = []
        AE.resummarize = written.append
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(M.main(["autoencoder", "--run", "toy4", "--summary-only"]), 0)
        self.assertEqual(written, ["toy4"])

    def test_an_error_of_the_program_is_not_printed_as_a_refusal(self):
        def run(*_, **__):
            raise ValueError("an error of the program")
        self.patch_run(run)
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError) as said:
                M.main(["autoencoder", "--run", "toy"])
        self.assertNotIsInstance(said.exception, AE.Refusal)
        self.assertEqual(err.getvalue(), "")

    def test_the_help_answers(self):
        out = subprocess.run([sys.executable, "-B", "-m", "fusenf.mine", "autoencoder", "--help"], cwd=REPO, capture_output=True,
                             text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        for flag in ("--views", "--hidden", "--sparsity", "--passes", "--seeds", "--cosine", "--record-floor", "--floor", "--weight",
                     "--no-twins", "--threads", "--workers", "--keep", "--summary-only", "--from-weights"):
            self.assertIn(flag, out.stdout)
        self.assertIn("each process loads torch, about half a gigabyte", " ".join(out.stdout.split()))
        self.assertIn("threads of one training (default 4); the weights can depend on it", " ".join(out.stdout.split()))


if __name__ == "__main__":
    unittest.main(verbosity=1)
