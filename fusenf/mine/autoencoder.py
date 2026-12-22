"""§5.5 THE AUTOENCODER BASELINE (the concept paper's §4.3.5, which the next-steps document keeps as a baseline beside the
other methods): features that the encoder weights of a shallow autoencoder tie together are a source of consolidation
CANDIDATES. A tie does not establish that two features can stand for each other; every group needs a symbolic reading
and the same admission tests as the other methods' candidates. This step builds no test of its own: it reads its groups
with §5.1's generalizer and looks the readings up in what the other steps of the run found.

    python -m fusenf.mine autoencoder --run NAME [--views lexicalized,shape] [--hidden 32] [--sparsity 0.5]
        [--passes 10000] [--seeds 5] [--cosine 0.85] [--record-floor 0.80] [--floor init|median|none]
        [--weight members|once] [--no-twins] [--threads 4] [--workers 4] [--keep 2] [--summary-only] [--from-weights]

    → fusenf/runs/NAME/autoencoder/classes.<view>.jsonl       (one record a class of features)
      fusenf/runs/NAME/autoencoder/ties.<view>.jsonl          (one record a pair of classes whose cosine in the reference
                                                               model reaches the record floor)
      fusenf/runs/NAME/autoencoder/groups.<view>.jsonl        (one candidate record a group, method "autoencoder", ids
                                                               autoencoder-L… and autoencoder-S…)
      fusenf/runs/NAME/autoencoder/alternations.<view>.jsonl  (one record a way two features differ in one place)
      fusenf/runs/NAME/autoencoder/weights/                   (every model's weights, read back by --from-weights)
      fusenf/runs/NAME/autoencoder.report.json, autoencoder.md   (the run's counts; the page)

FEATURES are the mutual-information step's units: every single lifted atom and every frequent pattern of §5.1. The
matrix has a row for each family of the mining share, and a cell says that the feature is PRESENT in the family (a
family counts once). Features that stand in exactly the same families have the same column, so they form one CLASS:
one column that stands for all of them — ``m[j]`` features, or one when the step counts a class ``once``.

THE MODEL is batch 1's shallow autoencoder: one hidden layer of sigmoid units, the decoder tied to the encoder, a
sparsity term, the whole matrix in every pass of Adam, a fixed seed. A class's column enters the hidden units m[j] times
and its error and its weight decay count m[j] times, so the class model is the model over every feature in which the
features with one column start with the same weights. The gradient of a class's weights is divided by m[j] because that
makes the class model EXACTLY the model over every feature: each feature of a class then takes the step it would take
on its own, and the features of a class stay equal. (The weighting is in the loss; Adam scales each coordinate's step by
the size of its own gradients, so the division by itself changes the steps only through Adam's epsilon.)

A TIE: two classes whose encoder weight vectors — their columns of W — point the same way (their cosine reaches the
threshold), both classes entering the model. A class ENTERS a model when the norm of its weights reaches the floor of that
model. With `init` the floor is batch 1's: the norm a column starts with on average. The page counts the classes by the
seeds they enter, and the pairs the floor leaves out. A tie says that the model rebuilds the two through the same
hidden units: two tied classes may share many of their families, only one or two, or none. It does not say that one can
stand for the other: opposites tie as synonyms do. Seed 0 is the reference; the other seeds say in how many trainings a
tie is found again — a label, never a filter. A GROUP is a set of classes in which every pair is tied, found by complete
linkage; one class of several features is a group by construction.

READINGS: a group whose features have one TOP — a feature of which every other one is a part — reads as that pattern; in
the lexicalized view a group whose tops have one shape and differ in class words reads as a FRAME with slots, by §5.1's
generalizer; anything else has no reading and stays a note. ALTERNATIONS are read pair by pair, inside a class and across
every recorded pair of classes: two features that differ in class words only, or in one relation name. One that a TIED
pair shows is LEARNED; one that only a class shows is there by construction (CLASS-ONLY), and the page keeps it apart. A
record shows an alternation at ONE PLACE — its tied pair, the first class that shows it and enters s0, or for one that is
not tied its pair or else its first class — with the smallest feature pair there.

LOOK-UPS, never a new test: a pattern reading takes the mutual-information step's residual probe of that pattern, a pair
of class words the paraphrase step's class unit, a relation alternation the paraphrase step's two-atom unit and the
role-filler step's unit of the two relations for the class of the alternating atom's first argument. What no step
proposed is listed as untested ("never proposed"); a source that was not run is "not run". The step writes no rule, loads
none and asks the engine nothing.

THE RECORDS, one JSON object a line, field by field:

classes.<view>.jsonl — a class of features, in class order.
    class, name       its number (more families first, then the tuple of family numbers); the member with the most
                      atoms, then the fewest variables, then the smallest string
    features, members how many features it holds; their texts by (size, text)
    families, datasets  its mining families; of them by dataset, non-zero only
    held_out          families: the name's held-out families; differ: the members whose held-out families are not the
                      name's
    sentence_sets     how many different sets of mining sentences its members have
    instances         the name, a pattern: its mining matches whose atoms one template instance emitted (one) and those
                      several did (several); null for a single atom
    derived_rule      the name, a pattern: its mining matches that hold a derived rule's atom; a single atom: the mining
                      sentences where it stands only as a derived rule's atom
    norm, enters      the norm of its weights in s0, and whether it reaches the floor there
    enters_seeds      in how many seed models it enters
    group             the id of its group, or null
    alternations      the ids of the alternations shown inside it, ascending

ties.<view>.jsonl — a pair of classes a < b whose cosine in s0 reaches the record floor, the largest cosine first.
    cosine, cosines   the cosine in s0 (6 decimals), and in every seed model
    enters, passes    whether each class enters s0; whether the pair is TIED (the run's cosine, both entering)
    stable_at         for each cosine of the grid, in how many seed models the pair reaches it with both classes entering
    relation          nested, overlapping or exclusive, by the two classes' families
    families          a, b: each class's mining families; both: those of both
    sentences         read off the two names: together (the families with a sentence holding both), across (the families
                      of both with no such sentence), one_instance (the together families with a sentence in which one
                      template instance emitted an atom of each)
    part_of           a feature of one class is a part of a feature of the other
    group             the group both classes are in, or null
    within            for each dataset with a model of its own: the two names' families there, the cosine of their two
                      classes there (1.0 when they are one class, null when a name has no family there), same, and
                      whether the pair passes there (null: absent)
    alternations      the ids of the alternations this pair shows, ascending

groups.<view>.jsonl — a group as a candidate record, in group order (more classes, then more features, then the first).
    id, method, key, provenance  as every candidate record has them (candidates.py): autoencoder-L… or -S…, "autoencoder",
                      the key dials with the view, the run with the parameters of the step and of the miner
    pattern           atoms and variables of its reading; reading: a pattern, a frame with its constants and slots, or
                      none, with its first 12 tops
    group             learned (two classes or more); classes; features; relations of its class pairs; cosine (min, mean
                      in s0); stable_seeds (the seed models in which every class enters and every pair passes); families
                      (union, common); datasets of the union
    support, matches  the union's families, common, datasets; the sentences of the first three tops' instances
    evidence          alternations: those shown inside its classes or by pairs of its classes
    tests, status     the mutual-information record of a pattern; the paraphrase step's unit of each pair of words of a
                      frame; the group's status

alternations.<view>.jsonl — two features that differ in class words (kind "class") or in one relation name ("relation").
    id, kind, level   autoencoder-alternation-L… or -S…, numbered by (kind, key); its kind; the view
    slots | heads, atoms  the key: the pairs of class words, oriented so that the smaller reading comes first; or the two
                      heads and the two canonical atoms, ordered by (head, atom)
    frame, x, y       the representative pair: the smallest (the fewest atoms, then the frame, then the texts) of the
                      feature pairs at its place; and its frame
    frames            how many different frames the feature pairs that show it have, at every place
    support, example  of the representative pair: the families of each (of x's class, of y's class), of both, together
                      and across; two sentences of an across family (or one sentence holding both), or null
    where             classes: the classes in which both features of a pair showing it are members; ties: the recorded
                      pairs of classes with one of the two features in each
    tied, learned     tied: shown inside a class that enters s0, or by a TIED pair; learned: shown by a TIED pair
    pair, cosine      the recorded pair that shows it — a TIED one first, then the larger cosine, then the smaller pair —
                      and its cosine in s0; null without a recorded pair
    stable            pair: that pair's stable_at at the run's cosine; class: the most seed models one class of where
                      enters; null without a pair or a class
    place             where the representative pair sits: {"pair": [a, b]} — for a learned one its pair; for one that
                      is not tied its pair, when a recorded pair shows it — or {"class": k} — for a class-only one the
                      first class of where that enters s0; for one that is not tied and no recorded pair shows, the first
                      class of where
    lookup, status    what the other steps say of it (a relation alternation's role-filler look-up reads the words of
                      every feature pair that shows it); a note for a relation alternation

numpy, torch and scipy are imported inside the functions that need them, so that the other steps and this module's pure
Python work without them.
"""
from __future__ import annotations

import collections
import hashlib
import itertools
import json
import math
import os
import re
import sys
import time

from . import RUNS, atoms as A, candidates as CD, freq_pattern as S, generalize as G, lift as L, mutual_information as MI, patterns as P

DEFAULT = {"views": ["lexicalized", "shape"],
           "hidden": 32,            # units of the hidden layer
           "sparsity": 0.5,         # the weight of the sparsity term (0: none)
           "target": 0.1,           # the mean activation the sparsity term asks for
           "weight_decay": 1e-4, "rate": 0.01,
           "passes": 10000,         # full-batch passes of one training
           "seeds": 5,              # seeds 0 … seeds − 1; seed 0 is the reference
           "cosine": 0.85,          # two classes are tied at this cosine
           "record_floor": 0.80,    # every pair at or above it is recorded
           "floor": "init",         # the norm a class needs to enter: "init" | "median" | "none"
           "weight": "members",     # a class counts for its "members" | "once"
           "twins": True,           # the sensitivity trainings
           "threads": 4, "workers": 4, "keep": 2}
GRID = {"hidden": (64, 128), "cosine": (0.80, 0.85, 0.90, 0.95), "floor": ("none", "median", "init")}
EPS = 1e-9
FLOORS = ("init", "median", "none")
WEIGHTS = ("members", "once")
METHOD = "autoencoder"
OUT, REPORT, PAGE = "autoencoder", "autoencoder.report.json", "autoencoder.md"
KINDS = ("classes", "ties", "groups", "alternations")
STATUSES = ("admitted", "rejected", "candidate", "note", "split")
NEVER, NOT_RUN = "never proposed", "not run"
OUTCOMES = STATUSES + (NEVER, NOT_RUN)
RANGES = ("1", "2", "3-4", "5-9", "10+")
RELATIONS = ("nested", "overlapping", "exclusive")
ENTERING = ("both", "one", "neither")
MEMBER = re.compile(r"^Member\((\$[a-z]+\d+),([^(),$\"§]+)\)$")    # a plain class atom, read off an atom's body
FIRST = re.compile(r"^[^(]*\((\$[a-z]+\d+)[,)]")                    # the first argument of an atom's body, a variable
MISSING = ("numpy", "torch", "scipy")
FINITE = ("sparsity", "target", "weight_decay", "rate", "cosine", "record_floor")

DECISIONS = [
    "A CELL says that a feature is present in a family: a family counts once. Alternative: how many of the family's sentences hold the feature, which lets a family of many sentences weigh more.",
    "FEATURES WITH THE SAME FAMILIES ARE ONE CLASS with one column that counts for all of them: this is the model over every feature in which features with the same families start with the same weights, trained on a few thousand columns instead of tens of thousands. Alternative: a column a feature, each with its own random start, as in batch 1. The twin `once` counts a class once, however many features it stands for.",
    "THE MODEL is batch 1's: one hidden layer, the decoder tied to the encoder, a sparsity term with a plain twin, the whole matrix in every pass. The number of passes is that script's default. The error may still fall after it and the ties keep moving: the page gives the error pass by pass, and the twin with twice the passes measures both.",
    "A TIE is a cosine between the weight vectors of two classes that reaches the threshold, both classes ENTERING the model: a norm that reaches the floor. The default floor is batch 1's: the norm a column starts with on average, so a class enters when the training has left its weights at least that large. The sensitivity section counts the classes by the seeds they enter, and the pairs the floor leaves out with how many of them every seed finds again. On the grid: no floor, the median norm, other cosines.",
    "A GROUP is a set of classes in which every pair is tied, found by complete linkage as in batch 1, so a class is in one group at most and the groups hold only part of the ties: the page counts the ties inside a group, and every recorded pair is in the tie records. Alternatives: linking through single ties, which chains classes that are not tied to each other into one large group (its size is in the sensitivity section); every largest set of classes tied to each other, which lets groups overlap.",
    "SEED 0 IS THE REFERENCE: its ties and groups are the ones recorded, and the other seeds say in how many trainings each is found again. Keeping only what every seed finds would be a filter; it is a label.",
    "A GROUP READS AS A PATTERN when one of its features holds all the others as parts, and AS A FRAME when its largest features have one shape and differ in class words: the frame is their generalization by the generalizer of §5.1 and the words that differ are its slots. Anything else has no reading and stays a note. Alternative for a group of several kinds of features: the part they share, not built, since the generalizer does not relate patterns of different shapes.",
    "ALTERNATIONS are also read pair by pair, inside a class and across every recorded pair of classes: a group of several kinds of features has no reading while two of its features may still differ in one word. What a tied pair shows is the model's; what only a class shows is there by construction — the two features have the same families — and is counted and listed apart. A row shows an alternation at one place — the tied pair with the largest cosine, or the class — with the two smallest features that show it there, and `where` counts the other places. Alternative: the two smallest features anywhere, which may sit in another pair of classes than the one the row names. A pair that differs in one relation name is a note with what the other steps say of it beside it: the generalizer does not anti-unify two relation names.",
    "THE TESTS ARE LOOKED UP, NOT RUN: a group that reads as a pattern takes the result of the mutual-information step's residual probe for that pattern, an alternation of two class words takes the paraphrase step's result for the two words, and what neither step proposed is listed as untested. The step writes no rule and asks the engine nothing. Alternative: contrast tests built for what only this step proposes.",
    "A tie's labels are read off the two classes' names, the largest feature of each.",
    "EACH DATASET GETS A MODEL OF ITS OWN, and a tie carries whether it holds there: a model of the datasets together can tie two features for no other reason than that both are typical of one dataset.",
    "The fit on the held-out share is measured against predicting each feature's rate on the mining share.",
]
LIMITS = [
    "A tie says that the model rebuilds two features through the same hidden units. Two tied classes may share many of their families, only one or two, or none: a tie also joins classes that never stand in one family, when the families of the one look like those of the other to the model, and a class in one or two families is tied on those few rows alone. It does not say that one can stand for the other: opposites tie as synonyms do.",
    "The ties depend on the seed and keep moving with more passes; the page gives both measures.",
    "The rows are families: two features that alternate between a family's sentences and stand in exactly the same families fall into one class, tied by construction and not by the model. The page counts and lists what only a class shows apart from what a tied pair shows.",
    "A class in one or two families gives the model little to learn from.",
    "A tie's labels are read off the two names; `one instance` reads a pattern's first embedding in a sentence, as the mutual-information step does.",
    "A relation alternation is found by masking one relation name: an alternation of a role that other atoms name in their scope is missed.",
    "A look-up finds what another step proposed on this run. A pair that was never proposed there is untested, not refuted.",
    "No rule is written, loaded or tested by this step.",
    "A run is identical when repeated on one machine with the same number of threads. Another number of threads, or another machine's arithmetic, may round a sum differently: that can move a tie that sits at the threshold and, over thousands of passes, lead a training to other weights, as another seed does.",
    "The structural encoder of the next-steps document is not built.",
]


# ------------------------------------------------------------------------------------------------ parameters

class Refusal(ValueError):
    """What the user can correct: a parameter, stored weights that are missing or do not match the run, a view without
    features. The command prints it in one line; any other error is the program's and is not caught."""


def params_of(**overrides) -> dict:
    """The step's parameters: the defaults with ``overrides`` (``None`` keeps a default). A view named twice is taken once,
    in its first place; the cosine and the record floor are rounded to 6 decimals, as the records write cosines, so that
    two values that the records cannot tell apart are one; a value the step cannot work with raises ``Refusal`` naming the
    parameter."""
    p = dict(DEFAULT)
    p.update({k: v for k, v in overrides.items() if v is not None})
    p["views"] = list(dict.fromkeys(p["views"]))
    if not p["views"]:
        raise Refusal("views: at least one view is needed")
    unknown = [v for v in p["views"] if v not in P.VIEWS]
    if unknown:
        raise Refusal(f"views: {unknown[0]!r} is no view; the views are {', '.join(P.VIEWS)}")
    for name in ("hidden", "passes", "seeds", "threads", "workers", "keep"):
        if p[name] < 1:
            raise Refusal(f"{name}: at least 1, not {p[name]}")
    for name in FINITE:
        if not math.isfinite(p[name]):
            raise Refusal(f"{name}: a finite number, not {p[name]}")
    p["cosine"], p["record_floor"] = round(p["cosine"], 6), round(p["record_floor"], 6)
    if p["sparsity"] < 0:
        raise Refusal(f"sparsity: at least 0, not {p['sparsity']}")
    if not 0 < p["target"] < 1:
        raise Refusal(f"target: strictly between 0 and 1, not {p['target']}")
    if p["weight_decay"] < 0:
        raise Refusal(f"weight_decay: at least 0, not {p['weight_decay']}")
    if p["rate"] <= 0:
        raise Refusal(f"rate: above 0, not {p['rate']}")
    if not 0 < p["cosine"] <= 1:
        raise Refusal(f"cosine: above 0 and at most 1, not {p['cosine']}")
    if not 0 < p["record_floor"] <= p["cosine"]:
        raise Refusal(f"record_floor: above 0 and at most the cosine {p['cosine']}, not {p['record_floor']}")
    if p["floor"] not in FLOORS:
        raise Refusal(f"floor: one of {', '.join(FLOORS)}, not {p['floor']!r}")
    if p["weight"] not in WEIGHTS:
        raise Refusal(f"weight: one of {', '.join(WEIGHTS)}, not {p['weight']!r}")
    p["twins"] = bool(p["twins"])
    return p


