"""The check of a proposed catalog change (``tmpl.propose``): what a proposal may change, old against new over the
rows of two trees, the targets' verdicts, and one run of the whole command on this tree against itself."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import propose as P  # noqa: E402


def record(rid, fired, passed=True, statements=("(: a (Member x cat) (STV 1.0 0.99))",), **more):
    return {"id": f"record {rid}", "template": rid.split("/")[0], "fired": list(fired), "pass": passed,
            "statements": list(statements), "text": "A sentence.", "section": "held_out", **more}


def example(rid, fired, statements=("(: a (Member x cat) (STV 1.0 0.99))",), section="held_out", category="positive", **more):
    return {"id": f"example {rid}", "template": rid.split("/")[0], "fired": list(fired), "section": section,
            "category": category, "statements": list(statements), "text": "A sentence.", "context": 0, **more}


def rows(*items):
    return {r["id"]: r for r in items}


class ScopeTests(unittest.TestCase):
    def test_each_path_has_its_zone(self):
        for path, zone in (("catalog/_general.yaml", "shared"), ("catalog/copular.yaml", "template"),
                           ("generated/PROMPT_CATALOG.txt", "generated"), ("suite/raw/copular/ab12.r1.json", "records"),
                           ("suite/out/REPORT.md", "records"), ("tests/test_emit.py", "test"), ("tmpl/emit.py", "code"),
                           ("../semantic-parse.py", "code"), ("atom-type-substrates.json", "substrate"),
                           ("rules.yaml", "rules"), ("modes/improvise.txt", "modes"), ("README.md", "other")):
            self.assertEqual(P.zone(path), zone, path)

    def test_a_proposal_changes_templates_and_holds_no_code(self):
        changes = {"added": ["catalog/title.yaml"], "changed": ["catalog/copular.yaml", "generated/MANIFEST.json"], "removed": []}
        sc = P.scope(changes, None)
        self.assertEqual((sc["touched"], sc["new"], sc["failures"], sc["suspect"]), (["copular"], ["title"], [], False))
        for path in ("tests/test_title.py", "yaml.py", "notes.txt", "tmpl/extra.py", "catalog/notes.txt"):   # a hand-back is data
            added = P.scope({"added": [path], "changed": [], "removed": []}, None)
            self.assertEqual(len(added["failures"]), 1, path)
            self.assertEqual(P.scope({"added": [path], "changed": [], "removed": []}, None, maintainer=True)["failures"], [], path)

    def test_the_shared_text_may_be_reworded_but_not_what_a_reply_looks_like(self):
        base = {"intro": ["a"], "lemmas": ["b"], "gap_codes": {"G00": "x"}, "issues": ["c"], "output_contract": ["d"], "unmapped": ["e"]}
        changes = {"added": [], "changed": ["catalog/_general.yaml"], "removed": []}
        reworded = P.shared_delta(base, {**base, "lemmas": ["b, said better"]})
        self.assertEqual(reworded, {"changed": ["lemmas"], "reserved": [], "sections": []})
        sc = P.scope(changes, None, shared=reworded)
        self.assertEqual((sc["failures"], sc["shared"], sc["suspect"]), ([], ["lemmas"], False))
        self.assertIn("THE SHARED PROMPT TEXT", " ".join(sc["listed"]))
        for other in ({**base, "gap_codes": {"G00": "x", "G99": "new"}}, {**base, "gap_codes": {"G00": "reworded"}}, {**base, "issues": ["c2"]},
                      {**base, "output_contract": ["d2"]}, {**base, "unmapped": ["e2"]}):
            delta = P.shared_delta(base, other)
            self.assertEqual(len(delta["reserved"]), 1)
            self.assertEqual(len(P.scope(changes, None, shared=delta)["failures"]), 1)
            self.assertEqual(P.scope(changes, None, maintainer=True, shared=delta)["failures"], [])
        added = P.shared_delta(base, {**base, "style": ["f"]})
        self.assertEqual(added["sections"], ["style"])
        self.assertEqual(len(P.scope(changes, None, shared=added)["failures"]), 1)
        same = P.scope(changes, None, shared=P.shared_delta(base, dict(base)))
        self.assertEqual((same["failures"], same["shared"]), ([], []))
        self.assertIn("comments or layout only", " ".join(same["listed"]))
        self.assertEqual(len(P.scope({"added": [], "changed": [], "removed": ["catalog/_general.yaml"]}, None)["failures"]), 1)
        broken = {"changed": [], "reserved": [], "sections": [], "error": "ScannerError: line 3"}
        self.assertIn("does not load", P.scope(changes, None, maintainer=True, shared=broken)["failures"][0])

    def test_an_added_head_is_a_plain_name_with_plain_types(self):
        good = {"kind": "relation", "arity": 2, "arg_types": ["Entity", "Event|Proposition"], "out": "Proposition", "opaque": False, "gloss": "One line."}
        self.assertEqual(P.head_problems("TitleOf", good), [])
        for name, entry in (("Title) !(x", good), ("TitleOf", {**good, "arg_types": ["Entity", "Entity) (: x"]}),
                            ("TitleOf", {**good, "lowering": {"x": 1}}), ("TitleOf", {**good, "gloss": "two\nlines"}), ("TitleOf", "text")):
            self.assertEqual(len(P.head_problems(name, entry)), 1, (name, entry))
        delta = P.substrate_delta({"heads": {"Member": {"arity": 2}}}, {"heads": {"Member": {"arity": 2}, "Bad Name": good}})
        self.assertEqual((delta["added"], len(delta["problems"])), (["Bad Name"], 1))
        sc = P.scope({"added": [], "changed": ["atom-type-substrates.json"], "removed": []}, delta, maintainer=True)
        self.assertEqual(len(sc["failures"]), 1)                                        # a failure for a maintainer too

    def test_what_is_the_maintainers_fails_and_is_only_listed_with_the_flag(self):
        for path in ("tmpl/emit.py", "../semantic-parse.py", "rules.yaml", "modes/improvise.txt",
                     "suite/raw/copular/ab12.r1.json", "tests/test_emit.py", "README.md"):
            changes = {"added": [], "changed": [path], "removed": []}
            self.assertEqual(len(P.scope(changes, None)["failures"]), 1, path)
            listed = P.scope(changes, None, maintainer=True)
            self.assertEqual((listed["failures"], len(listed["listed"])), ([], 1), path)
        self.assertTrue(P.scope({"added": [], "changed": ["tmpl/emit.py"], "removed": []}, None)["suspect"])
        self.assertFalse(P.scope({"added": [], "changed": ["rules.yaml"], "removed": []}, None)["suspect"])
        gone = P.scope({"added": [], "changed": [], "removed": ["catalog/copular.yaml", "tests/test_emit.py"]}, None)
        self.assertEqual(len(gone["failures"]), 2)

    def test_the_substrate_takes_new_heads_only(self):
        base = {"meta": {"v": 1}, "heads": {"Member": {"arity": 2}, "PartOf": {"arity": 2}}}
        added = P.substrate_delta(base, {"meta": {"v": 1}, "heads": {**base["heads"], "TitleOf": {"arity": 2}}})
        self.assertEqual(added, {"added": ["TitleOf"], "problems": [], "changed": [], "removed": [], "other": []})
        sc = P.scope({"added": [], "changed": ["atom-type-substrates.json"], "removed": []}, added)
        self.assertEqual(sc["failures"], [])
        self.assertIn("TitleOf", " ".join(sc["listed"]))
        changed = P.substrate_delta(base, {"meta": {"v": 2}, "heads": {"Member": {"arity": 3}}})
        self.assertEqual(changed, {"added": [], "problems": [], "changed": ["Member"], "removed": ["PartOf"], "other": ["meta"]})
        sc = P.scope({"added": [], "changed": ["atom-type-substrates.json"], "removed": []}, changed)
        self.assertEqual(len(sc["failures"]), 3)
        self.assertTrue(sc["suspect"])

    def test_file_changes(self):
        got = P.file_changes({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "9", "d": "4"})
        self.assertEqual(got, {"added": ["d"], "changed": ["b"], "removed": ["c"]})


class CompareTests(unittest.TestCase):
    def test_the_same_rows_differ_in_nothing(self):
        base = rows(record("copular/aa.r1", ["copular"]), example("copular/held_out/aa", ["copular"]))
        got = P.compare(base, json.loads(json.dumps(base)), {"copular"})
        self.assertEqual((got["records"]["same"], got["examples"]["same"], got["unexpected"]), (1, 1, []))

    def test_a_difference_outside_the_touched_templates_is_unexpected(self):
        base = rows(record("copular/aa.r1", ["copular", "witness"]), example("copular/held_out/aa", ["copular", "witness"]))
        prop = rows(record("copular/aa.r1", ["copular", "witness"], statements=["(: a (Member x dog) (STV 1.0 0.99))"]),
                    example("copular/held_out/aa", ["copular", "witness"], statements=["(: a (Member x dog) (STV 1.0 0.99))"]))
        got = P.compare(base, prop, {"part-whole"})
        self.assertEqual(len(got["unexpected"]), 2)
        self.assertEqual(got["records"]["restated"][0]["delta"], ["- (: a (Member x cat) (STV 1.0 0.99))", "+ (: a (Member x dog) (STV 1.0 0.99))"])
        self.assertEqual(P.compare(base, prop, {"witness"})["unexpected"], [])          # a touched template is among those used
        self.assertEqual(P.compare(base, prop, set(), suspect=True)["unexpected"], [])  # the code changed: everything is listed

    def test_a_record_that_passed_and_fails_is_listed_as_broken(self):
        base = rows(record("copular/aa.r1", ["copular"]), record("copular/aa.r2", ["copular"], passed=False),
                    record("copular/bb.r1", ["copular"]))
        prop = rows(record("copular/aa.r1", ["copular"], passed=False, reasons=["atoms differ"]), record("copular/aa.r2", ["copular"]),
                    {"id": "record copular/bb.r1", "template": "copular", "orphan": True, "fired": ["copular"]})
        got = P.compare(base, prop, {"copular"})["records"]
        self.assertEqual([len(got[k]) for k in ("broken", "mended", "orphaned", "restated")], [1, 1, 1, 0])
        self.assertEqual(got["broken"][0]["reasons"], ["atoms differ"])

    def test_an_abstain_case_whose_target_is_new_is_a_touched_row(self):
        base = rows(record("copular/aa.r1", ["copular", "title"], outcome="pending_unmapped"))
        prop = rows(record("copular/aa.r1", ["copular", "title"], passed=False, outcome="target_missed", reasons=["target_missed"]))
        got = P.compare(base, prop, {"title"})
        self.assertEqual((len(got["records"]["broken"]), got["unexpected"]), (1, []))

    def test_examples_added_removed_and_changed(self):
        base = rows(example("copular/held_out/aa", ["copular"]), example("copular/held_out/bb", ["copular"]))
        prop = rows(example("copular/held_out/aa", ["copular"], statements=["(: a (Member x dog) (STV 1.0 0.99))"]),
                    example("copular/held_out/cc", ["copular"]))
        got = P.compare(base, prop, {"copular"})
        ex = got["examples"]
        self.assertEqual([len(ex[k]) for k in ("changed", "removed", "added")], [1, 1, 1])
        self.assertEqual(got["unexpected"], [])

    def test_an_example_that_does_not_emit_type_or_lower_is_reported(self):
        prop = rows(example("title/held_out/aa", ["title"], error="EmitError: no"),
                    example("title/held_out/bb", ["title"], master={"error": "KeyError: 'TitleOf'"}),
                    example("title/held_out/cc", ["title"], type_findings=[{"kind": "type", "detail": "(TitleOf x y) does not type"}]),
                    example("copular/held_out/dd", ["copular"], clerk={"error": "ValueError: old"}))
        base = rows(example("copular/held_out/dd", ["copular"], clerk={"error": "ValueError: old"}))    # the base had that error too
        got = P.compare(base, prop, {"title"})
        self.assertEqual((len(got["unemitted"]), len(got["lowering"]), len(got["untyped"])), (1, 1, 1))

    def test_a_new_template_has_a_floor(self):
        prop = rows(example("title/shown/a", ["title"], section="shown"), example("title/held_out/b", ["title"]),
                    example("title/held_out/c", ["title"]))
        lacks = P.floor(prop, ["title"])
        self.assertEqual(len(lacks), 1)
        self.assertIn("3 held-out cases that fire it (it has 2)", lacks[0])
        self.assertIn("abstain or contrast", lacks[0])
        prop.update(rows(example("title/held_out/d", ["title"]), example("title/held_out/e", ["title", "copular"], category="abstain")))
        self.assertEqual(P.floor(prop, ["title"]), [])

    def test_the_two_sections_keep_to_their_own_casts(self):
        prop = rows(example("title/shown/a", ["title"], section="shown", names=["Odile", "Westmarch"]),
                    example("title/held_out/b", ["title"], names=["Yusra"]), example("title/held_out/c", ["title"]))
        self.assertEqual(P.casts(prop), [])
        prop.update(rows(example("title/held_out/d", ["title"], names=["Odile"])))
        got = P.casts(prop)
        self.assertEqual(len(got), 1)
        self.assertIn("'Odile'", got[0])

    def test_a_reworded_shared_text_makes_the_paid_test_the_whole_suite(self):
        prop = rows(example("title/held_out/new", ["title"]), example("copular/held_out/a", ["copular"]), example("generic/held_out/b", ["generic"]),
                    example("copular/shown/s", ["copular"], section="shown"))
        cmp_ = {"examples": {"added": [prop["example title/held_out/new"]]}}
        self.assertEqual(P.paid_scope(prop, cmp_, {"title"})["calls"], 3)
        whole = P.paid_scope(prop, cmp_, {"title"}, whole=True)
        self.assertEqual((whole["calls"], whole["held_out"], whole["whole"]), (9, 3, True))

    def test_the_paid_scope_counts_cases_once(self):
        prop = rows(example("title/held_out/new", ["title"]), example("copular/held_out/own", ["copular"]),
                    example("generic/held_out/uses", ["generic", "copular"]), example("generic/held_out/other", ["generic"]),
                    example("copular/shown/s", ["copular"], section="shown"),
                    record("generic/reply.r1", ["generic", "copular"]), record("generic/reply.r2", ["generic", "copular"]))
        cmp_ = {"examples": {"added": [prop["example title/held_out/new"]]}}
        got = P.paid_scope(prop, cmp_, {"title", "copular"})
        self.assertEqual((got["new cases"], got["cases of the touched templates"], got["cases of other templates that use them"]), (1, 1, 2))
        self.assertEqual(got["calls"], 12)

    def test_a_template_whose_text_in_the_prompt_stays_is_not_collected_again(self):
        """A held-out case added to a template, a note or a comment edited: the parser reads that template as it did,
        so its cases are not part of the re-collection — only the new case is."""
        old = "# title\n\nintro\n\n## Predications\n\n### copular — Be\n\nWhen: a\n\n### reciprocal — Each other\n\nWhen: b\n\n## Rules\n\n### generic — G\n\nWhen: c\n"
        new = old.replace("When: b", "When: b, or left unsaid")
        self.assertEqual(sorted(P.prompt_sections(old)), ["copular", "generic", "reciprocal"])
        self.assertEqual(P.prompt_sections(old)["copular"], "### copular — Be\n\nWhen: a\n")
        self.assertEqual(P.reworded(P.prompt_sections(old), P.prompt_sections(new), {"copular", "reciprocal", "title"}), {"reciprocal", "title"})
        prop = rows(example("copular/held_out/new", ["copular", "witness"]), example("copular/held_out/own", ["copular"]),
                    example("reciprocal/held_out/r", ["reciprocal"]), example("generic/held_out/uses", ["generic", "copular"]))
        cmp_ = {"examples": {"added": [prop["example copular/held_out/new"]]}}
        self.assertEqual(P.paid_scope(prop, cmp_, {"copular", "reciprocal"})["calls"], 12)
        got = P.paid_scope(prop, cmp_, {"copular", "reciprocal"}, reworded={"reciprocal"})
        self.assertEqual((got["new cases"], got["cases of the touched templates"], got["cases of other templates that use them"]), (1, 1, 0))
        self.assertEqual((got["calls"], got["cases_only"]), (6, ["copular"]))


def target_row(tid, which, statements=("(: a (Member x cat) (STV 1.0 0.99))",), status="ok", **more):
    return {"id": f"target {tid}/{which}", "status": status, "statements": list(statements), "findings": [], "unmapped": [], **more}


class TargetTests(unittest.TestCase):
    ADVISORY = ("content-unaccounted",)

    def gate(self, verdict, base, prop, changed=False, **target):
        t = {"id": "t1", "text": "A sentence.", "verdict": verdict, "intended": {}, **target}
        return P.targets_gate([t], rows(*base), rows(*prop), self.ADVISORY, changed)

    def test_a_verdict_agrees_with_what_the_base_expresses(self):
        same = [target_row("t1", "intended")]
        other = [target_row("t1", "intended", status="malformed", statements=[])]
        self.assertEqual(self.gate("COVERED", same, same)["failures"], [])
        self.assertEqual(self.gate("NEW", other, same)["failures"], [])
        self.assertIn("already gives", self.gate("NEW", same, same)["failures"][0])
        self.assertIn("does not give", self.gate("COVERED", other, same)["failures"][0])
        self.assertIn("is none of", self.gate("PERHAPS", same, same)["failures"][0])

    def test_the_intended_reading_passes_under_the_proposal(self):
        bad = [target_row("t1", "intended", findings=[{"kind": "span-not-verbatim", "detail": "x1"}])]
        self.assertIn("span-not-verbatim", self.gate("NEW", [], bad)["failures"][0])
        soft = [target_row("t1", "intended", findings=[{"kind": "content-unaccounted", "detail": "sadly"}], unmapped=[{"span": "of course", "code": "G00"}])]
        got = self.gate("NEW", [], soft)
        self.assertEqual((got["failures"], len(got["account"])), ([], 2))
        self.assertIn("needs an intended reading", P.targets_gate([{"id": "t1", "text": "A sentence.", "verdict": "NEW"}], {}, {}, self.ADVISORY)["failures"][0])
        self.assertEqual(P.targets_gate([{"id": "t1", "text": "A sentence.", "verdict": "UNDECIDED"}], {}, {}, self.ADVISORY)["failures"], [])

    def test_a_covered_target_is_a_held_out_case_that_expects_the_reading(self):
        reading = [target_row("t1", "intended")]
        self.assertIn("no held-out case", self.gate("NEW", [], reading, changed=True)["failures"][0])
        self.assertEqual(self.gate("NEW", [], reading, changed=False)["failures"], [])           # nothing changed: nothing to collect
        self.assertEqual(self.gate("UNDECIDED", [], reading, changed=True)["failures"], [])
        case = example("title/held_out/aa", ["title"])
        self.assertEqual(self.gate("NEW", [], reading + [case], changed=True)["failures"], [])
        other = example("title/held_out/aa", ["title"], statements=["(: a (Member x dog) (STV 1.0 0.99))"])
        self.assertIn("expects other statements", self.gate("NEW", [], reading + [other], changed=True)["failures"][0])
        shown = example("title/shown/aa", ["title"], section="shown")
        self.assertIn("the prompt shows", self.gate("NEW", [], reading + [shown, case], changed=True)["failures"][0])


    def test_a_sentence_that_stays_out_is_in_no_example_and_its_stand_ins_are_the_cases(self):
        reading = [target_row("t1", "intended")]
        stand = example("title/held_out/zz", ["title"], text="An invented sentence.")
        ok = self.gate("NEW", [], reading + [stand], changed=True, keep_out=True, stand_ins=["An invented sentence."])
        self.assertEqual(ok["failures"], [])
        self.assertEqual(ok["targets"][0]["case"], ["example title/held_out/zz"])
        leaked = self.gate("NEW", [], reading + [stand, example("title/held_out/aa", ["title"])], changed=True, keep_out=True, stand_ins=["An invented sentence."])
        self.assertIn("must stay out of the catalog", leaked["failures"][0])
        self.assertIn("names no stand-in", self.gate("NEW", [], reading, changed=True, keep_out=True)["failures"][0])
        self.assertIn("is no held-out case", self.gate("NEW", [], reading, changed=True, keep_out=True, stand_ins=["An invented sentence."])["failures"][0])
        self.assertEqual(self.gate("MAINTAINER", [], reading, changed=True, keep_out=True)["failures"], [])
        abstain = example("title/held_out/yy", ["title"], text="An invented sentence.", category="abstain")
        self.assertIn("that fires", self.gate("NEW", [], reading + [abstain], changed=True, keep_out=True, stand_ins=["An invented sentence."])["failures"][0])
        t = {"id": "t1", "text": "A  sentence.", "verdict": "NEW", "intended": {}, "keep_out": True, "stand_ins": ["An invented sentence."]}
        texts = {"catalog/generic.yaml": "trigger: as in a sentence, which is this template", "generated/PROMPT_CATALOG.txt": "nothing of it"}
        hidden = P.targets_gate([t], {}, rows(*(reading + [stand])), self.ADVISORY, True, None, texts)
        self.assertEqual(len(hidden["failures"]), 1)
        self.assertIn("catalog/generic.yaml", hidden["failures"][0])
        self.assertEqual(P.targets_gate([t], {}, rows(*(reading + [stand])), self.ADVISORY, True, None, {"catalog/x.yaml": "other words"})["failures"], [])

    def test_the_sentences_around_one_that_stays_out_stay_out_too(self):
        """A target from somebody's test set brings its context, and its text has other sentences: none of them is in
        the catalog either."""
        reading = [target_row("t1", "intended")]
        stand = example("title/held_out/zz", ["title"], text="An invented sentence.", context=1)
        t = {"id": "t1", "text": "A sentence.", "verdict": "NEW", "intended": {}, "keep_out": True, "stand_ins": ["An invented sentence."],
             "context": [{"text": "The earlier sentence of the set.", "instances": []}], "keep_out_also": ["A later sentence of the set!"]}
        def gate(texts):
            return P.targets_gate([t], {}, rows(*(reading + [stand])), self.ADVISORY, True, None, texts)["failures"]
        self.assertEqual(gate({"catalog/x.yaml": "other words"}), [])
        ctx = gate({"catalog/coref.yaml": "context: - text: the earlier sentence of the set. instances"})
        self.assertEqual(len(ctx), 1)
        self.assertIn("a sentence of its context", ctx[0])
        self.assertIn("catalog/coref.yaml", ctx[0])
        rest = gate({"generated/PROMPT_CATALOG.txt": "as in a later sentence of the set, which"})
        self.assertEqual(len(rest), 1)
        self.assertIn("keep_out_also", rest[0])
        t["keep_out_also"] = "A later sentence of the set!"
        self.assertIn("`keep_out_also`", gate({})[0])

    def test_a_stand_in_is_read_after_as_many_sentences_as_its_target(self):
        reading = [target_row("t1", "intended")]
        alone = example("title/held_out/zz", ["title"], text="An invented sentence.")
        context = [{"text": "An earlier sentence.", "instances": []}]
        got = self.gate("NEW", [], reading + [alone], changed=True, keep_out=True, stand_ins=["An invented sentence."], context=context)
        self.assertEqual(len(got["failures"]), 1)
        self.assertIn("read after 0 sentence(s) of context, the target after 1", got["failures"][0])
        after = example("title/held_out/zz", ["title"], text="An invented sentence.", context=1)
        self.assertEqual(self.gate("NEW", [], reading + [after], changed=True, keep_out=True, stand_ins=["An invented sentence."], context=context)["failures"], [])

    def test_a_stand_in_gives_the_intended_statements_with_other_names(self):
        """For a sentence that stays out the stand-in is what a collect measures: one of them at least has the
        target's construction — the intended reading's statements, the names aside."""
        said = ['(: s2_p1_member (Member sk_different_1 different) (STV 1.0 0.99))', '(: s2_rc1 (Reciprocal sk_different_1) (STV 0.99 0.9))',
                '(: s2_d1 (Implication (PartOf $x sk_they_1) (Member $x document)) (STV 1.0 0.9))', '(: s2_c1 (PartOf sk_checklist_1 sk_they_1) (STV 0.99 0.9))']
        alike = ['(: s2_k1 (PartOf sk_ferret_1 sk_they_1) (STV 0.99 0.9))', '(: s2_p1_member (Member sk_different_1 different) (STV 1.0 0.99))',
                 '(: s2_rc1 (Reciprocal sk_different_1) (STV 0.99 0.9))', '(: s2_d1 (Implication (PartOf $x sk_they_1) (Member $x ferret)) (STV 1.0 0.9))']
        self.assertEqual(P.shape(said), P.shape(alike))
        self.assertEqual(P.shape(['(: n1 (Name sk_yusra_1 "Yusra of Aldmoor") (STV 1.0 0.99))']), ("(Name _ _) (STV 1.0 0.99)",))
        self.assertNotEqual(P.shape(said), P.shape(alike[:3] + ['(: s2_d1 (Implication (PartOf $x sk_they_1) (Member $x ferret)) (STV 0.9 0.7))']))   # a truth value is no name
        self.assertNotEqual(P.shape(said), P.shape(alike[:3]))
        reading = [target_row("t1", "intended", statements=said)]
        one = example("title/held_out/zz", ["title"], text="An invented sentence.", statements=alike)
        got = self.gate("NEW", [], reading + [one], changed=True, keep_out=True, stand_ins=["An invented sentence."])
        self.assertEqual((got["failures"], got["targets"][0]["alike"]), ([], ["example title/held_out/zz"]))
        other = example("title/held_out/yy", ["title"], text="Another invented sentence.", statements=alike[:2])
        both = self.gate("NEW", [], reading + [one, other], changed=True, keep_out=True, stand_ins=["An invented sentence.", "Another invented sentence."])
        self.assertEqual((both["failures"], both["targets"][0]["alike"]), ([], ["example title/held_out/zz"]))       # one of them is enough
        none = self.gate("NEW", [], reading + [other], changed=True, keep_out=True, stand_ins=["Another invented sentence."])
        self.assertEqual(len(none["failures"]), 1)
        self.assertIn("none of its stand-ins gives the statements of the intended reading", none["failures"][0])

    def test_the_two_keys_for_a_stand_in_are_told_apart(self):
        reading = [target_row("t1", "intended")]
        self.assertIn("`stand_in`", self.gate("NEW", [], reading, stand_in=["An invented sentence."])["failures"][0])
        self.assertIn("`stand_ins`", self.gate("NEW", [], reading, keep_out=True, stand_ins=True)["failures"][0])

    def test_what_the_claim_forms_keep_aside_of_a_target_is_to_account_for(self):
        got = self.gate("NEW", [], [target_row("t1", "intended", clerk={"proposals": 1, "kept": 1})])
        self.assertEqual((got["failures"], len(got["account"])), ([], 1))
        self.assertIn("claim forms keep 1 record", got["account"][0])


class PagesTests(unittest.TestCase):
    def test_the_conventions_page_quotes_the_emitter(self):
        from tmpl import catalog as CAT, suite as S
        catalog = CAT.load()
        with open(os.path.join(TEMPLATES, "CONVENTIONS.md"), encoding="utf-8") as fh:
            page = fh.read()
        blocks = re.findall(r'<!-- case: (\S+) "([^"]+)" -->\n((?:    .+\n)+)', page)
        self.assertGreaterEqual(len(blocks), 6)
        for tid, text, body in blocks:
            case = next((c for c in S.cases_of(catalog, tid, ("held_out",)) if c["text"] == text), None)
            self.assertIsNotNone(case, f"{tid}: no held-out case {text!r}")
            emitted = S.case_statements(case, case["instances"], catalog)
            for line in body.splitlines():
                self.assertIn(line.strip(), emitted, f"{tid} {text!r}")

    def test_the_brief_names_what_the_command_knows(self):
        with open(os.path.join(TEMPLATES, "PROPOSING.md"), encoding="utf-8") as fh:
            brief = fh.read()
        for verdict in P.VERDICTS:
            self.assertIn(f"`{verdict}`", brief)
        for word in ("tmpl.propose check", "tmpl.propose regenerate", "tmpl.propose accept", "tmpl.propose show", "targets.jsonl", "CHECK.md", "check.json",
                     "REPORT.txt", "change.patch", "keep_out", *P.RESERVED_SHARED[1:]):
            self.assertIn(word, brief)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(SystemExit):
            P.main(["-h"])
        for word in ("TARGETS.jsonl", "keep_out", "stand_ins", "VERDICTS", "INCOMPLETE", "ACCEPT", *P.RESERVED_SHARED[1:]):   # the help text is the module doc
            self.assertIn(word, out.getvalue())


    def test_show_prints_what_a_case_emits(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(P.show("Herons  are birds."), 0)
        self.assertIn("(: k1_inheritance (Inheritance heron bird) (STV 1.0 0.99))", out.getvalue())
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(P.show("No case has this sentence."), 1)

    def test_show_reads_a_reading_written_by_hand(self):
        """One target object in a file outside the tree: what its intended reading gives, after its context."""
        from tmpl import catalog as CAT, suite as S
        catalog = CAT.load()
        plain = next(c for c in S.cases_of(catalog, "class-statement", ("held_out",)) if c["text"] == "Herons are birds.")
        after = next(c for tid in sorted(catalog) for c in S.cases_of(catalog, tid, ("held_out",)) if c.get("context") and c.get("instances")
                     and not S.is_question_case(c, catalog))
        with tempfile.TemporaryDirectory() as tmp:
            def shown(target, **kw):
                path = os.path.join(tmp, "reading.json")
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump(target, fh)
                out = io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                    code = P.show_reading(path, **kw)
                return code, out.getvalue()
            def spans(case):                                                    # a reading written by hand carries its spans
                return [dict(i, span=case["text"].rstrip(".!?")) for i in case["instances"]]
            code, text = shown({"id": "t1", "text": plain["text"], "intended": {"instances": spans(plain), "unmapped": []}})
            self.assertEqual(code, 0, text)
            self.assertIn("(: k1_inheritance (Inheritance heron bird) (STV 1.0 0.99))", text)
            self.assertIn("written by hand", text)
            code, text = shown({"id": "t1", "text": plain["text"], "intended": {"instances": plain["instances"], "unmapped": []}})
            self.assertEqual(code, 1, text)                                    # without them it emits, and the finding is shown
            self.assertIn("span-missing", text)
            code, text = shown({"id": "t2", "text": after["text"], "context": after["context"],
                                "reported": {"instances": spans(after), "unmapped": after.get("unmapped") or []}}, which="reported")
            self.assertEqual(code, 0, text)
            self.assertIn("as it was received", text)                          # a reported reply is the parser's own,
            self.assertNotIn("written by hand", text)                          # never called hand-written
            for line in S.case_statements(after, after["instances"], catalog, after.get("unmapped")):
                self.assertIn(line, text)
            self.assertIn(f"after {len(after['context'])} sentence(s) of context", text)
            asked = next(c for tid in sorted(catalog) for c in S.cases_of(catalog, tid, ("held_out",)) if c.get("context") and c.get("instances")
                         and S.is_question_case(c, catalog))
            code, text = shown({"id": "t5", "text": asked["text"], "context": asked["context"], "intended": {"instances": spans(asked), "unmapped": []}})
            self.assertEqual(code, 0, text)                                    # a question after a context: its query, not "0 statements"
            self.assertIn("1 queries", text)
            self.assertIn("(: $prf ", text)
            code, text = shown({"id": "t3", "text": plain["text"], "intended": {"instances": [{"t": "class-statement", "id": "k1"}], "unmapped": []}})
            self.assertEqual(code, 1, text)                                    # a reading the validator refuses: shown, with why
            self.assertIn("malformed", text)
            self.assertEqual(shown({"id": "t4", "text": plain["text"]})[0], 2)  # no reading under that key


class RowsTests(unittest.TestCase):
    def test_a_sentence_read_after_a_context_is_lowered_and_typed_like_any_other(self):
        """The case that carries a target's construction is often read after a context: it is written for each consumer
        as its text is, and a target read after a context is typed as a case is."""
        from tmpl import catalog as CAT, suite as S
        catalog = CAT.load()
        after = next(c for tid in sorted(catalog) for c in S.cases_of(catalog, tid, ("held_out",)) if c.get("context") and c.get("instances")
                     and not S.is_question_case(c, catalog))
        asked = next(c for tid in sorted(catalog) for c in S.cases_of(catalog, tid, ("held_out",)) if c.get("context") and c.get("instances")
                     and S.is_question_case(c, catalog))
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, "raw"))
            with open(os.path.join(tmp, "targets.jsonl"), "w", encoding="utf-8") as fh:
                fh.write(json.dumps({"id": "t1", "text": after["text"], "verdict": "COVERED", "context": after["context"],
                                     "intended": {"instances": after["instances"], "unmapped": after.get("unmapped") or []}}) + "\n")
                fh.write(json.dumps({"id": "t2", "text": asked["text"], "verdict": "COVERED", "context": asked["context"],
                                     "intended": {"instances": asked["instances"], "unmapped": []}}) + "\n")
            got, counts = P.rows_of(TEMPLATES, os.path.join(tmp, "raw"), os.path.join(tmp, "rows.jsonl"), os.path.join(tmp, "targets.jsonl"))
        cases = [r for rid, r in got.items() if rid.startswith("example ") and r.get("context") and r.get("statements")]
        self.assertTrue(cases)
        for r in cases:
            self.assertIn("statements", r.get("master") or {}, r["id"])        # written for the engine target …
            self.assertIn("clerk", r, r["id"])                                  # … and as claim forms
        target = got["target t1/intended"]
        self.assertEqual(target["status"], "ok")
        self.assertNotIn("not run", target["typecheck"])                        # typed, or no engine package here
        self.assertIn(target["typecheck"], ("ran", "skipped (no petta package)"))
        self.assertIn("statements", target.get("master") or {})
        question = got["target t2/intended"]                                    # a question after a context asks, as a case does
        self.assertEqual((question["status"], question.get("question")), ("ok", True))
        self.assertTrue(question.get("queries") and all(q.startswith("(: $prf ") for q in question["queries"]), question.get("queries"))
        self.assertIn("queries", question.get("master") or {})
        self.assertEqual(counts["targets"], 2)


class TestFilesTests(unittest.TestCase):
    """What the check says of the test files it ran, read from each file's own last lines."""
    PLAIN = "class T(unittest.TestCase):\n    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n"
    WHOLE_CLASS_SKIPS = '@unittest.skipUnless(False, "needs an engine")\n' + PLAIN + "\n    def test_c(self):\n        pass\n"
    SET_UP_SKIPS = ('class T(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n'
                    '        raise unittest.SkipTest("no engine runs here")\n\n    def test_a(self):\n        pass\n')
    ONE_TEST_SKIPS = PLAIN + '\n    def test_c(self):\n        self.skipTest("not written for this engine")\n'

    def tree(self, **files):
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        os.makedirs(os.path.join(root, "tests"))
        for name, body in files.items():
            with open(os.path.join(root, "tests", name + ".py"), "w", encoding="utf-8") as fh:
                fh.write("import unittest\n\n\n" + body + "\n\nunittest.main()\n")
        return root

    def test_a_file_that_ran_tests_and_skipped_one_did_not_lack_an_engine(self):
        got = P.run_tests(self.tree(test_plain=self.PLAIN, test_rules=self.ONE_TEST_SKIPS))
        self.assertEqual((got["files"], got["tests"], got["failures"], got["skipped"]), (2, 5, [], []))
        self.assertEqual(got["skipped_some"], ["tests/test_rules.py: Ran 3 tests, OK (skipped=1)"])
        self.assertEqual(P.tests_note(got), "2 test files, 5 tests; 1 file that ran skipped tests of its own")
        self.assertEqual(P.tests_uncovered(got), ["tests that a file skipped while it ran its others (tests/test_rules.py: Ran 3 tests, "
                                                  "OK (skipped=1)): what they check is not checked here"])

    def test_a_file_that_ran_none_of_its_tests_needs_an_engine(self):
        got = P.run_tests(self.tree(test_plain=self.PLAIN, test_on_engine=self.WHOLE_CLASS_SKIPS, test_on_engine_too=self.SET_UP_SKIPS))
        self.assertEqual((got["files"], got["tests"], got["failures"], got["skipped_some"]), (3, 5, [], []))
        self.assertEqual(got["skipped"], ["tests/test_on_engine.py: (skipped=3) (it needs an engine)",
                                          "tests/test_on_engine_too.py: (skipped=1) (it needs an engine)"])
        self.assertEqual(P.tests_note(got), "3 test files, 5 tests; 2 files skipped their tests for lack of an engine")
        self.assertEqual(P.tests_uncovered(got), ["2 test files need an engine and skipped their tests (tests/test_on_engine.py, "
                                                  "tests/test_on_engine_too.py): no engine loaded anything of the proposal"])

    def test_two_such_files_and_none(self):
        self.assertEqual(P.tests_note({"files": 4, "tests": 9, "skipped": [], "skipped_some": ["tests/a.py: …", "tests/b.py: …"]}),
                         "4 test files, 9 tests; 2 files that ran skipped tests of their own")
        plain = {"files": 4, "tests": 9, "skipped": [], "skipped_some": []}
        self.assertEqual((P.tests_note(plain), P.tests_uncovered(plain)), ("4 test files, 9 tests", []))


