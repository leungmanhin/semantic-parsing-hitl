"""Going on without what cannot be written (tmpl/partial.py: the improvise mode's emission), with no network.

* the emitter names the piece of every problem (instance, slot, entry), and words its problems as before;
* three replies the parser really gave in the improvise mode and the emitter refused: what is stated instead of
  nothing, and what is never stated (a condition alone, a rule's variable outside its rule);
* the policy, rule by rule: the smallest piece where the claim still follows, the whole claim where it does not —
  under a negation, in the class a rule ranges over, under a no, with a noun the instance itself denies, with a
  comparison class, for an attachment that says how far the claim holds, for a participant, for a condition;
  nothing that is kept is written in another scope;
* what is refused as before: a question, a duplicate id, an unknown template — and every reply in the default mode;
* the validator, the parse command's validation and the sentence-by-sentence records carry what was left out; only a
  sentence's own instances ever go;
* THE PROPERTY, over every example of the catalog: with any one instance (or any entry of a noun's word list) taken
  as the piece that cannot be written, every statement of the rest is a statement of the whole example with, at most,
  conjuncts left out where the claim still follows from less — and a reply the emitter accepts is not touched;
* the policy's tables cover the catalog: a new list-of-references slot, a new attachment or link template fails here
  until it is classified.

Run from ``templates/``: ``python tests/test_partial.py``
"""
from __future__ import annotations

import importlib.util
import inspect
import itertools
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(TEMPLATES, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import blocks as B, catalog as CAT, emit as E, partial as P, validate as V  # noqa: E402

_spec = importlib.util.spec_from_file_location("semantic_parse", os.path.join(ROOT, "semantic-parse.py"))
SP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SP)

CATALOG = CAT.load()


def named(iid, name):
    return {"t": "named-entity", "id": iid, "name": name, "span": name}


def go(insts, own=None):
    return P.emit({"id": "item", "instances": insts}, CATALOG, own)


def refusal(insts):
    with_emitter = None
    try:
        E.emit({"id": "item", "instances": insts}, CATALOG)
    except E.EmitError as exc:
        with_emitter = exc
    return with_emitter


# Three replies of gemini-4-hydrogen in the improvise mode that the emitter refused (2026-11-30), as received but for
# the parser's notes: "Unless the ferry is late, Ingrid catches the noon train."
FERRY = [
    {"t": "witness", "id": "x1", "class": "ferry", "definite": True, "span": "the ferry"},
    {"t": "named-entity", "id": "n1", "name": "Ingrid", "span": "Ingrid"},
    {"t": "time", "id": "t1", "hour": 12, "span": "noon"},
    {"t": "witness", "id": "x2", "class": "train", "definite": True, "mods": ["@t1"], "span": "the noon train"},
    {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "late", "form": "adjective", "tense": "present", "span": "is late"},
    {"t": "activity", "id": "e1", "verb": "catch", "actor": "@n1", "patient": "@x2", "tense": "present", "span": "catches"},
    {"t": "negation", "id": "s1", "over": ["@c1"], "span": "Unless the ferry is late"},
    {"t": "conditional", "id": "r1", "condition": ["@s1"], "over": ["@e1"], "word": "unless",
     "span": "Unless the ferry is late, Ingrid catches the noon train"},
]
# "On Mondays she sells yesterday's bread at half price." (the second sentence of a text; its link into the first left aside)
BREAD = [
    {"t": "mention", "id": "m1", "word": "she", "span": "she"},
    {"t": "time", "id": "t1", "deictic": "yesterday", "anchor": "@now", "span": "yesterday's"},
    {"t": "witness", "id": "x1", "class": "bread", "mods": ["@t1"], "span": "yesterday's bread"},
    {"t": "range", "id": "q1", "class": "monday", "span": "Mondays"},
    {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@m1", "object": "@x1", "tense": "present", "span": "sells"},
    {"t": "oblique", "id": "a1", "event": "@e1", "head": "At", "object": "price", "object_props": ["half"], "span": "at half price"},
    {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@e1"], "every": 1, "word": "on Mondays", "span": "On Mondays"},
]
# "Hampden Park was a sea of eager faces."
SEA = [
    {"t": "named-entity", "id": "n1", "name": "Hampden Park", "span": "Hampden Park"},
    {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "sea", "form": "noun", "tense": "past", "span": "was a sea"},
    {"t": "postmodifier", "id": "a1", "noun": "@c1", "head": "Of", "object": "face", "object_props": ["eager"], "span": "of eager faces"},
]


def noon(noun, **more):
    """A thing with a time instance as its modifier: the emitter cannot write the time (no year, no name)."""
    return [{"t": "time", "id": "t1", "hour": 12, "span": "noon"},
            {"t": "witness", "id": "x1", "class": noun, "mods": ["@t1"], "span": f"noon {noun}", **more}]


class TheEmitterNamesThePiece(unittest.TestCase):
    def test_a_check_names_the_instance_the_slot_and_the_entry(self):
        exc = refusal([named("n1", "Teodor"),
                       {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n9", "tense": "past", "speed": "fast"},
                       {"t": "negation", "id": "s1"}])
        self.assertEqual(exc.args[0], ["instance 1 (motion): mover references unknown instance @n9",
                                       "instance 1 (motion): unknown slot speed",
                                       "instance 2 (negation): missing required slot over"])
        self.assertEqual([{k: v for k, v in p.items() if k != "detail"} for p in exc.pieces],
                         [{"index": 1, "id": "e1", "slot": "mover", "entry": "@n9"},
                          {"index": 1, "id": "e1", "slot": "speed"},
                          {"index": 2, "id": "s1", "slot": "over"}])
        self.assertEqual([p["detail"] for p in exc.pieces], exc.args[0])

    def test_a_refusal_while_rendering_names_them_too(self):
        exc = refusal(FERRY)
        self.assertEqual(exc.args[0], ["witness x2: a modifier names @t1, a time with no century, decade, year and no name"])
        self.assertEqual(exc.pieces, [{"id": "x2", "entry": "@t1", "detail": exc.args[0][0]}])
        exc = refusal(SEA)
        self.assertEqual({k: v for k, v in exc.pieces[0].items() if k != "detail"}, {"id": "a1", "slot": "noun", "entry": "@c1"})

    def test_a_cycle_is_a_problem_of_no_single_piece(self):
        exc = refusal([{"t": "negation", "id": "s1", "over": ["@s2"]}, {"t": "negation", "id": "s2", "over": ["@s1"]}])
        self.assertTrue(any(p.startswith("scope cycle") for p in exc.args[0]))
        self.assertEqual([sorted(p) for p in exc.pieces if p["detail"].startswith("scope cycle")], [["detail"]])


class ThreeRepliesTheEmitterRefused(unittest.TestCase):
    def test_a_time_word_on_a_definite_noun_goes_by_itself_and_the_conditional_stays_whole(self):
        out, left, kept = go(FERRY)
        self.assertEqual(out["statements"], [
            '(: x1_member (Member sk_ferry_1 ferry) (STV 1.0 0.99))',
            '(: n1_name (Name sk_ingrid_1 "Ingrid") (STV 1.0 0.99))',
            '(: x2_member (Member sk_train_1 train) (STV 1.0 0.99))',
            '(: r1_implication (Implication (Not (Member sk_ferry_1 late)) (And (Member sk_catch_1 catch) '
            '(Agent sk_catch_1 sk_ingrid_1) (Patient sk_catch_1 sk_train_1))) (STV 1.0 0.9))'])
        self.assertEqual([(x["kind"], x["of"], x["slot"], x["entry"], x["ids"], x["span"]) for x in left],
                         [("entry", "x2", "mods", "@t1", ["t1"], "noon")])
        self.assertEqual([i["id"] for i in kept], ["x1", "n1", "x2", "c1", "e1", "s1", "r1"])
        self.assertNotIn("mods", next(i for i in kept if i["id"] == "x2"))
        # never: the condition asserted by itself, a loose time
        self.assertFalse([s for s in out["statements"] if " (Not (Member sk_ferry_1 late)) (STV" in s or "Hour" in s])

    def test_a_time_word_on_a_noun_in_the_body_of_a_rule_goes_by_itself(self):
        out, left, kept = go(BREAD)
        self.assertEqual([(x["kind"], x["of"], x["entry"], x["ids"], x["span"]) for x in left],
                         [("entry", "x1", "@t1", ["t1"], "yesterday's")])
        rule = [s for s in out["statements"] if "$x" in s]
        self.assertEqual(rule, [
            '(: f1_implication (Implication (Member $x monday) (And (Member (sk_sell $x) sell) (Agent (sk_sell $x) sk_she_1) '
            '(Theme (sk_sell $x) (sk_bread $x)) (At (sk_sell $x) price) (At (sk_sell $x) (Narrow price (Member half))) '
            '(Member (sk_bread $x) bread) (Time (sk_sell $x) $x))) (STV 1.0 0.9))'])     # the variable only inside its rule
        self.assertEqual([s for s in out["statements"] if "$x" not in s], ['(: m1_member (Member sk_she_1 female) (STV 1.0 0.99))'])

    def test_a_phrase_hung_on_a_predication_with_no_symbol_goes_by_itself(self):
        out, left, kept = go(SEA)
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_hampden_park_1 "Hampden Park") (STV 1.0 0.99))',
                                             '(: c1_past (Past (Member sk_hampden_park_1 sea)) (STV 1.0 0.99))'])
        self.assertEqual([(x["kind"], x["ids"], x["span"]) for x in left], [("instance", ["a1"], "of eager faces")])
        self.assertEqual(P.describe(left[0]), "left out postmodifier a1 «of eager faces»: " + refusal(SEA).args[0][0])

    def test_the_input_is_not_changed(self):
        before = [dict(i) for i in FERRY]
        go(FERRY)
        self.assertEqual(FERRY, before)


