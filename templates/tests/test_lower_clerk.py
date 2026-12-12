"""The claim forms (tmpl.lower_clerk): a parse's records as the claim proposals of a provenance-priced intake.

    python tests/test_lower_clerk.py        (from templates/)

These tests pin the forms and the accounting. Whether that intake's own checker admits the claims is measured with
its code, outside this repository.
"""
from __future__ import annotations

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))

from tmpl import catalog as CAT, emit as E, lower_clerk as K  # noqa: E402

CATALOG = CAT.load()
AT = "2026-12-02T09:00:00+08:00"
PAST = f'(time $e (prior-to "{AT}"))'


def lowered(text: str, instances: list, **kw) -> dict:
    return K.proposals({"id": "t", "instances": instances}, CATALOG, speaker="narrator", utterance_time=AT, text=text, **kw)


def claims(res: dict) -> dict:
    """term -> parsed strength, the name facts left out."""
    return {p["term"]: p["parsed_strength"] for p in res["proposals"] if not p["term"].startswith("(called ")}


def name(i: str, n: str) -> dict:
    return {"t": "named-entity", "id": i, "name": n, "span": n}


class Forms(unittest.TestCase):
    def test_an_event_is_one_claim_with_what_it_binds(self):
        res = lowered("Teodor mended a kettle.", [
            name("n1", "Teodor"), {"t": "witness", "id": "x1", "class": "kettle", "span": "a kettle"},
            {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Teodor mended a kettle"}])
        self.assertEqual([p["term"] for p in res["proposals"]], [
            '(called teodor-1 "teodor")',
            f"(exists ($e $a) (and (mend $e) (agent $e teodor-1) (patient $e $a) {PAST} (kettle $a)))"])
        self.assertEqual([p["parsed_strength"] for p in res["proposals"]], [K.PLAIN, K.PLAIN])
        self.assertEqual(res["proposals"][1]["parsed_region"], ["Teodor mended a kettle"])
        self.assertEqual(set(res["proposals"][0]), {"term", "parsed_region", "parsed_strength", "rests_on", "rival_interpretations", "revises"})
        self.assertEqual((res["kept"], res["not_carried"]), ([], []))

    def test_a_denial_is_the_positive_term_below_one_half(self):
        res = lowered("Yusra did not sweep the loft.", [
            name("n1", "Yusra"), {"t": "witness", "id": "x1", "class": "loft", "definite": True, "span": "the loft"},
            {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Yusra did not sweep the loft"},
            {"t": "negation", "id": "s1", "over": ["@v1"], "span": "did not"}])
        self.assertEqual(claims(res), {f'(exists ($e) (and (sweep $e) (agent $e yusra-1) (patient $e (unresolved "the loft")) {PAST}))': 0.07})
        self.assertEqual([x["why"] for x in res["folded"]], ["the kind a definite phrase names: the phrase is kept in its own words"])

    def test_a_consumers_binding_names_a_definite_thing(self):
        res = lowered("Yusra swept the loft.", [
            name("n1", "Yusra"), {"t": "witness", "id": "x1", "class": "loft", "definite": True, "span": "the loft"},
            {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Yusra swept the loft"}],
            bindings={"sk_loft_1": "loft-7"})
        self.assertEqual(claims(res), {"(loft loft-7)": K.PLAIN, f"(exists ($e) (and (sweep $e) (agent $e yusra-1) (patient $e loft-7) {PAST}))": K.PLAIN})

    def test_a_hedge_moves_the_strength_and_how_general_a_claim_is_never_does(self):
        res = lowered("Lamine probably sold the ledger.", [
            name("n1", "Lamine"), {"t": "witness", "id": "x1", "class": "ledger", "definite": True, "span": "the ledger"},
            {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past", "span": "Lamine probably sold the ledger"},
            {"t": "hedge", "id": "s1", "over": ["@e1"], "word": "probably", "span": "probably"}])
        self.assertEqual(list(claims(res).values()), [0.844])
        res = lowered("Granite is harder than chalk.", [
            {"t": "comparative", "id": "c1", "subject": "granite", "standard": "chalk", "scale": "hard", "relation": "more", "classes": True,
             "tense": "present", "span": "Granite is harder than chalk"}])
        self.assertEqual(claims(res), {"(more hard granite chalk)": K.PLAIN})
        self.assertEqual(res["detail"][0]["own_heads"], ["more"])
        self.assertIn("not carried", res["detail"][0]["notes"][0])
        self.assertEqual([K.firmness(s) for s in (1.0, 0.9, 0.5, 0.1, 0.0)], [0.93, 0.844, 0.5, 0.156, 0.07])

    def rule(self, text, quantifier):
        q = {"t": "range", "id": "q1", "class": "heron", "predicate": "wade", "span": text.rsplit(" ", 1)[0]}
        if quantifier:
            q["quantifier"] = quantifier
        return lowered(text, [q, {"t": "activity", "id": "v1", "verb": "wade", "actor": "@q1", "tense": "present", "span": text.rstrip(".")},
                              {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": text.rstrip(".")}])

    def test_how_much_goes_into_the_term(self):
        body = "(exists ($e) (and (wade $e) (agent $e $x)))"
        self.assertEqual(claims(self.rule("Herons wade.", None)), {f"(forall ($x) (implies (heron $x) {body}))": K.PLAIN})
        self.assertEqual(claims(self.rule("Every heron wades.", "every")), {f"(forall ($x) (implies (heron $x) {body}))": K.PLAIN})
        self.assertEqual(claims(self.rule("Any heron wades.", "any")), {f"(forall ($x) (implies (heron $x) {body}))": K.PLAIN})
        self.assertEqual(claims(self.rule("Most herons wade.", "most")), {f"(most ($x) (heron $x) {body})": K.PLAIN})
        self.assertEqual(claims(self.rule("No heron wades.", "no")), {f"(forall ($x) (implies (heron $x) (not {body})))": K.PLAIN})
        few = self.rule("Few herons wade.", "few")
        self.assertEqual(claims(few), {})
        self.assertIn("has no form in the claim notation yet", few["kept"][0]["why"])

    def test_a_past_state_a_forecast_and_a_habit(self):
        def state(tense):
            return lowered("x", [dict(name("n1", "Ottoline"), span=None),
                                 {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "glazier", "form": "noun", "tense": tense}])
        self.assertIn(f'(truth-scope (glazier ottoline-1) (interval (unresolved) (prior-to "{AT}")))', claims(state("past")))
        self.assertIn("(will (glazier ottoline-1))", claims(state("future")))
        self.assertIn("(glazier ottoline-1)", claims(state("present")))
        res = lowered("Teodor whistles.", [name("n1", "Teodor"),
                                           {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present", "span": "Teodor whistles"},
                                           {"t": "habitual", "id": "h1", "event": "@v1", "span": "whistles"}])
        self.assertEqual(claims(res), {"(habit teodor-1 (exists ($e) (and (whistle $e) (agent $e teodor-1))) (usually) none (interval unspecified))": K.PLAIN})

    def test_how_often_is_the_habits_recurrence_in_the_texts_words(self):
        def often(level, word):
            return lowered("x", [dict(name("n1", "Teodor"), span=None),
                                 {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present"},
                                 {"t": "range", "id": "q1", "class": "occasion"},
                                 {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@v1"], "level": level, "word": word}])
        act = "(exists ($e) (and (whistle $e) (agent $e teodor-1)))"
        self.assertEqual(claims(often("often", "often")), {f"(habit teodor-1 {act} (often) none (interval unspecified))": K.PLAIN})
        self.assertEqual(claims(often("never", "never")), {
            f'(degree teodor-1 (habit teodor-1 {act} (usually) none (interval unspecified)) (interval 0.03 0.03) (phrase "never"))': K.PLAIN})
        rarely = often("rarely", "rarely")
        self.assertEqual(claims(rarely), {})
        self.assertIn("not ours to give", rarely["kept"][0]["why"])

    def pronoun(self, certainty):
        return lowered("Yusra arrived. She laughed.", [
            name("n1", "Yusra"), {"t": "motion", "id": "m1", "verb": "arrive", "mover": "@n1", "tense": "past", "span": "Yusra arrived"},
            {"t": "mention", "id": "p1", "word": "she", "span": "She"},
            {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@p1", "tense": "past", "span": "She laughed"},
            {"t": "coref", "id": "c1", "mention": "@p1", "antecedent": "@n1", "certainty": certainty}])

    def test_a_pronoun_is_its_antecedent_only_when_the_parse_is_sure(self):
        sure = self.pronoun("certain")
        self.assertIn(f"(exists ($e) (and (laugh $e) (agent $e yusra-1) {PAST}))", claims(sure))
        self.assertEqual(len(sure["not_carried"]), 1)
        self.assertTrue(sure["not_carried"][0]["why"].startswith("a pronoun's gender"))
        unsure = self.pronoun("unsure")
        self.assertIn(f'(exists ($e) (and (laugh $e) (agent $e (unresolved "she")) {PAST}))', claims(unsure))
        self.assertEqual(claims(unsure)['(hypothesis parser (candidate-same (unresolved "she") yusra-1))'], None)

    def test_having_one_thing_is_a_count(self):
        res = lowered("Ottoline has a loom.", [
            name("n1", "Ottoline"), {"t": "witness", "id": "x1", "class": "loom", "span": "a loom"},
            {"t": "possession", "id": "p1", "verb": "have", "holder": "@n1", "possessed": "@x1", "tense": "present", "span": "Ottoline has a loom"}])
        self.assertEqual(claims(res), {"(has ottoline-1 (quantity 1 loom))": K.PLAIN})

    def test_a_group_is_a_quantity_of_its_kind(self):
        res = lowered("Three herons slept.", [
            {"t": "group", "id": "g1", "class": "heron", "count": 3, "span": "Three herons"},
            {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@g1", "tense": "past", "span": "Three herons slept"}])
        self.assertEqual(claims(res), {f"(exists ($e) (and (sleep $e) (agent $e (quantity 3 heron)) {PAST}))": K.PLAIN})
        self.assertEqual(len(res["folded"]), 2)

    def test_a_reason_between_two_clauses_is_a_claim_of_its_own(self):
        res = lowered("Lamine left because Ottoline shouted.", [
            name("n1", "Lamine"), name("n2", "Ottoline"),
            {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "Lamine left"},
            {"t": "activity", "id": "v1", "verb": "shout", "actor": "@n2", "tense": "past", "span": "Ottoline shouted"},
            {"t": "link", "id": "k1", "head": "Because", "main": "@m1", "sub": "@v1", "span": "because"}])
        left = f"(exists ($e) (and (leave $e) (agent $e lamine-1) {PAST}))"
        shouted = f"(exists ($e) (and (shout $e) (agent $e ottoline-1) {PAST}))"
        self.assertEqual(claims(res), {left: K.PLAIN, shouted: K.PLAIN, f"(because {shouted} {left})": K.PLAIN})

    def test_what_a_verb_implies_is_a_claim_of_its_own(self):
        res = lowered("Teodor forgot to lock the gate.", [
            name("n1", "Teodor"), {"t": "witness", "id": "x1", "class": "gate", "definite": True, "span": "the gate"},
            {"t": "activity", "id": "v1", "verb": "lock", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "lock the gate"},
            {"t": "control", "id": "e1", "verb": "forget", "subject": "@n1", "complement": ["@v1"], "implication": "negative", "tense": "past",
             "span": "Teodor forgot to lock the gate"}])
        locking = '(lock $e) (agent $e teodor-1) (patient $e (unresolved "the gate"))'
        self.assertEqual(claims(res), {
            f'(exists ($e) (and (forget $e) (agent $e teodor-1) (content $e (exists ($e2) (and (lock $e2) (agent $e2 teodor-1) '
            f'(patient $e2 (unresolved "the gate"))))) {PAST}))': K.PLAIN,
            f"(exists ($e) (and {locking} {PAST}))": 0.07})

    def test_a_predicate_of_ours_is_marked(self):
        res = lowered("Yusra must sweep the loft.", [
            name("n1", "Yusra"), {"t": "witness", "id": "x1", "class": "loft", "definite": True, "span": "the loft"},
            {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "Yusra must sweep the loft"},
            {"t": "norm", "id": "s1", "over": ["@v1"], "kind": "obligation", "word": "must", "span": "must"}])
        self.assertEqual(claims(res), {'(obligated (exists ($e) (and (sweep $e) (agent $e yusra-1) (patient $e (unresolved "the loft")))))': K.PLAIN})
        self.assertEqual([d["own_heads"] for d in res["detail"]], [[], ["obligated"]])

    def test_nothing_attached_to_a_claim_is_left_behind(self):
        """A focus word on an event that a modal holds: neither goes out without the other — one claim, the focus over
        the possibility."""
        res = lowered("Only Lamine might whistle.", [
            name("n1", "Lamine"), {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present", "span": "Lamine might whistle"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Might", "surface": "might", "span": "might"},
            {"t": "focus", "id": "f1", "head": "Only", "filler": "@n1", "event": "@v1", "surface": "only", "span": "Only"}])
        self.assertEqual(claims(res), {"(only (possibly (exists ($e) (and (whistle $e) (agent $e lamine-1)))) lamine-1)": K.PLAIN})
        self.assertEqual(res["kept"], [])
        alone = lowered("Lamine might whistle.", [
            name("n1", "Lamine"), {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present", "span": "Lamine might whistle"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Might", "surface": "might", "span": "might"}])
        self.assertEqual(claims(alone), {"(exists ($e) (and (whistle $e) (agent $e lamine-1)))": K.MIDDLE})

    def test_a_comparison_with_no_stated_standard_is_kept(self):
        """"The bracket is sturdier.": the consumer's words have none for a standard the text does not state, and the
        emitter's symbol is no word of theirs — the comparison is kept, never written with our symbol; with a stated
        standard it is a claim as before."""
        bracket = {"t": "witness", "id": "x1", "class": "bracket", "definite": True, "span": "The bracket"}
        sturdier = {"t": "comparative", "id": "c1", "subject": "@x1", "scale": "sturdy", "relation": "more", "tense": "present",
                    "span": "The bracket is sturdier"}
        res = lowered("The bracket is sturdier.", [bracket, sturdier])
        self.assertEqual(claims(res), {})
        self.assertEqual([(k["record"], k["why"]) for k in res["kept"]],
                         [("c1_more", "a comparison with no stated standard has no form yet")])
        self.assertFalse(any("standard" in p["term"] for p in res["proposals"]))
        ladder = {"t": "witness", "id": "x2", "class": "ladder", "definite": True, "span": "the ladder"}
        res = lowered("The bracket is sturdier than the ladder.", [bracket, ladder, dict(sturdier, standard="@x2", span="The bracket is sturdier than the ladder")])
        self.assertEqual(claims(res), {'(more sturdy (unresolved "the bracket") (unresolved "the ladder"))': K.PLAIN})
        self.assertEqual(res["kept"], [])

    def test_a_denied_measure_goes_out_with_the_unit_the_link_is_sure_of(self):
        """"… and the trailer does not weigh four.": the link stands beside the denial, so the denied figure is a claim in
        the understood unit, low on its scale — a link inside the denial held the whole denial back."""
        insts = [{"t": "witness", "id": "x1", "class": "lorry", "definite": True, "span": "The lorry"},
                 {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "weight", "magnitude": 9, "unit": "tonne",
                  "tense": "present", "span": "The lorry weighs nine tonnes"},
                 {"t": "witness", "id": "x2", "class": "trailer", "definite": True, "span": "the trailer"},
                 {"t": "measure", "id": "m2", "bearer": "@x2", "head": "Measure", "dimension": "weight", "magnitude": 4, "unit": "unspecified",
                  "unit_understood": "tonne", "unit_certainty": "certain", "tense": "present", "span": "the trailer does not weigh four"},
                 {"t": "negation", "id": "s1", "over": ["@m2"], "span": "does not"}]
        res = lowered("The lorry weighs nine tonnes and the trailer does not weigh four.", insts)
        got = claims(res)
        self.assertEqual(res["kept"], [])
        self.assertLess(got['(equal (weight (unresolved "the trailer")) (quantity 4 tonne))'], 0.1)
        self.assertEqual(got['(equal (weight (unresolved "the lorry")) (quantity 9 tonne))'], K.PLAIN)

    def test_a_denied_condition_is_one_rule_closed_under_its_denial(self):
        """What a denied condition binds is closed under its denial — ``(implies (not (exists ($e) …)) …)`` —, an
        indefinite that the consequence names again is bound once for the whole rule, and the rule our engine has once
        more for a denial in another tense is not carried: the claim states the rule once."""
        yusra, lamine = name("n1", "Yusra"), name("n2", "Lamine")
        sing = {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "present", "span": "Yusra does not sing"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"], "span": "not"}
        leave = {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n2", "tense": "present", "span": "Lamine leaves"}
        rule = {"t": "conditional", "id": "r1", "condition": ["@s1"], "over": ["@m1"], "span": "If Yusra does not sing, Lamine leaves"}
        res = lowered("If Yusra does not sing, Lamine leaves.", [yusra, lamine, sing, no, leave, rule])
        left = "(exists ($e2) (and (leave $e2) (agent $e2 lamine-1)))"
        self.assertEqual(claims(res), {f"(implies (not (exists ($e) (and (agent $e yusra-1) (sing $e)))) {left})": K.PLAIN})
        self.assertEqual(res["kept"], [])
        self.assertEqual([(x["record"], x["why"].split(",")[0]) for x in res["not_carried"]],
                         [(r, "the rule once more for a denial stated in another tense") for r in ("r1_implication_2", "r1_implication_3")])
        # a denied consequence closes its own event, never the condition's
        stay = lowered("If Yusra does not sing, Lamine does not leave.", [
            yusra, lamine, sing, no, dict(leave, span="Lamine does not leave"), {"t": "negation", "id": "s2", "over": ["@m1"], "span": "not"},
            dict(rule, over=["@s2"], span="If Yusra does not sing, Lamine does not leave")])
        self.assertEqual(claims(stay), {f"(implies (not (exists ($e) (and (agent $e yusra-1) (sing $e)))) (not {left}))": K.PLAIN})
        # an indefinite of the denied clause that the consequence names again: one binding for the whole rule
        ferret = {"t": "witness", "id": "x1", "class": "ferret", "span": "a ferret"}
        eat = {"t": "activity", "id": "v1", "verb": "eat", "actor": "@x1", "tense": "present", "span": "a ferret does not eat"}
        feed = {"t": "activity", "id": "v2", "verb": "feed", "actor": "@n2", "patient": "@x1", "tense": "present", "span": "Lamine feeds it"}
        fed = lowered("If a ferret does not eat, Lamine feeds it.", [
            lamine, ferret, eat, no, feed, dict(rule, over=["@v2"], span="If a ferret does not eat, Lamine feeds it")])
        self.assertEqual(claims(fed), {"(forall ($x) (implies (and (not (exists ($e) (and (agent $e $x) (eat $e)))) (ferret $x)) "
                                       "(exists ($e2) (and (feed $e2) (agent $e2 lamine-1) (patient $e2 $x)))))": K.PLAIN})
        self.assertEqual(fed["kept"], [])
        # a denied relative clause on a class: the member bound for the whole rule, the resting closed under the denial
        farmers = lowered("Farmers who do not rest grumble.", [
            {"t": "range", "id": "q1", "class": "farmer", "span": "Farmers"},
            {"t": "activity", "id": "v1", "verb": "rest", "actor": "@q1", "tense": "present", "span": "who do not rest"}, no,
            {"t": "activity", "id": "v2", "verb": "grumble", "actor": "@q1", "tense": "present", "span": "grumble"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@s1"], "over": ["@v2"], "span": "Farmers who do not rest grumble"}])
        self.assertEqual(claims(farmers), {"(forall ($x) (implies (and (farmer $x) (not (exists ($e) (and (agent $e $x) (rest $e))))) "
                                           "(exists ($e2) (and (grumble $e2) (agent $e2 $x)))))": K.PLAIN})
        self.assertEqual((farmers["kept"], [x["record"] for x in farmers["not_carried"]]), ([], ["r1_implication_2", "r1_implication_3"]))
        # the positive rule is as it was
        plain = lowered("If Yusra sings, Lamine leaves.", [yusra, lamine, dict(sing, span="Yusra sings"), leave,
                                                           dict(rule, condition=["@v1"], span="If Yusra sings, Lamine leaves")])
        self.assertEqual(claims(plain), {f"(implies (exists ($e) (and (agent $e yusra-1) (sing $e))) {left})": K.PLAIN})
        self.assertEqual(plain["not_carried"], [])

    def test_a_vague_amount_stands_where_the_amount_stands_in_its_own_words(self):
        """A vague count is written as that notation writes one, the word in the number's place — ``(quantity $e (quantity
        many cough))`` — and a habit's recurrence keeps its words; a duration with no number stands where the amount
        stands, in its own words; a vague distance is a role of ours beside the ordering. Each claim is its counted
        twin's with that one part changed, and nothing is kept back."""
        ines = name("n1", "Ines")
        cough = {"t": "activity", "id": "v1", "verb": "cough", "actor": "@n1", "tense": "past", "span": "Ines coughed"}

        def one(text, *insts):
            res = lowered(text, [ines, *insts])
            self.assertEqual(res["kept"], [], text)
            (term,) = claims(res)
            return term

        twice = one("Ines coughed twice.", cough, {"t": "frequency", "id": "f1", "event": "@v1", "times": 2, "word": "twice", "span": "twice"})
        self.assertIn("(quantity $e (quantity 2 cough))", twice)
        for phrase, written in (("many", "many"), ("a few", '(unresolved "a few")')):
            got = one(f"Ines coughed {phrase} times.", cough,
                      {"t": "frequency", "id": "f1", "event": "@v1", "quantity": phrase, "word": f"{phrase} times", "span": f"{phrase} times"})
            self.assertEqual(got, twice.replace("(quantity 2 cough)", f"(quantity {written} cough)"))
        meadow = {"t": "witness", "id": "x1", "class": "meadow", "definite": True, "span": "the meadow"}
        mow = {"t": "activity", "id": "v1", "verb": "mow", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "Ines mows the meadow"}
        year = {"t": "range", "id": "q1", "class": "year", "span": "a year"}
        rate = one("Ines mows the meadow twice a year.", meadow, mow, year,
                   {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@v1"], "times": 2, "word": "twice a year", "span": "twice a year"})
        self.assertIn(" (twice a year) ", rate)
        vague = one("Ines mows the meadow several times a year.", meadow, mow, year,
                    {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@v1"], "quantity": "several",
                     "word": "several times a year", "span": "several times a year"})
        self.assertEqual(vague, rate.replace(" (twice a year) ", " (several times a year) "))

        work = {"t": "activity", "id": "v1", "verb": "work", "actor": "@n1", "tense": "past", "span": "Ines worked"}
        six = one("Ines worked for six hours.", work, {"t": "measure", "id": "m1", "event": "@v1", "head": "Measure",
                                                         "dimension": "duration", "magnitude": 6, "unit": "hour", "span": "for six hours"})
        self.assertIn("(quantity $e (quantity 6 hour))", six)
        self.assertEqual(one("Ines worked all day.", work, {"t": "duration", "id": "a1", "event": "@v1", "phrase": "all day", "span": "all day"}),
                         six.replace("(quantity 6 hour)", '(unresolved "all day")'))
        loom = {"t": "witness", "id": "x1", "class": "loom", "definite": True, "span": "The loom"}
        idle = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "idle", "form": "adjective", "tense": "past", "span": "The loom was idle"}
        weeks = one("The loom was idle for six weeks.", loom, idle, {"t": "measure", "id": "m1", "event": "@c1", "head": "Measure",
                                                                      "dimension": "duration", "magnitude": 6, "unit": "week", "span": "for six weeks"})
        self.assertIn('(equal (duration (idle (unresolved "the loom"))) (quantity 6 week))', weeks)
        self.assertEqual(one("The loom was idle for a long time.", loom, idle,
                             {"t": "duration", "id": "a1", "event": "@c1", "phrase": "a long time", "span": "for a long time"}),
                         weeks.replace("(quantity 6 week)", '(unresolved "a long time")'))

        audit = {"t": "witness", "id": "x1", "class": "audit", "definite": True, "eventive": True, "span": "the audit"}
        leave = {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "Ines left"}
        after = {"t": "time-relation", "id": "r1", "event": "@m1", "reference": "@x1", "head": "After", "word": "after", "span": "after the audit"}
        plain = one("Ines left after the audit.", audit, leave, after)
        self.assertIn("(before $e $e2)", plain)
        self.assertEqual(one("Ines left immediately after the audit.", audit, leave,
                             dict(after, distance="immediately", span="immediately after the audit")),
                         plain.replace("(before $e $e2)", '(before $e $e2) (before-by $e $e2 (unresolved "immediately"))'))

    def test_a_judgment_of_a_fact_is_said_of_the_clause(self):
        """"Regrettably, Teodor sold the loom.": the sale is the claim it always was, and the judgment is a claim of its own
        that holds it — ``(evaluation (exists …) regrettably)``, a head of ours; over a denial it holds the denial; a
        possibility beside it is still carried."""
        teo = {"t": "named-entity", "id": "n1", "name": "Teodor", "span": "Teodor"}
        loom = {"t": "witness", "id": "x1", "class": "loom", "definite": True, "span": "the loom"}
        sell = {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past", "span": "Teodor sold the loom"}
        plain = claims(lowered("Teodor sold the loom.", [teo, loom, sell]))
        res = lowered("Regrettably, Teodor sold the loom.",
                      [teo, loom, sell, {"t": "evaluation", "id": "y1", "over": ["@e1"], "word": "regrettably", "span": "Regrettably"}])
        got = claims(res)
        (sale,) = plain
        self.assertEqual(got, {sale: K.PLAIN, f"(evaluation {sale} regrettably)": K.PLAIN})
        self.assertEqual(res["kept"], [])
        res = lowered("Sadly, the thermos is not intact.", [
            {"t": "witness", "id": "x1", "class": "thermos", "definite": True, "span": "the thermos"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "intact", "form": "adjective", "tense": "present", "span": "the thermos is intact"},
            {"t": "negation", "id": "s1", "over": ["@c1"], "span": "not"},
            {"t": "evaluation", "id": "y1", "over": ["@s1"], "word": "sadly", "span": "Sadly"}])
        got = claims(res)
        self.assertLess(got['(intact (unresolved "the thermos"))'], 0.1)
        self.assertEqual(got['(evaluation (not (intact (unresolved "the thermos"))) sadly)'], K.PLAIN)
        self.assertEqual(res["kept"], [])
        res = lowered("Luckily, Corvin can juggle.", [
            {"t": "named-entity", "id": "n1", "name": "Corvin", "span": "Corvin"},
            {"t": "activity", "id": "v1", "verb": "juggle", "actor": "@n1", "tense": "present", "span": "Corvin juggle"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Can", "surface": "can", "span": "can"},
            {"t": "evaluation", "id": "y1", "over": ["@s1"], "word": "luckily", "span": "Luckily"}])
        got = claims(res)
        can = "(can (exists ($e) (and (juggle $e) (agent $e corvin-1))))"
        self.assertEqual(got, {can: K.PLAIN, f"(evaluation {can} luckily)": K.PLAIN})
        self.assertEqual(res["kept"], [])

    def test_a_particle_over_a_denial_is_said_of_the_denial(self):
        """"Ottoline still does not reply.": the denial is a claim of its own, low on its scale, and the particle is said
        of it — ``(still (not …))``; a denied state likewise; "does not reply again" stays one denied claim with the
        particle on its event."""
        ott = {"t": "named-entity", "id": "n1", "name": "Ottoline", "span": "Ottoline"}
        reply = {"t": "activity", "id": "v1", "verb": "reply", "actor": "@n1", "tense": "present", "span": "Ottoline replies"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"], "span": "not"}
        res = lowered("Ottoline still does not reply.", [ott, reply, no, {"t": "particle", "id": "p1", "over": ["@s1"], "head": "Still", "span": "still"}])
        got = claims(res)
        clause = "(exists ($e) (and (reply $e) (agent $e ottoline-1)))"
        self.assertLess(got[clause], 0.1)
        self.assertEqual(got[f"(still (not {clause}))"], K.PLAIN)
        self.assertEqual(res["kept"], [])
        res = lowered("The trench is not straight yet.", [
            {"t": "witness", "id": "x1", "class": "trench", "definite": True, "span": "The trench"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "straight", "form": "adjective", "tense": "present", "span": "The trench is straight"},
            {"t": "negation", "id": "s1", "over": ["@c1"], "span": "not"}, {"t": "particle", "id": "p1", "over": ["@s1"], "head": "Still", "span": "yet"}])
        got = claims(res)
        self.assertLess(got['(straight (unresolved "the trench"))'], 0.1)
        self.assertEqual(got['(still (not (straight (unresolved "the trench"))))'], K.PLAIN)
        self.assertEqual(res["kept"], [])
        res = lowered("Ottoline does not reply again.", [ott, reply, {"t": "particle", "id": "p1", "event": "@v1", "head": "Again", "span": "again"}, no])
        got = claims(res)
        self.assertLess(got["(exists ($e) (and (reply $e) (agent $e ottoline-1) (again $e)))"], 0.1)
        self.assertFalse(any(t.startswith("(again (not") for t in got))

    def test_only_before_a_count_is_a_focus_word_of_ours_too(self):
        """"Only four herons flew.": the count's own word on the event, ``(only-count $e …)``, marked as ours like
        ``only``, and nothing kept back."""
        res = lowered("Only four herons flew.", [
            {"t": "group", "id": "g1", "class": "heron", "count": 4, "span": "four herons"},
            {"t": "motion", "id": "m1", "verb": "fly", "mover": "@g1", "tense": "past", "span": "four herons flew"},
            {"t": "focus", "id": "f1", "head": "OnlyCount", "filler": "@g1", "event": "@m1", "surface": "only", "span": "Only"}])
        self.assertEqual(claims(res), {
            f"(exists ($e) (and (fly $e) (agent $e (quantity 4 heron)) (only-count $e (quantity 4 heron)) {PAST}))": K.PLAIN})
        self.assertEqual((res["kept"], res["not_carried"]), ([], []))
        self.assertEqual([d["own_heads"] for d in res["detail"]], [["only-count"]])

    def test_a_question_is_the_asking_and_what_is_asked_a_bound_variable(self):
        """Whoever or whatever is asked for is a variable the asking binds — in an argument's place for a person or a
        thing, in the PREDICATE's place for a kind (what is he, what did she do, what is he to her)."""
        loft = {"t": "witness", "id": "x1", "class": "loft", "definite": True, "span": "the loft"}
        what = {"t": "wh", "id": "w1", "word": "what", "span": "What"}

        def asked(text, *instances):
            res = lowered(text + "?", [*instances, {"t": "question", "id": "a1", "span": text + "?"}])
            self.assertEqual((res["kept"], res["not_carried"]), ([], []), text)
            (term, strength), = claims(res).items()
            self.assertEqual(strength, K.PLAIN, text)
            self.assertNotIn("sk-", term, text)                   # no symbol of ours stands where the asked word was
            return term

        swept = f'(patient $e (unresolved "the loft")) {PAST}'
        self.assertEqual(asked("Did Yusra sweep the loft", name("n1", "Yusra"), loft,
                               {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "past",
                                "span": "Did Yusra sweep the loft"}),
                         f"(asks narrator (exists ($e) (and (sweep $e) (agent $e yusra-1) {swept})))")
        self.assertEqual(asked("Who swept the loft", {"t": "wh", "id": "w1", "word": "who", "span": "Who"}, loft,
                               {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@w1", "patient": "@x1", "tense": "past",
                                "span": "Who swept the loft"}),
                         f"(asks narrator (exists ($e $q) (and (sweep $e) (agent $e $q) {swept})))")
        self.assertEqual(asked("What did Yusra do", what, name("n1", "Yusra"),
                               {"t": "activity", "id": "v1", "verb": "@w1", "actor": "@n1", "tense": "past", "span": "What did Yusra do"}),
                         f"(asks narrator (exists ($e $q) (and ($q $e) (agent $e yusra-1) {PAST})))")
        self.assertEqual(asked("What is Lamine", what, name("n1", "Lamine"),
                               {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "@w1", "form": "noun", "tense": "present",
                                "span": "What is Lamine"}),
                         "(asks narrator (exists ($q) ($q lamine-1)))")
        self.assertEqual(asked("What is Lamine to Yusra", what, name("n1", "Lamine"), name("n2", "Yusra"),
                               {"t": "stative-relation", "id": "p1", "relation": "@w1", "subject": "@n1", "object": "@n2",
                                "preposition": "to", "tense": "present", "span": "What is Lamine to Yusra"}),
                         "(asks narrator (exists ($e $q) (and ($q $e) (bearer $e lamine-1) (theme $e yusra-1))))")

    def test_a_role_name_of_the_notation_is_never_written_as_a_kind(self):
        res = lowered("Potters are patient.", [
            {"t": "class-statement", "id": "k1", "subject": "potter", "predicate": "patient", "form": "adjective", "definitional": False,
             "tense": "present", "span": "Potters are patient"}])
        self.assertEqual(res["proposals"], [])
        self.assertIn("is a role name in the claim notation", res["kept"][0]["why"])

    def test_the_utterance_time_needs_its_offset(self):
        with self.assertRaises(ValueError):
            K.proposals({"id": "t", "instances": [name("n1", "Yusra")]}, CATALOG, speaker="narrator", utterance_time="2026-12-02T09:00:00")


# "Femke walked instead of taking the ferry." — the improvise mode's own example: a template of the reply's own
INSTEAD = {"id": "replaced-action", "kind": "attachment", "title": "the event happens in place of another action, which does not happen",
           "slots": {"event": "event", "replaced": "clauses"}, "attaches": "event", "renders": ["(InsteadOf {event} {replaced})"]}
FEMKE = {"id": "t", "text": "Femke walked instead of taking the ferry.", "templates": [INSTEAD], "instances": [
    name("n1", "Femke"), {"t": "witness", "id": "x1", "class": "ferry", "definite": True, "span": "the ferry"},
    {"t": "activity", "id": "v1", "verb": "walk", "actor": "@n1", "tense": "past", "span": "Femke walked"},
    {"t": "activity", "id": "v2", "verb": "take", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "taking the ferry"},
    {"t": "replaced-action", "id": "a1", "event": "@v1", "replaced": ["@v2"], "span": "instead of taking the ferry"}]}


class AParseMadeInTheImproviseMode(unittest.TestCase):
    def read(self, item, **kw):
        return K.proposals(item, speaker="narrator", utterance_time=AT, **kw)

    def test_its_own_templates_are_read_and_a_head_with_no_form_goes_out_under_its_own_name(self):
        res = self.read(FEMKE, mode="improvise")
        self.assertEqual(claims(res), {
            "(exists ($e) (and (walk $e) (agent $e femke-1) (instead-of $e (exists ($e2) (and (take $e2) (agent $e2 femke-1) "
            f'(patient $e2 (unresolved "the ferry"))))) {PAST}))': K.PLAIN})
        self.assertEqual((res["kept"], res["left_out"]), ([], []))
        (walking,) = [d for d in res["detail"] if "a1_insteadof" in d["records"]]
        self.assertEqual(walking["own_heads"], ["instead-of"])            # marked: no form of that notation
        self.assertEqual(self.read({**FEMKE, "mode": "improvise"})["proposals"], res["proposals"])   # the item may say the mode

    def test_in_the_default_mode_the_same_head_is_kept_with_its_claim_as_ever(self):
        from tmpl import imagine as IM                       # noqa: PLC0415
        res = K.proposals(FEMKE, IM.catalog_for(FEMKE, CATALOG)[0], speaker="narrator", utterance_time=AT)
        self.assertEqual(claims(res), {})
        self.assertEqual({k["why"] for k in res["kept"]}, {"no form yet for InsteadOf"})
        self.assertNotIn("left_out", res)
        with self.assertRaises(E.EmitError):                 # and without the reply's templates it is no parse of the catalog's
            K.proposals(FEMKE, speaker="narrator", utterance_time=AT)

    def test_an_event_a_denial_holds_named_from_outside_it_is_written_there_as_what_it_is(self):
        """A link of the reply's own to the event of a DENIED clause: the denial stays a claim of its own, and the link
        says its head of the event's clause — never one claim with the event bound outside its denial."""
        link = {"id": "all-the-more", "kind": "link", "title": "what the first clause says holds all the more of a further action",
                "slots": {"main": "event", "further": "clauses"}, "renders": ["(AllTheMore {main} {further})"]}
        hatch = {"t": "witness", "id": "x1", "class": "hatch", "definite": True, "span": "the hatch"}
        item = {"id": "t", "text": "Corvin could not open the hatch, never mind mend it.", "templates": [link], "instances": [
            name("n1", "Corvin"), hatch, {"t": "mention", "id": "m1", "word": "it", "span": "it"},
            {"t": "activity", "id": "v1", "verb": "open", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Corvin could not open the hatch"},
            {"t": "activity", "id": "v2", "verb": "mend", "actor": "@n1", "patient": "@m1", "tense": "present", "span": "mend it"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Can", "surface": "could", "span": "could"},
            {"t": "negation", "id": "s2", "over": ["@s1"], "span": "not"},
            {"t": "all-the-more", "id": "k1", "main": "@v1", "further": ["@v2"], "span": "never mind mend it"},
            {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain", "span": ["the hatch", "it"]}]}
        res = self.read(item, mode="improvise")
        opened = f'(exists ($e) (and (open $e) (agent $e corvin-1) (patient $e (unresolved "the hatch")) {PAST}))'
        mended = '(exists ($e2) (and (mend $e2) (agent $e2 corvin-1) (patient $e2 (unresolved "the hatch"))))'
        got = claims(res)
        self.assertEqual(got[f"(can {opened})"], K.firmness(0.0))                       # the denial, a claim of its own
        self.assertEqual(got[f"(all-the-more {opened} {mended})"], K.PLAIN)
        self.assertEqual(len([t for t in got if not t.startswith("(called ")]), 2)
        self.assertEqual(res["kept"], [])
        (linked,) = [d for d in res["detail"] if "k1_allthemore" in d["records"]]
        self.assertEqual(linked["records"], ["k1_allthemore"])
        self.assertIn("is written here as what it is", " ".join(linked["notes"]))
        self.assertNotIn("(not (can (and", " ".join(got))                               # never the event bound outside its denial

    def test_a_named_event_whose_denial_shares_more_with_the_claim_is_kept(self):
        link = {"id": "all-the-more", "kind": "link", "title": "what the first clause says holds all the more of a further action",
                "slots": {"main": "event", "further": "clauses"}, "renders": ["(AllTheMore {main} {further})"]}
        item = {"id": "t", "text": "Corvin could not open a hatch, never mind mend one.", "templates": [link], "instances": [
            name("n1", "Corvin"), {"t": "witness", "id": "x1", "class": "hatch", "span": "a hatch"},
            {"t": "activity", "id": "v1", "verb": "open", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Corvin could not open a hatch"},
            {"t": "activity", "id": "v2", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "mend one"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Can", "surface": "could", "span": "could"},
            {"t": "negation", "id": "s2", "over": ["@s1"], "span": "not"},
            {"t": "all-the-more", "id": "k1", "main": "@v1", "further": ["@v2"], "span": "never mind mend one"}]}
        res = self.read(item, mode="improvise")
        self.assertEqual([t for t in claims(res) if not t.startswith("(called ")], [])
        self.assertTrue(all("the two share more" in k["why"] for k in res["kept"]), res["kept"])
        self.assertIn("k1_allthemore", [k["record"] for k in res["kept"]])

    def test_a_question_is_one_asking_and_is_never_split_so(self):
        """Why did … not …? — the reason is asked of a denied event: nothing of it is asked alone."""
        (why,) = [ex for ex in CATALOG["wh"]["examples"]["held_out"] if ex.get("text") == "Why did Lamine not sing?"]
        res = lowered(why["text"], why["instances"])
        self.assertEqual(claims(res), {})
        self.assertEqual(sorted(k["record"] for k in res["kept"]), ["s1_not", "w1_because"])

    def test_a_head_said_of_no_event_is_a_term_of_its_own(self):
        either = {"id": "one-or-other", "kind": "scope", "title": "one or the other of two clauses holds",
                  "slots": {"first": "clauses", "second": "clauses"}, "renders": ["(OneOf {first} {second})"]}
        item = {"id": "t", "text": "Either Ilse rows or Teodor swims.", "templates": [either], "instances": [
            name("n1", "Ilse"), name("n2", "Teodor"),
            {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "present", "span": "Ilse rows"},
            {"t": "activity", "id": "v2", "verb": "swim", "actor": "@n2", "tense": "present", "span": "Teodor swims"},
            {"t": "one-or-other", "id": "s1", "first": ["@v1"], "second": ["@v2"], "span": "Either Ilse rows or Teodor swims"}]}
        res = self.read(item, mode="improvise")
        self.assertEqual(list(claims(res)), ["(one-of (exists ($e) (and (row $e) (agent $e ilse-1))) (exists ($e2) (and (swim $e2) (agent $e2 teodor-1))))"])
        self.assertEqual([d["own_heads"] for d in res["detail"] if d["own_heads"]], [["one-of"]])
        self.assertEqual(res["kept"], [])

    def test_a_claim_never_holds_a_term_of_ours_as_it_stands(self):
        # an own template may write one of our heads in a shape no branch of this module knows: a rule held by a preposition
        held = {"id": "exception", "kind": "scope", "title": "the rule holds but for one", "slots": {"rule": "clauses", "but": "thing"},
                "renders": ["(Except {rule} {but})"]}
        item = {"id": "t", "text": "Weavers hum, except Ilse.", "templates": [held], "instances": [
            {"t": "range", "id": "q1", "class": "weaver", "span": "Weavers"}, name("n1", "Ilse"),
            {"t": "activity", "id": "v1", "verb": "hum", "actor": "@q1", "tense": "present", "span": "Weavers hum"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": "Weavers hum"},
            {"t": "exception", "id": "s1", "rule": ["@r1"], "but": "@n1", "span": "except Ilse"}]}
        res = self.read(item, mode="improvise")                # (a preposition over a clause is a form of ours now)
        self.assertEqual(claims(res), {"(except (forall ($x) (implies (weaver $x) (exists ($e) (and (hum $e) (agent $e $x))))) ilse-1)": K.PLAIN})
        owned = {"id": "owner-of", "kind": "predication", "title": "a clause owned", "slots": {"what": "clauses", "owner": "thing"},
                 "renders": ["(Possession {what} {owner})"]}                # having takes a thing: a clause would stand there as it is
        item = {"id": "t", "text": "Ilse owns that Teodor rows.", "templates": [owned], "instances": [
            name("n1", "Ilse"), name("n2", "Teodor"), {"t": "activity", "id": "v1", "verb": "row", "actor": "@n2", "tense": "present", "span": "Teodor rows"},
            {"t": "owner-of", "id": "s1", "what": ["@v1"], "owner": "@n1", "span": "Ilse owns that Teodor rows"}]}
        res = self.read(item, mode="improvise")
        self.assertEqual(claims(res), {})
        self.assertEqual({k["why"] for k in res["kept"]}, {"part of this claim has no form: a term of ours would stand in it as it is"})
        one = {"id": "one-of", "kind": "scope", "title": "an alternative", "slots": {"both": "clauses"}, "renders": ["(Or {both})"]}
        item = {"id": "t", "text": "Ilse rows or swims.", "templates": [one], "instances": [
            name("n1", "Ilse"), {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "present", "span": "Ilse rows"},
            {"t": "activity", "id": "v2", "verb": "swim", "actor": "@n1", "tense": "present", "span": "swims"},
            {"t": "one-of", "id": "s1", "both": ["@v1", "@v2"], "span": "Ilse rows or swims"}]}
        res = self.read(item, mode="improvise")                # (Or (And …)): one part — no alternative in that notation
        self.assertEqual(claims(res), {})
        self.assertEqual({k["why"] for k in res["kept"]}, {"Or over one part has no form"})

    def test_what_the_emitter_cannot_write_is_left_out_and_the_rest_is_claimed(self):
        hung = {**FEMKE, "instances": FEMKE["instances"] + [{"t": "aside", "id": "z1", "about": "@x1", "span": "of all things"}]}
        res = self.read(hung, mode="improvise")
        self.assertEqual([(x["kind"], x["ids"]) for x in res["left_out"]], [("claim", ["z1"])])
        self.assertEqual(len(claims(res)), 1)


def why(res: dict) -> set:
    return {k["why"] for k in res["kept"]}


class MoreForms(unittest.TestCase):
    """A narrowed event class, a plural with no count, a noun predicate's of-phrase, a state an event names, a clause
    that is liked, a share: what these are written as, and what beside them still has no form."""
    ILSE = name("n1", "Ilse")
    LANTERNS = {"t": "group", "id": "g1", "class": "lantern", "span": "lanterns"}
    NOTE = "a plural with no count (g1) is bound as something of its kind: how many is not carried"

    def sold(self, text, group, *more):
        return lowered(text, [self.ILSE, group, {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@g1", "tense": "past",
                                                 "span": text.rstrip(".")}, *more])

    def test_an_events_narrowed_class_is_the_noun_and_what_narrows_it(self):
        def attended(text, **narrowed):
            return lowered(text, [self.ILSE, {"t": "witness", "id": "x1", "class": "rehearsal", "eventive": True, "span": text.split("attended ")[1].rstrip("."), **narrowed},
                                  {"t": "activity", "id": "v1", "verb": "attend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": text.rstrip(".")}])
        rest = f'(attend $e2) (agent $e2 ilse-1) (patient $e2 $e) (time $e2 (prior-to "{AT}"))'
        res = attended("Ilse attended a morning rehearsal.", mods=["morning"])
        self.assertEqual(claims(res), {f"(exists ($e $e2) (and (rehearsal $e) (morning-rehearsal $e) {rest}))": K.PLAIN})
        self.assertEqual((res["kept"], res["detail"][-1]["own_heads"]), ([], ["noun-compound"]))     # the compound is ours, and marked
        res = attended("Ilse attended a long rehearsal.", props=["long"])
        self.assertEqual(claims(res), {f"(exists ($e $e2) (and (rehearsal $e) (long $e) {rest}))": K.PLAIN})
        self.assertEqual(res["kept"], [])

    def test_a_plural_with_no_count_is_bound_like_one_thing_of_its_kind(self):
        res = self.sold("Ilse sold lanterns.", self.LANTERNS)
        self.assertEqual(claims(res), {f"(exists ($e $a) (and (sell $e) (agent $e ilse-1) (theme $e $a) {PAST} (lantern $a)))": K.PLAIN})
        self.assertEqual((res["kept"], res["folded"], res["not_carried"]), ([], [], []))             # its kind is IN the claim
        self.assertEqual(res["detail"][-1]["notes"], [self.NOTE])                                    # and nothing says how many
        res = self.sold("Ilse sold paper lanterns.", dict(self.LANTERNS, mods=["paper"], span="paper lanterns"))
        self.assertEqual(claims(res), {f"(exists ($e $a) (and (sell $e) (agent $e ilse-1) (theme $e $a) {PAST} (lantern $a) (paper-lantern $a)))": K.PLAIN})

    def test_what_shares_such_a_plural_is_one_claim_and_a_scope_holds_it_inside(self):
        res = lowered("Ilse made and sold lanterns.", [
            self.ILSE, self.LANTERNS, {"t": "creation", "id": "e1", "verb": "make", "creator": "@n1", "product": "@g1", "tense": "past", "span": "Ilse made"},
            {"t": "transfer", "id": "e2", "verb": "sell", "giver": "@n1", "object": "@g1", "tense": "past", "span": "sold lanterns"}])
        self.assertEqual(claims(res), {
            f"(exists ($e $e2 $a) (and (make $e) (agent $e ilse-1) (patient $e $a) {PAST} (sell $e2) (agent $e2 ilse-1) (theme $e2 $a) "
            f'(time $e2 (prior-to "{AT}")) (lantern $a)))': K.PLAIN})
        res = lowered("Lanterns hung outside and Teodor counted them.", [
            name("n1", "Teodor"), dict(self.LANTERNS, span="Lanterns"),
            {"t": "activity", "id": "v1", "verb": "hang", "actor": "@g1", "tense": "past", "span": "Lanterns hung outside"},
            {"t": "mention", "id": "m1", "word": "them", "span": "them"},
            {"t": "activity", "id": "v2", "verb": "count", "actor": "@n1", "patient": "@m1", "tense": "past", "span": "Teodor counted them"},
            {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@g1", "certainty": "certain"}])
        self.assertEqual(len(claims(res)), 1)                                                        # the pronoun is that plural
        self.assertIn("(agent $e $a)", list(claims(res))[0])
        self.assertIn("(patient $e2 $a)", list(claims(res))[0])
        res = self.sold("Ilse did not sell lanterns.", self.LANTERNS, {"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not"})
        self.assertEqual(claims(res), {f"(exists ($e $a) (and (sell $e) (agent $e ilse-1) (theme $e $a) {PAST} (lantern $a)))": 0.07})   # no lantern at all
        res = lowered("Every potter sells lanterns.", [
            {"t": "range", "id": "q1", "class": "potter", "quantifier": "every", "span": "Every potter"}, self.LANTERNS,
            {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@q1", "object": "@g1", "tense": "present", "span": "Every potter sells lanterns"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"], "span": "Every potter sells lanterns"}])
        self.assertEqual(claims(res), {"(forall ($x) (implies (potter $x) (exists ($e $a) (and (sell $e) (agent $e $x) (theme $e $a) (lantern $a)))))": K.PLAIN})

    def test_a_count_as_a_range_or_of_a_described_plural(self):
        res = self.sold("Ilse sold four to six lanterns.", dict(self.LANTERNS, count_min=4, count_max=6, span="four to six lanterns"))
        self.assertEqual(claims(res), {f"(exists ($e) (and (sell $e) (agent $e ilse-1) (theme $e (quantity (range 4 6) lantern)) {PAST}))": K.PLAIN})
        self.assertEqual(res["detail"][-1]["own_heads"], ["range"])
        res = lowered("Ilse sold lanterns to a patient.", [self.ILSE, self.LANTERNS, {"t": "witness", "id": "x1", "class": "patient", "span": "a patient"},
            {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "recipient": "@x1", "object": "@g1", "tense": "past", "span": "Ilse sold lanterns to a patient"}])
        self.assertEqual(claims(res), {})                                                              # a kind named as a role is refused there:
        self.assertIn("(GroupOf sk_group_1 lantern)", [k["term"] for k in res["kept"]])               # the plural's record, as the parse has it
        res = self.sold("Ilse sold three paper lanterns.", dict(self.LANTERNS, count=3, mods=["paper"], span="three paper lanterns"))
        paper = "(and (lantern $y) (paper-lantern $y))"            # the kind its count counts: a kind variable it defines
        self.assertEqual(claims(res), {f"(exists ($e $k) (and (sell $e) (agent $e ilse-1) (theme $e (quantity 3 $k)) {PAST} "
                                       f"(forall ($y) (implies ($k $y) {paper})) (forall ($y) (implies {paper} ($k $y)))))": K.PLAIN})

    def test_a_noun_predicates_of_phrase_is_said_of_its_subject(self):
        square = {"t": "witness", "id": "x1", "class": "square", "definite": True, "span": "The square"}

        def maze(text, *more):
            return lowered(text, [square, {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "maze", "form": "noun", "tense": "past",
                                           "span": "The square was a maze"}, *more])
        res = maze("The square was a maze of stalls.", {"t": "group", "id": "g1", "class": "stall", "span": "stalls"},
                   {"t": "oblique", "id": "a1", "event": "@c1", "head": "Of", "object": "@g1", "span": "of stalls"})
        self.assertEqual(claims(res), {
            '(exists ($a) (and (truth-scope (and (maze (unresolved "the square")) (of (unresolved "the square") $a)) '
            f'(interval (unresolved) (prior-to "{AT}"))) (stall $a)))': K.PLAIN})
        self.assertEqual(res["kept"], [])
        was = f'(interval (unresolved) (prior-to "{AT}"))'           # any other phrase on the state is said of what holds
        res = maze("The square was a maze for Ilse.", self.ILSE, {"t": "oblique", "id": "a1", "event": "@c1", "head": "For", "object": "@n1", "span": "for Ilse"})
        self.assertEqual(claims(res), {f'(and (truth-scope (maze (unresolved "the square")) {was}) (for (maze (unresolved "the square")) ilse-1))': K.PLAIN})
        res = lowered("The barrel was full of rain.", [
            {"t": "witness", "id": "x1", "class": "barrel", "definite": True, "span": "The barrel"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "full", "form": "adjective", "tense": "past", "span": "The barrel was full"},
            {"t": "oblique", "id": "a1", "event": "@c1", "head": "Of", "object": "rain", "span": "of rain"}])     # full OF rain: not the barrel's
        self.assertEqual(claims(res), {f'(and (truth-scope (full (unresolved "the barrel")) {was}) (of (full (unresolved "the barrel")) rain))': K.PLAIN})

    KILN = {"t": "witness", "id": "x1", "class": "kiln", "definite": True, "span": "the kiln"}
    HOT = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "hot", "form": "adjective", "tense": "past", "span": "the kiln was hot"}
    WHILE = {"t": "time-relation", "id": "r1", "event": "@v1", "reference": "@c1", "head": "During", "word": "while", "span": "while"}
    SANG = f'(exists ($e) (and (sing $e) (agent $e ilse-1) (during $e (hot (unresolved "the kiln"))) {PAST}))'
    WAS_HOT = f'(truth-scope (hot (unresolved "the kiln")) (interval (unresolved) (prior-to "{AT}")))'

    def sang(self, text, *more, state=None):
        return lowered(text, [self.ILSE, self.KILN, state or self.HOT,
                              {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "span": text.split(" while")[0]}, self.WHILE, *more])

    def test_a_state_an_event_names_keeps_its_claim_and_stands_there_as_what_holds(self):
        res = self.sang("Ilse sang while the kiln was hot.")
        self.assertEqual(claims(res), {self.WAS_HOT: K.PLAIN, self.SANG: K.PLAIN})                   # two claims, as the text states two
        self.assertEqual(res["kept"], [])
        self.assertEqual([d["own_roles"] for d in res["detail"]][-1], ["during"])
        res = lowered("Ottoline saw the lantern lit.", [
            name("n1", "Ottoline"), {"t": "witness", "id": "x1", "class": "lantern", "definite": True, "span": "the lantern"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "lit", "form": "adjective", "tense": "past", "span": "the lantern lit"},
            {"t": "perception", "id": "p1", "verb": "see", "perceiver": "@n1", "event": "@c1", "tense": "past", "span": "Ottoline saw the lantern lit"}])
        self.assertEqual(claims(res), {
            f'(truth-scope (lit (unresolved "the lantern")) (interval (unresolved) (prior-to "{AT}")))': K.PLAIN,
            f'(exists ($e) (and (see $e) (experiencer $e ottoline-1) (stimulus $e (lit (unresolved "the lantern"))) {PAST}))': K.PLAIN})

    def test_under_a_denial_the_state_is_still_stated_and_the_denied_claim_quotes_its_words(self):
        res = self.sang("Ilse did not sing while the kiln was hot.", {"t": "negation", "id": "s1", "over": ["@v1"], "span": "did not"})
        self.assertEqual(claims(res), {self.WAS_HOT: K.PLAIN, self.SANG: 0.07})
        (denied,) = [p for p in res["proposals"] if p["term"] == self.SANG]
        self.assertEqual(denied["parsed_region"], ["Ilse did not sing", "the kiln was hot"])

    def test_a_state_that_binds_something_or_holds_twice_is_read_where_it_is_named(self):
        """A lantern the claim itself brings in is bound ONCE, around the seeing and the being lit — which lantern is
        not lost; a graded state is all that holds in it, the property and its degree."""
        was = f'(interval (unresolved) (prior-to "{AT}"))'
        res = lowered("Ottoline saw a lantern lit.", [
            name("n1", "Ottoline"), {"t": "witness", "id": "x1", "class": "lantern", "span": "a lantern"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "lit", "form": "adjective", "tense": "past", "span": "a lantern lit"},
            {"t": "perception", "id": "p1", "verb": "see", "perceiver": "@n1", "event": "@c1", "tense": "past", "span": "Ottoline saw a lantern lit"}])
        self.assertEqual((claims(res), res["kept"]), ({
            f"(exists ($e $a) (and (see $e) (experiencer $e ottoline-1) (stimulus $e (lit $a)) {PAST} (lantern $a) (truth-scope (lit $a) {was})))": K.PLAIN}, []))
        very = {"t": "degree", "id": "c1", "bearer": "@x1", "scale": "hot", "level": "very", "tense": "past", "span": "the kiln was very hot"}
        res = self.sang("Ilse sang while the kiln was very hot.", state=very)
        hot = '(hot (unresolved "the kiln"))'
        self.assertEqual((claims(res), res["kept"]), ({
            f"(and (truth-scope {hot} {was}) (truth-scope (very {hot}) {was}))": K.PLAIN,                      # the state keeps its claim …
            f"(exists ($e) (and (sing $e) (agent $e ilse-1) (during $e (and {hot} (very {hot}))) {PAST}))": K.PLAIN}, []))   # … and is read as both
        res = lowered("Only the kiln is hot.", [self.KILN, dict(self.HOT, tense="present", span="the kiln is hot"),
                                                {"t": "focus", "id": "f1", "head": "Only", "filler": "@x1", "event": "@c1", "surface": "only", "span": "Only"}])
        self.assertEqual(claims(res), {'(and (hot (unresolved "the kiln")) (only (hot (unresolved "the kiln")) (unresolved "the kiln")))': K.PLAIN})

    def test_a_state_with_a_degree_word_and_a_time_is_written_as_it_was(self):
        res = lowered("The cellar was very damp yesterday.", [
            {"t": "witness", "id": "x1", "class": "cellar", "definite": True, "span": "The cellar"},
            {"t": "degree", "id": "d1", "bearer": "@x1", "scale": "damp", "level": "very", "tense": "past", "span": "The cellar was very damp"},
            {"t": "time", "id": "t1", "event": "@d1", "deictic": "yesterday", "anchor": "@now", "span": "yesterday"}])
        day = '(interval "2026-12-01T00:00:00+08:00" "2026-12-01T23:59:59+08:00")'
        self.assertEqual(claims(res), {f'(and (truth-scope (damp (unresolved "the cellar")) {day}) (truth-scope (very (damp (unresolved "the cellar"))) {day}))': K.PLAIN})

    def test_a_clause_that_is_liked_fills_the_stimulus(self):
        res = lowered("Ottoline enjoys mending nets.", [
            name("n1", "Ottoline"), {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "net", "tense": "present", "span": "mending nets"},
            {"t": "psych", "id": "p1", "verb": "enjoy", "experiencer": "@n1", "complement": ["@v1"], "tense": "present", "span": "Ottoline enjoys mending nets"}])
        self.assertEqual(claims(res), {
            "(exists ($e) (and (enjoy $e) (experiencer $e ottoline-1) (stimulus $e (exists ($e2) (and (mend $e2) (agent $e2 ottoline-1) (patient $e2 net))))))": K.PLAIN})
        self.assertEqual((res["kept"], res["detail"][-1]["own_roles"]), ([], ["experiencer", "stimulus"]))    # both roles are ours, and marked
        self.assertEqual(K.CLAUSE_ROLES, {"Theme": "content", "Stimulus": "stimulus"})                # under any other role a clause has no form

    def test_a_nouns_content_clause_and_the_act_a_gerund_names_are_a_thing_and_a_clause(self):
        """No preposition stands between the thing and its clause, so the head's own word does, marked as ours — the
        form a preposition over a thing and a clause already has (a plan to mend the mill). The clause is what the
        claim or the act IS: it is content there, and stated on its own only when the noun presupposes it."""
        gate = {"t": "witness", "id": "x2", "class": "gate", "definite": True, "span": "the gate"}
        mended = f'(exists ($e) (and (mend $e) (agent $e bram-1) (patient $e (unresolved "the gate")) {PAST}))'
        res = lowered("Teodor rejected the claim that Bram mended the gate.", [
            name("n1", "Teodor"), name("n2", "Bram"), {"t": "witness", "id": "x1", "class": "claim", "definite": True, "span": "the claim"}, gate,
            {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n2", "patient": "@x2", "tense": "past", "span": "Bram mended the gate"},
            {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "That", "complement": ["@v1"], "span": "that Bram mended the gate"},
            {"t": "activity", "id": "v2", "verb": "reject", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Teodor rejected the claim"}])
        self.assertEqual(claims(res), {
            f'(that (unresolved "the claim") {mended})': K.PLAIN,
            f'(exists ($e) (and (reject $e) (agent $e teodor-1) (patient $e (unresolved "the claim")) {PAST}))': K.PLAIN})
        self.assertNotIn(mended, claims(res))                         # nobody states the mending
        self.assertEqual((res["kept"], [d["own_heads"] for d in res["detail"] if d["own_heads"]]), ([], [["that"]]))
        open_ = f'(truth-scope (open (unresolved "the gate")) (interval (unresolved) (prior-to "{AT}")))'
        res = lowered("The discovery that the gate was open upset Teodor.", [
            name("n1", "Teodor"), {"t": "witness", "id": "x1", "class": "discovery", "definite": True, "span": "The discovery"}, gate,
            {"t": "copular", "id": "c1", "subject": "@x2", "predicate": "open", "form": "adjective", "tense": "past", "span": "the gate was open"},
            {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "That", "complement": ["@c1"], "factive": True, "span": "that the gate was open"},
            {"t": "psych", "id": "p1", "verb": "upset", "experiencer": "@n1", "stimulus": "@x1", "tense": "past",
             "span": "The discovery that the gate was open upset Teodor"}])
        self.assertEqual(res["kept"], [])
        self.assertEqual(claims(res)[f'(that (unresolved "the discovery") {open_})'], K.PLAIN)
        self.assertEqual(claims(res)[open_], K.PLAIN)                 # a noun that presupposes its clause: stated as well
        res = lowered("Painting the gate protected the shed.", [
            {"t": "act", "id": "x1", "clause": ["@v1"], "span": "Painting the gate"}, gate,
            {"t": "witness", "id": "x3", "class": "shed", "definite": True, "span": "the shed"},
            {"t": "activity", "id": "v1", "verb": "paint", "patient": "@x2", "tense": "present", "span": "Painting the gate"},
            {"t": "activity", "id": "v2", "verb": "protect", "actor": "@x1", "patient": "@x3", "tense": "past", "span": "Painting the gate protected the shed"}])
        self.assertEqual(claims(res), {
            '(act (unresolved "painting the gate") (exists ($e) (and (paint $e) (patient $e (unresolved "the gate")))))': K.PLAIN,
            f'(exists ($e) (and (protect $e) (agent $e (unresolved "painting the gate")) (patient $e (unresolved "the shed")) {PAST}))': K.PLAIN})
        self.assertEqual((res["kept"], [d["own_heads"] for d in res["detail"] if d["own_heads"]]), ([], [["act"]]))
        self.assertEqual(K.CONTENT_OF, {"That", "Act"})

    def test_a_yes_no_question_someone_asks_or_holds_is_never_its_clause_stated(self):
        """An asking of which the text says no more than who asked is that notation's own form, as a question of the
        text's own is; with an addressee, under a denial or with another verb the event or the attitude keeps its
        form and what is asked about is OURS in the content's place. No claim ever states the clause — after know
        too, where a that-clause would be stated."""
        ferret = {"t": "witness", "id": "x1", "class": "ferret", "definite": True, "span": "the ferret"}
        res = lowered("Teodor asked if the ferret had escaped.", [
            name("n1", "Teodor"), ferret,
            {"t": "motion", "id": "m1", "verb": "escape", "mover": "@x1", "tense": "past", "aspect": "perfect", "span": "the ferret had escaped"},
            {"t": "communication", "id": "c1", "verb": "ask", "speaker": "@n1", "question": ["@m1"], "tense": "past",
             "span": "Teodor asked if the ferret had escaped"}])
        self.assertEqual(claims(res), {
            f'(asks teodor-1 (exists ($e) (and (escape $e) (agent $e (unresolved "the ferret")) {PAST})))': K.PLAIN})
        self.assertEqual(res["kept"], [])
        mill = {"t": "witness", "id": "x1", "class": "mill", "definite": True, "span": "the mill"}
        asking = [name("n1", "Ottoline"), name("n2", "Lamine"), mill,
                  {"t": "copular", "id": "k1", "subject": "@x1", "predicate": "open", "form": "adjective", "tense": "past", "span": "the mill was open"},
                  {"t": "communication", "id": "c1", "verb": "ask", "speaker": "@n1", "addressee": "@n2", "question": ["@k1"], "tense": "past",
                   "span": "Ottoline asked Lamine whether the mill was open"}]
        was_open = f'(truth-scope (open (unresolved "the mill")) (interval (unresolved) (prior-to "{AT}")))'
        term = f"(exists ($e) (and (ask $e) (agent $e ottoline-1) (recipient $e lamine-1) (content $e (whether {was_open})) {PAST}))"
        res = lowered("Ottoline asked Lamine whether the mill was open.", asking)
        self.assertEqual((claims(res), res["kept"], res["detail"][-1]["own_heads"]), ({term: K.PLAIN}, [], ["whether"]))
        res = lowered("Ottoline did not ask Lamine whether the mill was open.", asking + [{"t": "negation", "id": "s1", "over": ["@c1"], "span": "did not"}])
        self.assertEqual((list(claims(res)), res["kept"]), ([term], []))
        self.assertLess(claims(res)[term], 0.5)
        res = lowered("Yusra knows whether the gate is open.", [
            name("n1", "Yusra"), {"t": "witness", "id": "x1", "class": "gate", "definite": True, "span": "the gate"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "open", "form": "adjective", "tense": "present", "span": "the gate is open"},
            {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "question": ["@c1"], "factive": True, "tense": "present",
             "span": "Yusra knows whether the gate is open"}])
        self.assertEqual(claims(res), {'(know yusra-1 (whether (open (unresolved "the gate"))))': K.PLAIN})   # and the gate's being open nowhere
        self.assertEqual((res["kept"], res["detail"][-1]["own_heads"]), ([], ["attitude-word", "whether"]))

    def test_a_wh_question_someone_asks_or_holds_binds_its_asked_word(self):
        """The bare asking is that notation's own form, the asked word bound beside what the clause binds — as in a
        question of the text's own, the asker in the narrator's place. With another verb, an addressee or a denial,
        what is asked is OURS in the content's place, (question ($q) P): the asked word is bound there, outside a
        denial inside the question, and the unit of an asked amount beside the amount."""
        barn = {"t": "witness", "id": "x1", "class": "barn", "definite": True, "span": "the barn"}
        who = {"t": "wh", "id": "w1", "word": "who", "span": "who"}
        mend = {"t": "activity", "id": "v1", "verb": "mend", "actor": "@w1", "patient": "@x1", "tense": "past", "span": "who mended the barn"}
        mended = f'(exists ($e) (and (mend $e) (agent $e $q) (patient $e (unresolved "the barn")) {PAST}))'
        res = lowered("Yusra asked who mended the barn.", [
            name("n1", "Yusra"), barn, who, mend,
            {"t": "communication", "id": "c1", "verb": "ask", "speaker": "@n1", "question": ["@v1"], "tense": "past",
             "span": "Yusra asked who mended the barn"}])
        self.assertEqual(claims(res), {
            f'(asks yusra-1 (exists ($e $q) (and (mend $e) (agent $e $q) (patient $e (unresolved "the barn")) {PAST})))': K.PLAIN})
        self.assertEqual(res["kept"], [])
        knowing = [name("n1", "Corvin"), barn, who, mend,
                   {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "question": ["@v1"], "factive": True, "tense": "present",
                    "span": "Corvin knows who mended the barn"}]
        term = f"(know corvin-1 (question ($q) {mended}))"
        res = lowered("Corvin knows who mended the barn.", knowing)
        self.assertEqual((claims(res), res["kept"], res["detail"][-1]["own_heads"]), ({term: K.PLAIN}, [], ["attitude-word", "question"]))
        res = lowered("Corvin does not know who mended the barn.", knowing + [{"t": "negation", "id": "s1", "over": ["@a1"], "span": "does not"}])
        self.assertEqual((list(claims(res)), res["kept"]), ([term], []))
        self.assertLess(claims(res)[term], 0.5)
        res = lowered("Teodor knows which heron did not fly.", [
            name("n1", "Teodor"), {"t": "wh", "id": "w1", "word": "which", "class": "heron", "span": "which heron"},
            {"t": "motion", "id": "m1", "verb": "fly", "mover": "@w1", "tense": "past", "span": "which heron did not fly"},
            {"t": "negation", "id": "s1", "over": ["@m1"], "span": "did not"},
            {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "question": ["@s1"], "factive": True, "tense": "present",
             "span": "Teodor knows which heron did not fly"}])
        self.assertEqual(claims(res), {
            f"(know teodor-1 (question ($q) (and (not (exists ($e) (and (fly $e) (agent $e $q) {PAST}))) (heron $q))))": K.PLAIN})
        res = lowered("Yusra knows how long Lamine slept.", [
            name("n1", "Yusra"), name("n2", "Lamine"), {"t": "wh", "id": "w1", "word": "how long", "span": "how long"},
            {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@n2", "tense": "past", "span": "Lamine slept"},
            {"t": "measure", "id": "m1", "event": "@v1", "head": "Measure", "dimension": "duration", "magnitude": "@w1", "unit": "@w1",
             "span": "how long"},
            {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "question": ["@v1"], "factive": True, "tense": "present",
             "span": "Yusra knows how long Lamine slept"}])
        self.assertEqual(claims(res), {
            f"(know yusra-1 (question ($q $q2) (exists ($e) (and (sleep $e) (agent $e lamine-1) (quantity $e (quantity $q $q2)) {PAST}))))": K.PLAIN})

    def test_a_share_is_so_many_percent_of_its_whole(self):
        hives = {"t": "group", "id": "g1", "class": "hive", "definite": True, "span": "the hives"}

        def empty(text, numerator, denominator, whole="@g1"):
            return lowered(text, [*([hives] if whole == "@g1" else []),
                                  {"t": "portion", "id": "g2", "whole": whole, "members": "hive", "numerator": numerator, "denominator": denominator,
                                   "span": text.split(" are")[0]},
                                  {"t": "copular", "id": "c1", "subject": "@g2", "predicate": "empty", "form": "adjective", "tense": "present", "span": text.rstrip(".")}])
        res = empty("Sixty percent of the hives are empty.", 60, 100)
        self.assertEqual(claims(res), {'(empty (quantity (quantity 60 percent) (unresolved "the hives")))': K.PLAIN})
        self.assertEqual(res["kept"], [])
        res = empty("Sixty percent of hives are empty.", 60, 100, whole="hive")                       # the whole a kind the text names by a word
        self.assertEqual(claims(res), {"(empty (quantity (quantity 60 percent) hive))": K.PLAIN})
        res = empty("Two thirds of the hives are empty.", 2, 3)                                        # a fraction of ours
        self.assertEqual(claims(res), {'(empty (quantity (fraction 2 3) (unresolved "the hives")))': K.PLAIN})


class TheRestOfTheForms(unittest.TestCase):
    """A narrowed class in a kind's place; a rule, a might, a focus word inside another clause; what is said of a state;
    modals, norms, evidence; amounts, counts, tags, particles; habits over a when-clause or a class."""
    ILSE, TEODOR, OTTOLINE = name("n1", "Ilse"), name("n3", "Teodor"), name("n2", "Ottoline")
    KILN = {"t": "witness", "id": "x1", "class": "kiln", "definite": True, "span": "The kiln"}
    WAS = f'(interval (unresolved) (prior-to "{AT}"))'

    def one(self, text, instances, **kw):
        res = lowered(text, instances, **kw)
        self.assertEqual(res["kept"], [], text)
        return claims(res), res

    def test_a_narrowed_class_where_a_kind_stands_is_a_kind_variable_it_defines(self):
        got, res = self.one("Ilse bought Ottoline's third lamp.", [self.ILSE, self.OTTOLINE,
            {"t": "witness", "id": "x1", "class": "lamp", "possessor": "@n2", "span": "Ottoline's third lamp"},
            {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "lamp", "class": "lamp", "kind": "ordinal", "rank": 3, "span": "Ottoline's third lamp"},
            {"t": "acquisition", "id": "e1", "verb": "buy", "acquirer": "@n1", "object": "@x1", "tense": "past", "span": "Ilse bought Ottoline's third lamp"}])
        lamps = "(and (lamp $y) (has ottoline-1 $y))"
        self.assertIn(f"(exists ($k) (and (ordinal (lamp-of ottoline-1) 3 $k $k) (forall ($y) (implies ($k $y) {lamps})) "
                      f"(forall ($y) (implies {lamps} ($k $y)))))", got)
        self.assertIn("the definition of a narrowed class", " ".join(x["why"] for x in res["not_carried"]))   # the emitter's own rule
        got, _ = self.one("Ilse mended a Calderwick loom.", [self.ILSE, name("n2", "Calderwick"),
            {"t": "witness", "id": "x1", "class": "loom", "mods": ["@n2"], "span": "a Calderwick loom"},
            {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Ilse mended a Calderwick loom"}])
        self.assertEqual(got, {f"(exists ($e $a) (and (mend $e) (agent $e ilse-1) (patient $e $a) {PAST} (loom $a) (mod $a calderwick-1)))": K.PLAIN})

    def test_a_rule_a_might_and_a_focus_word_inside_another_clause(self):
        got, _ = self.one("Teodor said that every kiln cracks.", [self.TEODOR,
            {"t": "range", "id": "q1", "class": "kiln", "quantifier": "every", "span": "every kiln"},
            {"t": "activity", "id": "v1", "verb": "crack", "actor": "@q1", "tense": "present", "span": "every kiln cracks"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": "every kiln cracks"},
            {"t": "communication", "id": "c1", "verb": "say", "speaker": "@n3", "content": ["@r1"], "tense": "past", "span": "Teodor said"}])
        self.assertEqual(got, {"(says teodor-1 (forall ($x) (implies (kiln $x) (exists ($e) (and (crack $e) (agent $e $x))))))": K.PLAIN})
        got, _ = self.one("Kilns are not ovens.", [
            {"t": "class-statement", "id": "k1", "subject": "kiln", "predicate": "oven", "form": "noun", "definitional": False, "tense": "present", "span": "Kilns are not ovens"},
            {"t": "negation", "id": "s1", "over": ["@k1"], "span": "not"}])
        self.assertEqual(got, {"(forall ($x) (implies (kiln $x) (not (oven $x))))": K.PLAIN})          # no kiln is an oven
        got, _ = self.one("Ilse believes that Teodor might sing.", [self.ILSE, self.TEODOR,
            {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n3", "tense": "present", "span": "Teodor might sing"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Might", "surface": "might", "span": "might"},
            {"t": "attitude", "id": "a1", "verb": "believe", "holder": "@n1", "content": ["@s1"], "factive": False, "tense": "present", "span": "Ilse believes"}])
        self.assertEqual(got, {'(degree ilse-1 (exists ($e) (and (sing $e) (agent $e teodor-1))) (interval 0.5 0.5) (phrase "might"))': K.PLAIN})
        got, _ = self.one("Not even Ilse sang.", [self.ILSE,
            {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "span": "Ilse sang"},
            {"t": "negation", "id": "s1", "over": ["@v1"], "span": "Not"},
            {"t": "focus", "id": "f1", "head": "Even", "filler": "@n1", "event": "@v1", "surface": "even", "span": "even"}])
        self.assertEqual(got, {f"(even (not (exists ($e) (and (sing $e) (agent $e ilse-1) {PAST}))) ilse-1)": K.PLAIN})

    def test_a_former_thing_and_an_asked_owner_are_bound_where_the_claim_is(self):
        got, _ = self.one("A former glazier opened the shed.", [
            {"t": "witness", "id": "x1", "class": "glazier", "former": True, "span": "A former glazier"},
            {"t": "witness", "id": "x2", "class": "shed", "definite": True, "span": "the shed"},
            {"t": "activity", "id": "v1", "verb": "open", "actor": "@x1", "patient": "@x2", "tense": "past", "span": "A former glazier opened the shed"}])
        self.assertEqual(got, {f'(exists ($e $a) (and (open $e) (agent $e $a) (patient $e (unresolved "the shed")) {PAST} '
                               f'(truth-scope (glazier $a) {self.WAS}) (not (glazier $a))))': K.PLAIN})
        got, _ = self.one("Whose lamp did Ilse mend?", [{"t": "wh", "id": "w1", "word": "whose", "span": "Whose"},
            {"t": "witness", "id": "x1", "class": "lamp", "possessor": "@w1", "span": "Whose lamp"}, self.ILSE,
            {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Whose lamp did Ilse mend"},
            {"t": "question", "id": "a1", "span": "Whose lamp did Ilse mend?"}])
        self.assertEqual(got, {f"(asks narrator (exists ($e $q) (and (mend $e) (agent $e ilse-1) (patient $e (lamp-of $q)) {PAST})))": K.PLAIN})

    def test_what_is_said_of_a_state_is_said_of_what_holds(self):
        hot = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "hot", "form": "adjective", "tense": "past", "span": "The kiln was hot"}
        got, _ = self.one("The kiln was hot until 1990.", [self.KILN, hot, {"t": "time", "id": "t1", "year": 1990, "span": "1990"},
            {"t": "time-relation", "id": "r1", "event": "@c1", "reference": "@t1", "head": "End", "word": "until", "span": "until 1990"}])
        self.assertEqual(got, {'(truth-scope (hot (unresolved "the kiln")) (interval (unresolved) "1990-12-31T23:59:59+08:00"))': K.PLAIN})
        got, _ = self.one("Ilse was ill for three days.", [self.ILSE,
            {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "ill", "form": "adjective", "tense": "past", "span": "Ilse was ill"},
            {"t": "measure", "id": "m1", "event": "@c1", "head": "Measure", "dimension": "duration", "magnitude": 3, "unit": "day", "span": "for three days"}])
        self.assertEqual(got, {f"(and (truth-scope (ill ilse-1) {self.WAS}) (equal (duration (ill ilse-1)) (quantity 3 day)))": K.PLAIN})
        got, _ = self.one("The kiln is still hot.", [self.KILN, dict(hot, tense="present", span="The kiln is hot"),
            {"t": "particle", "id": "p1", "event": "@c1", "head": "Still", "span": "still"}])
        self.assertEqual(got, {'(and (hot (unresolved "the kiln")) (still (hot (unresolved "the kiln"))))': K.PLAIN})

    def test_modals_norms_counterfactuals_and_evidence(self):
        lamp = {"t": "witness", "id": "x1", "class": "lamp", "definite": True, "span": "the lamp"}
        got, res = self.one("Ilse should mend the lamp.", [self.ILSE, lamp,
            {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "Ilse should mend the lamp"},
            {"t": "norm", "id": "s1", "over": ["@v1"], "kind": "obligation", "weak": True, "word": "should", "span": "should"}])
        self.assertEqual(got, {'(should (exists ($e) (and (mend $e) (agent $e ilse-1) (patient $e (unresolved "the lamp")))))': K.PLAIN})   # plain:
        self.assertEqual(res["detail"][-1]["own_heads"], ["should"])                                   # how weak is in the term
        got, _ = self.one("If Ilse had sung, Teodor would have left.", [self.ILSE, self.TEODOR,
            {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "span": "Ilse had sung"},
            {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n3", "tense": "past", "span": "Teodor would have left"},
            {"t": "counterfactual", "id": "k1", "antecedent": ["@v1"], "consequent": ["@m1"], "span": "If Ilse had sung, Teodor would have left"}])
        self.assertEqual(got, {f"(counterfactual (exists ($e) (and (sing $e) (agent $e ilse-1) {PAST})) "
                               f'(exists ($e2) (and (leave $e2) (agent $e2 teodor-1) (time $e2 (prior-to "{AT}")))))': K.PLAIN})
        got, _ = self.one("The lamp looks broken.", [dict(lamp, span="The lamp"),
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "broken", "form": "adjective", "tense": "present", "span": "The lamp broken"},
            {"t": "evidential", "id": "s1", "over": ["@c1"], "head": "Look", "span": "looks"}])
        self.assertEqual(got, {'(manner-of-knowing (broken (unresolved "the lamp")) look)': K.PLAIN})

    def test_amounts_counts_tags_and_particles(self):
        got, res = self.one("The trunk weighs 9 kilograms and the crate weighs 4.", [
            {"t": "witness", "id": "x1", "class": "trunk", "definite": True, "span": "The trunk"},
            {"t": "witness", "id": "x2", "class": "crate", "definite": True, "span": "the crate"},
            {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "weight", "magnitude": 9, "unit": "kilogram", "tense": "present", "span": "The trunk weighs 9 kilograms"},
            {"t": "measure", "id": "m2", "bearer": "@x2", "head": "Measure", "dimension": "weight", "magnitude": 4, "unit": "unspecified",
             "unit_understood": "kilogram", "unit_certainty": "certain", "tense": "present", "span": "the crate weighs 4"}])
        self.assertIn('(equal (weight (unresolved "the crate")) (quantity 4 kilogram))', got)      # the unit the parse is sure of
        self.assertIn("a unit our link is sure of", " ".join(x["why"] for x in res["folded"]))
        got, _ = self.one("Forty to fifty geese landed.", [{"t": "group", "id": "g1", "class": "goose", "count_min": 40, "count_max": 50, "span": "Forty to fifty geese"},
            {"t": "motion", "id": "m1", "verb": "land", "mover": "@g1", "tense": "past", "span": "Forty to fifty geese landed"}])
        self.assertEqual(got, {f"(exists ($e) (and (land $e) (agent $e (quantity (range 40 50) goose)) {PAST}))": K.PLAIN})
        got, _ = self.one("Ilse knocked three times.", [self.ILSE, {"t": "activity", "id": "v1", "verb": "knock", "actor": "@n1", "tense": "past", "span": "Ilse knocked"},
            {"t": "frequency", "id": "f1", "event": "@v1", "times": 3, "word": "three times", "span": "three times"}])
        self.assertEqual(got, {f"(exists ($e) (and (knock $e) (agent $e ilse-1) (quantity $e (quantity 3 knock)) {PAST}))": K.PLAIN})
        got, _ = self.one("Teodor sang again.", [self.TEODOR, {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n3", "tense": "past", "span": "Teodor sang"},
            {"t": "particle", "id": "p1", "event": "@v1", "head": "Again", "span": "again"}])
        self.assertEqual(got, {f"(exists ($e) (and (sing $e) (agent $e teodor-1) (again $e) {PAST}))": K.PLAIN})
        got, _ = self.one("Ilse Varga OBE sang.", [{"t": "named-entity", "id": "n1", "name": "Ilse Varga", "tags": ["OBE"], "span": "Ilse Varga OBE"},
            {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "span": "Ilse Varga OBE sang"}])
        self.assertIn('(tag ilse-varga-1 "OBE")', got)
        got, _ = self.one("Geese are rare in Westmarch.", [name("n1", "Westmarch"),
            {"t": "class-property", "id": "k1", "subject": "goose", "property": "rare", "restriction": "@n1", "tense": "present", "span": "Geese are rare in Westmarch"}])
        self.assertEqual(got, {"(rare goose westmarch-1)": K.PLAIN})

    def test_habits_and_spans(self):
        swims = [self.ILSE, {"t": "activity", "id": "v1", "verb": "swim", "actor": "@n1", "tense": "present", "span": "Ilse swims"},
                 {"t": "habitual", "id": "h1", "event": "@v1", "span": "Ilse swims"}, {"t": "time", "id": "t1", "event": "@v1", "hour": 12, "span": "at noon"}]
        got, _ = self.one("Ilse swims at noon.", swims)
        self.assertEqual(got, {'(habit ilse-1 (exists ($e) (and (swim $e) (agent $e ilse-1))) (usually (at "12:00")) none (interval unspecified))': K.PLAIN})
        got, _ = self.one("Geese often honk.", [{"t": "range", "id": "q1", "class": "goose", "span": "Geese"}, {"t": "range", "id": "q2", "class": "occasion", "span": "often"},
            {"t": "activity", "id": "e1", "verb": "honk", "actor": "@q1", "tense": "present", "span": "Geese often honk"},
            {"t": "frequency", "id": "f1", "occasion": ["@q2"], "ranges": ["@q1"], "over": ["@e1"], "level": "often", "word": "often", "span": "often"}])
        self.assertEqual(got, {"(forall ($x) (implies (goose $x) (habit $x (exists ($e) (and (honk $e) (agent $e $x))) (often) none (interval unspecified))))": K.PLAIN})
        got, _ = self.one("Ilse slept until dawn.", [self.ILSE, {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@n1", "tense": "past", "span": "Ilse slept"},
            {"t": "time", "id": "t1", "noun": "dawn", "span": "dawn"},
            {"t": "time-relation", "id": "r1", "event": "@v1", "reference": "@t1", "head": "End", "word": "until", "span": "until dawn"}])
        self.assertEqual(got, {f'(exists ($e) (and (sleep $e) (agent $e ilse-1) (until $e (unresolved "dawn")) {PAST}))': K.PLAIN})


def is_(i: str, subject: str, predicate: str, tense: str, span: str) -> dict:
    return {"t": "copular", "id": i, "subject": subject, "predicate": predicate, "form": "adjective", "tense": tense, "span": span}


class WhatIsBoundWhere(unittest.TestCase):
    """What a clause says of a thing the text has brought in stays bound to that thing; a state that a statement names
    is read there as all that holds in it."""
    INES, YUSRA, TEODOR = name("n1", "Ines"), name("n1", "Yusra"), name("n2", "Teodor")
    SHUTTER = {"t": "witness", "id": "x1", "class": "shutter", "span": "a shutter"}
    UNEARTHED = {"t": "acquisition", "id": "v1", "verb": "unearth", "acquirer": "@n1", "object": "@x1", "tense": "past", "span": "Ines unearthed a shutter"}
    WAS = f'(interval (unresolved) (prior-to "{AT}"))'
    DUG_UP = f"(unearth $e) (recipient $e ines-1) (theme $e $a) {PAST} (shutter $a)"
    OR = {"id": "or-property", "kind": "predication", "title": "a thing has one of two stated properties",
          "slots": {"subject": "thing", "first": "word", "second": "word"}, "renders": ["(Or (Member {subject} {first}) (Member {subject} {second}))"]}
    HINGE = {"t": "witness", "id": "x1", "class": "hinge", "definite": True, "span": "The hinge"}
    STIFF = {"t": "degree", "id": "d1", "bearer": "@x1", "scale": "stiff", "level": "so", "tense": "past", "span": "The hinge was so stiff"}
    IT = {"t": "mention", "id": "m1", "word": "it", "span": "it"}
    BUCKLED = {"t": "change-of-state", "id": "e1", "verb": "buckle", "undergoer": "@m1", "tense": "past", "span": "it buckled"}
    SAME = {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain", "span": ["The hinge", "it"]}
    RESULT = {"id": "degree-result", "kind": "link", "title": "a result that follows from a degree",
              "slots": {"cause": "event", "result": "event"}, "renders": ["(DegreeResult {cause} {result})"]}
    FOLLOWS = {"id": "follows-from", "kind": "link", "title": "what the first clause says follows from what the second names",
               "slots": {"result": "event", "cause": "event"}, "renders": ["(FollowsFrom {result} {cause})"]}
    THAT = {"t": "degree-result", "id": "k1", "cause": "@d1", "result": "@e1", "span": "that"}
    THE = '(unresolved "the hinge")'

    def own(self, text: str, instances: list, templates: list) -> dict:
        return K.proposals({"id": "t", "templates": templates, "instances": instances}, CATALOG, speaker="narrator", utterance_time=AT,
                           text=text, mode="improvise")

    def written(self, res: dict, expected: dict):
        self.assertEqual((claims(res), res["kept"]), (expected, []))

    def test_what_a_clause_says_of_a_thing_the_text_brings_in_is_bound_with_it(self):
        """A shutter was warped: ONE thing, a shutter and warped — under either tense, of a plural with no count, and
        of a noun that names an event (the catalog's own example). Never two claims that share nothing."""
        self.written(lowered("A shutter was warped.", [dict(self.SHUTTER, span="A shutter"), is_("c1", "@x1", "warped", "past", "A shutter was warped")]),
                     {f"(exists ($a) (and (shutter $a) (truth-scope (warped $a) {self.WAS})))": K.PLAIN})
        self.written(lowered("A shutter will be warped.", [dict(self.SHUTTER, span="A shutter"), is_("c1", "@x1", "warped", "future", "A shutter will be warped")]),
                     {"(exists ($a) (and (shutter $a) (will (warped $a))))": K.PLAIN})
        self.written(lowered("Girders were rusty.", [{"t": "group", "id": "g1", "class": "girder", "span": "Girders"}, is_("c1", "@g1", "rusty", "past", "Girders were rusty")]),
                     {f"(exists ($a) (and (girder $a) (truth-scope (rusty $a) {self.WAS})))": K.PLAIN})
        (drought,) = [ex for ex in CATALOG["time-relation"]["examples"]["held_out"] if ex.get("text") == "The drought of 1911–1913 was severe."]
        self.written(lowered(drought["text"], drought["instances"]), {
            f'(exists ($e) (and (drought $e) (time $e (interval "1911-01-01T00:00:00+08:00" "1913-12-31T23:59:59+08:00")) (truth-scope (severe $e) {self.WAS})))': K.PLAIN})

    def test_a_denial_of_what_is_said_of_such_a_thing_denies_it_of_that_thing(self):
        """… and never, in a claim of its own, that ANYTHING was warped: the denial (the possibility) is part of the
        claim that binds the shutter."""
        res = lowered("Ines unearthed a shutter that was not warped.", [
            self.INES, self.SHUTTER, self.UNEARTHED, is_("c1", "@x1", "warped", "past", "was not warped"), {"t": "negation", "id": "s1", "over": ["@c1"], "span": "not"}])
        self.written(res, {f"(exists ($e $a) (and {self.DUG_UP} (not (truth-scope (warped $a) {self.WAS}))))": K.PLAIN})
        self.assertNotIn(K.firmness(0.0), claims(res).values())
        res = lowered("Ines unearthed a shutter that may be warped.", [
            self.INES, self.SHUTTER, self.UNEARTHED, is_("c1", "@x1", "warped", "present", "may be warped"),
            {"t": "modal", "id": "s1", "over": ["@c1"], "head": "Might", "surface": "may", "span": "may"}])
        self.written(res, {f"(exists ($e $a) (and {self.DUG_UP} (possibly (warped $a))))": K.PLAIN})

    def test_an_alternative_of_the_replys_own_is_said_of_the_thing_it_is_about(self):
        res = self.own("Ines unearthed a shutter that was warped or jammed.", [
            self.INES, self.SHUTTER, self.UNEARTHED,
            {"t": "or-property", "id": "p1", "subject": "@x1", "first": "warped", "second": "jammed", "span": "warped or jammed"}], [self.OR])
        self.written(res, {f"(exists ($e $a) (and {self.DUG_UP} (or (warped $a) (jammed $a))))": K.PLAIN})

    def test_a_clause_that_says_a_statements_own_typing_again_is_closed_as_ever(self):
        """What a factive's holder knows is stated beside it: the content is a COPY of that statement, closed over
        what it types — the event; a thing the content itself brings in."""
        res = lowered("Yusra knows that Teodor pawned a latch.", [
            self.YUSRA, self.TEODOR, {"t": "witness", "id": "x1", "class": "latch", "span": "a latch"},
            {"t": "transfer", "id": "v1", "verb": "pawn", "giver": "@n2", "object": "@x1", "tense": "past", "span": "Teodor pawned a latch"},
            {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "content": ["@v1"], "factive": True, "tense": "present", "span": "Yusra knows that"}])
        pawned = f"(exists ($e $a) (and (pawn $e) (agent $e teodor-1) (theme $e $a) {PAST} (latch $a)))"
        self.written(res, {f"(know yusra-1 {pawned})": K.PLAIN, pawned: K.PLAIN})
        res = lowered("Yusra knows that a shutter was warped.", [
            self.YUSRA, self.SHUTTER, is_("c1", "@x1", "warped", "past", "a shutter was warped"),
            {"t": "attitude", "id": "a1", "verb": "know", "holder": "@n1", "content": ["@c1"], "factive": True, "tense": "present", "span": "Yusra knows that"}])
        warped = f"(exists ($a) (and (truth-scope (warped $a) {self.WAS}) (shutter $a)))"
        self.written(res, {f"(know yusra-1 {warped})": K.PLAIN, warped: K.PLAIN})              # the fact: one thing, bound once

    def test_a_graded_state_that_a_link_of_the_replys_own_names_is_all_that_holds(self):
        """So stiff holds two things, stiff and so: named, the state is both."""
        h = self.THE
        res = self.own("The hinge was so stiff that it buckled.", [self.HINGE, self.STIFF, self.IT, self.BUCKLED, self.SAME, self.THAT], [self.RESULT])
        self.written(res, {
            f"(exists ($e) (and (buckle $e) (patient $e {h}) {PAST} (truth-scope (stiff {h}) {self.WAS}) (truth-scope (so (stiff {h})) {self.WAS})"
            f" (degree-result (and (stiff {h}) (so (stiff {h}))) $e)))": K.PLAIN})
        self.assertEqual(res["detail"][-1]["own_heads"], ["degree-result"])
        res = self.own("The hinge was very stiff for a latch, so it buckled.", [                       # a degree word and a comparison class: no positive
            self.HINGE, dict(self.STIFF, level="very", for_class="latch", span="The hinge was very stiff for a latch"), self.IT, self.BUCKLED, self.SAME,
            dict(self.THAT, span="so")], [self.RESULT])
        self.written(res, {
            f"(exists ($e) (and (buckle $e) (patient $e {h}) {PAST} (truth-scope (very (stiff {h})) {self.WAS}) (truth-scope (for-class (stiff {h}) latch) {self.WAS})"
            f" (degree-result (and (very (stiff {h})) (for-class (stiff {h}) latch)) $e)))": K.PLAIN})

    def test_a_head_the_reply_coined_names_a_state_in_any_place_after_its_first(self):
        """The mirror place: the state keeps its own claim, as one an event's role names does, and is read where it is
        named. Two states in one statement: the second read in its place, the first what the statement is said of."""
        h = self.THE
        both = f"(and (stiff {h}) (so (stiff {h})))"
        state = f"(and (truth-scope (stiff {h}) {self.WAS}) (truth-scope (so (stiff {h})) {self.WAS}))"
        res = self.own("It buckled, the hinge being so stiff.", [
            dict(self.HINGE, span="the hinge"), dict(self.STIFF, span="the hinge being so stiff"), dict(self.IT, span="It"), dict(self.BUCKLED, span="It buckled"),
            dict(self.SAME, span=["It", "the hinge"]), {"t": "follows-from", "id": "k1", "result": "@e1", "cause": "@d1", "span": "being"}], [self.FOLLOWS])
        self.written(res, {state: K.PLAIN, f"(exists ($e) (and (buckle $e) (patient $e {h}) (follows-from $e {both}) {PAST}))": K.PLAIN})
        res = self.own("The hinge was so stiff that it was stuck.", [
            self.HINGE, self.STIFF, self.IT, is_("c2", "@m1", "stuck", "past", "it was stuck"), self.SAME,
            {"t": "degree-result", "id": "k1", "cause": "@d1", "result": "@c2", "span": "that"}], [self.RESULT])
        self.written(res, {f"{state[:-1]} (degree-result {both} (stuck {h})))": K.PLAIN, f"(truth-scope (stuck {h}) {self.WAS})": K.PLAIN})

    def test_what_holds_may_name_what_the_same_claim_binds_by_its_kind(self):
        """A hinge, of a hinge the claim itself brings in: bound once, around every writing of what holds."""
        res = self.own("A hinge was so stiff that it buckled.", [
            {"t": "witness", "id": "x1", "class": "hinge", "span": "A hinge"}, dict(self.STIFF, span="A hinge was so stiff"), self.IT, self.BUCKLED,
            dict(self.SAME, span=["A hinge", "it"]), self.THAT], [self.RESULT])
        self.written(res, {
            f"(exists ($e $a) (and (buckle $e) (patient $e $a) {PAST} (hinge $a) (truth-scope (stiff $a) {self.WAS}) (truth-scope (so (stiff $a)) {self.WAS})"
            f" (degree-result (and (stiff $a) (so (stiff $a))) $e)))": K.PLAIN})

    def test_a_rule_inside_a_rules_consequence_binds_only_what_is_still_free(self):
        """A per-member rule in a rule's consequence (if a farmer and a glazier quarrel, they sulk) ranges over the parts
        of the pair that the rule around it binds: its own ``forall`` binds the member alone. Bound again there, the
        pair would be any pair at all, and every part of anything would sulk. A group the text names is no variable:
        its rule binds the member, as it does inside a report."""
        res = lowered("If a farmer and a glazier quarrel, they sulk.", [
            {"t": "witness", "id": "x1", "class": "farmer", "span": "a farmer"}, {"t": "witness", "id": "x2", "class": "glazier", "span": "a glazier"},
            {"t": "conjoined", "id": "j1", "members": ["@x1", "@x2"], "span": "a farmer and a glazier"},
            {"t": "activity", "id": "v1", "verb": "quarrel", "actor": "@j1", "tense": "present", "span": "a farmer and a glazier quarrel"},
            {"t": "activity", "id": "v2", "verb": "sulk", "actor": "@j1", "tense": "present", "span": "they sulk"},
            {"t": "distribution", "id": "d1", "group": "@j1", "over": ["@v2"], "span": "they sulk"},
            {"t": "conditional", "id": "r1", "condition": ["@v1"], "over": ["@v2", "@d1"], "span": "If a farmer and a glazier quarrel, they sulk"}])
        self.assertEqual(claims(res), {
            "(forall ($e $u $y $z) (implies (and (agent $e $y) (quarrel $e) (part-of $z $y) (part-of $u $y) (farmer $z) (glazier $u)) "
            "(exists ($e2) (and (sulk $e2) (agent $e2 $y) (forall ($x) (implies (part-of $x $y) (exists ($e3) (and (sulk $e3) (agent $e3 $x)))))))))": K.PLAIN})
        self.assertEqual((res["kept"], res["not_carried"]), ([], []))
        res = lowered("If a ferret escapes, the wardens shout.", [
            {"t": "witness", "id": "x1", "class": "ferret", "span": "a ferret"},
            {"t": "motion", "id": "m1", "verb": "escape", "mover": "@x1", "tense": "present", "span": "a ferret escapes"},
            {"t": "group", "id": "g1", "class": "warden", "definite": True, "span": "the wardens"},
            {"t": "activity", "id": "m2", "verb": "shout", "actor": "@g1", "tense": "present", "span": "the wardens shout"},
            {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@m2"], "span": "the wardens shout"},
            {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@m2", "@d1"], "span": "If a ferret escapes, the wardens shout"}])
        self.assertEqual(claims(res), {
            '(implies (exists ($e $y) (and (agent $e $y) (escape $e) (ferret $y))) (exists ($e2) (and (shout $e2) (agent $e2 (unresolved "the wardens")) '
            '(forall ($x) (implies (part-of $x (unresolved "the wardens")) (exists ($e3) (and (shout $e3) (agent $e3 $x))))))))': K.PLAIN})


def bound_again(term, bound=frozenset()) -> list:
    """The variables that a binder of a claim binds while a binder around it already binds them."""
    if not isinstance(term, list):
        return []
    if term and term[0] in K.BINDERS and len(term) > 2 and isinstance(term[1], list):
        inner = bound | set(term[1])
        return [v for v in term[1] if v in bound] + [x for part in term[2:] for x in bound_again(part, inner)]
    return [x for part in term for x in bound_again(part, bound)]


def found_once_in_order(text: str, region) -> bool:
    """How that consumer matches the words a claim quotes: a list of stretches, never empty, each searched for after
    the end of the one before it and found EXACTLY ONCE there (a search by bytes: an occurrence may overlap the one
    before it)."""
    if not isinstance(region, list) or not region or not all(isinstance(s, str) and s for s in region):
        return False
    data, at = text.encode("utf-8"), 0
    for stretch in region:
        needle, hits = stretch.encode("utf-8"), []
        k = data.find(needle, at)
        while k != -1:
            hits.append(k)
            k = data.find(needle, k + 1)
        if len(hits) != 1:
            return False
        at = hits[0] + len(needle)
    return True


class WhatThatNotationRefusesWhole(unittest.TestCase):
    """One term or one quoted stretch that consumer cannot take, and its admission refuses the WHOLE submission: such a
    claim is kept here with the reason, and the text's other claims go out."""

    def read(self, item, **kw):
        return K.proposals(item, speaker="narrator", utterance_time=AT, **kw)

    def two(self, head: str):
        """Ilse rows <…> Corvin steers. Wren hums. — the first two clauses under a head of the reply's own."""
        tid = K.head_word(head)
        own = {"id": tid, "kind": "scope", "title": "how the first clause hangs on the second", "slots": {"first": "clauses", "second": "clauses"},
               "renders": [f"({head} {{first}} {{second}})"]}
        item = {"id": "t", "text": "Ilse rows only if Corvin steers. Wren hums.", "templates": [own], "instances": [
            name("n1", "Ilse"), name("n2", "Corvin"), name("n3", "Wren"),
            {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "present", "span": "Ilse rows"},
            {"t": "activity", "id": "v2", "verb": "steer", "actor": "@n2", "tense": "present", "span": "Corvin steers"},
            {"t": "activity", "id": "v3", "verb": "hum", "actor": "@n3", "tense": "present", "span": "Wren hums"},
            {"t": tid, "id": "k1", "first": ["@v1"], "second": ["@v2"], "span": "only if"}]}
        return self.read(item, mode="improvise")

    HUMS = "(exists ($e) (and (hum $e) (agent $e wren-1)))"

    def test_a_kind_spelled_as_one_of_that_notations_words_is_kept_and_the_texts_other_claim_goes_out(self):
        for kind in ("degree", "habit", "probability", "hypothesis"):
            with self.subTest(kind=kind):
                res = lowered(f"Ines graphed a {kind}. Bram yawned.", [
                    name("n1", "Ines"), name("n2", "Bram"), {"t": "witness", "id": "x1", "class": kind, "span": f"a {kind}"},
                    {"t": "activity", "id": "v1", "verb": "graph", "actor": "@n1", "patient": "@x1", "tense": "past", "span": f"Ines graphed a {kind}"},
                    {"t": "activity", "id": "v2", "verb": "yawn", "actor": "@n2", "tense": "past", "span": "Bram yawned"}])
                self.assertEqual(claims(res), {f"(exists ($e) (and (yawn $e) (agent $e bram-1) {PAST}))": K.PLAIN})
                self.assertEqual(why(res), {f"'{kind}' is one of the claim notation's own words: a kind, a property or an event class "
                                            "of that name is read there as its form, or refused"})
                self.assertEqual(sorted(k["record"] for k in res["kept"]), ["v1_agent", "v1_member", "v1_past", "v1_patient", "x1_member"])

    def test_a_property_and_an_event_class_spelled_so_are_kept(self):
        tithe = {"t": "witness", "id": "x1", "class": "tithe", "definite": True, "span": "The tithe"}
        for res in (lowered("The tithe is equal.", [tithe, {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "equal", "form": "adjective",
                                                               "tense": "present", "span": "The tithe is equal"}]),
                    lowered("The tithe equals the stake.", [tithe, {"t": "witness", "id": "x2", "class": "stake", "definite": True, "span": "the stake"},
                                                            {"t": "activity", "id": "v1", "verb": "equal", "actor": "@x1", "patient": "@x2",
                                                             "tense": "present", "span": "The tithe equals the stake"}])):
            self.assertEqual(claims(res), {})
            self.assertEqual({w[:53] for w in why(res)}, {"'equal' is one of the claim notation's own words: a k"})

    def test_a_head_spelled_as_a_connective_that_notation_takes_in_no_shape_is_kept(self):
        for head in ("OnlyIf", "Unless", "Iff", "Nor", "Xor", "Nand"):
            with self.subTest(head=head):
                res = self.two(head)
                self.assertEqual(claims(res), {self.HUMS: K.PLAIN})                    # the text's other claim goes out
                self.assertEqual(why(res), {f"{head} is a connective the claim notation refuses in any shape (it wants such a clause written out): no form"})
                self.assertEqual([k["record"] for k in res["kept"]], [f"k1_{head.lower()}"])

    def test_a_head_spelled_as_one_of_its_forms_is_kept_in_that_forms_own_number_of_parts_too(self):
        for head in ("Equal", "Says", "Implies", "Exists", "Before"):
            with self.subTest(head=head):
                res = self.two(head)
                self.assertEqual(claims(res), {self.HUMS: K.PLAIN})
                self.assertEqual(why(res), {f"{head} is one of that notation's own forms: a head with no form of its own here would be read there as that form"})
        res = self.two("Or")                                    # our Or IS that notation's connective: written, as ever
        self.assertEqual(claims(res), {self.HUMS: K.PLAIN, "(or (exists ($e) (and (row $e) (agent $e ilse-1))) "
                                                           "(exists ($e2) (and (steer $e2) (agent $e2 corvin-1))))": K.PLAIN})

    def test_a_role_name_as_a_head_of_the_replys_own_needs_its_event_and_what_fills_it(self):
        def rows(own, extra):
            item = {"id": "t", "text": "Ilse rows for the tithe.", "templates": [own], "instances": [
                name("n1", "Ilse"), {"t": "witness", "id": "x1", "class": "tithe", "definite": True, "span": "the tithe"},
                {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "present", "span": "Ilse rows"}, extra]}
            return self.read(item, mode="improvise")
        res = rows({"id": "reason", "kind": "attachment", "title": "why the event happens, given as a thing", "slots": {"of": "event", "what": "thing"},
                    "attaches": "of", "renders": ["(Reason {of} {what})"]}, {"t": "reason", "id": "k1", "of": "@v1", "what": "@x1", "span": "for the tithe"})
        self.assertEqual(claims(res), {'(exists ($e) (and (row $e) (agent $e ilse-1) (reason $e (unresolved "the tithe"))))': K.PLAIN})
        res = rows({"id": "result", "kind": "attachment", "title": "the event is a result", "slots": {"of": "event"},
                    "attaches": "of", "renders": ["(Result {of})"]}, {"t": "result", "id": "k1", "of": "@v1", "span": "for the tithe"})
        self.assertEqual(claims(res), {})
        self.assertEqual(why(res), {"Result is a role name in the claim notation: with no event of its own, or nothing that fills it, it has no form"})

    def test_the_last_look_keeps_a_claim_that_notation_would_refuse_whatever_wrote_it(self):
        # a degree word that is one of its binders, (most (frayed x)): no branch asks what the word is
        res = lowered("The awning was most frayed.", [
            {"t": "witness", "id": "x1", "class": "awning", "definite": True, "span": "The awning"},
            {"t": "degree", "id": "d1", "bearer": "@x1", "scale": "frayed", "level": "most", "tense": "past", "span": "The awning was most frayed"}])
        self.assertEqual(claims(res), {f'(truth-scope (frayed (unresolved "the awning")) (interval (unresolved) (prior-to "{AT}")))': K.PLAIN})
        self.assertEqual(why(res), {"'most' with 1 part(s) is one of the claim notation's own forms in another shape"})
        # a clause after the preposition before: that notation's own before orders events, things and times
        res = lowered("Ines trudged before bolting the shed.", [
            name("n1", "Ines"), {"t": "witness", "id": "x1", "class": "shed", "definite": True, "span": "the shed"},
            {"t": "motion", "id": "v1", "verb": "trudge", "mover": "@n1", "tense": "past", "span": "Ines trudged"},
            {"t": "activity", "id": "v2", "verb": "bolt", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "bolting the shed"},
            {"t": "oblique", "id": "o1", "event": "@v1", "head": "Before", "complement": ["@v2"], "span": "before bolting the shed"}])
        self.assertEqual(claims(res), {})
        self.assertEqual(why(res), {"'before' orders events, things and times in the claim notation: over a clause or a number it is refused there"})
        rows = ["exists", ["$e"], ["and", ["row", "$e"], ["agent", "$e", "ilse-1"]]]
        for term in (rows, ["hypothesis", K.PROPOSER, ["candidate-same", "ilse-1", "corvin-1"]], ["or", rows, rows],
                     ["most", ["$x"], ["cog", "$x"], ["worn", "$x"]], ["before", "$e", "$e2"],
                     ["before", ["unresolved", K.Str("the bell")], "corvin-1"], ["quantity", "$e", ["quantity", 2, "knock"]],
                     ["degree", "ilse-1", rows, ["interval", 0.5, 0.5], ["phrase", K.Str("might")]]):
            self.assertIsNone(K.refused_there(term), term)
        for term, said in ((["only-if", rows, rows], "refuses in any shape"), (["and", rows], "fewer than two parts"),
                           (["exists", rows, rows], "with no list of what it binds"), (["not", ["hypothesis", K.PROPOSER, rows]], "wrapper"),
                           (["exists", ["$e"], ["and", ["row", "$e"], ["result", "$e"]]], "with nothing that fills it"),
                           (["before", "$e", rows], "over a clause or a number"), (["habit", "ilse-1"], "in another shape"),
                           (["degree", "ilse-1", "corvin-1", "wren-1", "bram-1"], "a position on a scale")):
            self.assertIn(said, K.refused_there(term) or "", term)

    def test_the_words_a_claim_quotes_are_stretches_that_consumer_can_match(self):
        def regions(res):
            return [p["parsed_region"] for p in res["proposals"] if not p["term"].startswith("(called ")]
        # a span found twice is quoted with its neighbours; the stretch it then reaches is one with it
        text = "Corvin tore a sail; Ilse furled a sail."
        res = lowered(text, [name("n1", "Corvin"), name("n2", "Ilse"), {"t": "witness", "id": "x1", "class": "sail", "span": "a sail"},
                             {"t": "activity", "id": "v1", "verb": "tear", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Corvin tore"},
                             {"t": "witness", "id": "x2", "class": "sail", "span": "a sail"},
                             {"t": "activity", "id": "v2", "verb": "furl", "actor": "@n2", "patient": "@x2", "tense": "past", "span": "Ilse furled"}])
        self.assertEqual(regions(res), [["Corvin tore", "a sail; Ilse"], ["a sail; Ilse furled"]])
        self.assertTrue(all(found_once_in_order(text, p["parsed_region"]) for p in res["proposals"]))
        # a stretch that overlaps itself is found twice by that consumer's search: quoted with its neighbour
        text = "Bram croaked no no no at Wren."
        res = lowered(text, [name("n1", "Bram"), name("n2", "Wren"),
                             {"t": "communication", "id": "v1", "verb": "croak", "speaker": "@n1", "addressee": "@n2", "tense": "past", "span": "no no"}])
        self.assertEqual(regions(res), [["Bram", "no no no", "Wren"]])
        self.assertTrue(all(found_once_in_order(text, p["parsed_region"]) for p in res["proposals"]))

    def test_a_span_that_is_not_the_texts_words_is_named_and_a_claim_with_nothing_to_quote_quotes_the_text(self):
        text = "Ilse nudged Corvin."
        def nudged(first, second, clause):
            return lowered(text, [{**name("n1", "Ilse"), "span": first}, {**name("n2", "Corvin"), "span": second},
                                  {"t": "activity", "id": "v1", "verb": "nudge", "actor": "@n1", "patient": "@n2", "tense": "past", "span": clause}])
        res = nudged("Ilse", "Corvin", "Ilse nudge Corvin")
        (claim,) = [k for k, p in enumerate(res["proposals"]) if p["term"].startswith("(exists ")]
        self.assertEqual(res["proposals"][claim]["parsed_region"], ["Ilse", "Corvin"])
        self.assertEqual(res["detail"][claim]["notes"], ["not in the text word for word, so not quoted: 'Ilse nudge Corvin'"])
        res = nudged("ilse", "corvin", "Ilse nudge Corvin")
        self.assertEqual([p["parsed_region"] for p in res["proposals"]], [[text]] * 3)      # never an empty region
        (claim,) = [k for k, p in enumerate(res["proposals"]) if p["term"].startswith("(exists ")]
        self.assertEqual(res["detail"][claim]["notes"], ["not in the text word for word, so not quoted: 'Ilse nudge Corvin', 'ilse', 'corvin'",
                                                         "no span to quote: the whole text is given as the region"])


class Accounting(unittest.TestCase):
    def test_no_claim_of_any_catalog_example_holds_a_term_of_ours(self):
        import json as _json                                 # noqa: PLC0415
        n = 0
        for tid, t in CATALOG.items():
            for section in ("shown", "held_out"):
                for ex in (t.get("examples") or {}).get(section) or []:
                    if not ex.get("instances") or ex.get("context"):
                        continue
                    try:
                        res = lowered(ex.get("text") or "", ex["instances"])
                    except E.EmitError:
                        continue
                    for p in res["proposals"]:
                        n += 1
                        self.assertIsNone(re.search(r"\((?:[A-Z][A-Za-z]*)[ )]|[( ]sk_", re.sub(r'"(?:[^"\\]|\\.)*"', '""', p["term"])), (tid, p["term"]))
        self.assertGreater(n, 1000)

    def test_every_record_of_every_catalog_example_lands_in_exactly_one_place(self):
        """Over every catalog example: each record is in one proposal, or folded, kept or not carried — never in two
        places and never in none; a claim's number is a decimal of at most three places inside (0, 1), or null; no
        claim is led by ``not``; every bracket closes; no symbol of ours is left in a term; every variable a term
        binds is used in it and is not bound again inside that binder (``bound_again``); the words it quotes are
        stretches that consumer can match (``found_once_in_order``)."""
        n = claimed = 0
        for tid, t in sorted(CATALOG.items()):
            for section in ("shown", "held_out"):
                for ex in (t.get("examples") or {}).get(section) or []:
                    if not ex.get("instances"):
                        continue
                    item = {"id": "x", "instances": ex["instances"], "unmapped": ex.get("unmapped", [])}
                    try:
                        emitted = E.emit(item, CATALOG)
                    except E.EmitError:
                        continue
                    res = K.proposals(item, CATALOG, speaker="narrator", utterance_time=AT, text=ex["text"])
                    names = [x for d in res["detail"] for x in d["records"]] + \
                            [x["record"] for bucket in ("folded", "kept", "not_carried") for x in res[bucket]]
                    self.assertEqual(sorted(names), sorted(r["name"] for r in emitted["records"]), ex["text"])
                    for p in res["proposals"]:
                        s = p["parsed_strength"]
                        self.assertTrue(s is None or (0.001 <= s <= 0.999 and round(s, 3) == s), (ex["text"], s))
                        self.assertFalse(p["term"].startswith("(not "), ex["text"])
                        self.assertEqual(p["term"].count("("), p["term"].count(")"), ex["text"])
                        self.assertTrue(found_once_in_order(ex["text"], p["parsed_region"]), (ex["text"], p["parsed_region"]))
                        self.assertFalse(re.search(r"(?<![\w-])sk[-_]", p["term"]), (ex["text"], p["term"]))   # none of our symbols is left
                        for binder in re.finditer(r"\((?:exists|forall|most) \(([^()]*)\)", p["term"]):
                            for v in binder.group(1).split():     # each bound variable occurs again after its binder
                                self.assertRegex(p["term"][binder.end():], re.escape(v) + r"(?![\w-])", (ex["text"], p["term"]))
                        self.assertEqual(bound_again(E.parse_shape(p["term"])), [], (ex["text"], p["term"]))
                        claimed += 1
                    n += 1
        self.assertGreater(n, 1000)
        self.assertGreater(claimed, 1500)


class AnAlternativeIsThatNotationsOr(unittest.TestCase):
    """The catalog's alternative template: our ``Or`` is that notation's ``or``, in every mode, inside the one claim
    of what the alternatives are about."""
    TEXT = "Either Ines or Wren will sweep the yard."
    SWEEP = [name("n1", "Ines"), name("n2", "Wren"),
             {"t": "witness", "id": "x1", "class": "yard", "definite": True, "span": "the yard"},
             {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "future", "span": ["Ines", "will sweep the yard"]},
             {"t": "activity", "id": "v2", "verb": "sweep", "actor": "@n2", "patient": "@x1", "tense": "future", "span": "Wren will sweep the yard"},
             {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"], "span": ["Either", "or"]}]

    def test_one_event_what_is_shared_and_the_or_are_one_claim(self):
        res = lowered(self.TEXT, self.SWEEP)
        self.assertEqual(claims(res), {'(will (exists ($e) (and (sweep $e) (patient $e (unresolved "the yard")) (or (agent $e ines-1) (agent $e wren-1)))))': 0.93})
        self.assertEqual((res["kept"], res["detail"][-1]["records"], res["detail"][-1]["own_heads"]),
                         ([], ["s1_member", "s1_patient", "s1_future", "s1_or"], []))
        self.assertTrue(found_once_in_order(self.TEXT, res["proposals"][-1]["parsed_region"]))

    def test_whole_clauses_alternative_places_and_a_denial(self):
        hum = [name("n1", "Bram"), name("n2", "Ilse"),
               {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present", "span": "Bram whistles"},
               {"t": "activity", "id": "v2", "verb": "hum", "actor": "@n2", "tense": "present", "span": "Ilse hums"},
               {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"], "span": "or"}]
        self.assertEqual(claims(lowered("Bram whistles or Ilse hums.", hum)),
                         {"(or (exists ($e) (and (whistle $e) (agent $e bram-1))) (exists ($e2) (and (hum $e2) (agent $e2 ilse-1))))": 0.93})
        wait = [name("n1", "Corvin"),
                {"t": "witness", "id": "x1", "class": "loft", "span": "a loft"}, {"t": "witness", "id": "x2", "class": "cellar", "span": "a cellar"},
                {"t": "activity", "id": "v1", "verb": "wait", "actor": "@n1", "tense": "present", "span": "Corvin waits"},
                {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in", "span": "in a loft"},
                {"t": "location", "id": "l2", "event": "@v1", "place": "@x2", "head": "Location", "preposition": "in", "span": "in a cellar"},
                {"t": "alternative", "id": "s1", "options": ["@l1", "@l2"], "span": "or"}]
        self.assertEqual(claims(lowered("Corvin waits in a loft or in a cellar.", wait)),   # each place is bound inside its own alternative
                         {"(exists ($e) (and (wait $e) (agent $e corvin-1) (or (exists ($a) (and (place $e $a) (loft $a))) "
                          "(exists ($a2) (and (place $e $a2) (cellar $a2))))))": 0.93})
        denied = self.SWEEP + [{"t": "negation", "id": "s2", "over": ["@s1"], "span": "will"}]
        got = claims(lowered(self.TEXT, denied))                    # neither: the one claim, at a denial's strength
        self.assertEqual(list(got.values()), [0.07])
        self.assertIn("(or (agent $e ines-1) (agent $e wren-1))", list(got)[0])

    def test_a_condition_that_is_an_alternative_keeps_its_binder(self):
        knock = [name("n1", "Ines"), name("n2", "Wren"), name("n3", "Bram"),
                 {"t": "activity", "id": "v1", "verb": "knock", "actor": "@n1", "tense": "present", "span": ["Ines", "knocks"]},
                 {"t": "activity", "id": "v2", "verb": "knock", "actor": "@n2", "tense": "present", "span": "Wren knocks"},
                 {"t": "activity", "id": "v3", "verb": "answer", "actor": "@n3", "tense": "present", "span": "Bram answers"},
                 {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"], "span": "or"},
                 {"t": "conditional", "id": "r1", "condition": ["@s1"], "over": ["@v3"], "span": "If"}]
        res = lowered("If Ines or Wren knocks, Bram answers.", knock)
        self.assertEqual(claims(res), {"(implies (exists ($e) (and (knock $e) (or (agent $e ines-1) (agent $e wren-1)))) "
                                       "(exists ($e2) (and (answer $e2) (agent $e2 bram-1))))": 0.93})
        self.assertEqual(res["kept"], [])

    def test_in_the_improvise_mode_an_or_is_no_head_of_the_replys_own(self):
        res = lowered(self.TEXT, self.SWEEP, mode="improvise")
        self.assertEqual((len(claims(res)), res["detail"][-1]["own_heads"]), (1, []))


if __name__ == "__main__":
    unittest.main()
