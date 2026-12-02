"""REASONING SETUP — two WORKAROUNDS, written for our engine line and kept on upstream PeTTaChainer master, where the
second is still needed (the kinship closure answers nothing there as the source states it; ``tmpl.rules``) and the
first has not been measured without. Neither changes a record: what NESS receives is the emitter's records as they
are. The jobs are built for upstream master unless a target says otherwise: the statements and the queries in that
engine's spelling (``tmpl.lower_pettachainer``, applied to the view's texts), and what the engine is told before it
loads them (``tmpl.answers``, "upstream master's protocol").

1. THE RESOLVED VIEW (a lowering for reasoning). Every CERTAIN coref link (strength ≥ 0.99: the parser's "certain")
   and every stated identity at that strength ((Same x y): the identity template) merges its first symbol into its
   second, chains followed; the merged Coref statements and the duplicate atoms are
   dropped; a weaker link (likely, unsure) stays a link for the coref rules. Why: each mention is its own symbol and the
   coref rules copy every role across the links, so a chain of compositions multiplies its search per mention; on our
   line the chainer then runs out of memory or loses the nested proofs (2026-11-09 probes on the CLUTRR trial). The
   question's query is read on the same view (its symbols merged the same way).

2. SATURATION (a runner step). The rules of the CLOSURE stage (rules.yaml `stage: closure`: the kinship layers) are
   forward-chained once over the view, before the question is asked; what they derive is loaded beside the statements,
   and the question is asked with the other rules only — a closure rule left beside its own conclusions would count them
   twice. Why: backward chaining alone loses valid proofs three or more compositions deep on our line. The closure is
   acyclic by construction (each layer reads only the layers below it): forward chaining revises an atom again and again
   around a cycle, and one uncertain link then drags every connected truth value down (story 2 of the trial: 0.06–0.31).
   The coref rules stay in the query stage, where backward chaining is cycle-safe. On upstream master the forward run
   needs a far larger step budget since that engine's commit 24236178 (``SATURATION_STEPS``: measured on 33cca343,
   the three-sentence kinship story of ``tests/test_query_engine.py`` derives nothing beyond the stated relations
   with 20,000 steps and everything with 50,000, in about 35 s; its commit b6aacc68 needed 2,000 steps and 1.2 s;
   a four-sentence story of the same test is beyond 50,000 steps there and needs 200,000, about seven minutes),
   and the relations it composes come at about half our line's confidence (two rules reach each of them from the
   same statements, and that engine halves what two such proofs give when their rules hold a computation).

    view(statements, threshold) -> {"statements", "canon"}
    on_view(text, canon)        -> a statement or a query with the merged symbols replaced
    rule_sets(target=…)         -> {"facts", "closure", "query", …}: the catalog's background, lowered, by stage
    lowered(statements, queries, target) -> the view's texts in the target's spelling, and the text's class symbols
    question_job(statements, queries, sets) -> a job for ``tmpl.answers.run_job`` (inside the engine's environment)

    python -m tmpl.reason jobs   --sample SEL --parsed PARSED --out JOBS.json    # one job per block that ends with a question
    (engine)  python -m tmpl.answers run JOBS.json OUT.json
    python -m tmpl.reason report --jobs JOBS.json --results OUT.json             # answers, and the dataset's target if any
"""
from __future__ import annotations

import argparse
import json
import sys

from . import answers as A
from . import lower_pettachainer as LP

CERTAIN = 0.99
MASTER = LP.MASTER
#: the forward-chaining budget of the closure stage, per target (the module doc)
SATURATION_STEPS = {"pettachainer": 2000, MASTER: 50000}


