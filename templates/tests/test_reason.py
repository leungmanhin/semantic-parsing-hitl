"""The reasoning setup on our engine line (tmpl.reason): the resolved view, the rules split by stage, the question job.
The engine side (saturation, then asking) is tests/test_query_engine.py.

    python -m unittest tests.test_reason        (from templates/)
"""
from __future__ import annotations

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))

from tmpl import answers as A, reason as R, rules as RU  # noqa: E402

STATEMENTS = ['(: n1 (Name sk_stanley_1 "Stanley") (STV 1.0 0.99))',
              "(: m1 (Member sk_his_1 male) (STV 1.0 0.99))",
              "(: c1 (Coref sk_his_1 sk_stanley_1) (STV 0.99 0.9))",
              '(: n2 (Name sk_stanley_2 "Stanley") (STV 1.0 0.99))',
              "(: c2 (Coref sk_stanley_2 sk_his_1) (STV 0.99 0.9))",
              "(: c3 (Coref sk_alan_1 sk_brother_1) (STV 0.8 0.9))",
              "(: p1 (Theme sk_son_1 sk_stanley_2) (STV 1.0 0.99))"]


class ResolvedView(unittest.TestCase):
    def test_certain_links_merge_and_weaker_ones_stay_links(self):
        v = R.view(STATEMENTS)
        self.assertEqual(v["canon"], {"sk_his_1": "sk_stanley_1", "sk_stanley_2": "sk_stanley_1"})   # a chain followed
        text = " ".join(v["statements"])
        self.assertIn("(Member sk_stanley_1 male)", text)                # the pronoun's gender is the person's
        self.assertIn("(Theme sk_son_1 sk_stanley_1)", text)
        self.assertNotIn("(Coref sk_his_1", text)                       # a merged link holds by the merge
        self.assertIn("(Coref sk_alan_1 sk_brother_1)", text)           # a likely link stays a link
        self.assertEqual(text.count('(Name sk_stanley_1 "Stanley")'), 1)   # the second mention's Name, stated once
        self.assertEqual(R.on_view("(: $prf (Theme $s sk_his_1) $tv)", v["canon"]), "(: $prf (Theme $s sk_stanley_1) $tv)")

    def test_a_stated_identity_merges_like_a_certain_link_and_one_mention_can_join_two(self):
        """His name is Craig: the mention his is the son by coref and Craig by a stated identity — one person."""
        st = ["(: a (Member sk_son_1 son) (STV 1.0 0.99))", "(: b (Member sk_his_1 male) (STV 1.0 0.99))",
              "(: c (Coref sk_his_1 sk_son_1) (STV 0.99 0.9))", '(: d (Name sk_craig_1 "Craig") (STV 1.0 0.99))',
              "(: e (Same sk_his_1 sk_craig_1) (STV 1.0 0.99))", "(: f (Not (Same sk_thief_1 sk_teodor_1)) (STV 1.0 0.99))"]
        v = R.view(st)
        self.assertEqual(v["canon"], {"sk_his_1": "sk_son_1", "sk_craig_1": "sk_son_1"})   # the class named by its first mention
        text = " ".join(v["statements"])
        self.assertIn('(Name sk_son_1 "Craig")', text)
        self.assertIn("(Member sk_son_1 male)", text)
        self.assertNotIn("(Same ", text.replace("(Not (Same sk_thief_1 sk_teodor_1))", ""))   # a denied identity merges nothing
        self.assertIn("(Not (Same sk_thief_1 sk_teodor_1))", text)

    def test_no_link_no_change(self):
        plain = ["(: x (Member sk_ferret_1 ferret) (STV 1.0 0.99))"]
        self.assertEqual(R.view(plain), {"statements": plain, "canon": {}})


