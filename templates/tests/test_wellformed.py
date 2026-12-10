"""Tests for tmpl/wellformed.py — what a statement must be — and for the emitter, which holds every statement to it as
it adds it: the DEFAULT mode refuses a reply one of whose statements would not be well formed; the IMPROVISE mode
writes the statement as it comes, as it always did, and the validator puts a ``not-well-formed`` finding beside it
(the type check reports most of them too: tests/test_typecheck.py). A reply damaged in one place is stated well or
refused by the emitter; the partial emitter returns for every one of them;
neither crashes nor runs for ever. What a question asks and what the lowering for upstream master writes is well
formed over the catalog's cases. Pure Python, no engine.

Run from ``templates/``: ``python tests/test_wellformed.py``
"""
from __future__ import annotations

import copy
import os
import signal
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

import importlib.util  # noqa: E402

from tmpl import (blocks as B, catalog as CAT, emit as E, lower_pettachainer as LP, partial as P, query as Q,  # noqa: E402
                  typecheck as TC, validate as V, wellformed as WF)
from tmpl.lower import Str  # noqa: E402

_spec = importlib.util.spec_from_file_location("semantic_parse", os.path.join(TEMPLATES, os.pardir, "semantic-parse.py"))
SP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SP)

CATALOG = CAT.load()
MASTER = LP.MASTER
#: the damaged replies come to more than this many; those the emitter refuses; those of them for which the partial
#: emitter states something; those of them in which it writes a statement that is not well formed, as it comes
RUNS, REFUSED, STATED, AS_IT_COMES = 25000, 15000, 14000, 150


def examples():
    for tid in sorted(CATALOG):
        for section in ("shown", "held_out"):
            for ex in (CATALOG[tid].get("examples") or {}).get(section) or []:
                if ex.get("instances") and not ex.get("context"):
                    yield tid, ex


def reply(instances):
    return {"id": "x", "instances": instances, "unmapped": [], "issues": []}