class TheSmallestPieceOrTheWholeClaim(unittest.TestCase):
    def test_under_a_negation_an_indefinite_noun_takes_the_whole_claim(self):
        # "Lamine did not buy a noon ticket." never becomes: he did not buy a ticket
        insts = [named("n1", "Lamine"), *noon("ticket"),
                 {"t": "activity", "id": "e1", "verb": "buy", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "buy"},
                 {"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not buy a noon ticket"}]
        out, left, kept = go(insts)
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))'])
        self.assertEqual([(x["kind"], x["ids"], x["span"]) for x in left],
                         [("claim", ["t1", "x1", "e1", "s1"], "did not buy a noon ticket")])

    def test_under_a_negation_a_word_inside_the_phrase_of_a_particular_thing_goes_by_itself(self):
        # "Lamine did not take the noon coach.": the coach is the same coach without the word
        insts = [named("n1", "Lamine"), *noon("coach", definite=True),
                 {"t": "activity", "id": "e1", "verb": "take", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "take"},
                 {"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not take the noon coach"}]
        out, left, kept = go(insts)
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("entry", ["t1"])])
        self.assertEqual(out["statements"][1:], [
            '(: x1_member (Member sk_coach_1 coach) (STV 1.0 0.99))',
            '(: s1_not (Not (And (Member sk_take_1 take) (Agent sk_take_1 sk_lamine_1) (Patient sk_take_1 sk_coach_1) '
            '(Past sk_take_1))) (STV 1.0 0.99))'])

    def test_under_an_only_on_a_count_a_word_of_the_counted_noun_takes_the_whole_claim(self):
        # "Only three noon coaches left." never becomes: only three coaches left (a fourth coach may have, at another hour)
        insts = [{"t": "time", "id": "t1", "hour": 12, "span": "noon"},
                 {"t": "group", "id": "g1", "class": "coach", "count": 3, "mods": ["@t1"], "span": "three noon coaches"},
                 {"t": "motion", "id": "m1", "verb": "leave", "mover": "@g1", "tense": "past", "span": "left"}]
        out, left, kept = go(insts)                                                  # with no particle the word goes by itself
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("entry", ["t1"])])
        self.assertIn('(: g1_cardinality (Cardinality sk_group_1 3) (STV 1.0 0.99))', out["statements"])
        only = insts + [{"t": "focus", "id": "f1", "head": "OnlyCount", "filler": "@g1", "event": "@m1", "surface": "only", "span": "Only"}]
        out, left, kept = go(only)
        self.assertEqual(out["statements"], [])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["t1", "g1", "m1", "f1"])])

    def test_in_the_class_a_rule_ranges_over_it_takes_the_rule_and_two_pieces_are_two_reports(self):
        # "Every noon coach stops at Leith." never becomes: every coach stops; the place lacks a slot the template needs
        insts = [named("n1", "Leith"), {"t": "time", "id": "t1", "hour": 12, "span": "noon"},
                 {"t": "range", "id": "q1", "class": "coach", "quantifier": "every", "mods": ["@t1"], "span": "Every noon coach"},
                 {"t": "motion", "id": "e1", "verb": "stop", "mover": "@q1", "tense": "present", "span": "stops"},
                 {"t": "location", "id": "a1", "event": "@e1", "head": "Location", "place": "@n1", "span": "at Leith"},
                 {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"], "span": "Every noon coach stops at Leith"}]
        out, left, kept = go(insts)
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_leith_1 "Leith") (STV 1.0 0.99))'])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("instance", ["a1"]), ("claim", ["t1", "q1", "e1", "r1"])])

    def rule(self, quantifier):
        return [{"t": "range", "id": "q1", "class": "clerk", "quantifier": quantifier, "span": f"{quantifier} clerk"},
                {"t": "time", "id": "t1", "deictic": "yesterday", "anchor": "@now", "span": "yesterday's"},
                {"t": "witness", "id": "x1", "class": "roll", "mods": ["@t1"], "span": "yesterday's rolls"},
                {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@q1", "object": "@x1", "tense": "present", "span": "sells"},
                {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"], "span": f"{quantifier} clerk sells yesterday's rolls"}]

    def test_in_the_body_of_an_every_rule_the_word_goes_by_itself(self):
        out, left, kept = go(self.rule("every"))
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("entry", ["t1"])])
        self.assertEqual(out["statements"], [
            '(: r1_implication (Implication (Member $x clerk) (And (Member (sk_sell $x) sell) (Agent (sk_sell $x) $x) '
            '(Theme (sk_sell $x) (sk_roll $x)) (Member (sk_roll $x) roll))) (STV 1.0 0.9))'])

    def test_in_the_body_of_a_no_rule_it_takes_the_rule(self):
        # "No clerk sells yesterday's rolls." never becomes: no clerk sells rolls
        out, left, kept = go(self.rule("no"))
        self.assertEqual((out["statements"], kept), ([], []))
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["q1", "t1", "x1", "e1", "r1"])])

    def test_a_noun_the_instance_itself_denies_takes_the_whole_claim(self):
        # a former noon porter: was one, is none now — never "is no porter now"
        insts = [named("n1", "Lamine"), *noon("porter", definite=True, former=True),
                 {"t": "activity", "id": "e1", "verb": "greet", "actor": "@x1", "patient": "@n1", "tense": "past", "span": "greeted"}]
        out, left, kept = go(insts)
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["t1", "x1", "e1"])])
        self.assertEqual([i["id"] for i in kept], ["n1"])

    def test_words_that_are_a_comparison_class_take_the_whole_claim(self):
        # Lamine's first noon race is not his first race
        insts = [named("n1", "Lamine"), *noon("race", possessor="@n1"),
                 {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "race", "class": "race", "kind": "ordinal", "rank": 1,
                  "span": "first"}]
        out, left, kept = go(insts)
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["t1", "x1", "s1"])])

    def left_and_gone(self, *more, time=True):
        insts = [named("n1", "Teodor"),
                 {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "left"},
                 {"t": "time", "id": "t1", "event": "@e1", "deictic": "the_other_day", "span": "the other day"}, *more]
        return go(insts)

    def test_an_attachment_that_only_adds_goes_by_itself_at_the_top_level(self):
        out, left, kept = self.left_and_gone()                  # "Teodor left the other day.": no such deictic value
        self.assertEqual([(x["kind"], x["ids"], x["span"]) for x in left], [("instance", ["t1"], "the other day")])
        self.assertEqual(out["statements"][1:], ['(: e1_member (Member sk_leave_1 leave) (STV 1.0 0.99))',
                                                 '(: e1_agent (Agent sk_leave_1 sk_teodor_1) (STV 1.0 0.99))',
                                                 '(: e1_past (Past sk_leave_1) (STV 1.0 0.99))'])

    def test_under_a_negation_it_takes_the_whole_claim(self):
        # "Teodor did not leave the other day." never becomes: he did not leave
        out, left, kept = self.left_and_gone({"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not leave the other day"})
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "t1", "s1"])])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_teodor_1 "Teodor") (STV 1.0 0.99))'])

    def test_a_particle_over_a_denial_goes_with_the_denial_and_by_itself_when_it_is_the_piece(self):
        # "Lamine has not bought a noon ticket yet." never becomes: he has not bought a ticket yet — and nothing of "yet"
        # stays without its denial; an unusable particle goes by itself, the denial stays
        yet = {"t": "particle", "id": "p1", "over": ["@s1"], "head": "Still", "span": "yet"}
        buy = {"t": "activity", "id": "e1", "verb": "buy", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "buy"}
        no = {"t": "negation", "id": "s1", "over": ["@e1"], "span": "has not bought"}
        out, left, kept = go([named("n1", "Lamine"), *noon("ticket"), buy, no, yet])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))'])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["t1", "x1", "e1", "s1", "p1"])])
        ticket = {"t": "witness", "id": "x1", "class": "ticket", "span": "a ticket"}
        out, left, kept = go([named("n1", "Lamine"), ticket, buy, no, dict(yet, head="Stil")])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("instance", ["p1"])])
        self.assertTrue(any(s.startswith("(: s1_not (Not (And (Member sk_buy_1 buy)") for s in out["statements"]))
        self.assertFalse(any("Still" in s for s in out["statements"]))

    def test_a_duration_with_no_number_adds_to_its_claim(self):
        # "Lamine worked for hours." with a duration that cannot be written: it goes by itself and the clause stays (it
        # only added) — but not out of a denial, which would then deny more; a clause that cannot be written takes its
        # duration along
        work = {"t": "activity", "id": "e1", "verb": "work", "actor": "@n1", "tense": "past", "span": "worked"}
        hours = {"t": "duration", "id": "a1", "event": "@e1", "phrase": "hours", "span": "for hours"}
        out, left, kept = go([named("n1", "Lamine"), work, hours])
        self.assertEqual(left, [])
        self.assertIn('(: a1_duration (Duration sk_work_1 "hours") (STV 1.0 0.99))', out["statements"])
        out, left, kept = go([named("n1", "Lamine"), work, dict(hours, holder="@n9")])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("instance", ["a1"])])
        self.assertIn("(: e1_member (Member sk_work_1 work) (STV 1.0 0.99))", out["statements"])
        self.assertFalse(any("Duration" in s for s in out["statements"]))
        no = {"t": "negation", "id": "s1", "over": ["@e1"], "span": "not"}
        out, left, kept = go([named("n1", "Lamine"), work, dict(hours, holder="@n9"), no])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "a1", "s1"])])
        out, left, kept = go([named("n1", "Lamine"), dict(work, actor="@n9"), hours])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "a1"])])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))'])

    def test_a_judgment_of_a_fact_goes_with_its_clause_and_by_itself_when_it_is_the_piece(self):
        # "Sadly, Lamine bought a noon ticket." never becomes: sadly, he bought a ticket (another fact judged); a judgment
        # that cannot be written goes by itself, and the clause stays
        buy = {"t": "activity", "id": "e1", "verb": "buy", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "bought"}
        sadly = {"t": "evaluation", "id": "y1", "over": ["@e1"], "word": "sadly", "span": "Sadly"}
        out, left, kept = go([named("n1", "Lamine"), *noon("ticket"), buy, sadly])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))'])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["t1", "x1", "e1", "y1"])])
        ticket = {"t": "witness", "id": "x1", "class": "ticket", "span": "a ticket"}
        out, left, kept = go([named("n1", "Lamine"), ticket, buy, dict(sadly, holder="@n9")])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("instance", ["y1"])])
        self.assertIn("(: e1_member (Member sk_buy_1 buy) (STV 1.0 0.99))", out["statements"])
        self.assertFalse(any("Evaluation" in s for s in out["statements"]))

    def test_a_depictives_state_never_stands_without_it(self):
        # "Yusra left angry." with a state the emitter cannot write: the state and the depictive go, the leaving stays
        yusra = named("n1", "Yusra")
        leave = {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "left"}
        angry = {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "angry", "form": "verb", "tense": "past", "span": "angry"}
        dep = {"t": "depictive", "id": "d1", "event": "@e1", "state": "@c1", "span": "left angry"}
        out, left, kept = go([yusra, leave, angry, dep])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["c1", "d1"])])
        self.assertEqual(out["statements"][1:], ['(: e1_member (Member sk_leave_1 leave) (STV 1.0 0.99))',
                                                 '(: e1_agent (Agent sk_leave_1 sk_yusra_1) (STV 1.0 0.99))',
                                                 '(: e1_past (Past sk_leave_1) (STV 1.0 0.99))'])
        # "Yusra did not leave angry." never becomes: she did not leave — and never: she was angry
        out, left, kept = go([yusra, leave, angry, dep, {"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not"}])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "c1", "d1", "s1"])])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))'])
        # a state the emitter can write, listed in the denial beside its clause (never listed): the whole claim goes
        out, left, kept = go([yusra, leave, {**angry, "form": "adjective"}, dep,
                              {"t": "negation", "id": "s1", "over": ["@e1", "@c1"], "span": "did not"}])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))'])

    def test_an_attachment_that_says_how_far_the_claim_holds_takes_the_claim(self):
        # "Yusra barely slept." never becomes: she slept
        out, left, kept = go([named("n1", "Yusra"),
                              {"t": "activity", "id": "e1", "verb": "sleep", "actor": "@n1", "tense": "past", "span": "slept"},
                              {"t": "extent", "id": "a1", "event": "@e1", "level": "barely", "grade": "low", "span": "barely"}])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "a1"])])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))'])

    def test_an_exception_takes_the_claim(self):
        # "The rowers left except …" never becomes: the rowers left
        out, left, kept = go([{"t": "group", "id": "g1", "class": "rower", "definite": True, "span": "The rowers"},
                              {"t": "motion", "id": "e1", "verb": "leave", "mover": "@g1", "tense": "past", "span": "left"},
                              {"t": "oblique", "id": "a1", "event": "@e1", "head": "Except", "object": "@n9", "span": "except Lamine"}])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "a1"])])
        self.assertEqual(out["statements"], ['(: g1_groupof (GroupOf sk_group_1 rower) (STV 1.0 0.99))'])

    def test_a_participant_takes_its_clause_and_the_other_clause_stays(self):
        out, left, kept = go([named("n1", "Yusra"),
                              {"t": "activity", "id": "e1", "verb": "greet", "actor": "@n1", "patient": "@n9", "tense": "past", "span": "greeted"},
                              {"t": "motion", "id": "e2", "verb": "leave", "mover": "@n1", "tense": "past", "span": "left"}])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1"])])
        self.assertEqual([i["id"] for i in kept], ["n1", "e2"])
        self.assertEqual(len(out["statements"]), 4)

    def test_a_scopes_content_never_stands_without_its_scope(self):
        # "If Teodor arrives …, Ottoline sings.": the condition cannot be written — nothing says that Ottoline sings
        out, left, kept = go([named("n1", "Teodor"), named("n2", "Ottoline"),
                              {"t": "motion", "id": "e1", "verb": "arrive", "mover": "@n1", "tense": "present", "haste": "great", "span": "arrives"},
                              {"t": "activity", "id": "e2", "verb": "sing", "actor": "@n2", "tense": "present", "span": "sings"},
                              {"t": "conditional", "id": "r1", "condition": ["@e1"], "over": ["@e2"], "word": "if", "span": "If Teodor arrives, Ottoline sings"}])
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1", "e2", "r1"])])
        self.assertFalse([s for s in out["statements"] if "sing" in s or "arrive" in s])

    def heron(self, *more):
        return [named("n1", "Yusra"), {"t": "witness", "id": "x1", "class": "heron", "span": "a heron"},
                {"t": "activity", "id": "e1", "verb": "watch", "actor": "@n1", "patient": "@x1", "tense": "past", "glance": "long", "span": "watched"},
                {"t": "activity", "id": "e2", "verb": "catch", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "catch"}, *more]

    def test_nothing_that_is_kept_moves_into_another_scope(self):
        # "Yusra watched a heron … and did not catch it.": without the watching the heron would be written under the
        # negation — she caught no heron. So the heron goes, and the negation with it.
        out, left, kept = go(self.heron({"t": "negation", "id": "s1", "over": ["@e2"], "span": "did not catch it"}))
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["x1", "e1", "e2", "s1"])])
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))'])

    def test_and_where_nothing_would_move_the_other_clause_stays(self):
        out, left, kept = go(self.heron())
        self.assertEqual([(x["kind"], x["ids"]) for x in left], [("claim", ["e1"])])
        self.assertIn('(: x1_member (Member sk_heron_1 heron) (STV 1.0 0.99))', out["statements"])
        self.assertIn('(: e2_patient (Patient sk_catch_1 sk_heron_1) (STV 1.0 0.99))', out["statements"])