class Stages(unittest.TestCase):
    def test_the_closure_stage_is_apart_and_the_files_say_the_same(self):
        rules = RU.load()
        self.assertEqual(R.rule_sets()["target"], R.MASTER)                                   # the jobs are for upstream master
        for target, seeded, closure in ((R.MASTER, RU.GENERATED_MASTER, RU.GENERATED_MASTER_CLOSURE),
                                        ("pettachainer", RU.GENERATED, RU.GENERATED_CLOSURE)):
            with self.subTest(target):
                sets = R.rule_sets(target=target)
                self.assertEqual(len(sets["closure"]),
                                 sum(1 for r in RU.lowered(rules, RU.load_closures(rules=rules), target) if r["stage"] == "closure"))
                self.assertTrue(all(s.startswith("(: kin_") for s in sets["closure"]))
                self.assertFalse(any(s.startswith("(: kin_compose") for s in sets["query"]))
                self.assertTrue(any(s.startswith("(: kin_state_member") for s in sets["query"]))
                self.assertTrue(any("(KinGeneral son child)" in s for s in sets["facts"]))
                files = R.rule_sets_from_files(seeded, closure, target)
                self.assertEqual({k: sorted(v) if isinstance(v, list) else v for k, v in files.items()},
                                 {k: sorted(v) if isinstance(v, list) else v for k, v in sets.items()})
        told = R.rule_sets()                                                                  # what upstream master is told first
        self.assertEqual(told["specializing"], ["Counterfactual", "Look", "Sound", "Feel", "Smell", "Taste", "Seem", "Appear", "ThemeClause", "Kin"])
        self.assertIn("ThemeClause", told["predicates"])                                      # the clause head is declared with the predicates
        self.assertTrue({"Agent", "Kin", "KinWord", "male", "uncle"} <= set(told["predicates"]))
        self.assertNotIn("predicates", R.rule_sets(target="pettachainer"))

    def test_a_question_job_saturates_the_closure_and_asks_with_the_rest(self):
        sets = R.rule_sets()
        job = R.question_job(STATEMENTS, ["(: $prf (Theme $s sk_stanley_2) $tv)"], sets)
        self.assertEqual(job["queries"], ["(: $prf (Theme $s sk_stanley_1) $tv)"])
        self.assertEqual(job["saturate"]["rules"], sets["closure"])
        self.assertFalse(set(job["rules"]) & set(sets["closure"]))
        self.assertTrue(set(sets["facts"]) <= set(job["rules"]))
        none = R.question_job(STATEMENTS, [], {"facts": [], "closure": [], "query": []})
        self.assertNotIn("saturate", none)
        # upstream master: what its engine is told first, the text's own classes, and the forward budget it needs
        self.assertEqual((job["target"], job["predicates"], job["specializing"]), (R.MASTER, sets["predicates"], sets["specializing"]))
        self.assertEqual(job["saturate"]["steps"], R.SATURATION_STEPS[R.MASTER])
        # the closure's head is specializing where the question is asked, never in the stage that derives it: the
        # runner builds the closure stage's engine without the heads that stage's own rules conclude
        self.assertIn("Kin", job["specializing"])
        derived = A.concluded_heads(job["saturate"]["rules"])
        self.assertTrue({"Kin", "KinWord"} <= derived, derived)
        self.assertFalse({"Theme", "Look", "KinGeneral", "And", "Not"} & derived, derived)
        self.assertEqual(A.stage_specializing(job["specializing"], job["saturate"]["rules"]), [h for h in job["specializing"] if h != "Kin"])
        self.assertEqual(A.stage_specializing(None, job["saturate"]["rules"]), [])              # our engine line: nothing declared
        two_way = ["(: r (BiImplication (And (P $x) (Q $x)) (Not (R $x))) (CTV (STV 1.0 0.99) (STV 0.0 1.0)))"]
        self.assertEqual(A.concluded_heads(two_way), {"P", "Q", "R"})                          # a two-way rule: both sides
        self.assertTrue({c for st in STATEMENTS for c in re.findall(r"\(Member \S+ ([a-z_]+)\)", st)} <= set(job["classes"]))
        ours = R.question_job(STATEMENTS, ["(: $prf (Theme $s sk_stanley_2) $tv)"], R.rule_sets(target="pettachainer"))
        self.assertEqual(ours["saturate"]["steps"], 2000)
        self.assertFalse({"predicates", "specializing", "classes"} & set(ours))

    def test_a_job_for_upstream_master_is_in_that_engine_s_spelling(self):
        statements = ["(: a (Member sk_report_1 (Narrow report (Mod progress))) (STV 1.0 0.99))",
                      '(: b (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))',
                      "(: c (Bearer sk_married_1 sk_yusra_1) (STV 1.0 0.99))"]
        asked = ["(: $prf (And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s $who)) $tv)",
                 "(: $prf (Member $x (Narrow report (Mod progress))) $tv)"]
        low = R.lowered(statements, asked)
        self.assertEqual(low["statements"], ["(: a (Member sk_report_1 report__mod_progress) (STV 1.0 0.99))"] + statements[1:])
        self.assertEqual(low["definitions"], ["(: kind__report__mod_progress (Inheritance report__mod_progress report) (STV 1.0 0.99))",
                                              "(: by_1__report__mod_progress (NarrowBy report__mod_progress (Mod progress)) (STV 1.0 0.99))"])
        self.assertEqual(low["queries"], ["(: $prf (And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s $who) "
                                          "(Compute != (sk_yusra_1 $who) -> true)) $tv)",
                                          "(: $prf (Member $x report__mod_progress) $tv)"])
        self.assertEqual(low["classes"], ["report", "report__mod_progress"])
        same = R.lowered(statements, asked, "pettachainer")                                   # our engine line: as written
        self.assertEqual((same["statements"], same["queries"], same["definitions"], same["classes"]), (statements, asked, [], []))

    def test_a_closure_rule_must_be_a_plain_deductive_implication_with_a_role(self):
        bad = [{"id": "x", "meaning": "m", "premises": ["(Coref $a $b)"], "conclusion": "(Coref $b $a)",
                "truth": {"strength": 1.0, "confidence": 0.99}, "semantics": "equivalence", "closure": {"name": "kin", "role": "base"}},
               {"id": "y", "meaning": "m", "premises": ["(Coref $a $b)"], "conclusion": "(Coref $b $a)",
                "truth": {"strength": 1.0, "confidence": 0.99}, "semantics": "deductive", "closure": {"name": "kin", "role": "later"}}]
        problems = RU.check(bad)
        self.assertTrue(any("plain deductive implication" in p for p in problems))
        self.assertTrue(any("role one of" in p for p in problems))


