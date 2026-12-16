"""THE ENGINE RUNNER: statements, background rules and candidate rules in a PeTTaChainer space, asked "does this
space derive that pattern?" (§5: evidence by execution; §5.4's pair classification; §5.2's contrast tests later).
Pure Python apart from the engine itself, so it runs in the chainer's own environment, with this repository's root
on the path::

    cd <the PeTTaChainer checkout> && PYTHONPATH=<this repo> .venv/bin/python -m fusenf.mine.chainer run \\
        JOBS.jsonl RESULTS.jsonl --background BACKGROUND.json [--workers 4] [--steps 400] [--chunk 5] [--memory-mb 3500]

A JOB is one JSON line ``{"id", "statements": [...], "extra": [rules], "queries": [{"id", "q"}], "steps"?}``: a
fresh space holds the background (its statements, loaded once per job without the per-statement check: they are
the catalog's generated rules), the job's statements and the mined rules — its extra rules and the background's
``rules`` — (each checked; a refusal is reported, never hidden), and every query is asked as written
(``(: $prf <pattern> $tv)``). A RESULT is one JSON line ``{"id", "results": {query id: [proof lines]}, "refused":
[...], "seconds"}``, with ``"instances"`` and ``"chain_cut"`` where they apply (below).

THE ENGINE is upstream PeTTaChainer master, and each job is run as that engine's consumer protocol says
(``templates/README.md``; ``tmpl.answers.chainer``): the engine is told its predicates and its specializing heads
before anything is loaded, the job's statements and queries — written in the emitter's notation — are put into that
engine's spelling at this boundary (``tmpl.reason.lowered``: a narrowed class as one symbol with its definitions, a
question's "someone else" guard), and the text's class symbols are declared after the background and before the
statements. A BACKGROUND NAMES ITS ENGINE: it is a JSON object, ``{"target": "pettachainer-master", "statements":
[...], "rules": [...]}`` (``rules``: the mined rules a round loads into every space, when it has any). A plain list of
statements was the form of the engine line this repository ran before; it is refused (``background_of``), so that a
result computed on that engine is never read as this one's — the two forms have different fingerprints, and a result
stored under the old one is stale.

A MINED RULE is written in the emitter's notation too (``fusenf.mine.align``), and it is put into the engine's
spelling here as well (``handed_on``), in one of three ways:

  * a rule that names no narrowed class is loaded as it is written, after the job's statements;
  * a rule whose narrowed classes are all ground — ``(Implication (Member $v1 (Narrow player (Mod soccer))) …)`` — is
    handed on as a statement of the job, so that the lowering of the statements gives each class its one symbol, its
    definitions and its declaration, and the rule its conditional truth value;
  * a rule with a variable inside a narrowed class, a class FAMILY — ``(Implication (Member $v1 (Narrow $k1 (Member
    little))) (Member $v1 (Narrow $k1 (Member young))))``: "little" rewritten whatever the noun — has no one symbol
    for its classes, and that engine refuses it as written (a ``Member`` class is a symbol there). It is handed on as
    its INSTANCES IN THE JOB: each narrowed class of its premise that holds a variable is matched against the ground
    narrowed classes the job's statements name, a match binds the variables throughout the rule, and the bound rule
    is a statement of the job named ``<rule>__i<k>``. For a job that states ``(Member sk_girl_1 (Narrow girl (Member
    little)))`` the engine gets::

        (: <rule>__i1 (Implication (Member $v1 girl__member_little) (Member $v1 girl__member_young)) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))
        (: kind__girl__member_young (Inheritance girl__member_young girl) (STV 1.0 0.99))
        (: by_1__girl__member_young (NarrowBy girl__member_young (Is young)) (STV 1.0 0.99))

    No other instance could fire in that space: a fact's class is one that a statement names or that a rule of the
    job concludes. So the classes the handed-on rules conclude join the job's classes and the matching is repeated —
    two rewrites inside one class chain, as unification chained them on the engine line before — for ``CHAIN`` rounds
    at most (a job whose last round still concluded a new class says ``"chain_cut"``). A rule that no class of the
    job matches has nothing to do there and is not loaded. The same instance from two rules is stated once.

A pattern is matched POSITION BY POSITION, as unification matched it, against a class as the emitter writes it: the
restrictions under ``And`` in their canonical order (``tmpl.lower_pettachainer.restrictions``), which a concluded
class is put into as well. So ``(Narrow $k1 (And (Member black) (Member $k2)))`` reaches the classes whose other
adjective sorts after "black", and not the others — the reach the rule had before; matching the restrictions as a
set would reach both (measured on the 1,591 round-2 jobs of the stored parses that hold such a rule: 19 instances
more). What this boundary cannot write is REFUSED here, in the result's ``refused`` with its reason, like a refusal of
the engine's: a narrowed class of a rule's conclusion with a variable that no narrowed class of its premise binds
— ``(Member $v1 (Narrow hospital (Mod (sk_p54_… $v1 $v2))))``, a class named after an individual the rule makes — has
no symbol; and a rule over a narrowed class is handed on only with the conditional truth value the lowering writes
for a rule. A refused instance names its rule (``"rule"``).

The run is RESUMABLE and a result is kept only for the job it was computed from: every result carries its job's
FINGERPRINT (``"job"``: the statements, the extra rules, the queries, the steps and the background, hashed — and,
where a job or its background holds mined rules, the form in which they are handed on, ``RULE_FORM``), a job
whose stored result has the fingerprint it has now is not run again, and a stored result whose job has changed (or
gone) is dropped. So after a change upstream only the jobs that the change touches run again. The run SURVIVES a
crash: jobs go to worker processes in chunks, each worker with an address-space limit (``--memory-mb``, so a runaway
query fails in its own process); a worker that writes no result for ``--job-seconds`` is stopped and its job split
into one job per query, so a slow query costs only itself (``"ERROR timeout"``); a job that kills its worker twice
gets a result with ``"error"``. Progress goes to stdout. A CHUNK is the jobs one worker process runs before the next
process starts (``--chunk``): on this engine a job costs more with every knowledge base its process has built before
it (measured on 97 jobs of the stored parses, 2026-12-15: the first job of a process 16 s for the start, then 2.6 s
rising by about a second a job to 24 s at the 25th; every answer the same either way), so a mean job took 13.7 s in
chunks of 25 and 18.6 s alone — and 7.5 s in chunks of 5, over the 6,354 jobs of that round.

An ENGINE ERROR on a question — the engine raising while it answers; under the address-space limit a runaway query
ends as "Stack limit … exceeded" — is trusted only from a process that was asked nothing else, and nothing is trusted
from a process after one. Measured on the 4,222 jobs of round 2 of the stored parses (2026-12-15, while the align step
named an individual that a rule makes by every variable of the premise; with the names it writes now, no question of
that round ends so): 14 questions ended in that error after their job's earlier questions; asked ONE QUESTION A
PROCESS, 10 of them are answered and 4 keep the error; and the job asked next in the process of five such errors came
back with one more error and with a right proof at confidence 0.0, where alone it answers both. So a worker stops at a
job's first engine error and writes nothing for that job: the job is asked again one question a process (its result
carries ``"split"``, like a stalled job's), the rest of its chunk goes to a fresh process, and a stored result that
holds an engine error without having been asked that way is run again. An error that stays is the question's own: the
result keeps it, and the run's summary counts those questions over the whole results file (``"query_errors"``).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

from . import REPO
from tmpl import answers as ANS, lower_pettachainer as LOW, reason as RSN  # noqa: E402  (pure Python; templates/ is on the path)

MASTER = LOW.MASTER
RULES_PATH = os.path.join(REPO, "templates", "generated", "seeded_rules.pettachainer-master.metta")
#: The form in which a mined rule is handed on (``handed_on``; the module doc): part of the fingerprint of every job
#: that holds one, so that a result computed under another form is stale. To be changed with the form.
RULE_FORM = "instances-1"
#: The rounds of matching a job's classes get (``handed_on``): the rewrites that chain inside one class. Over the 4,222
#: round-2 jobs of the stored parses (2026-12-15) one round leaves 99 jobs short of an instance, two rounds 2 jobs,
#: three none, and the fourth concludes no new class in any job: this is twice what they need.
CHAIN = 8
CHUNK = 5                             # the jobs of one worker process (the module doc: the measurement)
#: A worker's exit codes when an engine error ends its process (``_worker``): the job that hit it was written (a single
#: question, asked first in its process), or was not and is asked again one question a process.
ERROR_WRITTEN, ERROR_AGAIN = 75, 76
_TV = re.compile(r"\(STV ([0-9.e-]+) ([0-9.e-]+)\)\)$")
_ID = re.compile(r'^\{"id": "((?:[^"\\]|\\.)*)"')
_INSTANCE = re.compile(r"__i[0-9]+$")

try:
    from pettachainer import PeTTaChainer  # type: ignore
except Exception:  # not the chainer's environment
    PeTTaChainer = None


def available() -> bool:
    return PeTTaChainer is not None


def seeded_rules() -> list[str]:
    """The catalog's background rules as generated for the engine, one s-expression each (comments dropped)."""
    out, depth, start = [], 0, None
    text = "\n".join(ln for ln in open(RULES_PATH, encoding="utf-8").read().splitlines() if not ln.strip().startswith(";"))
    for i, ch in enumerate(text):
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and start is not None:
                out.append(text[start:i + 1])
                start = None
    return out


