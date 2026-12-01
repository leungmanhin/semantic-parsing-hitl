"""Tests for truth values inside a term: what the emitter writes where a statement cannot carry an instance's own
truth value (``emit``: ``stated_term``, ``keeps_truth``, ``dropped_truth``) and what the validator says of the rest
(``validate.truth_lints``: ``denial-not-stated``, a failure; ``strength-not-stated``, advisory).

* a rule over "no …" alone is a statement at strength 0.0; held by a report, a belief, a condition or a template a
  reply declares itself, it is written with the denial in the term, (Implication A (Not B)) — the same for few and
  never; a modal or a negation over ONE clause passes the strength upward at the top level and is written over the
  denied rule under a report;
* a hedge ("unlikely") and a class statement with "no" have no consequent to negate: their term stands, the denial
  is in no statement, and the reply fails;
* a clause a factive verb states at the top level keeps ITS OWN truth value there — the rule at (0.0, 0.9), an
  unlikely clause at (0.1, 0.7), a plain clause at the verb's default;
* a rule reads its weak norm (guests should sign: the rule holds at 0.7) and answers for it from there on; any other
  strength (every, should) is advisory; a bare generic and a plain clause are nothing;
* the catalog's own examples write no denial into a term and drop none;
* the sentence-by-sentence records carry a finding once, with the sentence that brings it.

Run from ``templates/``: ``python tests/test_truth_dropped.py``
"""
from __future__ import annotations

import copy
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import blocks as B, catalog as CAT, emit as E, validate as V  # noqa: E402

try:
    from tmpl import imagine as IM  # noqa: F401  (the improvise mode's own templates, when the tree has them)

    HAVE_IMAGINE = True
except ImportError:
    HAVE_IMAGINE = False

CATALOG = CAT.load()