class RefusedAsBefore(unittest.TestCase):
    def same_refusal(self, insts):
        with self.assertRaises(E.EmitError) as caught:
            go(insts)
        self.assertEqual(caught.exception.args[0], refusal(insts).args[0])

    def test_a_question(self):
        self.same_refusal([{"t": "wh", "id": "w1", "word": "who", "span": "Who"},
                           {"t": "motion", "id": "e1", "verb": "leave", "mover": "@w1", "tense": "past", "span": "left"},
                           {"t": "time", "id": "t1", "event": "@e1", "deictic": "the_other_day", "span": "the other day"},
                           {"t": "question", "id": "a1"}])

    def test_a_cycle(self):
        self.same_refusal([{"t": "negation", "id": "s1", "over": ["@s2"]}, {"t": "negation", "id": "s2", "over": ["@s1"]}])

    def test_a_question_of_no_template_or_with_two_instances_under_one_id(self):
        self.same_refusal([{"t": "wh", "id": "w1", "word": "who", "span": "Who"}, {"t": "aside", "id": "z1", "about": "@w1"},
                           {"t": "question", "id": "a1"}])

    def test_the_default_mode_refuses_as_ever(self):
        res = V.inspect({"id": "item", "instances": FERRY}, CATALOG)
        self.assertEqual((res["status"], res["statements"]), ("malformed", None))
        self.assertEqual([f["kind"] for f in res["findings"]], ["instance"])
        self.assertNotIn("left_out", res)


