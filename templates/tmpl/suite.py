"""Suite runner: the catalog's held-out suites against a blind LLM parser, and the catalog-wide
checks that keep the templates modular.

Run from ``templates/``::

    python -m tmpl.suite check                                    # catalog-wide checks, no LLM call
    python -m tmpl.suite collect --template transfer --runs 3 --provider google --model gemini-4-argon
    python -m tmpl.suite score --template transfer                # or --all; writes suite/out/

``check``.  Every example emits (the emitter refuses malformed instances); every abstain target
either exists in the catalog, in which case the target's own examples must claim the sentence
as a firing case and must not fire the abstaining template, or is reported as PENDING (a
worklist, not an error); a sentence that is a firing example of two templates with different
expected atoms is an OVERLAP; a firing case holds at least one instance of its own template (one
that holds none can never pass: what a template leaves to another is an abstain case); a held-out
sentence that is also a shown sentence anywhere would leak into the prompt; a gap-coded abstain whose sentence some template claims is stale; gap
codes must exist; example sentences never reuse a sentence of prompt.txt, the goldens or the
corpora; and the PHRASE a held-out case tests — an abstain case's span (its sentence when it names
none), a span a firing case expects reported as unmapped — does not stand in the rendered prompt,
not even in another sentence: a phrase the parser has read beside its answer tests nothing
(``prompt_phrases``). The cases that broke this when the check was written are recorded in
``suite/prompt_phrases.json``, each to be settled by another wording — of the prompt's line or of
the case — or accepted with its reason (a construction's own marker, each other or even though,
has no other wording). A case outside that list whose phrase is in the prompt is a finding; an
entry that is no longer found is listed, to be taken out.

``collect``.  Sends every held-out case of a template to the parser N times through
``semantic-parse.py`` (imported by path), one call per case and run, and stores each run record
under ``suite/raw/<template>/<key>.r<n>.json``.  Resumable: a stored record with a reply is not
requested again (``--force`` re-requests).  The item id the parser sees is a hash of the text;
it never sees the template, the category or the expected result.

``score``.  Reads the stored records, renders the parser's instances through the generic
emitter and compares the atoms with the expected instances' atoms LABEL-INDEPENDENTLY: equal
modulo a bijection on witness symbols (same stem), ``And`` / ``Or`` bundles as multisets.
Every (case, run) is classified by category: a firing case passes when the template fired,
the atoms match exactly and the unmapped spans are exactly the expected ones (none, unless the
example lists some: an adverb with no slot is reported, the state still parsed); an abstain case passes when the
template did not fire and the parser did what the expected target says (fired the target when
it exists in the catalog, reported the gap code, or reported the span as unmapped when the
target is pending).  Per template and section: selection (fire-cases fired, abstain-cases
false fires), fill (exact matches among fires), stability (pairwise agreement across runs),
C9 type check of every emitted parse when the ``petta`` package is importable, graph lints (any
lint fails the record but an advisory one, ``validate.ADVISORY_LINTS``, which is listed apart), token usage per call, and
the ``issues`` the parser reported.  Writes ``suite/out/<template>.scores.jsonl``,
``suite/out/summary.json`` and ``suite/out/REPORT.md``.

No LLM judges anything here: the expected instances are the authority, the comparison is code.
"""
from __future__ import annotations

import argparse
import bisect
import collections
import glob
import hashlib
import importlib.util
import itertools
import json
import os
import re
import sys
import time

from . import catalog as CAT, emit as E, typecheck as T, validate as V
from . import manifest as MF

TEMPLATES = os.path.dirname(CAT.CATALOG_DIR)
REPO = os.path.dirname(TEMPLATES)
SUITE_DIR = os.path.join(TEMPLATES, "suite")
RAW_DIR = os.path.join(SUITE_DIR, "raw")
OUT_DIR = os.path.join(SUITE_DIR, "out")
PARSE_SCRIPT = os.path.join(REPO, "semantic-parse.py")
FRESHNESS_FILES = [os.path.join(REPO, "prompt.txt"), os.path.join(REPO, "regression", "regression_cases.md")]
CORPORA_GLOB = os.path.join(REPO, "fusenf", "corpora", "*.jsonl")
SAMPLE_GLOB = os.path.join(REPO, "datasets", "sample", "*.jsonl")      # the coverage sample: never a regression sentence
PHRASES = os.path.join(SUITE_DIR, "prompt_phrases.json")              # tested phrases recorded as standing in the prompt (the module doc)

FIRING = ("positive", "contrast", "scoped", "optional")
CATEGORIES = FIRING + ("abstain",)
COMMUTATIVE = {"And", "Or"}
PASSING_ABSTAIN = {"target_fired", "gap_reported", "pending_unmapped"}
DEFAULT_TV = ["STV", "1.0", "0.99"]

_WITNESS = re.compile(r"^sk_[a-z0-9]+(?:_[a-z0-9]+)*_\d+$")


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------


def norm(text) -> str:
    return " ".join(str(text).split())


def key_of(text) -> str:
    return hashlib.sha256(norm(text).encode("utf-8")).hexdigest()[:10]


def prompt_body_sha(text: str) -> str:
    """The prompt's hash without its header line, which carries the catalog hash: editing a
    held-out example changes the catalog hash but not the instructions the parser saw."""
    return MF.prompt_body_sha(text)