def view(statements: list[str], threshold: float = CERTAIN) -> dict:
    """The resolved view of a text's statements: ``{"statements", "canon"}``. Every certain link joins its two symbols
    in one class (a mention can be linked twice — to its antecedent by coref and to a name by a stated identity); each
    class is named by its member mentioned first in the statements, and ``canon`` maps every other member to it."""
    first: dict = {}
    for i, st in enumerate(statements):
        for tok in A._TOKEN.findall(st):
            if tok.startswith("sk_"):
                first.setdefault(tok, i)
    parent: dict = {}

    def find(s):
        while parent.get(s, s) != s:
            parent[s] = parent.get(parent[s], parent[s])
            s = parent[s]
        return s

    for st in statements:
        p = A.statement_parts(st)
        if p and isinstance(p[1], list) and len(p[1]) == 3 and p[1][0] in ("Coref", "Same") and p[2] and p[2][0] >= threshold \
                and isinstance(p[1][1], str) and isinstance(p[1][2], str):
            a, b = find(p[1][1]), find(p[1][2])
            if a != b:                                      # the class keeps the member mentioned first
                keep, drop = sorted((a, b), key=lambda s: (first.get(s, len(statements)), s))
                parent[drop] = keep

    canon = {k: find(k) for k in list(parent) if find(k) != k}

    def sub(t):
        return [sub(x) for x in t] if isinstance(t, list) else canon.get(t, t)

    out, seen = [], set()
    for st in statements:
        p = A.statement_parts(st)
        if not p:
            out.append(st)
            continue
        name, term, tv = p
        t2 = sub(term)
        if isinstance(t2, list) and len(t2) == 3 and t2[0] in ("Coref", "Same") and t2[1] == t2[2]:
            continue                                        # a merged link: it holds by the merge
        key = A.render(t2)
        if key in seen:
            continue                                        # the same atom again (a second mention's Name …): stated once
        seen.add(key)
        out.append(f"(: {name} {key} (STV {tv[0]} {tv[1]}))" if tv else f"(: {name} {key} {A.render(A.parse(st)[3])})")
    return {"statements": out, "canon": canon}


def on_view(text: str, canon: dict) -> str:
    """A statement or a query text with the view's merged symbols replaced."""
    def sub(t):
        return [sub(x) for x in t] if isinstance(t, list) else canon.get(t, t)
    return A.render(sub(A.parse(text)))


def _told(target: str, seeded: str | None = None) -> dict:
    """What the target's engine is told before it loads anything (upstream master: ``tmpl.lower_pettachainer``);
    nothing for our line."""
    if target != MASTER:
        return {"target": target}
    kw = {"rules": seeded} if seeded else {}
    return {"target": target, "predicates": LP.predicates(target, **kw), "specializing": LP.specializing(target, **kw)}


def rule_sets(path: str | None = None, target: str = MASTER) -> dict:
    """The catalog's background, lowered for the target and split by stage: the lexicon ``facts`` (both stages), the
    ``closure`` rules (forward-chained once) and the ``query`` rules (beside the question); with them the ``target``
    and, for upstream master, the ``predicates`` and the ``specializing`` heads its engine is told first."""
    from . import rules as R                                # noqa: PLC0415 (needs the rules source: our side only)
    rules = R.load(path or R.RULES)
    facts = R.load_facts(path or R.RULES, rules=rules)
    closures = R.load_closures(path or R.RULES, rules=rules)
    out = {"facts": R.statements_of(facts, target), "closure": [], "query": []}
    for r in R.lowered(rules, closures, target):              # the closures unrolled for the target (tmpl.rules)
        out[r["stage"]].append(r["text"])
    told = _told(target)
    if target == MASTER:                                    # from the source, not from a generated file that may be stale
        stale = set(LP._header(LP.CLASSES_LINE, LP.MASTER_RULES)) | set(LP.clause_heads(target).values())
        told["predicates"] = sorted((set(told["predicates"]) - stale) | set(R.rule_classes(rules, facts, closures, target))
                                    | set(R.clause_heads(rules, target).values()))
        told["specializing"] = R.specializing(rules, target, closures)
    return {**out, **told}


