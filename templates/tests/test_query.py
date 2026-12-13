"""The question form (tmpl.query, tmpl.answers, the question and wh templates): a parsed question → its query; the
engine's proofs → answers. The engine side is tests/test_query_engine.py; this file checks that the program writes
exactly the strings that file asks the engine with.

    python -m unittest tests.test_query        (from templates/)
"""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))
sys.path.insert(0, HERE)

from tmpl import answers as A, blocks as B, catalog as CAT, emit as E, lower as L, query as Q, suite as S, validate as V  # noqa: E402
from test_query_engine import CASES, DENIED_STORIES, KIN_STORIES  # noqa: E402

CATALOG = CAT.load()


def N(i, name):
    return {"t": "named-entity", "id": i, "name": name}


def context(sentences):
    return B.context_of([{"text": t, "instances": i} for t, i in sentences])


def ask_after(sentences, question):
    ctx = context(sentences)
    return Q.ask(B.qualify(question, len(ctx) + 1), CATALOG, [i for c in ctx for i in c["instances"]])


class TheEngineCases(unittest.TestCase):
    def test_the_engine_cases_are_what_the_program_writes(self):
        """The statements and queries tests/test_query_engine.py asks the chainer with are the program's own."""
        for case in CASES:
            with self.subTest(case["name"]):
                ctx = context(case["context"])
                self.assertEqual([s for r in B.block_records(ctx, CATALOG) for s in r["statements"]], case["statements"])
                asked = ask_after(case["context"], case["question"]) if case["after_context"] else Q.ask(case["question"], CATALOG)
                self.assertEqual(L.question(asked)["queries"], case["queries"])
                self.assertEqual([a["var"] for a in asked["asked"]], case["asked"])
                self.assertEqual(asked["findings"], [])

    def test_the_texts_with_a_rule_over_a_denial_are_what_the_program_writes(self):
        for sentences, statements, _query in DENIED_STORIES:
            with self.subTest(text=sentences[0][0]):
                records = B.block_records(context(sentences), CATALOG)
                self.assertEqual([s for r in records for s in r["statements"]], statements)

    def test_the_kinship_cases_are_what_the_program_writes(self):
        for sentences, statements, questions in KIN_STORIES:
            ctx = context(sentences)
            self.assertEqual([s for r in B.block_records(ctx, CATALOG) for s in r["statements"]], statements)
            for q in questions:
                with self.subTest(q["name"]):
                    self.assertEqual(L.question(ask_after(sentences, q["question"]))["queries"], q["queries"])