class AcceptTests(unittest.TestCase):
    CHANGE = "diff --git a/{0} b/{0}\nindex 1..2 100644\n--- a/{0}\n+++ b/{0}\n@@ -1 +1 @@\n-a\n+b\n"

    def test_a_patch_of_a_proposals_files_is_read(self):
        text = "".join(self.CHANGE.format(p) for p in ("templates/catalog/copular.yaml", "templates/catalog/_general.yaml",
                                                       "templates/atom-type-substrates.json", "templates/generated/PROMPT_CATALOG.txt"))
        text += ("diff --git a/templates/catalog/title.yaml b/templates/catalog/title.yaml\nnew file mode 100644\n--- /dev/null\n"
                 "+++ b/templates/catalog/title.yaml\n@@ -0,0 +2 @@\n+id: title\n+deleted file mode: a line of a file's content, not a header\n")
        paths, problems = P.patch_paths(text)
        self.assertEqual((len(paths), problems), (5, []))

    def test_a_patch_that_reaches_further_is_refused(self):
        for path in ("templates/tests/test_x.py", "templates/tmpl/emit.py", "templates/yaml.py", "semantic-parse.py", "templates/rules.yaml",
                     "templates/suite/raw/copular/ab.r1.json", "templates/catalog/sub/x.yaml", "templates/generated/../tmpl/emit.py",
                     "templates/catalog/x.py", ".github/workflows/x.yml", "templates/README.md"):
            self.assertEqual(len(P.patch_paths(self.CHANGE.format(path))[1]), 1, path)
        head = "diff --git a/templates/catalog/copular.yaml b/templates/catalog/copular.yaml\n"
        for extra in ("deleted file mode 100644\n", "old mode 100644\nnew mode 100755\n", "rename from x\nrename to y\n", "GIT binary patch\n",
                      "new file mode 120000\n", "new file mode 100755\n"):
            self.assertTrue(P.patch_paths(head + extra)[1], extra)
        self.assertTrue(P.patch_paths("diff --git a/templates/catalog/a.yaml b/templates/catalog/b.yaml\n")[1])                      # a rename
        self.assertTrue(P.patch_paths('diff --git "a/templates/catalog/a b.yaml" "b/templates/catalog/a b.yaml"\n')[1])
        self.assertTrue(P.patch_paths("diff --git a/templates/generated/NEW.txt b/templates/generated/NEW.txt\nnew file mode 100644\n")[1])
        self.assertEqual(P.patch_paths("")[1], ["the patch names no file"])

    def test_accept_stops_before_anything_is_applied(self):
        with tempfile.TemporaryDirectory() as hand, tempfile.TemporaryDirectory() as work:
            out = io.StringIO()
            args = argparse.Namespace(handback=hand, work=work, base=None)
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                self.assertEqual(P.accept(args), 2)                                      # no patch in the hand-back
                with open(os.path.join(hand, "change.patch"), "w", encoding="utf-8") as fh:
                    fh.write(self.CHANGE.format("templates/tests/test_x.py"))
                self.assertEqual(P.accept(args), 1)                                      # a patch that holds code
                inside = argparse.Namespace(handback=hand, work=os.path.join(TEMPLATES, "accept-work"), base=None)
                self.assertEqual(P.accept(inside), 2)                                    # a work folder inside the repository
            self.assertIn("REFUSED before anything was applied or run", out.getvalue())
            self.assertEqual(os.listdir(work), [])
            self.assertFalse(os.path.exists(os.path.join(TEMPLATES, "accept-work")))


