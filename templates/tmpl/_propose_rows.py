"""Internal to ``tmpl.propose``: what ONE tree makes of every stored suite record, of every catalog example and of
a proposal's target sentences.

``tmpl.propose check`` runs this file twice — once inside the base tree, once inside the proposal — with the tree's
``templates/`` as the current directory, so ``tmpl`` is that tree's package whichever copy of this file is run, and
both times over the BASE's stored records. One JSON line a row:

  record <template>/<key>.r<n>     a stored reply, scored as ``tmpl.suite score`` scores it (without the type check)
  example <template>/<section>/<key>   what an example's hand-written instances emit, whether that types (C9), and
                                   what each lowering writes for it
  target <id>/<reported|intended>  a target sentence's reply as it was received, and the reading the proposal means
                                   the parser to give, each through the validator

A sentence read after a CONTEXT — a case or a target with earlier sentences — is typed and lowered as its text is: the
context's instances, then its own (the case that carries a target's construction is often such a one).

No model is called and nothing but OUT is written. It has to keep running inside the trees of EARLIER commits, so it
uses little of the package and reports what a tree lacks as an ``error`` of the row (the same text in both trees, or
a difference the comparison shows).

    python -c "import runpy, sys; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" \\
        <this file> RAW_DIR OUT.jsonl [TARGETS.jsonl]                          (from <a tree>/templates)
"""
import glob
import hashlib
import json
import os
import re
import sys

MASTER = "pettachainer-master"
AT = "2026-01-01T09:00:00+00:00"      # a fixed utterance time for the claim forms: the rows of two trees must compare


def _err(exc) -> str:
    return f"{type(exc).__name__}: {exc}"[:600]


def _templates(instances) -> set:
    return {i.get("t") for i in instances or [] if isinstance(i, dict) and isinstance(i.get("t"), str)}