class WhatCannotBePlacedAtAll(unittest.TestCase):
    """An instance of no template the reply is read with, one with no id, two under one id: nothing is known of what
    it was, so it goes with everything of the reply that it names — but a thing the text presupposes — and whatever
    refers to any of that."""
    BAKED = {"t": "activity", "id": "e1", "verb": "bake", "actor": "@n1", "tense": "past", "span": "baked"}

    def stated(self, insts, **kw):
        from tmpl.lower import render                        # noqa: PLC0415
        em, left, kept = P.emit({"id": "item", "instances": insts}, CATALOG, **kw)
        return [render(r["term"]) for r in em["records"]], left, [i.get("id") for i in kept]

    def test_an_instance_of_no_template_goes_and_the_name_it_mentions_stays(self):
        terms, (left,), kept = self.stated([named("n1", "Teodor"), {"t": "aside", "id": "z1", "about": "@n1", "span": "by the way"}])
        self.assertEqual((terms, kept), (['(Name sk_teodor_1 "Teodor")'], ["n1"]))
        self.assertEqual((left["kind"], left["ids"], left["span"]), ("claim", ["z1"], "by the way"))
        self.assertIn("no template 'aside'", left["reason"])

    def test_it_takes_the_clause_it_names_and_what_hangs_on_that(self):
        terms, (left,), kept = self.stated([named("n1", "Teodor"), self.BAKED,
                                            {"t": "manner", "id": "a1", "event": "@e1", "manner": "gladly", "span": "gladly"},
                                            {"t": "aside", "id": "z1", "about": "@e1", "span": "so they say"}])
        self.assertEqual((terms, kept), (['(Name sk_teodor_1 "Teodor")'], ["n1"]))       # it may have been a "they say that …"
        self.assertEqual(sorted(left["ids"]), ["a1", "e1", "z1"])

    def test_what_it_does_not_name_stays(self):
        terms, (left,), _ = self.stated([named("n1", "Teodor"), self.BAKED, named("n2", "Ottoline"),
                                         {"t": "aside", "id": "z1", "about": "@n2", "span": "of all people"}])
        self.assertEqual(left["ids"], ["z1"])
        self.assertIn("(Member sk_bake_1 bake)", terms)

    def test_an_instance_with_no_id_and_two_under_one_id(self):
        terms, (left,), _ = self.stated([named("n1", "Teodor"), {k: v for k, v in self.BAKED.items() if k != "id"}])
        self.assertEqual((terms, left["reason"]), (['(Name sk_teodor_1 "Teodor")'], "an instance with no id"))
        terms, left, kept = self.stated([named("n1", "Teodor"), named("n1", "Ottoline"), dict(self.BAKED)])
        self.assertEqual((terms, kept), ([], []))                    # whom the baking names is not known either
        self.assertEqual([x["reason"] for x in left], ["2 instances have the id n1"] * 2)

    def test_a_template_the_reply_declared_but_not_readably_is_no_template_under_any_name(self):
        hung = {"t": "oblique", "id": "a1", "head": "With", "event": "@e1", "object": "@n2", "span": "with Ottoline"}
        insts = [named("n1", "Teodor"), named("n2", "Ottoline"), self.BAKED, hung]
        self.assertEqual(self.stated(insts)[1], [])                 # the catalog's oblique: nothing to leave out
        terms, (left,), _ = self.stated(insts, unread={"oblique"})  # the reply's own, unread: what it meant is not known
        self.assertEqual(sorted(left["ids"]), ["a1", "e1"])
        self.assertEqual(terms, ['(Name sk_teodor_1 "Teodor")', '(Name sk_ottoline_1 "Ottoline")'])

    def test_of_what_only_the_gone_mentioned_a_named_thing_alone_stays(self):
        # "No heron is preening its wing." with the range unread: the wing was each heron's, no wing of its own
        heron = [{"t": "aside", "id": "q1", "span": "No heron"},
                 {"t": "witness", "id": "x1", "class": "wing", "definite": True, "span": "its wing"},
                 {"t": "part-whole", "id": "w1", "part": "@x1", "whole": "@q1", "span": "its"},
                 named("n1", "Ottoline"),
                 {"t": "activity", "id": "v1", "verb": "preen", "actor": "@q1", "patient": "@x1", "tense": "present", "span": "is preening"},
                 {"t": "oblique", "id": "a1", "event": "@v1", "head": "For", "object": "@n1", "span": "for Ottoline"}]
        terms, (left,), kept = self.stated(heron)
        self.assertEqual((terms, kept), (['(Name sk_ottoline_1 "Ottoline")'], ["n1"]))
        self.assertEqual(sorted(left["ids"]), ["a1", "q1", "v1", "w1", "x1"])
        self.assertEqual(set(P.RIGID) - {t for t, d in CATALOG.items() if d.get("family") == "referent"}, set())

    def test_an_earlier_sentences_instance_is_never_one_of_them(self):
        why = P.unplaceable([{"t": "aside", "id": "s1.z1"}, {"t": "aside", "id": "s2.z1"}], CATALOG, own={"s2.z1"})
        self.assertEqual(list(why), [1])


