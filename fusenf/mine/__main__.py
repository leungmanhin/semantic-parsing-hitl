"""``python -m fusenf.mine <command>`` from the repo root.

    lift     --parsed FILE [FILE …] --run NAME [--polarity three|two|none|0.25,0.75] [--tense evidence|key]
             [--shape lexicalized|shape] [--limit N]
             → fusenf/runs/NAME/graphs.jsonl, lifted.jsonl, presence.jsonl, summary.md

    patterns --run NAME [--min-families 3] [--min-atoms 2] [--max-atoms 5] [--max-variables N]
             [--exclude-heads A,B] [--support-role mine] [--keep 12] [--tests full|sample|none] [--summary-only]
             → fusenf/runs/NAME/patterns.lexicalized.jsonl, patterns.shape.jsonl, patterns.report.json, patterns.md
             (§5.1: connected patterns with shared typed variables, their generalization and the two tests;
             the key dials are those of the run's lift)

    mutual_information --run NAME [--views lexicalized,shape] [--bootstrap 1000] [--seed 1] [--level 0.95]
             [--margin 0.10] [--probe-min-families 5] [--probe-min-held-out 3] [--min-target-families 3]
             [--exclusion-expected 5] [--keep 2] [--summary-only]
             → fusenf/runs/NAME/mutual_information/ (packs.<view>.jsonl = one record a pattern with its cuts,
               sentence_pairs.<view>.jsonl), fusenf/runs/NAME/mutual_information.report.json, mutual_information.md
             (§5.3: which two units stand together in one sentence more often than chance — the cuts of the
             frequent patterns and the pairs of single atoms, scored by pmi with a family-bootstrap interval, their
             cheap causes labelled —, and the residual probe that admits a pattern as a pack on held-out families,
             in a plain and an echo-free reading; the miner's parameters and the key dials are those of the run)

    paraphrase --run NAME [--step align|engine1|classify|engine2|admit|engine3|engine4|engine5|evaluate|all]
             [--parsed FILE …] [--engine-python PY] [--workers 4] [--chunk N] [--beam 64] [--steps 400] [--min-sole-families 2]
             [--limit N]
             → fusenf/runs/NAME/paraphrase/ (pairs, sentences, each engine round's jobs and results, candidates.jsonl
               = the two-way rewrites, one_way.jsonl = the one-way findings), fusenf/runs/NAME/paraphrase.md,
               paraphrase.report.json
             (§5.4: the labelled pairs aligned, classified by the chainer, their residuals as two-way rewrites admitted
             on the pairs' yes / no label with the boundary check — labels with a direction add checks and the one-way
             findings — and the evaluation share's verdicts before and after; engine4 and engine5 are measurements
             (the one-way findings added; a loose yes counted) and run only when they apply; the engine steps run with
             the chainer environment's python, ``--engine-python`` or the variable PETTACHAINER_PYTHON)

    role_filler --run NAME [--step propose|engine1|support|engine2|admit|engine3|settle|engine4|evaluate|all]
             [--engine-python PY] [--workers 4] [--chunk N] [--steps 1600] [--min-own-families 1]
             [--min-change-families 2] [--min-two-class-families 2]
             → fusenf/runs/NAME/role_filler/ (slots.jsonl = the profile, proposed.jsonl, each engine round's jobs and
               results, candidates.jsonl), fusenf/runs/NAME/role_filler.md, role_filler.report.json
             (§5.2: role correspondences — "ride: Patient ⇄ Theme" — as directed rules, proposed from the pairs §5.4
             aligned in the same run, which must be finished; tested by contrast questions and the clash test,
             admitted on the pairs' labels, and evaluated in place of §5.4's rewrites that name no word; a manual
             evaluation of the admitted rules, fusenf/runs/NAME/role_filler.review.json, is written by hand afterwards
             and printed on the page by ``--step evaluate``: fusenf/runs/README.md)

    autoencoder --run NAME [--views lexicalized,shape] [--hidden 32] [--sparsity 0.5] [--passes 10000] [--seeds 5]
             [--cosine 0.85] [--record-floor 0.80] [--floor init|median|none] [--weight members|once] [--no-twins]
             [--threads 4] [--workers 4] [--keep 2] [--summary-only] [--from-weights]
             → fusenf/runs/NAME/autoencoder/ (classes.<view>.jsonl, ties.<view>.jsonl, groups.<view>.jsonl = one candidate
               record a group, alternations.<view>.jsonl, weights/), fusenf/runs/NAME/autoencoder.report.json, autoencoder.md
             (§5.5: the autoencoder baseline — the units of the mutual-information step, present or absent in each mining
             family, the features with the same families one class; batch 1's tied autoencoder with more seeds and twins;
             the classes whose encoder weights point the same way tied and grouped, the groups read as a pattern or a frame
             and their tests looked up in the other steps' records; no rule is loaded and the engine is not asked; needs
             numpy, torch and scipy)
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import sys
import time

from . import RUNS, atoms as A, lift as L, tables as TB


def cmd_lift(args) -> int:
    from tmpl import catalog as CAT, coverage as C
    catalog = CAT.load()
    polarity = args.polarity
    if polarity and "," in polarity:
        polarity = [float(x) for x in polarity.split(",")]
    key = L.key_of(polarity=polarity, tense=args.tense, habitual=args.habitual, shape=args.shape)
    t0 = time.time()
    rows = []
    for p in args.parsed:
        rows += [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    rows = C.latest(rows)
    graphs, skipped = [], collections.Counter()
    for r in rows:
        g = A.graph_of(r, catalog)
        if g is None:
            skipped["no graph (failed reply, empty or malformed)"] += 1
            continue
        graphs.append(g)
        if args.limit and len(graphs) >= args.limit:
            break
    lifted = [L.lift(g, key) for g in graphs]
    out = os.path.join(RUNS, args.run)
    A.write_graphs(graphs, os.path.join(out, "graphs.jsonl"))
    A.write_graphs(lifted, os.path.join(out, "lifted.jsonl"))
    table = TB.presence(lifted)
    rows_out = TB.write_table(table, os.path.join(out, "presence.jsonl"))
    fams = TB.families_of(lifted)
    n_atoms = sum(len(g["atoms"]) for g in graphs)
    n_units = sum(len(g["atoms"]) for g in lifted)
    by_ds = collections.Counter(g.get("dataset") for g in graphs)
    by_role = collections.Counter((g.get("dataset"), g.get("role")) for g in graphs)
    kinds = collections.Counter(a["kind"] for g in graphs for a in g["atoms"])
    scoped = sum(1 for g in graphs for a in g["atoms"] if a["scope"])
    top = rows_out[:25]
    lines = [f"# Lift run `{args.run}` — {time.strftime('%Y-%m-%d %H:%M')}", "",
             f"key: {json.dumps(key)}", f"inputs: {', '.join(os.path.relpath(p, os.path.dirname(RUNS)) for p in args.parsed)}", "",
             f"- sentences with a graph: {len(graphs)} (skipped {sum(skipped.values())}: {dict(skipped)})",
             f"- families: {len(fams)} · by dataset: {dict(by_ds)} · by dataset and role: { {f'{d}/{r}': n for (d, r), n in by_role.items()} }",
             f"- atoms: {n_atoms} ({dict(kinds)}); inside a scope: {scoped}",
             f"- units in the key (content atoms lifted): {n_units} · distinct: {len(table)} · present in ≥ 2 families: {sum(1 for r in table.values() if len(r['families']) >= 2)}",
             f"- time: {time.time() - t0:.1f} s", "", "## The 25 most widespread units (families)", "",
             "| families | sentences | unit |", "|---|---|---|"]
    lines += [f"| {r['families']} | {r['sentences']} | `{r['unit']}` |" for r in top]
    with open(os.path.join(out, "summary.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines[4:10]))
    print(f"→ {os.path.relpath(out, os.getcwd())}/ (graphs.jsonl, lifted.jsonl, presence.jsonl, summary.md)")
    return 0


def cmd_patterns(args) -> int:
    from . import freq_pattern as S, patterns as P
    out = os.path.join(RUNS, args.run)
    if args.summary_only:
        S.resummarize(args.run)
        print(f"→ {os.path.relpath(out, os.getcwd())}/patterns.md written again from the run's files")
        return 0
    key = None
    lifted = os.path.join(out, "lifted.jsonl")
    if os.path.exists(lifted):                                # the dials the run was lifted with
        with open(lifted, encoding="utf-8") as fh:
            first = fh.readline()
        key = (json.loads(first).get("key") if first.strip() else None)
    params = P.params_of(min_families=args.min_families, min_atoms=args.min_atoms, max_atoms=args.max_atoms,
                         max_variables=args.max_variables, support_role=args.support_role, max_embeddings=args.max_embeddings,
                         exclude_heads=[h for h in (args.exclude_heads or "").split(",") if h] or None)
    print(f"patterns of run `{args.run}` — parameters {json.dumps(params)}")
    res = S.run(args.run, params, key, keep=args.keep, tests=args.tests)
    for view in P.VIEWS:
        rep = res["views"][view]["report"]
        sizes = ", ".join(f"{lv['size']} atoms: {lv['frequent']:,}" for lv in rep["levels"])
        capped = sorted({s for lv in rep["levels"] for s in lv["capped_sentences"]})
        print(f"- {view}: {len(res['views'][view]['records']):,} candidates ({sizes})" + (f"; CAPPED sentences: {len(capped)}" if capped else ""))
    print(f"→ {os.path.relpath(out, os.getcwd())}/ (patterns.lexicalized.jsonl, patterns.shape.jsonl, patterns.md) in {res['seconds']['total']} s")
    return 0


def cmd_mutual_information(args) -> int:
    from . import mutual_information as MI
    return MI.main(args)


def cmd_paraphrase(args) -> int:
    from . import paraphrase as PA
    return PA.main(args)


def cmd_role_filler(args) -> int:
    from . import role_filler as RF
    return RF.main(args)


def cmd_autoencoder(args) -> int:
    from . import autoencoder as AE
    return AE.main(args)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m fusenf.mine", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("lift", help="graphs, lifted keys and the presence table of parsed files")
    p.add_argument("--parsed", nargs="+", required=True)
    p.add_argument("--run", required=True, help="the run's folder name under fusenf/runs/")
    p.add_argument("--polarity", default=None, help="three (default) | two | none | cut points a,b,…")
    p.add_argument("--tense", default=None, choices=("evidence", "key"))
    p.add_argument("--habitual", default=None, choices=("evidence", "key"))
    p.add_argument("--shape", default=None, choices=("lexicalized", "shape"))
    p.add_argument("--limit", type=int, default=None)
    q = sub.add_parser("patterns", help="§5.1: connected patterns of a lifted run, generalized and tested")
    q.add_argument("--run", required=True, help="the run's folder name under fusenf/runs/ (its graphs.jsonl is read)")
    q.add_argument("--min-families", type=int, default=None, help="support threshold in families of the support share (default 3)")
    q.add_argument("--min-atoms", type=int, default=None)
    q.add_argument("--max-atoms", type=int, default=None, help="the largest pattern, in atoms (default 5)")
    q.add_argument("--max-variables", type=int, default=None, help="free variables in a pattern (default: no limit)")
    q.add_argument("--exclude-heads", default=None, help="relation types kept out of patterns, comma-separated")
    q.add_argument("--support-role", default=None, help="the share whose families decide frequency (default mine)")
    q.add_argument("--max-embeddings", type=int, default=None, help="cap on one sentence's atom sets at one size (default 200000)")
    q.add_argument("--keep", type=int, default=12, help="sample matches kept on a candidate")
    q.add_argument("--tests", default="full", choices=("full", "sample", "none"))
    q.add_argument("--summary-only", action="store_true", help="write patterns.md again from the run's files, without mining")
    m = sub.add_parser("mutual_information", help="§5.3: pairs that stand together more often than chance, labelled; packs admitted by the residual probe")
    m.add_argument("--run", required=True, help="the run's folder name under fusenf/runs/ (its graphs.jsonl is read)")
    m.add_argument("--views", default=None, help="the views, comma-separated (default lexicalized,shape)")
    m.add_argument("--bootstrap", type=int, default=None, help="resamples of the mining families for each interval (default 1000)")
    m.add_argument("--seed", type=int, default=None, help="the resamples' seed (default 1)")
    m.add_argument("--level", type=float, default=None,
                   help="the intervals' level (default 0.95); the probe's tail is tested at (1 − level) / 2")
    m.add_argument("--margin", type=float, default=None, help="the probe's margin: the gain a pattern needs over every part (default 0.10)")
    m.add_argument("--probe-min-families", type=int, default=None, help="a pattern the probe tests: mining families (default 5)")
    m.add_argument("--probe-min-held-out", type=int, default=None, help="… and held-out families to be tested there (default 3)")
    m.add_argument("--min-target-families", type=int, default=None, help="a target: mining families with the pattern (default 3)")
    m.add_argument("--exclusion-expected", type=float, default=None,
                   help="an exclusion candidate: families expected by chance (default 5); the scan of the pairs that never meet "
                        "grows with the square of the units as the value gets small")
    m.add_argument("--keep", type=int, default=None, help="sample matches kept on a record (default 2)")
    m.add_argument("--summary-only", action="store_true", help="write mutual_information.md again from the run's files, without mining")
    r = sub.add_parser("paraphrase", help="§5.4: the labelled pairs aligned and classified by the chainer, two-way rewrites as candidates")
    r.add_argument("--run", required=True, help="the run's folder name under fusenf/runs/")
    r.add_argument("--step", default="all",
                   choices=("align", "engine1", "classify", "engine2", "admit", "engine3", "engine4", "engine5", "evaluate", "all"))
    r.add_argument("--parsed", nargs="+", default=None, help="parsed files (default: the inputs of the run's lift)")
    r.add_argument("--engine-python", default=os.environ.get("PETTACHAINER_PYTHON"), help="the chainer environment's python")
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--chunk", type=int, default=None,
                   help="the jobs one engine worker process runs before the next starts (default: the runner's, fusenf.mine.chainer)")
    r.add_argument("--beam", type=int, default=None, help="the alignment search's width (default 64)")
    r.add_argument("--steps", type=int, default=None, help="the engine's steps per query (default 400)")
    r.add_argument("--min-sole-families", type=int, default=None,
                   help="admission: a rewrite alone makes yes pairs of this many families equivalent (default 2)")
    r.add_argument("--limit", type=int, default=None, help="the first N pairs only (a trial)")
    s = sub.add_parser("role_filler", help="§5.2: role correspondences as directed rules, from the pairs §5.4 aligned, tested and admitted")
    s.add_argument("--run", required=True, help="the run's folder name under fusenf/runs/ (its paraphrase step must be finished)")
    s.add_argument("--step", default="all",
                   choices=("propose", "engine1", "support", "engine2", "admit", "engine3", "settle", "engine4", "evaluate", "all"))
    s.add_argument("--engine-python", default=os.environ.get("PETTACHAINER_PYTHON"), help="the chainer environment's python")
    s.add_argument("--workers", type=int, default=4)
    s.add_argument("--chunk", type=int, default=None,
                   help="the jobs one engine worker process runs before the next starts (default: the runner's, fusenf.mine.chainer)")
    s.add_argument("--steps", type=int, default=None, help="the engine's steps per query (default 1600)")
    s.add_argument("--min-own-families", type=int, default=None,
                   help="admission within one class: yes pairs of this many families of the class itself (default 1)")
    s.add_argument("--min-change-families", type=int, default=None,
                   help="… and of this many families for its change of relations, over every class (default 2)")
    s.add_argument("--min-two-class-families", type=int, default=None,
                   help="admission between two classes: yes pairs of this many families (default 2)")
    e = sub.add_parser("autoencoder", help="§5.5: the autoencoder baseline: classes of features tied by their encoder weights, "
                                           "grouped, read, and looked up in the other steps' records")
    e.add_argument("--run", required=True, help="the run's folder name under fusenf/runs/ (its graphs.jsonl is read)")
    e.add_argument("--views", default=None, help="the views, comma-separated (default lexicalized,shape)")
    e.add_argument("--hidden", type=int, default=None, help="units of the hidden layer (default 32)")
    e.add_argument("--sparsity", type=float, default=None, help="the weight of the sparsity term, 0 for none (default 0.5)")
    e.add_argument("--passes", type=int, default=None, help="full-batch passes of one training (default 10000)")
    e.add_argument("--seeds", type=int, default=None,
                   help="trainings with seeds 0 to N − 1; seed 0 is the reference, the others count how often a tie is found "
                        "again (default 5)")
    e.add_argument("--cosine", type=float, default=None,
                   help="two classes are tied when the cosine of their encoder weights reaches this (default 0.85)")
    e.add_argument("--record-floor", type=float, default=None,
                   help="every pair of classes whose cosine reaches this is recorded, tied or not (default 0.80)")
    e.add_argument("--floor", default=None,
                   help="the norm a class needs to enter: init (the norm a column starts with on average), median or none (default init)")
    e.add_argument("--weight", default=None,
                   help="a class counts for its members (the model over every feature) or once (default members)")
    e.add_argument("--no-twins", action="store_true",
                   help="train no sensitivity twin and no model of one dataset (the seeds only)")
    e.add_argument("--threads", type=int, default=None, help="threads of one training (default 4); the weights can depend on it")
    e.add_argument("--workers", type=int, default=None,
                   help="trainings run at once, each in a process of its own; each process loads torch, about half a gigabyte "
                        "(default 4)")
    e.add_argument("--keep", type=int, default=None, help="sample matches kept on a pattern, at least 1 (default 2)")
    e.add_argument("--summary-only", action="store_true", help="write autoencoder.md again from the run's files, without training")
    e.add_argument("--from-weights", action="store_true",
                   help="train nothing: read every model from the stored weights and compute everything else again")
    args = ap.parse_args(argv)
    return {"lift": cmd_lift, "patterns": cmd_patterns, "mutual_information": cmd_mutual_information, "paraphrase": cmd_paraphrase,
            "role_filler": cmd_role_filler, "autoencoder": cmd_autoencoder}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