OTTOLINE = [{"t": "named-entity", "id": "n1", "name": "Ottoline"}]
LAMINE = [{"t": "named-entity", "id": "n2", "name": "Lamine"}]
# Nobody has a key.
NOBODY = [{"t": "range", "id": "q1", "class": "person", "quantifier": "no"},
          {"t": "witness", "id": "x2", "class": "key"},
          {"t": "possession", "id": "p1", "verb": "have", "holder": "@q1", "possessed": "@x2", "tense": "present"},
          {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@p1"]}]
SAID = {"t": "attitude", "id": "e1", "verb": "say", "holder": "@n1", "factive": False, "tense": "past"}
KNOWS = {"t": "attitude", "id": "e1", "verb": "know", "holder": "@n1", "factive": True, "tense": "present"}
WHISTLES = {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n2", "tense": "present"}
UNLIKELY = {"t": "hedge", "id": "s1", "word": "unlikely", "over": ["@v1"]}
NEVER = [{"t": "range", "id": "q2", "class": "occasion"},
         {"t": "frequency", "id": "f1", "occasion": ["@q2"], "level": "never", "word": "never", "over": ["@v1"]}]
THIEF = {"t": "class-statement", "id": "c1", "subject": "locksmith", "predicate": "thief", "form": "noun", "definitional": False,
         "quantifier": "no", "tense": "present"}
# Guests should sign the ledger.
SIGN = [{"t": "range", "id": "q1", "class": "guest"}, {"t": "witness", "id": "x1", "class": "ledger", "definite": True},
        {"t": "activity", "id": "v1", "verb": "sign", "actor": "@q1", "patient": "@x1", "tense": "present"},
        {"t": "norm", "id": "s1", "kind": "obligation", "weak": True, "word": "should", "over": ["@v1"]},
        {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@s1"]}]
HAS = "(And (Member (sk_have $x) have) (Holder (sk_have $x) $x) (Theme (sk_have $x) (sk_key $x)) (Member (sk_key $x) key))"
RULE = f"(Implication (Member $x person) {HAS})"                  # the rule as its own statement states it, at strength 0.0
DENIED = f"(Implication (Member $x person) (Not {HAS}))"          # … and as another statement's term holds it


def quantified(word):
    return [{**NOBODY[0], "quantifier": word}] + NOBODY[1:] if word else [{"t": "range", "id": "q1", "class": "person"}] + NOBODY[1:]


def emitted(instances):
    return E.emit({"id": "x", "instances": instances}, CATALOG)


def findings(instances, **kw):
    res = V.inspect({"id": "x", "instances": instances, "unmapped": [], "issues": []}, CATALOG, **kw)
    return res, [(f["kind"], f.get("instance"), f.get("holder")) for f in res["findings"]
                 if f["kind"] in ("denial-not-stated", "strength-not-stated")]


class ARulesDenialIsWrittenIntoTheTerm(unittest.TestCase):
    def test_the_rule_alone_is_a_statement_at_its_own_strength(self):
        out = emitted(NOBODY)
        self.assertEqual(out["dropped_truth"], [])
        self.assertIn(f"(: r1_implication {RULE} (STV 0.0 0.9))", out["statements"])

    def test_a_report_holds_the_rule_with_its_denial(self):
        out = emitted(OTTOLINE + NOBODY + [{**SAID, "content": ["@r1"]}])
        self.assertIn(f"(: e1_theme (Theme sk_say_1 {DENIED}) (STV 1.0 0.99))", out["statements"])
        self.assertNotIn(RULE, " ".join(out["statements"]))                    # nowhere without the denial
        self.assertEqual(out["dropped_truth"], [{"inst": "r1", "strength": 0.0, "fallback": 0.9, "holder": "e1",
                                                 "slot": "content", "denied": True}])

    def test_a_modal_and_a_negation_pass_the_strength_upward_and_stand_over_the_denied_rule_in_a_report(self):
        for op, head in (({"t": "modal", "id": "s1", "head": "Might", "over": ["@r1"]}, "Might"),
                         ({"t": "negation", "id": "s1", "over": ["@r1"]}, "Not")):
            out = emitted(NOBODY + [op])                                        # at the top level: as it always was
            self.assertEqual(out["dropped_truth"], [], head)
            self.assertIn(f"({head} {RULE}) (STV 0.0 0.9))", " ".join(out["statements"]))
            out = emitted(OTTOLINE + NOBODY + [op, {**SAID, "content": ["@s1"]}])
            self.assertIn(f"(: e1_theme (Theme sk_say_1 ({head} {DENIED})) (STV 1.0 0.99))", out["statements"], head)
            self.assertEqual([(d["inst"], d["holder"], d["denied"]) for d in out["dropped_truth"]], [("r1", "e1", True)])

    def test_a_condition_holds_it_so_too(self):
        waits = OTTOLINE + NOBODY + [{"t": "activity", "id": "v2", "verb": "wait", "actor": "@n1", "tense": "present"},
                                     {"t": "conditional", "id": "r2", "condition": ["@r1"], "over": ["@v2"]}]
        out = emitted(waits)                                                    # if nobody has a key, Ottoline waits
        self.assertIn(f"(: r2_implication (Implication {DENIED} (And (Member sk_wait_1 wait) (Agent sk_wait_1 sk_ottoline_1))) (STV 1.0 0.9))",
                      out["statements"])
        self.assertNotIn(RULE, " ".join(out["statements"]))

    def test_few_and_never(self):
        out = emitted(OTTOLINE + quantified("few") + [{**SAID, "content": ["@r1"]}])
        self.assertIn(f"(: e1_theme (Theme sk_say_1 {DENIED}) (STV 1.0 0.99))", out["statements"])
        out = emitted(OTTOLINE + LAMINE + [WHISTLES] + NEVER + [{**SAID, "content": ["@f1"]}])
        self.assertIn("(: e1_theme (Theme sk_say_1 (Implication (Member $x occasion) (Not (And (Member (sk_whistle $x) whistle) "
                      "(Agent (sk_whistle $x) sk_lamine_1) (Time (sk_whistle $x) $x))))) (STV 1.0 0.99))", out["statements"])
        self.assertEqual([d["denied"] for d in out["dropped_truth"]], [True])

    def test_a_hedge_and_a_class_statement_have_no_consequent_to_negate(self):
        out = emitted(OTTOLINE + LAMINE + [WHISTLES, UNLIKELY, {**SAID, "content": ["@s1"]}])
        self.assertIn("(: e1_theme (Theme sk_say_1 (And (Member sk_whistle_1 whistle) (Agent sk_whistle_1 sk_lamine_1))) (STV 1.0 0.99))",
                      out["statements"])
        self.assertEqual([(d["inst"], d["strength"], d["denied"]) for d in out["dropped_truth"]], [("s1", 0.1, False)])
        teodor = [{"t": "named-entity", "id": "n1", "name": "Teodor"}]
        out = emitted(teodor + [THIEF, {"t": "attitude", "id": "e1", "verb": "believe", "holder": "@n1", "content": ["@c1"],
                                         "factive": False, "tense": "present"}])
        self.assertIn("(: e1_theme (Theme sk_believe_1 (Inheritance locksmith thief)) (STV 1.0 0.99))", out["statements"])
        self.assertEqual([(d["inst"], d["strength"], d["denied"]) for d in out["dropped_truth"]], [("c1", 0.0, False)])

    def test_no_other_strength_changes_a_term(self):
        for word in ("every", "most", "many", None):
            out = emitted(OTTOLINE + quantified(word) + [{**SAID, "content": ["@r1"]}])
            self.assertIn(f"(: e1_theme (Theme sk_say_1 {RULE}) (STV 1.0 0.99))", out["statements"], word)
        self.assertEqual(emitted(OTTOLINE + quantified(None) + [{**SAID, "content": ["@r1"]}])["dropped_truth"], [])
        self.assertEqual(emitted(OTTOLINE + LAMINE + [WHISTLES, {**SAID, "content": ["@v1"]}])["dropped_truth"], [])

    def test_a_rule_reads_its_weak_norm_and_answers_for_it(self):
        out = emitted(SIGN)
        self.assertEqual(out["dropped_truth"], [])
        self.assertTrue(any(s.endswith("(STV 0.7 0.99))") and "Obligated" in s for s in out["statements"]), out["statements"])
        out = emitted(OTTOLINE + SIGN + [{**SAID, "content": ["@r1"]}])                  # one entry: the rule's, not the norm's too
        self.assertEqual([(d["inst"], d["strength"], d["holder"], d["denied"]) for d in out["dropped_truth"]], [("r1", 0.7, "e1", False)])
        every = [{**SIGN[0], "quantifier": "every"}] + SIGN[1:]                          # every guest should sign: the rule is at 1.0
        self.assertEqual([(d["inst"], d["strength"], d["holder"], d["slot"]) for d in emitted(every)["dropped_truth"]],
                         [("s1", 0.7, "r1", "over")])

    def test_no_example_of_the_catalog_is_written_differently(self):
        seen = 0
        for tid, t in CATALOG.items():
            for group in (t.get("examples") or {}).values():
                for ex in group if isinstance(group, list) else []:
                    if not isinstance(ex, dict) or not ex.get("instances"):
                        continue
                    try:
                        out, em = E.run_emitter({"id": "x", "instances": copy.deepcopy(ex["instances"])}, CATALOG)
                    except E.EmitError:
                        continue                                  # an example of what the emitter refuses
                    seen += 1
                    self.assertEqual(em.denial_written, set(), f"{tid}: {ex.get('text')}")
                    self.assertEqual([d for d in out["dropped_truth"] if d["strength"] < E.DENIAL_BELOW], [], f"{tid}: {ex.get('text')}")
        self.assertGreater(seen, 300)


class AProjectedClauseKeepsItsOwnTruthValue(unittest.TestCase):
    def test_a_factive_verb_states_the_rule_as_the_rule_alone_is_stated(self):
        out = emitted(OTTOLINE + NOBODY + [{**KNOWS, "content": ["@r1"]}])     # Ottoline knows that nobody has a key
        self.assertIn(f"(: e1_implication {RULE} (STV 0.0 0.9))", out["statements"])              # at the top level: the rule's own truth value
        self.assertIn(f"(: e1_theme (Theme sk_know_1 {DENIED}) (STV 1.0 0.99))", out["statements"])   # inside the knowing: the denial in the term
        self.assertEqual(sum(RULE in s for s in out["statements"]), 1)

    def test_a_plain_clause_is_stated_as_before(self):
        left = {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n2", "tense": "past"}
        out = emitted(OTTOLINE + LAMINE + [left, {**KNOWS, "content": ["@m1"]}])
        for atom in ("(Member sk_leave_1 leave)", "(Agent sk_leave_1 sk_lamine_1)", "(Past sk_leave_1)"):
            self.assertTrue(any(s.endswith(f"{atom} (STV 1.0 0.99))") for s in out["statements"]), atom)

    def test_an_unlikely_clause_keeps_the_hedges_truth_value(self):
        out = emitted(OTTOLINE + LAMINE + [WHISTLES, UNLIKELY, {**KNOWS, "content": ["@s1"]}])
        alone = emitted(LAMINE + [WHISTLES, UNLIKELY])                         # Lamine is unlikely to whistle
        for s in alone["statements"]:
            if "Name" in s:
                continue
            self.assertTrue(s.endswith("(STV 0.1 0.7))"), s)
            atom = s.split(" ", 2)[2]                                          # the term and its truth value, without the label
            self.assertTrue(any(p.endswith(atom) and p.startswith("(: e1_") for p in out["statements"]), (atom, out["statements"]))

    def test_the_presupposition_projects_out_of_a_negation(self):
        out = emitted(OTTOLINE + NOBODY + [{**KNOWS, "content": ["@r1"]}, {"t": "negation", "id": "s2", "over": ["@e1"]}])
        self.assertIn(f"(: e1_implication {RULE} (STV 0.0 0.9))", out["statements"])
        self.assertTrue(any(s.startswith("(: s2_not (Not ") and f"(Theme sk_know_1 {DENIED})" in s for s in out["statements"]), out["statements"])


class TheValidatorReportsWhatIsLeft(unittest.TestCase):
    def test_a_denied_rule_in_a_report_no_longer_fails_the_reply(self):
        res, found = findings(OTTOLINE + NOBODY + [{**SAID, "content": ["@r1"]}])
        self.assertEqual(found, [("strength-not-stated", "r1", "e1")])          # "no" is every … not; the term says "not", not "every"
        self.assertEqual([f for f in res["findings"] if f["kind"] not in V.ADVISORY_LINTS], [])
        (f,) = [f for f in res["findings"] if f["kind"] == "strength-not-stated"]
        self.assertEqual(f["detail"], "generic r1 holds at strength 0 and attitude e1 writes its term with the denial inside "
                                      "(slot content): no statement carries how strong")

    def test_few_and_never_leave_nothing_unsaid(self):
        self.assertEqual(findings(OTTOLINE + quantified("few") + [{**SAID, "content": ["@r1"]}])[1], [])       # few = the bare rule over Not
        self.assertEqual(findings(OTTOLINE + LAMINE + [WHISTLES] + NEVER + [{**SAID, "content": ["@f1"]}])[1], [])

    def test_the_rule_alone_and_under_a_modal_is_clean(self):
        self.assertEqual(findings(NOBODY)[1], [])
        self.assertEqual(findings(NOBODY + [{"t": "modal", "id": "s1", "head": "Might", "over": ["@r1"]}])[1], [])

    def test_an_unlikely_clause_and_a_class_statement_still_fail(self):
        unlikely = OTTOLINE + LAMINE + [WHISTLES, UNLIKELY, {**SAID, "content": ["@s1"]}]
        thief = [{"t": "named-entity", "id": "n1", "name": "Teodor"}, THIEF,
                 {"t": "attitude", "id": "e1", "verb": "believe", "holder": "@n1", "content": ["@c1"], "factive": False, "tense": "present"}]
        for insts, inst in ((unlikely, "s1"), (thief, "c1")):
            res, found = findings(insts)
            self.assertEqual(found, [("denial-not-stated", inst, "e1")], inst)
            self.assertEqual(res["status"], "ok")                # nothing is repaired or withheld
        self.assertNotIn("denial-not-stated", V.ADVISORY_LINTS)
        self.assertEqual(V.DENIAL_BELOW, E.DENIAL_BELOW)
        (f,) = [f for f in findings(thief)[0]["findings"] if f["kind"] == "denial-not-stated"]
        self.assertEqual(f["detail"], "class-statement c1 holds at strength 0, a denial, and attitude e1 writes only its term "
                                      "(slot content): the statement says it without the denial")

    def test_a_condition(self):
        waits = OTTOLINE + NOBODY + [{"t": "activity", "id": "v2", "verb": "wait", "actor": "@n1", "tense": "present"},
                                     {"t": "conditional", "id": "r2", "condition": ["@r1"], "over": ["@v2"]}]
        self.assertEqual(findings(waits)[1], [("strength-not-stated", "r1", "r2")])

    def test_any_other_strength_is_advisory(self):
        res, found = findings(OTTOLINE + quantified("every") + [{**SAID, "content": ["@r1"]}])
        self.assertEqual(found, [("strength-not-stated", "r1", "e1")])
        should = OTTOLINE + [{"t": "named-entity", "id": "n2", "name": "Teodor"},
                             {"t": "activity", "id": "v1", "verb": "rest", "actor": "@n2", "tense": "present"},
                             {"t": "norm", "id": "s1", "kind": "obligation", "weak": True, "word": "should", "over": ["@v1"]},
                             {**SAID, "content": ["@s1"]}]
        res, found = findings(should)
        self.assertEqual(found, [("strength-not-stated", "s1", "e1")])
        self.assertIn("strength-not-stated", V.ADVISORY_LINTS)
        self.assertEqual([f for f in res["findings"] if f["kind"] not in V.ADVISORY_LINTS], [])

    @unittest.skipUnless(HAVE_IMAGINE, "this tree has no tmpl.imagine (the improvise mode's own templates)")
    def test_a_template_of_the_reply_that_holds_the_rule(self):
        own = {"id": "exception-to", "kind": "scope", "title": "a generalization holds except for one referent",
               "slots": {"except": "thing", "over": "clauses"}, "renders": ["(Except {except} {over})"]}
        reply = {"id": "x", "unmapped": [], "issues": [], "templates": [own], "instances": NOBODY + [
            {"t": "witness", "id": "x1", "class": "foreman", "definite": True},
            {"t": "exception-to", "id": "s1", "except": "@x1", "over": ["@r1"]}]}
        res = V.inspect(reply, CATALOG, imagine=True)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertIn(f"(: s1_except (Except sk_foreman_1 {DENIED}) (STV 1.0 0.99))", res["statements"])   # except the foreman, nobody has one
        self.assertEqual([(f["kind"], f["instance"], f["holder"]) for f in res["findings"] if f["kind"].endswith("-not-stated")],
                         [("strength-not-stated", "r1", "s1")])


class SentenceBySentence(unittest.TestCase):
    def block(self, second):
        left = [{"t": "named-entity", "id": "n1", "name": "Ottoline", "span": "Ottoline"},
                {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "Ottoline left"}]
        she = [{"t": "mention", "id": "m2", "word": "she", "span": "She"},
               {"t": "coref", "id": "k1", "mention": "@m2", "antecedent": "@s1.n1", "certainty": "certain", "span": "She"}]
        back = [{"t": "named-entity", "id": "n1", "name": "Teodor", "span": "Teodor"},
                {"t": "motion", "id": "m1", "verb": "return", "mover": "@n1", "tense": "past", "span": "Teodor returned"}]
        block = [{"k": k, "text": text, "instances": B.qualify(insts, k)} for k, (text, insts) in enumerate(
            (("Ottoline left.", left), (second[0], she + second[1]), ("Teodor returned.", back)), start=1)]
        return B.block_records(block, CATALOG)

    def test_a_reported_rule_is_written_with_its_denial_in_the_sentences_record(self):
        said = [{"t": "range", "id": "q1", "class": "person", "quantifier": "no", "span": "nobody"},
                {"t": "witness", "id": "x2", "class": "key", "span": "a key"},
                {"t": "possession", "id": "p1", "verb": "have", "holder": "@q1", "possessed": "@x2", "tense": "present", "span": "nobody has a key"},
                {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@p1"], "span": "nobody has a key"},
                {"t": "attitude", "id": "e1", "verb": "say", "holder": "@m2", "content": ["@r1"], "factive": False, "tense": "past",
                 "span": "She said that nobody has a key"}]
        recs = self.block(("She said that nobody has a key.", said))
        self.assertEqual([r["status"] for r in recs], ["ok", "ok", "ok"])
        self.assertTrue(any(f"(Theme sk_say_1 {DENIED})" in s for s in recs[1]["statements"]), recs[1]["statements"])
        per = [[(f["kind"], f["instance"], f["holder"]) for f in r["findings"] if f["kind"].endswith("-not-stated")] for r in recs]
        self.assertEqual(per, [[], [("strength-not-stated", "s2.r1", "s2.e1")], []])

    def test_a_denial_in_no_statement_comes_once_with_the_sentence_that_brings_it(self):
        thinks = [{**THIEF, "span": "no locksmith is a thief"},
                  {"t": "attitude", "id": "e1", "verb": "believe", "holder": "@m2", "content": ["@c1"], "factive": False, "tense": "present",
                   "span": "She believes that no locksmith is a thief"}]
        recs = self.block(("She believes that no locksmith is a thief.", thinks))
        per = [[(f["kind"], f["instance"], f["holder"]) for f in r["findings"] if f["kind"] == "denial-not-stated"] for r in recs]
        self.assertEqual(per, [[], [("denial-not-stated", "s2.c1", "s2.e1")], []])


if __name__ == "__main__":
    unittest.main()