def rule_sets_from_files(seeded: str, closure: str, target: str = MASTER) -> dict:
    """The same split read from the generated files of one target (the seeded rules: the facts and the query stage;
    the closure rules: the closure stage) — pure Python, for the engine's environment."""
    with open(seeded, encoding="utf-8") as fh:
        stmts = A.statements_of(fh.read())
    with open(closure, encoding="utf-8") as fh:
        closure_rules = A.statements_of(fh.read())
    rule = [s for s in stmts if "(Implication " in s or "(Equivalence " in s or "(BiImplication " in s]
    return {"facts": [s for s in stmts if s not in rule], "query": rule, "closure": closure_rules, **_told(target, seeded)}


def _classes(tree, out: set):
    """The class symbols of a statement's term: what stands in a class's place under Member or GroupOf, wherever the
    atom is, and both sides of a kind-of definition."""
    if not isinstance(tree, list):
        return
    if len(tree) == 3 and tree[0] in ("Member", "GroupOf") and isinstance(tree[2], str) and not tree[2].startswith(("$", '"')):
        out.add(tree[2])
    if len(tree) == 3 and tree[0] == "Inheritance":
        out.update(x for x in tree[1:] if isinstance(x, str) and not x.startswith(("$", '"')))
    for x in tree:
        _classes(x, out)


def lowered(statements: list[str], queries: list[str], target: str = MASTER) -> dict:
    """Statement texts and query texts (the emitter's notation) in the target's spelling: ``{"statements",
    "definitions", "queries", "classes"}``. For upstream master a narrowed class is one symbol with its definitions
    beside the statements (``tmpl.lower_pettachainer``, here applied to the texts' own trees: a string literal keeps its
    quotes, so the spelling is the records'), and ``classes`` are the text's class symbols, to be declared before its
    statements are loaded. For our engine line the texts are returned as they are."""
    if target != MASTER:
        return {"statements": list(statements), "definitions": [], "queries": list(queries), "classes": []}
    records, plain = [], []
    for st in statements:
        p = A.statement_parts(st)
        if p and p[2] is not None:
            records.append({"name": p[0], "term": p[1], "truth": list(p[2])})
        else:
            plain.append(st)                                # no statement with a truth value: passed on as written
    low = LP.lower({"records": records, "types": {}, "functions": []}, target)
    asked = [LP.query(A.parse(q)[2], target) for q in queries]
    classes: set = set()
    for st in low["statements"] + low["definitions"]:
        _classes(A.parse(st)[2], classes)
    return {"statements": low["statements"] + plain, "definitions": low["definitions"], "queries": asked,
            "classes": sorted(classes | set(low["predicates"]))}


def question_job(statements: list[str], queries: list[str], sets: dict | None = None, steps: int = 2000,
                 threshold: float = CERTAIN) -> dict:
    """A job for ``tmpl.answers.run_job``: the text's statements on the resolved view, the question's queries on the
    same view, the closure stage to saturate first, the query stage beside the question — all in the spelling of the
    rule sets' target (``statements`` and ``queries`` are given in the emitter's notation), with what that target's
    engine is told first."""
    sets = sets if sets is not None else rule_sets()
    target = sets.get("target", "pettachainer")
    v = view(statements, threshold)
    low = lowered(v["statements"], [on_view(q, v["canon"]) for q in queries], target)
    job = {"statements": low["statements"] + low["definitions"], "canon": v["canon"], "queries": low["queries"],
           "rules": sets["facts"] + sets["query"], "steps": steps}
    if target == MASTER:
        job.update({"target": target, "predicates": sets["predicates"], "specializing": sets["specializing"],
                    "classes": low["classes"]})
    if sets["closure"]:
        job["saturate"] = {"facts": sets["facts"], "rules": sets["closure"], "steps": SATURATION_STEPS.get(target, steps)}
    return job


# --------------------------------------------------------------------------
# the runner: blocks that end with a question
# --------------------------------------------------------------------------