def main(raw_dir: str, out_path: str, targets_path: str | None = None) -> int:
    from tmpl import catalog as CAT, emit as E, suite as S, typecheck as T, validate as V
    try:
        from tmpl import lower_pettachainer as LP
    except ImportError:                                           # before the lowering was split
        from tmpl import lower as LP
    try:
        from tmpl import lower_clerk as LC
    except ImportError:
        LC = None
    try:
        from tmpl.lower import question as notation_question      # a question's queries in the emitter's notation
    except ImportError:                                           # before the notation had a writer of its own: the
        notation_question = LP.question                           # lowering's default target wrote it

    catalog = CAT.load()
    heads = T.load_substrate()["heads"]

    def lowered(item: dict, text: str | None) -> dict:
        """What the lowerings write for a parse that states something."""
        out = {}
        try:
            low = LP.lower(E.emit(item, catalog), MASTER)
            out["master"] = {k: low.get(k) for k in ("statements", "definitions", "predicates")}
        except Exception as exc:
            out["master"] = {"error": _err(exc)}
        if LC is not None:
            try:
                res = LC.proposals(item, catalog, speaker="narrator", utterance_time=AT, text=text)
                out["clerk"] = {"sha": hashlib.sha256(json.dumps(res, sort_keys=True, default=str).encode()).hexdigest()[:16],
                                **{k: len(v) for k, v in sorted(res.items()) if isinstance(v, list)}}
            except Exception as exc:
                out["clerk"] = {"error": _err(exc)}
        return out

    def in_context(context: list, instances, ref) -> dict:
        """The item of a sentence read after a context, as the lowerings get a text: the context's instances, then
        its own, qualified as the block's."""
        from tmpl import blocks as B
        prior = B.context_of(context)
        own = B.qualify([i for i in instances or [] if isinstance(i, dict)], len(prior) + 1)
        return {"id": "case", "instances": [i for p in prior for i in p["instances"]] + own, "reference_time": ref}

    def whole(context: list, text: str) -> str:
        return " ".join([str(c.get("text") or "") for c in context] + [text])

    def example_row(tid: str, case: dict) -> tuple[dict, dict | None]:
        """An example's row, and what the type check gets for it (None: nothing to type)."""
        row = {"id": f"example {tid}/{case['section']}/{case['key']}", "template": tid, "section": case["section"],
               "category": case["category"], "text": case["text"], "context": len(case.get("context") or [])}
        used = _templates(case["instances"])
        for c in case.get("context") or []:
            used |= _templates(c.get("instances"))
        row["fired"] = sorted(used | {tid})
        names = {i["name"] for c in [case] + list(case.get("context") or []) for i in c.get("instances") or []
                 if isinstance(i, dict) and i.get("t") == "named-entity" and isinstance(i.get("name"), str)}
        if names:
            row["names"] = sorted(names)
        typed = None
        try:
            if S.is_question_case(case, catalog):
                asked = S.case_query(case, case["instances"], catalog)
                row["queries"] = S.query_units(asked)
                try:
                    row["master"] = {"queries": LP.question(asked, MASTER)["queries"]}
                except Exception as exc:
                    row["master"] = {"error": _err(exc)}
            elif case.get("context"):
                row["statements"] = S.case_statements(case, case["instances"], catalog, case.get("unmapped"))
                ins, _ = S._inspect_in_context(case, {"instances": case["instances"], "unmapped": case.get("unmapped") or []}, catalog)
                if ins.get("statements"):
                    typed = {"statements": ins["statements"], "declarations": ins["declarations"]}
                row.update(lowered(in_context(case["context"], case["instances"], case.get("reference_time")),
                                   whole(case["context"], case["text"])))
            else:
                item = {"id": "case", "instances": case["instances"], "reference_time": case.get("reference_time")}
                em = E.emit(item, catalog)
                row["statements"] = em["statements"]
                typed = {"statements": em["statements"], "declarations": em["declarations"]}
                row.update(lowered(item, case["text"]))
        except Exception as exc:
            row["error"] = _err(exc)
        return row, typed

    def target_row(t: dict, which: str) -> tuple[dict, dict | None]:
        """A target's row, and what the type check gets for it (None: typed by the validator already, or nothing to
        type)."""
        reply = t[which]
        typed = None
        row = {"id": f"target {t['id']}/{which}", "text": t["text"], "context": len(t.get("context") or []),
               "fired": sorted(_templates(reply.get("instances") if isinstance(reply, dict) else None))}
        ref = t.get("reference_time")
        imagine = which == "reported" and (t.get("reported_with") or {}).get("mode") == "improvise"
        try:
            if t.get("context"):
                from tmpl import blocks as B
                case = {"text": t["text"], "context": t["context"], "reference_time": ref}
                ins, _ = S._inspect_in_context(case, reply, catalog)
                row.update(status=ins["status"], findings=ins["findings"], unmapped=ins["unmapped"], issues=ins["issues"],
                           typecheck="not run (nothing to type)")
                own = [i for i in reply["instances"] if isinstance(i, dict)] if ins["status"] == "ok" else []
                if ins["status"] == "ok" and S.is_question_case({"instances": own}, catalog):
                    asked = S.case_query(case, own, catalog)  # a question read after a context asks, as a case does
                    row.update(statements=[], question=True, queries=notation_question(asked)["queries"],
                               query_findings=asked["findings"], master={"queries": LP.question(asked, MASTER)["queries"]})
                elif ins["status"] == "ok":
                    rec = B.sentence_record(B.context_of(t["context"]), t["text"], own, catalog, reply.get("unmapped"), ref)
                    row.update(statements=rec["statements"], supersedes=rec.get("supersedes") or [],
                               revisions=rec.get("revisions") or [])
                    if ins.get("statements"):                 # typed with its context, as a case read after one is
                        typed = {"statements": ins["statements"], "declarations": ins["declarations"]}
                    if not imagine:
                        row.update(lowered(in_context(t["context"], reply["instances"], ref), whole(t["context"], t["text"])))
            else:
                res = V.validate(reply, catalog, True, ref, t["text"], **({"imagine": True} if imagine else {}))
                row.update(status=res["status"], findings=res["findings"], unmapped=res["unmapped"], issues=res["issues"],
                           typecheck=res["typecheck"], statements=res["statements"], question=bool(res["question"]))
                if res["status"] == "ok" and res["question"]:
                    from tmpl import query as Q
                    asked = Q.ask(res["instances"], None, None, ref)
                    row["queries"] = notation_question(asked)["queries"]
                    row["query_findings"] = asked["findings"]
                    row["master"] = {"queries": LP.question(asked, MASTER)["queries"]}
                elif res["status"] == "ok" and not imagine:
                    row.update(lowered({"id": "target", "instances": res["instances"], "reference_time": ref}, t["text"]))
        except Exception as exc:
            row["error"] = _err(exc)
        return row, typed

    counts = {"records": 0, "examples": 0, "targets": 0}
    rows, to_type = [], {}
    for tid in sorted(catalog):
        cases = {c["key"]: c for c in S.cases_of(catalog, tid, ("shown", "held_out"))}
        for path in sorted(glob.glob(os.path.join(raw_dir, tid, "*.r*.json"))):
            m = re.match(r"^([0-9a-f]+)\.r(\d+)\.json$", os.path.basename(path))
            if not m:
                continue
            row = {"id": f"record {tid}/{m.group(1)}.r{m.group(2)}", "template": tid, "case": f"{tid}/{m.group(1)}"}
            case = cases.get(m.group(1))
            if case is None:                                  # a record of a case this tree's catalog does not hold
                rows.append({**row, "orphan": True, "fired": [tid]})
                continue
            with open(path, encoding="utf-8") as fh:
                rec = json.load(fh)
            rec.setdefault("run", int(m.group(2)))
            fired = {tid}
            target = (case.get("expected") or {}).get("template")
            if target:                                        # an abstain case: its target is part of what it tests
                fired.add(target)
            try:
                scored = S.score_record(case, rec, catalog, heads, None)
                row.update({k: scored.get(k) for k in ("status", "pass", "reasons", "statements", "queries", "outcome")})
                fired |= set(scored.get("fired") or {})
            except Exception as exc:
                row["error"] = _err(exc)
            row.update(text=case["text"], section=case["section"], category=case["category"], fired=sorted(fired))
            rows.append(row)
            counts["records"] += 1
        for case in cases.values():
            if not case.get("instances"):
                if case.get("category") == "abstain":         # an abstain case states no reading: listed, nothing emitted
                    target = (case.get("expected") or {}).get("template")
                    rows.append({"id": f"example {tid}/{case['section']}/{case['key']}", "template": tid,
                                 "section": case["section"], "category": case["category"], "text": case["text"],
                                 "context": len(case.get("context") or []), "expected": case.get("expected"),
                                 "fired": sorted({tid} | ({target} if target else set()))})
                    counts["examples"] += 1
                continue
            row, typed = example_row(tid, case)
            if typed is not None:
                to_type[len(rows)] = typed
            rows.append(row)
            counts["examples"] += 1
    order = sorted(to_type)
    typed = V.typecheck_records([to_type[i] for i in order])
    counts["typecheck"] = "ran" if typed is not None else "skipped (no petta package)"
    if typed is not None:
        for n, i in enumerate(order):
            rows[i]["type_findings"] = typed.get(n) or []
    if targets_path:
        after = {}                                            # the targets read after a context: typed in one session
        with open(targets_path, encoding="utf-8") as fh:
            for line in fh:
                if not line.strip():
                    continue
                t = json.loads(line)
                for which in ("reported", "intended"):
                    if isinstance(t.get(which), dict):
                        row, payload = target_row(t, which)
                        if payload is not None:
                            after[len(rows)] = payload
                        rows.append(row)
                counts["targets"] += 1
        order = sorted(after)
        typed = V.typecheck_records([after[i] for i in order]) if order else {}
        for n, i in enumerate(order):
            rows[i]["typecheck"] = "ran" if typed is not None else "skipped (no petta package)"
            rows[i]["findings"] = list(rows[i].get("findings") or []) + list((typed or {}).get(n) or [])
    with open(out_path, "w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False, sort_keys=True, default=str) + "\n")
    print(json.dumps(counts))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