class TheRecordsSayWhatWasLeftOut(unittest.TestCase):
    def test_the_validator(self):
        res = V.inspect({"id": "item", "instances": FERRY}, CATALOG, imagine=True)
        self.assertEqual((res["status"], len(res["statements"])), ("ok", 4))
        self.assertEqual([(x["kind"], x["ids"]) for x in res["left_out"]], [("entry", ["t1"])])
        self.assertEqual([i["id"] for i in res["instances"]], ["x1", "n1", "x2", "c1", "e1", "s1", "r1"])
        left = [f for f in res["findings"] if f["kind"] == "left-out"]
        self.assertEqual([f["detail"] for f in left], [P.describe(res["left_out"][0])])
        self.assertIn("left-out", V.ADVISORY_LINTS)

    def test_a_reply_with_nothing_to_leave_out_reads_the_same_either_way(self):
        good = [i for i in FERRY if i["id"] != "t1"]
        good[2] = {k: v for k, v in good[2].items() if k != "mods"}
        plain, partial = V.inspect({"id": "item", "instances": good}, CATALOG), V.inspect({"id": "item", "instances": good}, CATALOG, imagine=True)
        own = {k: partial.pop(k) for k in ("left_out", "imagined", "marks", "notes_without_statement")}   # that mode's own keys
        self.assertEqual((own, partial), ({"left_out": [], "imagined": [], "marks": {}, "notes_without_statement": []}, plain))
        self.assertEqual(plain["status"], "ok")

    def test_the_parse_commands_validation(self):
        text = "Unless the ferry is late, Ingrid catches the noon train."
        strict = SP.validate_reply({"id": "item", "instances": FERRY, "unmapped": [], "issues": []}, text=text)
        self.assertEqual((strict["status"], strict["statements"]), ("malformed", None))
        self.assertNotIn("left_out", strict)
        loose = SP.validate_reply({"id": "item", "instances": FERRY, "unmapped": [], "issues": []}, text=text, imagine=True)
        self.assertEqual((loose["status"], len(loose["statements"])), ("ok", 4))
        self.assertEqual([x["span"] for x in loose["left_out"]], ["noon"])
        self.assertEqual([f["kind"] for f in loose["findings"] if f["kind"] not in loose["advisory"]], [])

    def text(self, mode, *later):
        first = {"k": 1, "text": "Mirela bakes.", "mode": "default", "unmapped": [], "issues": [],
                 "instances": B.qualify([named("n1", "Mirela"),
                                         {"t": "activity", "id": "e1", "verb": "bake", "actor": "@n1", "tense": "present", "span": "bakes"}], 1)}
        second = {"k": 2, "text": "On Mondays she sells yesterday's bread at half price.", "mode": mode, "unmapped": [], "issues": [],
                  "instances": B.qualify(BREAD + [{"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@s1.n1",
                                                    "certainty": "certain", "span": "she"}], 2)}
        return [first, second, *later]

    def test_a_sentence_parsed_in_the_improvise_mode_goes_on(self):
        records = B.block_records(self.text("improvise"), CATALOG)
        rec = records[1]
        self.assertEqual((rec["status"], rec["mode"]), ("ok", "improvise"))
        self.assertEqual([(x["kind"], x["of"], x["entry"], x["ids"]) for x in rec["left_out"]], [("entry", "s2.x1", "@s2.t1", ["s2.t1"])])
        self.assertEqual(len([s for s in rec["statements"] if "Implication (Member $x monday)" in s]), 1)
        self.assertIn('(: s2_c1_coref (Coref sk_she_1 sk_mirela_1) (STV 0.99 0.9))', rec["statements"])
        self.assertEqual([f["kind"] for f in rec["findings"] if f["kind"] not in V.ADVISORY_LINTS], [])

    def test_the_same_sentence_in_the_default_mode_is_refused_whole(self):
        rec = B.block_records(self.text("default"), CATALOG)[1]
        self.assertEqual((rec["status"], rec["statements"]), ("malformed", []))
        self.assertNotIn("left_out", rec)

    def test_a_later_reference_to_what_was_left_out_is_left_out_too(self):
        third = {"k": 3, "text": "Teodor came then.", "mode": "improvise", "unmapped": [], "issues": [],
                 "instances": B.qualify([named("n1", "Teodor"),
                                         {"t": "motion", "id": "e1", "verb": "come", "mover": "@n1", "tense": "past", "span": "came"},
                                         {"t": "time-relation", "id": "r1", "event": "@e1", "reference": "@s2.t1", "head": "During",
                                          "word": "then", "span": "then"}], 3)}
        rec = B.block_records(self.text("improvise", third), CATALOG)[2]
        self.assertEqual(rec["status"], "ok")
        self.assertEqual([(x["kind"], x["ids"]) for x in rec["left_out"]], [("instance", ["s3.r1"])])
        self.assertIn('(: s3_e1_member (Member sk_come_1 come) (STV 1.0 0.99))', rec["statements"])
        strict = B.block_records(self.text("improvise", {**third, "mode": "default"}), CATALOG)[2]
        self.assertEqual((strict["status"], [f["kind"] for f in strict["findings"]]), ("malformed", ["prefix"]))

    def test_a_question_that_refers_to_what_was_left_out_is_refused_as_before(self):
        asks = {"k": 3, "text": "Who came then?", "mode": "improvise", "unmapped": [], "issues": [],
                "instances": B.qualify([{"t": "wh", "id": "w1", "word": "who", "span": "Who"},
                                        {"t": "motion", "id": "e1", "verb": "come", "mover": "@w1", "tense": "past", "span": "came"},
                                        {"t": "time-relation", "id": "r1", "event": "@e1", "reference": "@s2.t1", "head": "During",
                                         "word": "then", "span": "then"},
                                        {"t": "question", "id": "a1"}], 3)}
        rec = B.block_records(self.text("improvise", asks), CATALOG)[2]
        self.assertEqual((rec["status"], [f["kind"] for f in rec["findings"]], rec["left_out"]), ("malformed", ["prefix"], []))

    def test_an_improvise_record_always_says_what_was_left_out(self):
        records = B.block_records(self.text("improvise"), CATALOG)
        self.assertNotIn("left_out", records[0])                 # parsed in the default mode
        good = self.text("improvise")
        good[1]["instances"] = [i for i in good[1]["instances"] if i["id"] != "s2.t1"]
        good[1]["instances"] = [{k: v for k, v in i.items() if k != "mods"} for i in good[1]["instances"]]
        self.assertEqual(B.block_records(good, CATALOG)[1]["left_out"], [])

    def test_an_earlier_sentences_instance_never_goes(self):
        # s1: "Yusra did not catch a heron." (the heron under the negation). s2 resolves "it" to that heron — which
        # would lift the heron out of the negation — but the link cannot be written: leaving it out would leave the
        # earlier heron where the whole reply would not have it, so the sentence is refused whole, as before.
        first = {"k": 1, "text": "Yusra did not catch a heron.", "mode": "default", "unmapped": [], "issues": [],
                 "instances": B.qualify([named("n1", "Yusra"), {"t": "witness", "id": "x1", "class": "heron", "span": "a heron"},
                                         {"t": "activity", "id": "e1", "verb": "catch", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "catch"},
                                         {"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not catch a heron"}], 1)}
        second = {"k": 2, "text": "It was grey.", "mode": "improvise", "unmapped": [], "issues": [],
                  "instances": B.qualify([{"t": "mention", "id": "m1", "word": "it", "span": "It"},
                                          {"t": "copular", "id": "c1", "subject": "@m1", "predicate": "grey", "form": "adjective", "tense": "past", "span": "was grey"},
                                          {"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@s1.x1", "certainty": "sure", "span": "It"}], 2)}
        rec = B.block_records([first, second], CATALOG)[1]
        self.assertEqual((rec["status"], rec["statements"]), ("malformed", []))
        self.assertEqual([f["kind"] for f in rec["findings"]], ["instance"])