class Asking(unittest.TestCase):
    def test_every_question_example_asks(self):
        """Every catalog example that asks gives a query whose readings hold every asked word, with no finding."""
        n = 0
        for tid, t in CATALOG.items():
            for section in ("shown", "held_out"):
                for ex in (t.get("examples") or {}).get(section) or []:
                    insts = ex.get("instances") or []
                    if Q.question_of(insts, CATALOG) is None:
                        continue
                    asked = ask_after([(c["text"], c["instances"]) for c in ex["context"]], insts) if ex.get("context") \
                        else Q.ask(insts, CATALOG)
                    self.assertEqual(asked["findings"], [], ex["text"])
                    self.assertTrue(asked["readings"], ex["text"])
                    inner = E.embedded_asked(insts, CATALOG)[0]               # (a word inside what someone else asks is theirs)
                    want = "choice" if any(i.get("options") for i in insts) else \
                        "wh" if any(i["t"] == "wh" and i["id"] not in inner for i in insts) else "yes-no"
                    self.assertEqual(asked["form"], want, ex["text"])
                    n += 1
        self.assertGreaterEqual(n, 20)

    def test_a_question_names_the_contexts_referent_and_drops_the_mentions_description(self):
        asked = ask_after(CASES[0]["context"], CASES[0]["question"])
        pattern = L.render(asked["readings"][0]["pattern"])
        self.assertIn("sk_ferret_1", pattern)                  # the context's ferret
        self.assertNotIn("Coref", pattern)                     # the link did the identifying
        self.assertNotIn("ferret)", pattern.replace("sk_ferret_1)", ""))   # no (Member … ferret) for the question's mention
        self.assertEqual(asked["readings"][0]["resolution"], [{"mention": "s2.x1", "antecedent": "s1.x1", "certainty": 0.99}])

    def test_an_asked_word_in_a_lexicon_tested_slot_reads_both_outcomes(self):
        rel = Q.ask([N("n1", "Joost"), N("n2", "Anouk"), {"t": "wh", "id": "w1", "word": "how"},
                     {"t": "stative-relation", "id": "p1", "relation": "@w1", "subject": "@n1", "object": "@n2", "tense": "present"},
                     {"t": "question", "id": "a1"}], CATALOG)
        self.assertEqual([rd["lexicon"] for rd in rel["readings"]], [False, True])
        self.assertIn("(Theme $wh_1 $anouk_1)", L.render(rel["readings"][0]["pattern"]))
        self.assertIn("(Bearer $wh_1 $anouk_1)", L.render(rel["readings"][1]["pattern"]))
        known = Q.ask([N("n1", "Lamine"), {"t": "wh", "id": "w1", "word": "who"},
                       {"t": "stative-relation", "id": "p1", "relation": "daughter", "subject": "@w1", "object": "@n1", "tense": "present"},
                       {"t": "question", "id": "a1"}], CATALOG)
        self.assertEqual([rd["lexicon"] for rd in known["readings"]], [None])

    def test_a_mention_with_two_candidate_antecedents_gives_one_reading_each(self):
        sentences = [("Teodor met Lamine.", [N("n1", "Teodor"), N("n2", "Lamine"),
                                             {"t": "activity", "id": "e1", "verb": "meet", "actor": "@n1", "patient": "@n2", "tense": "past"}])]
        asked = ask_after(sentences, [{"t": "mention", "id": "m1", "word": "he"},
                                      {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@s1.n1", "certainty": "likely"},
                                      {"t": "coref", "id": "c2", "mention": "@m1", "antecedent": "@s1.n2", "certainty": "unsure"},
                                      {"t": "motion", "id": "e1", "verb": "leave", "mover": "@m1", "tense": "past"},
                                      {"t": "question", "id": "a1"}])
        self.assertEqual([rd["certainty"] for rd in asked["readings"]], [0.8, 0.5])
        self.assertIn("sk_teodor_1", L.render(asked["readings"][0]["pattern"]))
        self.assertIn("sk_lamine_1", L.render(asked["readings"][1]["pattern"]))

    def test_a_choice_reading_holds_its_option_and_what_the_option_names(self):
        case = next(c for c in CASES if "choice" in c["name"] or "or Yusra" in c["name"])
        one, two = [L.render(rd["pattern"]) for rd in Q.ask(case["question"], CATALOG)["readings"]]
        self.assertIn('"Teodor"', one)
        self.assertNotIn('"Yusra"', one)
        self.assertIn('"Yusra"', two)
        self.assertNotIn('"Teodor"', two)
        self.assertIn("(Member $ferret_1 ferret)", one)        # the shared ferret, in both
        self.assertIn("(Member $ferret_1 ferret)", two)
        bad = Q.ask([N("n1", "Teodor"), {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past"},
                     {"t": "question", "id": "a1", "options": ["@e1"]}], CATALOG)
        self.assertTrue(any("two or more" in f["detail"] for f in bad["findings"]))

    def test_a_statement_is_not_asked(self):
        with self.assertRaises(Q.QueryError):
            Q.ask([N("n1", "Teodor"), {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past"}], CATALOG)

    def test_an_asked_word_belongs_to_a_question_and_a_text_asks_once(self):
        with self.assertRaises(E.EmitError) as err:
            E.emit({"id": "x", "instances": [{"t": "wh", "id": "w1", "word": "who"},
                                             {"t": "motion", "id": "e1", "verb": "leave", "mover": "@w1", "tense": "past"}]}, CATALOG)
        self.assertIn("asked word", str(err.exception))
        with self.assertRaises(E.EmitError) as err:
            E.emit({"id": "x", "instances": [{"t": "question", "id": "a1"}, {"t": "question", "id": "a2"}]}, CATALOG)
        self.assertIn("question instances", str(err.exception))

    def test_why_asks_for_the_reason_of_an_event_outside_its_scope(self):
        """WHY names the event whose reason it asks for, and the program writes the reason link under the head a
        causal connective writes — a conjunct of its own, outside a negation over the event, where a text's link
        stands. WHEN names its event in another slot (a time attaches to the event); the asked word is a time for
        when alone, and neither slot takes another word."""
        def ask(word, slot, negated=False):
            return [N("n1", "Lamine"), {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past"}] + \
                   ([{"t": "negation", "id": "s1", "over": ["@e1"]}] if negated else []) + \
                   [{"t": "wh", "id": "w1", "word": word, slot: "@e1"}, {"t": "question", "id": "a1"}]

        def query(instances):
            return L.question(Q.ask(instances, CATALOG))["queries"][0]
        why, when = query(ask("why", "reason_of")), query(ask("when", "event"))
        self.assertTrue(why.endswith("(Past $leave_1) (Because $leave_1 $why)) $tv)"), why)
        self.assertNotIn("(Time ", why)
        self.assertTrue(when.endswith("(Past $leave_1) (Time $leave_1 $when)) $tv)"), when)
        self.assertIn("(Past $leave_1))) (Because $leave_1 $why)) $tv)", query(ask("why", "reason_of", negated=True)))   # after the Not
        types = {w: set(E.emit({"id": "x", "instances": ask(w, s)}, CATALOG)["declarations"])
                 for w, s in (("why", "reason_of"), ("when", "event"))}
        self.assertIn("(: sk_when_1 TimeTerm)", types["when"])
        self.assertIn("(: sk_why_1 Entity)", types["why"])
        self.assertNotIn("(: sk_why_1 TimeTerm)", types["why"])                     # a reason is no time
        for word, slot, says in (("why", "event", "event is filled only when word == when"),
                                 ("who", "reason_of", "reason_of is filled only when word == why")):
            with self.assertRaises(E.EmitError) as err:
                E.emit({"id": "x", "instances": ask(word, slot)}, CATALOG)
            self.assertIn(says, str(err.exception))

    def test_a_definition_is_carried_beside_the_query(self):
        """A superlative in a question defines its comparison class: no conjunct, a definition beside the query."""
        asked = Q.ask([N("n1", "Lamine"), {"t": "wh", "id": "w1", "word": "who"},
                       {"t": "stative-relation", "id": "p1", "relation": "child", "subject": "@w1", "object": "@n1", "tense": "present"},
                       {"t": "superlative", "id": "s1", "subject": "@w1", "scale": "young", "class": "child", "kind": "most",
                        "predicative": True, "within": ["@p1"], "tense": "present"},
                       {"t": "question", "id": "a1"}], CATALOG)
        rd = asked["readings"][0]
        self.assertTrue(rd["definitions"])
        self.assertFalse(any(isinstance(c, list) and c[:1] == ["Implication"] for c in rd["conjuncts"]))
        self.assertTrue(L.question(asked)["definitions"][0].startswith("(: "))

    def test_an_asked_amount_answers_its_unit_apart(self):
        """How much: the asked word fills the measure's magnitude and its unit (``asked_apart: unit``), two answer
        variables; a unit the question names stays a word; a count is the group's Cardinality."""
        def ask(word, measure):
            return Q.ask([{"t": "wh", "id": "w1", "word": word}, {"t": "witness", "id": "x1", "class": "sack", "definite": True},
                          {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "weight",
                           "tense": "present", **measure}, {"t": "question", "id": "a1"}], CATALOG)
        amount = ask("how much", {"magnitude": "@w1", "unit": "@w1"})
        self.assertEqual([a["var"] for a in amount["asked"]], ["$how_much", "$how_much_unit"])
        self.assertEqual(amount["asked"][1]["part"], "unit")
        self.assertIn("(Measure $sack_1 weight $how_much $how_much_unit)", L.question(amount)["queries"][0])
        named = ask("how many", {"magnitude": "@w1", "unit": "kilogram"})
        self.assertEqual([a["var"] for a in named["asked"]], ["$how_many"])
        self.assertIn("(Measure $sack_1 weight $how_many kilogram)", L.question(named)["queries"][0])
        count = Q.ask([{"t": "wh", "id": "w1", "word": "how many"}, {"t": "group", "id": "g1", "class": "sack", "count": "@w1"},
                       {"t": "copular", "id": "c1", "subject": "@g1", "predicate": "heavy", "form": "adjective", "tense": "present"},
                       {"t": "question", "id": "a1"}], CATALOG)
        self.assertIn("(Cardinality $group_1 $how_many)", L.question(count)["queries"][0])

    def test_an_asked_word_inside_what_someone_asks_is_bound_by_that_question(self):
        """A wh-question someone knows, wonders, asks or is told is the host's ``question`` clause, written as the direct
        question would be, in a statement with no question instance. Its asked word is a variable that the sealed
        question binds, at the top of that question: outside a denial inside it, with its own atoms (which N's class,
        why's reason link, when's time — once), the unit of an asked amount bound beside the amount, and of two
        questions one inside the other each owns its word. A clause with no asked word is sealed under Whether."""
        def know(holder, clause, verb="know"):
            return {"t": "attitude", "id": "a1", "verb": verb, "holder": holder, "question": clause, "factive": True, "tense": "present"}

        def stated(*instances):
            out = E.emit({"id": "x", "instances": list(instances)}, CATALOG)
            self.assertEqual(out["unstated"], [])
            self.assertFalse([d for d in out["declarations"] if "$" in d])       # a bound word is no symbol to declare
            self.assertFalse([rec["name"] for rec in out["records"] if V.free_variables(rec["term"])])   # … and is bound wherever it stands
            return " ".join(out["statements"])
        leave = {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n2", "tense": "past"}
        which = stated(N("n1", "Teodor"), {"t": "wh", "id": "w1", "word": "which", "class": "heron"},
                       {"t": "motion", "id": "e1", "verb": "fly", "mover": "@w1", "tense": "past"},
                       {"t": "negation", "id": "s1", "over": ["@e1"]}, know("@n1", ["@s1"]))
        self.assertIn("(Theme sk_know_1 (Question $which (And (Not (And (Member sk_fly_1 fly) (Agent sk_fly_1 $which) (Past sk_fly_1))) "
                      "(Member $which heron))))", which)
        self.assertNotIn("(: w1_", which)                                         # nothing of the word outside its question
        why = stated(N("n1", "Ines"), N("n2", "Teodor"), leave, {"t": "negation", "id": "s1", "over": ["@e1"]},
                     {"t": "wh", "id": "w1", "word": "why", "reason_of": "@e1"}, know("@n1", ["@s1"], "wonder"))
        self.assertIn("(Question $why (And (Not (And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_teodor_1) (Past sk_leave_1))) "
                      "(Because sk_leave_1 $why)))", why)
        when = stated(N("n1", "Ines"), N("n2", "Teodor"), leave, {"t": "wh", "id": "w1", "word": "when", "event": "@e1"}, know("@n1", ["@e1"]))
        self.assertIn("(Question $when (And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_teodor_1) (Past sk_leave_1) (Time sk_leave_1 $when)))", when)
        how = stated(N("n1", "Ines"), N("n2", "Teodor"), leave, {"t": "wh", "id": "w1", "word": "how"},
                     {"t": "manner", "id": "d1", "event": "@e1", "manner": "@w1"}, know("@n1", ["@e1"]))
        self.assertIn("(Past sk_leave_1) (Manner sk_leave_1 $how)))", how)       # a word in a lemma slot is bound all the same
        long = stated(N("n1", "Ines"), N("n2", "Teodor"), {"t": "activity", "id": "e1", "verb": "sleep", "actor": "@n2", "tense": "past"},
                      {"t": "wh", "id": "w1", "word": "how long"},
                      {"t": "measure", "id": "m1", "event": "@e1", "head": "Measure", "dimension": "duration", "magnitude": "@w1", "unit": "@w1"},
                      know("@n1", ["@e1"]))
        self.assertIn("(Question $how_long (Question $how_long_unit (And (Member sk_sleep_1 sleep) (Agent sk_sleep_1 sk_teodor_1) "
                      "(Past sk_sleep_1) (Measure sk_sleep_1 duration $how_long $how_long_unit))))", long)
        two = stated(N("n1", "Ines"), N("n2", "Teodor"), {"t": "wh", "id": "w1", "word": "who"}, {"t": "wh", "id": "w2", "word": "who"},
                     {"t": "motion", "id": "e1", "verb": "leave", "mover": "@w2", "tense": "past"},
                     {"t": "attitude", "id": "a2", "verb": "know", "holder": "@w1", "question": ["@e1"], "factive": True, "tense": "present"},
                     {"t": "communication", "id": "c1", "verb": "ask", "speaker": "@n1", "question": ["@a2"], "tense": "past"})
        nested = ("(Theme sk_ask_1 (Question $who (And (Member sk_know_1 know) (Experiencer sk_know_1 $who) (Theme sk_know_1 "
                  "(Question $who_2 (And (Member sk_leave_1 leave) (Agent sk_leave_1 $who_2) (Past sk_leave_1)))))))")
        self.assertIn(nested, two)
        self.assertIn(nested, stated(                                             # whichever of the two a reply lists first
            N("n1", "Ines"), N("n2", "Teodor"), {"t": "wh", "id": "w2", "word": "who"}, {"t": "wh", "id": "w1", "word": "who"},
            {"t": "motion", "id": "e1", "verb": "leave", "mover": "@w2", "tense": "past"},
            {"t": "attitude", "id": "a2", "verb": "know", "holder": "@w1", "question": ["@e1"], "factive": True, "tense": "present"},
            {"t": "communication", "id": "c1", "verb": "ask", "speaker": "@n1", "question": ["@a2"], "tense": "past"}))
        whether = stated(N("n1", "Ines"), N("n2", "Teodor"), leave, know("@n1", ["@e1"]))
        self.assertIn("(Theme sk_know_1 (Whether (And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_teodor_1) (Past sk_leave_1))))", whether)
        with self.assertRaises(E.EmitError) as err:                               # a claim holds no asked word: `content` is no question
            E.emit({"id": "x", "instances": [N("n1", "Ines"), {"t": "wh", "id": "w1", "word": "who"},
                                             {"t": "motion", "id": "e1", "verb": "leave", "mover": "@w1", "tense": "past"},
                                             {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "content": ["@e1"],
                                              "factive": True, "tense": "present"}]}, CATALOG)
        self.assertIn("asked word", str(err.exception))

    def test_a_question_keeps_an_embedded_asked_word_bound(self):
        """The text's own asked word is the answer. A word bound inside what someone else asks is none: it stays in
        the pattern as that question's variable, renamed apart when an answer variable has its name."""
        ladder = {"t": "witness", "id": "x1", "class": "ladder", "definite": True}
        mend = {"t": "activity", "id": "e1", "verb": "mend", "actor": "@w2", "patient": "@x1", "tense": "past"}
        inner = {"t": "wh", "id": "w2", "word": "who"}

        def know(holder):
            return {"t": "attitude", "id": "a1", "verb": "know", "holder": holder, "question": ["@e1"], "factive": True, "tense": "present"}
        both = Q.ask([{"t": "wh", "id": "w1", "word": "who"}, ladder, inner, mend, know("@w1"), {"t": "question", "id": "a2"}], CATALOG)
        self.assertEqual((both["form"], [a["var"] for a in both["asked"]], both["findings"]), ("wh", ["$who"], []))
        pattern = L.render(both["readings"][0]["pattern"])
        self.assertIn("(Experiencer $know_1 $who)", pattern)
        self.assertIn("(Theme $know_1 (Question $who_2 (And (Member $mend_1 mend) (Agent $mend_1 $who_2) (Patient $mend_1 $ladder_1) (Past $mend_1))))",
                      pattern)
        swapped = Q.ask([inner, ladder, {"t": "wh", "id": "w1", "word": "who"}, mend, know("@w1"), {"t": "question", "id": "a2"}], CATALOG)
        self.assertEqual(L.render(swapped["readings"][0]["pattern"]), pattern)   # whichever word the reply lists first
        yes_no = Q.ask([N("n1", "Corvin"), ladder, inner, mend, know("@n1"), {"t": "question", "id": "a2"}], CATALOG)
        self.assertEqual((yes_no["form"], yes_no["asked"], yes_no["findings"]), ("yes-no", [], []))
        self.assertIn("(Theme $know_1 (Question $who (And (Member $mend_1 mend) (Agent $mend_1 $who)", L.render(yes_no["readings"][0]["pattern"]))


class QuestionsInABlock(unittest.TestCase):
    def test_a_question_sentence_asks_and_joins_nothing(self):
        s1 = [N("n1", "Teodor"), {"t": "witness", "id": "x1", "class": "ferret"},
              {"t": "activity", "id": "v1", "verb": "feed", "actor": "@n1", "patient": "@x1", "tense": "past"}]
        s2 = [{"t": "wh", "id": "w1", "word": "who"}, {"t": "witness", "id": "x1", "class": "ferret", "definite": True},
              {"t": "coref", "id": "c1", "mention": "@x1", "antecedent": "@s1.x1", "certainty": "certain"},
              {"t": "activity", "id": "e1", "verb": "feed", "actor": "@w1", "patient": "@x1", "tense": "past"},
              {"t": "question", "id": "a1"}]
        s3 = [{"t": "witness", "id": "x1", "class": "ferret", "definite": True},
              {"t": "coref", "id": "c1", "mention": "@x1", "antecedent": "@s1.x1", "certainty": "certain"},
              {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@x1", "tense": "past"}]
        recs = B.block_records(context([("Teodor fed a ferret.", s1), ("Who fed the ferret?", s2), ("The ferret slept.", s3)]), CATALOG)
        self.assertEqual([r["status"] for r in recs], ["ok", "ok", "ok"])
        self.assertEqual(recs[1].get("kind"), "question")
        self.assertEqual((recs[1]["statements"], recs[1]["declarations"]), ([], []))
        self.assertEqual(recs[1]["question"]["queries"], CASES[0]["queries"])
        self.assertIn("(Member sk_ferret_2 ferret)", " ".join(recs[2]["statements"]))   # the question's ferret took no number
        self.assertFalse(any(s.startswith("(: s2_") for s in recs[2]["statements"]))


class Validation(unittest.TestCase):
    def test_a_question_is_flagged_and_not_typed_as_facts(self):
        res = V.validate({"instances": CASES[2]["question"]}, CATALOG)
        self.assertTrue(res["question"])
        self.assertTrue(res["typecheck"].startswith("skipped (a question"))
        self.assertEqual(res["status"], "ok")

    def test_a_reference_in_a_lemma_slot_outside_a_question_is_a_lint(self):
        """The emitter still renders it, as it always has; the validator reports it."""
        reply = {"instances": [{"t": "witness", "id": "x1", "class": "way", "definite": True},
                               {"t": "activity", "id": "e1", "verb": "handle", "patient": "situation", "tense": "past"},
                               {"t": "manner", "id": "a1", "event": "@e1", "manner": "@x1"}]}
        res = V.inspect(reply, CATALOG)
        self.assertEqual(res["status"], "ok")
        self.assertIn("lemma-reference", [f["kind"] for f in res["findings"]])
        self.assertIn("(Manner sk_handle_1 sk_way_1)", " ".join(res["statements"]))

    def test_a_sealed_question_binds_its_asked_word(self):
        """``(Question $w P)`` binds ``$w`` inside P and nothing else: no free variable for the lint. The asked word of
        an embedded question in a lemma slot (knows how …: the manner) is no lemma-reference, and it is stated — as
        the variable."""
        self.assertEqual(V.free_variables(["Theme", "sk_know_1", ["Question", "$who", ["Agent", "sk_leave_1", "$who"]]]), set())
        self.assertEqual(V.free_variables(["Question", "$who", ["Agent", "$e", "$who"]]), {"$e"})
        self.assertEqual(V.free_variables(["And", ["Question", "$who", ["Agent", "sk_leave_1", "$who"]], ["Agent", "sk_sing_1", "$who"]]), {"$who"})
        reply = {"instances": [N("n1", "Teodor"), {"t": "witness", "id": "x1", "class": "ferret", "definite": True},
                               {"t": "wh", "id": "w1", "word": "how"},
                               {"t": "motion", "id": "e1", "verb": "escape", "mover": "@x1", "tense": "past"},
                               {"t": "manner", "id": "d1", "event": "@e1", "manner": "@w1"},
                               {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "question": ["@e1"], "factive": True,
                                "tense": "present"}]}
        res = V.inspect(reply, CATALOG)
        self.assertEqual((res["status"], [f["kind"] for f in res["findings"]], res["question"]), ("ok", [], False))
        self.assertIn("(Manner sk_escape_1 $how)", " ".join(res["statements"]))


class Scoring(unittest.TestCase):
    def test_queries_compare_modulo_their_variable_names(self):
        case = {"instances": CASES[5]["question"]}
        a = S.query_units(Q.ask(CASES[5]["question"], CATALOG))
        swapped = [CASES[5]["question"][1], CASES[5]["question"][0]] + CASES[5]["question"][2:]   # Yusra numbered first
        b = S.query_units(Q.ask(swapped, CATALOG))
        self.assertTrue(S.same(a, b))
        no_options = [dict(i) for i in CASES[5]["question"]]
        no_options[-1] = {"t": "question", "id": "a1"}
        self.assertFalse(S.same(a, S.query_units(Q.ask(no_options, CATALOG))))
        self.assertTrue(S.is_question_case(case, CATALOG))


class Answers(unittest.TestCase):
    STATEMENTS = ['(: n1 (Name sk_valerie_1 "Valerie") (STV 1.0 0.99))', '(: n2 (Name sk_valerie_2 "Valerie") (STV 1.0 0.99))',
                  "(: c1 (Coref sk_valerie_2 sk_valerie_1) (STV 0.99 0.9))", "(: c2 (Coref sk_her_1 sk_valerie_1) (STV 0.99 0.9))",
                  "(: p1 (Member sk_daughter_1 daughter) (STV 1.0 0.99))"]
    PATTERN = "(And (Member $s daughter) (Bearer $s $who) (Theme $s sk_stanley_1))"

    def line(self, who, s, c):
        return (f"(: (conjunction p1 b1) (And (Member sk_daughter_1 daughter) (Bearer sk_daughter_1 {who}) "
                f"(Theme sk_daughter_1 sk_stanley_1)) (STV {s} {c}))")

    def test_a_question_s_unstated_standard_is_a_variable_and_its_link_a_resolution(self):
        """"Is the bracket sturdier?": any standard answers — a variable, never the constant of the question's own
        emission, which would match a stored unknown by its number alone. With the standard the reader understands,
        the antecedent takes its place: no link in the pattern, the reading at the link's certainty."""
        bracket = {"t": "witness", "id": "x1", "class": "bracket", "definite": True}
        sturdier = {"t": "comparative", "id": "c1", "subject": "@x1", "scale": "sturdy", "relation": "more", "tense": "present"}
        out = Q.ask([bracket, sturdier, {"t": "question", "id": "a1"}], CATALOG)
        self.assertEqual([r["conjuncts"] for r in out["readings"]],
                         [[["Member", "$bracket_1", "bracket"], ["More", "sturdy", "$bracket_1", "$standard_1"]]])
        self.assertEqual([(r["resolution"], r["certainty"]) for r in out["readings"]], [([], 1.0)])
        which = Q.ask([{"t": "wh", "id": "w1", "word": "which", "class": "bracket"}, dict(sturdier, subject="@w1"),
                       {"t": "question", "id": "a1"}], CATALOG)
        self.assertEqual([r["conjuncts"] for r in which["readings"]],
                         [[["Member", "$which", "bracket"], ["More", "sturdy", "$which", "$standard_1"]]])
        shed = {"t": "witness", "id": "x2", "class": "shed", "definite": True}
        linked = Q.ask([bracket, shed, dict(sturdier, standard_understood="@x2", standard_certainty="likely"), {"t": "question", "id": "a1"}], CATALOG)
        self.assertEqual([r["conjuncts"] for r in linked["readings"]],
                         [[["Member", "$bracket_1", "bracket"], ["Member", "$shed_1", "shed"], ["More", "sturdy", "$bracket_1", "$shed_1"]]])
        self.assertEqual([(r["resolution"], r["certainty"]) for r in linked["readings"]],
                         [([{"mention": "c1", "slot": "standard", "antecedent": "x2", "certainty": 0.8}], 0.8)])
        # after a text: the stored comparison's unknown is the text's constant, the question's own a variable beside it
        earlier = B.qualify([bracket, sturdier], 1)
        own = B.qualify([dict(bracket), dict(sturdier), {"t": "question", "id": "a1"}], 2)
        after = Q.ask(own, CATALOG, earlier=earlier)
        self.assertEqual([r["conjuncts"] for r in after["readings"]],
                         [[["Member", "$bracket_2", "bracket"], ["More", "sturdy", "$bracket_2", "$standard_2"]]])

    def test_a_question_is_asked_with_the_understood_unit_in_place(self):
        """"The cistern holds 900 gallons. Does the keg hold 30?": the question's figure has no unit and the reader
        understands gallons — the pattern asks for the figure in gallons, the link is its resolution and no conjunct,
        and the reading carries the link's certainty."""
        cistern = B.qualify([{"t": "witness", "id": "x1", "class": "cistern", "definite": True},
                             {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "capacity", "magnitude": 900,
                              "unit": "gallon", "tense": "present"}], 1)

        def keg(**unit):
            return B.qualify([{"t": "witness", "id": "x1", "class": "keg", "definite": True},
                              dict({"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "capacity",
                                    "magnitude": 30, "tense": "present"}, **unit), {"t": "question", "id": "a1"}], 2)

        asked = [["Member", "$keg_1", "keg"], ["Measure", "$keg_1", "capacity", 30, "gallon"]]
        out = Q.ask(keg(unit="unspecified", unit_understood="gallon", unit_certainty="likely"), CATALOG, earlier=cistern)
        self.assertEqual([r["conjuncts"] for r in out["readings"]], [asked])
        self.assertEqual([(r["resolution"], r["certainty"]) for r in out["readings"]],
                         [([{"mention": "s2.m1", "slot": "unit", "understood": "gallon", "certainty": 0.8}], 0.8)])
        stated = Q.ask(keg(unit="gallon"), CATALOG, earlier=cistern)                     # the pattern of the unit stated
        self.assertEqual([(r["conjuncts"], r["resolution"], r["certainty"]) for r in stated["readings"]], [(asked, [], 1.0)])
        bare = Q.ask(keg(unit="unspecified"), CATALOG, earlier=cistern)                  # nothing understood: asked as written
        self.assertEqual([r["conjuncts"] for r in bare["readings"]],
                         [[["Member", "$keg_1", "keg"], ["Measure", "$keg_1", "capacity", 30, "unspecified"]]])
        with self.assertRaises(E.EmitError):                                             # the instances are checked as written
            Q.ask(keg(unit="gallon", unit_understood="gallon", unit_certainty="likely"), CATALOG, earlier=cistern)

    def test_coreferent_bindings_are_one_answer_and_every_proof_is_kept(self):
        got = A.answers([self.line("sk_valerie_1", 0.99, 0.9), self.line("sk_valerie_2", 0.98, 0.9), self.line("sk_her_1", 0.98, 0.9)],
                        self.PATTERN, ["$who"], self.STATEMENTS)
        self.assertEqual(got["proofs"], 3)
        self.assertEqual(len(got["answers"]), 1)
        self.assertEqual(got["answers"][0]["proofs"], 3)
        self.assertEqual(got["answers"][0]["bindings"]["$who"]["names"], ["Valerie"])
        self.assertEqual(got["best"], (0.99, 0.9))

    def test_a_word_is_answered_as_a_word(self):
        got = A.answers(["(: s1 (Member sk_daughter_1 daughter) (STV 1.0 0.99))"], "(Member sk_daughter_1 $rel)", ["$rel"], self.STATEMENTS)
        self.assertEqual(got["answers"][0]["bindings"]["$rel"], {"value": "daughter", "word": True})

    def test_a_line_that_does_not_fit_the_pattern_is_counted_unread(self):
        got = A.answers(["(: x (Member a b) (STV 1.0 0.9))", "garbage"], self.PATTERN, ["$who"], self.STATEMENTS)
        self.assertEqual((got["proofs"], got["unread"], got["answers"]), (2, 2, []))

    def test_the_query_syntax(self):
        self.assertEqual(L.query(["Member", "$x", "cat"]), "(: $prf (Member $x cat) $tv)")
        self.assertEqual(A.statements_of('; a comment\n(: a (Name x "a (b") (STV 1.0 0.99))\n(: b (Member x c) (STV 1.0 0.99))'),
                         ['(: a (Name x "a (b") (STV 1.0 0.99))', "(: b (Member x c) (STV 1.0 0.99))"])


class WhatTheClosureStageLoads(unittest.TestCase):
    def test_a_derived_compound_is_no_fact_of_its_own(self):
        """For a stored denial the forward chainer returns the clause's parts singly and every ordered sub-list of
        them as an And and as an Or. None of the compounds is loaded into the engine that answers (sixty Or
        statements over four atoms kept a question from returning), whatever the stage concludes; with no stage
        named a single atom is, at its truth value; an atom the text states stays as stored."""
        ctx, proof = "(kb1 MAIN Nil)", "(node (conjunction (fact-source (ev-set 2) s1_not)))"
        lines = [f"((And (Past sk_laugh_1) (laugh sk_laugh_1)) {ctx} {proof} (STV 0.14 0.0016))",
                 f"((Or (laugh sk_laugh_1) (Agent sk_laugh_1 sk_yusra_1) (Past sk_laugh_1)) {ctx} {proof} (STV 0.86 0.002))",
                 f"((Or (Past sk_laugh_1) (laugh sk_laugh_1)) {ctx} {proof} (STV 0.71 0.0019))",
                 f"((Agent sk_laugh_1 sk_yusra_1) {ctx} {proof} (STV 0.43 0.0014))",
                 f"((KinWord brother sk_brother_1 sk_ottoline_1) {ctx} (proof-ref 123) (STV 1.0 0.95))",
                 f'((Name sk_yusra_1 "Yusra") {ctx} n1_name (STV 1.0 0.99))']
        self.assertEqual(A.derived_statements(lines, {'(Name sk_yusra_1 "Yusra")'}),
                         ["(: derived_1 (Agent sk_laugh_1 sk_yusra_1) (STV 0.43 0.0014))",
                          "(: derived_2 (KinWord brother sk_brother_1 sk_ottoline_1) (STV 1.0 0.95))"])
        self.assertEqual(A.derived_statements(lines, {'(Name sk_yusra_1 "Yusra")'}, {"KinWord", "And", "Or"}),
                         ["(: derived_1 (KinWord brother sk_brother_1 sk_ottoline_1) (STV 1.0 0.95))"])

    def test_only_what_the_stages_rules_conclude_is_handed_on(self):
        """The forward run also returns what a rule of the text concludes — at full confidence, or for a denied
        conclusion each of its parts at almost none — and each part of a stated denial: no conclusion of the closure
        stage, so none is loaded. A class the stage concludes (a gender) is — the engine prints ``(Member x c)`` as
        ``(c x)`` — unless the text states it."""
        ctx = "(kb1 MAIN Nil)"
        lines = [f"((Past sk_sing_2) {ctx} (proof-ref 3) (STV 0.428572459271872 0.0014089416463714823))",
                 f"((sing sk_sing_2) {ctx} (proof-ref 1) (STV 0.428572459271872 0.0014089416463714823))",
                 f"((Agent sk_sing_2 sk_yusra_1) {ctx} (proof-ref 2) (STV 0.428572459271872 0.0014089416463714823))",
                 f"((leave (sk_leave sk_sing_2)) {ctx} (proof-ref 145) (STV 0.33340135606961246 0.0021208622682628384))",
                 f"((Agent (sk_leave sk_sing_3) sk_lamine_1) {ctx} (proof-ref 150) (STV 0.9998171073417094 0.9603855231738196))",
                 f"((Kin 0 child sk_ines_1 sk_corvin_1) {ctx} (proof-ref 9) (STV 1.0 0.94))",
                 f"((female sk_ines_1) {ctx} (proof-ref 12) (STV 1.0 0.93))",
                 f"((male sk_corvin_1) {ctx} (factored-revision (proof-ref 4) (proof-ref 5)) (STV 1.0 0.99))"]
        stored = {"(Member sk_corvin_1 male)"}
        self.assertEqual(A.derived_statements(lines, stored, {"Kin", "KinWord", "female", "male"}),
                         ["(: derived_1 (Kin 0 child sk_ines_1 sk_corvin_1) (STV 1.0 0.94))",
                          "(: derived_2 (female sk_ines_1) (STV 1.0 0.93))"])
        self.assertEqual(len(A.derived_statements(lines, stored)), 7)            # no stage named: every atom not stored
        self.assertEqual(A.derived_statements(lines, stored, set()), [])         # a stage that concludes nothing

    def test_what_a_stage_can_conclude(self):
        """The heads of a stage's conclusions, a class atom by its class: the class the rule names, or each class the
        stage's own facts give the rule's variable; a class that only the text decides leaves every atom possible."""
        ct = "(CTV (STV 1.0 0.99) (STV 0.0 0.001))"
        facts = ["(: f1 (KinGender daughter female) (STV 1.0 0.99))", "(: f2 (KinGender son male) (STV 1.0 0.99))",
                 "(: f3 (KinGeneral daughter child) (STV 1.0 0.99))"]
        rules = [f"(: kin_gender (Implication (And (KinGender $w $g) (KinWord $w $x $y)) (Member $x $g)) {ct})",
                 f"(: kin_stated (Implication (And (KinGeneral $w $n) (KinWord $w $x $y)) (Kin 0 $n $x $y)) {ct})"]
        self.assertEqual(A.concluded_atoms(rules, facts), {"female", "male", "Kin"})
        self.assertEqual(A.concluded_atoms(rules[:1], facts[:1]), {"female"})
        named = [f"(: r (Implication (P $x $y) (And (Member $x q) (Not (Past (R $x))))) {ct})"]
        self.assertEqual(A.concluded_atoms(named), {"q", "R"})                   # a class the rule names; a denial, a tense looked through
        of_the_text = [f"(: r (Implication (And (Member $s $w) (P $s $x)) (Member $x $w)) {ct})"]
        self.assertIsNone(A.concluded_atoms(of_the_text, facts))                 # the class is the text's: any atom may be one
        two_way = ["(: r (BiImplication (P $x $y) (And (Q $y $x) (Member $y s))) (CTV (STV 1.0 0.99) (STV 0.0 1.0)))"]
        self.assertEqual(A.concluded_atoms(two_way), {"P", "Q", "s"})            # a two-way rule: both sides
        self.assertEqual(A.concluded_atoms([]), set())


if __name__ == "__main__":
    unittest.main()