def load_parse_script(path: str = PARSE_SCRIPT):
    spec = importlib.util.spec_from_file_location("semantic_parse", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cases_of(catalog: dict, tid: str, sections=("held_out",)) -> list[dict]:
    """A template's cases. A case may carry a ``context`` — the earlier sentences of its text with their instances
    (the sentence-by-sentence mode): it is then read after them, and its key and its ``full_text`` cover them too,
    so one sentence after two different contexts is two cases."""
    out = []
    for section in sections:
        for i, ex in enumerate((catalog[tid].get("examples") or {}).get(section) or []):
            context = ex.get("context") or []
            full = " ".join([c.get("text") or "" for c in context] + [ex["text"]])
            out.append({"template": tid, "section": section, "index": i, "category": ex["category"],
                        "text": ex["text"], "note": ex.get("note"), "instances": ex.get("instances"),
                        "reference_time": ex.get("reference_time"),
                        "expected": ex.get("expected"), "unmapped": ex.get("unmapped") or [],
                        "context": context, "full_text": full, "key": key_of(full)})
    return out


def case_statements(case: dict, instances: list, catalog: dict, unmapped=None) -> list[str]:
    """What a case's sentence states: its emission, or — after a context — its share of the block's emission
    (``tmpl.blocks``). Raises ``EmitError`` when the instances or the context cannot be emitted."""
    return case_said(case, instances, catalog, unmapped)[0]


def case_said(case: dict, instances: list, catalog: dict, unmapped=None) -> tuple[list[str], list]:
    """``(the statements, the links)`` of a case's sentence: what it states (``case_statements``) and the links by
    which it revises an earlier claim (``tmpl.validate.revision_entries``; after a context the record's
    ``revisions``), for ``revision_units``. Raises ``EmitError`` as ``case_statements`` does."""
    if not case.get("context"):
        em = E.emit({"id": "case", "instances": instances, "reference_time": case.get("reference_time")}, catalog)
        return em["statements"], V.revision_entries(em.get("revisions"), instances, catalog, em["records"])
    from . import blocks as B
    rec = B.sentence_record(B.context_of(case["context"]), case["text"], instances, catalog, unmapped,
                            case.get("reference_time"))
    if rec["status"] != "ok":
        raise E.EmitError([f["detail"] for f in rec["findings"]])
    return rec["statements"], rec.get("revisions") or []


def revision_units(revisions: list, statements: list[str]) -> list:
    """The links by which a sentence revises an earlier claim, as comparison units beside its statements: per link
    the kind, the certainty, how many instances it names — and which, where they are an EARLIER sentence's (a
    context's ids are given, the sentence's own are whatever the parser called them) — and the statements that stand
    in the claim's place. Without these units a reply with no link, or with a link to another claim, would compare
    as equal wherever the statements are the same: a replacement states the same with or without its link, and a
    link at less than certain changes no statement at all."""
    from . import blocks as B
    if not revisions:
        return []
    atoms = {}
    for st in statements:
        expr = T.parse(st)
        atoms[expr[1]] = expr[2]
    out = []
    for v in revisions:
        own = B.QUALIFIED.match(str(v["id"]))
        earlier = sorted(x for x in v["target"] if own and B.QUALIFIED.match(x) and B.QUALIFIED.match(x).group(1) != own.group(1))
        out.append([["Revision", str(v["kind"]), str(v["certainty"]), ["Names", str(len(v["target"])), ["And", *earlier]],
                     ["Stated", ["And", *[atoms[n] for n in v["stated"] if n in atoms]]]], list(DEFAULT_TV)])
    return out


def is_question_case(case: dict, catalog: dict) -> bool:
    """A case whose expected instances ask (an instance of the ``question`` family): compared by its queries."""
    from . import query as Q
    return Q.question_of(case.get("instances") or [], catalog) is not None


def case_query(case: dict, instances: list, catalog: dict) -> dict:
    """A question case's query (``tmpl.query.ask``), read after the case's context when it has one. Raises
    QueryError when the instances do not ask, EmitError when they cannot be emitted."""
    from . import query as Q
    if not case.get("context"):
        return Q.ask(instances, catalog, None, case.get("reference_time"))
    from . import blocks as B
    prior = B.context_of(case["context"])
    own = B.qualify(instances, len(prior) + 1)
    return Q.ask(own, catalog, [i for p in prior for i in p["instances"]], case.get("reference_time"))


def _query_token(v: str) -> str:
    """A query variable as a witness token, so two queries compare modulo a renaming of their variables of the same
    stem: ``$feed_1`` → ``sk_feed_1``, ``$who`` → ``sk_who_0``."""
    body = v[1:]
    return f"sk_{body}" if re.search(r"_\d+$", body) else f"sk_{body}_0"


def query_units(asked: dict) -> list:
    """A question's readings as comparison units, compared like statements: per reading the form, the option's place
    in the question, the lexicon outcome, the pattern and the definitions; beside it the answer variables. Variables
    match variables of the same stem, as witnesses do."""
    from .lower import leaves

    def tok(term):
        if isinstance(term, list):
            return [tok(x) for x in term]
        return _query_token(term) if isinstance(term, str) and term.startswith("$") else term

    options = []
    for rd in asked["readings"]:
        if rd["option"] is not None and rd["option"] not in options:
            options.append(rd["option"])
    out = []
    for rd in asked["readings"]:
        place = str(options.index(rd["option"]) + 1) if rd["option"] is not None else "-"
        unit = ["Query", asked["form"], place, str(rd["lexicon"]).lower(), tok(leaves(rd["pattern"])),
                ["Definitions", *[tok(leaves(d["term"])) for d in rd["definitions"]]]]
        out.append([unit, ["Asked", *sorted(_query_token(a["var"]) for a in asked["asked"])]])
    return out


def case_units(case: dict, instances: list, catalog: dict, unmapped=None) -> list:
    """What a case's sentence says as comparison units: a question case's queries, any other case's statements."""
    if is_question_case(case, catalog):
        return query_units(case_query(case, instances, catalog))
    statements, revisions = case_said(case, instances, catalog, unmapped)
    return units_of(statements) + revision_units(revisions, statements)


def case_context(case: dict) -> str | None:
    """The CONTEXT section a case's request carries, or None."""
    if not case.get("context"):
        return None
    from . import blocks as B
    return B.context_section(B.context_of(case["context"])) or None


def raw_path(raw_dir: str, tid: str, key: str, run: int) -> str:
    return os.path.join(raw_dir, tid, f"{key}.r{run}.json")


# --------------------------------------------------------------------------
# label-independent comparison of emissions
# --------------------------------------------------------------------------


def units_of(statements: list[str]) -> list:
    """``(: name atom tv)`` -> ``[atom, tv]`` (proof names dropped: they derive from labels)."""
    out = []
    for st in statements:
        expr = T.parse(st)
        if not (isinstance(expr, list) and len(expr) == 4 and expr[0] == ":"):
            raise ValueError(f"not a statement: {st}")
        out.append([expr[2], expr[3]])
    return out


def is_witness(tok) -> bool:
    return isinstance(tok, str) and _WITNESS.match(tok) is not None


def stem(sym: str) -> str:
    return sym.rsplit("_", 1)[0]


def _n_witnesses(expr) -> int:
    if isinstance(expr, list):
        return sum(_n_witnesses(x) for x in expr)
    return 1 if is_witness(expr) else 0


def unify(x, y, sub):
    """Structural equality modulo a bijection on witness symbols; ``sub`` = (forward, backward)."""
    if isinstance(x, list) or isinstance(y, list):
        if not (isinstance(x, list) and isinstance(y, list)) or len(x) != len(y):
            return None
        if x and isinstance(x[0], str) and x[0] in COMMUTATIVE and x[0] == y[0]:
            return match_multiset(x[1:], y[1:], sub)
        for a, b in zip(x, y):
            sub = unify(a, b, sub)
            if sub is None:
                return None
        return sub
    if is_witness(x) and is_witness(y):
        fwd, bwd = sub
        if x in fwd:
            return sub if fwd[x] == y else None
        if y in bwd or stem(x) != stem(y):
            return None
        return ({**fwd, x: y}, {**bwd, y: x})
    return sub if x == y else None


def match_multiset(xs: list, ys: list, sub):
    if len(xs) != len(ys):
        return None
    if not xs:
        return sub
    xs = sorted(xs, key=_n_witnesses)           # most constrained first
    x, rest = xs[0], xs[1:]
    for i, y in enumerate(ys):
        s2 = unify(x, y, sub)
        if s2 is not None:
            r = match_multiset(rest, ys[:i] + ys[i + 1:], s2)
            if r is not None:
                return r
    return None


def same(units_a: list, units_b: list) -> bool:
    """Two emissions state the same thing (label-independent, bundles unordered)."""
    return match_multiset(list(units_a), list(units_b), ({}, {})) is not None


def wild(expr):
    """Witness numbers blanked: ``sk_hand_1`` -> ``sk_hand_*``."""
    if isinstance(expr, list):
        return [wild(x) for x in expr]
    return stem(expr) + "_*" if is_witness(expr) else expr


def leaves(atom, path=()) -> list:
    """Flatten an atom into its proposition leaves, each under the path of heads above it:
    ``(Not (And (A …) (B …)))`` -> ``Not/And/(A …)``, ``Not/And/(B …)``."""
    if not isinstance(atom, list):
        return [(path, atom)]
    kids = [k for k in atom[1:] if isinstance(k, list)]
    out = []
    if len(kids) < len(atom) - 1 or not kids:
        out.append((path, [atom[0]] + [("_" if isinstance(k, list) else k) for k in atom[1:]]))
    head = atom[0] if isinstance(atom[0], str) else "?"
    for k in kids:
        out.extend(leaves(k, path + (head,)))
    return out


def leaf_strings(units: list) -> list[str]:
    out = []
    for atom, tv in units:
        tail = "" if tv == DEFAULT_TV else f" {T.render(tv)}"
        for path, leaf in leaves(wild(atom)):
            prefix = "/".join(path) + ("/" if path else "")
            out.append(prefix + T.render(leaf) + tail)
    return out


def diff(expected_units: list, parse_units: list, heads: dict | None = None) -> dict:
    ce = collections.Counter(leaf_strings(expected_units))
    cp = collections.Counter(leaf_strings(parse_units))
    only_expected = sorted((ce - cp).elements())
    only_parse = sorted((cp - ce).elements())
    kinds = set()
    for s in only_expected + only_parse:
        m = re.search(r"\(([^\s()]+)", s)
        if m and heads:
            kinds.add((heads.get(m.group(1)) or {}).get("kind", "?"))
    return {"only_expected": only_expected, "only_parse": only_parse, "kinds": sorted(kinds),
            "shape": ce == cp}


# --------------------------------------------------------------------------
# catalog-wide checks (no LLM)
# --------------------------------------------------------------------------


def _norm_sentence(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def _tokens(span) -> set[str]:
    return {_norm_sentence(w) for w in str(span or "").split()} - {""}


def unmapped_match(want: list, got: list) -> bool:
    """Every expected unmapped record is met by one parser record with the same code and an
    overlapping span (one's tokens within the other's), and nothing is left over."""
    left = [u for u in got if isinstance(u, dict)]
    if len(want) != len(left):
        return False
    for w in want:
        hit = next((g for g in left if g.get("code") == w.get("code")
                    and (_tokens(w.get("span")) <= _tokens(g.get("span")) or _tokens(g.get("span")) <= _tokens(w.get("span")))), None)
        if hit is None:
            return False
        left.remove(hit)
    return True


def freshness_sources() -> dict:
    """Which of the sources the freshness check reads are in this tree. Most are not tracked, so a clone holds fewer
    than the tree they were gathered in: the check says what it was held against instead of passing silently."""
    return {"files": sum(1 for p in FRESHNESS_FILES if os.path.exists(p)), "of": len(FRESHNESS_FILES),
            "corpora": len(glob.glob(CORPORA_GLOB)), "samples": len(glob.glob(SAMPLE_GLOB))}


def _seen_sentences() -> set[str]:
    seen = set()
    for path in FRESHNESS_FILES:
        if not os.path.exists(path):
            continue                               # the legacy line left the tree (tag legacy-line)
        with open(path, encoding="utf-8") as fh:
            for piece in re.split(r"(?<=[.!?])\s+|\n", fh.read()):
                piece = re.sub(r"^[\s>*\-`\[\]a-z0-9_-]*\]\s*", "", piece.strip())
                seen.add(_norm_sentence(piece))
    for path in sorted(glob.glob(CORPORA_GLOB)):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    for s in json.loads(line).get("sentences") or []:
                        seen.add(_norm_sentence(s))
    for path in sorted(glob.glob(SAMPLE_GLOB)):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    rec = json.loads(line)
                    if rec.get("text"):
                        seen.add(_norm_sentence(rec["text"]))
    seen.discard("")
    return seen


QUOTE_RUN = 5                   # consecutive words a held-out case may not share with the prompt
_QUOTE_STOP = set("a an the of to in on at by for with and or is are was were be been it its his her their this that "
                  "these those as from into not no do does did has have had".split())


def _words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9'-]+", s.lower())


def prompt_quotes(catalog: dict, general: dict, run: int = QUOTE_RUN) -> list[dict]:
    """Held-out cases the rendered prompt quotes — the whole sentence (three words or more), or a run of
    ``run`` consecutive words with at least two content words: a test sentence the parser has seen is
    no test of the instructions. The prompt is rendered from the catalog as it stands."""
    from . import render_prompt as R
    words = _words(R.generate(catalog, general))
    whole = " " + " ".join(words) + " "
    runs = {" ".join(words[i:i + run]) for i in range(len(words) - run + 1)}
    out = []
    for tid in sorted(catalog):
        for case in cases_of(catalog, tid, ("held_out",)):
            for sentence in [c.get("text") or "" for c in case.get("context") or []] + [case["text"]]:
                w = _words(sentence)
                if len(w) >= 3 and f" {' '.join(w)} " in whole:
                    out.append({"template": tid, "text": sentence, "detail": "the whole sentence is in the rendered prompt"})
                    continue
                for i in range(len(w) - run + 1):
                    g = w[i:i + run]
                    if sum(x not in _QUOTE_STOP for x in g) >= 2 and " ".join(g) in runs:
                        out.append({"template": tid, "text": sentence, "detail": f"«{' '.join(g)}» is in the rendered prompt"})
                        break
    return out


def tested_phrases(case: dict) -> list[str]:
    """What a held-out case tests by its wording: of an abstain case the span it expects (the whole sentence when it
    names none), of a firing case every span it expects reported as unmapped."""
    def text(span):
        return " ".join(span) if isinstance(span, list) else span

    if case["category"] == "abstain":
        return [text((case.get("expected") or {}).get("span") or case["text"])]
    return [text(u["span"]) for u in case.get("unmapped") or [] if isinstance(u, dict) and u.get("span")]


def prompt_phrases(catalog: dict, general: dict) -> dict:
    """Held-out cases whose TESTED PHRASE stands in the rendered prompt: ``{"spans": how many were held against it,
    "found": [{template, text, phrase, where}]}`` — per case every run of consecutive words of what it tests that the
    prompt holds too, with at least two content words, and that no longer such run contains (``where``: the prompt
    heading the run first stands under). The prompt is rendered from the catalog as it stands. Mechanical: a run is
    a lead to read, and ``known_phrases`` says what was made of each."""
    from . import render_prompt as R
    lines = R.generate(catalog, general).split("\n")
    starts, heads, whole = [], [], " "                    # per line: where its words begin in ``whole``, its heading
    for line in lines:
        starts.append(len(whole))
        heads.append(line.lstrip("# ").strip() if line.startswith("#") else heads[-1] if heads else "")
        whole += "".join(w + " " for w in _words(line))

    spans, found = 0, []
    for tid in sorted(catalog):
        for case in cases_of(catalog, tid, ("held_out",)):
            seen = set()
            for span in tested_phrases(case):
                spans += 1
                w, end = _words(span), 0
                for i in range(len(w)):                   # the longest run from each word; one inside the run before it is no new run
                    j = max(i + 1, end)
                    while j < len(w) and f" {' '.join(w[i:j + 1])} " in whole:
                        j += 1
                    run = " ".join(w[i:j])
                    if j > end and run not in seen and sum(x not in _QUOTE_STOP for x in w[i:j]) >= 2:
                        seen.add(run)
                        at = bisect.bisect_right(starts, whole.index(f" {run} ") + 1) - 1
                        found.append({"template": tid, "text": case["text"], "phrase": run, "where": heads[at]})
                    end = max(end, j)
    return {"spans": spans, "found": found}


def known_phrases(path: str = PHRASES) -> list[dict]:
    """The recorded cases whose tested phrase stands in the prompt (the module doc): ``{template, text, phrase,
    status}`` each — ``reword``: the prompt's line or the case is to be worded differently; ``accepted``: it stays,
    for the reason in ``why``. No file, no entry."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        known = json.load(fh)["known"]
    for e in known:
        if e.get("status") not in ("reword", "accepted") or (e["status"] == "accepted") != bool(e.get("why")):
            raise ValueError(f"{path}: an entry is `reword`, or `accepted` with its reason in `why`: {e!r}")
    return known


def catalog_checks(catalog: dict, general: dict | None = None, freshness: bool = True, known: list | None = None) -> dict:
    """The static checks; ``findings`` are defects, ``pending`` is the worklist of abstain
    targets no template covers yet, ``shared`` lists sentences two templates agree on, ``phrases`` counts the
    tested phrases held against the prompt, the recorded ones among them and the recorded ones no longer found
    (``known``: the recorded list to hold them against; None — ``known_phrases()``)."""
    general = general or CAT.load_general()
    gap_codes = set((general.get("gap_codes") or {}).keys())
    findings, pending, shared = [], collections.OrderedDict(), []
    claims: dict[str, list] = collections.OrderedDict()        # norm text -> [(tid, section, category, units, instances)]
    abstains: list = []
    shown_texts: dict[str, str] = {}
    n_examples = 0
    for tid in sorted(catalog):
        for case in cases_of(catalog, tid, ("shown", "held_out")):
            n_examples += 1
            text = norm(case["full_text"])
            if case["section"] == "shown":
                shown_texts.setdefault(text, tid)
            if case["category"] in FIRING:
                for u in case.get("unmapped") or []:
                    if not isinstance(u, dict) or u.get("code") not in gap_codes:
                        findings.append({"kind": "unknown-gap-code", "template": tid, "text": case["text"],
                                         "detail": f"expected unmapped record {u!r}"})
                try:
                    units = case_units(case, case["instances"], catalog)
                except (E.EmitError, ValueError) as exc:
                    findings.append({"kind": "emit-error", "template": tid, "section": case["section"],
                                     "text": case["text"], "detail": str(exc.args[0] if exc.args else exc)})
                    continue
                if tid not in {i.get("t") for i in case["instances"] if isinstance(i, dict)}:
                    findings.append({"kind": "never-fires", "template": tid, "section": case["section"], "text": case["text"],
                                     "detail": f"a {case['category']} case of {tid} whose instances hold none of it: a firing case passes only "
                                               "when its template fires — a sentence the template leaves to another is an abstain case"})
                claims.setdefault(text, []).append((tid, case["section"], case["category"], units, case["instances"]))
            else:
                abstains.append(case)
    for text, lst in claims.items():
        tids = sorted({c[0] for c in lst})
        if len(tids) < 2:
            continue
        for (ta, sa, _, ua, _), (tb, sb, _, ub, _) in itertools.combinations(lst, 2):
            if ta == tb:
                continue
            if same(ua, ub):
                shared.append({"text": text, "templates": [ta, tb]})
            else:
                findings.append({"kind": "overlap", "template": ta, "text": text,
                                 "detail": f"also a firing example of {tb} with different expected atoms"})
    for case in abstains:
        tid, text, exp = case["template"], norm(case["full_text"]), case["expected"] or {}
        target, gap = exp.get("template"), exp.get("gap")
        if target:
            if target == tid:
                findings.append({"kind": "self-target", "template": tid, "text": text, "detail": "abstain target is the template itself"})
            elif target not in catalog:
                pending.setdefault(target, []).append({"template": tid, "text": case["text"]})
            else:
                owned = [c for c in claims.get(text, []) if c[0] == target]
                if not owned:
                    findings.append({"kind": "unclaimed", "template": tid, "text": text,
                                     "detail": f"target {target} exists but none of its examples claims this sentence"})
                else:
                    for _, _, _, _, insts in owned:
                        if any(r.get("t") == tid for r in insts):
                            findings.append({"kind": "claim-conflict", "template": tid, "text": text,
                                             "detail": f"{target}'s claim of this sentence fires {tid}"})
        elif gap:
            if gap not in gap_codes:
                findings.append({"kind": "unknown-gap-code", "template": tid, "text": text, "detail": gap})
            claimed_by = sorted({c[0] for c in claims.get(text, [])})
            if claimed_by:
                findings.append({"kind": "stale-gap", "template": tid, "text": text,
                                 "detail": f"gap {gap} but the sentence is a firing example of {', '.join(claimed_by)}"})
        else:
            findings.append({"kind": "abstain-without-target", "template": tid, "text": text, "detail": "expected needs template or gap"})
    for tid in sorted(catalog):
        for case in cases_of(catalog, tid, ("held_out",)):
            text = norm(case["text"])
            if text in shown_texts:
                findings.append({"kind": "held-out-leak", "template": tid, "text": text,
                                 "detail": f"also a shown example of {shown_texts[text]} (rendered into the prompt)"})
    for q in prompt_quotes(catalog, general):
        findings.append({"kind": "prompt-quote", **q})
    phrases = prompt_phrases(catalog, general)
    recorded = {(e["template"], e["text"], e["phrase"]): e["status"] for e in (known_phrases() if known is None else known)}
    counts = collections.Counter()
    for p in phrases["found"]:
        status = recorded.pop((p["template"], p["text"], p["phrase"]), None)
        counts[status] += 1
        if status is None:
            findings.append({"kind": "prompt-phrase", "template": p["template"], "text": p["text"],
                             "detail": f"«{p['phrase']}», of what this case tests, is in the rendered prompt"
                                       + (f" (under: {p['where']})" if p["where"] else "") + " — word the case differently"})
    if freshness:
        seen = _seen_sentences()
        for tid in sorted(catalog):
            for case in cases_of(catalog, tid, ("shown", "held_out")):
                for s in re.split(r"(?<=[.!?])\s+", case["full_text"]):
                    if len(s.split()) >= 3 and _norm_sentence(s) in seen:
                        findings.append({"kind": "not-fresh", "template": tid, "section": case["section"],
                                         "text": s, "detail": "a sentence of prompt.txt, the goldens or a corpus"})
    return {"examples": n_examples, "findings": findings, "pending": pending, "shared": shared,
            "phrases": {"spans": phrases["spans"], "reword": counts["reword"], "accepted": counts["accepted"],
                        "settled": [{"template": t, "text": x, "phrase": ph} for t, x, ph in recorded]},
            "freshness": {"sentences": len(seen), **freshness_sources()} if freshness else None}


# --------------------------------------------------------------------------
# collect: the LLM calls
# --------------------------------------------------------------------------


def failed_keys(out_dir: str, tid: str) -> set[str]:
    """Keys of the cases with at least one failing row in the template's current scores file."""
    path = os.path.join(out_dir, f"{tid}.scores.jsonl")
    if not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {json.loads(ln)["key"] for ln in fh if ln.strip() and not json.loads(ln).get("pass")}


def plan(catalog: dict, templates: list[str], sections: tuple, runs: int, raw_dir: str,
         force: bool = False, only: str | None = None, categories: list[str] | None = None,
         failed: dict[str, set] | None = None) -> list[dict]:
    todo = []
    for tid in templates:
        for case in cases_of(catalog, tid, sections):
            if only and only.lower() not in case["text"].lower():
                continue
            if categories and case["category"] not in categories:
                continue
            if failed is not None and case["key"] not in failed.get(tid, set()):
                continue
            for n in range(1, runs + 1):
                path = raw_path(raw_dir, tid, case["key"], n)
                if not force and os.path.exists(path):
                    with open(path, encoding="utf-8") as fh:
                        rec = json.load(fh)
                    if rec.get("response") is not None:
                        continue
                todo.append({"case": case, "run": n, "path": path})
    return todo


def stale_prompt(prompt_path: str) -> str | None:
    """Why the rendered prompt no longer matches the catalog sources — they were edited after the
    last render — or None. A run stamps the manifest of the SOURCES, so a run on a stale prompt
    would label its replies with a catalog version that was never sent."""
    from . import render_prompt as R
    try:
        with open(prompt_path, encoding="utf-8") as fh:
            head = [fh.readline() for _ in range(6)]
    except OSError:
        return None
    for line in head:
        if line.startswith("catalog sha256 "):
            have, want = line.split()[2], R._catalog_hash(CAT.CATALOG_DIR)[:16]
            if have != want:
                return (f"the prompt was rendered from catalog {have} but the catalog is now {want}: render it first "
                        f"(python -m tmpl.render_prompt), and never edit the catalog while a run is going")
    return None


def collect(args, catalog: dict) -> int:
    sp = load_parse_script(args.parse_script)
    stale = None if args.dry_run else stale_prompt(args.prompt)
    if stale:
        print(f"error: {stale}", file=sys.stderr)
        return 2
    sections = {"held_out": ("held_out",), "shown": ("shown",), "both": ("shown", "held_out")}[args.section]
    templates = sorted(catalog) if args.all else args.template
    for tid in templates:
        if tid not in catalog:
            print(f"error: no template {tid}", file=sys.stderr)
            return 2
    failed = {tid: failed_keys(args.out_dir, tid) for tid in templates} if args.failed else None
    todo = plan(catalog, templates, sections, args.runs, args.raw_dir, args.force or bool(args.failed),
                args.only, args.category, failed)
    if args.limit:
        todo = todo[: args.limit]
    with open(args.prompt, encoding="utf-8") as fh:
        body_sha = prompt_body_sha(fh.read())
    manifest_id = MF.current_id()                   # the catalog version this run is collected under
    n_cases = len({(t["case"]["template"], t["case"]["key"]) for t in todo})
    print(f"planned {len(todo)} calls ({n_cases} cases × up to {args.runs} runs; stored replies skipped)"
          f" · provider {args.provider} model {args.model or sp.PROVIDERS[args.provider].default_model}"
          f" effort {args.effort} temperature {'model default' if args.temperature is None else args.temperature}")
    if not todo:
        return 0
    if args.dry_run:
        first = todo[0]
        ctx = case_context(first["case"])
        rec = (sp.parse_sentence(first["case"]["text"], args, "s" + first["case"]["key"], context=ctx) if ctx
               else sp.parse_sentence(first["case"]["text"], args, "s" + first["case"]["key"]))
        print(json.dumps(rec["request"], indent=2, ensure_ascii=False))
        return 0
    failed = 0
    primes, cached_total, input_total = 0, 0, 0
    write_total = None                                 # cache-write tokens, where the provider bills and reports them

    def prime(reason):
        nonlocal primes
        if args.no_prime or not hasattr(sp, "prime"):
            return
        try:
            pu = sp.prime(args)
        except Exception as exc:  # a failed prime only costs the discount
            print(f"prime failed ({exc})")
            return
        if pu is not None:
            primes += 1
            print(f"primed ({reason}): catalog alone, in={pu.get('input')} cached={pu.get('cached')}")

    prime("start")
    fatal = getattr(sp, "FatalProviderError", ())
    stopped, made = None, 0
    for i, job in enumerate(todo, 1):
        case, n, path = job["case"], job["run"], job["path"]
        item_id = "s" + case["key"]
        made = i
        ctx = case_context(case)
        try:
            rec = (sp.parse_sentence(case["text"], args, item_id, context=ctx) if ctx
                   else sp.parse_sentence(case["text"], args, item_id))
        except fatal as exc:                                # the account cannot pay: stop after this record
            stopped = str(exc).splitlines()[0][:200]
            rec = {"provider": args.provider, "model": args.model, "effort": args.effort,
                   "item": {"id": item_id, "text": case["text"]}, "response": None, "error": f"request failed: {exc}"}
            failed += 1
        except sp.ProviderError as exc:
            rec = {"provider": args.provider, "model": args.model, "effort": args.effort,
                   "item": {"id": item_id, "text": case["text"]}, "response": None, "error": f"request failed: {exc}"}
            failed += 1
        rec["prompt_body_sha256"] = body_sha
        rec["manifest_id"] = manifest_id               # the catalog version the record was collected under
        rec["run"] = n
        rec["case"] = {k: case[k] for k in ("template", "section", "index", "category", "text", "key")}
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, indent=2, ensure_ascii=False)
        u = rec.get("usage") or {}
        status = "error" if rec.get("error") else "ok"
        cached_total += u.get("cached") or 0
        input_total += u.get("input") or 0
        write = ""
        if "cache_write" in u:
            write_total = (write_total or 0) + (u["cache_write"] or 0)
            write = f" cache_write={u['cache_write']}"
        print(f"[{i}/{len(todo)}] {case['template']} {case['category']:8s} r{n} {status:5s} "
              f"in={u.get('input')} cached={u.get('cached')}{write} out={u.get('output')} thinking={u.get('thinking')} · {case['text']}")
        if stopped:
            print(f"STOPPED: {stopped} — {len(todo) - i} calls not made (a later collect requests them)", flush=True)
            break
        if status == "ok" and i < len(todo) and hasattr(sp, "cache_lost") and sp.cache_lost(u):
            prime("the last reply had no cached tokens")
        if args.delay and i < len(todo):
            time.sleep(args.delay)
    share = f" · cached {cached_total:,} of {input_total:,} input tokens ({cached_total / input_total:.0%})" if input_total else ""
    if write_total is not None:
        share += f" · written to the cache {write_total:,}"
    print(f"done: {made - failed} replies stored, {failed} failed · primes {primes}{share} · {_show(args.raw_dir)}")
    return 3 if stopped else 1 if failed else 0


# --------------------------------------------------------------------------
# score: outcomes from the stored records
# --------------------------------------------------------------------------


def span_counts(instances: list, span_lints: list) -> dict:
    """Per record: how many instances carry a span, and the span lints by kind. A missing, malformed
    or non-verbatim span fails the record (strict since the first collect under the span prompt came
    back 100 % verbatim); the counts here are the report's span line."""
    kinds = collections.Counter(f["kind"] for f in span_lints)
    return {"instances": len(instances), "with_span": sum(1 for r in instances if "span" in r),
            "missing": kinds.get("span-missing", 0), "not_verbatim": kinds.get("span-not-verbatim", 0),
            "malformed": kinds.get("span-malformed", 0)}


def _inspect_in_context(case: dict, resp: dict, catalog: dict):
    """A reply to a case read after a context: validated as the block's prefix (the context's instances, given, then
    the reply's own, qualified), with the span lints and the fired templates of the reply's own instances; the units
    are the sentence's share of the block's emission (``None`` when it cannot be emitted)."""
    from . import blocks as B
    prior = B.context_of(case["context"])
    k = len(prior) + 1
    own_raw = [i for i in resp["instances"] if isinstance(i, dict)] if isinstance(resp.get("instances"), list) else []
    own = B.qualify(own_raw, k)
    problems = B.prefix_problems(own, k, {i["id"] for p in prior for i in p["instances"] if isinstance(i, dict)})
    prefix = dict(resp, instances=[i for p in prior for i in p["instances"]] + own) if isinstance(resp.get("instances"), list) else resp
    ins = V.inspect(prefix, catalog, case.get("reference_time"), text=None)
    ins["findings"] = [f for f in ins["findings"] if not f["kind"].startswith("span-")] + V.span_lints(own, case["text"])
    ins["fired"] = dict(collections.Counter(i.get("t") for i in own))          # the sentence's own templates
    ins["instances"] = own
    units = None
    if problems:
        ins["status"] = "malformed"
        ins["findings"] += [{"kind": "instance", "detail": p} for p in problems]
    elif ins["status"] == "ok":
        rec = B.sentence_record(prior, case["text"], own_raw, catalog, resp.get("unmapped"), case.get("reference_time"))
        if rec["status"] != "ok":
            ins["status"] = "malformed"
            ins["findings"] += [{"kind": "instance", "detail": f["detail"]} for f in rec["findings"]]
        else:
            units = units_of(rec["statements"]) + revision_units(rec.get("revisions") or [], rec["statements"])
    return ins, units


def score_record(case: dict, rec: dict, catalog: dict, heads: dict, body_sha: str | None, manifest_id: str | None = None) -> dict:
    tid, category = case["template"], case["category"]
    row = {"template": tid, "section": case["section"], "category": category, "text": case["text"],
           "key": case["key"], "run": rec.get("run"), "status": "ok", "pass": False, "reasons": [],
           "model": rec.get("model"), "effort": rec.get("effort"),
           "stale_prompt": (body_sha is not None and rec.get("prompt_body_sha256") not in (None, body_sha)),
           "manifest_id": rec.get("manifest_id"),
           "stale_manifest": (manifest_id is not None and rec.get("manifest_id") not in (None, manifest_id)),
           "usage": {k: (rec.get("usage") or {}).get(k) for k in ("input", "output", "thinking", "total", "cached")}}
    if "cache_write" in (rec.get("usage") or {}):     # only where the provider reports cache writes
        row["usage"]["cache_write"] = rec["usage"]["cache_write"]
    resp = rec.get("response")
    if not isinstance(resp, dict):
        err = rec.get("error") or "no response"
        row["status"] = "no_json" if "not valid JSON" in err else "failed"
        row["reasons"].append(err)
        return row
    if case.get("context"):                          # read after its context: the sentence's share of the block
        ins, ctx_units = _inspect_in_context(case, resp, catalog)
    else:
        ins, ctx_units = V.inspect(resp, catalog, case.get("reference_time"), text=case["text"]), None
    row["unmapped"], row["issues"], row["fired"], row["null_slots"] = ins["unmapped"], ins["issues"], ins["fired"], ins["null_slots"]
    lints = [f for f in ins["findings"] if f["kind"] not in ("instance", "contract") and not f["kind"].startswith("span-")]
    row["lints"] = [f for f in lints if f["kind"] not in V.ADVISORY_LINTS]
    row["advisory"] = [f for f in lints if f["kind"] in V.ADVISORY_LINTS]   # reported with the record, never a reason to fail it
    row["span_lints"] = [f for f in ins["findings"] if f["kind"].startswith("span-")]
    row["spans"] = span_counts(ins["instances"], row["span_lints"])
    fired_t = tid in row["fired"]
    units = None
    if ins["status"] != "ok":
        row["status"] = "malformed"
        row["problems"] = [f["detail"] for f in ins["findings"] if f["kind"] in ("instance", "contract")]
        row["reasons"].append("the emitter refused the instances")
    else:
        row["statements"], row["declarations"] = ins["statements"], ins["declarations"]
        units = ctx_units if case.get("context") else (
            units_of(ins["statements"]) + revision_units(ins.get("revisions") or [], ins["statements"]))
    if category in FIRING:
        expected = case_units(case, case["instances"], catalog)
        if units is not None and is_question_case(case, catalog):   # a question: compared by what it asks
            from . import lower as NOTATION, query as Q
            try:
                asked = case_query(case, ins["instances"], catalog)
                units = query_units(asked)
                row["queries"] = NOTATION.question(asked)["queries"]
            except Q.QueryError:
                units = None
                row["reasons"].append("the reply does not ask: no question instance")
            except E.EmitError as exc:
                units = None
                row["reasons"].append(f"the question cannot be emitted: {exc}")
        row["fired_template"] = fired_t
        if not fired_t:
            row["reasons"].append(f"{tid} did not fire")
        if units is not None:
            row["exact"] = same(expected, units)
            if not row["exact"]:
                row["diff"] = diff(expected, units, heads)
                row["reasons"].append("witness identity differs" if row["diff"]["shape"] else "atoms differ")
        if case.get("unmapped"):
            unmapped_ok = unmapped_match(case["unmapped"], row["unmapped"])
            if not unmapped_ok:
                row["reasons"].append("unmapped spans differ from the expected ones")
        else:
            unmapped_ok = not row["unmapped"]
            if not unmapped_ok:
                row["reasons"].append("unmapped spans in a covered sentence")
        row["pass"] = fired_t and bool(row.get("exact")) and unmapped_ok and row["status"] == "ok"
    else:
        exp = case["expected"] or {}
        target, gap = exp.get("template"), exp.get("gap")
        codes = [u.get("code") for u in row["unmapped"] if isinstance(u, dict)]
        if fired_t:
            outcome = "false_fire"
        elif target and target in catalog:
            outcome = "target_fired" if target in row["fired"] else "target_missed"
        elif gap:
            if gap in codes:
                outcome = "gap_reported"
                want = set(_norm_sentence(w) for w in str(exp.get("span") or "").split())
                spans = [set(_norm_sentence(w) for w in str(u.get("span") or "").split())
                         for u in row["unmapped"] if isinstance(u, dict) and u.get("code") == gap]
                row["span_match"] = any(bool(want) and (want <= got or got <= want) for got in spans)
            elif codes:
                outcome = "unmapped_other_code"
            else:
                outcome = "silent_drop"
        elif target:
            outcome = "pending_unmapped" if codes else "silent_drop"
        else:
            outcome = "no_target"
        row["outcome"], row["target"], row["gap"], row["codes"] = outcome, target, gap, codes
        row["pass"] = outcome in PASSING_ABSTAIN and row["status"] == "ok"
        if not row["pass"]:
            row["reasons"].append(outcome)
    if row.get("lints"):
        row["pass"] = False
        row["reasons"].append("graph lints: " + ", ".join(f["kind"] for f in row["lints"]))
    if row.get("span_lints"):                       # strict since the first collect under the span prompt came back 100 % verbatim
        row["pass"] = False
        row["reasons"].append("span lints: " + ", ".join(f["kind"] for f in row["span_lints"]))
    return row


def _typecheck(rows: list[dict]):
    """C9 over every emitted parse in one engine session; {row index: findings} or None without petta."""
    return V.typecheck_records([{"statements": r.get("statements"), "declarations": r.get("declarations")} for r in rows])


def _show(path: str) -> str:
    rel = os.path.relpath(path)
    return path if rel.startswith("..") else rel


def _ratio(a, b):
    return round(a / b, 3) if b else None


def summarize(rows: list[dict]) -> dict:
    """Metrics for one template and section."""
    by_cat = collections.OrderedDict()
    for cat in CATEGORIES:
        sub = [r for r in rows if r["category"] == cat]
        if not sub:
            continue
        d = {"cases": len({r["key"] for r in sub}), "runs": len(sub), "pass": sum(r["pass"] for r in sub)}
        if cat in FIRING:
            d["fired"] = sum(bool(r.get("fired_template")) for r in sub)
            d["exact"] = sum(bool(r.get("exact")) for r in sub)
        else:
            d["false_fires"] = sum(r.get("outcome") == "false_fire" for r in sub)
            d["outcomes"] = dict(collections.Counter(r.get("outcome", r["status"]) for r in sub))
        by_cat[cat] = d
    fire_rows = [r for r in rows if r["category"] in FIRING]
    abst_rows = [r for r in rows if r["category"] == "abstain"]
    fired = [r for r in fire_rows if r.get("fired_template")]
    by_key = collections.defaultdict(list)
    for r in rows:
        by_key[r["key"]].append(r)
    pairs = agree = unanimous = multi = 0
    for key, runs in by_key.items():
        ok = [r for r in runs if r["status"] == "ok" and r.get("statements") is not None]
        if len(runs) < 2:
            continue
        multi += 1
        ps = list(itertools.combinations(runs, 2))
        pairs += len(ps)
        n_agree = 0
        for a, b in ps:
            if a in ok and b in ok and same(units_of(a["statements"]), units_of(b["statements"])):
                n_agree += 1
        agree += n_agree
        unanimous += n_agree == len(ps)
    usage = {k: sum((r["usage"].get(k) or 0) for r in rows) for k in ("input", "output", "thinking", "total", "cached")}
    if any("cache_write" in r["usage"] for r in rows):
        usage["cache_write"] = sum((r["usage"].get("cache_write") or 0) for r in rows)
    issues =[{**i, "sentence": r["text"], "run": r["run"]} for r in rows for i in (r.get("issues") or []) if isinstance(i, dict)]
    return {
        "records": len(rows), "cases": len(by_key),
        "status": dict(collections.Counter(r["status"] for r in rows)),
        "stale_prompt": sum(bool(r.get("stale_prompt")) for r in rows),
        "stale_manifest": sum(bool(r.get("stale_manifest")) for r in rows),
        "unstamped": sum(1 for r in rows if not r.get("manifest_id")),
        "by_category": by_cat,
        "pass": sum(r["pass"] for r in rows),
        "selection": {"fire_runs": len(fire_rows), "fired": len(fired),
                      "abstain_runs": len(abst_rows), "false_fires": sum(r.get("outcome") == "false_fire" for r in abst_rows)},
        "fill": {"fired": len(fired), "exact": sum(bool(r.get("exact")) for r in fired),
                 "rate": _ratio(sum(bool(r.get("exact")) for r in fired), len(fired))},
        "stability": {"cases": multi, "pairs": pairs, "pairwise_agreement": _ratio(agree, pairs),
                      "unanimous": unanimous},
        "typecheck": {"checked": sum(1 for r in rows if "typed" in r), "passed": sum(1 for r in rows if r.get("typed"))},
        "usage": {**usage, "calls": len(rows), "thinking_calls": sum(1 for r in rows if (r["usage"].get("thinking") or 0) > 0)},
        "issues": issues,
        "null_slots": sum(r.get("null_slots") or 0 for r in rows),
        "lints": dict(collections.Counter(f["kind"] for r in rows for f in (r.get("lints") or []))),
        "advisory": dict(collections.Counter(f["kind"] for r in rows for f in (r.get("advisory") or []))),
        "spans": {k: sum((r.get("spans") or {}).get(k, 0) for r in rows)
                  for k in ("instances", "with_span", "missing", "not_verbatim", "malformed")},
        "models": sorted({f"{r.get('model')} effort={r.get('effort')}" for r in rows if r.get("model")}),
    }


def score(args, catalog: dict) -> int:
    heads = T.load_substrate()["heads"]
    body_sha = None
    if os.path.exists(args.prompt):
        with open(args.prompt, encoding="utf-8") as fh:
            body_sha = prompt_body_sha(fh.read())
    manifest = MF.compute()
    if args.all:
        templates = sorted(t for t in catalog if os.path.isdir(os.path.join(args.raw_dir, t)))
    else:
        templates = args.template
    rows: list[dict] = []
    orphans = []
    for tid in templates:
        if tid not in catalog:
            print(f"error: no template {tid}", file=sys.stderr)
            return 2
        cases = {c["key"]: c for c in cases_of(catalog, tid, ("shown", "held_out"))}
        for path in sorted(glob.glob(os.path.join(args.raw_dir, tid, "*.r*.json"))):
            m = re.match(r"^([0-9a-f]+)\.r(\d+)\.json$", os.path.basename(path))
            if not m or m.group(1) not in cases:
                orphans.append(os.path.relpath(path))
                continue
            with open(path, encoding="utf-8") as fh:
                rec = json.load(fh)
            rec.setdefault("run", int(m.group(2)))
            rows.append(score_record(cases[m.group(1)], rec, catalog, heads, body_sha, manifest["id"]))
    typed = _typecheck(rows)
    if typed is not None:
        for i, r in enumerate(rows):
            if r.get("statements"):
                r["typed"] = not typed.get(i)
                if typed.get(i):
                    r["type_findings"] = typed[i]
                    r["reasons"].append("emitted atoms do not type (C9)")
                    r["pass"] = False
    checks = catalog_checks(catalog)
    summary = {"prompt": os.path.relpath(args.prompt, REPO), "prompt_body_sha256": body_sha,
               "manifest": {"id": manifest["id"], "parts": manifest["parts"]},
               "typecheck": "ran" if typed is not None else "skipped (no petta package)",
               "checks": {"examples": checks["examples"], "findings": checks["findings"],
                          "pending": checks["pending"], "shared": checks["shared"], "phrases": checks["phrases"]},
               "orphans": orphans, "templates": collections.OrderedDict()}
    os.makedirs(args.out_dir, exist_ok=True)
    for tid in templates:
        sub = [r for r in rows if r["template"] == tid]
        with open(os.path.join(args.out_dir, f"{tid}.scores.jsonl"), "w", encoding="utf-8") as fh:
            for r in sorted(sub, key=lambda r: (r["section"], r["key"], r["run"] or 0)):
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        sections = collections.OrderedDict()
        for section in ("held_out", "shown"):
            srows = [r for r in sub if r["section"] == section]
            if srows:
                sections[section] = summarize(srows)
        summary["templates"][tid] = sections
    with open(os.path.join(args.out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, ensure_ascii=False)
    report = render_report(summary, rows)
    with open(os.path.join(args.out_dir, "REPORT.md"), "w", encoding="utf-8") as fh:
        fh.write(report)
    n_fail = sum(1 for r in rows if not r["pass"])
    hard = [f for f in checks["findings"]]
    print(f"scored {len(rows)} records over {len(templates)} template(s): {len(rows) - n_fail} pass, {n_fail} fail"
          f" · advisory lints {sum(len(r.get('advisory') or []) for r in rows)}"
          f" · catalog checks: {len(hard)} finding(s), {len(checks['pending'])} pending target(s)"
          f" · typecheck {summary['typecheck']} · report {_show(os.path.join(args.out_dir, 'REPORT.md'))}")
    return 1 if (n_fail or hard) else 0


# --------------------------------------------------------------------------
# the report
# --------------------------------------------------------------------------


def _checks_lines(checks: dict) -> list[str]:
    out = [f"{checks['examples']} examples checked; findings: {len(checks['findings'])}"]
    for f in checks["findings"]:
        out.append(f"- {f['kind']} · {f['template']} · \"{f['text']}\" — {f['detail']}")
    if checks["pending"]:
        out.append("")
        out.append("Pending abstain targets (templates to write; each line = the sentences waiting for it):")
        for target, lst in checks["pending"].items():
            out.append(f"- `{target}` ← " + "; ".join(f"{d['template']}: \"{d['text']}\"" for d in lst))
    if checks["shared"]:
        out.append("")
        out.append("Sentences two templates claim with the same expected atoms (composition, fine):")
        for s in checks["shared"]:
            out.append(f"- \"{s['text']}\" — {', '.join(s['templates'])}")
    if checks.get("phrases"):                           # (a summary stored before this check carries none)
        ph, name = checks["phrases"], f"suite/{os.path.basename(PHRASES)}"
        out.append("")
        out.append(f"tested phrases: {ph['spans']} held against the prompt — {ph['reword'] + ph['accepted']} recorded as standing in it "
                   f"({name}: {ph['reword']} to word differently, {ph['accepted']} accepted)")
        for e in ph["settled"]:
            out.append(f"- recorded and no longer found, take the entry out of {name}: {e['template']} · \"{e['text']}\" «{e['phrase']}»")
    if "freshness" in checks:                           # a live check (a stored summary carries none)
        fr = checks["freshness"]
        out.append("")
        out.append("freshness: not checked" if fr is None else
                   f"freshness: held against {fr['sentences']} sentences — the legacy prompt and the goldens: {fr['files']} of "
                   f"{fr['of']} files here; corpora: {fr['corpora']} files; the coverage sample: {fr['samples']} files")
    return out


def render_report(summary: dict, rows: list[dict]) -> str:
    L: list[str] = []
    add = L.append
    add("# Suite report")
    add("")
    add(f"prompt `{summary['prompt']}` (body sha256 {(summary.get('prompt_body_sha256') or '')[:16]}) · "
        f"manifest {(summary.get('manifest') or {}).get('id', '—')} · type check: {summary['typecheck']}")
    add("")
    add("## Catalog checks")
    add("")
    L.extend(_checks_lines(summary["checks"]))
    if summary.get("orphans"):
        add("")
        add("Stored records whose sentence is no longer in the catalog (ignored): " + ", ".join(summary["orphans"]))
    add("")
    for tid, sections in summary["templates"].items():
        for section, s in sections.items():
            add(f"## {tid} — {section}")
            add("")
            st = ", ".join(f"{k} {v}" for k, v in sorted(s["status"].items()))
            add(f"{s['cases']} cases, {s['records']} records ({st}; stale prompt {s['stale_prompt']}; "
                f"stale manifest {s.get('stale_manifest', 0)}, unstamped {s.get('unstamped', 0)}) · "
                f"{'; '.join(s['models']) or 'no model recorded'}")
            add("")
            add("| category | cases | runs | fired | exact | pass |")
            add("|---|---|---|---|---|---|")
            for cat, d in s["by_category"].items():
                if cat in FIRING:
                    add(f"| {cat} | {d['cases']} | {d['runs']} | {d['fired']} | {d['exact']} | {d['pass']} |")
                else:
                    add(f"| {cat} | {d['cases']} | {d['runs']} | {d['false_fires']} (false fires) | – | {d['pass']} |")
            add("")
            sel, fill, stab, tc, u = s["selection"], s["fill"], s["stability"], s["typecheck"], s["usage"]
            add(f"- selection: fire cases fired {sel['fired']}/{sel['fire_runs']} · abstain cases false fires "
                f"{sel['false_fires']}/{sel['abstain_runs']}")
            add(f"- fill: exact {fill['exact']}/{fill['fired']} among fires")
            add(f"- stability: pairwise agreement {stab['pairwise_agreement']} ({stab['cases']} cases, {stab['pairs']} pairs), "
                f"unanimous {stab['unanimous']}/{stab['cases']}")
            add(f"- type check: {tc['passed']}/{tc['checked']} emitted parses type")
            add("- graph lints: " + (", ".join(f"{k} {v}" for k, v in sorted(s["lints"].items())) or "none"))
            add("- advisory lints (reported, never a failure): "
                + (", ".join(f"{k} {v}" for k, v in sorted(s.get("advisory", {}).items())) or "none"))
            for r in sorted((r for r in rows if r["template"] == tid and r["section"] == section and r.get("advisory")),
                            key=lambda r: (r["key"], r["run"] or 0)):
                add(f"  - r{r['run']} \"{r['text']}\": " + "; ".join(f"{f['kind']}: {f['detail']}" for f in r["advisory"]))
            sp = s.get("spans") or {}
            if sp.get("instances"):
                add(f"- spans: {sp['with_span']}/{sp['instances']} instances carry one · missing {sp['missing']} · "
                    f"not verbatim {sp['not_verbatim']} · malformed {sp['malformed']} (a missing or non-verbatim span fails the record)")
            cached = f" · cached {u['cached']:,} ({u['cached'] / u['input']:.0%} of the input)" if u.get("cached") and u["input"] else ""
            if u.get("cache_write") is not None:
                cached += f" · written to the cache {u['cache_write']:,}"
            add(f"- usage: {u['calls']} calls · in {u['input']:,}{cached} · out {u['output']:,} · thinking {u['thinking']:,} "
                f"(calls with thought tokens: {u['thinking_calls']})" + (f" · null slots {s['null_slots']}" if s["null_slots"] else ""))
            if s["issues"]:
                add(f"- issues reported by the parser: {len(s['issues'])}")
                for i in s["issues"]:
                    add(f"  - {i.get('code')} · {i.get('where')} · r{i['run']} \"{i['sentence']}\": {i.get('text')}")
            else:
                add("- issues reported by the parser: none")
            add("")
            abst = [r for r in rows if r["template"] == tid and r["section"] == section and r["category"] == "abstain"]
            if abst:
                add("Abstain cases (what the parser did, per run):")
                by_key = collections.OrderedDict()
                for r in sorted(abst, key=lambda r: (r["key"], r["run"] or 0)):
                    by_key.setdefault(r["text"], []).append(r)
                for text, rs in by_key.items():
                    exp = rs[0].get("target") and f"target `{rs[0]['target']}`" or (rs[0].get("gap") and f"gap {rs[0]['gap']}") or "?"
                    what = []
                    for r in rs:
                        fired = ", ".join(f"{k}×{v}" for k, v in sorted((r.get("fired") or {}).items()))
                        codes = ", ".join(r.get("codes") or [])
                        what.append(f"r{r['run']} {r.get('outcome', r['status'])} [{fired or 'nothing fired'}"
                                    + (f"; unmapped {codes}" if codes else "") + "]")
                    add(f"- \"{text}\" ({exp}): " + " · ".join(what))
                add("")
            bad = [r for r in rows if r["template"] == tid and r["section"] == section and not r["pass"]]
            if bad:
                add("Mismatches:")
                for r in sorted(bad, key=lambda r: (r["category"], r["key"], r["run"] or 0)):
                    line = f"- {r['category']} · \"{r['text']}\" · r{r['run']}: " + "; ".join(r["reasons"])
                    d = r.get("diff")
                    if d:
                        if d["only_expected"]:
                            line += " · only expected: " + ", ".join(f"`{x}`" for x in d["only_expected"])
                        if d["only_parse"]:
                            line += " · only parse: " + ", ".join(f"`{x}`" for x in d["only_parse"])
                        if d["kinds"]:
                            line += f" · kinds: {', '.join(d['kinds'])}"
                    if r.get("problems"):
                        line += " · " + "; ".join(r["problems"][:3])
                    if r.get("type_findings"):
                        line += " · C9: " + "; ".join(f["statement"] for f in r["type_findings"][:2])
                    if r["category"] == "abstain" and r.get("fired"):
                        line += " · fired: " + ", ".join(f"{k}×{v}" for k, v in sorted(r["fired"].items()))
                    add(line)
                add("")
            else:
                add("Mismatches: none")
                add("")
    return "\n".join(L).rstrip("\n") + "\n"


# --------------------------------------------------------------------------
# cli
# --------------------------------------------------------------------------


def _add_common(ap):
    ap.add_argument("--template", action="append", default=[], help="template id (repeatable)")
    ap.add_argument("--all", action="store_true", help="every template (collect: in the catalog; score: with stored records)")
    ap.add_argument("--raw-dir", default=RAW_DIR, help="where run records are stored")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="catalog-wide checks (no LLM call)")
    c.add_argument("--no-freshness", action="store_true", help="skip the sentence-freshness check against prompt.txt / goldens / corpora")
    k = sub.add_parser("collect", help="send the held-out cases to the parser and store the run records")
    _add_common(k)
    k.add_argument("--section", choices=("held_out", "shown", "both"), default="held_out",
                   help="which examples to send (shown = a teach-to-the-test smoke, not a regression)")
    k.add_argument("--runs", type=int, default=3)
    k.add_argument("--only", default=None, help="only cases whose text contains this (case-insensitive)")
    k.add_argument("--category", action="append", default=[], choices=CATEGORIES,
                   help="only cases of this category (repeatable), e.g. --category abstain after an instruction change")
    k.add_argument("--limit", type=int, default=None, help="at most this many calls")
    k.add_argument("--delay", type=float, default=0.0, help="seconds between calls")
    k.add_argument("--force", action="store_true", help="re-request cases that already have a stored reply")
    k.add_argument("--no-prime", action="store_true",
                   help="do not prime the provider's cache with the catalog (the default primes once at the start and again whenever a reply shows no cached tokens)")
    k.add_argument("--failed", action="store_true",
                   help="only the cases with a failing row in the current scores file (implies --force for them): "
                        "re-collect what the last score flagged, e.g. abstain cases whose target template now exists")
    k.add_argument("--out-dir", default=OUT_DIR, help="where the scores files are (for --failed)")
    k.add_argument("--dry-run", action="store_true", help="show the plan and the first request; call nothing")
    k.add_argument("--parse-script", default=PARSE_SCRIPT)
    load_parse_script(PARSE_SCRIPT).add_provider_args(k)
    s = sub.add_parser("score", help="score the stored records and write the report")
    _add_common(s)
    s.add_argument("--out-dir", default=OUT_DIR)
    s.add_argument("--prompt", default=os.path.join(TEMPLATES, "generated", "PROMPT_CATALOG.txt"),
                   help="the current instruction set, to flag records collected under another one")
    args = ap.parse_args(argv)

    catalog = CAT.load()
    if args.cmd == "check":
        checks = catalog_checks(catalog, freshness=not args.no_freshness)
        print("\n".join(_checks_lines(checks)))
        return 1 if checks["findings"] else 0
    if not args.template and not args.all:
        print("error: give --template <id> (repeatable) or --all", file=sys.stderr)
        return 2
    if args.cmd == "collect":
        return collect(args, catalog)
    return score(args, catalog)


if __name__ == "__main__":
    sys.exit(main())