def tv(result) -> tuple[float, float] | None:
    m = _TV.search(result[0]) if result else None
    return (float(m.group(1)), float(m.group(2))) if m else None


# ------------------------------------------------------------------------------------------------ mined rules

def _var(x) -> bool:
    return isinstance(x, str) and x.startswith("$")


def _vars(t, out: set | None = None) -> set:
    """The variables of a term."""
    out = set() if out is None else out
    if isinstance(t, list):
        for x in t:
            _vars(x, out)
    elif _var(t):
        out.add(t)
    return out


def _narrowed(t, out: list | None = None) -> list:
    """The narrowed classes ``(Narrow N R)`` of a term, the outermost ones: a class inside another is part of it."""
    out = [] if out is None else out
    if isinstance(t, list):
        if len(t) == 3 and t[0] == "Narrow":
            out.append(t)
        else:
            for x in t:
                _narrowed(x, out)
    return out


def _match(pattern, term, env: dict) -> dict | None:
    """The bindings under which ``pattern`` (variables in it alone) is ``term``, position by position, given those of
    ``env``; None when it is not."""
    if _var(pattern):
        if pattern in env:
            return env if env[pattern] == term else None
        return {**env, pattern: term}
    if isinstance(pattern, list):
        if not isinstance(term, list) or len(pattern) != len(term):
            return None
        for p, t in zip(pattern, term):
            env = _match(p, t, env)
            if env is None:
                return None
        return env
    return env if pattern == term else None


