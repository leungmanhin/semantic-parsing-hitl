"""§5.3 MUTUAL-INFORMATION GROUPING (the concept paper's §4.3.3; the next-steps doc's "discount structural and dataset
artifacts"): which two units stand together IN ONE SENTENCE more often than chance puts them together, with the cheap
causes of a high score labelled, and a pair admitted as a PACK — a named conjunction — only when, on held-out
families, the conjunction predicts a further atom better than any of its parts.

    python -m fusenf.mine mutual_information --run NAME [--views lexicalized,shape] [--bootstrap 1000] [--seed 1]
        [--level 0.95] [--margin 0.10] [--probe-min-families 5] [--probe-min-held-out 3] [--min-target-families 3]
        [--exclusion-expected 5] [--keep 2] [--summary-only]

    → fusenf/runs/NAME/mutual_information/packs.<view>.jsonl           (one candidate record a pattern, method
      "mutual-information", ids mutual-information-L… and -S…: its cuts, the probe's two readings, the pack)
      fusenf/runs/NAME/mutual_information/sentence_pairs.<view>.jsonl  (one record a pair of single atoms)
      fusenf/runs/NAME/mutual_information.report.json, mutual_information.md   (the run's counts; the page)

UNITS are §5.1's frequent patterns and single lifted atoms, counted once a FAMILY of the mining share. The step mines
the run again with its own sink (``Collector``): it needs every pattern's sentences on both shares and, in each, the
template instances of its first embedding.

A BOUND PAIR is a frequent pattern cut in two connected parts (``cuts_of``); the variables the parts share are its
ALIGNMENT. It is scored by pointwise mutual information, ``pmi = log2(n·N / (n_a·n_b))`` over the N mining families,
with an interval from a FAMILY BOOTSTRAP (``Bootstrap``), and ranked by the interval's lower bound. Where its two parts
come from is a LABEL read off the first embedding of the pattern in each mining sentence — one template instance
(``one``), different instances (``apart``) or both (``mixed``) —, beside whether the pattern uses a derived rule. Nothing
is dropped.

SENTENCE PAIRS (``sentence_pairs``) are the same score over two single atoms that stand in one sentence, whether or not
they share a variable. A pair that chance would put together in several families and that never, or rarely, meets is
an EXCLUSION candidate.

The corpus may mix DATASETS (``Sentence.dataset``; a family lies in one). Chance is taken over the whole mining share,
and every score has beside it, as a label, the score against the chance WITHIN datasets (``pmi_within``): the families
expected together when each dataset is taken on its own, added up.

THE RESIDUAL PROBE (``Probe``) admits a pattern as a pack when, on held-out families, it predicts a further atom of its
sentence better than every part of every cut does. Its test is EXACT and made within datasets: the pattern's rate must
beat each part's rate in the pattern's own mix of datasets by a margin, and were the pattern's families a random draw
of the part's, made inside each dataset, as many with the target must be unlikely (the TAIL, a hypergeometric sum
computed in integers; Fisher's exact test with one dataset). The target is chosen on the mining share and tested once
on the held-out share. The probe runs in two readings, each on the record: the PLAIN one (``tests.residual``: any
further atom counts; its target carries an ``echo`` label) and the ECHO-FREE one (``tests.residual_free``: a target
atom counts only when it is not of a derived rule and comes from another template instance than what it is counted
with — than every atom of a pattern's first embedding; for a single atom, than some atom of that unit in the sentence;
a part is counted with the target wherever the pattern is). A record's ``status`` follows the echo-free reading. A
pattern one of whose parts a capped sentence hides where the pattern stands is not probed (status ``capped``). A pack
of plain asserted atoms is written as a pair of rules (``pack_of``), printed and never loaded.

In the JSON files a pmi or an interval end of MINUS INFINITY (a pair absent from a resample, or never together) is
written ``null``; the page writes −∞, and "—" for a value that was not computed. A sentence pair's ``pmi_within`` is
``null`` when the pair never meets: minus infinity, or undefined where the datasets expect nothing together
(``expected_within`` 0; the page writes —).
"""
from __future__ import annotations

import bisect
import collections
import functools
import hashlib
import heapq
import itertools
import json
import math
import os
import random
import re
import sys
import time
from array import array
from fractions import Fraction

from . import RUNS, align as AL, atoms as A, candidates as CD, freq_pattern as S, lift as L, patterns as P

DEFAULT = {"views": ["lexicalized", "shape"], "bootstrap": 1000, "seed": 1, "level": 0.95, "margin": 0.10,
           "probe_min_families": 5, "probe_min_held_out": 3, "min_target_families": 3, "exclusion_expected": 5.0, "keep": 2}
MARGINS = (0.05, 0.10, 0.20)            # the sensitivity grid; the run's own margin and level are added when not in it
LEVELS = (0.90, 0.95, 0.99)
READINGS = ("plain", "free")            # the probe's two readings: any further atom · an atom free of the unit's instances
TEST = {"plain": "residual", "free": "residual_free"}
STATUS = {"admitted": "admitted", "not confirmed": "note", "no target": "note", "not eligible": "candidate", "not testable": "candidate",
          "capped": "note"}
REASONS = ("an atom on a side of a rule", "an atom inside a clause", "an atom under a negation", "a graded or denied atom",
           "a clause place", "a tense on the atom", "no band in the key")
BAND = re.compile(r"^(asserted|denied|graded|band\d+)$")       # the polarity bands the lift writes after an atom's body
OUT, REPORT, PAGE = "mutual_information", "mutual_information.report.json", "mutual_information.md"
LOW = (1 << 32) - 1                     # a co-presence table packs its counts, a reading and a dataset, in 32-bit fields

DECISIONS = [
    "TOGETHER means in one sentence, and a family counts once. Alternative: anywhere in the family. A family's sentences are variants of one scene and some deny the others, so counting by family alone scores a statement and its denial as associated.",
    "A BOUND PAIR is a frequent pattern cut in two connected parts. Two connected units that share a variable merge into one connected pattern, so up to the largest pattern of §5.1 the bound pairs are exactly the cuts of its candidates. Alternative: pair the patterns with each other directly, which reaches larger conjunctions at a much larger scan.",
    "A pattern and one of its own parts are not scored as a pair: they always stand together, and the score would be log2(N / the part's families) by construction. The two parts of a cut share no atom, so no containment pair is among the bound pairs.",
    "SENTENCE PAIRS are scanned over single atoms, each pair with three labels of its own: the families where the two share a variable, where one template instance emitted both, and where one of them stands only as the atom of a derived rule. The table of pairs that are not bound shows the pairs with none of the three. Alternative: pairs of patterns as well, not built.",
    "Where a pair's parts come from is read off the first embedding of the pattern in each mining sentence, as §5.1 reads its evidence.",
    "THE PROBE tests a pattern against every part of every cut, not only against the two parts of one cut. Alternative: one test a cut. A pattern that beats the two parts of one cut and not a part of another is explained by that part.",
    "THE FURTHER PATTERN is one lifted atom in the same sentence that is not one of the pattern's own atoms. Alternatives, not built: a larger pattern, or one bound to the pack's variables.",
    "THE PROBE HAS TWO READINGS. In the plain one any further atom counts. In the echo-free one a target atom counts only when it is not of a derived rule and no template instance of the pattern's own atoms emitted it: otherwise the pattern predicts what the representation derives from it — a group's event said again of each member, a narrowed class and the rule that unfolds it. The next-steps document asks that a candidate predict a relation beyond its components and the current representation; the echo-free reading is the second half of that. A record's status follows the echo-free reading; the plain reading is reported in full, each target with its echo label. Alternative: the plain reading alone.",
    "AN ATOM EMITTED TWICE is one atom of the sentence and counts with every template instance that emitted it: for a pattern's own instances in the echo-free reading and for a sentence pair's one instance. Where the two parts of a bound pair come from is read off the atom the sentence kept, as §5.1 reads it.",
    "The target is chosen on the mining share and tested once on the held-out share, by the same rule on both: the gain reaches the margin and the chance of as many families with the target by a random draw is small enough. A gain equal to the margin passes. Of several atoms that pass, the one with the smallest tail is the target; an atom that passes only a looser setting of the grid is recorded when none passes the run's own, and never in place of one that does.",
    "THE TEST is exact and made within datasets. A pattern's families are among each part's, so the question is whether they hold the target more often than a random draw of the part's families would. The chance of as many is computed, not approximated (with one dataset it is Fisher's exact test, one-sided), the draw is made inside each dataset, and the chance must be at most half of one less the level against every part; the gain is taken over each part's rate in the pattern's own mix of datasets. Alternatives, measured on this run and not kept: an interval for the difference of two rates (Wilson's, Newcombe's) treats the pattern's families and the part's as two separate samples; rates over the whole share let a pattern that lives in one dataset predict whatever is typical of that dataset.",
    "LUCK is computed, not simulated: the chance that the families of a random draw from the best part's, made inside each dataset, pass the same test. Alternative: scatter the target over random sentences and test again. Sentences of one family are near-duplicates, so scattering changes how a target gathers in families.",
    "A PACK ATOM carries every variable of the conjunction, so that the conjunction can be unfolded from it; the variables the two parts share are the alignment. Only a pattern of plain asserted atoms is written as a rule, and no rule is loaded.",
    "An EXCLUSION candidate is a pair that chance would put together in several families and whose whole interval lies below zero: never together, or rarely. The candidates are listed by the interval's upper bound, the end nearest to zero.",
    "CHANCE is taken over the whole mining share, as the method defines it. The corpus mixes datasets: two units typical of one dataset stand together above that chance for this reason alone, and two units of different datasets stay apart. Every score therefore has the score against the chance within datasets beside it, as a label, and the exclusion candidates are listed with those first that the chance within datasets expects together as well. Alternative: score and rank within datasets.",
    "At the default level a pair in three families has no lower bound: it is absent from about one resample in twenty, more than the one in forty that the interval leaves out below. It is ranked last and kept.",
]
LIMITS = [
    "A pack larger than the largest pattern of §5.1 is outside the scan.",
    "The run has two shares. The held-out share admits; no third share is left untouched for a final test.",
    "A pack's prediction is a statement about this corpus: what tends to stand in the same sentence. It is printed with its measured rate and is not a rule of the language.",
    "The probe looks at one target a pattern, the best on the mining share; a pattern may predict others.",
    "`unbound` is read off a cut with two different parts; a pattern whose every cut has the same part twice has none, since the step does not count a unit twice in a sentence.",
    "Only a pattern of plain asserted atoms is written as a rule: an atom on a side of a rule, inside a clause, under a negation, graded or denied, or with a clause in an argument place is not.",
    "Inside a dataset the families are treated alike: a pattern typical of one topic of a dataset predicts what is typical of that topic.",
    "Where the two parts of a pair come from, and which occurrence of a pattern the echo-free reading takes, are read off the first embedding of the pattern in a sentence, and that depends on the order in which the sentence's atoms were written. The miner hands a step one embedding a sentence; reading every embedding needs a change there.",
    "Where the miner capped a sentence every count is a lower bound, and a pattern one of whose parts is then missing where the pattern stands is not probed (status capped).",
]


def params_of(**overrides) -> dict:
    """The step's parameters: the defaults with ``overrides`` (``None`` keeps a default). A view named twice is taken once,
    in its first place; a value the step cannot work with raises ``ValueError`` naming the parameter."""
    p = dict(DEFAULT)
    p.update({k: v for k, v in overrides.items() if v is not None})
    p["views"] = list(dict.fromkeys(p["views"]))
    unknown = [v for v in p["views"] if v not in P.VIEWS]
    if unknown:
        raise ValueError(f"views: {unknown[0]!r} is no view; the views are {', '.join(P.VIEWS)}")
    if p["bootstrap"] < 1:
        raise ValueError(f"bootstrap: at least one resample is needed, not {p['bootstrap']}")
    if not 0 < p["level"] < 1:
        raise ValueError(f"level: strictly between 0 and 1, not {p['level']}")
    if p["margin"] < 0:
        raise ValueError(f"margin: at least 0, not {p['margin']}")
    if p["exclusion_expected"] <= 0:
        raise ValueError(f"exclusion_expected: above 0, not {p['exclusion_expected']}")
    for name in ("probe_min_families", "probe_min_held_out", "min_target_families"):
        if p[name] < 1:
            raise ValueError(f"{name}: at least 1, not {p[name]}")
    if p["keep"] < 0:
        raise ValueError(f"keep: at least 0, not {p['keep']}")
    return p


def settings(params: dict) -> tuple[list[float], list[float]]:
    """The sensitivity grid's margins and levels, the run's own added when not in them."""
    return sorted(set(MARGINS) | {params["margin"]}), sorted(set(LEVELS) | {params["level"]})


# ------------------------------------------------------------------------------------------------- the arithmetic

def pmi(n: int, N: int, na: int, nb: int) -> float | None:
    """``log2(n·N / (n_a·n_b))``; ``None`` (minus infinity) when the two are never together."""
    return math.log2(n * N / (na * nb)) if n else None


def sign(n: int, N: int, na: int, nb: int) -> str:
    """The association, by the sign of the pmi, compared in integers so that a pmi of exactly zero is "none"."""
    d = n * N - na * nb
    return "positive" if n and d > 0 else "none" if n and d == 0 else "negative"


def within(n: int, expected: Fraction) -> tuple[float | None, str]:
    """The score against the chance WITHIN datasets, ``log2(n / expected_within)``, and its sign decided exactly (``"none"``
    for a value of exactly zero); minus infinity (``None``) when the two are never together."""
    if not n or not expected:
        return None, "negative" if not n else "positive"
    d = n * expected.denominator - expected.numerator
    if not d:
        return 0.0, "none"
    return math.log2(n * expected.denominator / expected.numerator), "positive" if d > 0 else "negative"


def exact(x: float) -> Fraction:
    """A parameter as the decimal it is written as (0.1 is 1/10): the probe's rule is decided in fractions."""
    return Fraction(str(x))


def alpha_of(level: float) -> Fraction:
    """The largest tail the rule lets through at ``level``: (1 − level) / 2, exactly (1/40 at 0.95)."""
    return (1 - exact(level)) / 2