# ------------------------------------------------------------------------------------------------------ the property
MONOTONE = {"Past", "Future", "Present", "Seem", "Appear", "Look", "Sound", "Feel", "Smell", "Taste"}
CLASS_PLACES = {"Member", "GroupOf"} | {str(h) for t in ("oblique", "postmodifier") for h in CATALOG[t]["slots"]["head"]["values"]}


def conjuncts(t):
    return [c for x in t[1:] for c in conjuncts(x)] if isinstance(t, list) and t and t[0] == "And" else [t]


def wider(p, f):
    """The class p holds the class f: equal, or f narrowed by more words than p."""
    if p == f:
        return True
    if isinstance(f, list) and f and f[0] == "Narrow":
        return p == f[1] or (isinstance(p, list) and p[:2] == f[:2] and all(a in conjuncts(f[2]) for a in conjuncts(p[2])))
    return False


def weaker(p, f):
    """p says no more than f: equal, or f with conjuncts left out — at the top level, in the consequent of a rule
    whose antecedent is unchanged, under a tense or a verb of appearance — or about a class narrowed by fewer words."""
    if p == f:
        return True
    cp, cf = conjuncts(p), conjuncts(f)
    if len(cp) > 1 or len(cf) > 1:
        return all(any(weaker(a, b) for b in cf) for a in cp)
    if isinstance(p, list) and isinstance(f, list) and p and f and p[0] == f[0] and len(p) == len(f):
        if p[0] == "Implication":
            return p[1] == f[1] and weaker(p[2], f[2])
        if p[0] in MONOTONE:
            return all(weaker(a, b) for a, b in zip(p[1:], f[1:]))
        if p[0] in CLASS_PLACES:
            return all(wider(a, b) for a, b in zip(p[1:], f[1:]))
    return False