def _bound(t, env: dict):
    if isinstance(t, list):
        return [_bound(x, env) for x in t]
    return env.get(t, t) if _var(t) else t


def _as_written(t):
    """A term with the restrictions of every ground narrowed class in the emitter's order
    (``tmpl.lower_pettachainer.restrictions``), so that one class has one text."""
    if not isinstance(t, list):
        return t
    t = [_as_written(x) for x in t]
    if len(t) == 3 and t[0] == "Narrow" and isinstance(t[2], list) and t[2][:1] == ["And"] and not _vars(t):
        t = [t[0], t[1], ["And"] + LOW.restrictions(t[2])]
    return t


def _classes_named(statements: list[str]) -> dict:
    """The ground narrowed classes that statements name: text → term, in the order of first mention."""
    out: dict = {}
    for st in statements:
        try:
            tree = ANS.parse(st)
        except (IndexError, ValueError):
            continue
        for n in _narrowed(tree):
            if not _vars(n):
                n = _as_written(n)
                out.setdefault(ANS.render(n), n)
    return out


def _not_written(term, tv) -> str | None:
    """Why a mined rule over a narrowed class cannot be handed on (the module doc), or None."""
    if not (isinstance(term, list) and len(term) == 3 and term[0] == "Implication"):
        return "a narrowed class in a statement that is no rule: (Implication <premise> <conclusion>) is handed on"
    if not (isinstance(tv, list) and len(tv) == 3 and tv[0] == "CTV" and isinstance(tv[1], list) and len(tv[1]) == 3
            and tv[1][0] == "STV" and ANS.render(tv[2]) == LOW.MASTER_RULE_BRANCH):
        return (f"a rule over a narrowed class is handed on with the conditional truth value the lowering writes for a rule, "
                f"(CTV (STV s c) {LOW.MASTER_RULE_BRANCH}): this one has {ANS.render(tv)}")
    held = set()
    for n in _narrowed(term[1]):
        _vars(n, held)
    free = sorted(set().union(*[_vars(n) for n in _narrowed(term[2])] or [set()]) - held)
    if free:
        return (f"no class symbol: a narrowed class of the conclusion holds {' '.join(free)}, which no narrowed class of the "
                f"premise binds")
    return None


def handed_on(statements: list[str], rules: list[str]) -> dict:
    """The mined rules of one job as the engine takes them (the module doc), given the job's statements in the
    emitter's notation: ``{"plain": [the rules to load as written], "statements": [the rules and the instances to
    lower with the job's statements, in the emitter's notation], "of": {the name of each of those: its rule as
    written}, "instances": {a class family's name: how many instances}, "refused": [{"statement": a rule this
    boundary cannot write, "error": why}], "chain_cut": the last round of matching still concluded a new class}``.
    A rule given twice (by a job and by its background) is handed on once."""
    plain, refused, work = [], [], []
    for rule in dict.fromkeys(rules):
        try:
            tree = ANS.parse(rule)
        except (IndexError, ValueError):
            tree = None
        if not (isinstance(tree, list) and len(tree) == 4 and tree[0] == ":") or not _narrowed(tree[2]):
            plain.append(rule)                                    # nothing for this boundary: the engine's own check reads it
            continue
        why = _not_written(tree[2], tree[3])
        if why:
            refused.append({"statement": rule, "error": why})
            continue
        work.append({"rule": rule, "name": tree[1], "term": tree[2], "truth": tree[3][1],
                     "patterns": [n for n in _narrowed(tree[2][1]) if _vars(n)], "made": []})
    classes = _classes_named(statements) if work else {}
    seen: set = set()
    cut = False
    for round_ in range(CHAIN if work else 0):
        concluded: dict = {}
        for w in work:
            envs = [{}]
            for p in w["patterns"]:
                envs = [e for env in envs for c in classes.values() for e in [_match(p, c, env)] if e is not None]
                if not envs:
                    break
            for env in envs:
                inst = _as_written(_bound(w["term"], env))
                text = ANS.render(inst)
                key = (text, w["truth"][1], w["truth"][2])        # the same rule at the same value: one piece of evidence
                if key in seen:
                    continue
                seen.add(key)
                w["made"].append(text)
                for n in _narrowed(inst[2]):
                    concluded.setdefault(ANS.render(n), n)
        new = {k: n for k, n in concluded.items() if k not in classes}
        if not new:
            break
        classes.update(new)
        cut = round_ == CHAIN - 1                                 # concluded in the last round: never matched
    out, of, counts = [], {}, {}
    for w in work:
        s, c = w["truth"][1], w["truth"][2]
        for k, text in enumerate(w["made"], 1):
            name = f"{w['name']}__i{k}" if w["patterns"] else w["name"]
            out.append(f"(: {name} {text} (STV {s} {c}))")
            of[name] = w["rule"]
        if w["patterns"] and w["made"]:
            counts[w["name"]] = len(w["made"])
    return {"plain": plain, "statements": out, "of": of, "instances": counts, "refused": refused, "chain_cut": cut}