class TheRules(unittest.TestCase):
    def test_an_empty_bundle_and_its_kin(self):
        for term, word in ((["And"], "(And)"), (["Or"], "(Or)"), (["Not"], "(Not)"), (["Past"], "(Past)"), ([], "an empty term"),
                           (["Not", ["And"]], "(And)"), (["Theme", "sk_say_1", ["And"]], "(And)"),
                           (["Implication", ["PartOf", "$x", "sk_group_1"], ["And"]], "(And)"),
                           (["Member", "sk_a", []], "an empty term")):
            self.assertTrue(any(word in p for p in WF.problems(term)), (term, WF.problems(term)))
        # a bundle of one is that one — everywhere, in a narrowed class's description too
        self.assertIn("And bundles 2 or more and has 1", WF.problems(["And", ["Past", "sk_e"]])[0])
        self.assertIn("Or bundles 2 or more and has 1", WF.problems(["Or", ["Past", "sk_e"]])[0])
        self.assertTrue(WF.problems(["Member", "sk_a", ["Narrow", "kettle", ["And", ["Member", "old"]]]]))
        self.assertEqual(WF.problems(["And", ["Past", "sk_e"], ["Member", "sk_e", "leave"]]), [])
        self.assertEqual(WF.problems(["Not", ["And", ["Past", "sk_e"], ["Member", "sk_e", "leave"]]]), [])

    def test_a_declared_head_is_held_to_its_counts_where_the_type_check_checks(self):
        self.assertIn("Member takes 2 argument(s) and has 1", WF.problems(["Member", "sk_a"])[0])
        self.assertIn("Not takes 1 argument(s) and has 2", WF.problems(["Not", ["Past", "sk_e"], ["Past", "sk_f"]])[0])
        self.assertIn("Implication takes 2 argument(s) and has 1", WF.problems(["Implication", ["Past", "sk_e"]])[0])
        self.assertIn("DirectionFrom takes 3", WF.problems(["DirectionFrom", "sk_mill_1", "sk_bridge_1"])[0])
        # a narrowed class's description leaves the described thing out of every atom: unchecked there, as in the type check
        narrowed = ["Member", "sk_a", ["Narrow", "kettle", ["And", ["Member", "old"], ["Mod", "tin"]]]]
        self.assertEqual(WF.problems(narrowed), [])
        self.assertEqual(WF.problems(["Patient", "sk_e", ["Narrow", "eel", ["Member", "salted"]]]), [])
        # … and the asked word of a sealed question is a variable in a checked term
        self.assertEqual(WF.problems(["Question", "$who", ["And", ["Member", "sk_win_1", "win"], ["Agent", "sk_win_1", "$who"]]]), [])
        # a head of a skolem function or of a consumer's spelling is held to having something under it, no more
        self.assertEqual(WF.problems(["Member", ["sk_leave", "$x"], "leave"]), [])
        self.assertEqual(WF.problems(["Member", "sk_a"], declared=False), [])
        self.assertTrue(WF.problems(["Not", ["And"]], declared=False))

    def test_a_leaf_is_one_of_the_notations(self):
        for leaf, word in ((None, "None"), (True, "truth value"), ("None", "program's value"), ("@x1", "instance reference"),
                           ("{actor}", "placeholder"), ("old fashioned", "not one token"), ("a(b", "not one token"), ("", "not one token"),
                           ("$", "no name"), (Str(""), "empty string"), ('""', "empty string"), (float("nan"), "number")):
            got = WF.problems(["Agent", "sk_e", leaf])
            self.assertTrue(got and word in got[0], (leaf, got))
        for leaf in ("sk_ilse_1", "$who", "1904", 3, 0.5, Str("Bram Hale (12 June 1840)"), Str("a {b} @c None"), "give_up", "asked__who",
                     '"Bram Hale (12 June 1840)"'):                 # … a string literal as a reader sees it: its quoted token
            self.assertEqual(WF.problems(["Agent", "sk_e", leaf]), [], leaf)
        for term in ([["And", "a", "b"], "c"], ["$rel", "a", "b"], [Str("Agent"), "a", "b"], [3, "a"]):
            self.assertIn("head is no symbol", WF.problems(term)[0], term)

    def test_a_truth_value_and_a_name(self):
        self.assertEqual(WF.truth_problems([1.0, 0.99]), [])
        self.assertEqual(WF.truth_problems((0, 1)), [])
        for truth in ([1.2, 0.9], [None, 0.9], [1.0, True], [1.0], "STV", [float("inf"), 0.5]):
            self.assertTrue(WF.truth_problems(truth), truth)
        good = {"name": "e1_member", "term": ["Member", "sk_e", "leave"], "truth": [1.0, 0.99]}
        self.assertEqual(WF.record_problems(good), [])
        self.assertTrue(WF.record_problems({**good, "name": "e1 member"}))
        self.assertTrue(WF.record_problems({**good, "truth": [1.0, None]}))

    def test_the_counts_are_the_substrates(self):
        heads = WF.heads()
        self.assertEqual(WF.arities(heads["Not"]), ({1}, None))
        self.assertEqual(WF.arities(heads["Implication"]), ({2}, None))
        self.assertEqual(WF.arities(heads["And"]), (set(), 2))
        self.assertEqual(WF.arities(heads["Or"]), (set(), 2))
        for head, entry in heads.items():                    # no head is declared to stand with nothing under it
            counts, least = WF.arities(entry)
            self.assertTrue(least is not None and least >= 1 or counts and min(counts) >= 1, head)