def standard(nP, nX, kX) -> Fraction | None:
    """A part's STANDARD RATE: its rate in the pattern's own mix of datasets, Σ_d (n_P,d / n_P) · (k_X,d / n_X,d) over the
    datasets where the pattern stands (``nP``, ``nX``, ``kX``: the pattern's families, the part's, the part's with the
    target, by dataset); ``None`` when the pattern has no family. The part stands wherever the pattern does (a pattern
    for which that fails is not probed), so ``n_X,d >= n_P,d > 0``."""
    n = sum(nP)
    if not n:
        return None
    num, den = 0, 1
    for p, x, k in zip(nP, nX, kX):
        if p:
            num, den = num * x + p * k * den, den * x
    return Fraction(num, den * n)


def gain_reaches(k: int, n: int, s: Fraction, m: Fraction) -> bool:
    """Whether the gain ``k / n − s`` reaches the margin ``m``, in integers."""
    return (k * s.denominator - n * s.numerator) * m.denominator >= m.numerator * n * s.denominator


def draws(nP, nX, kX) -> tuple[tuple[int, int, int], ...]:
    """The pattern's families as a random draw of the part's, made inside each dataset where the pattern stands: (the
    part's families, those of them with the target, the families drawn) a dataset."""
    return tuple((x, k, p) for p, x, k in zip(nP, nX, kX) if p)


@functools.lru_cache(maxsize=1 << 10)
def hypergeometric(M: int, K: int, n: int) -> tuple[int, tuple[int, ...], int]:
    """k marked among n drawn without replacement from M, K of them marked, as integers over the common denominator
    C(M, n): (the smallest k there can be, the weight of each k from it on, C(M, n))."""
    lo, hi = max(0, n - (M - K)), min(K, n)
    return lo, tuple(math.comb(K, j) * math.comb(M - K, n - j) for j in range(lo, hi + 1)), math.comb(M, n)


@functools.lru_cache(maxsize=1 << 10)
def distribution(dr: tuple) -> tuple[int, tuple[int, ...], int]:
    """The sum of the independent draws ``dr`` (one a dataset), convolved: (the smallest sum, the weight of each sum from
    it on, their common denominator)."""
    lo, w, total = 0, (1,), 1
    for M, K, n in dr:
        l2, w2, t2 = hypergeometric(M, K, n)
        out = [0] * (len(w) + len(w2) - 1)
        for i, a in enumerate(w):
            for j, b in enumerate(w2):
                out[i + j] += a * b
        lo, w, total = lo + l2, tuple(out), total * t2
    return lo, w, total


@functools.lru_cache(maxsize=1 << 15)
def tail_of(dr: tuple, k: int) -> Fraction:
    """THE TAIL: the chance that the draws ``dr`` hold the target in at least ``k`` families, exactly — with one dataset
    Fisher's exact test, one-sided; with more the distributions of all but the last dataset are convolved and the last
    one is summed from the top."""
    if len(dr) == 1:
        M, K, n = dr[0]
        lo, hi = max(0, n - (M - K)), min(K, n)
        return Fraction(sum(math.comb(K, j) * math.comb(M - K, n - j) for j in range(max(k, lo), hi + 1)), math.comb(M, n))
    lo, w, total = distribution(dr[:-1])
    l2, w2, t2 = hypergeometric(*dr[-1])
    above = list(itertools.accumulate(reversed(w2)))[::-1]          # above[j]: the last draw at l2 + j or more
    acc = 0
    for i, a in enumerate(w):
        j = k - lo - i - l2
        if j <= 0:
            acc += a * t2
        elif j < len(w2):
            acc += a * above[j]
    return Fraction(acc, total * t2)


def threshold(dr: tuple, alpha: Fraction) -> int:
    """The smallest k whose tail under the draws ``dr`` is at most ``alpha`` (the tail falls as k grows)."""
    lo, w, total = distribution(dr)
    k, acc = lo + len(w), 0
    for j in range(len(w) - 1, -1, -1):
        acc += w[j]
        if acc * alpha.denominator > alpha.numerator * total:
            break
        k = lo + j
    return k


def judged(nP, kP, parts) -> tuple[Fraction | None, Fraction | None, list]:
    """A share's exact test of a pattern (``nP``, ``kP``: its families and those with the target, by dataset) against its
    parts (``(nX, kX)`` each): the gain over the best part's standard rate, the largest tail, and each part's standard
    rate and tail. Nothing to compare gives ``None``."""
    n, k = sum(nP), sum(kP)
    if not n or not parts:
        return None, None, [(None, None)] * len(parts)
    rows = [(standard(nP, nX, kX), tail_of(draws(nP, nX, kX), k)) for nX, kX in parts]
    return Fraction(k, n) - max(s for s, _ in rows), max(t for _, t in rows), rows


def target_key(fails: bool, tail: Fraction, gain: Fraction, unit: str) -> tuple:
    """The order of the candidates that pass the loosest setting: first those that pass the run's own rule (``fails``
    false) — so that an atom with a smaller tail that passes only a looser setting never hides one that passes —, then
    the smallest tail, then the larger gain, then the smaller unit."""
    return (fails, tail, -gain, unit)


def passes(gain: Fraction | None, tail: Fraction | None, margin: Fraction, alpha: Fraction) -> bool:
    """THE RULE: the gain reaches the margin and the tail is at most alpha, both decided in fractions (a gain equal to the
    margin passes, and so does a tail equal to alpha)."""
    return gain is not None and tail is not None and gain >= margin and tail <= alpha


def luck_of(nP, kP, parts, margin: Fraction, alpha: Fraction) -> Fraction | None:
    """LUCK on the held-out share: were the pattern's families a random draw of the families of X* — the part with the
    largest standard rate, then more families, then the smaller part —, made inside each dataset, the chance that the
    rule passes; every part's draws as observed (``parts``: ``(part, nX, kX)``). The rule passes from the k on where the
    gain reaches the margin and the tail against every part is at most alpha."""
    h = sum(nP)
    if not h or not parts:
        return None
    rated = [(standard(nP, nX, kX), t, nX, kX) for t, nX, kX in parts]
    k0 = max(0, math.ceil((margin + max(r[0] for r in rated)) * h))
    for _, _, nX, kX in rated:
        k0 = max(k0, threshold(draws(nP, nX, kX), alpha))
    _, _, nX, kX = min(rated, key=lambda r: (-r[0], -sum(r[2]), r[1]))
    lo, w, total = distribution(draws(nP, nX, kX))
    return Fraction(sum(w[max(0, k0 - lo):]), total)


def positions(resamples: int, level: float) -> tuple[int, int]:
    """The two percentile positions of the sorted resample values: ``floor((1 − level) / 2 · B)`` and
    ``ceil((1 + level) / 2 · B) − 1`` (computed to nine decimals, so that 0.05 · 1000 is 50 and not 49.99…)."""
    lo = math.floor(round((1 - level) / 2 * resamples, 9))
    hi = math.ceil(round((1 + level) / 2 * resamples, 9)) - 1
    return max(0, min(lo, resamples - 1)), max(0, min(hi, resamples - 1))


def _r(x: float | None, d: int = 6) -> float | None:
    return None if x is None else round(x, d) + 0.0           # + 0.0: a value rounded to zero from below is written 0.0


def _sig(x: Fraction | None) -> float | None:
    """A tail or a luck as written: six significant digits."""
    return None if x is None else float(f"{float(x):.6g}")


# --------------------------------------------------------------------------------------------- the bootstrap

class Bootstrap:
    """``resamples`` draws of the N mining families with replacement, from ``random.Random(seed)``, the same for every
    unit of a view. A unit's count in a resample is the sum of its families' multiplicities. Each family's
    multiplicities over all the resamples are packed into one integer, a fixed-width field a resample, so that a unit's
    counts are one sum of integers, unpacked into an ``array``."""

    def __init__(self, families: int, resamples: int, seed: int, level: float):
        self.N, self.B = families, resamples
        self.code = "H" if families < 1 << 16 else "I"            # a count never exceeds N, the draws of one resample
        cols = [array(self.code, [0]) * resamples for _ in range(families)]
        rng = random.Random(seed)
        pool = range(families)
        for b in range(resamples if families else 0):
            for f in rng.choices(pool, k=families):
                cols[f][b] += 1
        self.packed = [self._pack(c) for c in cols]
        self.lo_at, self.hi_at = positions(resamples, level)

    @staticmethod
    def _pack(a: array) -> int:
        if sys.byteorder == "big":
            a = array(a.typecode, a)
            a.byteswap()
        return int.from_bytes(a.tobytes(), "little")

    def counts(self, families) -> array:
        x = sum(self.packed[f] for f in families)
        a = array(self.code)
        a.frombytes(x.to_bytes(self.B * a.itemsize, "little"))
        if sys.byteorder == "big":
            a.byteswap()
        return a

    def interval(self, cn: array, ca: array, cb: array) -> list:
        """``[lo, hi]`` of ``log2(n'·N / (n_a'·n_b'))`` over the resamples, minus infinity (``None``) where ``n' = 0``:
        the ratios are sorted and only the two percentiles are taken to the log."""
        vals = sorted([(x / (y * z) if y * z else math.inf) if x else 0.0 for x, y, z in zip(cn, ca, cb)])
        lo, hi = vals[self.lo_at], vals[self.hi_at]
        return [math.log2(lo * self.N) if lo else None, math.log2(hi * self.N) if hi else None]


def rank_key(lo, pmi_, n: int, text) -> tuple:
    """THE RANKING, everywhere: the interval's lower bound (minus infinity last), then the pmi, then the families,
    then the text."""
    return (lo is None, -(lo or 0.0), pmi_ is None, -(pmi_ or 0.0), -n, text)


# ------------------------------------------------------------------------------------------------ the units

class Unit:
    """A unit of one view — a single lifted atom (``size`` 1) or a frequent pattern — with its sentences on each share
    (the corpus's index, ascending) and, for a pattern, the bit mask of its first embedding's template instances in
    each; ``n`` / ``h`` its mining / held-out families, ``fams`` / ``hfams`` their numbers (ascending), ``nd`` / ``hd``
    its mining / held-out families by dataset. A pattern also keeps what §5.1 reads as evidence: the instance partitions,
    the templates, the derived-rule matches, the sample."""
    __slots__ = ("text", "size", "mining", "held", "mining_mask", "held_mask", "n", "h", "fams", "hfams", "nd", "hd",
                 "partitions", "templates", "derived", "sample")

    def __init__(self, text: str, size: int, masks=None):
        self.text, self.size = text, size
        self.mining, self.held = array("I"), array("I")
        self.mining_mask = masks() if masks else None
        self.held_mask = masks() if masks else None
        self.n = self.h = 0
        self.fams: list[int] = []
        self.hfams: list[int] = []
        self.nd = self.hd = ()
        self.partitions = self.templates = self.sample = None
        self.derived = 0


def _families(sents, fam: list[int]) -> list[int]:
    """The distinct families of sentences listed in corpus order (a family's sentences are consecutive)."""
    out, last = [], -1
    for s in sents:
        f = fam[s]
        if f != last:
            out.append(f)
            last = f
    return out


def family_datasets(sents, role: str) -> tuple[dict[str, str], dict[str, str]]:
    """The DATASET of each family on each share (held out, mining): its sentences' ``dataset`` read as a string, ``"-"``
    for a sentence without one. A family of a share lies in one dataset; one whose sentences name two raises
    ``ValueError``, and so does a corpus with sentences without a dataset and a dataset named "-", which would merge."""
    out: tuple[dict, dict] = ({}, {})
    unnamed = dashed = None
    for s in sents:
        if s.dataset is None or s.dataset == "":
            d, unnamed = "-", unnamed or s.id
        else:
            d = str(s.dataset)
            if d == "-":
                dashed = dashed or s.id
        share = out[s.role == role]
        if share.setdefault(s.family, d) != d:
            raise ValueError(f"family {s.family!r} has sentences of two datasets, {share[s.family]!r} and {d!r}")
    if unnamed and dashed:
        raise ValueError(f"a dataset is named \"-\" ({dashed!r}) and sentences have no dataset ({unnamed!r}): the two would merge")
    return out


