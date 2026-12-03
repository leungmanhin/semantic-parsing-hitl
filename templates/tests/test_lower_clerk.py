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
        """A focus word on an event that a modal holds: neither goes out without the other."""
        res = lowered("Only Lamine might whistle.", [
            name("n1", "Lamine"), {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present", "span": "Lamine might whistle"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Might", "surface": "might", "span": "might"},
            {"t": "focus", "id": "f1", "head": "Only", "filler": "@n1", "event": "@v1", "surface": "only", "span": "Only"}])
        self.assertEqual(claims(res), {})
        self.assertEqual(len(res["kept"]), 2)
        alone = lowered("Lamine might whistle.", [
            name("n1", "Lamine"), {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present", "span": "Lamine might whistle"},
            {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Might", "surface": "might", "span": "might"}])
        self.assertEqual(claims(alone), {"(exists ($e) (and (whistle $e) (agent $e lamine-1)))": K.MIDDLE})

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


class Accounting(unittest.TestCase):
    def test_every_record_of_every_catalog_example_lands_in_exactly_one_place(self):
        """Over every catalog example: each record is in one proposal, or folded, kept or not carried — never in two
        places and never in none; a claim's number is a decimal of at most three places inside (0, 1), or null; no
        claim is led by ``not``; every bracket closes; no symbol of ours is left in a term; every variable a term
        binds is used in it."""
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
                        self.assertFalse(re.search(r"(?<![\w-])sk[-_]", p["term"]), (ex["text"], p["term"]))   # none of our symbols is left
                        for binder in re.finditer(r"\((?:exists|forall|most) \(([^()]*)\)", p["term"]):
                            for v in binder.group(1).split():     # each bound variable occurs again after its binder
                                self.assertRegex(p["term"][binder.end():], re.escape(v) + r"(?![\w-])", (ex["text"], p["term"]))
                        claimed += 1
                    n += 1
        self.assertGreater(n, 1000)
        self.assertGreater(claimed, 1500)


if __name__ == "__main__":
    unittest.main()