def jobs_of(sample: str, parsed: str, steps: int = 2000) -> list[dict]:
    """One job per block of the selection whose last parsed sentence is a question: what the earlier sentences state
    together (``blocks.standing``: a statement a later sentence superseded is withdrawn), the question's queries (as
    the sentence mode read them), the row's task target when the dataset gives one."""
    from . import blocks as B, catalog as CAT    # noqa: PLC0415
    catalog = CAT.load()
    with open(sample, encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    replies = B.read_replies(parsed)
    sets = rule_sets()
    out = []
    for block in B.blocks_of(rows):
        prior, _ = B.walk(block, replies)
        if not prior:
            continue
        recs = B.block_records(prior, catalog)
        last = recs[-1]
        if last.get("kind") != "question" or last["status"] != "ok":
            continue
        statements = [LP.statement(r) for r in B.standing(recs[:-1])]
        asked = last["question"]
        job = question_job(statements, asked["queries"], sets, steps)
        job.update({"doc": block[0].get("doc"), "question": last["text"], "form": asked["form"],
                    "asked": [a["var"] for a in asked["asked"]], "patterns": [A.parse(q)[2] for q in job["queries"]],
                    "target": (prior[-1]["row"].get("task") or {}).get("answer")})
        out.append(job)
    return out


def report(jobs: list[dict], results: list[dict]) -> list[dict]:
    """Per job its answers — per asked variable the referents or words, the best truth value first — and the target."""
    out = []
    for job, res in zip(jobs, results):
        idx_statements = job["statements"] + (res.get("derived") or [])
        found: dict = {}
        best_yes = None
        for pattern, lines in zip(job["patterns"], res["results"]):
            a = A.answers(lines, pattern, job["asked"], idx_statements)
            if a["best"] is not None and (best_yes is None or (a["best"][1], a["best"][0]) > (best_yes[1], best_yes[0])):
                best_yes = a["best"]
            for ans in a["answers"]:
                key = json.dumps(ans["key"])
                if key not in found or (ans["best"] or (0, 0))[1] > (found[key]["best"] or (0, 0))[1]:
                    found[key] = ans
        ranked = sorted(found.values(), key=lambda g: (-(g["best"] or (0, 0))[1], -(g["best"] or (0, 0))[0]))
        out.append({"doc": job.get("doc"), "question": job.get("question"), "form": job.get("form"), "target": job.get("target"),
                    "best": best_yes, "answers": ranked, "derived": len(res.get("derived") or []),
                    "refused": len(res.get("refused") or [])})
    return out


def _words(ans: dict) -> str:
    parts = []
    for var, d in ans["bindings"].items():
        parts.append("/".join(d.get("names") or []) or d.get("value") or "?")
    return ", ".join(parts)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tmpl.reason", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    j = sub.add_parser("jobs", help="one engine job per block that ends with a question")
    j.add_argument("--sample", required=True)
    j.add_argument("--parsed", required=True)
    j.add_argument("--out", required=True)
    j.add_argument("--steps", type=int, default=2000)
    r = sub.add_parser("report", help="the engine's results read back into answers")
    r.add_argument("--jobs", required=True)
    r.add_argument("--results", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "jobs":
        jobs = jobs_of(args.sample, args.parsed, args.steps)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(jobs, fh, ensure_ascii=False, indent=1)
        print(f"{len(jobs)} jobs → {args.out} (closure stage: {'yes' if jobs and jobs[0].get('saturate') else 'none'})")
        return 0
    with open(args.jobs, encoding="utf-8") as fh:
        jobs = json.load(fh)
    with open(args.results, encoding="utf-8") as fh:
        results = json.load(fh)
    results = results if isinstance(results, list) else [results]
    for row in report(jobs, results):
        if row["form"] == "yes-no":
            got = f"truth value {row['best']}" if row["best"] else "no proof (unknown)"
        else:
            got = "; ".join(f"{_words(a)} {tuple(round(x, 2) for x in a['best'])}" for a in row["answers"][:4]) or "no answer"
        tgt = f" · target {row['target']}" if row["target"] else ""
        print(f"{row['question']}{tgt}\n    → {got}   [{row['derived']} derived, {row['refused']} refused]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