class View:
    """The sentences of one view as this step reads them, by the corpus's index: the share, the family's number within
    its share and the family's dataset, the units, and the TEMPLATE INSTANCES as bit masks numbered within each
    sentence — per unit the mask of every graph atom with that unit (``inst_mask``) and of those outside a derived-rule
    template (``free_mask``), per local atom the mask of every graph atom it stands for (``local_mask``: a key emitted
    twice is kept once)."""

    def __init__(self, corpus: P.Corpus, view: str, params: dict):
        self.name, self.graphs = view, corpus.graphs
        self.sents = corpus.sentences[view]
        role = params["support_role"]
        derived = set(params.get("derived_rule_templates") or ())
        self.mining = [s.role == role for s in self.sents]
        of = family_datasets(self.sents, role)
        self.datasets = sorted(set(of[0].values()) | set(of[1].values()))
        number = {d: i for i, d in enumerate(self.datasets)}
        index: tuple[dict, dict] = ({}, {})                       # held out, mining: a family → its number in the share
        self.fam: list[int] = []
        self.fam_ds: tuple[list[int], list[int]] = ([], [])        # held out, mining: a family's number → its dataset's
        for s in self.sents:
            m = self.mining[s.n]
            d = index[m]
            f = d.get(s.family)
            if f is None:
                f = d[s.family] = len(d)
                self.fam_ds[m].append(number[of[m][s.family]])
            self.fam.append(f)
        self.family_names = (list(index[0]), list(index[1]))
        self.N, self.N_held = len(index[1]), len(index[0])
        self.N_d = tuple(self.fam_ds[1].count(i) for i in range(len(self.datasets)))
        self.H_d = tuple(self.fam_ds[0].count(i) for i in range(len(self.datasets)))
        self.lcm = math.lcm(*(n for n in self.N_d if n)) if any(self.N_d) else 1    # the chance within datasets, Σ_d
        self.weight = tuple(self.lcm // n if n else 0 for n in self.N_d)              # n_a,d · n_b,d / N_d, in integers
        self.members: list[list[int]] = [[] for _ in range(self.N)]      # a mining family → its sentences
        self.units, self.inst_mask, self.free_mask, self.local_mask = [], [], [], []
        occ: dict[str, tuple] = {}
        widest = 0
        for s in self.sents:
            atoms = corpus.graphs[s.n]["atoms"]
            bit: dict = {}
            im, fm, lm = {}, {}, [0] * len(s.keys)
            for g, i in s.local.items():                          # every graph atom, also one whose key is kept once
                a = atoms[g]
                b = 1 << bit.setdefault(a.get("inst"), len(bit))
                u = s.units[i]
                im[u] = im.get(u, 0) | b
                if (a.get("template") or "?") not in derived:
                    fm[u] = fm.get(u, 0) | b
                lm[i] |= b
            widest = max(widest, len(bit))
            us = frozenset(s.units)
            self.units.append(us)
            self.inst_mask.append(im)
            self.free_mask.append(fm)
            self.local_mask.append(lm)
            m = self.mining[s.n]
            if m:
                self.members[self.fam[s.n]].append(s.n)
            for u in us:
                occ.setdefault(u, (array("I"), array("I")))[m].append(s.n)
        self.wide = widest > 64                                   # masks wider than a machine word are kept in lists
        self.single: dict[str, Unit] = {}
        for u in sorted(occ):
            x = Unit(u, 1)
            x.held, x.mining = occ[u]
            self.finish(x)
            self.single[u] = x

    def masks(self):
        return [] if self.wide else array("Q")

    def finish(self, x: Unit):
        x.fams = _families(x.mining, self.fam)
        x.hfams = _families(x.held, self.fam)
        x.n, x.h = len(x.fams), len(x.hfams)
        x.nd, x.hd = self.by_dataset(x.fams, 1), self.by_dataset(x.hfams, 0)

    def by_dataset(self, fams, share: int) -> tuple[int, ...]:
        """How many of the families ``fams`` of a share (1: mining, 0: held out) lie in each dataset."""
        out = [0] * len(self.datasets)
        ds = self.fam_ds[share]
        for f in fams:
            out[ds[f]] += 1
        return tuple(out)

    def expected_within(self, ad, bd) -> Fraction:
        """The families chance puts two units together in when each dataset is taken on its own:
        Σ_d n_a,d · n_b,d / N_d (``ad``, ``bd``: the two units' mining families by dataset)."""
        return Fraction(sum(a * b * w for a, b, w in zip(ad, bd, self.weight)), self.lcm)

    def occurrences(self, x: Unit, mining: bool):
        """(sentence, the unit's instance mask there): a pattern's first embedding; every atom of a single unit."""
        if x.size > 1:
            return zip(x.mining, x.mining_mask) if mining else zip(x.held, x.held_mask)
        im, t = self.inst_mask, x.text
        return ((s, im[s][t]) for s in (x.mining if mining else x.held))

    def free(self, x: Unit, s: int, own: int, c: str) -> bool:
        """Whether an atom of unit ``c`` in sentence ``s`` is FREE of unit ``x`` (whose instance mask there is ``own``):
        not of a derived-rule template, and — for a pattern — of none of its first embedding's instances; — for a
        single unit, taken atom by atom — emitted by another instance than some atom of ``x``."""
        m = self.free_mask[s].get(c, 0)
        if x.size > 1:
            return bool(m & ~own)
        return bool(m) and (own | m).bit_count() > 1


# ------------------------------------------------------------------------------------------------- the sink

class Collector:
    """The miner's sink: per frequent pattern, its sentences on both shares with the instance mask of the first
    embedding in each, and — over the MINING sentences — the instance partition of the first embedding (which of its
    atoms one template instance emitted), its templates, whether a derived rule's atoms are among them, and a sample of
    ``keep`` matches chosen by the family's hash as §5.1 chooses them."""

    def __init__(self, view: View, params: dict, keep: int):
        self.V, self.keep = view, keep
        self.role = params["support_role"]
        self.derived = set(params.get("derived_rule_templates") or ())
        self.stats: dict[str, Unit] = {}
        self._rank: dict[str, int] = {}

    def match(self, pattern: str, size: int, s: P.Sentence, ordered: tuple, n_emb: int):
        u = self.stats.get(pattern)
        if u is None:
            u = self.stats[pattern] = Unit(pattern, size, self.V.masks)
            u.partitions, u.templates, u.sample = collections.Counter(), collections.Counter(), []
        lm = self.V.local_mask[s.n]
        mask = 0
        for i in ordered:
            mask |= lm[i]
        if s.role != self.role:
            u.held.append(s.n)
            u.held_mask.append(mask)
            return
        u.mining.append(s.n)
        u.mining_mask.append(mask)
        graph_atoms = self.V.graphs[s.n]["atoms"]
        src = [s.src[i] for i in ordered]
        atoms = [graph_atoms[g] for g in src]
        first: dict = {}
        u.partitions[tuple(first.setdefault(a.get("inst"), len(first)) for a in atoms)] += 1
        templates = {a.get("template") or "?" for a in atoms}
        u.templates[" + ".join(sorted(templates))] += 1
        u.derived += bool(templates & self.derived)
        if self.keep > 0 and all(m["family"] != s.family for _, _, m in u.sample):
            rank = self._rank.get(s.family)
            if rank is None:
                rank = self._rank[s.family] = S._rank(s.family)
            item = (-rank, s.n, {"id": s.id, "family": s.family, "dataset": s.dataset, "role": s.role, "atoms": src, "text": s.text})
            if len(u.sample) < self.keep:
                heapq.heappush(u.sample, item)
            elif item[0] > u.sample[0][0]:
                heapq.heapreplace(u.sample, item)


# --------------------------------------------------------------------------------------------------- the cuts

def _links(atom: str) -> frozenset:
    return frozenset(m.group(0) for m in P.VAR.finditer(atom) if m.group(1) != "c")


def connected(atoms: list[str]) -> bool:
    """One piece under "shares a variable that is not a class variable" (as ``Sentence.conn``); one atom is."""
    if len(atoms) <= 1:
        return True
    links = [_links(a) for a in atoms]
    seen, todo = {0}, [0]
    while todo:
        i = todo.pop()
        for j in range(len(atoms)):
            if j not in seen and links[i] & links[j]:
                seen.add(j)
                todo.append(j)
    return len(seen) == len(atoms)


def cuts_of(atoms: list[str]) -> list[tuple[tuple[int, ...], tuple[int, ...]]]:
    """Every split of a pattern's atoms into two non-empty CONNECTED parts, each split once: the last atom stays in
    the second part and the first part ranges over the non-empty subsets of the others."""
    k = len(atoms)
    out = []
    for m in range(1, 1 << max(0, k - 1)):
        a = tuple(i for i in range(k - 1) if m >> i & 1)
        b = tuple(i for i in range(k) if i not in a)
        if connected([atoms[i] for i in a]) and connected([atoms[i] for i in b]):
            out.append((a, b))
    return out


def _cut_order(c: dict) -> tuple:
    return (not c["scored"],) + rank_key((c["interval"] or [None])[0], c["pmi"], 0, (c["a"]["pattern"], c["b"]["pattern"], c["a"]["atoms"]))


# --------------------------------------------------------------------------------------------------- the pack

def pack_of(pattern: str) -> tuple[bool, str | None, dict | None]:
    """A pattern of plain asserted atoms — no scope, no clause place, and after the body exactly the band ``asserted``
    (a key is ``scope|body``, then the band when the polarity dial is on, then the tense when the tense dial is
    ``key``) — as a pair of rules: the conjunction folded into one PACK ATOM that carries every variable, and the pack
    unfolded again. The name is the md5 of the canonical pattern, so it does not depend on which sentence the pattern
    was read from. Printed, never loaded. Otherwise ``(False, why, None)``."""
    atoms = P.atoms_of(pattern)
    why = set()
    for a in atoms:
        parts = a.split("|")
        scope, body, after = parts[0], parts[1], parts[2:]
        bands = [x for x in after if BAND.match(x)]
        markers = [seg.split(":", 1)[0] for seg in scope.split("/")] if scope else []
        if any(m.startswith("Implication") for m in markers):
            why.add(REASONS[0])
        if any(not m.startswith("Implication") and m != "Not" for m in markers):
            why.add(REASONS[1])
        if "Not" in markers:
            why.add(REASONS[2])
        if any(x != "asserted" for x in bands):
            why.add(REASONS[3])
        if "§" in body:
            why.add(REASONS[4])
        if len(bands) < len(after):
            why.add(REASONS[5])
        if not bands:
            why.add(REASONS[6])
    if why:
        return False, "; ".join(r for r in REASONS if r in why), None
    h = hashlib.md5(pattern.encode("utf-8")).hexdigest()[:12]
    args = P.variables(pattern)
    conj = "(And " + " ".join(AL.metta_of_body(a.split("|")[1]) for a in atoms) + ")"
    head = f"(Pack_{h} {' '.join(args)})"
    return True, None, {"name": f"p53_{h}", "head": f"Pack_{h}", "arguments": args,
                        "fold": f"(: p53_{h} (Implication {conj} {head}) {AL.RULE_TV})",
                        "unfold": f"(: p53_{h}_parts (Implication {head} {conj}) {AL.RULE_TV})"}


# -------------------------------------------------------------------------------------------------- the probe

class Probe:
    """THE RESIDUAL PROBE of one view. ``table(X)``: for a unit X, every unit C that stands in a mining sentence with it
    — in how many families of each dataset, in each reading (any atom of C; an atom of C free of X) —, kept in a
    least-recently-used cache bounded by its entries. Only C in at least ``min_target_families`` families are kept:
    every target of a pattern is that often with each of its parts, since a part stands wherever the pattern does. The
    test itself is exact and made within datasets: ``standard``, ``tail_of``, ``passes``, ``luck_of``."""

    def __init__(self, view: View, params: dict, largest: int, budget: int = 3_000_000):
        self.V = view
        self.D = len(view.datasets)
        self.mtf = params["min_target_families"]
        self.margin, self.alpha = exact(params["margin"]), alpha_of(params["level"])
        margins, levels = settings(params)
        self.loose = (exact(margins[0]), alpha_of(levels[0]))
        self.min_held = params["probe_min_held_out"]
        self.largest = largest                                    # a pattern of the largest size is no part of another
        self._tables: collections.OrderedDict = collections.OrderedDict()
        self._entries, self.budget, self.built = 0, budget, 0
        self._current: tuple[str, dict] | None = None
        self._held: dict[tuple, tuple] = {}
        self.union_changed = collections.Counter()               # recorded parts whose counts the union changed, a share

    def table(self, x: Unit) -> dict[str, int]:
        t = self._tables.get(x.text)
        if t is not None:
            self._tables.move_to_end(x.text)
            return t
        if self._current and self._current[0] == x.text:
            return self._current[1]
        V, D = self.V, self.D
        fam, units, fmask, ds = V.fam, V.units, V.free_mask, V.fam_ds[1]
        plain = [collections.Counter() for _ in range(D)]
        free = [collections.Counter() for _ in range(D)]
        last, pu, fu, d = -1, set(), set(), 0
        pattern = x.size > 1
        for s, own in V.occurrences(x, True):
            f = fam[s]
            if f != last:
                plain[d].update(pu)
                free[d].update(fu)
                last, pu, fu, d = f, set(), set(), ds[f]
            pu |= units[s]
            if pattern:
                nm = ~own
                for c, m in fmask[s].items():
                    if m & nm:
                        fu.add(c)
            else:
                for c, m in fmask[s].items():
                    if (own | m).bit_count() > 1:
                        fu.add(c)
        plain[d].update(pu)
        free[d].update(fu)
        total = plain[0] if D == 1 else sum(plain, collections.Counter())
        t = {}
        for c, k in total.items():
            if k >= self.mtf:
                v = 0
                for i in range(D):                                # the plain counts in the low fields, the echo-free above
                    v |= (plain[i].get(c, 0) << (32 * i)) | (free[i].get(c, 0) << (32 * (D + i)))
                t[c] = v
        self.built += 1
        if x.size >= self.largest:                               # read for its own probe only: kept aside, not cached
            self._current = (x.text, t)
            return t
        self._tables[x.text] = t
        self._entries += len(t)
        while self._entries > self.budget and len(self._tables) > 1:
            _, old = self._tables.popitem(last=False)
            self._entries -= len(old)
        return t

    def fields(self, v: int, reading: int) -> tuple[int, ...]:
        """A table entry's counts in one reading, by dataset."""
        at = 32 * self.D * reading
        return tuple((v >> (at + 32 * i)) & LOW for i in range(self.D))

    def families_with(self, x: Unit, c: str, mining: bool, reading: int) -> set[int]:
        """The families of a share with a sentence that holds x and C (the plain reading) or x and an atom of C free of x
        (the echo-free one), read off the sentences."""
        V = self.V
        fam, units = V.fam, V.units
        out, last, done = set(), -1, False
        for s, own in V.occurrences(x, mining):
            f = fam[s]
            if f != last:
                last, done = f, False
            if done or c not in units[s]:
                continue
            if reading == 0 or V.free(x, s, own, c):
                out.add(f)
                done = True
        return out

    def mining(self, x: Unit, c: str, reading: int) -> tuple[int, ...]:
        """X's mining families with C, by dataset: off the table, or counted directly for a C below the table's threshold
        (only under a capped sentence)."""
        v = self.table(x).get(c)
        if v is None:
            return self.V.by_dataset(self.families_with(x, c, True, reading), 1)
        return self.fields(v, reading)

    def held(self, x: Unit, c: str, reading: int) -> tuple[int, ...]:
        key = (x.text, c, reading)
        v = self._held.get(key)
        if v is None:
            v = self._held[key] = self.V.by_dataset(self.families_with(x, c, False, reading), 0)
        return v

    def union(self, x: Unit, c: str, mining: bool, pattern: set[int], own: tuple[int, ...]) -> tuple[int, ...]:
        """In the echo-free reading a part's families with the target, in its comparison with a pattern whose echo-free
        families are ``pattern``, are its own and the pattern's: a target atom free of the pattern's atoms is free of the
        part's atoms among them, whichever occurrence of the part its own count reads. A single unit's own count
        (``own``) holds them already — the unit's atom inside the pattern's embedding comes from an instance of the
        pattern's and the target atom from another —, so only a part of several atoms is counted again."""
        if x.size == 1:
            return own
        return self.V.by_dataset(self.families_with(x, c, mining, 1) | pattern, 1 if mining else 0)

    def _test(self, p: Unit, parts: list[Unit], c: str, k: int, reading: int, pattern: set[int] | None):
        """The loosest setting of the grid on the mining share against every part — the gain first, then the tails, the
        larger parts first, and the first part that fails ends it —, with the parts' own counts, or with the union when
        ``pattern`` gives the pattern's echo-free families. Returns ``(gain, tail)`` or ``None``."""
        m, a = self.loose
        rated = []
        for x in parts:
            kX = self.mining(x, c, reading)
            if pattern is not None:
                kX = self.union(x, c, True, pattern, kX)
            s = standard(p.nd, x.nd, kX)
            if not gain_reaches(k, p.n, s, m):
                return None
            rated.append((x, kX, s))
        tails = []
        for x, kX, _ in rated:
            t = tail_of(draws(p.nd, x.nd, kX), k)
            if t > a:
                return None
            tails.append(t)
        return Fraction(k, p.n) - max(s for _, _, s in rated), max(tails)

    def choose(self, p: Unit, parts: list[Unit], own: set, reading: int) -> tuple[str | None, int]:
        """THE TARGET on the mining share: of the units in at least ``min_target_families`` of the pattern's families (in
        the reading's own count) that are not the unit of one of its atoms, those that pass the loosest setting of the
        grid against every part; of them first those that pass the run's own rule, then the smallest tail, then the
        larger gain, then the smaller unit (``target_key``) — when none passes the run's rule, the best under the loosest
        setting is kept for the grid. In the echo-free reading a unit that passes with the parts' own counts is tested
        again with the union, which is never easier to pass. Returns the target and the number of units looked at."""
        table = self.table(p)
        best, scanned = None, 0
        for c in sorted(table):
            k = sum(self.fields(table[c], reading))
            if k < self.mtf or c in own:
                continue
            scanned += 1
            got = self._test(p, parts, c, k, reading, None)
            if got and reading:
                got = self._test(p, parts, c, k, reading, self.families_with(p, c, True, 1))
            if got:
                gain, tail = got
                key = target_key(not passes(gain, tail, self.margin, self.alpha), tail, gain, c)
                if best is None or key < best[0]:
                    best = (key, c)
        return (best[1] if best else None), scanned

    def unbound(self, p: Unit, a: Unit, b: Unit, c: str, reading: int) -> dict:
        """Over the sentences that hold both parts of the first-ranked cut with two different parts, and not the
        pattern: their families, and those with the target — in the echo-free reading an atom of it of none of the
        instances of either part (every atom of a single unit, the first embedding of a pattern). The two parts are
        named."""
        V = self.V
        out = {"a": a.text, "b": b.text}
        for mining, name in ((True, "mining"), (False, "held_out")):
            oa, ob = dict(V.occurrences(a, mining)), dict(V.occurrences(b, mining))
            inside = set(p.mining if mining else p.held)
            fams, hits = set(), set()
            for s in sorted(oa.keys() & ob.keys()):
                if s in inside:
                    continue
                f = V.fam[s]
                fams.add(f)
                if f in hits or c not in V.units[s]:
                    continue
                if reading == 0 or V.free_mask[s].get(c, 0) & ~(oa[s] | ob[s]):
                    hits.add(f)
            out[name] = {"families": len(fams), "with_target": len(hits)}
        return out

    def echo(self, p: Unit, c: str) -> tuple[dict, str]:
        """The plain target's ECHO: of the mining families where pattern and target stand in one sentence, those with an
        atom of the target free of the pattern's first embedding, those where every atom of it is of a derived-rule
        template, and the others (an atom of the pattern's own instances)."""
        V = self.V
        counts = collections.Counter()
        state, last = None, -1
        for s, own in zip(p.mining, p.mining_mask):
            f = V.fam[s]
            if f != last:
                if state:
                    counts[state] += 1
                state, last = None, f
            if c not in V.units[s]:
                continue
            m = V.free_mask[s].get(c, 0)
            here = "free" if m & ~own else "derived" if not m else "instance"
            if state is None or here == "free" or (state == "derived" and here == "instance"):
                state = here
        if state:
            counts[state] += 1
        e = {"free": counts["free"], "derived": counts["derived"], "instance": counts["instance"]}
        total = sum(e.values())
        return e, "echo" if not e["free"] else "free" if e["free"] == total else "mixed"

    def block(self, p: Unit, parts: list[Unit], target: str | None, scanned: int, reading: int, first: tuple | None) -> dict:
        """One reading's ``tests.residual…`` for an eligible pattern: on each share the pattern's and every part's counts,
        by dataset too, and the exact test; luck on the held-out share; the status."""
        b = {"status": "no target", "target": target, "targets_scanned": scanned, "mining": None, "held_out": None,
             "unbound": None, "atoms_saved": None}
        if reading == 0:
            b["echo"] = b["echo_label"] = None
        if target is None:
            return b
        test = {}
        for share, mining in (("mining", True), ("held_out", False)):
            nP = p.nd if mining else p.hd
            kP = self.mining(p, target, reading) if mining else self.held(p, target, reading)
            pattern = self.families_with(p, target, mining, 1) if reading else None
            counts = []
            for x in parts:
                kX = self.mining(x, target, reading) if mining else self.held(x, target, reading)
                if pattern is not None:
                    union = self.union(x, target, mining, pattern, kX)
                    self.union_changed[share] += union != kX
                    kX = union
                counts.append((x.nd if mining else x.hd, kX))
            gain, tail, rows = judged(nP, kP, counts)
            test[share] = (gain, tail, nP, kP, counts)
            b[share] = share_record(self.V.datasets, nP, kP, gain, tail, [x.text for x in parts], counts, rows)
        _, _, hP, hk, hc = test["held_out"]
        b["held_out"]["luck"] = _sig(luck_of(hP, hk, [(x.text, nX, kX) for x, (nX, kX) in zip(parts, hc)], self.margin, self.alpha))
        if first:
            b["unbound"] = self.unbound(p, first[0], first[1], target, reading)
        b["atoms_saved"] = {"mining": (p.size - 1) * len(p.mining), "held_out": (p.size - 1) * len(p.held)}
        if reading == 0:
            b["echo"], b["echo_label"] = self.echo(p, target)
        if not passes(*test["mining"][:2], self.margin, self.alpha):
            b["status"] = "no target"                            # the target passes only a looser setting of the grid
        elif p.h < self.min_held:
            b["status"] = "not testable"
        else:
            b["status"] = "admitted" if passes(*test["held_out"][:2], self.margin, self.alpha) else "not confirmed"
        return b


def _by_name(names, n, k) -> dict[str, list[int]]:
    return {d: [a, b] for d, a, b in zip(names, n, k) if a}


def share_record(names, nP, kP, gain, tail, parts: list[str], counts, rows) -> dict:
    """A share of ``tests.<reading>``: the pattern's families and those with the target, by dataset too, the gain and the
    tail; each part's counts, its plain rate, its standard rate and its tail. A tail is written with six significant
    digits."""
    n, k = sum(nP), sum(kP)
    return {"families": n, "with_target": k, "rate": _r(k / n) if n else None, "datasets": _by_name(names, nP, kP),
            "gain": None if gain is None else _r(float(gain)), "tail": _sig(tail),
            "parts": [{"part": t, "families": sum(nX), "with_target": sum(kX), "rate": _r(sum(kX) / sum(nX)) if sum(nX) else None,
                       "standard": None if s is None else _r(float(s)), "tail": _sig(tl), "datasets": _by_name(names, nX, kX)}
                      for t, (nX, kX), (s, tl) in zip(parts, counts, rows)]}


def not_probed(reading: str, status: str = "not eligible") -> dict:
    """A reading's block for a pattern the probe is not made for: ``not eligible``, or ``capped`` (a part that a capped
    sentence hides where the pattern stands)."""
    b = {"status": status, "target": None, "targets_scanned": 0, "mining": None, "held_out": None,
         "unbound": None, "atoms_saved": None}
    if reading == "plain":
        b["echo"] = b["echo_label"] = None
    return b


def _among(small: list[int], big: list[int]) -> bool:
    """Whether every family of the ascending list ``small`` is in the ascending list ``big``."""
    for f in small:
        i = bisect.bisect_left(big, f)
        if i == len(big) or big[i] != f:
            return False
    return True


def _counts_of(b: dict, share: str) -> tuple[tuple, tuple, list[tuple[str, tuple, tuple]]]:
    """A recorded share's counts by dataset, as vectors over the datasets it names: the pattern's families and those with
    the target, and each part's ``(part, families, with the target)``."""
    x = b[share]
    names = sorted(set(x["datasets"]).union(*(q["datasets"] for q in x["parts"])))

    def vec(ds: dict, i: int) -> tuple:
        return tuple(ds[d][i] if d in ds else 0 for d in names)
    return vec(x["datasets"], 0), vec(x["datasets"], 1), [(q["part"], vec(q["datasets"], 0), vec(q["datasets"], 1)) for q in x["parts"]]


def sensitivity(blocks: list[dict], params: dict) -> list[dict]:
    """For each setting of the grid, every pattern's recorded target kept: the patterns that pass the rule on the mining
    share and have enough held-out families (tested), those of them that pass on the held-out share too (admitted), and
    the sum of their luck under that setting, unrounded. Read off the records' counts; the test made exactly again."""
    margins, levels = settings(params)
    tests = []
    for b in blocks:
        nP, kP, parts = _counts_of(b, "mining")
        gm, tm, _ = judged(nP, kP, [(nX, kX) for _, nX, kX in parts])
        hP, hk, hparts = _counts_of(b, "held_out")
        gh, th, _ = judged(hP, hk, [(nX, kX) for _, nX, kX in hparts])
        tests.append((gm, tm, gh, th, hP, hk, hparts))
    rows = []
    for m in margins:
        for lv in levels:
            em, a = exact(m), alpha_of(lv)
            tested = admitted = 0
            lk = 0.0
            for gm, tm, gh, th, hP, hk, hparts in tests:
                if not passes(gm, tm, em, a) or sum(hP) < params["probe_min_held_out"]:
                    continue
                tested += 1
                admitted += passes(gh, th, em, a)
                lk += float(luck_of(hP, hk, hparts, em, a) or 0)
            rows.append({"margin": m, "level": lv, "tested": tested, "admitted": admitted, "luck": round(lk, 6)})
    return rows


# --------------------------------------------------------------------------------------------- one view's step

class Step:
    """The step on one view: the units after the miner's pass, the bootstrap, the records one by one (so that a view's
    records need not all be held at once), the sentence pairs."""

    def __init__(self, name: str, corpus: P.Corpus, view: str, params: dict, pparams: dict, log=print):
        self.name, self.view, self.params, self.pparams, self.log = name, view, params, pparams, log
        self.tag = view[0].upper()
        self.key = {**corpus.key, "shape": view}
        self.provenance = {**params, "patterns": pparams}
        self.seconds: dict[str, float] = collections.defaultdict(float)
        t = time.perf_counter()
        self.V = View(corpus, view, pparams)
        col = Collector(self.V, pparams, params["keep"])
        self.miner = P.mine(self.V.sents, pparams, col)
        self.miner.pop("unit_families", None)
        self.stats = col.stats
        for u in self.stats.values():
            self.V.finish(u)
        self.seconds["collect"] = time.perf_counter() - t
        t = time.perf_counter()
        self.boot = Bootstrap(self.V.N, params["bootstrap"], params["seed"], params["level"])
        self._counts: dict[str, array] = {}
        self.probe = Probe(self.V, params, pparams["max_atoms"])
        self.positive_not_within = 0                     # scored cuts of positive pmi not above the chance within datasets
        self.seconds["bootstrap"] = time.perf_counter() - t

    def unit(self, text: str, size: int) -> Unit | None:
        return self.V.single.get(text) if size == 1 else self.stats.get(text)

    def counts(self, u: Unit) -> array:
        c = self._counts.get(u.text)
        if c is None:
            c = self._counts[u.text] = self.boot.counts(u.fams)
        return c

    def order(self) -> list[Unit]:
        """Numbered by size, then more mining families first, then the pattern string (as §5.1 numbers)."""
        return sorted(self.stats.values(), key=lambda u: (u.size, -u.n, u.text))

    def match_classes(self, order: list[Unit]) -> tuple[dict, dict]:
        ids = {u.text: f"mutual-information-{self.tag}{k:06d}" for k, u in enumerate(order, 1)}
        classes: dict[tuple, list] = collections.defaultdict(list)       # exactly the same mining sentences, and the
        for u in order:                                                 # same derived-rule flag
            classes[(u.mining.tobytes(), bool(u.derived))].append(u)
        out = {}
        for members in classes.values():
            largest = min(members, key=lambda u: (-u.size, len(P.variables(u.text)), ids[u.text]))
            for u in members:
                out[u.text] = {"largest": ids[largest.text], "candidates": len(members), "is_largest": u is largest}
        return ids, out

    def cuts(self, u: Unit, atoms: list[str]) -> list[dict]:
        V, N = self.V, self.V.N
        order = P.variables(u.text)
        per_atom = [set(P.variables(a)) for a in atoms]
        cn = None
        out = []
        for ia, ib in cuts_of(atoms):
            sa, sb = P.canon([atoms[i] for i in ia])[0], P.canon([atoms[i] for i in ib])[0]
            if (sb, ib) < (sa, ia):
                sa, sb, ia, ib = sb, sa, ib, ia
            ua, ub = self.unit(sa, len(ia)), self.unit(sb, len(ib))
            va, vb = set().union(*(per_atom[i] for i in ia)), set().union(*(per_atom[i] for i in ib))
            both = [v for v in order if v in va and v in vb]
            sh = ap = 0
            for t, k in u.partitions.items():
                if {t[i] for i in ia} & {t[i] for i in ib}:
                    sh += k
                else:
                    ap += k
            cut = {"a": {"atoms": list(ia), "pattern": sa, "families": ua.n if ua else None, "held_out": ua.h if ua else None},
                   "b": {"atoms": list(ib), "pattern": sb, "families": ub.n if ub else None, "held_out": ub.h if ub else None},
                   "shared": [v for v in both if v[1] != "c"], "shared_classes": [v for v in both if v[1] == "c"],
                   "same_pattern": sa == sb, "scored": bool(ua and ub), "instances": {"shared": sh, "apart": ap},
                   "where": "one" if ap == 0 else "apart" if sh == 0 else "mixed"}
            if ua and ub:
                if cn is None:
                    cn = self.counts(u)
                lo, hi = (_r(x) for x in self.boot.interval(cn, self.counts(ua), self.counts(ub)))
                held = pmi(u.h, V.N_held, ua.h, ub.h) if u.h and ua.h and ub.h else None
                association = sign(u.n, N, ua.n, ub.n)
                inside, way = within(u.n, V.expected_within(ua.nd, ub.nd))
                self.positive_not_within += association == "positive" and way != "positive"
                cut.update({"pmi": _r(pmi(u.n, N, ua.n, ub.n)), "pmi_within": _r(inside), "interval": [lo, hi],
                            "association": association, "exclusion": hi is None or hi < 0,
                            "held_out": {"families": u.h, "pmi": _r(held)}})
            else:                                                 # a part in neither table: counted, not scored
                cut.update({"pmi": None, "pmi_within": None, "interval": None, "association": None, "exclusion": False,
                            "held_out": {"families": u.h, "pmi": None}})
            out.append(cut)
        out.sort(key=_cut_order)
        return out

    def roles(self, u: Unit) -> dict:
        fams: dict[str, set] = collections.defaultdict(set)
        for s in list(u.mining) + list(u.held):
            fams[self.V.sents[s].role or "?"].add(self.V.sents[s].family)
        return {r: len(f) for r, f in sorted(fams.items())}

    def tests(self, u: Unit, atoms: list[str], cuts: list[dict]) -> dict:
        scored = [c for c in cuts if c["scored"]]
        if u.n < self.params["probe_min_families"] or not any(c["association"] == "positive" for c in scored):
            return {TEST[r]: not_probed(r) for r in READINGS}
        t = time.perf_counter()
        parts: dict[str, Unit] = {}
        for c in scored:
            for side in ("a", "b"):
                parts.setdefault(c[side]["pattern"], self.unit(c[side]["pattern"], len(c[side]["atoms"])))
        # The test draws the pattern's families from each part's: a part must stand wherever the pattern does. A capped
        # sentence can yield a pattern without one of its parts (or without the part in any table): no probe then.
        if len(scored) < len(cuts) or any(not _among(u.fams, x.fams) or not _among(u.hfams, x.hfams) for x in parts.values()):
            self.seconds["probe"] += time.perf_counter() - t
            return {TEST[r]: not_probed(r, "capped") for r in READINGS}
        parts_ = sorted(parts.values(), key=lambda x: (-x.size, x.text))     # the larger parts first
        own = {L.canonical(a) for a in atoms}
        two = next((c for c in scored if not c["same_pattern"]), None)     # a unit is not counted twice in a sentence, so
        first = (parts[two["a"]["pattern"]], parts[two["b"]["pattern"]]) if two else None   # the cut needs two parts
        out = {}
        for r, reading in enumerate(READINGS):
            target, scanned = self.probe.choose(u, parts_, own, r)
            out[TEST[reading]] = self.probe.block(u, parts_, target, scanned, r, first)
        self.seconds["probe"] += time.perf_counter() - t
        return out

    def record(self, number: int, u: Unit, mc: dict, sources: dict | None) -> dict:
        atoms = P.atoms_of(u.text)
        c = CD.new("mutual-information", number, atoms, self.view, self.key, self.name, self.provenance, tag=self.tag)
        pat = c["pattern"]
        pat["size"] = u.size
        pat["variables"] = {v: P.TYPES.get(v[1], "Any") for v in P.variables(u.text)}
        pat["labels"] = P.labels(atoms)
        pat["executable"], pat["not_executable"], pat["pack"] = pack_of(u.text)
        pat["match_class"] = mc[u.text]
        total = sum(u.partitions.values())
        one = sum(k for t, k in u.partitions.items() if max(t) == 0)
        t = time.perf_counter()
        cuts = self.cuts(u, atoms)
        self.seconds["cuts"] += time.perf_counter() - t
        tests = self.tests(u, atoms, cuts)
        return {"id": c["id"], "method": c["method"], "source": (sources or {}).get(u.text), "pattern": pat, "key": c["key"],
                "support": {"families": u.n, "sentences": len(u.mining), "roles": self.roles(u),
                            "datasets": {d: n for d, n in zip(self.V.datasets, u.nd) if n},
                            "held_out": {"families": u.h, "sentences": len(u.held),
                                         "datasets": {d: n for d, n in zip(self.V.datasets, u.hd) if n}}},
                "evidence": {"instances": {"one": one, "several": total - one}, "templates": dict(u.templates.most_common(6)),
                             "derived_rule": u.derived},
                "cuts": cuts, "matches": [m for _, _, m in sorted(u.sample, key=lambda x: (-x[0], x[1]))], "tests": tests,
                "provenance": c["provenance"], "status": STATUS[tests[TEST["free"]]["status"]]}

    # ------------------------------------------------------------------------------------- the sentence pairs

    def sentence_pairs(self) -> tuple[list[dict], dict]:
        """Sentence pairs over single atoms: every pair together in a sentence of at least ``min_families`` mining families, and
        every pair chance would put together in ``exclusion_expected`` families whose interval lies below zero."""
        t = time.perf_counter()
        V, N, units = self.V, self.V.N, self.V.single
        mtf, thr = self.pparams["min_families"], self.params["exclusion_expected"]
        pairs: dict[tuple, list] = {}            # (a, b) → [families, bound, one instance, derived rule, [families]]
        for f, members in enumerate(V.members):
            here: dict[tuple, int] = {}                             # a pair's labels in the family, as flag bits
            for s in members:
                sent, lm, fm = V.sents[s], V.local_mask[s], V.free_mask[s]
                only = [fm.get(u, 0) == 0 for u in sent.units]      # the unit stands here only as a derived rule's atom
                for i in range(len(sent.keys)):
                    ui, ci, mi, oi = sent.units[i], sent.conn[i], lm[i], only[i]
                    for j in range(i + 1, len(sent.keys)):
                        uj = sent.units[j]
                        if ui == uj:
                            continue
                        key = (ui, uj) if ui < uj else (uj, ui)
                        here[key] = (here.get(key, 0) | (1 if ci & sent.conn[j] else 0) | (2 if mi & lm[j] else 0)
                                     | (4 if oi or only[j] else 0))
            for key, flag in here.items():
                st = pairs.get(key)
                if st is None:
                    st = pairs[key] = [0, 0, 0, 0, []]
                st[0] += 1
                st[1] += flag & 1
                st[2] += flag >> 1 & 1
                st[3] += flag >> 2 & 1
                st[4].append(f)
        chosen = {key for key, st in pairs.items() if st[0] >= mtf}
        ranked = sorted((u for u in units.values() if u.n), key=lambda u: (-u.n, u.text)) if N else []
        expected_pairs = set()
        for i, a in enumerate(ranked):
            if a.n * ranked[0].n / N < thr:                       # not even with the most widespread unit
                break
            for b in ranked[i + 1:]:
                if a.n * b.n / N < thr:
                    break
                expected_pairs.add((a.text, b.text) if a.text < b.text else (b.text, a.text))
        records, never = [], 0
        for key in sorted(chosen | expected_pairs):
            st = pairs.get(key) or [0, 0, 0, 0, []]
            a, b = units[key[0]], units[key[1]]
            expected = a.n * b.n / N
            if st[0]:
                lo, hi = (_r(x) for x in self.boot.interval(self.boot.counts(st[4]), self.counts(a), self.counts(b)))
            else:
                lo = hi = None
                never += 1
            exclusion = expected >= thr and (hi is None or hi < 0)
            if key not in chosen and not exclusion:
                continue
            records.append({"a": a, "b": b, "st": st, "expected": expected, "lo": lo, "hi": hi, "exclusion": exclusion})
        held = self._held_pairs({(r["a"].text, r["b"].text) for r in records})
        out = []
        sets: dict[str, set] = {}
        limit, positive_not_within, within_below, not_below = exact(thr), 0, 0, 0
        for r in records:
            a, b, st = r["a"], r["b"], r["st"]
            for u in (a, b):
                if u.text not in sets:
                    sets[u.text] = set(u.fams)
            both = sets[a.text] & sets[b.text]
            across = len(both) - st[0]
            h = held.get((a.text, b.text), 0)
            examples = []
            if r["exclusion"] and across > 0:
                examples = [self._example(a.text, b.text, both - set(st[4]))]
            p = pmi(st[0], N, a.n, b.n)
            association = sign(st[0], N, a.n, b.n)
            expected_within = V.expected_within(a.nd, b.nd)
            inside, way = within(st[0], expected_within)
            positive_not_within += st[0] >= mtf and association == "positive" and way != "positive"
            within_below += r["exclusion"] and expected_within < limit
            not_below += r["exclusion"] and st[0] >= expected_within
            out.append({"id": None, "method": "mutual-information", "kind": "sentence pair", "level": self.view,
                        "a": a.text, "b": b.text,
                        "support": {"families": st[0], "a": a.n, "b": b.n, "expected": round(r["expected"], 4),
                                    "expected_within": round(float(expected_within), 4), "bound": st[1],
                                    "one_instance": st[2], "derived_rule": st[3], "across": across,
                                    "held_out": {"families": h, "a": a.h, "b": b.h}},
                        "pmi": _r(p), "pmi_within": _r(inside), "interval": [r["lo"], r["hi"]], "association": association,
                        "exclusion": r["exclusion"],
                        "held_out_pmi": _r(pmi(h, V.N_held, a.h, b.h)) if h else None,
                        "examples": examples, "provenance": {"run": self.name, "manifests": [], "params": self.provenance}})
        out.sort(key=lambda x: rank_key(x["interval"][0], x["pmi"], x["support"]["families"], (x["a"], x["b"])))
        for k, x in enumerate(out, 1):
            x["id"] = f"mutual-information-pair-{self.tag}{k:06d}"
        often = [x["support"] for x in out if x["support"]["families"] >= mtf]
        counts = {"together": len(pairs), "in_min_families": len(chosen), "expected_at_least": len(expected_pairs),
                  "never_together": never, "scanned": len(pairs.keys() | expected_pairs), "recorded": len(out),
                  "bound": sum(1 for x in often if x["bound"]), "loose": sum(1 for x in often if not x["bound"]),
                  "by_label": {"bound": sum(1 for x in often if x["bound"]), "one_instance": sum(1 for x in often if x["one_instance"]),
                               "derived_rule": sum(1 for x in often if x["derived_rule"]),
                               "none": sum(1 for x in often if not (x["bound"] or x["one_instance"] or x["derived_rule"]))},
                  "exclusion": sum(1 for x in out if x["exclusion"]),
                  "exclusion_below_minus_one": sum(1 for x in out if x["exclusion"] and (x["interval"][1] is None or x["interval"][1] < -1)),
                  "positive_not_within": positive_not_within, "exclusion_within_below": within_below,
                  "exclusion_not_below_within": not_below}
        self.seconds["pairs"] += time.perf_counter() - t
        return out, counts

    def _held_pairs(self, wanted: set) -> dict:
        """The held-out families in which each wanted pair stands in one sentence."""
        V = self.V
        involved = {u for key in wanted for u in key}
        out: dict[tuple, int] = collections.Counter()
        last, here = -1, set()
        for s in range(len(V.sents)):
            if V.mining[s]:
                continue
            f = V.fam[s]
            if f != last:
                out.update(here)
                last, here = f, set()
            us = sorted({u for u in V.units[s] if u in involved})
            for i, a in enumerate(us):
                for b in us[i + 1:]:
                    if (a, b) in wanted:
                        here.add((a, b))
        out.update(here)
        return out

    def _example(self, a: str, b: str, families: set) -> dict:
        """Two sentences of one mining family (the one with the smallest hash): one holds a and not b, the other b and
        not a."""
        V = self.V
        f = min(families, key=lambda x: (S._rank(V.family_names[1][x]), x))
        sa = next(s for s in V.members[f] if a in V.units[s] and b not in V.units[s])
        sb = next(s for s in V.members[f] if b in V.units[s] and a not in V.units[s])
        one = V.sents[sa]
        return {"family": one.family, "dataset": one.dataset, "a": {"id": one.id, "text": one.text},
                "b": {"id": V.sents[sb].id, "text": V.sents[sb].text}}


# ------------------------------------------------------------------------------------------- counts and rows

class Counts:
    """A view's counts for the report, read off the records as they are written."""

    def __init__(self, params: dict):
        self.params = params
        self.patterns = 0
        self.cuts = collections.Counter()
        self.where = {w: {"derived_rule": 0, "no_derived_rule": 0} for w in ("one", "apart", "mixed")}
        self.association = collections.Counter()
        self.by_pmi: dict[float, collections.Counter] = {}    # a pmi → the classes of the cuts that have it
        self.status = {r: collections.Counter() for r in READINGS}
        self.funnel = {r: collections.Counter() for r in READINGS}
        self.blocks: dict[str, list] = {r: [] for r in READINGS}
        self.echo = collections.Counter()

    def add(self, rec: dict):
        self.patterns += 1
        derived = bool(rec["evidence"]["derived_rule"])
        n = rec["support"]["families"]
        for c in rec["cuts"]:
            self.cuts["all"] += 1
            self.where[c["where"]]["derived_rule" if derived else "no_derived_rule"] += 1
            if not c["scored"]:
                self.cuts["not_scored"] += 1
                continue
            self.cuts["scored"] += 1
            self.association[c["association"]] += 1
            self.cuts["finite_lo"] += c["interval"][0] is not None
            self.cuts["exclusion"] += c["exclusion"]
            if n >= self.params["probe_min_families"]:
                self.cuts["strong_pool"] += 1
                label = "apart_derived_rule" if c["where"] == "apart" and derived else c["where"]   # the classes of "How many"
                self.by_pmi.setdefault(c["pmi"], collections.Counter())[label] += 1
        for r in READINGS:
            b = rec["tests"][TEST[r]]
            self.status[r][b["status"]] += 1
            fu = self.funnel[r]
            fu["combinations"] += b["targets_scanned"]
            if b["status"] in ("not eligible", "capped"):             # the patterns the probe was made for
                continue
            fu["eligible"] += 1
            if b["target"] is None:
                continue
            fu["with_target"] += 1
            self.blocks[r].append(b)
            if b["held_out"]["families"] >= self.params["probe_min_held_out"]:
                fu["testable"] += 1
            if b["status"] in ("not confirmed", "admitted"):
                fu["tested"] += 1
            if b["status"] == "admitted":
                fu["admitted"] += 1
                if r == "plain":
                    self.echo[b["echo_label"]] += 1

    def strongest(self, k: int) -> dict:
        """Every cut that reaches the pmi of the k-th strongest — many cuts share a pmi, so no order among them is needed
        —, by class; with fewer than k cuts all of them, the pmi the smallest."""
        values = sorted(self.by_pmi, reverse=True)
        seen, at = 0, None
        for v in values:
            seen += sum(self.by_pmi[v].values())
            at = v
            if seen >= k:
                break
        got = collections.Counter()
        for v in values:
            if at is None or v < at:
                break
            got.update(self.by_pmi[v])
        return {"pmi": at, "cuts": sum(got.values()), **{w: got.get(w, 0) for w in ("one", "apart_derived_rule", "apart", "mixed")}}

    def result(self, units: int) -> dict:
        top = {str(k): self.strongest(k) for k in (100, 500)}
        probe = {}
        for r in READINGS:
            grid = sensitivity(self.blocks[r], self.params)
            here = next(g for g in grid if g["margin"] == self.params["margin"] and g["level"] == self.params["level"])
            fu = self.funnel[r]
            probe[r] = {"funnel": {"patterns": self.patterns, "eligible": fu["eligible"], "with_target": fu["with_target"],
                                   "testable": fu["testable"], "tested": fu["tested"], "admitted": fu["admitted"],
                                   "luck": here["luck"], "combinations": fu["combinations"]},
                        "statuses": {s: self.status[r].get(s, 0) for s in STATUS},
                        "sensitivity": grid}
        probe["plain"]["admitted_by_echo"] = {w: self.echo.get(w, 0) for w in ("echo", "mixed", "free")}
        return {"units": units, "patterns": self.patterns,
                "cuts": {"all": self.cuts["all"], "scored": self.cuts["scored"], "not_scored": self.cuts["not_scored"],
                         "by_where": self.where,
                         "by_association": {a: self.association.get(a, 0) for a in ("positive", "negative", "none")},
                         "finite_lo": self.cuts["finite_lo"], "exclusion": self.cuts["exclusion"]},
                "strongest": {"among": self.cuts["strong_pool"], **top},
                "probe": probe}


class Rows:
    """What the page shows, read off the records one by one — as ``run`` writes them, or as ``resummarize`` reads them
    back — so that both give the same page."""

    def __init__(self):
        self.views: dict[str, dict] = {}

    def of(self, view: str) -> dict:
        return self.views.setdefault(view, {"apart": [], "raw": [], "plain": [], "free": [], "free_note": [],
                                            "loose": [], "any": [], "exclusion": []})

    @staticmethod
    def _keep(lst: list, item: tuple, n: int):
        if len(lst) < n or item[0] < lst[-1][0]:
            bisect.insort(lst, item)
            del lst[n:]

    def add(self, view: str, rec: dict):
        v = self.of(view)
        atoms = rec["pattern"]["atoms"]
        text = P.SEP.join(atoms)
        n = rec["support"]["families"]
        derived = bool(rec["evidence"]["derived_rule"])
        example = rec["matches"][0]["text"] if rec["matches"] else ""
        lean = not derived and rec["pattern"]["match_class"]["is_largest"]
        best = None
        for c in rec["cuts"]:
            if not c["scored"]:
                continue
            key = rank_key(c["interval"][0], c["pmi"], n, (text, c["a"]["pattern"], c["b"]["pattern"], c["a"]["atoms"]))
            raw = len(v["raw"]) < 10 or key < v["raw"][-1][0]
            apart = lean and best is None and c["where"] == "apart"     # the cuts are stored best first
            if not (raw or apart):
                continue
            row = {"id": rec["id"], "source": rec["source"], "n": n, "h": rec["support"]["held_out"]["families"],
                   "na": c["a"]["families"], "nb": c["b"]["families"], "pmi": c["pmi"], "within": c["pmi_within"],
                   "interval": c["interval"],
                   "cut": S.pretty([atoms[i] for i in c["a"]["atoms"]]) + " ‖ " + S.pretty([atoms[i] for i in c["b"]["atoms"]]),
                   "shared": c["shared"], "where": c["where"], "derived": derived, "text": example}
            if raw:
                self._keep(v["raw"], (key, row), 10)
            if apart:
                best = (key, row)
        if best:
            self._keep(v["apart"], best, 25)
        tests = rec["tests"]
        pl, fr = tests[TEST["plain"]], tests[TEST["free"]]
        short = {"id": rec["id"], "pattern": text, "atoms": atoms, "pack": rec["pattern"]["pack"],
                 "not_executable": rec["pattern"]["not_executable"], "text": example}
        if pl["status"] == "admitted":
            v["plain"].append({**short, "test": pl})
        if fr["status"] == "admitted":
            v["free"].append({**short, "test": fr})
        if fr["status"] == "not confirmed":                 # by the mining tail, the smallest first, then the larger gain
            self._keep(v["free_note"], ((fr["mining"]["tail"], -fr["mining"]["gain"], rec["id"]), {**short, "test": fr}), 15)

    def add_pair(self, view: str, pr: dict):
        v = self.of(view)
        sup = pr["support"]
        key = rank_key(pr["interval"][0], pr["pmi"], sup["families"], (pr["a"], pr["b"]))
        if sup["families"] and not (sup["bound"] or sup["one_instance"] or sup["derived_rule"]):
            self._keep(v["loose"], (key, pr), 20)
        self._keep(v["any"], (key, pr), 10)
        if pr["exclusion"]:            # the most surely excluded first: the upper bound, minus infinity first; then those that
            hi = pr["interval"][1]       # chance within datasets expects together, then those chance expects over the share
            self._keep(v["exclusion"], ((hi is not None, hi if hi is not None else 0.0, -sup["expected_within"], -sup["expected"],
                                         pr["a"], pr["b"]), pr), 20)


# ------------------------------------------------------------------------------------------------ run, page

def _out(name: str) -> str:
    return os.path.join(RUNS, name, OUT)


def pattern_params(name: str) -> dict:
    """The miner's parameters: those of the run's §5.1 report when there is one."""
    path = os.path.join(RUNS, name, S.REPORT)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            return P.params_of(**json.load(fh)["params"])
    return P.params_of()


def run_key(name: str) -> dict | None:
    """The key dials the run was lifted with (the first line of its ``lifted.jsonl``), as ``patterns`` reads them."""
    path = os.path.join(RUNS, name, "lifted.jsonl")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        first = fh.readline()
    return json.loads(first).get("key") if first.strip() else None


def sources_of(name: str, view: str) -> dict | None:
    """§5.1's id of each pattern of the view, when the run has its records: only the id and the atoms of each line are
    decoded (the shape view's file is large)."""
    path = os.path.join(RUNS, name, f"patterns.{view}.jsonl")
    if not os.path.exists(path):
        return None
    dec, out = json.JSONDecoder(), {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            i, j = line.find('"id": '), line.find('"atoms": ')
            if i < 0 or j < 0:
                c = json.loads(line)
                out[P.SEP.join(c["pattern"]["atoms"])] = c["id"]
                continue
            out[P.SEP.join(dec.raw_decode(line, j + 9)[0])] = dec.raw_decode(line, i + 6)[0]
    return out


def run(name: str, params: dict | None = None, key: dict | None = None, graphs: list[dict] | None = None,
        write: bool = True, log=print) -> dict:
    """The step on run ``name``, one view at a time. With ``write`` the records go to their files as they are made and
    the result holds the counts; without it the result also holds each view's ``records`` and ``pairs``."""
    params = params_of(**(params or {}))
    out_dir = os.path.join(RUNS, name)
    t0 = time.time()
    pparams = pattern_params(name)
    if key is None:
        key = run_key(name)
    if graphs is None:
        graphs = A.read_graphs(os.path.join(out_dir, "graphs.jsonl"))
    corpus = P.Corpus(graphs, key, pparams["exclude_heads"])
    shares: dict[str, set] = collections.defaultdict(set)
    for g in corpus.graphs:
        shares[g.get("role") or "?"].add(g.get("family") or g["id"])
    held, mining = family_datasets(corpus.sentences[P.VIEWS[0]], pparams["support_role"])   # raises on a mixed family
    datasets = {d: {"mining": sum(1 for x in mining.values() if x == d), "held_out": sum(1 for x in held.values() if x == d)}
                for d in sorted(set(mining.values()) | set(held.values()))}
    result = {"params": params, "patterns": pparams, "key": corpus.key,
              "corpus": {"sentences": len(corpus.graphs), "families": {r: len(f) for r, f in sorted(shares.items())},
                         "datasets": datasets},
              "null": "in the record files a pmi or an interval end of minus infinity (a pair absent from a resample, or never "
                      "together) is written null",
              "seconds": {}, "views": {}}
    rows = Rows()
    kept: dict[str, dict] = {}
    if write:
        os.makedirs(_out(name), exist_ok=True)
    for view in params["views"]:
        t = time.time()
        step = Step(name, corpus, view, params, pparams, log)
        log(f"  {view}: {len(step.stats):,} patterns mined in {step.seconds['collect']:.1f} s")
        sources = sources_of(name, view)
        order = step.order()
        _, mc = step.match_classes(order)
        counts = Counts(params)
        records, pair_records = [], []
        fh = open(os.path.join(_out(name), f"packs.{view}.jsonl"), "w", encoding="utf-8") if write else None
        try:
            for number, u in enumerate(order, 1):
                line = json.dumps(step.record(number, u, mc, sources), ensure_ascii=False)
                if fh:
                    fh.write(line + "\n")
                rec = json.loads(line)                          # what the file holds: the page reads the same either way
                rows.add(view, rec)
                counts.add(rec)
                if not write:
                    records.append(rec)
        finally:
            if fh:
                fh.close()
        pairs, pair_counts = step.sentence_pairs()
        if write:
            CD.write(pairs, os.path.join(_out(name), f"sentence_pairs.{view}.jsonl"))
        for pr in pairs:
            rows.add_pair(view, json.loads(json.dumps(pr, ensure_ascii=False)))
        if not write:
            pair_records = pairs
        res = counts.result(sum(1 for u in step.V.single.values() if u.n))
        res["cuts"]["positive_not_within"] = step.positive_not_within
        res["sentence_pairs"] = pair_counts
        res["miner"] = step.miner
        res["N"], res["N_held"] = step.V.N, step.V.N_held
        result["views"][view] = res
        sec = {k: round(v, 1) for k, v in step.seconds.items()}
        sec["total"] = round(time.time() - t, 1)
        result["seconds"][view] = sec
        if not write:
            kept[view] = {"records": records, "pairs": pair_records}
        log(f"  {view}: {res['cuts']['scored']:,} bound pairs scored, {pair_counts['recorded']:,} sentence pairs recorded; "
            f"probe admitted {res['probe']['plain']['funnel']['admitted']} (plain) / {res['probe']['free']['funnel']['admitted']} "
            f"(echo-free); {step.probe.built:,} co-presence tables built; recorded parts whose counts the echo-free union "
            f"changed: {dict(step.probe.union_changed)} — {sec}")
        del step, counts, records
    result["seconds"]["total"] = round(time.time() - t0, 1)
    page = summary(name, result, rows)
    if write:
        with open(os.path.join(out_dir, REPORT), "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1, ensure_ascii=False)
        with open(os.path.join(out_dir, PAGE), "w", encoding="utf-8") as fh:
            fh.write(page)
    result["page"] = page
    for view, k in kept.items():
        result["views"][view].update(k)
    return result


def resummarize(name: str) -> str:
    """The page written again from the run's files (``mutual_information.report.json`` and the record files), without
    mining: for a change in how the page reads."""
    out_dir = os.path.join(RUNS, name)
    with open(os.path.join(out_dir, REPORT), encoding="utf-8") as fh:
        result = json.load(fh)
    rows = Rows()
    for view in result["views"]:
        with open(os.path.join(_out(name), f"packs.{view}.jsonl"), encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rows.add(view, json.loads(line))
        with open(os.path.join(_out(name), f"sentence_pairs.{view}.jsonl"), encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rows.add_pair(view, json.loads(line))
    text = summary(name, result, rows)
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
        params = params_of(views=views, bootstrap=args.bootstrap, seed=args.seed, level=args.level, margin=args.margin,
                           probe_min_families=args.probe_min_families, probe_min_held_out=args.probe_min_held_out,
                           min_target_families=args.min_target_families, exclusion_expected=args.exclusion_expected, keep=args.keep)
    except ValueError as e:
        print(f"mutual_information: {e}", file=sys.stderr)
        return 2
    print(f"mutual information of run `{args.run}` — parameters {json.dumps(params)}")
    res = run(args.run, params)
    for view, v in res["views"].items():
        pr = v["probe"]
        print(f"- {view}: {v['patterns']:,} patterns, {v['cuts']['scored']:,} bound pairs scored, "
              f"{v['sentence_pairs']['recorded']:,} sentence pairs recorded; the probe: plain {pr['plain']['funnel']['tested']} tested, "
              f"{pr['plain']['funnel']['admitted']} admitted; echo-free {pr['free']['funnel']['tested']} tested, "
              f"{pr['free']['funnel']['admitted']} admitted")
    print(f"→ fusenf/runs/{args.run}/{OUT}/, {REPORT}, {PAGE} in {res['seconds']['total']} s")
    return 0


# --------------------------------------------------------------------------------------------------- the page

def _f(x: float | None, d: int = 2) -> str:
    """A pmi or an interval end: ``None`` is minus infinity there."""
    return "−∞" if x is None else f"{x:.{d}f}"


def _v(x: float | None, d: int = 2) -> str:
    """A value that may not have been computed: "—" then."""
    return "—" if x is None else f"{x:.{d}f}"


def _g(x: float | None) -> str:
    """A tail or a luck, two significant digits."""
    return "—" if x is None else f"{x:.2g}"


def _iv(iv) -> str:
    return "—" if iv is None else f"[{_f(iv[0])}, {_f(iv[1])}]"


def _cell(text: str | None, n: int = 80) -> str:
    return (text or "").replace("|", "/").replace("\n", " ")[:n]


def _times(p: float | None) -> str:
    return "—" if p is None else f"{2 ** p:.1f}×"


def _unit(u: str) -> str:
    return f"`{S.pretty([u])}`"


def _rate(x: dict | None) -> str:
    if not x or x.get("rate") is None:
        return "—"
    return f"{x['rate']:.2f} ({x['with_target']}/{x['families']})"


def _best_part(share: dict | None) -> dict | None:
    """The part with the largest standard rate, then more families, then the smaller part."""
    if not share or not share["parts"] or share["gain"] is None:
        return None
    return min(share["parts"], key=lambda q: (-(q["standard"] if q["standard"] is not None else -1.0), -q["families"], q["part"]))


def _standard(q: dict | None) -> str:
    """A best part's cell: its standard rate, marked so, beside its counts over the whole share — not a rate of them."""
    if not q or q.get("standard") is None:
        return "—"
    return f"{q['standard']:.2f} std · {q['with_target']}/{q['families']}"


def _label(row: dict) -> str:
    return row["where"] + (", derived rule" if row["derived"] else "")


def _datasets(ds: dict, role: str) -> str:
    if not ds:
        return "no dataset"
    return (f"{len(ds)} dataset{'s' if len(ds) > 1 else ''}: "
            + "; ".join(f"`{d}` with {x['mining']:,} `{role}` families and {x['held_out']:,} held out" for d, x in ds.items()))


def _within_paragraph(result: dict, views: list[str]) -> str:
    ds = result["corpus"].get("datasets") or {}
    if len(ds) <= 1:
        return (f"The corpus has one dataset{f' (`{next(iter(ds))}`)' if ds else ''}: the score against the chance within datasets "
                "(*within*) equals the score.")
    n = sum(x["mining"] for x in ds.values())
    names = ", ".join(f"`{d}` with {x['mining']:,} mining families" for d, x in ds.items())
    bits = ", ".join(f"{math.log2(n / x['mining']):.2f} for `{d}`" for d, x in ds.items() if x["mining"])
    clauses = "; ".join(f"{result['views'][v]['cuts']['positive_not_within']:,} of the {result['views'][v]['cuts']['by_association']['positive']:,} "
                        f"positive bound pairs of the {v} view are not above it" for v in views)
    return (f"The corpus mixes {len(ds)} datasets ({names}). Two units typical of one dataset stand together above the chance of "
            f"the whole share for that reason alone — by at most log2(N / N_d) bits: {bits} — and two units of different datasets "
            "stay apart. Every score therefore has the score against the chance WITHIN datasets beside it (*within*): the families "
            f"expected together when each dataset is taken on its own, added up. {clauses}.")


_CUT_HEAD = ["| id | source | mining families | held-out families | part families | pmi | within | interval | times chance "
             "| the cut: part a ‖ part b | shared | an example |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]


def _cut_row(r: dict, label: bool = False) -> str:
    lead = f" {_label(r)} |" if label else ""
    return (f"| {r['id']} |{lead} {r['source'] or '—'} | {r['n']} | {r['h']} | {r['na']} · {r['nb']} | {_f(r['pmi'])} | {_v(r['within'])} "
            f"| {_iv(r['interval'])} | {_times(r['pmi'])} | `{r['cut']}` | {', '.join(r['shared']) or '—'} | {_cell(r['text'])} |")


def _probe_cells(t: dict) -> str:
    m, h = t["mining"], t["held_out"]
    ub = t["unbound"]
    unb = (f"mining {ub['mining']['with_target']}/{ub['mining']['families']} · held out {ub['held_out']['with_target']}/"
           f"{ub['held_out']['families']}" if ub else "—")
    return (f"{_rate(m)} | {_standard(_best_part(m))} | {_rate(h)} | {_standard(_best_part(h))} | {_v(m['gain'])} | {_g(m['tail'])} "
            f"| {_v(h['gain'])} | {_g(h['tail'])} | {_g(h['luck'])} | {unb} | {t['atoms_saved']['mining']} · {t['atoms_saved']['held_out']}")


_PROBE_HEAD = ("| id | pattern | target | pattern, mining | best part, mining | pattern, held out | best part, held out | gain, mining "
               "| tail, mining | gain, held out | tail, held out | luck | unbound: with target / families | atoms saved: mining · held out |")


def _by_tail(share: str):
    """The order of a probe table: the share's tail, the smallest first, then the larger gain, then the id."""
    return lambda x: (x["test"][share]["tail"], -x["test"][share]["gain"], x["id"])


def _funnel_table(result: dict) -> list[str]:
    views = list(result["views"])
    head = ["| | " + " | ".join(f"{v}, {'plain' if r == 'plain' else 'echo-free'}" for v in views for r in READINGS) + " |",
            "|---|" + "---|" * (2 * len(views))]
    rows = [("patterns", "patterns"), ("eligible", "eligible"), ("with a target (the loosest setting)", "with_target"),
            ("testable: with a target, enough held-out families", "testable"), ("tested: the target passes on the mining share", "tested"),
            ("admitted", "admitted"), ("expected to pass by luck", "luck"), ("(pattern, target) combinations looked at", "combinations")]
    out = list(head)
    for title, k in rows:
        cells = []
        for v in views:
            for r in READINGS:
                x = result["views"][v]["probe"][r]["funnel"][k]
                cells.append(f"{x:.3f}" if k == "luck" else f"{x:,}")
        out.append(f"| {title} | " + " | ".join(cells) + " |")
    for s in STATUS:
        cells = [result["views"][v]["probe"][r]["statuses"][s] for v in views for r in READINGS]
        if s == "capped" and not any(cells):
            continue
        out.append(f"| status `{s}` | " + " | ".join(f"{x:,}" for x in cells) + " |")
    return out


def _grid_table(result: dict, reading: str) -> list[str]:
    views = list(result["views"])
    out = ["| margin | level | " + " | ".join(f"{v}: tested | {v}: admitted | {v}: luck" for v in views) + " |",
           "|---|---|" + "---|---|---|" * len(views)]
    grids = {v: result["views"][v]["probe"][reading]["sensitivity"] for v in views}
    first = grids[views[0]] if views else []
    for i, g in enumerate(first):
        mark = " **(the run's)**" if g["margin"] == result["params"]["margin"] and g["level"] == result["params"]["level"] else ""
        cells = " | ".join(f"{grids[v][i]['tested']} | {grids[v][i]['admitted']} | {grids[v][i]['luck']:.3f}" for v in views)
        out.append(f"| {g['margin']:.2f} | {g['level']:.2f}{mark} | {cells} |")
    return out


def _pair_row(pr: dict, exclusion: bool = False) -> str:
    s = pr["support"]
    within_ = f" {s['expected_within']:.1f} |" if exclusion else ""
    tail = ""
    if exclusion:
        ex = pr["examples"][0] if pr["examples"] else None
        tail = f" {_cell(ex['a']['text'], 60) + ' / ' + _cell(ex['b']['text'], 60) if ex else '—'} |"
    # never together: minus infinity within datasets too, unless the datasets expect nothing together (then undefined)
    inside = _f(None) if pr["pmi_within"] is None and s["expected_within"] > 0 else _v(pr["pmi_within"])
    return (f"| {pr['id']} | {_unit(pr['a'])} | {_unit(pr['b'])} | {s['a']} · {s['b']} | {s['expected']:.1f} |{within_} {s['families']} "
            f"| {s['across']} | {s['bound']} | {s['one_instance']} | {s['derived_rule']} | {_f(pr['pmi'])} | {inside} "
            f"| {_iv(pr['interval'])} |{tail}")


_PAIR_HEAD = ["| id | a | b | families of a · b | expected | together | across | bound | one instance | derived rule | pmi | within "
              "| interval |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
_EXCLUSION_HEAD = ["| id | a | b | families of a · b | expected | expected within | together | across | bound | one instance "
                   "| derived rule | pmi | within | interval | an example: a / b |",
                   "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]


def summary(name: str, result: dict, rows: Rows) -> str:
    params, pparams, key = result["params"], result["patterns"], result["key"]
    role = pparams["support_role"]
    cp = result["corpus"]
    n_role = cp["families"].get(role, 0)
    n_held = sum(n for r, n in cp["families"].items() if r != role)
    views = list(result["views"])
    derived = list(pparams.get("derived_rule_templates") or [])
    rule = (" / ".join(derived) + " rule") if derived else "derived rule"
    lines = [f"# Mutual information of run `{name}` — {time.strftime('%Y-%m-%d %H:%M')}", "",
             "§5.3: which two units — frequent connected patterns (§5.1) and single lifted atoms — stand together in one sentence "
             "more often than chance puts them together, counted once a family and scored by pointwise mutual information with a "
             "family-bootstrap interval; where the two come from is a label, never a filter. A frequent pattern is admitted as a "
             "PACK, a named conjunction, only when on held-out families it predicts a further atom of its sentence better than "
             "every part of every cut does. Every row is a CANDIDATE with its evidence, not a finding.", "",
             f"- key dials: `{json.dumps({k: v for k, v in key.items() if k != 'shape'})}`",
             f"- parameters: `{json.dumps(params)}`; the miner's: `{json.dumps(pparams)}`",
             f"- corpus: {cp['sentences']:,} sentences in {sum(cp['families'].values()):,} families ({cp['families']}), of "
             f"{_datasets(cp.get('datasets') or {}, role)}. The {n_role:,} families of the `{role}` share score every pair and "
             f"choose each pattern's target; the other {n_held:,} are held out: they are counted beside the scores and they test "
             "the targets.",
             f"- time (s): {result['seconds']}", ""]

    lines += ["## The result", ""]
    for v in views:
        r = result["views"][v]
        st = r["strongest"]["100"]
        pp, pf = r["probe"]["plain"]["funnel"], r["probe"]["free"]["funnel"]
        lines.append(f"**{v}**: {r['cuts']['scored']:,} bound pairs scored, the cuts of {r['patterns']:,} patterns, and "
                     f"{r['sentence_pairs']['recorded']:,} sentence pairs recorded. Of the {st['cuts']:,} bound pairs that reach the pmi "
                     f"of the 100th strongest ({_v(st['pmi'])}; patterns in at least {params['probe_min_families']} mining families), "
                     f"{st['one']:,} have two parts that share a template instance, {st['apart_derived_rule']:,} join different "
                     f"instances through a {rule}, {st['apart']:,} join different instances without one and {st['mixed']:,} are "
                     f"mixed. The residual probe — its test exact and made within "
                     f"datasets — tested {pp['tested']:,} patterns in the plain reading and admitted {pp['admitted']:,}, against "
                     f"{pp['luck']:.2f} expected by luck; in the echo-free reading it tested {pf['tested']:,} and admitted "
                     f"{pf['admitted']:,}, against {pf['luck']:.2f} expected by luck.")
        lines.append("")

    lines += ["## How many", "",
              f"| view | units | patterns | bound pairs | from one template instance | different instances, through a {rule} "
              f"| different instances, without one | mixed | positive | negative | exclusion |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v in views:
        r = result["views"][v]
        c, w = r["cuts"], r["cuts"]["by_where"]
        lines.append(f"| {v} | {r['units']:,} | {r['patterns']:,} | {c['all']:,} | {sum(w['one'].values()):,} | {w['apart']['derived_rule']:,} "
                     f"| **{w['apart']['no_derived_rule']:,}** | {sum(w['mixed'].values()):,} | {c['by_association']['positive']:,} "
                     f"| {c['by_association']['negative']:,} | {c['exclusion']:,} |")
    lines += ["", f"The strongest bound pairs by pmi, among those of patterns in at least {params['probe_min_families']} mining families, "
              "in the classes of the table above — every pair that reaches the pmi of that place, since many pairs share a pmi:", "",
              f"| view | place | pmi of that place | pairs that reach it | from one template instance | different instances, through a "
              f"{rule} | different instances, without one | mixed |",
              "|---|---|---|---|---|---|---|---|"]
    for v in views:
        for k in ("100", "500"):
            s = result["views"][v]["strongest"][k]
            lines.append(f"| {v} | {k} | {_v(s['pmi'])} | {s['cuts']:,} | {s['one']:,} | {s['apart_derived_rule']:,} | {s['apart']:,} "
                         f"| {s['mixed']:,} |")
    lines += ["", _within_paragraph(result, views)]
    unscored = {v: result["views"][v]["cuts"]["not_scored"] for v in views if result["views"][v]["cuts"]["not_scored"]}
    lines += ["", "What each column counts:", "",
              f"- *units*: the different single lifted atoms of the `{role}` share, each renamed on its own (`Agent($e1,$x1)`).",
              f"- *patterns*: §5.1's frequent connected patterns, mined again here (at least {pparams['min_families']} `{role}` families); "
              f"one record each in `{OUT}/packs.<view>.jsonl`.",
              "- *bound pairs*: every way of cutting a pattern into two connected parts, each cut once. The two parts share the "
              "variables the cut goes through: that is the pair's alignment, and why such a pair is BOUND. Two connected units that "
              "share a variable make a connected pattern, so the cuts of the patterns are all the bound pairs up to the largest "
              "pattern.",
              f"- *from one template instance*: in every `{role}` match some atom of one part and some atom of the other were emitted "
              "by one template instance of the parse (an event's class and its agent from one `activity` instance). Such a pair "
              "recurs because the template does.",
              f"- *different instances, through a {rule}*: the two parts never come from one instance, but the pattern uses the rule "
              f"the `{' / '.join(derived) or 'derived'}` template derives from other instances' atoms — it says again of each member "
              "what is said of the group, so the pair restates the parse.",
              "- ***different instances, without one***: the pairs the text puts together — read these first.",
              "- *mixed*: one instance in some matches, different instances in others.",
              "- *positive* / *negative*: the sign of the pmi; *exclusion*: a bound pair whose whole interval lies below zero. Chance "
              "here is the two parts standing anywhere in a family; a binding is a narrower event than that, so two widespread "
              "parts are easily below it.",
              "- Every one of these is a label on the records. Nothing is dropped."]
    if unscored:
        lines.append(f"- Not scored (a part in neither table, possible under `max_variables` or a capped sentence): {unscored}.")
    lines.append("")
    for v in views:
        capped = sorted({s for lv in result["views"][v]["miner"]["levels"] for s in lv["capped_sentences"]})
        hidden = result["views"][v]["probe"]["free"]["statuses"].get("capped", 0)
        said = (f" {hidden:,} {'pattern has' if hidden == 1 else 'patterns have'} a part that these sentences hide where the pattern "
                f"stands: the probe is not made for {'it' if hidden == 1 else 'them'} (status `capped`).") if hidden else ""
        if capped:
            lines += [f"CAPPED ({v}): {len(capped)} sentences reached the limit of {pparams['max_embeddings']:,} atom sets at one size; "
                      f"their counts are a lower bound.{said}", ""]

    for v in views:
        rv = rows.of(v)
        lines += [f"## The strongest pairs: {v}", "",
                  f"### Different template instances, without a {rule}", "",
                  f"The bound pairs whose parts never come from one template instance, in patterns that use no {rule} and are the "
                  "largest of their match class (the patterns with exactly these mining sentences), ranked by the interval's lower "
                  "bound — at most one row a pattern, its best such cut.", ""]
        if rv["apart"]:
            lines += _CUT_HEAD + [_cut_row(r) for _, r in rv["apart"]] + [""]
        else:
            lines += ["(none)", ""]
        lines += ["### The raw top 10", "",
                  "The ten strongest bound pairs of any label, to show what leads without the labels.", "",
                  "| id | label | source | mining families | held-out families | part families | pmi | within | interval | times chance "
                  "| the cut: part a ‖ part b | shared | an example |",
                  "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        lines += [_cut_row(r, label=True) for _, r in rv["raw"]] + [""]

    lines += ["## The residual probe", "",
              f"A pattern is ELIGIBLE with at least {params['probe_min_families']} mining families and a bound pair of positive pmi. Its "
              f"TARGET is one further single atom of its sentences, chosen on the `{role}` share; it is written in its own variables "
              "— some such atom of the sentence, bound to the pattern's things or not. The pattern's rate — the share of its "
              "families where the target stands in a sentence with it — is held against EVERY part of every cut, in two ways: its GAIN "
              "over the part's rate, the part taken in the pattern's own mix of datasets, must reach the margin "
              f"({params['margin']}); and were its families a random draw of the part's families, made inside each dataset, as many "
              f"with the target must come up with a chance — the TAIL — of at most {float(alpha_of(params['level'])):g} (half of "
              f"1 − {params['level']}). Among the atoms that pass this rule the one with the smallest tail is the target, then the "
              f"larger gain, and the same test is made once on the held-out share (at least {params['probe_min_held_out']} "
              "families). Where no atom passes it, the best atom under the loosest setting of the grid is recorded all the same, so "
              "that the grid below can show what a looser setting would test. LUCK is the chance that the pattern's held-out "
              "families, drawn at random from those of its best part, pass all the same.", "",
              "Two READINGS. In the PLAIN one any further atom counts. In the ECHO-FREE one an atom of the target counts only when "
              f"it is not of a {rule} and comes from another template instance than what it is counted with — than every atom of a "
              "pattern's first embedding; for a single atom, than some atom of that unit in the sentence. Otherwise the pattern "
              "predicts what the representation derives from it. There a part counts the target "
              "wherever the pattern does — a target atom free of the pattern's atoms is free of the part's atoms among them. A "
              "record's status follows the echo-free reading.", ""]
    lines += _funnel_table(result) + [""]
    lines += ["- *with a target*: an atom passes the loosest setting of the grid on the mining share; *testable*: and the pattern "
              f"has at least {params['probe_min_held_out']} held-out families; *tested*: and its target passes the run's own setting "
              "on the mining share; *admitted*: and on the held-out share. A status of `no target` includes a target that passes "
              "only a looser setting.", ""]
    for reading, title in (("plain", "plain reading"), ("free", "echo-free reading")):
        lines += [f"### Sensitivity, {title}", "",
                  "Every pattern's target kept as chosen: how many are tested and admitted, and how many would pass by luck, "
                  "under each setting. A run at another setting would choose its own targets: outside this run's own setting a cell "
                  "says what these targets would do there, not what that run would find.", ""] + _grid_table(result, reading) + [""]

    lines += ["### Admitted in the plain reading", "",
              "The patterns the plain reading admits, by the held-out tail, the smallest first, then the larger gain (15 rows a "
              "view), each target with its ECHO label: `echo` — every family's target atom is of a derived rule or of one of the "
              "pattern's own template instances; `free` — in every family an atom of it is free of the pattern; `mixed` — in some. "
              "The standard rate of the best part (std) stands beside the part's counts over the whole share.", ""]
    for v in views:
        rv = rows.of(v)
        by = result["views"][v]["probe"]["plain"]["admitted_by_echo"]
        lines += [f"**{v}**: {sum(by.values())} admitted — by echo label: echo {by['echo']}, mixed {by['mixed']}, free {by['free']}", ""]
        plain = sorted(rv["plain"], key=_by_tail("held_out"))[:15]
        if plain:
            lines += ["| id | pattern | target | echo | free · derived · instance (mining families) | pattern, held out "
                      "| best part, held out | tail, held out |",
                      "|---|---|---|---|---|---|---|---|"]
            for x in plain:
                t = x["test"]
                e = t["echo"]
                lines.append(f"| {x['id']} | `{S.pretty(x['atoms'])}` | {_unit(t['target'])} | {t['echo_label']} "
                             f"| {e['free']} · {e['derived']} · {e['instance']} | {_rate(t['held_out'])} "
                             f"| {_standard(_best_part(t['held_out']))} | {_g(t['held_out']['tail'])} |")
            lines.append("")

    lines += ["### Admitted in the echo-free reading", "",
              "Every pattern the echo-free reading admits, by the held-out tail, with its target, the rates of the pattern on each "
              "share (the families with the target / the families) and the standard rate of its best part (std) beside the part's "
              "counts over the whole share, gain, tail, luck, what a reader that sees the two parts of the first cut with different parts without "
              "their binding would find (unbound), and the atoms a pack would save (one replacement a sentence: the size less one).", ""]
    for v in views:
        rv = rows.of(v)
        free = sorted(rv["free"], key=_by_tail("held_out"))
        lines += [f"**{v}**: {len(free)} admitted", ""]
        if free:
            lines += [_PROBE_HEAD, "|" + "---|" * 14]
            for x in free:
                lines.append(f"| {x['id']} | `{S.pretty(x['atoms'])}` | {_unit(x['test']['target'])} | {_probe_cells(x['test'])} |")
            lines.append("")
            packs = [x for x in free if x["pack"]]
            if packs:
                lines += ["The packs as rules — printed, never loaded: no engine runs in this step and no rule is loaded anywhere.", "", "```"]
                for x in packs:
                    lines += [x["pack"]["fold"], x["pack"]["unfold"]]
                lines += ["```", ""]
            rest = [x for x in free if not x["pack"]]
            if rest:
                lines += ["Not written as rules: " + "; ".join(f"{x['id']} ({x['not_executable']})" for x in rest) + ".", ""]

    lines += ["### A pack as a rule", "",
              "A pack is written as two rules: the conjunction FOLDED into one pack atom that carries every variable of the pattern, "
              "and the pack atom UNFOLDED into the conjunction again; both with the truth value of a mined rule. They are printed and "
              "never loaded: no engine runs in this step. Only a pattern of plain asserted atoms is written so.", ""]
    shown = next((x for v in views for _, x in rows.of(v)["free_note"] if x["pack"]), None)
    if any(x["pack"] for v in views for x in rows.of(v)["free"]):
        lines += ["The rules of the admitted packs stand under their tables above.", ""]
    elif shown:
        lines += [f"No admitted pattern is of plain asserted atoms. To show the form, the rules of {shown['id']}, "
                  f"`{S.pretty(shown['atoms'])}` — tested and NOT confirmed:", "", "```", shown["pack"]["fold"], shown["pack"]["unfold"],
                  "```", ""]
    else:
        lines += ["(no tested pattern is of plain asserted atoms)", ""]

    lines += ["### Tested and not confirmed, echo-free reading", "",
              "Patterns whose target passes on the mining share and fails on the held-out share, by the mining tail, the smallest "
              "first, then the larger gain (15 rows a view); the standard rate of the best part (std) beside the part's counts over "
              "the whole share.", ""]
    for v in views:
        rv = rows.of(v)
        lines += [f"**{v}**", ""]
        if rv["free_note"]:
            lines += [_PROBE_HEAD, "|" + "---|" * 14]
            for _, x in rv["free_note"]:
                lines.append(f"| {x['id']} | `{S.pretty(x['atoms'])}` | {_unit(x['test']['target'])} | {_probe_cells(x['test'])} |")
            lines.append("")
        else:
            lines += ["(none)", ""]

    lines += ["### What a pack predicts", "",
              "The echo-free admissions as plain rows. Each is a ONE-WAY statement about this corpus — where the pattern stands, the "
              "target tends to stand in the same sentence —, printed with its measured held-out rate and never loaded. The target's "
              "variables are its own, not the pattern's: a row says that such an atom stands in the sentence, not which things it "
              "holds.", ""]
    for v in views:
        free = sorted(rows.of(v)["free"], key=_by_tail("held_out"))
        lines += [f"**{v}**", ""]
        lines += [f"- `{S.pretty(x['atoms'])}` ⇒ `{S.pretty([x['test']['target']])}`: {x['test']['held_out']['rate']:.2f} "
                  f"({x['test']['held_out']['with_target']} of {x['test']['held_out']['families']} held-out families)" for x in free] or ["(none)"]
        lines.append("")

    lines += ["## Same sentence, not bound", "",
              "Sentence pairs: two single atoms in one sentence, counted once a family, scored like the bound pairs. The first table "
              "shows the pairs that share no variable, that no template instance emits together and that no " + rule + " restates, "
              "in any family: two statements of one sentence that only the text puts together.", ""]
    for v in views:
        rv = rows.of(v)
        sp = result["views"][v]["sentence_pairs"]
        bl = sp["by_label"]
        lines += [f"**{v}**: {sp['together']:,} pairs meet in a `{role}` sentence, {sp['in_min_families']:,} of them in at least "
                  f"{pparams['min_families']} families: {bl['bound']:,} bound in some family, {bl['one_instance']:,} from one template "
                  f"instance in some, {bl['derived_rule']:,} with one of the two only as the atom of a {rule} in some, "
                  f"**{bl['none']:,} with none of the three**; {sp['recorded']:,} recorded.", ""]
        if rv["loose"]:
            lines += _PAIR_HEAD + [_pair_row(pr) for _, pr in rv["loose"]] + [""]
        lines += ["The 10 strongest of any kind:", ""] + _PAIR_HEAD + [_pair_row(pr) for _, pr in rv["any"]] + [""]

    lines += ["## Exclusion candidates", "",
              f"Pairs of single atoms that chance would put together in at least {params['exclusion_expected']} `{role}` families "
              "(*expected*) and whose whole interval lies below zero — never together in a sentence, or rarely —, by the interval's "
              "upper bound (the end nearest to zero), then by the families expected together within datasets. "
              "*across*: families that hold both, never in one sentence; the example is two sentences of one such family.", ""]
    for v in views:
        rv = rows.of(v)
        sp = result["views"][v]["sentence_pairs"]
        lines += [f"**{v}**: {sp['exclusion']:,} exclusion candidates; {sp['never_together']:,} of the {sp['expected_at_least']:,} pairs "
                  f"expected in at least {params['exclusion_expected']} families never meet; {sp['exclusion_below_minus_one']:,} have their "
                  "whole interval below −1 — together at most half as often as chance. Against the chance within datasets: "
                  f"{sp['exclusion_within_below']:,} of the {sp['exclusion']:,} candidates are expected in fewer than "
                  f"{params['exclusion_expected']} families and would not be listed, and {sp['exclusion_not_below_within']:,} stand "
                  "together at least as often as it expects.", ""]
        if rv["exclusion"]:
            lines += _EXCLUSION_HEAD + [_pair_row(pr, exclusion=True) for _, pr in rv["exclusion"]] + [""]

    lines += ["## Decisions made in this step", ""] + [f"- {d}" for d in DECISIONS] + [""]
    lines += ["## Limits", ""] + [f"- {d}" for d in LIMITS] + [""]
    lines += ["## Reading the tables", "",
              "- *pattern*: `$e` is an event, `$x` a thing, `$t` a time, `$c` a class (shape view), `$r` a rule of the sentence; the "
              "same variable twice is the same event or thing, two variables are two. `Theme:$e1 ▸ …` marks an atom inside the clause "
              "that is the theme of `$e1` (a reported clause), `Not ▸ …` one under a negation, `rule premise:$r1 ▸ …` and "
              "`rule consequent:$r1 ▸ …` the two sides of a rule. `§1` stands for a clause in that argument place. `[graded]` and "
              "`[denied]` give the band of the statement's strength (no tag: asserted).",
              "- *the cut: part a ‖ part b*: the pattern with its atoms split into the two parts, in the pattern's own variables; "
              "*shared*: the variables both parts hold — the alignment.",
              f"- *mining families*: the families of the `{role}` share where the pattern stands; *held-out families*: those of the other "
              "shares; *part families*: the same for each part.",
              f"- *pmi*: log2(n · N / (n_a · n_b)) — n of a bound pair the mining families that hold the pattern, the two parts bound; "
              f"n of a sentence pair the mining families with the two in one sentence —, n_a and n_b those with each part, N the "
              f"`{role}` families; *times chance*: 2 to that power. *interval*: the {params['level']:.0%} family bootstrap "
              f"({params['bootstrap']} resamples of the families, seed {params['seed']}); −∞ where the pair is absent from too many "
              "resamples (in the JSON files: `null`). Rows are ranked by the interval's lower bound, then the pmi. A value that was "
              "not computed is written —.",
              "- *within*: the score against the chance within datasets; −∞ for a pair that never meets, — where the datasets expect "
              "nothing together; *expected within*: the families that chance puts together when each dataset is taken on its own.",
              "- *target*: one single lifted atom, renamed on its own — its variables are its own, not the pattern's (a `$c1` in "
              "the target need not be the pattern's `$c1`); it stands in the same sentence, bound to the pattern or not.",
              "- *rates* in the probe's tables: the share of the families with the target, with the counts; *best part*: the part "
              "with the largest standard rate — its rate in the pattern's own mix of datasets, marked std —, beside its counts over "
              "the whole share; *gain*: the pattern's rate less the rate of its best part, the part taken in the pattern's mix of datasets; "
              "*tail*: the chance that a random draw of a part's families, made inside each dataset, holds the target in as many — "
              "the largest over the parts; *luck*: the chance to pass with nothing to find.",
              "- *expected*: n_a · n_b / N; *together*: the families with both in one sentence; *bound*: the families where the two "
              "share a variable that is not a class variable; *one instance*: those where one template instance emitted both; "
              f"*derived rule*: those where one of the two stands only as the atom of a {rule}.",
              f"- *an example*: a `{role}` sentence chosen by a hash of its family, not the most typical.", ""]
    return "\n".join(lines) + "\n"