def variables(term, out=None):
    out = [] if out is None else out
    if isinstance(term, list):
        for x in term:
            variables(x, out)
    elif isinstance(term, str) and term.startswith("$") and term not in out:
        out.append(term)
    return out


def rename(term, mapping):
    if isinstance(term, list):
        return [rename(x, mapping) for x in term]
    return mapping.get(term, term) if isinstance(term, str) else term


def follows(term, truth, whole):
    """Is a kept statement a weakening of a statement of the whole reply at its truth value (a statement whose own
    strength is below 0.5 — a no, a never — must be equal: there, less in the statement says more)?"""
    test = weaker if truth[0] >= 0.5 else (lambda a, b: a == b)
    mine = variables(term)
    for other, other_truth in whole:
        if truth != other_truth:
            continue
        if test(term, other):
            return True
        theirs = variables(other)
        if mine and len(mine) <= len(theirs) <= 5:                     # the letters shift when a distribution goes
            if any(test(rename(term, dict(zip(mine, pick))), other) for pick in itertools.permutations(theirs, len(mine))):
                return True
    return False


def records(insts, same, shared=None, well_formed_only=True):
    """The records with every symbol named after the instance that mints it (a counter may shift when an instance
    goes): ``same`` — a mention is the thing the WHOLE reply's certain link resolves it to (a comparison class is
    written with the antecedent's symbol); ``shared`` — the instances of the whole reply that mint one symbol.
    ``well_formed_only=False``: the emitter as the improvise mode asks it (``tmpl.partial``) — what a cut leaves may
    hold a statement that is not well formed, written as it comes (a rule whose body went with the piece)."""
    out, em = E.run_emitter({"id": "item", "instances": insts}, CATALOG, well_formed_only=well_formed_only)
    if shared is None:
        first: dict = {}
        for i, s in em.sym.items():
            if isinstance(s, str):
                first.setdefault(s, i)
        shared = {i: first[s] for i, s in em.sym.items() if isinstance(s, str)}
    names = {s: f"«{same.get(shared.get(i, i), shared.get(i, i))}»" for i, s in em.sym.items() if isinstance(s, str)}

    def canon(term):
        if isinstance(term, list):
            if isinstance(term[0], str) and term[0].startswith("sk_"):      # a function of a rule's variables
                return [re.sub(r"_\d+$", "", term[0])] + [canon(x) for x in term[1:]]
            return [canon(x) for x in term]
        return names.get(term, term) if isinstance(term, str) else term
    return [(canon(r["term"]), tuple(r["truth"])) for r in out["records"]], shared


def resolved(insts):
    link = {i["mention"][1:]: i["antecedent"][1:] for i in insts if i.get("t") == "coref" and i.get("certainty") == "certain"
            and not i.get("part") and E.is_ref(i.get("mention")) and E.is_ref(i.get("antecedent"))}
    out = {}
    for m in link:
        a, hops = m, 0
        while a in link and hops < 20:
            a, hops = link[a], hops + 1
        out[m] = a
    return out