def _rule(rid, premises, conclusion, closure=None, computations=None):
    r = {"id": rid, "meaning": rid, "premises": premises, "conclusion": conclusion,
         "truth": {"strength": 1.0, "confidence": 0.99}, "semantics": "deductive"}
    if closure:
        r["closure"] = closure
    if computations:
        r["computations"] = computations
    return r


CLOSURE = [{"id": "kin", "meaning": "m", "head": "Kin", "depth": 4}]
NATURAL = [
    _rule("base", ["(KinGeneral $w $n)", "(KinWord $w $x $y)"], "(Kin $n $x $y)", {"name": "kin", "role": "base"}),
    _rule("conv", ["(KinConverse $n $c)", "(Kin $n $x $y)"], "(Kin $c $y $x)", {"name": "kin", "role": "converse"}),
    _rule("comp", ["(KinCompose $a $b $c)", "(Kin $a $x $y)", "(Kin $b $y $z)"], "(Kin $c $x $z)", {"name": "kin", "role": "compose"}),
    _rule("out", ["(Kin $n $x $y)"], "(Member (sk_kin $n $x $y) $n)"),
]


class Unrolling(unittest.TestCase):
    def test_a_natural_closure_unrolls_acyclic(self):
        """Depth 0 for a base conclusion, d + 1 for a composition of a depth-d atom with a depth-0 one below the bound,
        each converse folded into its producers (and not lowered itself), a reader outside the closure at any depth."""
        got = {r["id"]: r for r in RU.unroll(NATURAL, CLOSURE)}
        self.assertEqual(sorted(got), ["base", "base_converse", "comp", "comp_converse", "out"])
        self.assertEqual(got["base"]["conclusion"], "(Kin 0 $n $x $y)")
        self.assertEqual(got["base_converse"]["premises"], ["(KinGeneral $w $n)", "(KinConverse $n $c)", "(KinWord $w $x $y)"])
        self.assertEqual(got["base_converse"]["conclusion"], "(Kin 0 $c $y $x)")
        self.assertEqual(got["comp"]["premises"], ["(KinCompose $a $b $c)", "(Kin $d $a $x $y)", "(Kin 0 $b $y $z)"])
        self.assertEqual(got["comp"]["computations"][:2], [{"result": "$e", "op": "+", "args": ["$d", 1]},
                                                           {"result": True, "op": "<", "args": ["$e", 4]}])
        self.assertEqual(got["comp"]["conclusion"], "(Kin $e $c $x $z)")
        self.assertEqual(got["comp_converse"]["premises"][:2], ["(KinCompose $a $b $c)", "(KinConverse $c $f)"])   # renamed apart
        self.assertEqual(got["comp_converse"]["conclusion"], "(Kin $e $f $z $x)")
        self.assertEqual(got["out"]["premises"], ["(Kin $d $n $x $y)"])
        self.assertEqual({r["stage"] for r in got.values() if r["id"] != "out"}, {"closure"})
        self.assertEqual(got["out"]["stage"], "query")

    def test_the_closures_are_checked_against_their_rules(self):
        wrong = NATURAL + [_rule("stray", ["(KinWord $w $x $y)"], "(Kin $w $x $y)"),
                           _rule("bad_compose", ["(Kin $a $x $y)"], "(Kin $a $y $x)", {"name": "kin", "role": "compose"}),
                           _rule("ghost", ["(KinWord $w $x $y)"], "(KinWord $w $y $x)", {"name": "nowhere", "role": "input"})]
        problems = RU.check_closures(CLOSURE, wrong)
        self.assertTrue(any("stray" in p and "not one of its rules" in p for p in problems))
        self.assertTrue(any("bad_compose" in p and "reads 2" in p for p in problems))
        self.assertTrue(any("ghost" in p and "not declared" in p for p in problems))
        self.assertEqual(RU.check_closures(CLOSURE, NATURAL), [])


if __name__ == "__main__":
    unittest.main()