def rule_name(name: str) -> str:
    """The name of the mined rule that a statement of a proof belongs to: an instance ``<rule>__i<k>`` (``handed_on``)
    is its rule's, any other name is itself."""
    return _INSTANCE.sub("", name)


class Engine:
    """One chainer space: the seeded rules (unless ``rules=False``), plus facts and candidate rules. Facts, candidate
    rules and patterns are given in the emitter's notation; the engine gets them in its spelling, built as its
    protocol says (the module doc). A candidate rule this boundary cannot write is an error here."""

    def __init__(self, facts: list[str] = (), extra: list[str] = (), rules: bool = True):
        if PeTTaChainer is None:
            raise RuntimeError("pettachainer is not importable here: run under the chainer's environment")
        self.added = 0
        handed = handed_on(list(facts), list(extra))
        if handed["refused"]:
            raise ValueError(f"{handed['refused'][0]['error']}: {handed['refused'][0]['statement']}")
        low = RSN.lowered(list(facts) + handed["statements"], [], MASTER)
        self.h = ANS.chainer(LOW.predicates(MASTER), LOW.specializing(MASTER))
        self._load(seeded_rules() if rules else [])
        for name in low["classes"]:                                  # the text's classes: after the rules, before its statements
            self.h.set_positive_only_predicate(name)
        self._load(low["statements"] + low["definitions"] + handed["plain"])

    def _load(self, atoms):
        for a in atoms:
            self.h.add_atom(a)
            self.added += 1

    def query(self, pattern: str, steps: int = 400):
        """A proof query ``(: $prf <pattern> $tv)``; returns the chainer's answers (a list, possibly empty)."""
        return self.h.query(LOW.query(ANS.parse(f"(: $prf {pattern} $tv)")[2], MASTER), steps=steps, timeout_sec=0)

    def derives(self, pattern: str, steps: int = 400) -> tuple[bool, tuple | None]:
        res = self.query(pattern, steps)
        return (bool(res), tv(res))


# ------------------------------------------------------------------------------------------------ batch jobs

def background_of(background) -> dict:
    """A background in its one form, ``{"target": "pettachainer-master", "statements": [...]}``: the engine it is for,
    named — with ``"rules"`` when it holds mined rules, which are handed on with each job's own (``handed_on``). No
    background (None, or nothing in it) is an empty one for that engine. Anything else is refused — a plain
    list of statements was the form of the engine line this repository ran before, and a result computed there must
    never be read as this engine's."""
    if background is None or (isinstance(background, (list, dict)) and not background):
        return {"target": MASTER, "statements": []}
    if isinstance(background, dict) and background.get("target") == MASTER:
        return background
    raise ValueError('a background names its engine: {"target": "pettachainer-master", "statements": [...]} — a plain list of '
                     "statements was the form of the retired engine line, and what was computed with one is not this "
                     "engine's result (the paraphrase step's align writes the background again)")


def background_target(background) -> str:
    """The engine a background is for (``background_of``)."""
    return background_of(background)["target"]


def background_statements(background) -> list[str]:
    return list(background_of(background).get("statements") or [])


def background_rules(background) -> list[str]:
    """The mined rules a background holds: handed on in every job, with the job's own (``handed_on``)."""
    return list(background_of(background).get("rules") or [])