class WhatIsKeptSaysNoMoreThanTheWholeReply(unittest.TestCase):
    def examples(self):
        for tid, t in CATALOG.items():
            for section in (t.get("examples") or {}).values():
                for ex in section or []:
                    if isinstance(ex, dict) and isinstance(ex.get("instances"), list) and not ex.get("context"):
                        yield tid, ex

    def test_over_every_example_of_the_catalog(self):
        checked = cuts = 0
        for tid, ex in self.examples():
            insts = [i for i in ex["instances"] if isinstance(i, dict)]
            if any((CATALOG.get(i.get("t")) or {}).get("family") == "question" for i in insts):
                continue
            same = resolved(insts)
            try:
                whole, shared = records(insts, same)
            except E.EmitError:
                continue                                         # an example of what the emitter refuses
            out, left, kept = go(insts)
            self.assertEqual((out, left, kept), (E.emit({"id": "item", "instances": insts}, CATALOG), [], insts), ex["text"])
            checked += 1
            reply = P._Reply(insts, CATALOG)
            pieces = [{"index": n, "id": i.get("id")} for n, i in enumerate(insts)]
            for n, i in enumerate(insts):
                for slot, spec in (CATALOG[i["t"]].get("slots") or {}).items():
                    if spec["type"] == "list" and isinstance(i.get(slot), list):
                        pieces += [{"index": n, "id": i.get("id"), "slot": slot, "entry": v} for v in i[slot]]
            for piece in pieces:
                cut = reply.cut(piece)
                done = reply.settle(cut) if cut is not None else None
                if done is None:
                    continue                                     # it would refuse the reply whole, as today
                rest, _shared = records(done[0], same, shared, well_formed_only=False)   # the rest is a reply the emitter accepts
                more = [t for t, tv in rest if not follows(t, tv, whole)]
                self.assertEqual(more, [], f"{tid}: {ex['text']!r} without {piece} ({done[2]}: {done[1]})")
                cuts += 1
        self.assertGreater(checked, 900)
        self.assertGreater(cuts, 4000)

    def test_and_when_any_one_instance_is_of_no_template(self):
        checked = cuts = refused = 0
        for tid, ex in self.examples():
            insts = [i for i in ex["instances"] if isinstance(i, dict)]
            if any((CATALOG.get(i.get("t")) or {}).get("family") == "question" for i in insts):
                continue
            same = resolved(insts)
            try:
                whole, shared = records(insts, same)
            except E.EmitError:
                continue
            checked += 1
            for n in range(len(insts)):                          # each instance in turn: one of no template
                broken = [dict(i, t="no-such-template") if m == n else i for m, i in enumerate(insts)]
                try:
                    _out, left, kept = go(broken)
                except E.EmitError:
                    refused += 1                                 # it cannot go on: refused whole, as it was
                    continue
                self.assertTrue(left and insts[n]["id"] in left[0]["ids"], ex["text"])
                rest, _shared = records(kept, same, shared, well_formed_only=False)
                more = [t for t, tv in rest if not follows(t, tv, whole)]
                self.assertEqual(more, [], f"{tid}: {ex['text']!r} with {insts[n]['id']} of no template (left out: {[x['ids'] for x in left]})")
                cuts += 1
        self.assertGreater(checked, 900)
        self.assertGreater(cuts, 3000)
        self.assertLess(refused, cuts // 20)


class ALinkThatTakesAClaimBack(unittest.TestCase):
    """In ONE item: what the link took back of the reply's own goes with it — never stated without the taking back;
    what was to state the claim anew is only named by it."""
    BAKED = [{"t": "named-entity", "id": "n1", "name": "Ilse"}, {"t": "witness", "id": "x1", "class": "loaf", "definite": True},
             {"t": "creation", "id": "e1", "verb": "bake", "creator": "@n1", "product": "@x1", "tense": "past"}]

    def test_an_unusable_link_takes_its_own_claim_with_it(self):
        bad = {"t": "revision", "id": "v1", "kind": "unsays", "target": ["@e1"], "certainty": "certain"}
        out, left, kept = go(self.BAKED + [bad])                       # Ilse baked the loaf. Scratch that.
        self.assertEqual([x["ids"] for x in left], [["e1", "v1"]])
        self.assertEqual(sorted(i["id"] for i in kept), ["n1", "x1"])
        self.assertFalse(any("sk_bake_1" in st for st in out["statements"]))               # never the claim without its link

    def test_an_unusable_clause_leaves_the_link_and_only_its_entry_goes(self):
        anew = [{"t": "creation", "id": "e2", "verb": "bake", "creator": "@n1", "product": "@x1", "tense": "past", "zzz": 1},
                {"t": "revision", "id": "v1", "kind": "replaces", "target": ["@e1"], "by": ["@e2"], "certainty": "certain"}]
        out, left, kept = go(self.BAKED + anew)
        self.assertEqual([x["ids"] for x in left], [["e2"]])
        self.assertEqual([i for i in kept if i["id"] == "v1"],
                         [{"t": "revision", "id": "v1", "kind": "replaces", "target": ["@e1"], "certainty": "certain"}])
        self.assertEqual((out["withdrawn"], [v["took"] for v in out["revisions"]]), (["e1"], [["e1"]]))


class ThePolicyCoversTheCatalog(unittest.TestCase):
    def test_every_list_of_references_slot_is_classified(self):
        slots = {(tid, s) for tid, t in CATALOG.items() for s, spec in (t.get("slots") or {}).items() if spec["type"] == "refs"}
        self.assertEqual(slots - P.UP - P.NOT_UP, set(), "classify the new slot in tmpl/partial.py: UP or NOT_UP")
        self.assertEqual((P.UP | P.NOT_UP) - slots, set())
        self.assertEqual(P.UP & P.NOT_UP, set())

    def test_every_attachment_and_link_is_classified(self):
        hang = {tid for tid, t in CATALOG.items() if t.get("family") in ("attachment", "link")}
        self.assertEqual(hang - P.ADDS - P.QUALIFIES, set(), "classify the new template in tmpl/partial.py: ADDS or QUALIFIES")
        self.assertEqual((P.ADDS | P.QUALIFIES) - set(CATALOG), set())
        self.assertEqual(P.ADDS & P.QUALIFIES, set())
        heads = {str(h) for t in ("oblique", "postmodifier") for h in CATALOG[t]["slots"]["head"]["values"]}
        self.assertEqual(set(P.QUALIFYING_HEADS) - heads, set())

    def test_the_word_lists_are_lists_of_a_noun(self):
        for tid in P.WORD_LISTS:
            self.assertTrue([s for s, spec in CATALOG[tid]["slots"].items() if spec["type"] == "list"], tid)
        # the class a rule ranges over and a comparison class are never among them
        self.assertEqual({"range", "class-statement", "superlative"} & set(P.WORD_LISTS), set())

    def test_only_the_improvise_mode_asks_for_it(self):
        self.assertEqual(SP.MODES, ("default", "improvise"))
        for function in (V.inspect, V.validate, SP.validate_reply):
            self.assertIs(inspect.signature(function).parameters["imagine"].default, False, function.__name__)


class AStatementThatIsNotWellFormedIsWrittenAsItComes(unittest.TestCase):
    def test_the_rule_whose_body_went_with_the_piece_stays_and_so_does_its_group(self):
        """The three audits were on Monday, the time unusable. The time is left out and reported; the group is
        stated; and the rule over the audits stays with nothing left in its body — ``(Implication (PartOf $x
        sk_group_1) (And))``. That statement is not well formed: this mode writes it as it comes and the type
        check reports it (tests/test_typecheck.py), where the default mode would refuse the reply."""
        insts = [{"t": "group", "id": "g1", "class": "audit", "definite": True, "count": 3, "eventive": True, "span": "The three audits"},
                 {"t": "time", "id": "t1", "event": "@g1", "weekday": "monday", "tense": "past", "weird": 1, "span": "on Monday"},
                 {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@g1"], "span": "The three audits were on Monday"}]
        out, left, kept = go(insts)
        self.assertEqual([x["ids"] for x in left], [["t1"]])
        self.assertEqual([r["id"] for r in kept], ["g1", "d1"])
        self.assertEqual(out["statements"], ["(: g1_groupof (GroupOf sk_group_1 audit) (STV 1.0 0.99))",
                                             "(: g1_cardinality (Cardinality sk_group_1 3) (STV 1.0 0.99))",
                                             "(: d1_implication (Implication (PartOf $x sk_group_1) (And)) (STV 1.0 0.9))"])
        with self.assertRaises(E.EmitError) as cm:                         # the default mode states no such rule
            E.emit({"id": "item", "instances": kept}, CATALOG)
        self.assertIn("nothing states that clause", cm.exception.args[0][0])
        # with its time usable nothing is left out and the rule has its body
        whole, none, _ = go([{k: v for k, v in r.items() if k != "weird"} for r in insts])
        self.assertEqual(none, [])
        self.assertTrue(any("Implication" in s and "monday" in s for s in whole["statements"]), whole["statements"])


if __name__ == "__main__":
    unittest.main()