class CommandTests(unittest.TestCase):
    def test_this_tree_against_itself_differs_in_nothing(self):
        with tempfile.TemporaryDirectory() as out:
            args = argparse.Namespace(base=TEMPLATES, out=out, targets=None, maintainer=False, no_tests=True, keep_rows=False)
            with contextlib.redirect_stdout(io.StringIO()):
                code = P.check(args)
            with open(os.path.join(out, "check.json"), encoding="utf-8") as fh:
                res = json.load(fh)
            with open(os.path.join(out, "CHECK.md"), encoding="utf-8") as fh:
                report = fh.read()
        self.assertEqual((code, res["verdict"]), (3, "INCOMPLETE"))                 # the tests were left out: never a pass
        skipped = {"tests"} | ({"types"} if res["counts"]["proposal"]["typecheck"] != "ran" else set())
        self.assertEqual({k for k, g in res["gates"].items() if g["state"] != "ok"}, skipped)
        cmp_ = res["comparison"]
        self.assertEqual(cmp_["records"]["same"], cmp_["records"]["n"])
        self.assertEqual(cmp_["examples"]["same"], cmp_["examples"]["n"])
        self.assertGreater(cmp_["records"]["n"], 1000)
        self.assertEqual(res["account"], [])
        self.assertNotIn(out, report)                                               # no path of the machine in the report
        self.assertNotIn(TEMPLATES, report)

    def test_a_tree_with_a_stray_file_is_named_and_not_run(self):
        with tempfile.TemporaryDirectory() as out:
            args = argparse.Namespace(base="HEAD", out=out, targets=None, maintainer=False, no_tests=True, keep_rows=False)
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                code = P._stopped(args, out, ["tests/test_extra.py", "yaml.py", "../notes.txt"])
            with open(os.path.join(out, "CHECK.md"), encoding="utf-8") as fh:
                report = fh.read()
            with open(os.path.join(out, "check.json"), encoding="utf-8") as fh:
                res = json.load(fh)
        self.assertEqual((code, res["verdict"], res["stopped"]), (1, "FAIL", True))
        self.assertIn("NOTHING OF THE TREE WAS RUN", report)
        for path in ("tests/test_extra.py", "yaml.py", "../notes.txt"):
            self.assertIn(f"[scope] {path} is new or changed", report)
        self.assertIn("nothing of the tree was run", said.getvalue())

    def test_the_check_stops_before_it_runs_a_tree_that_holds_a_stray_file(self):
        with tempfile.TemporaryDirectory() as base, tempfile.TemporaryDirectory() as out:
            shutil.copytree(TEMPLATES, os.path.join(base, "templates"),              # the base: this tree without one test file
                            ignore=lambda folder, names: [n for n in names if n in ("__pycache__", "test_propose.py")])
            args = argparse.Namespace(base=base, out=out, targets=None, maintainer=False, no_tests=True, keep_rows=False)
            with contextlib.redirect_stdout(io.StringIO()):
                code = P.check(args)
            with open(os.path.join(out, "CHECK.md"), encoding="utf-8") as fh:
                report = fh.read()
        self.assertEqual(code, 1)
        self.assertIn("NOTHING OF THE TREE WAS RUN", report)
        self.assertIn("[scope] tests/test_propose.py is new or changed", report)

    def test_the_report_goes_outside_the_tree(self):
        args = argparse.Namespace(base=TEMPLATES, out=os.path.join(TEMPLATES, "check-out"), targets=None, maintainer=False, no_tests=True, keep_rows=False)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            self.assertEqual(P.check(args), 2)
        self.assertIn("outside the repository", err.getvalue())
        self.assertFalse(os.path.exists(os.path.join(TEMPLATES, "check-out")))


if __name__ == "__main__":
    unittest.main(verbosity=1)