def background_fingerprint(background) -> str:
    """A background as one short string; one that holds mined rules, with the form they are handed on in."""
    bg = background_of(background)
    if bg.get("rules"):
        bg = {**bg, "rule_form": RULE_FORM}
    return hashlib.md5(json.dumps(bg, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def fingerprint(job: dict, background: str, steps: int = 400) -> str:
    """What a job's result depends on, as one short string: its statements, its extra rules — and with them the form
    they are handed on in —, its queries (ids and text), the steps, and the background's fingerprint. A job without
    a rule of its own has the fingerprint it had before there was such a form."""
    body = [list(job.get("statements") or []), list(job.get("extra") or []),
            [[q["id"], q["q"]] for q in job.get("queries") or []], int(job.get("steps") or steps), background]
    if job.get("extra"):
        body.append(RULE_FORM)
    return hashlib.md5(json.dumps(body, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


def is_engine_error(answer) -> bool:
    """Whether a question's answer is an engine error (a stalled question's ``"ERROR timeout"`` is the runner's own
    mark, not the engine's)."""
    return bool(answer) and str(answer[0]).startswith("ERROR ") and list(answer) != ["ERROR timeout"]


def engine_error(result: dict) -> bool:
    """Whether a job's result holds an engine error on a question."""
    return any(is_engine_error(a) for a in (result.get("results") or {}).values())


def asked_alone(result: dict) -> bool:
    """Whether a job's result can be read as it is stored: it holds no engine error, or its questions were each asked
    in a process of their own (``"split"``) — see the module doc."""
    return bool(result.get("split")) or not engine_error(result)


def run_job(job: dict, background, steps: int = 400, background_fp: str | None = None, first_error_ends: bool = False) -> dict:
    """One job in a fresh space (see the module doc). ``first_error_ends``: nothing more is asked after a question's
    engine error (a worker's way: its process is not trusted any further, and the job is asked again)."""
    t0 = time.time()
    stored = background_statements(background)                    # refuses a background that names no engine
    own = list(job.get("statements") or [])
    handed = handed_on(own, list(job.get("extra") or []) + background_rules(background))
    refused = list(handed["refused"])                             # what this boundary cannot write: reported like a refusal
    low = RSN.lowered(own + handed["statements"], [q["q"] for q in job.get("queries") or []], MASTER)
    statements, asked = low["statements"] + low["definitions"], low["queries"]
    h = ANS.chainer(LOW.predicates(MASTER), LOW.specializing(MASTER))
    if stored:
        h.add_atoms_no_check(stored)
    for name in low["classes"]:                                   # the text's classes: after the rules, before its statements
        h.set_positive_only_predicate(name)
    for st in statements + handed["plain"]:
        try:
            h.add_atom(st)
        except Exception as exc:                                  # an engine refusal is reported, never hidden
            entry = {"statement": st, "error": str(exc).splitlines()[0][:200] if str(exc) else type(exc).__name__}
            rule = handed["of"].get(st.split(" ", 2)[1]) if st.startswith("(: ") and st.count(" ") >= 2 else None
            if rule is not None:
                entry["rule"] = rule                              # a handed-on statement: the mined rule it is
            refused.append(entry)
    n = int(job.get("steps") or steps)
    results = {}
    for q, text in zip(job.get("queries") or [], asked):
        try:
            results[q["id"]] = [str(x) for x in h.query(text, steps=n, timeout_sec=0)]
        except Exception as exc:
            results[q["id"]] = [f"ERROR {str(exc).splitlines()[0][:200] if str(exc) else type(exc).__name__}"]
            if first_error_ends:
                break
    fp = fingerprint(job, background_fingerprint(background) if background_fp is None else background_fp, steps)
    out = {"id": job["id"], "job": fp, "results": results, "refused": refused}
    if handed["instances"]:
        out["instances"] = handed["instances"]                    # a class family's name → its instances in this job
    if handed["chain_cut"]:
        out["chain_cut"] = True
    return {**out, "seconds": round(time.time() - t0, 3)}


def _done_ids(path: str) -> set:
    out = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.add(json.loads(line)["id"])
                except (ValueError, KeyError):
                    continue                                       # a line cut by a crash
    return out


def _worker(argv) -> int:
    """``worker JOBS IDS OUT BACKGROUND STEPS MEMORY_MB``: run the listed jobs, one result line each. An engine error on
    a question ends the process (see the module doc): its job is written only when it is a single question that was
    asked first here — the error is then the question's own, ``"split": 1`` — and the exit code says which."""
    jobs_path, ids_path, out_path, bg_path, steps, mem = argv
    try:
        import resource
        limit = int(mem) * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    except (ImportError, ValueError, OSError):
        pass
    with open(ids_path, encoding="utf-8") as fh:
        want = [l.strip() for l in fh if l.strip()]
    wanted = set(want)
    jobs = {}
    with open(jobs_path, encoding="utf-8") as fh:
        for line in fh:
            m = _ID.match(line)                                   # a job line starts with its id: no need to parse the rest
            if m and json.loads(f'"{m.group(1)}"') in wanted:
                j = json.loads(line)
                jobs[j["id"]] = j
    background = None
    if bg_path != "-":
        with open(bg_path, encoding="utf-8") as fh:
            background = json.load(fh)
    bg_fp = background_fingerprint(background)
    with open(out_path, "a", encoding="utf-8") as out:
        for n, jid in enumerate(want):
            res = run_job(jobs[jid], background, int(steps), bg_fp, first_error_ends=True)
            failed = engine_error(res)
            if failed:
                if n or len(jobs[jid].get("queries") or []) != 1:
                    return ERROR_AGAIN                             # asked after something else: not this question's own yet
                res["split"] = 1
            out.write(json.dumps(res, ensure_ascii=False) + "\n")
            out.flush()
            if failed:
                return ERROR_WRITTEN
    return 0


def _parts(out_path: str) -> list[str]:
    work = os.path.dirname(os.path.abspath(out_path))
    base = os.path.basename(out_path) + ".part"
    return sorted(os.path.join(work, f) for f in os.listdir(work) if f.startswith(base) and not f.endswith(".log"))


def _job(path: str, jid: str) -> dict | None:
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = _ID.match(line)
            if m and json.loads(f'"{m.group(1)}"') == jid:
                return json.loads(line)
    return None


def settle(jobs_path: str, out_path: str, background_path: str | None, steps: int = 400, dry: bool = False) -> tuple:
    """The jobs of a file against the results stored for them: ``(ids in order, fingerprint per id, the ids whose
    stored result was computed from the job as it stands now, how many stored results were stale)``. A stored result
    that holds an engine error which was not asked one question a process is stale too (``asked_alone``). Unless
    ``dry``, the results file is left holding exactly the valid results — those in the part files of an interrupted
    run folded in, the stale ones dropped — and that run's leftovers are removed."""
    background = None
    if background_path and background_path != "-":
        with open(background_path, encoding="utf-8") as fh:
            background = json.load(fh)
    bg = background_fingerprint(background)
    ids, fp_of = [], {}
    with open(jobs_path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                j = json.loads(line)
                ids.append(j["id"])
                fp_of[j["id"]] = fingerprint(j, bg, steps)
    valid: dict[str, str] = {}
    stale: set = set()
    for path in ([out_path] if os.path.exists(out_path) else []) + _parts(out_path):
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    j = json.loads(line)
                    jid = j["id"]
                except (ValueError, KeyError, TypeError):
                    continue                                       # a line cut by a crash
                if jid in fp_of and j.get("job") == fp_of[jid] and asked_alone(j):
                    valid.setdefault(jid, line if line.endswith("\n") else line + "\n")
                elif "#" not in jid:                               # (a part of a split job is no job of the file)
                    stale.add(jid)
    stale -= set(valid)
    work = os.path.dirname(os.path.abspath(out_path))
    base = os.path.basename(out_path)
    leftovers = [os.path.join(work, f) for f in os.listdir(work) if f.startswith(base + ".part") or f == base + ".split.jobs"] \
        if os.path.isdir(work) else []
    if not dry and (stale or leftovers):
        tmp = out_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as out:
            for jid in ids:
                if jid in valid:
                    out.write(valid[jid])
        os.replace(tmp, out_path)
        for f in leftovers:
            os.unlink(f)
    return ids, fp_of, set(valid), len(stale)


def run(jobs_path: str, out_path: str, background_path: str | None, workers: int = 4, steps: int = 400, chunk: int = CHUNK,
        job_seconds: int = 180, memory_mb: int = 3500, python: str | None = None) -> dict:
    """Run every job of a JSONL file whose stored result is missing or stale (see the module doc); returns the counts.

    A worker that writes no result for ``job_seconds`` is stopped: its job is split into one job per query (written
    beside the results, run like the others), so that one slow query costs only itself; a single-query job that
    stalls gets ``"ERROR timeout"`` for its query. A worker that stops at an engine error (``_worker``) leaves its job
    to be asked again, split the same way with each part in a process of its own, and the rest of its chunk to a
    fresh process. A worker that dies twice on the same job gives that job an error."""
    ids, fp_of, done, stale = settle(jobs_path, out_path, background_path, steps)
    work = os.path.dirname(os.path.abspath(out_path))
    split_path = out_path + ".split.jobs"
    pending = [i for i in ids if i not in done]
    total, t0 = len(pending), time.time()
    print(f"{len(ids)} jobs, {len(done)} with a result{f' ({stale} stale results dropped)' if stale else ''}, "
          f"{total} to run on {workers} workers", flush=True)
    queue = [(jobs_path, pending[k:k + chunk]) for k in range(0, len(pending), chunk)]
    attempts: dict[str, int] = {}
    failed: list[dict] = []
    split_of: dict[str, list[str]] = {}
    running: list[dict] = []
    seq = 0
    py = python or sys.executable
    env = dict(os.environ)
    env["PYTHONPATH"] = REPO + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    last_report = 0.0

    def finished() -> int:                                         # the jobs of the file that this run has completed
        got = {f["id"] for f in failed}
        for p in _parts(out_path):
            got |= _done_ids(p)
        return sum(1 for i in got if "#" not in i) + sum(1 for subs in split_of.values() if all(x in got for x in subs))

    while queue or running:
        while queue and len(running) < workers:
            jobs_file, ids_now = queue.pop(0)
            seq += 1
            fd, ids_file = tempfile.mkstemp(prefix="chainer-ids-", suffix=".txt", dir=work)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write("\n".join(ids_now) + "\n")
            part = f"{out_path}.part{seq:05d}"
            log = open(f"{part}.log", "w", encoding="utf-8")          # a file, never a pipe: a chatty engine cannot block
            proc = subprocess.Popen([py, "-m", "fusenf.mine.chainer", "worker", jobs_file, ids_file, part, background_path or "-",
                                     str(steps), str(memory_mb)], env=env, stdout=subprocess.DEVNULL, stderr=log)
            now = time.time()
            running.append({"proc": proc, "ids": ids_now, "jobs": jobs_file, "file": ids_file, "part": part, "log": log,
                            "start": now, "last": now, "size": 0})
        time.sleep(0.5)
        for r in list(running):
            code = r["proc"].poll()
            size = os.path.getsize(r["part"]) if os.path.exists(r["part"]) else 0
            if size > r["size"]:
                r["size"], r["last"] = size, time.time()
            stalled = code is None and time.time() - r["last"] > job_seconds + (30 if r["size"] == 0 else 0)   # (+ the library load)
            if code is None and not stalled:
                continue
            if stalled:
                r["proc"].kill()
                r["proc"].wait()
            r["log"].close()
            with open(f"{r['part']}.log", encoding="utf-8", errors="replace") as fh:
                err = fh.read()[-4000:]
            os.unlink(f"{r['part']}.log")
            running.remove(r)
            os.unlink(r["file"])
            got = _done_ids(r["part"])
            left = [i for i in r["ids"] if i not in got]
            if not left:
                continue
            bad, rest = left[0], left[1:]                          # the job that was running when the worker stopped
            again = not stalled and code == ERROR_AGAIN            # an engine error in `bad`: asked again, a question a process
            if not stalled and code == ERROR_WRITTEN:              # an engine error in the job before `bad`, which is written
                queue[:0] = [(r["jobs"], left)]
                continue
            if stalled or again:
                job = _job(r["jobs"], bad) or {"id": bad, "queries": []}
                if r["jobs"] == jobs_path and len(job.get("queries") or []) > 1:
                    subs = []
                    with open(split_path, "a", encoding="utf-8") as fh:
                        for k, q in enumerate(job["queries"]):
                            sub = {"id": f"{bad}#{k}", "statements": job.get("statements") or [], "extra": job.get("extra") or [],
                                   "queries": [q], "steps": job.get("steps")}
                            fh.write(json.dumps(sub, ensure_ascii=False) + "\n")
                            subs.append(sub["id"])
                    split_of[bad] = subs
                    size = 1 if again else chunk
                    queue[:0] = [(split_path, subs[k:k + size]) for k in range(0, len(subs), size)]
                elif again:
                    queue[:0] = [(r["jobs"], [bad])]               # a single question: alone in its next process
                else:
                    failed.append({"id": bad, "results": {q["id"]: ["ERROR timeout"] for q in job.get("queries") or []}, "refused": [],
                                   "error": f"timeout after {job_seconds} s", "seconds": None})
                if again and rest:
                    queue[:0] = [(r["jobs"], rest)]
                    continue
            else:
                attempts[bad] = attempts.get(bad, 0) + 1
                if attempts[bad] < 2:
                    rest = left
                else:
                    why = (err.strip().splitlines() or [f"exit {code}"])[-1][:300]
                    failed.append({"id": bad, "results": {}, "refused": [], "error": why, "seconds": None})
            if rest:
                half = max(1, len(rest) // 2)
                queue[:0] = [(r["jobs"], rest[:half]), (r["jobs"], rest[half:])] if len(rest) > 1 else [(r["jobs"], rest)]
        if time.time() - last_report > 60 or (not queue and not running):
            last_report = time.time()
            n = finished()
            rate = n / max(1e-9, time.time() - t0)
            eta = (total - n) / rate if rate > 0 else float("inf")
            print(f"  {time.strftime('%H:%M:%S')} {n}/{total} done · {rate * 60:.0f} jobs/min · ETA {eta / 60:.0f} min"
                  f"{f' · {len(failed)} errors' if failed else ''}{f' · {len(split_of)} split' if split_of else ''}", flush=True)
    results: dict[str, dict] = {}
    for p in _parts(out_path):
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                results.setdefault(j["id"], j)
    for f in failed:
        results.setdefault(f["id"], f)
    with open(out_path, "a", encoding="utf-8") as out:                 # the parts merged, a split job put back together
        for jid in ids:
            if jid in done:
                continue
            if jid in split_of:
                parts_ = [results.get(x) or {"results": {}, "refused": []} for x in split_of[jid]]
                job = _job(jobs_path, jid) or {"queries": []}
                merged = {}
                for q, pr in zip(job["queries"], parts_):
                    merged[q["id"]] = (pr.get("results") or {}).get(q["id"], ["ERROR timeout"])
                said: dict = {}                                    # each part loads the same statements: a refusal once
                for pr in parts_:
                    for x in pr.get("refused") or []:
                        said.setdefault(json.dumps(x, ensure_ascii=False, sort_keys=True), x)
                j = {"id": jid, "results": merged, "refused": list(said.values()),
                     **{k: pr[k] for pr in parts_[:1] for k in ("instances", "chain_cut") if k in pr},
                     "seconds": sum(pr.get("seconds") or 0 for pr in parts_), "split": len(split_of[jid]),
                     "timeouts": sum(1 for v in merged.values() if v == ["ERROR timeout"])}
            elif jid in results:
                j = results[jid]
            else:
                continue
            j["job"] = fp_of[jid]
            out.write(json.dumps(j, ensure_ascii=False) + "\n")
    for p in _parts(out_path):
        os.unlink(p)
    if os.path.exists(split_path):
        os.unlink(split_path)
    query_errors = 0                                               # over the whole file, the results kept from before too:
    with open(out_path, encoding="utf-8") as fh:                   # the questions that end in an engine error asked alone
        for line in fh:
            query_errors += sum(1 for a in (json.loads(line).get("results") or {}).values() if is_engine_error(a))
    return {"jobs": len(ids), "kept": len(done), "stale": stale, "ran": total,
            "errors": len([f for f in failed if "#" not in f["id"]]), "split": len(split_of),
            "query_timeouts": len([f for f in failed if "#" in f["id"]]), "query_errors": query_errors,
            "minutes": round((time.time() - t0) / 60, 1)}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["worker"]:
        return _worker(argv[1:])
    if argv[:1] == ["pending"]:                                    # how many jobs would run (no engine, nothing changed)
        ap = argparse.ArgumentParser(prog="python -m fusenf.mine.chainer pending")
        ap.add_argument("jobs")
        ap.add_argument("out")
        ap.add_argument("--background", default=None)
        ap.add_argument("--steps", type=int, default=400)
        a = ap.parse_args(argv[1:])
        ids, _fp, done, stale = settle(a.jobs, a.out, a.background, a.steps, dry=True)
        print(json.dumps({"jobs": len(ids), "kept": len(done), "stale": stale, "to_run": len(ids) - len(done)}))
        return 0
    if argv[:1] == ["run"]:
        ap = argparse.ArgumentParser(prog="python -m fusenf.mine.chainer run")
        ap.add_argument("jobs")
        ap.add_argument("out")
        ap.add_argument("--background", default=None,
                        help='a JSON object {"target": "pettachainer-master", "statements": [...], "rules": [...]}: the '
                             "statements loaded into every space, the mined rules handed on in every job, and the engine "
                             "they are written for")
        ap.add_argument("--workers", type=int, default=4)
        ap.add_argument("--steps", type=int, default=400)
        ap.add_argument("--chunk", type=int, default=CHUNK, help="the jobs one worker process runs before the next starts")
        ap.add_argument("--job-seconds", type=int, default=180, help="a worker silent this long is stopped (its job split)")
        ap.add_argument("--memory-mb", type=int, default=3500)
        a = ap.parse_args(argv[1:])
        if not available():
            print("the chainer is not importable here: run it with the engine's own Python", file=sys.stderr)
            return 2
        print(json.dumps(run(a.jobs, a.out, a.background, a.workers, a.steps, a.chunk, a.job_seconds, a.memory_mb)))
        return 0
    ap = argparse.ArgumentParser(description="query a space of facts (+ the seeded rules) on the chainer")
    ap.add_argument("--facts", required=True, help="a file with one statement per line, or a JSON list")
    ap.add_argument("--extra", default=None, help="a file with candidate rules, one per line")
    ap.add_argument("--query", action="append", required=True, help="a pattern (repeatable)")
    ap.add_argument("--steps", type=int, default=400)
    ap.add_argument("--no-rules", action="store_true")
    args = ap.parse_args(argv)
    if not available():
        print("the chainer is not importable here", file=sys.stderr)
        return 2
    facts = [l.strip() for l in open(args.facts, encoding="utf-8") if l.strip()]
    extra = [l.strip() for l in open(args.extra, encoding="utf-8") if l.strip()] if args.extra else []
    eng = Engine(facts, extra, rules=not args.no_rules)
    out = {}
    for q in args.query:
        ok, t = eng.derives(q, args.steps)
        out[q] = {"derived": ok, "tv": t}
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