def cosine_grid(params: dict) -> list[float]:
    """The cosines of the sensitivity grid, the run's own added when it is not in it, ascending."""
    return sorted(set(GRID["cosine"]) | {params["cosine"]})


def hidden_twins(params: dict) -> list[int]:
    """The twins' hidden sizes: the grid's values other than the run's own."""
    return [h for h in GRID["hidden"] if h != params["hidden"]]


def tkey(t: float) -> str:
    """A cosine as the key of a record or a report dict."""
    return f"{t:g}"


def range_of(n: int) -> str:
    """The range of the report's ``by_families`` that a number of families falls in."""
    return "1" if n <= 1 else "2" if n == 2 else "3-4" if n <= 4 else "5-9" if n <= 9 else "10+"


def missing_modules(torch: bool = True) -> list[str]:
    """The numerical modules a run needs and this Python lacks (torch only when the run trains)."""
    import importlib.util
    return [m for m in MISSING if (torch or m != "torch") and importlib.util.find_spec(m) is None]


def _r6(x) -> float | None:
    return None if x is None else round(float(x), 6) + 0.0      # + 0.0: a value rounded to zero from below is written 0.0


def _ratio(a: int, b: int) -> float | None:
    return round(a / b, 4) if b else None


# ---------------------------------------------------------------------------------------------- the classes

class FeatureClass:
    """The features with one set of mining families: their ``number`` (1, 2, … in class order), the families, the
    members listed by ``(size, text)``, and the NAME — the member with the most atoms, then the fewest variables, then
    the smallest string."""
    __slots__ = ("number", "fams", "members", "name")

    def __init__(self, number: int, fams: tuple, members: list):
        self.number, self.fams = number, fams
        self.members = sorted(members, key=lambda u: (u.size, u.text))
        self.name = min(self.members, key=lambda u: (-u.size, len(P.variables(u.text)), u.text))


def classes_of(features, families=None) -> list[FeatureClass]:
    """The classes of a feature list: the features grouped by their families (``families(u)``, by default the mining
    families ``tuple(u.fams)``; a feature with none is left out), ordered by more families first, then the tuple of
    family numbers."""
    by: dict[tuple, list] = {}
    for u in features:
        f = tuple(u.fams) if families is None else tuple(families(u))
        if f:
            by.setdefault(f, []).append(u)
    order = sorted(by, key=lambda f: (-len(f), f))
    return [FeatureClass(k, f, by[f]) for k, f in enumerate(order, 1)]


def counts_of(classes: list[FeatureClass], weight: str) -> list[int]:
    """``m``: what each class counts for — its members, or 1."""
    return [len(c.members) if weight == "members" else 1 for c in classes]


def matrices(classes: list[FeatureClass], rows: list[int], held: list[int] | None, weight: str):
    """``X`` (a row a family of ``rows``, a column a class: 1 where the class stands), the HELD-OUT COUNTS ``S`` (a row a
    family of ``held``: how many members of the class stand there, or 1 where its name does when a class counts once;
    ``None`` without ``held``) and ``m``, all float32."""
    import numpy as np
    at = {f: r for r, f in enumerate(rows)}
    X = np.zeros((len(rows), len(classes)), dtype=np.float32)
    S = None if held is None else np.zeros((len(held), len(classes)), dtype=np.float32)
    hat = {f: r for r, f in enumerate(held or ())}
    for j, c in enumerate(classes):
        for f in c.fams:
            X[at[f], j] = 1.0
        if S is None:
            continue
        if weight == "members":
            for u in c.members:
                for h in u.hfams:
                    S[hat[h], j] += 1.0
        else:
            for h in c.name.hfams:
                S[hat[h], j] = 1.0
    return X, S, np.array(counts_of(classes, weight), dtype=np.float32)


# ------------------------------------------------------------------------------------------------- the model