class WhereStatementsAreMade(unittest.TestCase):
    def test_every_statement_of_the_catalog_is_well_formed(self):
        n = 0
        for tid, ex in examples():
            try:
                out = E.emit({"id": "case", "instances": ex["instances"], "reference_time": ex.get("reference_time")}, CATALOG)
            except E.EmitError:
                continue                                     # an example of what the emitter refuses
            for rec in out["records"]:
                self.assertEqual(WF.record_problems(rec), [], f"{tid}: {ex['text']!r}: {rec['name']}")
                n += 1
        self.assertGreater(n, 6000)

    def emptiable(self):
        """A catalog whose denial may be over nothing — what the tables of the real one do not allow."""
        cat = copy.deepcopy(CATALOG)
        cat["negation"]["slots"]["over"]["required"] = False
        return cat

    def test_the_default_mode_refuses_the_statement_and_the_improvise_mode_writes_it_as_it_comes(self):
        insts = [{"t": "named-entity", "id": "n1", "name": "Ilse"},
                 {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past"},
                 {"t": "negation", "id": "s1", "over": []}]
        with self.assertRaises(E.EmitError) as cm:
            E.emit({"id": "t", "instances": insts}, self.emptiable())
        self.assertIn("negation s1: the statement (Not (And)) is not well formed", cm.exception.args[0][0])
        self.assertEqual(cm.exception.pieces[0]["id"], "s1")            # the instance that would have stated it
        # the improvise mode: nothing is left out for it — the statement is written, for the type check to report
        out, left, kept = P.emit({"id": "t", "instances": insts}, self.emptiable())
        self.assertEqual((left, [r["id"] for r in kept]), ([], ["n1", "v1", "s1"]))
        self.assertTrue(any(s.startswith("(: s1_not (Not (And)) ") for s in out["statements"]), out["statements"])
        self.assertTrue(any("(Member sk_sing_1 sing)" in s for s in out["statements"]))
        self.assertEqual(out, E.emit({"id": "t", "instances": insts}, self.emptiable(), well_formed_only=False))

    def slot_left_out(self, tid: str, slot: str):
        """The first case of the catalog with that slot filled, and its instances without it."""
        for _tid, ex in examples():
            hit = next((i for i, r in enumerate(ex["instances"]) if r["t"] == tid and r.get(slot) not in (None, "", [])), None)
            if hit is not None:
                broken = [dict(r) for r in ex["instances"]]
                del broken[hit][slot]
                yield ex, broken, broken[hit]["id"]

    def test_a_slot_a_shape_needs_and_the_reply_leaves_out(self):
        """What the emitter wrote for "within three days" without its unit: ``(BeforeBy sk_now_1 sk_time_1 3 None)``;
        for a fraction without its denominator ``(Fraction 2 None)``; ``(DirectionFrom sk_mill_1 sk_bridge_1)`` with
        the compass word dropped. The default mode refuses each with the instance named; the improvise mode writes
        it as before."""
        seen = set()
        for tid, slot, word in (("time", "unit", "None"), ("portion", "denominator", "None"), ("comparative", "unit", "None"),
                                ("frequency", "unit", "None"), ("locative", "direction", "DirectionFrom takes 3")):
            for ex, broken, iid in self.slot_left_out(tid, slot):
                if tid in seen:
                    break
                item = {"id": "t", "instances": broken, "reference_time": ex.get("reference_time")}
                try:
                    E.emit(item, CATALOG)
                except E.EmitError as exc:
                    if "is not well formed" in exc.args[0][0] and word in exc.args[0][0]:
                        self.assertEqual(exc.pieces[0]["id"], iid)
                        as_it_comes = E.emit(item, CATALOG, well_formed_only=False)
                        self.assertTrue([rec for rec in as_it_comes["records"] if rec["inst"] == iid and WF.record_problems(rec)])
                        seen.add(tid)
        self.assertEqual(seen, {"time", "portion", "comparative", "frequency", "locative"})

    def test_through_the_validator_in_both_modes(self):
        """The default mode: status ``malformed``, the finding names the statement and its instance, nothing is
        stated. The improvise mode: status ``ok``, nothing left out, the statement among the statements (C9 puts a
        ``type`` finding beside it where the engine is installed)."""
        ex, broken, iid = next(self.slot_left_out("time", "unit"))
        strict = V.inspect(reply(broken), CATALOG, reference_time=ex.get("reference_time"))
        self.assertEqual((strict["status"], strict["statements"]), ("malformed", None))
        self.assertTrue(any(f["kind"] == "instance" and f"time {iid}: the statement " in f["detail"] and "is not well formed" in f["detail"]
                            for f in strict["findings"]), strict["findings"])
        loose = V.inspect(reply(broken), CATALOG, reference_time=ex.get("reference_time"), imagine=True)
        self.assertEqual((loose["status"], loose["left_out"]), ("ok", []))
        self.assertTrue([rec for rec in loose["records"] if rec["inst"] == iid and WF.record_problems(rec)])
        self.assertTrue([s for s in loose["statements"] if " None)" in s], loose["statements"])
        flagged = [f for f in loose["findings"] if f["kind"] == "not-well-formed"]       # … and said, with no engine
        self.assertTrue(flagged and all(f["instance"] == iid and "is not well formed" in f["detail"] for f in flagged), loose["findings"])
        self.assertEqual({f["statement"] for f in flagged}, {rec["name"] for rec in loose["records"] if WF.record_problems(rec)})
        # what the type check leaves unchecked is said too: a word list naming an instance that is no name leaves
        # the reference inside the narrowed class's description — (Narrow quilt (Member @x1)) —, a position typed Atom
        ex2 = next(e for _t, e in examples() if any(r["t"] == "witness" and r.get("props") for r in e["instances"]))
        listed = [dict(r) for r in ex2["instances"]]
        noun = next(r for r in listed if r["t"] == "witness" and r.get("props"))
        noun["props"] = list(noun["props"]) + ["@" + noun["id"]]
        self.assertEqual(V.inspect(reply(listed), CATALOG, reference_time=ex2.get("reference_time"))["status"], "malformed")
        kept = V.inspect(reply(listed), CATALOG, reference_time=ex2.get("reference_time"), imagine=True)
        self.assertEqual(kept["status"], "ok")
        self.assertTrue(any(f["kind"] == "not-well-formed" and "instance reference" in f["detail"] for f in kept["findings"]), kept["findings"])
        # … and a statement from a template of the reply's OWN is that mode's too: both alternatives in ONE slot write
        # an Or of one conjunction, inside the catalog's own rule over it (tests/test_imagine.py: the type check reports it)
        either = {"id": "one-or-other", "kind": "scope", "title": "one or the other of two clauses holds",
                  "slots": {"options": "clauses"}, "renders": ["(Or {options})"]}
        own = {**reply([
            {"t": "range", "id": "q1", "class": "person", "quantifier": "no", "span": "Nobody"},
            {"t": "activity", "id": "v1", "verb": "pack", "actor": "@q1", "patient": "thermos", "tense": "past", "span": "Nobody packed a thermos"},
            {"t": "activity", "id": "v2", "verb": "pack", "actor": "@q1", "patient": "quilt", "tense": "past", "span": ["Nobody packed", "a quilt"]},
            {"t": "one-or-other", "id": "s1", "options": ["@v1", "@v2"], "span": "a thermos or a quilt"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@s1"], "span": "Nobody packed a thermos or a quilt"}]),
            "templates": [either]}
        res = V.inspect(own, CATALOG, imagine=True)
        self.assertEqual(res["status"], "ok", res["findings"])
        (rule,) = [rec for rec in res["records"] if rec["inst"] == "r1"]
        self.assertTrue(any("Or bundles 2 or more and has 1" in p for p in WF.problems(rule["term"])), WF.problems(rule["term"]))
        self.assertTrue(any(f["kind"] == "not-well-formed" and f["instance"] == "r1" for f in res["findings"]), res["findings"])

    def test_a_reply_damaged_in_one_place(self):
        """Every case's reply damaged in one place, in every place: an instance removed; a slot left out; a list
        slot emptied, one of its entries removed, another instance added to it; a reference pointed at another
        instance or at its own. THE EMITTER (the default mode) states well-formed statements or raises EmitError —
        nothing else: no other exception, no statement that is not well formed, and no run without an end (each is
        under an alarm — a clause listed by the phrase that hangs on it used to be followed for ever). Where it
        refuses, THE PARTIAL EMITTER (the improvise mode) returns too: it refuses the reply as the emitter does, or
        it states what it can — having left a piece out, having written a statement as it comes, or having passed
        over an entry that states nothing (an event noun with nothing said of it, listed beside a clause)."""
        def alarm(*_):
            raise TimeoutError("the emitter did not return")
        timed = hasattr(signal, "SIGALRM")
        before = signal.signal(signal.SIGALRM, alarm) if timed else None

        def attempt(call, where):
            """The call's result, None when it refuses (EmitError); the test fails on anything else."""
            if timed:
                signal.alarm(20)
            try:
                return call()
            except E.EmitError:
                return None
            except Exception as exc:                         # noqa: BLE001 — the point of the test
                self.fail(f"{where}: {type(exc).__name__}: {exc}")
            finally:
                if timed:
                    signal.alarm(0)

        runs = refused = stated = as_it_comes = 0
        try:
            for tid, ex in examples():
                insts = ex["instances"]
                ids = [r["id"] for r in insts]
                damaged = []
                for i, r in enumerate(insts):
                    damaged.append((f"{r['t']} removed", [x for j, x in enumerate(insts) if j != i]))
                    for slot in [k for k in r if k not in ("t", "id", "span")]:
                        def with_value(value, i=i, slot=slot):
                            b = [dict(x) for x in insts]
                            if value is None:
                                del b[i][slot]
                            else:
                                b[i][slot] = value
                            return b
                        v = r[slot]
                        damaged.append((f"{r['t']}.{slot} left out", with_value(None)))
                        if isinstance(v, list):
                            damaged.append((f"{r['t']}.{slot} emptied", with_value([])))
                            damaged += [(f"{r['t']}.{slot} less an entry", with_value([x for m, x in enumerate(v) if m != k]))
                                        for k in range(len(v)) if len(v) > 1]
                            damaged += [(f"{r['t']}.{slot} with @{o} added", with_value(list(v) + ["@" + o]))
                                        for o in [o for o in ids if "@" + o not in v][:2]]
                        elif E.is_ref(v):
                            damaged += [(f"{r['t']}.{slot} pointed at @{o}", with_value("@" + o))
                                        for o in [o for o in ids if "@" + o != v][:3]]
                for what, broken in damaged:
                    runs += 1
                    item = {"id": "t", "instances": broken, "reference_time": ex.get("reference_time")}
                    where = f"{tid}: {ex['text']!r} with {what}"
                    out = attempt(lambda: E.emit(item, CATALOG), where)
                    if out is not None:
                        for rec in out["records"]:
                            self.assertEqual(WF.record_problems(rec), [], f"{where}: {rec['name']}")
                        continue
                    refused += 1
                    cut = attempt(lambda: P.emit(item, CATALOG), where + " (the partial emitter)")
                    if cut is None:
                        continue
                    stated += 1
                    as_it_comes += any(WF.record_problems(rec) for rec in cut[0]["records"])
        finally:
            if timed:
                signal.signal(signal.SIGALRM, before)
        self.assertTrue(runs > RUNS and refused > REFUSED and stated > STATED and as_it_comes > AS_IT_COMES,
                        (runs, refused, stated, as_it_comes))

    def test_a_clause_listed_by_the_phrase_that_hangs_on_it_is_a_cycle(self):
        """A flask to fill: the phrase hangs on the flask and lists the filling. Hung on the filling instead, it
        lists what it is written with — the emitter followed that for ever (a hang, or the stack ran out), and so
        did the partial emitter, which asks where everything would be written before anything is checked."""
        ex = next(ex for tid, ex in examples() if tid == "postmodifier"
                  and any(r["t"] == "postmodifier" and r.get("complement") for r in ex["instances"]))
        insts = [dict(r) for r in ex["instances"]]
        phrase = next(r for r in insts if r["t"] == "postmodifier" and r.get("complement"))
        phrase["noun"] = phrase["complement"][0]
        timed = hasattr(signal, "SIGALRM")
        before = signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("the emitter did not return"))) if timed else None
        try:
            if timed:
                signal.alarm(40)
            with self.assertRaises(E.EmitError) as cm:
                E.emit({"id": "t", "instances": insts}, CATALOG)
            with self.assertRaises(E.EmitError):
                P.emit({"id": "t", "instances": insts}, CATALOG)
        finally:
            if timed:
                signal.alarm(0)
                signal.signal(signal.SIGALRM, before)
        self.assertTrue(any(p.startswith("scope cycle: ") and phrase["id"] in p for p in cm.exception.args[0]), cm.exception.args[0])
        own = dict(phrase, noun="@" + phrase["id"])              # … and a phrase hung on itself
        with self.assertRaises(E.EmitError):
            E.emit({"id": "t", "instances": [own if r["id"] == phrase["id"] else r for r in insts]}, CATALOG)

    def test_a_question_is_asked_as_its_mode_reads_it(self):
        """A question's query is made by another run of the emitter (``tmpl.query.ask``). The default mode refuses
        what would not be well formed; the improvise mode asks with the statement as it comes — through the
        validation the parse command runs, too, which makes the query after an ``ok``."""
        cat = self.emptiable()
        question = next(ex for _tid, ex in examples() if not ex.get("reference_time")
                        and any((CATALOG.get(r.get("t")) or {}).get("family") == "question" for r in ex["instances"]))
        insts = [dict(r) for r in question["instances"]] + [{"t": "negation", "id": "zz1", "over": [], "span": question["text"]}]
        with self.assertRaises(E.EmitError) as cm:
            Q.ask(insts, cat)
        self.assertIn("the statement (Not (And)) is not well formed", cm.exception.args[0][0])
        self.assertTrue(Q.ask(insts, cat, well_formed_only=False)["readings"])
        with mock.patch.object(CAT, "load", return_value=cat):       # the command's validation loads the catalog itself
            strict = SP.validate_reply(reply(insts), text=question["text"])
            loose = SP.validate_reply(reply(insts), text=question["text"], imagine=True)
        self.assertEqual((strict["status"], "queries" in strict), ("malformed", False), strict["findings"])
        self.assertEqual((loose["status"], bool(loose.get("queries"))), ("ok", True), loose["findings"])

    def test_a_text_read_sentence_by_sentence_follows_each_sentences_mode(self):
        """``tmpl.blocks``: the sentence whose statement would not be well formed is refused in the default mode and
        stated as it comes in the improvise mode; a later question of an improvise-mode text is still asked. (A
        later DEFAULT-mode sentence is read after everything accepted before it, that statement included: it is
        refused, and the finding names the earlier instance.)"""
        cat = self.emptiable()
        question = next(ex for _tid, ex in examples() if not ex.get("reference_time")
                        and any((CATALOG.get(r.get("t")) or {}).get("family") == "question" for r in ex["instances"]))

        def text(mode, last_mode):
            return [{"k": 1, "text": "Ilse sang.", "mode": mode, "unmapped": [], "issues": [], "instances": B.qualify([
                        {"t": "named-entity", "id": "n1", "name": "Ilse", "span": "Ilse"},
                        {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "span": "sang"}], 1)},
                    {"k": 2, "text": "Not so.", "mode": mode, "unmapped": [], "issues": [], "instances": B.qualify([
                        {"t": "negation", "id": "s1", "over": [], "span": "Not"}], 2)},
                    {"k": 3, "text": question["text"], "mode": last_mode, "unmapped": [], "issues": [],
                     "instances": B.qualify([dict(r) for r in question["instances"]], 3)}]
        strict = B.block_records(text("default", "default"), cat)
        self.assertEqual([r["status"] for r in strict], ["ok", "malformed", "ok"])
        self.assertTrue(any("the statement (Not (And)) is not well formed" in f["detail"] for f in strict[1]["findings"]), strict[1]["findings"])
        loose = B.block_records(text("improvise", "improvise"), cat)
        self.assertEqual([r["status"] for r in loose], ["ok", "ok", "ok"])
        self.assertTrue(any("(Not (And))" in s for s in loose[1]["statements"]), loose[1]["statements"])
        self.assertEqual([f["kind"] for f in loose[1]["findings"]].count("not-well-formed"), 1, loose[1]["findings"])
        self.assertNotIn("not-well-formed", [f["kind"] for r in strict for f in r["findings"]])
        self.assertEqual(loose[2].get("kind"), "question")
        mixed = B.block_records(text("improvise", "default"), cat)
        self.assertEqual([r["status"] for r in mixed], ["ok", "ok", "malformed"])
        self.assertTrue(any("s2.s1: the statement (Not (And)) is not well formed" in f["detail"] for f in mixed[2]["findings"]), mixed[2]["findings"])

    def test_every_pattern_a_question_of_the_catalog_asks_is_well_formed(self):
        n = 0
        for tid, ex in examples():
            if not any((CATALOG.get(r.get("t")) or {}).get("family") == "question" for r in ex["instances"]):
                continue
            try:
                asked = Q.ask(ex["instances"], CATALOG, reference_time=ex.get("reference_time"))
            except (E.EmitError, Q.QueryError):
                continue
            for rd in asked["readings"]:
                self.assertEqual(WF.problems(rd["pattern"]), [], f"{tid}: {ex['text']!r}")
                for d in rd["definitions"]:
                    self.assertEqual(WF.record_problems(d), [], f"{tid}: {ex['text']!r}: {d['name']}")
                self.assertTrue(LP.query(rd["pattern"], MASTER).startswith("(: $prf "))
                n += 1
        self.assertGreater(n, 40)

    def test_every_statement_the_lowering_for_master_writes_for_the_catalog_is_well_formed(self):
        """The lowering respells the emitter's records (a narrowed class as a symbol with its definition, an asked
        word as a symbol, a role's clause again under its clause head): what it writes is read back and held to the
        rules that do not depend on our heads' counts (its spelling has heads of its own)."""
        n = 0
        for tid, ex in examples():
            if any((CATALOG.get(r.get("t")) or {}).get("family") == "question" for r in ex["instances"]):
                continue
            try:
                out = E.emit({"id": "case", "instances": ex["instances"], "reference_time": ex.get("reference_time")}, CATALOG)
            except E.EmitError:
                continue
            low = LP.lower(out, MASTER)
            for text in low["statements"] + low["definitions"]:
                read = TC.parse(text)
                self.assertTrue(isinstance(read, list) and len(read) == 4 and read[0] == ":", text)
                self.assertEqual(WF.problems(read[2], declared=False), [], f"{tid}: {ex['text']!r}: {text}")
                n += 1
        self.assertGreater(n, 6000)


if __name__ == "__main__":
    unittest.main(verbosity=1)