def train(X, m, hidden, sparsity, target, weight_decay, rate, passes, seed, threads, marks=10):
    """Batch 1's tied autoencoder on the class matrix, a class standing for m[j] features with one column: the model
    over every feature in which features with the same column start with the same weights. The gradient of a class's
    weights is divided by m[j], so that the optimizer sees what one of its features would see."""
    import math
    import numpy as np
    import torch
    torch.set_num_threads(threads)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(seed)
    c = X.shape[1]
    x = torch.tensor(X, dtype=torch.float32)
    mm = torch.tensor(m, dtype=torch.float32)
    f = float(mm.sum())
    a = math.sqrt(6.0 / (f + hidden))
    W = torch.nn.Parameter(torch.empty(hidden, c).uniform_(-a, a))
    b = torch.nn.Parameter(torch.zeros(hidden))
    d = torch.nn.Parameter(x.mean(0).clone())
    opt = torch.optim.Adam([W, b, d], lr=rate)
    xm = x * mm
    every = max(1, passes // marks)
    curve = []
    for p in range(1, passes + 1):
        opt.zero_grad()
        h = torch.sigmoid(xm @ W.t() + b)
        xhat = h @ W + d
        recon = ((((xhat - x) ** 2) * mm).sum(1)).mean()
        loss = recon + weight_decay * ((W ** 2) * mm).sum()
        if sparsity > 0:
            rh = h.mean(0).clamp(1e-6, 1 - 1e-6)
            loss = loss + sparsity * (target * torch.log(target / rh) + (1 - target) * torch.log((1 - target) / (1 - rh))).sum()
        loss.backward()
        with torch.no_grad():
            W.grad /= mm
            d.grad /= mm
        opt.step()
        if p % every == 0 or p == passes:
            curve.append([p, round(float(recon.detach()), 4)])
    return (W.detach().numpy().astype(np.float32).copy(), b.detach().numpy().astype(np.float32).copy(),
            d.detach().numpy().astype(np.float32).copy(), curve)


def _train_task(name: str, X, m, kw: dict):
    """One training, in a worker process or in the step's own: the arrays back with the seconds it took."""
    t = time.perf_counter()
    W, b, d, curve = train(X, m, **kw)
    return name, W, b, d, curve, time.perf_counter() - t


def train_all(tasks: list, workers: int) -> dict:
    """The trainings ``(name, X, m, kw)`` of a view, in a pool of ``workers`` processes (spawned) or, with one worker, in
    this process; the results stored by model name, so that nothing depends on the order in which they finish."""
    out = {}
    if workers > 1:
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            futures = [pool.submit(_train_task, name, X, m, kw) for name, X, m, kw in tasks]
            for fu in futures:
                name, W, b, d, curve, sec = fu.result()
                out[name] = (W, b, d, curve, round(sec, 1))
    else:
        for name, X, m, kw in tasks:
            _, W, b, d, curve, sec = _train_task(name, X, m, kw)
            out[name] = (W, b, d, curve, round(sec, 1))
    return out


def fit_of(W, b, d, X, m, S, curve) -> dict:
    """The fit of a model on its matrix, in float64 from the float32 weights: the reconstruction error a row, R², the mean
    activation, the hidden units above 0.5 a row, the error curve; on the held-out counts ``S`` (``None``: no held-out
    share, or a dataset model) R² against predicting each feature's rate on the mining share."""
    import numpy as np
    n = X.shape[0]
    W64, b64, d64 = W.astype(np.float64), b.astype(np.float64), d.astype(np.float64)
    X64, m64 = X.astype(np.float64), np.asarray(m).astype(np.float64)
    mean = X64.mean(axis=0)
    H = 1.0 / (1.0 + np.exp(-((X64 * m64) @ W64.T + b64)))
    E = H @ W64 + d64
    sse = float((((E - X64) ** 2) * m64).sum()); sst = float((((X64 - mean) ** 2) * m64).sum())
    fit = {"recon": round(sse / n, 4), "r2": round(1 - sse / sst, 4) if sst else None, "mean_activation": round(float(H.mean()), 4),
           "active": round(float((H > 0.5).sum(axis=1).mean()), 2), "curve": curve}
    fit["r2_held"] = None
    if S is not None and S.shape[0]:
        S64 = S.astype(np.float64)
        Hh = 1.0 / (1.0 + np.exp(-(S64 @ W64.T + b64)))
        Eh = Hh @ W64 + d64
        sse_h = float((S64 * (Eh - 1.0) ** 2 + (m64 - S64) * Eh ** 2).sum())
        sst_h = float((S64 * (1.0 - mean) ** 2 + (m64 - S64) * mean ** 2).sum())
        fit["r2_held"] = round(1 - sse_h / sst_h, 4) if sst_h else None
    return fit


def cosines_of(W):
    """A class's norm (its column of W) and the cosines between the classes, C × C, in float64."""
    import numpy as np
    W64 = W.astype(np.float64)
    norm = np.sqrt((W64 * W64).sum(axis=0))                     # one norm a class
    Wn = W64 / np.where(norm > 0, norm, 1.0)
    C = Wn.T @ Wn                                               # cosines, C × C
    return norm, C


def floors_of(norm, F: float, hidden: int) -> dict[str, float]:
    """The floor of each kind: the norm a column starts with in expectation (``init``), the median norm, none."""
    import numpy as np
    init = math.sqrt(6.0 / (F + hidden)) * math.sqrt(hidden / 3.0)   # the norm a column starts with, in expectation
    return {"init": init, "median": float(np.median(norm)), "none": 0.0}


def enters_of(norm, floor: float):
    """The classes that ENTER a model: the norm of their weights reaches the floor of that model. With ``init`` the floor
    is batch 1's: the norm a column starts with on average."""
    return norm >= floor - EPS


def matrix_hash(X, m) -> str:
    """The SHA-256 of the matrix a model is trained on — its cells as bytes, then what each class counts for — so that
    stored weights are never read for another matrix of the same shape."""
    import numpy as np
    return hashlib.sha256(np.ascontiguousarray(X, dtype=np.uint8).tobytes() + np.ascontiguousarray(m, dtype=np.int64).tobytes()).hexdigest()


def passes(C, enters, i: int, j: int, t: float) -> bool:
    """A pair ``i < j`` passes at cosine ``t`` in a model: the cosine reaches it and both classes enter."""
    return bool(C[i, j] >= t - EPS and enters[i] and enters[j])


def stable_at(values: list, enters: list, I, J, grid: list[float]) -> dict:
    """For pairs ``(I[k], J[k])``: in how many seed models each passes at each cosine of the grid (``values[s]``: the
    pairs' cosines in seed model ``s``, ``enters[s]`` its entering classes)."""
    import numpy as np
    out = {}
    for t in grid:
        k = np.zeros(len(I), dtype=np.int64)
        for v, e in zip(values, enters):
            k += (v >= t - EPS) & e[I] & e[J]
        out[t] = k
    return out


def scan(C, low: float):
    """The pairs ``i < j`` whose cosine reaches ``low``, row by row: two index arrays."""
    import numpy as np
    return np.nonzero(np.triu(C >= low - EPS, k=1))


def tied_codes(C, enters, cosine: float):
    """The pairs of a model that pass at ``cosine``, each as ``i · C + j``, ascending."""
    import numpy as np
    n = C.shape[0]
    I, J = np.nonzero(np.triu(C >= cosine - EPS, k=1))
    keep = enters[I] & enters[J]
    return I[keep].astype(np.int64) * n + J[keep]


def kept_jaccard(codes, reference) -> tuple[int, float | None, float | None]:
    """A model's tied pairs against the reference's: how many, the share of the reference's it keeps, the Jaccard index."""
    import numpy as np
    both = len(np.intersect1d(codes, reference, assume_unique=True))
    either = len(codes) + len(reference) - both
    return len(codes), _ratio(both, len(reference)), _ratio(both, either)


def relation_of(both: int, na: int, nb: int) -> str:
    """Two classes by their family sets: no family in common, one set inside the other, or otherwise."""
    return "exclusive" if not both else "nested" if both == min(na, nb) else "overlapping"


def common(X, I, J, block: int = 512):
    """The families two classes share, for the pairs ``(I[k], J[k])`` with ``I`` ascending: ``Xᵀ X`` a block of rows at a
    time (0/1 cells, so the counts are exact in float32)."""
    import numpy as np
    out = np.zeros(len(I), dtype=np.int64)
    XT = np.ascontiguousarray(X.T)
    for r0 in range(0, X.shape[1], block):
        lo, hi = np.searchsorted(I, [r0, r0 + block])
        if lo == hi:
            continue
        K = XT[r0:r0 + block] @ X
        out[lo:hi] = np.rint(K[I[lo:hi] - r0, J[lo:hi]]).astype(np.int64)
    return out


def linkage_of(C, enters):
    """Complete linkage over the classes that enter, in class order, on 1 − cosine: the classes' indices and the tree
    (``None`` with fewer than two classes)."""
    import numpy as np
    idx = np.flatnonzero(enters)
    if len(idx) < 2:
        return idx, None
    from scipy.cluster.hierarchy import linkage
    from scipy.spatial.distance import squareform
    D = C[np.ix_(idx, idx)]
    np.subtract(1.0, D, out=D)                                  # 1 − C, computed in place to spare a matrix
    np.fill_diagonal(D, 0.0)
    T = D + D.T
    del D
    T /= 2.0
    np.clip(T, 0.0, None, out=T)
    return idx, linkage(squareform(T, checks=False), method="complete")


def clusters_at(idx, Z, cosine: float) -> list[list[int]]:
    """The clusters of a linkage cut at ``1 − cosine``: lists of class indices, each ascending; with no tree every
    class is its own."""
    if Z is None:
        return [[int(i)] for i in idx]
    from scipy.cluster.hierarchy import fcluster
    labels = fcluster(Z, t=1.0 - cosine + EPS, criterion="distance")
    out: dict[int, list] = {}
    for i, lab in zip(idx, labels):
        out.setdefault(int(lab), []).append(int(i))
    return list(out.values())


def groups_of(clusters: list[list[int]], members: list[int]) -> list[list[int]]:
    """The GROUPS among the clusters: two classes or more, or one class of several features; ordered by more classes,
    then more features, then the smallest class."""
    out = [sorted(c) for c in clusters if len(c) >= 2 or members[c[0]] >= 2]
    out.sort(key=lambda c: (-len(c), -sum(members[j] for j in c), c[0]))
    return out


def group_passes(C, enters, group: list[int], cosine: float) -> bool:
    """Whether every class of a group enters a model and every pair of them passes at ``cosine`` there."""
    import numpy as np
    if not all(enters[j] for j in group):
        return False
    if len(group) < 2:
        return True
    sub = C[np.ix_(group, group)]
    return bool((sub[np.triu_indices(len(group), 1)] >= cosine - EPS).all())


def pairs_not_tied(groups: list[list[int]], C, enters, cosine: float) -> int:
    """The pairs of classes inside groups that do not pass at ``cosine`` (complete linkage makes it 0)."""
    return sum(not passes(C, enters, i, j, cosine) for g in groups for i, j in itertools.combinations(g, 2))


def within_of(kx, ky, C, enters, cosine: float):
    """Two names in a dataset's model, pair by pair (``kx``, ``ky``: the dataset classes of the two names, −1 for a name
    with no family in the dataset): absent (a name has none), the same class there, the cosine of their two classes
    there (1 for one class), and whether it passes — the class enters, or the cosine reaches ``cosine`` and both enter."""
    import numpy as np
    absent = (kx < 0) | (ky < 0)
    same = (kx == ky) & ~absent
    a = np.where(absent, 0, np.minimum(kx, ky))
    b = np.where(absent, 0, np.maximum(kx, ky))
    cos = np.where(absent, 0.0, np.where(same, 1.0, C[a, b]))
    ok = np.where(same, enters[a], (cos >= cosine - EPS) & enters[a] & enters[b])
    return absent, same, cos, ok


def within_entry(nx: int, ny: int, absent: bool, same: bool, cos: float, ok: bool) -> dict:
    """A tie's ``within`` entry for one dataset."""
    if absent:
        return {"families": [int(nx), int(ny)], "cosine": None, "same": False, "passes": None}
    return {"families": [int(nx), int(ny)], "cosine": _r6(cos), "same": bool(same), "passes": bool(ok)}


def components(I, J) -> list[int]:
    """The sizes of the connected components of the graph whose edges are the pairs ``(I[k], J[k])``, largest first."""
    parent: dict[int, int] = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i, j in zip(I, J):
        a, b = find(int(i)), find(int(j))
        if a != b:
            parent[max(a, b)] = min(a, b)
    sizes = collections.Counter(find(x) for x in list(parent))
    return sorted(sizes.values(), reverse=True)


# ------------------------------------------------------------------------------------------- parts and tops

def parts(text: str, cache: dict | None = None) -> frozenset:
    """The canonical strings of the connected non-empty proper subsets of a feature's atoms; a single atom has none."""
    if cache is not None and text in cache:
        return cache[text]
    atoms = P.atoms_of(text)
    out = set()
    for r in range(1, len(atoms)):
        for sub in itertools.combinations(range(len(atoms)), r):
            chosen = [atoms[i] for i in sub]
            if MI.connected(chosen):
                out.add(P.canon(chosen)[0])
    got = frozenset(out)
    if cache is not None:
        cache[text] = got
    return got


def tops(features, cache: dict | None = None) -> list:
    """The features of a set that are a part of no other one, by more atoms, then more families, then the text."""
    texts = {u.text for u in features}
    inside = set()
    for u in features:
        if u.size > 1:
            inside |= parts(u.text, cache) & texts
    return sorted((u for u in features if u.text not in inside), key=lambda u: (-u.size, -u.n, u.text))


def part_of(xs, ys, cache: dict | None = None) -> bool:
    """Whether some feature of one list is a part of some feature of the other."""
    tx, ty = {u.text for u in xs}, {u.text for u in ys}
    return (any(u.size > 1 and parts(u.text, cache) & ty for u in xs)
            or any(v.size > 1 and parts(v.text, cache) & tx for v in ys))


# --------------------------------------------------------------------------------------- frames and alignments

def instance_of(V: MI.View, u: MI.Unit) -> tuple[int, list[int]]:
    """A feature's INSTANCE: a sentence and the graph atoms it stands on there — for a pattern its first sample match, for
    a single atom its first mining sentence."""
    if u.size > 1:
        item = sorted(u.sample, key=lambda x: (-x[0], x[1]))[0]
        return item[1], list(item[2]["atoms"])
    n = u.mining[0]
    i = V.sents[n].units.index(u.text)
    return n, [V.sents[n].src[i]]


def fragment_of(corpus: P.Corpus, n: int, src: list[int]):
    """The FRAGMENT of graph atoms ``src`` of sentence ``n``, read from its shape lift, and its SHAPE; ``None`` when the
    shape lift does not hold one of the atoms."""
    sh = corpus.sentences["shape"][n]
    try:
        local = [sh.local[g] for g in src]
    except KeyError:
        return None
    return G.fragment(sh, local), P.canon([sh.keys[i] for i in local])[0]


def plain_variables(pattern: str) -> int:
    """How many variables of a pattern are not class variables."""
    return sum(1 for v in P.variables(pattern) if v[1] != "c")


def align(fx: list, fy: list, want: int) -> dict | None:
    """Two fragments of one length aligned: of the orders of ``fy``'s atoms that match ``fx``'s skeletons one by one, those
    whose generalization keeps ``want`` variables that are not class variables (the two then differ in class words only);
    of them the one with the fewest slots, then the smallest generalization, then the smallest order. ``None`` when none
    is kept or it has no slot. The SLOTS: the distinct pairs of different class words at corresponding places."""
    if len(fx) != len(fy):
        return None
    k = len(fx)
    best = None
    for order in itertools.permutations(range(k)):
        if any(fx[i][0] != fy[order[i]][0] for i in range(k)):
            continue
        other = [fy[i] for i in order]
        g = G.lgg([fx, other])
        if g is None or plain_variables(g["pattern"]) != want:
            continue
        slots = sorted({(a[1], b[1]) for i in range(k) for a, b in zip(fx[i][1], other[i][1]) if a[0] == "c" and a[1] != b[1]})
        rank = (len(slots), g["pattern"], order)
        if best is None or rank < best[0]:
            best = (rank, order, g, slots)
    if best is None or not best[3]:
        return None
    return {"order": list(best[1]), "pattern": best[2]["pattern"], "slots": best[3]}


def frame_of(frags: list, want: int) -> dict | None:
    """The FRAME of several fragments of one shape (the tops' order): each aligned to the first, generalized together;
    it exists when every alignment does, the generalization keeps ``want`` variables that are not class variables and is
    connected. Its slots: the distinct tuples of class words at corresponding places that are not the same in every
    fragment."""
    first = frags[0]
    aligned = [first]
    for f in frags[1:]:
        al = align(first, f, want)
        if al is None:
            return None
        aligned.append([f[i] for i in al["order"]])
    g = G.lgg(aligned)
    if g is None or plain_variables(g["pattern"]) != want or not MI.connected(g["atoms"]):
        return None
    slots = set()
    for i, (_, leaves) in enumerate(first):
        for k, (prefix, _) in enumerate(leaves):
            if prefix == "c":
                words = tuple(f[i][1][k][1] for f in aligned)
                if len(set(words)) > 1:
                    slots.add(words)
    return {"pattern": g["pattern"], "constants": g["constants"], "slots": [list(s) for s in sorted(slots)]}


# --------------------------------------------------------------------------------------------- the alternations

def mask(atom: str) -> str:
    """An atom with its head masked: ``scope|Head(args)|rest`` → ``scope|_(args)|rest``."""
    pieces = atom.split("|")
    body = pieces[1]
    k = body.find("(")
    pieces[1] = "_" + (body[k:] if k >= 0 else "")
    return "|".join(pieces)


def masks_of(text: str, cache: dict | None = None) -> list[tuple[str, str, str, int]]:
    """For each atom of a feature: the FRAME (the feature with that atom's head masked, canonical), the head, the atom's own
    canonical form, its place."""
    if cache is not None and text in cache:
        return cache[text]
    atoms = P.atoms_of(text)
    out = [(P.canon(atoms[:i] + [mask(a)] + atoms[i + 1:])[0], P.head_of(a), L.canonical(a), i) for i, a in enumerate(atoms)]
    if cache is not None:
        cache[text] = out
    return out


def relation_alternations(x, y, cache: dict | None = None) -> list[dict]:
    """The RELATION ALTERNATIONS of two features of one size: masking the head of one atom of each gives the same frame
    and the two heads differ. Each is oriented — its two canonical atoms by (head, atom), the features swapped to match —
    and carries the place of the first feature's alternating atom."""
    if x.size != y.size:
        return []
    out: dict[tuple, dict] = {}
    for fx, hx, ax, ix in masks_of(x.text, cache):
        for fy, hy, ay, iy in masks_of(y.text, cache):
            if fx != fy or hx == hy:
                continue
            if (hy, ay) < (hx, ax):
                one = {"kind": "relation", "key": (ay, ax), "frame": fx, "x": y, "y": x, "at": iy}
            else:
                one = {"kind": "relation", "key": (ax, ay), "frame": fx, "x": x, "y": y, "at": ix}
            out.setdefault((one["key"], fx, one["x"].text, one["at"]), one)
    return list(out.values())


def orient(slots: list) -> tuple[tuple, bool]:
    """A class-word alternation's KEY: its sorted slots, or the slots read the other way when that is smaller (then
    ``True``: the two features are to be swapped)."""
    one = tuple(sorted(tuple(s) for s in slots))
    other = tuple(sorted((b, a) for a, b in slots))
    return (other, True) if other < one else (one, False)


def words_of(x, at: int) -> set[str]:
    """The class words of a feature's plain class atoms ``Member($v,w)`` whose ``$v`` is the FIRST ARGUMENT of its atom
    ``at`` — the anchor of a relation, the class a role-filler unit is about; the atom's scope and its other arguments are
    not read, and an atom whose first argument is not a variable gives no word."""
    atoms = P.atoms_of(x.text)
    first = FIRST.match(atoms[at].split("|")[1])
    if first is None:
        return set()
    out = set()
    for a in atoms:
        m = MEMBER.match(a.split("|")[1])
        if m and m.group(1) == first.group(1):
            out.add(m.group(2))
    return out


# --------------------------------------------------------------------------------------------- the look-ups

def read_packs(path: str) -> dict | None:
    """The mutual-information step's pattern records of a view, by pattern: id, status and the two readings' statuses;
    ``None`` when the file is not there."""
    if not os.path.exists(path):
        return None
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            t = r.get("tests") or {}
            out.setdefault(P.SEP.join(r["pattern"]["atoms"]), {"id": r["id"], "status": r["status"],
                                                               "plain": (t.get("residual") or {}).get("status"),
                                                               "free": (t.get("residual_free") or {}).get("status")})
    return out


def read_paraphrase(path: str) -> tuple[dict, dict] | None:
    """The paraphrase step's CLASS units by their two words, and its RELATION units — two atoms, one of each side, of one
    frame and two heads — by the masked atom and the two heads; the first unit of a key is kept. ``None`` when the file
    is not there."""
    if not os.path.exists(path):
        return None
    classes, relations = {}, {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            pat = r.get("pattern") or {}
            unit = {"id": r["id"], "status": r["status"]}
            atoms = pat.get("atoms") or []
            if pat.get("kind") == "class" and atoms and " ↔ " in atoms[0]:
                a, b = atoms[0].split(" ↔ ", 1)
                classes.setdefault(frozenset((a, b)), unit)
            elif pat.get("kind") == "substitution" and len(atoms) == 2:
                left = [a[2:] for a in atoms if a.startswith("L:")]
                right = [a[2:] for a in atoms if a.startswith("R:")]
                if len(left) == 1 and len(right) == 1:
                    ml, mr = mask(left[0]), mask(right[0])
                    hl, hr = P.head_of(left[0]), P.head_of(right[0])
                    if ml == mr and hl != hr:
                        relations.setdefault((L.canonical(ml), frozenset((hl, hr))), unit)
    return classes, relations


def read_role_filler(path: str) -> dict | None:
    """The role-filler step's units within one class with one pair of relations, by the class and the pair; the first unit
    of a key is kept. ``None`` when the file is not there."""
    if not os.path.exists(path):
        return None
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            pat = r.get("pattern") or {}
            pairs = pat.get("map") or []
            if "a" in pat and pat.get("a") == pat.get("b") and len(pairs) == 1:
                out.setdefault((pat["a"], frozenset(pairs[0])), {"id": r["id"], "status": r["status"]})
    return out


def sources_of(name: str, views: list[str]) -> dict:
    """The look-up sources a run has: ``{"mutual_information": {view: records | None}, "paraphrase": …, "role_filler": …}``."""
    base = os.path.join(RUNS, name)
    return {"mutual_information": {v: read_packs(os.path.join(base, MI.OUT, f"packs.{v}.jsonl")) for v in views},
            "paraphrase": read_paraphrase(os.path.join(base, "paraphrase", "candidates.jsonl")),
            "role_filler": read_role_filler(os.path.join(base, "role_filler", "candidates.jsonl"))}


def group_tests(reading: dict, packs: dict | None, paraphrase: tuple | None) -> tuple[dict, str]:
    """A group's tests by look-up and its status. No reading: a note. A pattern: the mutual-information record of it
    (none: untested, a candidate). A frame: every unordered pair of different words of its slots once, with the paraphrase
    step's class unit of the two (none: untested); the group takes the units' common status when every pair has a unit
    and all agree, else it is a candidate."""
    if reading["kind"] is None:
        return {}, "note"
    if reading["kind"] == "pattern":
        rec = packs.get(reading["pattern"]) if packs else None
        if rec is None:
            return {"residual": {"status": "untested"}}, "candidate"
        return {"residual": {"source": rec["id"], "status": rec["status"], "free": rec["free"], "plain": rec["plain"]}}, rec["status"]
    pairs, seen = [], set()
    for slot in reading["slots"]:
        for i, j in itertools.combinations(range(len(slot)), 2):
            wi, wj = slot[i], slot[j]
            key = frozenset((wi, wj))
            if wi == wj or key in seen:
                continue
            seen.add(key)
            unit = paraphrase[0].get(key) if paraphrase else None
            pairs.append({"words": [wi, wj], "source": unit["id"] if unit else None, "status": unit["status"] if unit else "untested"})
    found = {p["status"] for p in pairs}
    status = pairs[0]["status"] if pairs and all(p["source"] for p in pairs) and len(found) == 1 else "candidate"
    return {"contrast": {"pairs": pairs}}, status


def alternation_lookup(kind: str, key: tuple, words: set, view: str, paraphrase: tuple | None, role_filler: dict | None) -> tuple[dict, str]:
    """An alternation's look-ups and its status. Two class words: the paraphrase step's unit of the two (its status; none:
    a candidate, untested); several slots: a unit a slot, a candidate. A relation: the paraphrase step's relation unit
    and, in the lexicalized view, the role-filler units of the classes ``words`` with the two heads; a note. A source that
    was not run is the string "not run"."""
    if kind == "class":
        if paraphrase is None:
            return {"paraphrase": NOT_RUN}, "candidate"
        entries = [_unit(paraphrase[0].get(frozenset(s))) for s in key]
        if len(entries) == 1:
            return {"paraphrase": entries[0]}, entries[0]["status"] if entries[0] else "candidate"
        return {"paraphrase": entries}, "candidate"
    heads = frozenset(P.head_of(a) for a in key)
    out: dict = {"paraphrase": NOT_RUN if paraphrase is None else _unit(paraphrase[1].get((L.canonical(mask(key[0])), heads)))}
    if role_filler is None:
        out["role_filler"] = NOT_RUN
    else:
        found = {}
        for w in sorted(words) if view == "lexicalized" else ():
            u = role_filler.get((w, heads))
            if u and u["id"] not in found:
                found[u["id"]] = {"id": u["id"], "status": u["status"], "class": w}
        out["role_filler"] = [found[i] for i in sorted(found)]
    return out, "note"


def _unit(u: dict | None) -> dict | None:
    return None if u is None else {"id": u["id"], "status": u["status"]}


def outcome(entry) -> str:
    """A look-up entry as the report counts it: the unit's status; "never proposed" when the source was read and has no
    such unit (``None``); "not run" when the source was not run."""
    if isinstance(entry, dict):
        return entry["status"]
    return NOT_RUN if entry == NOT_RUN else NEVER


def _has_unit(rec: dict) -> bool:
    """Whether a relation alternation has a unit of the paraphrase step or of the role-filler step (a source not run has
    none)."""
    lk = rec["lookup"]
    return isinstance(lk["paraphrase"], dict) or (isinstance(lk["role_filler"], list) and bool(lk["role_filler"]))


# --------------------------------------------------------------------------------------------- one view's step

class Gathered:
    """One alternation's key with every feature pair that shows it: where, the smallest feature pair at each place
    (``reps``: ``("class", k)`` or ``("pair", (a, b))`` → its rank, x, y and frame), the frames, the classes that show it
    and enter s0 (``entering``); the best recorded pair that shows it (``pair``: its rank, its two class numbers, its s0
    cosine, its seeds) and the most seeds one of its classes enters (``class_stable``)."""
    __slots__ = ("kind", "key", "reps", "frames", "classes", "entering", "ties", "tied", "learned", "pair", "class_stable",
                 "words")

    def __init__(self, kind: str, key: tuple):
        self.kind, self.key = kind, key
        self.reps: dict = {}
        self.pair = self.class_stable = None
        self.frames, self.classes, self.entering, self.ties, self.words = set(), set(), set(), set(), set()
        self.tied = self.learned = False

    def place(self) -> tuple:
        """THE PLACE of the alternation, where its record's representative pair is taken: a learned one's pair (a TIED
        pair); a class-only one's first class that enters s0; one that is not tied: its pair when a recorded pair shows
        it, else its first class."""
        if self.learned or (not self.tied and self.pair is not None):
            return "pair", self.pair[1]
        return "class", min(self.entering if self.tied else self.classes)


class Step:
    """The step on one view: the features after the miner's pass, their classes and matrices; once the models are trained,
    everything the records and the report read off them."""

    def __init__(self, name: str, corpus: P.Corpus, view: str, params: dict, pparams: dict):
        t = time.perf_counter()
        self.name, self.corpus, self.view, self.params, self.pparams = name, corpus, view, params, pparams
        self.tag = view[0].upper()
        self.key = {**corpus.key, "shape": view}
        self.provenance = {**params, "patterns": pparams}
        self.V = V = MI.View(corpus, view, pparams)
        col = MI.Collector(V, pparams, params["keep"])
        self.miner = P.mine(V.sents, pparams, col)
        self.miner.pop("unit_families", None)
        for u in col.stats.values():
            V.finish(u)
        self.singles = [u for u in V.single.values() if u.n]
        self.patterns = list(col.stats.values())
        self.features = self.singles + self.patterns
        self.classes = classes_of(self.features)
        if not self.classes:
            raise Refusal(f"{view}: no feature stands in a family of the mining share")
        self.grid = cosine_grid(params)
        self.cache: dict[str, dict] = {"parts": {}, "masks": {}}
        self._frags: dict = {}
        self._sents: dict = {}
        self._occ: dict = {}
        self._data: dict = {}
        self.no_fragment: set = set()
        self.seconds = {"collect": time.perf_counter() - t}

    # ----------------------------------------------------------------------------------- what a feature reads
    def sentences(self, u) -> set:
        s = self._sents.get(u.text)
        if s is None:
            s = self._sents[u.text] = set(u.mining)
        return s

    def occurrences(self, u) -> dict:
        o = self._occ.get(u.text)
        if o is None:
            o = self._occ[u.text] = dict(self.V.occurrences(u, True))
        return o

    def fragment(self, u):
        """A feature's fragment and shape (``None``: no fragment, counted)."""
        if u.text in self._frags:
            return self._frags[u.text]
        n, src = instance_of(self.V, u)
        got = fragment_of(self.corpus, n, src)
        if got is None:
            self.no_fragment.add(u.text)
        self._frags[u.text] = got
        return got

    def reading(self, features: list) -> dict:
        """A group's READING (one top: that pattern; in the lexicalized view, tops of one shape that differ in class words: a
        frame; else none), with its first 12 tops."""
        ts = tops(features, self.cache["parts"])
        about = {"tops": [u.text for u in ts[:12]], "tops_count": len(ts)}
        if len(ts) == 1:
            return {"kind": "pattern", "pattern": ts[0].text, **about}
        if self.view == "lexicalized" and len(ts) > 1:
            frs = [self.fragment(u) for u in ts]
            if all(frs) and len({shape for _, shape in frs}) == 1:
                fr = frame_of([f for f, _ in frs], plain_variables(ts[0].text))
                if fr:
                    return {"kind": "frame", **fr, **about}
        return {"kind": None, **about}

    def class_alternation(self, x, y) -> dict | None:
        """The CLASS-WORD ALTERNATION of two features of one shape, oriented by its key; ``None`` when there is none."""
        fx, fy = self.fragment(x), self.fragment(y)
        if not fx or not fy or fx[1] != fy[1] or x.text == y.text:
            return None
        al = align(fx[0], fy[0], plain_variables(x.text))
        if al is None:
            return None
        key, swap = orient(al["slots"])
        return {"kind": "class", "key": key, "frame": al["pattern"], "x": y if swap else x, "y": x if swap else y}

    def support(self, x, y) -> tuple[dict, dict | None]:
        """Two features' families — each, both, together in a sentence, across (both, never in one sentence) — and an
        example: two sentences of the across family with the smallest hash, else the first sentence of the together family
        with the smallest hash that holds both."""
        V = self.V
        both = set(x.fams) & set(y.fams)
        sx, sy = self.sentences(x), self.sentences(y)
        together = {V.fam[s] for s in sx & sy}
        across = both - together
        sup = {"x": x.n, "y": y.n, "both": len(both), "together": len(together), "across": len(across)}
        example = None
        pool = across or together
        if pool:
            f = min(pool, key=lambda k: (S._rank(V.family_names[1][k]), k))
            if across:
                a = next(s for s in V.members[f] if s in sx)
                b = next(s for s in V.members[f] if s in sy)
            else:
                a = b = next(s for s in V.members[f] if s in sx and s in sy)
            example = {"family": V.family_names[1][f], "dataset": V.sents[a].dataset,
                       "x": {"id": V.sents[a].id, "text": V.sents[a].text}, "y": {"id": V.sents[b].id, "text": V.sents[b].text}}
        return sup, example

    def sentence_labels(self, x, y, both: int) -> dict:
        """A tie's sentence labels, read off the two names: the families where a sentence holds both, the families of both
        where none does, and the together families with a sentence in which one template instance emitted an atom of
        each."""
        common_s = self.sentences(x) & self.sentences(y)
        together, one = set(), set()
        if common_s:
            ox, oy = self.occurrences(x), self.occurrences(y)
            for s in common_s:
                f = self.V.fam[s]
                together.add(f)
                if f not in one and ox[s] & oy[s]:
                    one.add(f)
        return {"together": len(together), "across": both - len(together), "one_instance": len(one)}

    # ------------------------------------------------------------------------------------------- the models
    def data(self, source: str, weight: str):
        """A model's matrix: the view's (``source`` "view") with a weight, or a dataset's: ``(X, S, m, classes, rows)``."""
        hit = self._data.get((source, weight))
        if hit is not None:
            return hit
        V = self.V
        if source == "view":
            X, S_, m = matrices(self.classes, list(range(V.N)), list(range(V.N_held)), weight)
            got = (X, S_, m, self.classes, V.N)
        else:
            d = V.datasets.index(source)
            rows = [f for f in range(V.N) if V.fam_ds[1][f] == d]
            inside = set(rows)
            cls = classes_of(self.features, lambda u: [f for f in u.fams if f in inside])
            X, _, m = matrices(cls, rows, None, weight)
            got = (X, None, m, cls, len(rows))
        self._data[(source, weight)] = got
        return got

    def models(self) -> list[tuple[str, dict]]:
        """The models of the view, in report order: the seeds, the twins, a model a dataset of the mining share."""
        p = self.params
        base = {"hidden": p["hidden"], "sparsity": p["sparsity"], "target": p["target"], "weight_decay": p["weight_decay"],
                "rate": p["rate"], "passes": p["passes"], "seed": 0, "weight": p["weight"], "source": "view"}
        out = [(f"s{s}", {**base, "seed": s}) for s in range(p["seeds"])]
        if p["twins"]:
            if p["sparsity"] > 0:
                out.append(("plain", {**base, "sparsity": 0.0}))
            other = "once" if p["weight"] == "members" else "members"
            out.append((other, {**base, "weight": other}))
            out += [(f"h{h}", {**base, "hidden": h}) for h in hidden_twins(p)]
            out.append(("x2", {**base, "passes": 2 * p["passes"]}))
            mining = [d for d, n in zip(self.V.datasets, self.V.N_d) if n]
            if len(mining) >= 2:
                out += [(f"d-{d}", {**base, "source": d}) for d in mining]
        return out

    def stored_params(self, spec: dict, matrix: bool = True) -> dict:
        """A model's parameters as its weights are stored with them: the training's — the threads included, since the
        weights can depend on them —, the matrix's shape and, with ``matrix``, the hash of the matrix itself (the report
        gives the others only)."""
        X, _, m, _, _ = self.data(spec["source"], spec["weight"])
        out = {k: spec[k] for k in ("hidden", "sparsity", "target", "weight_decay", "rate", "passes", "seed", "weight")} | {
            "threads": self.params["threads"], "rows": int(X.shape[0]), "classes": int(X.shape[1])}
        if matrix:
            out["matrix"] = matrix_hash(X, m)
        return out

    def train(self, from_weights: bool, write: bool) -> dict:
        """Every model of the view: trained, or loaded from the stored weights; ``{name: (W, b, d, curve, seconds)}``."""
        specs = self.models()
        folder = os.path.join(RUNS, self.name, OUT, "weights")
        if from_weights:
            return {name: load_model(folder, self.name, self.view, name, self.stored_params(spec)) for name, spec in specs}
        tasks = []
        for name, spec in specs:
            X, _, m, _, _ = self.data(spec["source"], spec["weight"])
            kw = {k: spec[k] for k in ("hidden", "sparsity", "target", "weight_decay", "rate", "passes", "seed")}
            tasks.append((name, X, m, {**kw, "threads": self.params["threads"]}))
        got = train_all(tasks, self.params["workers"])
        if write:
            for name, spec in specs:
                save_model(folder, self.view, name, self.stored_params(spec), *got[name])
        return got

    # --------------------------------------------------------------------------------------- after the training
    def after(self, trained: dict, sources: dict, sink) -> dict:
        """Everything read off the trained models: the ties, the groups, the alternations, the records (handed to
        ``sink``) and the view's report."""
        import numpy as np
        p, V, cl = self.params, self.V, self.classes
        n_cls = len(cl)
        specs = dict(self.models())
        seeds = [f"s{s}" for s in range(p["seeds"])]
        cos, grid = p["cosine"], self.grid
        low = min(p["record_floor"], grid[0])
        members = [len(c.members) for c in cl]
        models: dict[str, dict] = {}

        def describe(name, norm, floor, enters, fit):
            models[name] = {"params": self.stored_params(specs[name], matrix=False), "fit": fit, "floor": _r6(floor),
                            "entering": int(enters.sum()), "norm": {"min": _r6(norm.min()), "median": _r6(np.median(norm)),
                                                                     "max": _r6(norm.max())}, "seconds": trained[name][4]}

        def model_of(name):
            spec = specs[name]
            W, b, d, curve = trained[name][:4]
            X, S_, m, _, _ = self.data(spec["source"], spec["weight"])
            norm, C = cosines_of(W)
            fl = floors_of(norm, float(m.astype(np.float64).sum()), spec["hidden"])
            enters = enters_of(norm, fl[p["floor"]])
            describe(name, norm, fl[p["floor"]], enters, fit_of(W, b, d, X, m, S_, curve))
            return norm, C, fl, enters

        # the reference model: the pairs, the groups
        norm0, C0, fl0, enters0 = model_of("s0")
        I, J = scan(C0, low)
        v0 = C0[I, J]
        by_floor = {}
        for kind in GRID["floor"]:
            e = enters_of(norm0, fl0[kind])
            both_in = e[I] & e[J]
            by_floor[kind] = {tkey(t): int(((v0 >= t - EPS) & both_in).sum()) for t in grid}
        idx, Z = linkage_of(C0, enters0)
        learned_at = {tkey(t): sum(1 for c in clusters_at(idx, Z, t) if len(c) >= 2) for t in grid}
        groups = groups_of(clusters_at(idx, Z, cos), members)
        not_tied = pairs_not_tied(groups, C0, enters0, cos)
        g_cos = []
        for g in groups:
            vals = [float(C0[i, j]) for i, j in itertools.combinations(g, 2)]
            g_cos.append({"min": _r6(min(vals)), "mean": _r6(sum(vals) / len(vals))} if vals else None)
        stable_groups = [int(group_passes(C0, enters0, g, cos)) for g in groups]
        tied0 = tied_codes(C0, enters0, cos)
        del C0, Z

        # the other seeds: their cosines on the scanned pairs, their ties, the groups again
        values, entering, seed_rows = [v0], [enters0], {}
        enters_seeds = enters0.astype(np.int64)
        for name in seeds[1:]:
            _, C, _, enters = model_of(name)
            values.append(C[I, J])
            entering.append(enters)
            enters_seeds += enters
            k, kept, jac = kept_jaccard(tied_codes(C, enters, cos), tied0)
            seed_rows[name] = {"tied": k, "kept": kept, "jaccard": jac}
            for gi, g in enumerate(groups):
                stable_groups[gi] += group_passes(C, enters, g, cos)
            del C
        stable = stable_at(values, entering, I, J, grid)
        tied = (v0 >= cos - EPS) & enters0[I] & enters0[J]
        recorded = v0 >= p["record_floor"] - EPS

        # the pairs at the run's cosine in s0 by how many of their classes enter s0; of them, those at that cosine in every
        # seed model, entering not asked
        at_cos = v0 >= cos - EPS
        every = np.logical_and.reduce([v >= cos - EPS for v in values])
        n_enter = enters0[I].astype(np.int64) + enters0[J].astype(np.int64)
        by_entering = {}
        for label, n in zip(ENTERING, (2, 1, 0)):
            sel = at_cos & (n_enter == n)
            by_entering[label] = {"pairs": int(sel.sum()), "every_seed": int((sel & every).sum())}

        # the twins
        twins = {}
        for name, spec in specs.items():
            if name in seeds or spec["source"] != "view":
                continue
            _, C, _, enters = model_of(name)
            codes = tied_codes(C, enters, cos)
            ix, Zt = linkage_of(C, enters)
            n_groups = sum(1 for c in clusters_at(ix, Zt, cos) if len(c) >= 2)
            k, kept, jac = kept_jaccard(codes, tied0)
            twins[name] = {"entering": int(enters.sum()), "tied": k, "groups": n_groups, "kept": kept, "jaccard": jac}
            del C, Zt

        # the families two classes share; the relations
        X = self.data("view", p["weight"])[0]
        both = common(X, I, J)
        na = np.array([len(c.fams) for c in cl], dtype=np.int64)
        small = np.minimum(na[I], na[J])
        relation = np.where(both == 0, 2, np.where(both == small, 0, 1))      # an index into RELATIONS

        # the dataset models, on the recorded pairs
        rec_ix = np.flatnonzero(recorded)
        RI, RJ = I[rec_ix], J[rec_ix]
        tied_rec = tied[rec_ix]
        datasets, within = {}, {}
        for name, spec in specs.items():
            if spec["source"] == "view":
                continue
            dname = spec["source"]
            _, C, _, enters = model_of(name)
            _, _, _, dcl, rows = self.data(dname, p["weight"])
            where = {u.text: k for k, c in enumerate(dcl) for u in c.members}
            di = V.datasets.index(dname)
            kx = np.array([where.get(cl[i].name.text, -1) for i in RI], dtype=np.int64)
            ky = np.array([where.get(cl[j].name.text, -1) for j in RJ], dtype=np.int64)
            nx = np.array([cl[i].name.nd[di] for i in RI], dtype=np.int64)
            ny = np.array([cl[j].name.nd[di] for j in RJ], dtype=np.int64)
            absent, same, c_d, ok = within_of(kx, ky, C, enters, cos)
            within[dname] = (nx, ny, absent, same, c_d, ok)
            datasets[dname] = {"rows": rows, "features": sum(len(c.members) for c in dcl), "classes": len(dcl),
                               "entering": int(enters.sum()), "holds": int((tied_rec & ~absent & ok).sum()),
                               "fails": int((tied_rec & ~absent & ~ok).sum()), "absent": int((tied_rec & absent).sum())}
            del C

        # the alternations: inside a class, and across every recorded pair
        facts = {"enters": enters0, "enters_seeds": enters_seeds, "tied": tied_rec, "cosine": v0[rec_ix],
                 "stable": stable[cos][rec_ix]}
        alt_records, by_class, by_pair = self.alternation_set(RI, RJ, facts, sources)

        # the groups
        group_of = {}
        for number, g in enumerate(groups, 1):
            for j in g:
                group_of[j] = f"{METHOD}-{self.tag}{number:06d}"
        group_records = [self.group_record(number, g, g_cos[number - 1], stable_groups[number - 1], by_class, by_pair, sources)
                         for number, g in enumerate(groups, 1)]

        # the records, as the files hold them
        counts = {"labels": collections.Counter(), "in_groups": 0, "no_part_of": dict.fromkeys(("pairs", "shared", "fewer", "exclusive"), 0)}
        for j, c in enumerate(cl):
            sink.write("classes", self.class_record(c, j, norm0, enters0, enters_seeds, group_of, by_class))
        order_rec = np.lexsort((RJ, RI, -v0[rec_ix]))
        stamps = [tkey(t) for t in grid]
        for k in order_rec:
            i, j = int(RI[k]), int(RJ[k])
            x, y = cl[i].name, cl[j].name
            q = int(rec_ix[k])
            fam = {"a": len(cl[i].fams), "b": len(cl[j].fams), "both": int(both[q])}
            sent = self.sentence_labels(x, y, fam["both"])
            po = part_of(cl[i].members, cl[j].members, self.cache["parts"])
            gid = group_of.get(i) if group_of.get(i) is not None and group_of.get(i) == group_of.get(j) else None
            ids = sorted(by_pair.get((cl[i].number, cl[j].number), ()))
            wd = {dname: within_entry(nx[k], ny[k], absent[k], same[k], c_d[k], ok[k])
                  for dname, (nx, ny, absent, same, c_d, ok) in within.items()}
            is_tied = bool(tied[q])
            rec = {"a": cl[i].number, "b": cl[j].number, "cosine": _r6(v0[q]), "cosines": [_r6(v[q]) for v in values],
                   "enters": [bool(enters0[i]), bool(enters0[j])], "passes": is_tied,
                   "stable_at": {s: int(stable[t][q]) for s, t in zip(stamps, grid)}, "relation": RELATIONS[int(relation[q])],
                   "families": fam, "sentences": sent, "part_of": po, "group": gid, "within": wd, "alternations": ids}
            sink.write("ties", rec)
            if is_tied:
                lab = counts["labels"]
                lab["part_of"] += po
                lab["one_instance"] += sent["one_instance"] > 0
                lab["across_only"] += sent["together"] == 0 and fam["both"] > 0
                lab["with_alternation"] += bool(ids)
                counts["in_groups"] += gid is not None
                if not po:                         # by the families both classes stand in, against the miner's threshold
                    npo = counts["no_part_of"]
                    npo["pairs"] += 1
                    npo["exclusive" if fam["both"] == 0 else "shared" if fam["both"] >= self.pparams["min_families"] else "fewer"] += 1
        for rec in group_records:
            sink.write("groups", rec)
        for rec in alt_records:
            sink.write("alternations", rec)

        # the report of the view
        tied_n = int(tied.sum())
        by_cosine = {}
        for t in grid:
            ok_t = (v0 >= t - EPS) & enters0[I] & enters0[J]
            rel = relation[ok_t]
            by_cosine[tkey(t)] = {"pairs": int(ok_t.sum()), **{r: int((rel == n).sum()) for n, r in enumerate(RELATIONS)},
                                  "in_every_seed": int((ok_t & (stable[t] == p["seeds"])).sum())}
        st_tied = stable[cos][tied]
        shared = collections.Counter("0" if n == 0 else range_of(n) for n in both[tied].tolist())   # the families both stand in
        comp = components(I[tied], J[tied])
        fams_n = [len(c.fams) for c in cl]
        lab = counts["labels"]
        report = {
            "N": V.N, "N_held": V.N_held, "miner": self.miner,
            "features": {"single": len(self.singles), "patterns": len(self.patterns), "total": len(self.features)},
            "classes": {"total": n_cls, "several_members": sum(1 for c in cl if len(c.members) >= 2),
                        "largest": max(members), "held_out_differ": sum(1 for c in cl if any(u.hfams != c.name.hfams for u in c.members)),
                        "by_families": {r: sum(1 for n in fams_n if range_of(n) == r) for r in RANGES},
                        "entering_by_families": {r: sum(1 for j, n in enumerate(fams_n) if range_of(n) == r and enters0[j]) for r in RANGES},
                        "entering_by_seeds": {str(k): int((enters_seeds == k).sum()) for k in range(p["seeds"] + 1)}},
            "models": models,
            "ties": {"recorded": int(recorded.sum()), "tied": tied_n, "in_groups": counts["in_groups"], "group_pairs_not_tied": not_tied,
                     "by_cosine": by_cosine, "by_floor": by_floor, "by_entering": by_entering,
                     "by_seeds": {str(s): int((st_tied == s).sum()) for s in range(1, p["seeds"] + 1)},
                     "by_shared": {k: shared[k] for k in ("0",) + RANGES},
                     "labels": {k: int(lab[k]) for k in ("part_of", "one_instance", "across_only", "with_alternation")},
                     "no_part_of": counts["no_part_of"],
                     "seeds": seed_rows},
            "groups": self.group_counts(group_records, learned_at, comp, sources["paraphrase"] is not None),
            "alternations": self.alternation_counts(alt_records),
            "twins": twins,
            "datasets": datasets,
        }
        return report

    def alternations(self, RI, RJ) -> tuple[dict, dict]:
        """The alternations of the view: inside each class of several features (each pair of members once) and across each
        recorded pair of classes (every member of the one with every member of the other)."""
        lex = self.view == "lexicalized"
        cache = self.cache["masks"]

        def index(c):
            rel: dict[tuple, list] = collections.defaultdict(list)
            shapes: dict[str, list] = collections.defaultdict(list)
            for pos_, u in enumerate(c.members):
                for frame, _, _, _ in masks_of(u.text, cache):
                    rel[(u.size, frame)].append(pos_)
                if lex:
                    fr = self.fragment(u)
                    if fr:
                        shapes[fr[1]].append(pos_)
            return rel, shapes
        indexes: dict[int, tuple] = {}

        def index_of(j):
            got = indexes.get(j)
            if got is None:
                got = indexes[j] = index(self.classes[j])
            return got

        def pair(x, y) -> list:
            out = relation_alternations(x, y, cache)
            if lex:
                one = self.class_alternation(x, y)
                if one:
                    out.append(one)
            return out
        inside: dict[int, list] = {}
        for j, c in enumerate(self.classes):
            if len(c.members) < 2:
                continue
            rel, shapes = index_of(j)
            todo = set()
            for bucket in list(rel.values()) + list(shapes.values()):
                todo.update(itertools.combinations(sorted(set(bucket)), 2))
            found = []
            for a, b in sorted(todo):
                found += pair(c.members[a], c.members[b])
            if found:
                inside[j] = found
        across: dict[int, list] = {}
        for k, (i, j) in enumerate(zip(RI, RJ)):
            ri, si = index_of(int(i))
            rj, sj = index_of(int(j))
            todo = set()
            for key in ri.keys() & rj.keys():
                todo.update(itertools.product(sorted(set(ri[key])), sorted(set(rj[key]))))
            for key in si.keys() & sj.keys():
                todo.update(itertools.product(si[key], sj[key]))
            found = []
            ca, cb = self.classes[int(i)], self.classes[int(j)]
            for a, b in sorted(todo):
                found += pair(ca.members[a], cb.members[b])
            if found:
                across[k] = found
        return inside, across

    def alternation_set(self, RI, RJ, facts: dict, sources: dict) -> tuple[list[dict], dict, dict]:
        """The alternation records of the view, numbered by (kind, key), with the ids each class and each recorded pair of
        classes shows. ``RI``, ``RJ``: the recorded pairs (class indices); ``facts``: a class's entering s0 (``enters``)
        and its seed count (``enters_seeds``), a recorded pair's TIED flag, s0 cosine and ``stable_at`` at the run's
        cosine (``tied``, ``cosine``, ``stable``)."""
        cl = self.classes
        found_in, found_across = self.alternations(RI, RJ)
        gathered: dict[tuple, Gathered] = {}

        def gather(one, where_class=None, where_pair=None):
            g = gathered.get((one["kind"], one["key"]))
            if g is None:
                g = gathered[(one["kind"], one["key"])] = Gathered(one["kind"], one["key"])
            x, y = one["x"], one["y"]
            g.frames.add(one["frame"])
            if one["kind"] == "relation" and self.view == "lexicalized":
                g.words |= words_of(x, one["at"])
            if where_class is not None:
                number = cl[where_class].number
                place = ("class", number)
                g.classes.add(number)
                if facts["enters"][where_class]:
                    g.tied = True
                    g.entering.add(number)
                seen = int(facts["enters_seeds"][where_class])
                g.class_stable = seen if g.class_stable is None else max(g.class_stable, seen)
            else:
                k = where_pair
                ab = (cl[int(RI[k])].number, cl[int(RJ[k])].number)
                place = ("pair", ab)
                is_tied = bool(facts["tied"][k])
                g.ties.add(ab)
                g.tied |= is_tied
                g.learned |= is_tied
                c = float(facts["cosine"][k])
                order = (not is_tied, -c, ab)                # a tied pair first, then the larger cosine, then the smaller pair
                if g.pair is None or order < g.pair[0]:
                    g.pair = (order, ab, c, int(facts["stable"][k]))
            rank = (x.size, one["frame"], x.text, y.text)      # the smallest feature pair at each place
            best = g.reps.get(place)
            if best is None or rank < best[0]:
                g.reps[place] = (rank, x, y, one["frame"])
        for j, found in found_in.items():
            for one in found:
                gather(one, where_class=j)
        for k, found in found_across.items():
            for one in found:
                gather(one, where_pair=k)
        by_class: dict[int, set] = collections.defaultdict(set)
        by_pair: dict[tuple, set] = collections.defaultdict(set)
        records = []
        for k, g in enumerate(sorted(gathered.values(), key=lambda g: (g.kind, g.key)), 1):
            aid = f"{METHOD}-alternation-{self.tag}{k:06d}"
            for c in g.classes:
                by_class[c].add(aid)
            for t in g.ties:
                by_pair[t].add(aid)
            records.append(self.alternation_record(aid, g, sources))
        return records, by_class, by_pair

    def alternation_record(self, aid: str, g: Gathered, sources: dict) -> dict:
        """An alternation's record: its key, the representative pair AT ITS PLACE with that pair's frame, support and
        example, where it is shown, the best recorded pair, the look-ups."""
        kind, at = place = g.place()
        _, x, y, frame = g.reps[place]
        sup, example = self.support(x, y)
        rec = {"id": aid, "kind": g.kind, "level": self.view}
        if g.kind == "class":
            rec["slots"] = [list(s) for s in g.key]
        else:
            rec["heads"] = [P.head_of(a) for a in g.key]
            rec["atoms"] = list(g.key)
        lookup, status = alternation_lookup(g.kind, g.key, g.words, self.view, sources["paraphrase"], sources["role_filler"])
        pair = g.pair
        rec.update({"frame": frame, "x": x.text, "y": y.text, "frames": len(g.frames), "support": sup, "example": example,
                    "where": {"classes": sorted(g.classes), "ties": [list(t) for t in sorted(g.ties)]},
                    "tied": g.tied, "learned": g.learned, "pair": list(pair[1]) if pair else None,
                    "cosine": _r6(pair[2]) if pair else None,
                    "stable": {"pair": pair[3] if pair else None, "class": g.class_stable},
                    "place": {"pair": list(at)} if kind == "pair" else {"class": at},
                    "lookup": lookup, "status": status})
        return rec

    def group_record(self, number: int, g: list[int], cosine: dict | None, stable_seeds: int, by_class: dict, by_pair: dict,
                     sources: dict) -> dict:
        V, cl = self.V, self.classes
        feats = [u for j in g for u in cl[j].members]
        fams = [set(cl[j].fams) for j in g]
        union, inter = set().union(*fams), set.intersection(*fams)
        rel = collections.Counter()
        for a, b in itertools.combinations(range(len(g)), 2):
            rel[relation_of(len(fams[a] & fams[b]), len(fams[a]), len(fams[b]))] += 1
        ds = collections.Counter(V.datasets[V.fam_ds[1][f]] for f in union)
        datasets = {d: ds[d] for d in V.datasets if ds.get(d)}
        reading = self.reading(feats)
        packs = sources["mutual_information"].get(self.view)
        tests, status = group_tests(reading, packs, sources["paraphrase"])
        atoms = P.atoms_of(reading["pattern"]) if reading["kind"] else []
        c = CD.new(METHOD, number, atoms, self.view, self.key, self.name, self.provenance, tag=self.tag)
        variables = {v: P.TYPES.get(v[1], "Any") for v in P.variables(reading["pattern"])} if reading["kind"] else {}
        matches = []
        for u in tops(feats, self.cache["parts"])[:3]:
            n, src = instance_of(V, u)
            s = V.sents[n]
            matches.append({"feature": u.text, "id": s.id, "family": s.family, "dataset": s.dataset, "role": s.role,
                            "atoms": src, "text": s.text})
        ids = set()
        for j in g:
            ids |= by_class.get(cl[j].number, set())
        for a, b in itertools.combinations(g, 2):
            ids |= by_pair.get((cl[a].number, cl[b].number), set())
        fields = {"learned": len(g) >= 2, "classes": [cl[j].number for j in g], "features": len(feats),
                  "relations": {r: rel.get(r, 0) for r in RELATIONS}, "cosine": cosine, "stable_seeds": stable_seeds,
                  "families": {"union": len(union), "common": len(inter)}, "datasets": datasets}
        return {"id": c["id"], "method": c["method"],
                "pattern": {"atoms": atoms, "level": self.view, "variables": variables, "reading": reading},
                "key": c["key"], "group": fields,
                "support": {"families": len(union), "common": len(inter), "datasets": datasets},
                "matches": matches, "evidence": {"alternations": sorted(ids)}, "tests": tests,
                "provenance": c["provenance"], "status": status}

    def class_record(self, c: FeatureClass, j: int, norm, enters, enters_seeds, group_of: dict, by_class: dict) -> dict:
        V, x = self.V, c.name
        if x.size > 1:
            total = sum(x.partitions.values())
            one = sum(k for t, k in x.partitions.items() if max(t) == 0)
            instances, derived = {"one": one, "several": total - one}, x.derived
        else:
            instances = None
            derived = sum(1 for s in x.mining if V.free_mask[s].get(x.text, 0) == 0)
        return {"class": c.number, "name": x.text, "features": len(c.members), "members": [u.text for u in c.members],
                "families": len(c.fams), "datasets": {d: n for d, n in zip(V.datasets, x.nd) if n},
                "held_out": {"families": x.h, "differ": sum(1 for u in c.members if u.hfams != x.hfams)},
                "sentence_sets": len({u.mining.tobytes() for u in c.members}),
                "instances": instances, "derived_rule": derived,
                "norm": _r6(norm[j]), "enters": bool(enters[j]), "enters_seeds": int(enters_seeds[j]), "group": group_of.get(j),
                "alternations": sorted(by_class.get(c.number, ()))}

    def group_counts(self, recs: list[dict], learned_at: dict, comp: list[int], paraphrase: bool) -> dict:
        """The groups' counts. ``frames_without_unit``: the groups read as a frame with no unit of the paraphrase step for
        any of their pairs of words; null when that step was not run (``paraphrase`` false)."""
        p = self.params
        kinds = ("learned", "by_construction")
        sizes = collections.Counter(len(r["group"]["classes"]) for r in recs)
        readings = {k: {"pattern": 0, "frame": 0, "none": 0} for k in kinds}
        status = {k: collections.Counter() for k in kinds}
        every = {k: 0 for k in kinds}
        bare = {k: 0 for k in kinds}
        for r in recs:
            k = kinds[0] if r["group"]["learned"] else kinds[1]
            readings[k][r["pattern"]["reading"]["kind"] or "none"] += 1
            status[k][r["status"]] += 1
            every[k] += r["group"]["stable_seeds"] == p["seeds"]
            if r["pattern"]["reading"]["kind"] == "frame":
                bare[k] += not any(q["source"] for q in r["tests"]["contrast"]["pairs"])
        learned = sum(1 for r in recs if r["group"]["learned"])
        return {"total": len(recs), "learned": learned, "by_construction": len(recs) - learned,
                "classes_covered": sum(len(r["group"]["classes"]) for r in recs),
                "sizes": {str(s): sizes[s] for s in sorted(sizes)},
                "by_cosine": learned_at, "in_every_seed": every, "readings": readings,
                "status": {k: {s: status[k][s] for s in sorted(status[k])} for k in kinds},
                "no_fragment": len(self.no_fragment),
                "single_ties": {"groups": len(comp), "classes": sum(comp), "largest": comp[0] if comp else 0},
                "frames_without_unit": bare if paraphrase else None}

    def alternation_counts(self, recs: list[dict]) -> dict:
        """The alternations' counts. LEARNED: shown by a TIED pair; CLASS-ONLY: tied, and shown as tied only inside a class
        (its class: the class of its place, the first class that shows it and enters s0). What the paraphrase step never
        proposed, by how the two features of the representative pair stand: sharing no family, together in a sentence of
        some family, or in common families and never in one sentence."""
        families = {c.number: len(c.fams) for c in self.classes}

        def by(entries) -> dict:
            got = collections.Counter(outcome(e) for e in entries)
            return {k: got[k] for k in OUTCOMES if got.get(k)}

        def role_filler(rs) -> dict:
            units = [r["lookup"]["role_filler"] for r in rs]
            units = [u for u in units if isinstance(u, list) and u]
            return {"with a unit": len(units), "admitted": sum(1 for u in units if any(x["status"] == "admitted" for x in u))}

        def stands(rs) -> dict:
            got = dict.fromkeys(("across_only", "together", "no_family"), 0)
            for r in rs:
                if outcome(r["lookup"]["paraphrase"]) == NEVER:
                    s = r["support"]
                    got["no_family" if s["both"] == 0 else "together" if s["together"] > 0 else "across_only"] += 1
            return got
        cls = [r for r in recs if r["kind"] == "class"]
        rel = [r for r in recs if r["kind"] == "relation"]
        one_slot = [r for r in cls if len(r["slots"]) == 1]
        split = {}
        for kind, rs in (("class", one_slot), ("relation", rel)):
            split[kind] = {"learned": [r for r in rs if r["learned"]], "class_only": [r for r in rs if r["tied"] and not r["learned"]]}
        only = split["class"]["class_only"]
        return {"class": {"total": len(cls), "one_slot": len(one_slot), "tied": sum(r["tied"] for r in cls),
                          "learned": sum(r["learned"] for r in cls),
                          "lookup": {k: by(r["lookup"]["paraphrase"] for r in rs) for k, rs in split["class"].items()},
                          "class_only_families": {g: sum(1 for r in only if range_of(families[r["place"]["class"]]) == g)
                                                  for g in RANGES},
                          "never_proposed": {k: stands(rs) for k, rs in split["class"].items()}},
                "relation": {"total": len(rel), "tied": sum(r["tied"] for r in rel), "learned": sum(r["learned"] for r in rel),
                             "paraphrase": {k: by(r["lookup"]["paraphrase"] for r in rs) for k, rs in split["relation"].items()},
                             "role_filler": {k: role_filler(rs) for k, rs in split["relation"].items()},
                             "without_unit": {k: sum(1 for r in rs if not _has_unit(r)) for k, rs in split["relation"].items()}}}


# ------------------------------------------------------------------------------------------- the stored weights

def save_model(folder: str, view: str, name: str, stored: dict, W, b, d, curve, seconds):
    import numpy as np
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, f"{view}.{name}")
    for suffix, arr in ((".W.npy", W), (".b.npy", b), (".d.npy", d)):
        np.save(base + suffix, np.asarray(arr, dtype=np.float32))
    with open(base + ".json", "w", encoding="utf-8") as fh:
        json.dump({"params": stored, "curve": curve, "seconds": seconds}, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


def load_model(folder: str, run_name: str, view: str, name: str, want: dict):
    """A model's stored weights, refused (``Refusal``: which model, which value) when a file is missing, a stored
    parameter differs from what the run would train, the stored matrix hash is missing or not the run's matrix, or a
    stored array has another shape than the run needs."""
    import numpy as np
    base = os.path.join(folder, f"{view}.{name}")
    shown = "/".join(("fusenf", "runs", run_name, OUT, "weights", f"{view}.{name}"))
    said = f"from-weights: model {view}.{name}:"
    for suffix in (".json", ".W.npy", ".b.npy", ".d.npy"):
        if not os.path.exists(base + suffix):
            raise Refusal(f"{said} {shown}{suffix} is missing")
    with open(base + ".json", encoding="utf-8") as fh:
        meta = json.load(fh)
    stored = meta.get("params") or {}
    for k, v in want.items():
        if k != "matrix" and (k not in stored or stored[k] != v):
            raise Refusal(f"{said} {k} is {stored.get(k)!r} in the stored weights, the run would train {v!r}")
    if "matrix" not in stored:
        raise Refusal(f"{said} the stored weights do not say which matrix they were trained on")
    if stored["matrix"] != want["matrix"]:
        raise Refusal(f"{said} the stored weights were trained on another matrix")
    W, b, d = (np.load(base + s) for s in (".W.npy", ".b.npy", ".d.npy"))
    for suffix, array, shape in ((".W.npy", W, (want["hidden"], want["classes"])), (".b.npy", b, (want["hidden"],)),
                                 (".d.npy", d, (want["classes"],))):
        if array.shape != shape:
            raise Refusal(f"{said} {shown}{suffix} has the shape {tuple(array.shape)}, the run needs {shape}")
    return W, b, d, meta.get("curve") or [], meta.get("seconds")


# ------------------------------------------------------------------------------------------------ run, page

class _Lines:
    """The records of a file, read again at every pass."""

    def __init__(self, path: str):
        self.path = path

    def __iter__(self):
        with open(self.path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield json.loads(line)


class _Sink:
    """Where a view's records go: their files (``write``), or lists of what the files would hold."""

    def __init__(self, folder: str | None, view: str):
        self.lists = {k: [] for k in KINDS}
        self.handles = {}
        if folder:
            os.makedirs(folder, exist_ok=True)
            self.handles = {k: open(os.path.join(folder, f"{k}.{view}.jsonl"), "w", encoding="utf-8") for k in KINDS}

    def write(self, kind: str, rec: dict):
        line = json.dumps(rec, ensure_ascii=False)
        if self.handles:
            self.handles[kind].write(line + "\n")
        else:
            self.lists[kind].append(json.loads(line))

    def close(self):
        for fh in self.handles.values():
            fh.close()


def _out(name: str) -> str:
    return os.path.join(RUNS, name, OUT)


def stored_records(name: str, views: list[str]) -> dict:
    return {v: {k: _Lines(os.path.join(_out(name), f"{k}.{v}.jsonl")) for k in KINDS} for v in views}


def run(name: str, params: dict | None = None, key: dict | None = None, graphs: list[dict] | None = None,
        write: bool = True, log=print, from_weights: bool = False) -> dict:
    """The step on run ``name``, one view at a time. With ``write`` the records, the weights, the report and the page are
    written; without it nothing is, and each view of the result also holds its record lists under ``records`` (``classes``,
    ``ties``, ``groups``, ``alternations``, as the files would hold them) and its models' arrays under ``arrays``."""
    params = params_of(**(params or {}))
    out_dir = os.path.join(RUNS, name)
    t0 = time.time()
    pparams = MI.pattern_params(name)
    if key is None:
        key = MI.run_key(name)
    if graphs is None:
        graphs = A.read_graphs(os.path.join(out_dir, "graphs.jsonl"))
    corpus = P.Corpus(graphs, key, pparams["exclude_heads"])
    shares: dict[str, set] = collections.defaultdict(set)
    for g in corpus.graphs:
        shares[g.get("role") or "?"].add(g.get("family") or g["id"])
    held, mining = MI.family_datasets(corpus.sentences[P.VIEWS[0]], pparams["support_role"])
    datasets = {d: {"mining": sum(1 for x in mining.values() if x == d), "held_out": sum(1 for x in held.values() if x == d)}
                for d in sorted(set(mining.values()) | set(held.values()))}
    sources = sources_of(name, params["views"])
    result = {"params": params, "patterns": pparams, "key": corpus.key,
              "corpus": {"sentences": len(corpus.graphs), "families": {r: len(f) for r, f in sorted(shares.items())},
                         "datasets": datasets},
              "lookups": {"mutual_information": {v: sources["mutual_information"][v] is not None for v in params["views"]},
                          "paraphrase": sources["paraphrase"] is not None, "role_filler": sources["role_filler"] is not None},
              "seconds": {}, "views": {}}
    kept: dict[str, dict] = {}
    for view in params["views"]:
        t = time.time()
        step = Step(name, corpus, view, params, pparams)
        log(f"  {view}: {len(step.features):,} features in {len(step.classes):,} classes ({step.seconds['collect']:.1f} s)")
        t1 = time.perf_counter()
        trained = step.train(from_weights, write)
        step.seconds["train"] = time.perf_counter() - t1
        log(f"  {view}: {len(trained)} models {'loaded' if from_weights else 'trained'} in {step.seconds['train']:.1f} s")
        t2 = time.perf_counter()
        sink = _Sink(_out(name) if write else None, view)
        try:
            res = step.after(trained, sources, sink)
        finally:
            sink.close()
        step.seconds["after"] = time.perf_counter() - t2
        result["views"][view] = res
        sec = {k: round(step.seconds[k], 1) for k in ("collect", "train", "after")}
        sec["total"] = round(time.time() - t, 1)
        result["seconds"][view] = sec
        if not write:             # beside the view's counts, which have the same names: the lists go under "records"
            kept[view] = {"records": sink.lists, "arrays": {n: {"W": W, "b": b, "d": d} for n, (W, b, d, _, _) in trained.items()}}
        g, ti = res["groups"], res["ties"]
        log(f"  {view}: {ti['recorded']:,} pairs recorded, {ti['tied']:,} tied; {g['learned']:,} learned groups and "
            f"{g['by_construction']:,} by construction; {res['alternations']['class']['total']:,} class-word and "
            f"{res['alternations']['relation']['total']:,} relation alternations — {sec}")
        sources["mutual_information"][view] = None                # the view's look-up records are not needed again
        del step, trained
    result["seconds"]["total"] = round(time.time() - t0, 1)
    if write:
        with open(os.path.join(out_dir, REPORT), "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1, ensure_ascii=False)
        page = summary(name, json.loads(json.dumps(result)), stored_records(name, params["views"]))
        with open(os.path.join(out_dir, PAGE), "w", encoding="utf-8") as fh:
            fh.write(page)
    else:
        page = summary(name, json.loads(json.dumps(result)), {v: kept[v]["records"] for v in kept})
    result["page"] = page
    for view, k in kept.items():
        result["views"][view].update(k)
    return result


def resummarize(name: str) -> str:
    """The page written again from the run's files (the report and the record files), without training: for a change
    in how the page reads."""
    out_dir = os.path.join(RUNS, name)
    with open(os.path.join(out_dir, REPORT), encoding="utf-8") as fh:
        result = json.load(fh)
    text = summary(name, result, stored_records(name, list(result["views"])))
    with open(os.path.join(out_dir, PAGE), "w", encoding="utf-8") as fh:
        fh.write(text)
    return text


def main(args) -> int:
    if args.summary_only:
        resummarize(args.run)
        print(f"→ fusenf/runs/{args.run}/{PAGE} written again from the run's files")
        return 0
    views = [v for v in (args.views or "").split(",") if v] or None
    try:
        params = params_of(views=views, hidden=args.hidden, sparsity=args.sparsity, passes=args.passes, seeds=args.seeds,
                           cosine=args.cosine, record_floor=args.record_floor, floor=args.floor, weight=args.weight,
                           twins=False if args.no_twins else None, threads=args.threads, workers=args.workers, keep=args.keep)
    except Refusal as e:
        print(f"autoencoder: {e}", file=sys.stderr)
        return 2
    lacking = missing_modules(torch=not args.from_weights)
    if lacking:
        print(f"autoencoder: this Python lacks {', '.join(lacking)}; the step needs numpy and scipy, and torch to train",
              file=sys.stderr)
        return 2
    print(f"autoencoder baseline of run `{args.run}` — parameters {json.dumps(params)}")
    try:
        res = run(args.run, params, from_weights=args.from_weights)
    except Refusal as e:
        print(f"autoencoder: {e}", file=sys.stderr)
        return 2
    for view, v in res["views"].items():
        s0, g = v["models"]["s0"]["fit"], v["groups"]
        print(f"- {view}: {v['features']['total']:,} features in {v['classes']['total']:,} classes; s0: R² {_v(s0['r2'])} on the "
              f"mining share, {_v(s0['r2_held'])} held out, {v['models']['s0']['entering']:,} classes entering; "
              f"{v['ties']['recorded']:,} pairs recorded, {v['ties']['tied']:,} tied; {g['learned']:,} learned groups "
              f"({g['readings']['learned']['pattern']:,} read as a pattern, {g['readings']['learned']['frame']:,} as a frame); "
              f"{v['alternations']['class']['total']:,} class-word and {v['alternations']['relation']['total']:,} relation alternations")
    print(f"→ fusenf/runs/{args.run}/{OUT}/, {REPORT}, {PAGE} in {res['seconds']['total']} s")
    return 0


# --------------------------------------------------------------------------------------------------- the page

def _v(x, d: int = 2) -> str:
    """A value that may not have been computed: "—" then."""
    return "—" if x is None else f"{x:.{d}f}"


def _feature(text: str) -> str:
    """A feature in backticks, as the mutual-information page shows a unit."""
    return f"`{S.pretty(P.atoms_of(text))}`"


def _cell(text: str | None, n: int = 80) -> str:
    return MI._cell(text, n)


def _n(k: int, noun: str, plural: str | None = None) -> str:
    """A count with its noun, singular for 1: ``_n(1, "class", "classes")`` is "1 class"."""
    return f"{k:,} {noun if k == 1 else plural or noun + 's'}"


def _verb(k: int, one: str, many: str) -> str:
    """The verb that agrees with a count."""
    return one if k == 1 else many


def _more(items: list) -> str:
    """" (+k)" when a list has k more items than its first."""
    return f" (+{len(items) - 1})" if len(items) > 1 else ""


def _not_run(step: str) -> str:
    """What the page says instead of the counts of a source that was not run."""
    return f"{step} was not run on this run: nothing was looked up there"


def _where(rec: dict) -> str:
    """A LEARNED alternation's ``where`` cell: its pair with that pair's cosine, how many more recorded pairs show it, and
    a class that shows it too."""
    w = rec["where"]
    a, b = rec["pair"]
    out = f"pair {a} · {b}, cosine {_v(rec['cosine'], 3)}{_more(w['ties'])}"
    if w["classes"]:
        out += f"; class {w['classes'][0]}{_more(w['classes'])}"
    return out


def _the_class(rec: dict, families: dict) -> str:
    """A CLASS-ONLY alternation's ``the class`` cell: the class of its place, that class's families and how many more
    classes show it."""
    k = rec["place"]["class"]
    return f"class {k}, {_n(families[k], 'family', 'families')}{_more(rec['where']['classes'])}"


def _pair_cell(q: dict, para: bool) -> str:
    """A pair of words of a frame in the look-up cell: the paraphrase step's unit with its status, "never proposed" when
    that step has none, "not run" when it was not run."""
    if not para:
        return NOT_RUN
    return f"{q['status']} ({q['source']})" if q["source"] else NEVER


def _support(s: dict) -> str:
    return f"{s['x']:,} · {s['y']:,} · {s['both']:,}"


def _unit_cell(entry) -> str:
    if isinstance(entry, str):
        return entry
    return "—" if entry is None else f"{entry['id']} ({entry['status']})"


def _example(rec: dict) -> str:
    ex = rec["example"]
    if not ex:
        return "(no example)"
    if ex["x"]["id"] == ex["y"]["id"]:
        return f"one sentence holds both: {_cell(ex['x']['text'], 160)}"
    return f"x: {_cell(ex['x']['text'], 160)} / y: {_cell(ex['y']['text'], 160)}"


def _words(rec: dict) -> str:
    return "; ".join(f"{a} / {b}" for a, b in rec["slots"])


_CLASS_HEAD = ["| id | the two words | the frame | families of x · y · both | together · across | where | seeds | the unit |",
               "|---|---|---|---|---|---|---|---|"]
_CLASS_ONLY_HEAD = ["| id | the two words | the frame | families of x · y · both | together · across | the class | the unit |",
                    "|---|---|---|---|---|---|---|"]


def _class_row(rec: dict, families: dict | None = None) -> str:
    """A class-word alternation's row: a learned one with its ``where`` and ``seeds``; with ``families`` (a class's
    families by its number), a class-only one with its class."""
    s = rec["support"]
    place = f"{_where(rec)} | {rec['stable']['pair']}" if families is None else _the_class(rec, families)
    return (f"| {rec['id']} | {_words(rec)} | {_feature(rec['frame'])} | {_support(s)} | {s['together']:,} · {s['across']:,} "
            f"| {place} | {_unit_cell(rec['lookup']['paraphrase'])} |")


_RELATION_HEAD = ["| id | the two atoms | the frame | support: x · y · both · together · across | where | seeds | units |",
                  "|---|---|---|---|---|---|---|"]
_RELATION_ONLY_HEAD = ["| id | the two atoms | the frame | support: x · y · both · together · across | the class | units |",
                       "|---|---|---|---|---|---|"]


def _relation_row(rec: dict, families: dict | None = None) -> str:
    """A relation alternation's row, learned or (with ``families``) class-only, as ``_class_row``."""
    s = rec["support"]
    lk = rec["lookup"]
    rf = lk["role_filler"]
    units = [f"paraphrase {_unit_cell(lk['paraphrase'])}"]
    if isinstance(rf, str):
        units.append(f"role-filler {rf}")
    elif rf:
        units.append("role-filler " + ", ".join(f"{u['id']} ({u['status']}, {u['class']})" for u in rf))
    else:
        units.append("role-filler —")
    place = f"{_where(rec)} | {rec['stable']['pair']}" if families is None else _the_class(rec, families)
    return (f"| {rec['id']} | {_feature(rec['atoms'][0])} ⇄ {_feature(rec['atoms'][1])} | {_feature(rec['frame'])} "
            f"| {s['x']:,} · {s['y']:,} · {s['both']:,} · {s['together']:,} · {s['across']:,} | {place} | {'; '.join(units)} |")


def _key_of(rec: dict):
    """What an alternation's rows are ordered by after its counts: its words, or its atoms."""
    return rec["slots"] if rec["kind"] == "class" else rec["atoms"]


def _by_pair(rec: dict) -> tuple:
    """The order of the learned alternations: the seeds of their pair, the families of their representative pair."""
    return (-rec["stable"]["pair"], -rec["support"]["both"], _key_of(rec), rec["id"])


def summary(name: str, result: dict, records: dict) -> str:
    """The page, from the report and the records as the files hold them (``records[view][kind]``: each read once)."""
    params, pparams, key = result["params"], result["patterns"], result["key"]
    role = pparams["support_role"]
    minfam = pparams["min_families"]
    cp = result["corpus"]
    n_role = cp["families"].get(role, 0)
    n_held = sum(n for r, n in cp["families"].items() if r != role)
    views = list(result["views"])
    grid = cosine_grid(params)
    ck = tkey(params["cosine"])
    lk = result["lookups"]
    para, role_run = bool(lk["paraphrase"]), bool(lk["role_filler"])
    seeds = params["seeds"]

    def mi_run(v: str) -> bool:
        return bool(lk["mutual_information"].get(v))

    def said(step: str) -> str:
        """A source that was not run, as a sentence of its own."""
        text = _not_run(step)
        return text[0].upper() + text[1:] + "."

    # what the tables need, read off the records once
    rows: dict[str, dict] = {}
    for v in views:
        recs = records[v]
        names, families = {}, {}
        for c in recs["classes"]:
            names[c["class"]], families[c["class"]] = c["name"], c["families"]
        shared, exclusive = [], []
        for pos_, t in enumerate(recs["ties"]):
            if not t["passes"] or t["part_of"]:
                continue
            f = t["families"]
            if f["both"] == 0:
                exclusive.append(((-min(f["a"], f["b"]), -t["stable_at"][ck], pos_), t))
                if len(exclusive) > 200:
                    exclusive = sorted(exclusive, key=lambda x: x[0])[:10]
            elif f["both"] >= minfam:
                shared.append(((-t["stable_at"][ck], pos_), t))
                if len(shared) > 200:
                    shared = sorted(shared, key=lambda x: x[0])[:20]
        rows[v] = {"names": names, "families": families,
                   "shared": [t for _, t in sorted(shared, key=lambda x: x[0])[:20]],
                   "exclusive": [t for _, t in sorted(exclusive, key=lambda x: x[0])[:10]],
                   "groups": list(recs["groups"]), "alternations": list(recs["alternations"])}

    found = [f"the mutual-information step's records of the {v} view ({'found' if mi_run(v) else 'not run'})" for v in views]
    found.append(f"the paraphrase step's units ({'found' if para else 'not run'})")
    found.append(f"the role-filler step's units ({'found' if role_run else 'not run'})")
    lines = [f"# Autoencoder baseline of run `{name}` — {time.strftime('%Y-%m-%d %H:%M')}", "",
             "§5.5: the concept paper's shallow autoencoder, kept as a BASELINE beside the other methods — every single lifted atom "
             "and every frequent pattern of §5.1 is a feature, present or absent in each family of the mining share, and two "
             "classes of features whose encoder weights point the same way are TIED. A tie says that the model rebuilds the two "
             "through the same hidden units: two tied classes may share many of their families, only one or two, or none — the "
             "ties section counts them. It does not say that one can stand for the other. Every row is a CANDIDATE with its "
             "evidence, not a finding: the groups are read by §5.1's generalizer and looked up in the results of the other "
             "steps, and no test is built here.", "",
             f"- key dials: `{json.dumps({k: v for k, v in key.items() if k != 'shape'})}`",
             f"- parameters: `{json.dumps(params)}`; the miner's: `{json.dumps(pparams)}`",
             f"- corpus: {cp['sentences']:,} sentences in {sum(cp['families'].values()):,} families ({cp['families']}), of "
             f"{MI._datasets(cp.get('datasets') or {}, role)}. The {n_role:,} families of the `{role}` share are the rows of the "
             f"matrix; the other {n_held:,} are held out: they measure the fit.",
             f"- look-up sources: {'; '.join(found)}",
             f"- time (s): {result['seconds']}", ""]

    def outcomes(lu: dict) -> str:
        return (f"admitted {lu.get('admitted', 0):,}, rejected {lu.get('rejected', 0):,}, candidate {lu.get('candidate', 0):,}, "
                f"note {lu.get('note', 0):,}, split {lu.get('split', 0):,}, never proposed {lu.get(NEVER, 0):,}")

    # the result
    lines += ["## The result", ""]
    for v in views:
        r = result["views"][v]
        s0, g, ti = r["models"]["s0"], r["groups"], r["ties"]
        rd = g["readings"]["learned"]
        ent, tied = s0["entering"], ti["tied"]
        text = (f"**{v}**: {_n(r['features']['total'], 'feature')} in {_n(r['classes']['total'], 'class', 'classes')} (the features "
                f"with the same mining families). The reference model rebuilds the mining share with R² {_v(s0['fit']['r2'])} and the "
                f"held-out share with R² {_v(s0['fit']['r2_held'])}, against predicting each feature's rate on the mining share; "
                f"{_n(ent, 'class', 'classes')} {_verb(ent, 'enters', 'enter')} (a norm that reaches the floor `{params['floor']}`). "
                f"{_n(tied, 'pair')} of classes {_verb(tied, 'is', 'are')} TIED at cosine {params['cosine']} (in every seed: "
                f"{ti['by_seeds'].get(str(seeds), 0):,}; between classes that share one or two families: "
                f"{ti['by_shared']['1'] + ti['by_shared']['2']:,}); complete linkage makes {_n(g['learned'], 'learned group')} "
                f"({rd['pattern']:,} read as a pattern, {rd['frame']:,} as a frame, {rd['none']:,} without a reading)")
        if mi_run(v) or (v == "lexicalized" and para):
            text += (f", and the look-ups admit {g['status']['learned'].get('admitted', 0):,} of them "
                     f"({g['status']['by_construction'].get('admitted', 0):,} of the {_n(g['by_construction'], 'group')} by "
                     "construction).")
        else:
            text += "."
        if not mi_run(v):
            text += " " + said(f"the mutual-information step for the {v} view")
        if v == "lexicalized":
            a = r["alternations"]["class"]
            learned, only = a["learned"], a["tied"] - a["learned"]
            lu = a["lookup"]["learned"]
            text += f" {_n(learned, 'class-word alternation')} {_verb(learned, 'is', 'are')} shown by a TIED pair; "
            if para:
                text += (f"of the {sum(lu.values()):,} with one pair of words, by what the paraphrase step said of the two words: "
                         f"{outcomes(lu)}.")
            else:
                text += _not_run("the paraphrase step") + "."
            text += f" Another {only:,} {_verb(only, 'is', 'are')} tied only inside a class: by construction."
        lines += [text, ""]

    # the model
    lines += ["## The model", "",
              "| view | model | features | classes | hidden | passes | reconstruction error | R², mining | R², held out "
              "| mean activation | hidden units active a family | classes entering |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in views:
        r = result["views"][v]
        for mname, mo in r["models"].items():
            pr, ft = mo["params"], mo["fit"]
            feats = r["datasets"][mname[2:]]["features"] if mname.startswith("d-") and mname[2:] in r["datasets"] else r["features"]["total"]
            lines.append(f"| {v} | {mname} | {feats:,} | {pr['classes']:,} | {pr['hidden']} | {pr['passes']:,} | {_v(ft['recon'], 4)} "
                         f"| {_v(ft['r2'], 4)} | {_v(ft['r2_held'], 4)} | {_v(ft['mean_activation'], 4)} | {_v(ft['active'])} "
                         f"| {mo['entering']:,} |")
    lines.append("")
    if params["twins"]:
        other = "once" if params["weight"] == "members" else "members"
        lines += [f"The twin `{other}` weighs a class differently from the run: its error and R² are on another scale and do not "
                  "compare with the other rows.", ""]
    for v in views:
        curve = result["views"][v]["models"]["s0"]["fit"]["curve"]
        lines.append(f"- the reconstruction error of s0 ({v}), pass by pass: " + " · ".join(f"{q:,}: {_v(e, 4)}" for q, e in curve)
                     + " (the error before the step of each marked pass; the table's error is after the last step)")
    lines += ["", "Each seed model is the run's parameters with another seed; `plain` has no sparsity term, `once` counts a class once "
              "(`members`: for its members), `h64` and `h128` have a hidden layer of 64 and of 128 units, `x2` twice the passes, "
              "`d-…` the rows of one dataset. A class ENTERS a model when the norm of its weights reaches the floor of that model. "
              "With `init` the floor is batch 1's: the norm a column starts with on average.", ""]

    # ties
    lines += ["## Ties", ""]
    for v in views:
        r = result["views"][v]
        ti = r["ties"]
        lines += [f"**{v}**: {_n(ti['recorded'], 'pair')} of classes recorded (cosine at least {params['record_floor']} in s0), "
                  f"{ti['tied']:,} TIED (cosine at least {params['cosine']}, both classes entering).", "",
                  "| cosine at least | pairs tied | nested | overlapping | exclusive | in every seed |", "|---|---|---|---|---|---|"]
        for t in grid:
            b = ti["by_cosine"][tkey(t)]
            mark = " **(the run's)**" if t == params["cosine"] else ""
            lines.append(f"| {tkey(t)}{mark} | {b['pairs']:,} | {b['nested']:,} | {b['overlapping']:,} | {b['exclusive']:,} | {b['in_every_seed']:,} |")
        lines += ["", "| tied in this many seeds | pairs |", "|---|---|"]
        lines += [f"| {s} | {n:,} |" for s, n in ti["by_seeds"].items()]
        lines += ["", "The TIED pairs by the families both classes stand in: "
                  + " · ".join(f"{k}: {n:,}" for k, n in ti["by_shared"].items()) + "."]
        lb = ti["labels"]
        lines += ["", f"Of the TIED pairs: {lb['part_of']:,} {_verb(lb['part_of'], 'has', 'have')} a feature of the one class that is a "
                  f"part of a feature of the other (part of); {lb['one_instance']:,} {_verb(lb['one_instance'], 'has', 'have')} a sentence "
                  f"in which one template instance emitted an atom of each name (one instance); {lb['across_only']:,} "
                  f"{_verb(lb['across_only'], 'stands', 'stand')} in common families but never in one sentence (across only); "
                  f"{lb['with_alternation']:,} {_verb(lb['with_alternation'], 'shows', 'show')} an alternation.", "",
                  f"Of the {_n(ti['tied'], 'TIED pair')}, {ti['in_groups']:,} {_verb(ti['in_groups'], 'joins', 'join')} two classes of one "
                  "group; the others join classes of different groups or a class that is in no group — a group is a set in which every "
                  "pair is tied, so the groups hold only part of the ties. Every recorded pair is in the tie records.", ""]
    strong_head = ["| a | b | cosine | seeds | relation | families: a · b · both | together · across | one instance | within each dataset |",
                   "|---|---|---|---|---|---|---|---|---|"]
    m_fam = _n(minfam, "family", "families")
    for v in views:
        npo = result["views"][v]["ties"]["no_part_of"]
        names = rows[v]["names"]
        lines += [f"### TIED pairs with no feature of one class a part of a feature of the other: {v}", "",
                  f"Of the {_n(npo['pairs'], 'TIED pair')} with no feature of the one class a part of a feature of the other: "
                  f"{npo['shared']:,} {_verb(npo['shared'], 'shares', 'share')} at least {m_fam} — as many as the miner asks of a "
                  f"pattern —, {npo['fewer']:,} {_verb(npo['fewer'], 'shares', 'share')} fewer than that but at least one, "
                  f"{npo['exclusive']:,} "
                  f"{_verb(npo['exclusive'], 'shares', 'share')} none. Every pair is in the tie records.", ""]
        for title, these in ((f"Sharing at least {m_fam} — at most 20: those tied in the most seeds first, then the largest cosine "
                              "(before rounding), then by the two classes' numbers:", rows[v]["shared"]),
                             ("Sharing no family — at most 10: those whose smaller class has the most families first, then those tied "
                              "in the most seeds, then the largest cosine (before rounding), then by the two classes' numbers:",
                              rows[v]["exclusive"])):
            lines += [title, ""]
            if not these:
                lines += ["(none)", ""]
                continue
            lines += strong_head
            for t in these:
                f, s = t["families"], t["sentences"]
                wd = "; ".join(f"{d}: " + ("absent" if w["passes"] is None else ("one class" if w["same"] else _v(w["cosine"], 3))
                                           + (", passes" if w["passes"] else ", fails")) for d, w in t["within"].items()) or "—"
                lines.append(f"| {t['a']}: {_feature(names[t['a']])} | {t['b']}: {_feature(names[t['b']])} | {_v(t['cosine'], 3)} "
                             f"| {t['stable_at'][ck]} | {t['relation']} | {f['a']:,} · {f['b']:,} · {f['both']:,} "
                             f"| {s['together']:,} · {s['across']:,} | {s['one_instance']:,} | {wd} |")
            lines.append("")

    # groups
    lines += ["## Groups", "",
              "A GROUP is a set of classes in which every pair is tied (complete linkage over the classes that enter s0); one class "
              "of several features is a group BY CONSTRUCTION — its features have the same families.", "",
              "| view | groups | learned | by construction | classes covered | learned, in every seed | by construction, in every seed "
              "| sizes (classes: groups) |", "|---|---|---|---|---|---|---|---|"]
    for v in views:
        g = result["views"][v]["groups"]
        sizes = ", ".join(f"{s}: {n:,}" for s, n in g["sizes"].items()) or "—"
        lines.append(f"| {v} | {g['total']:,} | {g['learned']:,} | {g['by_construction']:,} | {g['classes_covered']:,} "
                     f"| {g['in_every_seed']['learned']:,} | {g['in_every_seed']['by_construction']:,} | {sizes} |")
    lines += ["", "| view | kind | read as a pattern | their statuses | as a frame | their statuses | no reading |",
              "|---|---|---|---|---|---|---|"]
    for v in views:
        for kind, title in (("learned", "learned"), ("by_construction", "by construction")):
            mine = [r for r in rows[v]["groups"] if r["group"]["learned"] == (kind == "learned")]
            cells, read = [], 0
            for reading, ran in (("pattern", mi_run(v)), ("frame", para if v == "lexicalized" else None)):
                these = [r for r in mine if r["pattern"]["reading"]["kind"] == reading]
                read += len(these)
                if ran is None:
                    sts = "—"
                elif not ran:
                    sts = NOT_RUN
                else:
                    got = collections.Counter(r["status"] for r in these)
                    sts = ", ".join(f"{s} {n:,}" for s, n in sorted(got.items())) or "—"
                cells.append(f"{len(these):,} | {sts}")
            lines.append(f"| {v} | {title} | {cells[0]} | {cells[1]} | {len(mine) - read:,} |")
    lines.append("")
    notes = [said(f"the mutual-information step for the {v} view") for v in views if not mi_run(v)]
    if "lexicalized" in views and not para:
        notes.append(said("the paraphrase step"))
    if notes:
        lines += [" ".join(notes), ""]
    for v in views:
        groups = rows[v]["groups"]
        learned = [r for r in groups if r["group"]["learned"]]
        pattern = sorted((r for r in learned if r["pattern"]["reading"]["kind"] == "pattern"),
                         key=lambda r: (-r["group"]["stable_seeds"], -len(r["group"]["classes"]), -r["group"]["families"]["union"], r["id"]))
        lines += [f"### Read as a pattern: {v}", "",
                  f"The learned groups read as a pattern, at most 15: those found in the most seeds first, then those with the most "
                  f"classes, then with the most families, then in the order of their ids; {len(pattern):,} in all.", ""]
        if pattern:
            lines += ["| id | the pattern | classes | features | families | seeds | the mutual-information record | status | plain · echo-free |",
                      "|---|---|---|---|---|---|---|---|---|"]
            for r in pattern[:15]:
                res_ = r["tests"].get("residual") or {}
                src = res_.get("source") or (NOT_RUN if not mi_run(v) else "—")
                lines.append(f"| {r['id']} | {_feature(r['pattern']['reading']['pattern'])} | {len(r['group']['classes']):,} "
                             f"| {r['group']['features']:,} | {r['group']['families']['union']:,} | {r['group']['stable_seeds']} | {src} "
                             f"| {res_.get('status', '—')} | {res_.get('plain') or '—'} · {res_.get('free') or '—'} |")
            lines.append("")
        else:
            lines += ["(none)", ""]
        frames = [r for r in learned if r["pattern"]["reading"]["kind"] == "frame"]
        lines += [f"### Read as a frame: {v}", "", "Every learned group read as a frame (at most 30), in the order of their ids: the "
                  "generalization of its tops and the class words that differ, with the paraphrase step's unit for each pair of them.", ""]
        if frames:
            if not para:
                lines += [said("the paraphrase step"), ""]
            lines += ["| id | the frame | slots | families | seeds | the look-up |", "|---|---|---|---|---|---|"]
            for r in frames[:30]:
                rd = r["pattern"]["reading"]
                slots = "; ".join(" / ".join(s) for s in rd["slots"])
                look = "; ".join(f"{' ↔ '.join(q['words'])}: {_pair_cell(q, para)}" for q in r["tests"]["contrast"]["pairs"])
                lines.append(f"| {r['id']} | {_feature(rd['pattern'])} | {slots} | {r['group']['families']['union']:,} "
                             f"| {r['group']['stable_seeds']} | {look} |")
            lines.append("")
        else:
            lines += ["(none)" if v == "lexicalized" else "(the shape view reads no frame: its class words are variables)", ""]
        none = [r for r in learned if r["pattern"]["reading"]["kind"] is None]
        lines += [f"### No reading: {v}", "", "The learned groups without a reading, at most 10, in the order of their ids — the most "
                  f"classes first, then the most features, then the smallest class number in the group; {len(none):,} in all.", ""]
        if none:
            lines += ["| id | classes | features | the first three tops |", "|---|---|---|---|"]
            for r in none[:10]:
                tp = " · ".join(_feature(t) for t in r["pattern"]["reading"]["tops"][:3])
                lines.append(f"| {r['id']} | {len(r['group']['classes']):,} | {r['group']['features']:,} | {tp} |")
            lines.append("")
        else:
            lines += ["(none)", ""]

    # class-word alternations
    lines += ["## Class-word alternations", ""]
    if "lexicalized" not in views:
        lines += ["The lexicalized view was not run: no class-word alternation.", ""]
    else:
        a = result["views"]["lexicalized"]["alternations"]["class"]
        fams = rows["lexicalized"]["families"]
        only_n = a["tied"] - a["learned"]
        untied = a["total"] - a["tied"]
        lines += [f"Two features of one shape that differ in class words only, inside a class or across a recorded pair. An "
                  f"alternation is counted once for its words, whatever the frames that show it: {_n(a['total'], 'alternation')}, "
                  f"{a['one_slot']:,} of them in one pair of words; tied: {a['tied']:,}, of which {a['learned']:,} "
                  f"{_verb(a['learned'], 'is', 'are')} shown by a TIED pair (LEARNED) and {only_n:,} only inside a class that enters "
                  "s0: two features with the same families, tied by construction and not by the model (CLASS-ONLY). The other "
                  f"{untied:,} {_verb(untied, 'is', 'are')} shown only by recorded pairs that are not tied or inside classes that do "
                  "not enter s0.", ""]
        one = [r for r in rows["lexicalized"]["alternations"] if r["kind"] == "class" and len(r["slots"]) == 1]
        learned = sorted((r for r in one if r["learned"]), key=_by_pair)
        only = [r for r in one if r["tied"] and not r["learned"]]
        if not para:
            lines += [said("the paraphrase step"), ""]
        else:
            lines += [f"The {_n(sum(a['lookup']['learned'].values()), 'learned one')} with one pair of words, by what the "
                      f"paraphrase step said of the two words: {outcomes(a['lookup']['learned'])}.", ""]
            tables = (("### The paraphrase step admitted", ("admitted",), None, True),
                      ("### The paraphrase step rejected", ("rejected",), 40, True),
                      ("### The paraphrase step left as a candidate or a note", ("candidate", "note", "split"), 20, True),
                      ("### Never proposed by the paraphrase step: untested", (NEVER,), 40, False))
            for title, which, most, show in tables:
                these = [r for r in learned if outcome(r["lookup"]["paraphrase"]) in which]
                lines += [title, ""]
                if not these:
                    lines += ["(none)", ""]
                    continue
                shown = these if most is None else these[:most]
                lines += [f"{len(these):,} in all" + (f", the first {len(shown):,} shown" if len(shown) < len(these) else "")
                          + ": by the seeds of the pair, then by the families the two features share, then by the two words.", ""]
                lines += _CLASS_HEAD + [_class_row(r) for r in shown] + [""]
                if show:
                    lines += ["Examples:", ""] + [f"- {r['id']}: {_example(r)}" for r in shown[:5]] + [""]
        cf = a["class_only_families"]
        lines += ["### Only inside a class: tied by construction", "",
                  f"{_n(only_n, 'class-word alternation')} {_verb(only_n, 'is', 'are')} tied only inside a class, "
                  f"{sum(cf.values()):,} of them with one pair of words, which this section counts and lists. By the families of that "
                  "class: " + " · ".join(f"{k}: {cf[k]:,}" for k in RANGES) + " — in a class of one family the two features come "
                  "from the sentences of one family.", ""]
        of_class = lambda r: fams[r["place"]["class"]]                      # noqa: E731  (the class of its place)
        if not para:
            lines += [said("the paraphrase step"), ""]
            others, title = only, "At most 15, those in the classes with the most families first, then by the two words:"
        else:
            lines += [f"By what the paraphrase step said of the two words: {outcomes(a['lookup']['class_only'])}.", ""]
            judged = sorted((r for r in only if outcome(r["lookup"]["paraphrase"]) in ("admitted", "rejected")),
                            key=lambda r: (outcome(r["lookup"]["paraphrase"]) != "admitted", -of_class(r), r["slots"], r["id"]))
            lines += ["Those the paraphrase step admitted or rejected (at most 30): the admitted first, then those in the classes "
                      "with the most families, then by the two words:", ""]
            lines += (_CLASS_ONLY_HEAD + [_class_row(r, fams) for r in judged[:30]] + [""]) if judged else ["(none)", ""]
            others = [r for r in only if outcome(r["lookup"]["paraphrase"]) not in ("admitted", "rejected")]
            title = "The others, at most 15: those in the classes with the most families first, then by the two words:"
        others = sorted(others, key=lambda r: (-of_class(r), r["slots"], r["id"]))
        lines += [title, ""]
        lines += (_CLASS_ONLY_HEAD + [_class_row(r, fams) for r in others[:15]] + [""]) if others else ["(none)", ""]

    # relation alternations
    lines += ["## Relation alternations", "",
              "Two features of one size that differ in one relation name: masking that atom's head gives one frame. They are notes — "
              "the generalizer does not anti-unify two relation names — with what the paraphrase step (its unit that puts the one "
              "relation name for the other in that atom, whatever the frame around it) and the role-filler step (a unit with the two "
              "relations for the class of the atom's first argument; lexicalized view) say of them.", ""]

    def units(d: dict) -> str:
        found_ = {k: n for k, n in d.items() if k not in (NEVER, NOT_RUN)}
        n = sum(found_.values())
        return f"{n:,}" + (f" ({', '.join(f'{k} {c:,}' for k, c in found_.items())})" if n else "")
    for v in views:
        r = result["views"][v]["alternations"]["relation"]
        fams = rows[v]["families"]
        only_n = r["tied"] - r["learned"]
        text = (f"**{v}**: {_n(r['total'], 'relation alternation')}; tied: {r['tied']:,} — {r['learned']:,} shown by a TIED pair "
                f"(learned), {only_n:,} only inside a class (class-only).")
        if para:
            pu = r["paraphrase"]
            text += (f" The paraphrase step has a unit for {units(pu['learned'])} of the learned ones and for "
                     f"{units(pu['class_only'])} of the class-only ones.")
        else:
            text += " " + said("the paraphrase step")
        if v == "lexicalized":
            if role_run:
                rf = r["role_filler"]
                text += (f" The role-filler step has a unit for {rf['learned']['with a unit']:,} of the learned ones "
                         f"({rf['learned']['admitted']:,} admitted) and for {rf['class_only']['with a unit']:,} of the class-only ones "
                         f"({rf['class_only']['admitted']:,} admitted).")
            else:
                text += " " + said("the role-filler step")
        lines += [text, ""]
        rel = [x for x in rows[v]["alternations"] if x["kind"] == "relation"]
        learned = sorted((x for x in rel if x["learned"]), key=_by_pair)
        only = sorted((x for x in rel if x["tied"] and not x["learned"]),
                      key=lambda x: (-fams[x["place"]["class"]], x["atoms"], x["id"]))
        looked = para or (role_run and v == "lexicalized")
        if looked:
            with_unit = [x for x in learned if _has_unit(x)]
            lines += ["The learned ones with a unit (at most 30): the pairs tied in the most seeds first, then the two features "
                      "that share the most families, then by the two atoms as the records spell them:", ""]
            lines += (_RELATION_HEAD + [_relation_row(x) for x in with_unit[:30]] + [""]) if with_unit else ["(none)", ""]
        others = [x for x in learned if not _has_unit(x)]
        lines += [f"The {'other ' if looked else ''}learned ones, at most 15: the pairs tied in the most seeds first, then the two "
                  "features that share the most families, then by the two atoms as the records spell them.", ""]
        lines += (_RELATION_HEAD + [_relation_row(x) for x in others[:15]] + [""]) if others else ["(none)", ""]
        if looked:
            only_unit = [x for x in only if _has_unit(x)]
            lines += ["The class-only ones with a unit (at most 15): those in the classes with the most families first, then by the "
                      "two atoms as the records spell them:", ""]
            lines += (_RELATION_ONLY_HEAD + [_relation_row(x, fams) for x in only_unit[:15]] + [""]) if only_unit else ["(none)", ""]

    # what only the autoencoder proposes
    lines += ["## What only the autoencoder proposes", ""]
    for v in views:
        r = result["views"][v]
        g, ac, ar = r["groups"], r["alternations"]["class"], r["alternations"]["relation"]
        fw, wu = g["frames_without_unit"], ar["without_unit"]
        text = []
        if v == "lexicalized":
            model, built, subject = [], [], []
            if para:
                k, of = fw["learned"], g["readings"]["learned"]["frame"]
                model.append(f"{k:,} of the {_n(of, 'learned group')} read as a frame {_verb(k, 'has', 'have')} no unit of the "
                             f"paraphrase step for any of {_verb(k, 'its', 'their')} pairs of words")
                k = ac["lookup"]["learned"].get(NEVER, 0)
                model.append(f"{_n(k, 'class-word alternation')} of one pair of words shown by a TIED pair "
                             f"{_verb(k, 'was', 'were')} never proposed there")
                k, of = fw["by_construction"], g["readings"]["by_construction"]["frame"]
                built.append(f"{k:,} of the {_n(of, 'group')} by construction read as a frame {_verb(k, 'has', 'have')} no unit")
                subject.append(_n(ac["lookup"]["class_only"].get(NEVER, 0), "class-word alternation") + " of one pair of words")
            if para or role_run:
                k = wu["learned"]
                steps = ("the paraphrase or the role-filler step" if para and role_run
                         else "the paraphrase step" if para else "the role-filler step")
                model.append(f"{_n(k, 'relation alternation')} shown by a TIED pair {_verb(k, 'has', 'have')} no unit of {steps}")
                subject.append(_n(wu["class_only"], "relation alternation"))
            if subject:
                verb = "have" if len(subject) == 2 else _verb(wu["class_only"], "has", "have")
                built.append(f"{' and '.join(subject)} that only a class shows {verb} none")
            np_ = ac["never_proposed"]
            if model:
                text.append("By the model: " + "; ".join(model) + ".")
                k = ac["lookup"]["learned"].get(NEVER, 0)
                if para and k:
                    s = np_["learned"]
                    text.append(f"Of {_verb(k, 'this', 'these')} {_n(k, 'alternation')} never proposed there, by the two features "
                                f"shown: in common families and never in one sentence {s['across_only']:,} · in one sentence "
                                f"{s['together']:,} · sharing no family {s['no_family']:,}.")
            if built:
                text.append("By construction, not by the model: " + "; ".join(built) + ".")
                k = ac["lookup"]["class_only"].get(NEVER, 0)
                if para and k:                     # the two features have the same families: none shares no family
                    s = np_["class_only"]
                    text.append(f"Of the {_n(k, 'class-word alternation')} never proposed there that only a class shows: never in "
                                f"one sentence {s['across_only']:,} · in one sentence {s['together']:,}.")
            text += [said(step) for ran, step in ((para, "the paraphrase step"), (role_run, "the role-filler step")) if not ran]
        else:
            text.append("This view has no class word: no frame and no class-word alternation.")
            if para:
                text.append(f"{_n(wu['learned'], 'relation alternation')} shown by a TIED pair {_verb(wu['learned'], 'has', 'have')} no "
                            f"unit of the paraphrase step; {wu['class_only']:,} that only a class shows "
                            f"{_verb(wu['class_only'], 'has', 'have')} none.")
            else:
                text.append(said("the paraphrase step"))
        lines.append(f"- **{v}**: " + " ".join(text))
    lines += ["", "These are UNTESTED: no test was built for them in this step. A tie is no evidence that one feature can stand for "
              "the other; they stay candidates until a test takes them up.", ""]

    # sensitivity
    lines += ["## Sensitivity", ""]
    for v in views:
        r = result["views"][v]
        lines += [f"**{v}**", ""]
        if not r["twins"]:
            lines += ["The twins were not trained.", ""]
        else:
            s0 = r["models"]["s0"]
            lines += ["| model | classes entering | tied | groups | kept | Jaccard |", "|---|---|---|---|---|---|",
                      f"| s0 (the reference) | {s0['entering']:,} | {r['ties']['tied']:,} | {r['groups']['learned']:,} | — | — |"]
            for mname, t in r["twins"].items():
                lines.append(f"| {mname} | {t['entering']:,} | {t['tied']:,} | {t['groups']:,} | {_v(t['kept'], 4)} | {_v(t['jaccard'], 4)} |")
            lines.append("")
        if r["ties"]["seeds"]:
            lines += ["| seed | tied | kept | Jaccard |", "|---|---|---|---|"]
            lines += [f"| {s} | {t['tied']:,} | {_v(t['kept'], 4)} | {_v(t['jaccard'], 4)} |" for s, t in r["ties"]["seeds"].items()]
            lines.append("")
        else:
            lines += ["One seed: no other seed to compare.", ""]
        lines += ["The pairs of s0 that would be TIED at each cosine under each floor:", "",
                  "| floor | " + " | ".join(tkey(t) for t in grid) + " |", "|---|" + "---|" * len(grid)]
        for kind, row in r["ties"]["by_floor"].items():
            mark = " **(the run's)**" if kind == params["floor"] else ""
            lines.append(f"| {kind}{mark} | " + " | ".join(f"{row[tkey(t)]:,}" for t in grid) + " |")
        be = r["ties"]["by_entering"]
        lines += ["", "Classes by the number of seed models they enter: "
                  + " · ".join(f"{k}: {n:,}" for k, n in r["classes"]["entering_by_seeds"].items()), "",
                  "| of the pair's two classes, enter s0 | pairs at the run's cosine in s0 | of them at that cosine in every seed, "
                  "whether or not the classes enter there |",
                  "|---|---|---|"]
        lines += [f"| {label} | {be[label]['pairs']:,} | {be[label]['every_seed']:,} |" for label in ENTERING]
        lines += ["", "The run's floor keeps the first row.", "",
                  f"Learned groups of s0 at each cosine (floor `{params['floor']}`):", "",
                  "| " + " | ".join(tkey(t) for t in grid) + " |", "|" + "---|" * len(grid),
                  "| " + " | ".join(f"{r['groups']['by_cosine'][tkey(t)]:,}" for t in grid) + " |", ""]
        sg = r["groups"]["single_ties"]
        lines += [f"Grouping by single ties instead (a class joins a group when it is tied to one of its classes) gives "
                  f"{_n(sg['groups'], 'group')} over {_n(sg['classes'], 'class', 'classes')}, the largest of "
                  f"{_n(sg['largest'], 'class', 'classes')}.", ""]

    # datasets
    lines += ["## Datasets", ""]
    for v in views:
        ds = result["views"][v]["datasets"]
        lines += [f"**{v}**", ""]
        if not ds:
            lines += ["No dataset model: the mining share has one dataset, or the twins were not trained.", ""]
            continue
        lines += ["| dataset | rows | features | classes | R², mining | classes entering | TIED pairs: passes · fails · absent |",
                  "|---|---|---|---|---|---|---|"]
        for d, x in ds.items():
            fit = result["views"][v]["models"].get(f"d-{d}", {}).get("fit") or {}
            lines.append(f"| {d} | {x['rows']:,} | {x['features']:,} | {x['classes']:,} | {_v(fit.get('r2'), 4)} | {x['entering']:,} "
                         f"| {x['holds']:,} · {x['fails']:,} · {x['absent']:,} |")
        lines.append("")

    lines += ["## Decisions made in this step", ""] + [f"- {d}" for d in DECISIONS] + [""]
    lines += ["## Limits", ""] + [f"- {d}" for d in LIMITS] + [""]
    lines += ["## Reading the tables", "",
              "- *feature*, *pattern*, *frame*: `$e` is an event, `$x` a thing, `$t` a time, `$c` a class, `$r` a rule of the sentence; "
              "`Theme:$e1 ▸ …` marks an atom inside the clause that is the theme of `$e1`, `Not ▸ …` one under a negation, `rule "
              "premise:$r1 ▸ …` and `rule consequent:$r1 ▸ …` the two sides of a rule; `[graded]` and `[denied]` give the band of "
              "the statement's strength (no tag: asserted); `_(…)` is a relation name masked.",
              "- *class*: the features with the same mining families, numbered by more families first; *a*, *b*: the two classes of a "
              "pair, shown by their names (the member with the most atoms, then the fewest variables, then the smallest string).",
              "- *features*, *classes*, *rows*: the matrix of a model; *hidden*, *passes*: its hidden units and its passes.",
              "- *reconstruction error*: the squared error of the rebuilt matrix a row, each class counted for its features; *R², "
              "mining*: one minus that error over the error of predicting each class's mean; *R², held out*: the same on the "
              "held-out families, against predicting each feature's rate on the mining share.",
              "- *mean activation*: the hidden units' mean output; *hidden units active a family*: those above 0.5, on average.",
              "- *classes entering*: the classes whose weights have a norm that reaches the model's floor. The floors: `init`, the "
              "norm a column starts with, in expectation; `median`, the median norm of the model's classes; `none`, no floor (every "
              "class enters).",
              "- *cosine*: between the two classes' encoder weights in s0; *seeds*: the seed models in which the pair is tied (for a "
              "group, the seed models in which all of its pairs are tied; for a learned alternation, those in which its pair is "
              "tied).",
              "- *pairs tied*: the pairs whose cosine reaches the value, both classes entering; *nested*: the families of one class "
              "are among the other's; *overlapping*: some in common; *exclusive*: none in common; *in every seed*: tied in each seed "
              "model.",
              "- *relation*: nested, overlapping or exclusive, as above.",
              "- *The TIED pairs by the families both classes stand in*: how many TIED pairs share no family, one, two, three or four, "
              "and so on — the families of both classes, as *both* below.",
              "- *families: a · b · both*: the mining families of each class and those of both; *together*: the families where one "
              "sentence holds both names; *across*: the families of both where no sentence does; *one instance*: the together "
              "families with a sentence in which one template instance emitted an atom of each name.",
              "- *within each dataset*: the cosine of the two names' classes in the dataset's own model, *one class* when the two are "
              "one class there, *absent* when a name has no family in the dataset; passes or fails at the run's cosine.",
              "- *Sharing at least … families*, *Sharing no family*: the TIED pairs with no feature of the one class a part of a "
              "feature of the other, by the families both classes stand in: at least as many as the miner asks of a pattern, or none.",
              "- *groups*, *learned*, *by construction*: as above; *classes covered*: the classes in a group; *sizes*: groups by "
              "their number of classes; *families* in the group tables: the union of the families of the group's classes.",
              "- *learned, in every seed*: the learned groups whose pairs are all tied in each seed model; *by construction, in "
              "every seed*: the groups by construction whose class enters each seed model.",
              "- *their statuses*: the statuses that the look-ups give the groups read as a pattern (the mutual-information step's "
              "record of the pattern) and as a frame (the paraphrase step's units of their pairs of words): a pattern with no record "
              "there, or a frame whose units are missing or disagree, is a candidate; *not run*: the step was not run on this run.",
              "- *the pattern*: the top of a group read as a pattern; *the mutual-information record*: that step's record of the "
              "pattern, its *status* and the statuses of its residual probe's two readings, *plain · echo-free*.",
              "- *admitted*, *rejected*, *candidate*, *note*, *split*: the status another step gave its unit or its record — the "
              "paraphrase step and the role-filler step for a unit, the mutual-information step for a pattern's record (their pages "
              "explain them); *untested* (a pattern's status): the mutual-information step has no record of the pattern; *never "
              "proposed*, and — in a unit column: that step has no unit for it; — in another column: none; *not run*: the step was "
              "not run on this run. Under *plain · echo-free*: the statuses of the mutual-information step's residual probe (its page "
              "explains them).",
              "- *the frame*: the generalization of a group's tops, or of an alternation's two features; *slots*: the class words that "
              "differ, one top after another; *the look-up*: each pair of words with the paraphrase step's status and unit.",
              "- *the first three tops*: the group's largest features that are a part of no other feature of the group.",
              "- *learned*, *class-only* (an alternation): shown by a TIED pair; or tied only inside a class that enters s0 — its two "
              "features have the same families, so it is there by construction.",
              "- *where* (a learned alternation): its pair — of the recorded pairs of classes that show it, a TIED one first, then "
              "the larger cosine in s0, then the smaller pair — with that pair's cosine, (+ how many more recorded pairs show it), "
              "and a class that shows it too, (+ how many more classes show it); *seeds*: the seed models in which that pair is "
              "tied.",
              "- *the class* (a class-only alternation): the class the row shows it in — the first of the classes that show it, in "
              "class order, that enters s0 — with its families, (+ how many more classes show it).",
              "- *x*, *y*: the two features a row shows; x holds the first of the row's two words (or atoms), y the other.",
              "- *the two words*: a class-word alternation's pair of words, x's word first — the first in character order (a hyphen, "
              "digits and \"_\" before lowercase letters); *families of x "
              "· y · both*, *together · "
              "across*: of the two features the row shows, which are features of the pair of classes (or of the class) it names; "
              "*the unit*: the paraphrase step's unit of the two words and its status.",
              "- *Examples*: for the first five rows of the table above, two sentences of one family where both features stand but "
              "never in one sentence, the one holding x and the other y; else, when every family of both has a sentence that holds "
              "both, one such sentence; *(no example)* when they share no family. The family is picked by a fixed hash of its name.",
              "- *the two atoms*: a relation alternation's atoms; *as the records spell them*: a record writes an atom as "
              "`scope|Relation(arguments)|band` — the scope first, a rule's side as `Implication:consequent:$r1`, and nothing "
              "before the first `|` outside any scope — and `|` comes after every letter in character order, so the atoms inside "
              "a scope stand before those outside any; *support*: of the two features the row shows, at the pair of "
              "classes (or the class) it names; *units*: the paraphrase step's relation unit and the role-filler step's units, with "
              "their statuses; a role-filler unit also names the class word it is for — the look-up reads the class words of every "
              "feature pair that shows the alternation, so that word need not stand in the frame shown.",
              "- *never proposed there, by the two features shown*: of the class-word alternations of one pair of words that the "
              "paraphrase step never proposed, "
              "those whose two features stand in common families and never in one sentence, those that stand in one sentence of "
              "some family, and those that share no family.",
              "- *kept*: the share of s0's tied pairs that a model ties too; *Jaccard*: the pairs tied in both over those tied in "
              "either; *groups* in the twins' table: learned groups.",
              "- *Classes by the number of seed models they enter*: how many classes enter no seed model, one, and so on; *of the "
              "pair's two classes, enter s0*: both, one or neither; *pairs at the run's cosine in s0*: the pairs whose cosine in s0 "
              "reaches the run's cosine, whether their classes enter or not; *of them at that cosine in every seed*: those whose "
              "cosine reaches it in every seed model, entering not asked.",
              "- *passes · fails · absent*: the TIED pairs that pass in the dataset's model, that do not, and those with a name "
              "absent from the dataset.", ""]
    return "\n".join(lines) + "\n"
