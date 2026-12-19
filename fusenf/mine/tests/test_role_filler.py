"""§5.2 on our side: what a slot is and what a sentence says of each individual, the candidates that an aligned pair
proposes (one class, two classes, the second event), their rules, the contrast tests and how an answer is read, the
clash test, support, the boundary, admission, chains, which questions a rule can reach, and the manual evaluation that
is read beside the admitted rules; then the whole method on a small run — §5.4's own steps before it — with the engine's
answers worked out here. The last class asks upstream
PeTTaChainer master itself, where it is installed. The sentences are written for these tests.
Run from the repo root: ``python -m unittest discover -s fusenf/mine/tests``."""
from __future__ import annotations

import functools
import json
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
sys.path.insert(0, REPO)

from fusenf.mine import align as AL, atoms as A, chainer as CH, paraphrase as PA, role_filler as RF  # noqa: E402
from tmpl import answers as ANS, catalog as CAT  # noqa: E402

CATALOG = CAT.load()
FORMS = RF.Catalog(CATALOG)
PARAMS = RF.params_of()


def W(i, cls, **kw):
    return {"t": "witness", "id": i, "class": cls, **kw}


def N(i, name):
    return {"t": "named-entity", "id": i, "name": name, "span": name}


def V(i, verb, actor, **kw):
    return {"t": "activity", "id": i, "verb": verb, "actor": actor, "tense": "past", **kw}


def M(i, verb, mover, **kw):
    return {"t": "motion", "id": i, "verb": verb, "mover": mover, "tense": "past", **kw}


def IN(i, event, place):
    return {"t": "oblique", "id": i, "event": event, "object": place, "head": "In"}


def AT(i, event, place, preposition="in"):
    return {"t": "location", "id": i, "event": event, "place": place, "head": "Location", "preposition": preposition}


def row(text: str, instances: list, rid: str) -> dict:
    return {"id": rid, "text": text, "dataset": "sick", "doc": rid, "family": "f", "role": "mine",
            "reply": {"manifest_id": "test", "response": {"id": rid, "instances": instances, "unmapped": []}}}


def side(text: str, instances: list, rid: str = "s") -> AL.Side:
    s = AL.Side.of_record(row(text, instances, rid), CATALOG)
    assert s is not None, text
    return s


def described(s: AL.Side) -> dict:
    return RF.descriptions(s.graph, FORMS)


def candidates(x: AL.Side, y: AL.Side) -> list[dict]:
    phi = RF.correspondence(AL.align(x, y)["phi"], x.graph, y.graph)
    return RF.candidates_of_pair(phi, described(x), described(y), FORMS)[0]


SELL_I = [N("n1", "Priya"), W("x1", "canoe", definite=True), N("n2", "Omar"), W("x2", "harbour", definite=True),
          {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "recipient": "@n2", "object": "@x1", "tense": "past"},
          {"t": "manner", "id": "m1", "event": "@e1", "manner": "eagerly"}, AT("l1", "@e1", "@x2")]
BUY_I = [N("n1", "Omar"), W("x1", "canoe", definite=True), N("n2", "Priya"), W("x2", "harbour", definite=True),
         {"t": "acquisition", "id": "q1", "verb": "buy", "acquirer": "@n1", "object": "@x1", "source": "@n2", "tense": "past"}, AT("l1", "@q1", "@x2")]
SELL = side("Priya eagerly sold the canoe to Omar in the harbour.", SELL_I, "sell")
BUY = side("Omar bought the canoe from Priya in the harbour.", BUY_I, "buy")
RIDE_A = side("The jockey rode the pony in the paddock.", [W("x1", "jockey"), W("x2", "pony"), W("x3", "paddock"),
                                                           V("v1", "ride", "@x1", patient="@x2"), AT("l1", "@v1", "@x3")], "ride_a")
RIDE_T = side("The jockey was riding the pony in the paddock.", [W("x1", "jockey"), W("x2", "pony"), W("x3", "paddock"),
                                                                 M("v1", "ride", "@x1", moved="@x2"), AT("l1", "@v1", "@x3")], "ride_t")


class SlotTests(unittest.TestCase):
    def test_what_relates_an_individual_to_another_is_a_slot_and_a_manner_or_a_time_is_not(self):
        for head in ("Agent", "Patient", "Theme", "Goal", "Source", "Recipient", "Location", "Instrument", "PartOf", "Possession", "LocatedIn"):
            self.assertIn(head, RF.DECLARED)
        for head in ("Manner", "Direction", "Time", "Reciprocal", "Same", "Member", "Name"):
            self.assertNotIn(head, RF.DECLARED)
        self.assertTrue(RF.is_slot("In", "sk_pool_1", {"sk_pool_1": ["Entity"]}))                # a preposition's own relation
        self.assertTrue(RF.is_slot("To", "sk_omar_1", {}))                                       # "talk to Omar"
        self.assertFalse(RF.is_slot("To", "sk_swim_1", {"sk_swim_1": ["Event"]}))                # "came to swim": a purpose

    def test_the_doer_is_the_role_that_an_event_s_own_template_states_first(self):
        self.assertEqual(FORMS.frames["acquisition"][0], "Recipient")
        self.assertEqual(FORMS.frames["transfer"], ["Agent", "Recipient", "Theme"])
        self.assertIn("Goal", FORMS.own)
        self.assertNotIn("Location", FORMS.own)                                                  # a template of its own adds it

    def test_a_sentence_is_read_as_what_each_individual_bears_to_the_others(self):
        ride = described(RIDE_A)["sk_ride_1"]
        self.assertEqual((ride["class"], ride["by"], ride["event"]), ("ride", "Member", True))
        self.assertEqual(sorted(r for r, _ in ride["slots"]), ["Agent", "Location", "Patient"])
        self.assertTrue(all(ride["slots"].values()))                                             # all stated at the top level

    def test_what_is_denied_or_only_tried_is_read_and_is_not_at_the_top(self):
        not_caught = side("The girl did not catch the ball.", [W("x1", "girl"), W("x2", "ball"), V("v1", "catch", "@x1", patient="@x2"),
                                                               {"t": "negation", "id": "s1", "over": ["@v1"]}], "nc")
        denied = described(not_caught)["sk_catch_1"]
        self.assertEqual(sorted(denied["slots"]), [("Agent", "sk_girl_1"), ("Patient", "sk_ball_1")])
        self.assertFalse(denied["top"])
        tried = side("The girl tried to catch the ball.", [W("x1", "girl"), W("x2", "ball"),
                                                           {"t": "activity", "id": "v2", "verb": "catch", "actor": "@x1", "patient": "@x2", "tense": "present"},
                                                           {"t": "control", "id": "v1", "verb": "try", "subject": "@x1", "complement": ["@v2"],
                                                            "implication": "none", "tense": "past"}], "tr")
        catch = described(tried).get("sk_catch_1")
        self.assertIsNotNone(catch)
        self.assertFalse(catch["top"])
        self.assertFalse(any(catch["slots"].values()))


class CandidateTests(unittest.TestCase):
    def test_one_class_and_one_relation_that_changes(self):
        c, = candidates(RIDE_A, RIDE_T)
        self.assertEqual(c["key"], ("ride", "ride", (("Patient", "Theme"),)))
        self.assertFalse(c["second"])
        self.assertEqual(c["x"]["fillers"], {"Patient": ["sk_pony_1"]})

    def test_an_event_s_own_roles_change_together_and_an_added_relation_is_a_candidate_apart(self):
        who = [W("x1", "keeper"), W("x2", "parrot"), W("x3", "orchard")]
        a = side("The keeper caught the parrot in the orchard.", who + [V("v1", "catch", "@x1", patient="@x2"), IN("o1", "@v1", "@x3")], "ka")
        b = side("The keeper caught the parrot in the orchard.", who + [{"t": "acquisition", "id": "v1", "verb": "catch", "acquirer": "@x1", "object": "@x2",
                                                                         "tense": "past"},
                                                                        AT("l1", "@v1", "@x3")], "kb")
        self.assertEqual([c["key"][2] for c in candidates(a, b)], [(("Agent", "Recipient"), ("Patient", "Theme")), (("In", "Location"),)])

    def test_a_change_that_could_be_read_two_ways_is_counted_and_not_proposed(self):
        one = {"v": {"class": "tell", "event": True, "slots": {("Agent", "sk_a"): True, ("Agent", "sk_b"): True}}}
        two = {"v": {"class": "tell", "event": True, "slots": {("Theme", "sk_a"): True, ("Recipient", "sk_b"): True}}}
        same = {"v": "v", "sk_a": "sk_a", "sk_b": "sk_b"}
        self.assertEqual(RF.candidates_of_pair(same, one, two, FORMS), ([], 1))

    def test_slots_filled_alike_and_slots_that_are_not(self):
        def slot(**fillers):
            return {"event": True, "families": set(range(6)), "fillers": {f: set(range(n)) for f, n in fillers.items()}}
        slots = {("ride", "Patient"): slot(pony=2, donkey=1), ("ride", "Theme"): slot(pony=2, donkey=1), ("ride", "Agent"): slot(jockey=3),
                 ("ride", "Goal"): slot(**{"<name>": 4})}
        like = RF.Similarity(slots)
        self.assertEqual(like.of(("ride", "Patient"), ("ride", "Theme")), (1.0, ["donkey", "pony"]))
        self.assertEqual(like.of(("ride", "Patient"), ("ride", "Agent")), (0.0, []))
        self.assertEqual(like.of(("ride", "Patient"), ("ride", "Goal")), (None, []))                # names say nothing of a class
        self.assertEqual(like.most_alike(slots)["one_class"][0], [1.0, "ride.Patient", "ride.Theme", ["donkey", "pony"]])

    def test_a_unit_is_of_a_second_event_if_any_sentence_shows_that_the_doer_changes(self):
        side_ = {"anchor": "e", "fillers": {}}
        found = [([{"key": ("a", "b", (("Agent", "Source"),)), "event": True, "second": second, "x": side_, "y": side_}], 0) for second in (True, False)]
        pairs = [{"pair": str(k), "family": "f", "dataset": "sick", "x": "s", "y": "t", "alignment": {"phi": {}}} for k in range(2)]
        with mock.patch.object(RF, "candidates_of_pair", side_effect=found):
            (u,), _n = RF.units_of(pairs, {"s": {"atoms": []}, "t": {"atoms": []}}, {"s": {}, "t": {}}, FORMS)
        self.assertEqual((u["second"], len(u["occurrences"])), (True, 2))

    def test_two_classes_make_one_mapping_with_the_roles_that_stay_and_a_second_event_where_the_doer_changes(self):
        c, = candidates(SELL, BUY)                                                               # Priya is paired by her name alone
        self.assertEqual(c["key"], ("sell", "buy", (("Agent", "Source"), ("Recipient", "Recipient"), ("Theme", "Theme"))))
        self.assertTrue(c["second"])
        self.assertEqual(AL.align(SELL, BUY)["phi"].get("sk_priya_1"), None)

    def test_two_classes_with_the_same_doer_are_one_event(self):
        put = side("The boy put the hat on the snowman.", [W("x1", "boy"), W("x2", "hat"), W("x3", "snowman"), M("v1", "put", "@x1", moved="@x2", goal="@x3")], "p")
        place = side("The boy placed the hat on the snowman.", [W("x1", "boy"), W("x2", "hat"), W("x3", "snowman"), M("v1", "place", "@x1", moved="@x2"),
                                                                AT("l1", "@v1", "@x3", "on")], "q")
        c, = candidates(put, place)
        self.assertEqual(c["key"], ("put", "place", (("Agent", "Agent"), ("Goal", "Location"), ("Theme", "Theme"))))
        self.assertFalse(c["second"])

    def test_a_name_that_two_bear_pairs_nobody(self):
        two = {"atoms": [{"head": "Name", "args": ["sk_a", '"Omar"']}, {"head": "Name", "args": ["sk_b", '"Omar"']}]}
        one = {"atoms": [{"head": "Name", "args": ["sk_c", '"Omar"']}]}
        self.assertEqual(RF.correspondence({}, two, one), {})
        self.assertEqual(RF.correspondence({}, one, one), {"sk_c": "sk_c"})


class RuleTests(unittest.TestCase):
    def unit(self, a, b, mapping, event=True, second=False):
        return {"name": RF.unit_name(a, b, mapping), "a": a, "b": b, "map": [list(p) for p in mapping], "event": event, "second": second, "occurrences": []}

    def test_a_thing_is_stated_of_one_or_of_several(self):
        d = RF.directed(self.unit("hand", "hand", [("PartOf", "Possession")], event=False), "back")
        self.assertEqual(len(d["rules"]), 2)
        self.assertIn("(Implication (And (Member $x hand) (Possession $x $p1)) (PartOf $x $p1))", d["rules"][0])
        self.assertIn("(GroupOf $x hand)", d["rules"][1])

    def test_a_second_event_is_made_from_the_first_with_its_time_and_place_and_nothing_else(self):
        u = self.unit("sell", "buy", [("Agent", "Source"), ("Recipient", "Recipient"), ("Theme", "Theme")], second=True)
        d = RF.directed(u, "forward")
        self.assertEqual(len(d["rules"]), 1)
        self.assertIn("(Member (sk_p52_buy $e) buy)", d["rules"][0])
        self.assertEqual(set(d["carry"]), set(RF.CARRIED))
        rules = RF.loaded(d, ["(: a (Past sk_sell_1) (STV 1.0 0.99))", "(: b (Location sk_sell_1 sk_harbour_1) (STV 1.0 0.99))"])
        self.assertEqual(len(rules), 3)                                                          # no Future, no Time, no Ongoing to carry
        self.assertFalse(any("Manner" in r for r in d["carry"].values()))

    def test_a_rule_is_named_by_its_text(self):
        one, two = (RF.directed(self.unit("ride", "ride", [("Patient", "Theme")]), w)["rules"][0] for w in RF.DIRS)
        self.assertNotEqual(one.split(" ", 2)[1], two.split(" ", 2)[1])
        self.assertEqual(one, RF.directed(self.unit("ride", "ride", [("Patient", "Theme")]), "forward")["rules"][0])


class ContrastTests(unittest.TestCase):
    def asked_of(self, x, y, way, k=0):
        c = candidates(x, y)[k]
        a, b, m = c["key"]
        back = (b, a, RF._flipped(m))
        key = c["key"] if c["key"] <= back else back
        u = {"name": RF.unit_name(*key), "a": key[0], "b": key[1], "map": [list(p) for p in key[2]], "event": c["event"], "second": c["second"], "occurrences": []}
        src = (x, c["x"]) if (way == "forward") == (c["key"] == key) else (y, c["y"])
        d = RF.directed(u, way)
        ds = described(src[0])
        return d, RF.contrast(d, {"sentence": "s", **src[1]}, RF.scene(src[0].graph, ds[src[1]["anchor"]], src[1]["anchor"]))

    def test_every_test_is_asked_and_the_denied_scene_holds_no_claim_of_the_first_description(self):
        d, t = self.asked_of(RIDE_A, RIDE_T, "forward")
        self.assertEqual({q["test"] for q in t["questions"]}, set(RF.TESTS))
        self.assertIn("(Patient sk_ride_1 sk_pony_1)", " ".join(t["plain"]))
        denied = [s for s in t["denied"] if "(Not " in s]
        self.assertEqual(len(denied), 1)
        self.assertFalse(any(s.startswith("(: c") and "(Patient sk_ride_1 sk_pony_1)" in s and "(Not " not in s for s in t["denied"]))
        wanted = [q["q"] for q in t["questions"] if q["want"] == "+"]
        self.assertEqual(wanted, ["(: $prf (Theme sk_ride_1 sk_pony_1) $tv)"])

    def test_the_sentence_with_two_participants_exchanged_is_asked(self):
        _d, t = self.asked_of(RIDE_A, RIDE_T, "forward")
        self.assertIn("(: $prf (And (Patient sk_ride_1 sk_jockey_1) (Agent sk_ride_1 sk_pony_1)) $tv)", [q["q"] for q in t["questions"] if q["test"] == "swap"])

    def test_a_rule_that_has_lost_a_part_is_refuted(self):
        def refuted(rule, t):
            job = {"id": "j", "statements": t["plain"], "queries": [{**q, "id": str(k)} for k, q in enumerate(t["questions"]) if q["in"] == "plain"]}
            answers = Oracle.answer(job, [rule])
            return {q["test"] for q in job["queries"] if RF.read_test(q, answers, PARAMS)[0] == "fail"}
        d, t = self.asked_of(RIDE_A, RIDE_T, "forward")
        rule, = d["rules"]
        self.assertEqual(refuted(rule, t), set())
        self.assertEqual(refuted(rule.replace("(And (Member $e ride) (Patient $e $p1))", "(Patient $e $p1)"), t), {"third_entity"})     # for any verb
        self.assertEqual(refuted(rule.replace("(Patient $e $p1)", "(Agent $e $p1)"), t), {"original", "swap"})                          # the wrong role
        self.assertEqual(refuted(rule.replace("(Patient $e $p1)", "(Beneficiary $e $p1)"), t), {"original", "third_entity"})            # anyone there
        for x, y, way in ((SELL, BUY, "back"), (BUY, SELL, "forward")):                                                                 # a second event too
            d, t = self.asked_of(x, y, way)
            self.assertIn("(Member sk_other_1 greet)", " ".join(t["plain"]))
            bare = d["rules"][0].replace(f"(Member $e {d['a']}) ", "")
            self.assertIn("third_entity", refuted(bare, t))

    def test_what_the_scene_already_states_is_not_asked_not_to_follow(self):
        d, t = self.asked_of(RIDE_A, RIDE_T, "forward")
        self.assertNotIn("(: $prf (Agent sk_ride_1 sk_jockey_1) $tv)", [q["q"] for q in t["questions"]])

    def test_a_second_event_keeps_the_place_and_leaves_the_doer_s_manner(self):
        d, t = self.asked_of(SELL, BUY, "back")
        self.assertEqual((d["a"], d["b"]), ("sell", "buy"))
        manner = [q for q in t["questions"] if q["test"] == "modifier"]
        self.assertTrue(any("(Manner $q eagerly)" in q["q"] and q["want"] == "none" for q in manner))
        self.assertTrue(any("(Past $q)" in q["q"] and "(Location $q sk_harbour_1)" in q["q"] and q["want"] == "+" for q in manner))

    def test_the_class_of_several_is_asked_of_several(self):
        d = RF.directed({"name": "n", "a": "biscuit", "b": "remainder", "map": [["SubsetOf", "PartOf"]], "event": False, "second": False}, "forward")
        atoms = [["GroupOf", "sk_g", "biscuit"], ["SubsetOf", "sk_g", "sk_batch"], ["GroupOf", "sk_batch", "biscuit"]]
        t = RF.contrast(d, {"anchor": "sk_g", "fillers": {"SubsetOf": ["sk_batch"]}}, atoms)
        q = next(x for x in t["questions"] if x["test"] == "original")
        self.assertEqual(q["q"], "(: $prf (And (GroupOf sk_g remainder) (PartOf sk_g sk_batch)) $tv)")
        self.assertIn(("GroupOf", "remainder"), RF.closure_of(atoms, "sk_g", [d]))

    def test_an_unanswered_question_is_undecided_and_never_a_pass(self):
        q = {"id": "x", "test": "swap", "want": "none", "q": "q"}
        self.assertEqual(RF.read_test(q, {"x": []}, PARAMS)[0], "pass")
        self.assertEqual(RF.read_test(q, {"x": ["(: (by p52_1 c1) (Theme a b) (STV 1.0 0.9))"]}, PARAMS)[0], "fail")
        self.assertEqual(RF.read_test(q, {"x": ["(: (by subset_is_part c1) (Theme a b) (STV 1.0 0.9))"]}, PARAMS)[0], "pass")    # no mined rule's doing
        for answers in ({}, {"x": ["ERROR timeout"]}, {"x": ["ERROR Stack limit (1.0Gb) exceeded"]}):
            self.assertEqual(RF.read_test(q, answers, PARAMS)[0], "undecided")
        self.assertEqual(RF.read_test({**q, "want": "+"}, {"x": []}, PARAMS)[0], "fail")
        mixed = {"x": ["(: (by p52_1 c1) (Theme a b) (STV 1.0 0.9))", "(: c2 (Theme a b) (STV 0.0 0.9))"]}                  # one proof for, one against
        self.assertEqual([RF.read_test({**q, "want": w}, mixed, PARAMS)[0] for w in ("+", "none")], ["pass", "fail"])


class ClashTests(unittest.TestCase):
    def test_an_event_whose_two_relations_hold_two_participants_refutes_the_mapping(self):
        jump = side("The frog jumped into the pool in the garden.", [W("x1", "frog"), W("x2", "pool"), W("x3", "garden"),
                                                                     M("v1", "jump", "@x1", goal="@x2"), AT("l1", "@v1", "@x3")], "j")
        pour = side("The waiter poured the syrup into the bowl.", [W("x1", "waiter"), W("x2", "syrup"), W("x3", "bowl"),
                                                                   M("v1", "pour", "@x1", moved="@x2", goal="@x3")], "o")
        described_all = {"j": described(jump), "o": described(pour)}
        for cls, n, clashes in (("jump", 1, 1), ("pour", 1, 0)):
            u = {"name": "", "a": cls, "b": cls, "map": [["Goal", "Location"]], "event": True, "second": False}
            got = RF.clash(RF.directed(u, "forward"), described_all, {})
            self.assertEqual((got["sources"], len(got["clashes"])), (n, clashes))
        c = RF.clash(RF.directed({"name": "", "a": "jump", "b": "jump", "map": [["Goal", "Location"]], "event": True, "second": False}, "back"), described_all, {})
        self.assertEqual(c["clashes"][0]["holds"], ["sk_pool_1"])                                # and so is its reverse

        units = [U("pour", "pour", [("Goal", "Location")], [("f1", "yes")]), U("hop", "hop", [("Goal", "Location")], [("f2", "no")]),
                 U("ride", "ride", [("Patient", "Theme")], [("f3", "yes")]), U("tow", "tow", [("Patient", "Theme")], [("f5", "yes")]),
                 U("buy", "sell", [("Source", "Agent")], [("f6", "yes")]), U("ask", "ask", [("Agent", "Recipient")], [("f4", "yes")])]
        goes, done, asks_ = RF.over_every_class(units, described_all, {}, FORMS)                 # whatever the class: a measurement
        self.assertEqual((goes["classes"], [(goes[w]["sources"], goes[w]["n"]) for w in RF.DIRS]), (["pour"], [(2, 1), (1, 1)]))
        self.assertEqual((goes["forward"]["example"]["anchor"], done["classes"]), ("sk_jump_1", ["ride", "tow"]))
        self.assertEqual((goes["stated_together"], done["stated_together"]), (None, []))         # no event template states a Patient and a Theme
        self.assertIn("transfer", asks_["stated_together"])


def U(name_a, name_b, mapping, occurrences, second=False, clash=0, uid="U1"):
    return {"id": uid, "name": RF.unit_name(name_a, name_b, mapping), "a": name_a, "b": name_b, "map": [list(p) for p in mapping], "event": True, "second": second,
            "occurrences": [{"pair": f"{f}-{i}", "family": f, "label": lab} for i, (f, lab) in enumerate(occurrences)],
            "clash": {w: {"sources": 1, "clashes": [{}] * clash} for w in RF.DIRS}}


class AdmissionTests(unittest.TestCase):
    P2T = [("Patient", "Theme")]

    def test_one_class_needs_its_own_family_and_its_change_two_families_over_the_classes(self):
        ride, drive = U("ride", "ride", self.P2T, [("f1", "yes"), ("f1", "yes")], uid="U1"), U("drive", "drive", self.P2T, [("f2", "yes")], uid="U2")
        s = RF.support(ride, [ride, drive], PARAMS)
        self.assertEqual((len(s["own"]), len(s["change"]), s["classes"], s["enough"]), (1, 2, ["drive", "ride"], True))
        self.assertFalse(RF.support(ride, [ride], PARAMS)["enough"])                             # its change is one family's
        pour = U("pour", "pour", [("Goal", "Location")], [("f3", "yes"), ("f4", "yes")], uid="U3")
        self.assertFalse(RF.support(ride, [ride, pour], PARAMS)["enough"])                       # … and another change says nothing for it
        loose = U("ride", "ride", self.P2T, [("f1", "loose"), ("f2", "no")], uid="U1")
        self.assertEqual(RF.support(loose, [loose, drive], PARAMS)["own"], [])
        self.assertTrue(RF.support(loose, [loose, drive], PARAMS, loose=True)["enough"])

    def test_two_classes_need_two_families_of_their_own(self):
        pair = [("Agent", "Agent"), ("Goal", "Location")]
        one, two = (U("put", "place", pair, [(f, "yes") for f in fams]) for fams in (["f1"], ["f1", "f2"]))
        self.assertFalse(RF.support(one, [one], PARAMS)["enough"])
        self.assertTrue(RF.support(two, [two], PARAMS)["enough"])

    def test_the_status_of_a_unit(self):
        none, fail = {w: [] for w in RF.DIRS}, {w: ["clash"] for w in RF.DIRS}
        some, enough = {"own": ["f1"], "enough": False}, {"own": ["f1"], "enough": True}
        self.assertEqual(RF.status_of({}, {"own": [], "enough": False}, fail, none), ("note", []))
        self.assertEqual(RF.status_of({}, enough, none, none), ("admitted", ["forward", "back"]))
        self.assertEqual(RF.status_of({}, enough, fail, none), ("rejected", []))
        self.assertEqual(RF.status_of({}, some, none, none), ("candidate", []))
        self.assertEqual(RF.status_of({}, enough, {"forward": [], "back": ["labels"]}, none), ("split", ["forward"]))
        self.assertEqual(RF.status_of({}, enough, none, {"forward": ["test swap"], "back": []}), ("split", ["back"]))
        self.assertEqual(RF.status_of({}, enough, none, {w: ["labels"] for w in RF.DIRS}), ("candidate", []))

    def test_only_what_a_failing_direction_misses_is_asked_again(self):
        pr = {"pair": "p", "queries": {"x>y": [{"id": "a", "sign": "+"}, {"id": "b", "sign": "+"}]}}

        def first(verdict, *missing):
            return {"p": {"directions": {"x>y": {"verdict": verdict, "missing": list(missing)}}}}
        self.assertEqual([[q["id"] for q in RF.left(pr, "x>y", f)] for f in (first("fails", "b"), first("holds"), first("contradicts", "b"))], [["b"], [], []])
        answers = {"e:b": ["(: (by p52_1 c1) (Theme a b) (STV 1.0 0.9))"]}
        self.assertEqual([RF._verdict(pr, "x>y", f, answers, "e:", PARAMS) for f in (first("fails", "b"), first("fails", "a", "b"), first("contradicts", "b"))],
                         ["holds", "fails", "contradicts"])

    def test_the_labels_as_the_method_reads_them(self):
        def pair(dataset, **labels):
            return {"dataset": dataset, "labels": labels}
        one_way = {"label": "entailment", "ab": "A_entails_B", "ba": "B_neutral_A"}
        self.assertEqual([RF.label_word(p, ["mrpc"]) for p in (pair("mrpc", label=1), pair("mrpc", label=0), pair("sick", **BOTH), pair("sick", **one_way))],
                         ["loose", "no", "yes", "no"])
        for dataset in ("sick", "gluediag"):
            p = pair(dataset, **one_way)
            self.assertEqual(([RF.direction_label(p, dr) for dr in PA.DIRS], RF.is_yes(p)), (["entails", "neutral"], False))
            self.assertEqual([RF.denied(p, dr) for dr in PA.DIRS], [False, True])
        self.assertEqual([RF.denied(pair("mrpc", label=0), dr) for dr in PA.DIRS], [False, False])              # no label of a direction

    def test_what_speaks_against_a_direction_and_what_leaves_it_open(self):
        u = U("ride", "ride", self.P2T, [("f1", "yes"), ("f2", "yes")], uid="U1")
        fwd = RF.directed(u, "forward")["rules"][0].split(" ", 2)[1]

        def status(outcome=None, clash=(), found=None):
            tests = {("U1", w): {"by": {}, "problems": [{"test": "swap", "outcome": outcome}] if outcome and w == "forward" else []} for w in RF.DIRS}
            v = {**u, "clash": {w: {"sources": 1, "clashes": [{}] if w in clash else []} for w in RF.DIRS}}
            d = RF.decide([v], tests, {"U1": found} if found else {}, PARAMS)["U1"]
            return d["status"], d["ways"]
        self.assertEqual(status(), ("admitted", ["forward", "back"]))
        self.assertEqual(status("fail"), ("split", ["back"]))
        self.assertEqual(status("undecided"), ("split", ["back"]))                                # not admitted on a question nobody answered
        self.assertEqual(status(clash=["back"]), ("split", ["forward"]))
        self.assertEqual(status(clash=RF.DIRS), ("rejected", []))
        self.assertEqual(status(found={"violations": [{"by": [fwd]}], "unanswered": 0}), ("split", ["back"]))
        self.assertEqual(status(found={"violations": [], "unanswered": 1}), ("candidate", []))

    def test_round_2_asks_what_the_labels_deny_and_what_the_unit_was_proposed_from(self):
        sick = {"pair": "p", "dataset": "sick", "labels": {"label": "entailment", "ab": "A_entails_B", "ba": "B_neutral_A"}}
        no, yes = ({"pair": q, "dataset": "mrpc", "labels": {"label": v}} for q, v in (("q", 0), ("r", 1)))
        self.assertEqual([RF.asked_for(sick, dr, set()) for dr in PA.DIRS], [None, "boundary"])
        self.assertEqual([RF.asked_for(sick, dr, {"p"}) for dr in PA.DIRS], ["support", "support"])
        self.assertEqual([RF.asked_for(x, dr, set()) for x in (no, yes) for dr in PA.DIRS], ["boundary", "boundary", None, None])

    def test_an_error_leaves_a_unit_open_only_where_a_label_denies_the_direction(self):
        u = U("ride", "ride", self.P2T, [("f1", "yes"), ("f2", "yes")], uid="U1")
        pr = {"pair": "p", "dataset": "sick", "family": "f", "labels": {"label": "neutral", "ab": "A_neutral_B", "ba": "B_neutral_A"},
              "queries": {dr: [{"id": f"p|{dr}|0", "sign": "+"}] for dr in PA.DIRS}}
        first = {"p": {"directions": {dr: {"verdict": "fails", "missing": [f"p|{dr}|0"]} for dr in PA.DIRS}}}
        for kind, n, status in (("boundary", 1, "candidate"), ("support", 0, "admitted")):
            jobs = [{"id": "s|1|p|x>y", "kind": kind, "queries": [{"id": "s1:p|x>y|0", "q": "q"}]}]
            found = RF.boundary([u], jobs, {"s1:p|x>y|0": ["ERROR timeout"]}, {"p": pr}, first, PARAMS)
            self.assertEqual((found["U1"]["unanswered"], RF.decide([u], {}, found, PARAMS)["U1"]["status"]), (n, status))

    def test_a_pair_is_made_equivalent_with_the_direction_that_held_before(self):
        u = U("ride", "ride", self.P2T, [("f1", "yes")], uid="U1")
        pr = {"pair": "p", "dataset": "sick", "family": "f", "labels": BOTH, "queries": {dr: [{"id": f"p|{dr}|0", "sign": "+"}] for dr in PA.DIRS}}
        jobs = [{"id": "s|1|p|x>y", "kind": "support", "queries": [{"id": "s1:p|x>y|0", "q": "q"}]}]
        answers = {"s1:p|x>y|0": ["(: (by p52_1 c1) (Theme a b) (STV 1.0 0.9))"]}
        for other, made in (("holds", ["p"]), ("fails", [])):
            first = {"p": {"directions": {"x>y": {"verdict": "fails", "missing": ["p|x>y|0"]}, "y>x": {"verdict": other, "missing": []}}}}
            b = RF.boundary([u], jobs, answers, {"p": pr}, first, PARAMS)["U1"]
            self.assertEqual(([x["pair"] for x in b["support"]], b["applies"], b["violations"]), (made, 1, []))

    def test_a_proof_that_names_no_rule_is_put_down_to_both_directions(self):
        u = U("ride", "ride", self.P2T, [])
        ds = [RF.directed(u, w) for w in RF.DIRS]
        name = ds[0]["rules"][0].split(" ", 2)[1]
        self.assertEqual([len(RF.blamed(d, [{"by": []}])) for d in ds], [1, 1])
        self.assertEqual([len(RF.blamed(d, [{"by": [name]}])) for d in ds], [1, 0])

    def test_a_denied_direction_that_comes_to_hold_is_the_violation_of_the_direction_whose_rule_proves_it(self):
        u = U("hand", "hand", [("PartOf", "Possession")], [], uid="U1")
        pr = {"pair": "p", "dataset": "sick", "family": "f", "labels": {"label": "entailment", "ab": "A_entails_B", "ba": "B_neutral_A"},
              "queries": {dr: [{"id": f"p|{dr}|0", "sign": "+"}] for dr in PA.DIRS}}
        first = {"p": {"directions": {dr: {"verdict": "fails", "missing": [f"p|{dr}|0"]} for dr in PA.DIRS}}}
        fwd, back = (RF.directed(u, w) for w in RF.DIRS)
        name = back["rules"][0].split(" ", 2)[1]
        jobs = [{"id": f"s|1|p|{dr}", "kind": "boundary", "queries": [{"id": f"s1:p|{dr}|0", "q": "q"}]} for dr in PA.DIRS]
        answers = {"s1:p|y>x|0": [f"(: ({name} x) (PartOf a b) (STV 1.0 0.9))"], "s1:p|x>y|0": []}
        b = RF.boundary([u], jobs, answers, {"p": pr}, first, PARAMS)["U1"]
        self.assertEqual([v["dir"] for v in b["violations"]], ["y>x"])
        self.assertEqual((RF.blamed(fwd, b["violations"]), len(RF.blamed(back, b["violations"]))), ([], 1))
        mrpc = {**pr, "dataset": "mrpc", "labels": {"label": 0}}
        self.assertEqual(RF.boundary([u], jobs, answers, {"p": mrpc}, first, PARAMS)["U1"]["violations"], [])      # one direction of a no pair
        both = {**answers, "s1:p|x>y|0": [f"(: ({fwd['rules'][0].split(' ', 2)[1]} x) (Possession a b) (STV 1.0 0.9))"]}
        v = RF.boundary([u], jobs, both, {"p": mrpc}, first, PARAMS)["U1"]["violations"]
        self.assertEqual(([x["dir"] for x in v], len(RF.blamed(fwd, v)), len(RF.blamed(back, v))), (["both"], 1, 1))

    def test_a_question_without_an_answer_is_counted_whatever_the_reason(self):
        jobs = [{"id": "a", "queries": [{"id": "a0"}, {"id": "a1"}, {"id": "a2"}]}, {"id": "b", "queries": [{"id": "b0"}]}]
        self.assertEqual(RF.unanswered(jobs, {"a0": [], "a1": ["ERROR stalled"], "a2": ["(: x (P a) (STV 1.0 0.9))"]}), 2)


class TogetherTests(unittest.TestCase):
    def d(self, cls, mapping, way="forward"):
        return RF.directed({"name": f"{cls} {mapping}", "a": cls, "b": cls, "map": [list(p) for p in mapping], "event": True, "second": False}, way)

    def test_two_units_of_one_class_that_meet_are_a_chain(self):
        a, b = self.d("pour", [("In", "Location")]), self.d("pour", [("Location", "Goal")])
        self.assertEqual([(c["from"], c["by_way_of"], c["to"]) for c in RF.chains([a, b])], [("pour.In", "pour.Location", "pour.Goal")])
        self.assertEqual(RF.chains([a, self.d("fly", [("Location", "Goal")])]), [])
        self.assertEqual(RF.chains([a, b, self.d("pour", [("In", "Goal")])]), [])                # said by a unit of its own

    def test_of_two_units_that_meet_the_one_with_fewer_families_is_held_back(self):
        few, many = U("pour", "pour", [("In", "Location")], [("f1", "yes"), ("f2", "yes")], uid="U1"), \
            U("pour", "pour", [("Location", "Goal")], [(f"g{k}", "yes") for k in range(5)], uid="U2")
        for units, weakest in (([few, many], "U1"), ([{**few, "id": "U2"}, {**many, "id": "U1"}], "U2")):
            main = RF.decide(units, {}, {}, PARAMS)
            held = RF.hold_back_chains(main, {u["id"]: u for u in units})
            self.assertEqual(([h["unit"] for h in held], main[weakest]["status"], main[weakest]["ways"]), ([weakest], "candidate", []))
            self.assertEqual([d["status"] for uid, d in main.items() if uid != weakest], ["admitted"])

    def test_what_fails_together_is_put_down_to_the_other_unit_with_the_fewest_families(self):
        decided = {uid: {"support": {"own": ["f"] * n}} for uid, n in (("U1", 3), ("U2", 1), ("U3", 2))}
        owner = {"p52_one": "U1", "p52_two": "U2", "p52_three": "U3"}

        def dropped(*names):
            problem = {"test": "together", "outcome": "fail", "proof": [f"(: (by {' '.join(names)}) (Theme a b) (STV 1.0 0.9))"] if names else []}
            return list(RF.fail_together({("U1", "forward"): {"problems": [problem]}, ("U3", "back"): {"problems": []}}, decided, owner))
        self.assertEqual(dropped("p52_one", "p52_three", "p52_two"), ["U2"])
        self.assertEqual(dropped("p52_one", "p52_three"), ["U3"])
        self.assertEqual(dropped("p52_one"), ["U1"])
        self.assertEqual(dropped(), ["U1"])

    def test_the_joint_round_asks_for_what_the_mappings_do_not_give(self):
        c, = candidates(RIDE_A, RIDE_T)
        ride = {**U("ride", "ride", [("Patient", "Theme")], []), "occurrences": [{"pair": "p", "forward": {"sentence": "ride_a", **c["x"]}}]}
        cut = U("slice", "cut", [("Patient", "Patient")], [], uid="U2")
        S = types.SimpleNamespace(graphs={"ride_a": RIDE_A.graph}, described={"ride_a": described(RIDE_A)})
        rewrite = f"(: p54_1 (Implication (Member $v1 jockey) (Member $v1 rider)) {self.TV})"
        jobs = RF.joint_jobs([ride, cut], [RF.directed(ride, "forward"), RF.directed(cut, "forward")], S, [rewrite])
        plain = next(j for j in jobs if j["id"].endswith("plain"))
        together = {q["q"] for q in plain["queries"] if q["test"] == "together"}
        self.assertIn("(: $prf (Theme sk_ride_1 sk_jockey_1) $tv)", together)
        self.assertIn("(: $prf (Member sk_ride_1 cut) $tv)", together)                             # a riding is no cutting
        self.assertNotIn("(: $prf (Theme sk_ride_1 sk_pony_1) $tv)", together)                     # the mapping gives it
        self.assertEqual(plain["extra"], RF.directed(ride, "forward")["rules"] + [rewrite])        # nothing here is sliced

    def test_a_second_event_s_rules_are_handed_on_in_the_direction_asked_for(self):
        u = U("buy", "sell", [("Recipient", "Agent"), ("Source", "Recipient")], [], second=True)
        ds = [RF.directed(u, w) for w in RF.DIRS]
        self.assertEqual(RF.rules_for(ds, {"buy", "sell"}, [], ["(: $prf (And (Member $q sell) (Agent $q sk_x)) $tv)"]), ds[0]["rules"])
        self.assertEqual(RF.rules_for(ds, {"buy", "sell"}, [], ["(: $prf (And (Member $q buy) (Source $q sk_x)) $tv)"]), ds[1]["rules"])

    def test_the_rules_together_give_a_scene_what_the_mappings_say(self):
        atoms = [["Member", "sk_e", "catch"], ["Agent", "sk_e", "sk_dog"], ["Patient", "sk_e", "sk_ball"], ["In", "sk_e", "sk_park"]]
        got = RF.closure_of(atoms, "sk_e", [self.d("catch", [("Agent", "Recipient"), ("Patient", "Theme")]), self.d("catch", [("In", "Location")]),
                                            self.d("fly", [("In", "Goal")])])
        self.assertEqual(got - {(a[0], a[2]) for a in atoms}, {("Recipient", "sk_dog"), ("Theme", "sk_ball"), ("Location", "sk_park")})

    def test_only_a_rewrite_that_names_no_word_is_general(self):
        def rec(cid, *rules):
            return {"id": cid, "pattern": {"atoms": [cid], "members": [{"rules": list(rules)}]}}
        tv = "(CTV (STV 1.0 0.99) (STV 0.0 0.001))"
        records = [rec("g", f"(: p1 (Implication (Patient $v1 $v2) (Theme $v1 $v2)) {tv})"), rec("w", f"(: p2 (Implication (Member $v1 lady) (Member $v1 woman)) {tv})"),
                   rec("n", f"(: p3 (Implication (Member $v1 (Narrow $k1 (Member little))) (Member $v1 (Narrow $k1 (Member small)))) {tv})")]
        self.assertEqual([g["id"] for g in RF.general_units(records, ["g", "w", "n"])], ["g"])
        self.assertEqual(RF.general_units(records, ["w"]), [])

    TV = "(CTV (STV 1.0 0.99) (STV 0.0 0.001))"

    @staticmethod
    def space(*atoms):
        return [f"(: s{k} {a} (STV 1.0 0.99))" for k, a in enumerate(atoms)]

    def test_a_question_is_asked_again_where_a_rule_can_reach_it(self):
        part = f"(: partof_gives_located (Implication (PartOf $a $b) (LocatedIn $a $b)) {self.TV})"
        hand = RF.directed({"name": "h", "a": "hand", "b": "hand", "map": [["Possession", "PartOf"]], "event": False, "second": False}, "forward")
        reach = RF.Reach([part], hand["rules"])
        space = self.space("(Member sk_hand_1 hand)", "(Possession sk_hand_1 sk_cook_1)")
        self.assertTrue(reach.touches(space, ["(: $prf (PartOf sk_hand_1 sk_cook_1) $tv)"]))
        self.assertTrue(reach.touches(space, ["(: $prf (LocatedIn sk_hand_1 sk_cook_1) $tv)"]))        # through the background's rule
        self.assertFalse(reach.touches(space, ["(: $prf (Agent sk_cut_1 sk_cook_1) $tv)"]))
        self.assertFalse(reach.touches(self.space("(Member sk_foot_1 foot)"), ["(: $prf (PartOf sk_foot_1 sk_cook_1) $tv)"]))

    def test_the_class_a_rewrite_makes_is_followed(self):
        most = f"(: most_exceeds (Implication (And (Most $s $x $c) (Member $y $c)) (More $s $x $y)) {self.TV})"
        kin = f"(: kin_named (Implication (And (KinGender $w $g) (Kin $x $y) (Member $x $g)) (Member (sk_kin $x $y) $w)) {self.TV})"
        rewrite = f"(: p54_1 (Implication (Member $v1 lady) (Member $v1 woman)) {self.TV})"
        reach = RF.Reach([most, kin, "(: k1 (KinGender aunt woman) (STV 1.0 0.99))"], [rewrite])
        taller, named = ["(: $prf (More tall sk_x_1 sk_lady_1) $tv)"], ["(: $prf (Member $x aunt) $tv)"]
        lady = "(Member sk_lady_1 lady)"
        self.assertTrue(reach.touches(self.space(lady, "(Most tall sk_x_1 woman)"), taller))            # she is one of the women now
        self.assertFalse(reach.touches(self.space(lady), taller))                                       # nothing here says who is the tallest
        self.assertTrue(reach.touches(self.space(lady, "(Kin sk_lady_1 sk_boy_1)"), named))
        self.assertFalse(reach.touches(self.space(lady), ["(: $prf (Member sk_lady_1 cook) $tv)"]))
        generic = "(Implication (And (Member $x woman) (Bearer $x $y)) (Experiencer $y $x))"            # a rule of the sentence's own
        self.assertTrue(reach.touches(self.space(lady, generic, "(Bearer sk_lady_1 sk_s_1)"), ["(: $prf (Experiencer sk_s_1 sk_lady_1) $tv)"]))

    def test_a_job_loads_the_rules_of_a_class_that_a_rewrite_makes(self):
        rewrite = f"(: p54_1 (Implication (Member $v1 slice) (Member $v1 cut)) {self.TV})"
        cut = self.d("cut", [("Patient", "Theme")])
        words = RF.Reach([], cut["rules"] + [rewrite]).words(RF.tokens_of(self.space("(Member sk_e slice)", "(Patient sk_e sk_x)")))
        self.assertEqual(RF.rules_for([cut, self.d("ride", [("Patient", "Theme")])], words, [], ["(: $prf (Theme sk_e sk_x) $tv)"]), cut["rules"])


class Oracle:
    """The engine's answers worked out here, for spaces without a rule of their own: a job's plain facts, its mined rules
    applied to them until nothing is new, and a question answered by the facts that match it — with the rules behind
    them in the proof. Enough for the steps' plumbing; what the engine itself says is asked in ``OnTheEngine``."""
    parse = staticmethod(functools.lru_cache(maxsize=None)(ANS.parse))

    @staticmethod
    def match(pattern, term, env):
        if isinstance(pattern, str) and pattern.startswith("$"):
            if pattern in env:
                return env if env[pattern] == term else None
            return {**env, pattern: term}
        if isinstance(pattern, list):
            if not isinstance(term, list) or len(pattern) != len(term):
                return None
            for p, t in zip(pattern, term):
                env = Oracle.match(p, t, env)
                if env is None:
                    return None
            return env
        return env if pattern == term else None

    @staticmethod
    def envs(atoms, facts):
        out = [({}, frozenset())]
        for a in atoms:
            out = [(e2, why | facts[f]) for env, why in out for f in facts for e2 in [Oracle.match(a, Oracle.parse(f), {**env})] if e2 is not None]
        return out

    @staticmethod
    def bound(t, env):
        return env.get(t, t) if isinstance(t, str) else [Oracle.bound(x, env) for x in t]

    @staticmethod
    def atoms(t):
        return t[1:] if t[0] == "And" else [t]

    @staticmethod
    def answer(job, rules):
        facts = {}
        for st in job["statements"]:
            name, term, tv = ANS.statement_parts(st)
            if tv and tv[0] >= 0.5 and isinstance(term, list) and term[0] not in ("Not", "Implication", "Equivalence", "Or"):
                facts.update({ANS.render(a): frozenset() for a in Oracle.atoms(term)})
        for _ in range(4):
            for rule in rules:
                t = Oracle.parse(rule)
                for env, why in Oracle.envs(Oracle.atoms(t[2][1]), facts):
                    for c in Oracle.atoms(Oracle.bound(t[2][2], env)):
                        facts.setdefault(ANS.render(c), why | {t[1]})
        out = {}
        for q in job["queries"]:
            found = Oracle.envs(Oracle.atoms(ANS.parse(q["q"])[2]), facts) if "(Not " not in q["q"] and "Implication" not in q["q"] else []
            out[q["id"]] = [f"(: (by {' '.join(sorted(found[0][1])) or 'facts'}) (Holds x) (STV 1.0 0.95))"] if found else []
        return out

    @staticmethod
    def run(jobs, results, background, steps):
        bg = PA._json(background)
        fp = CH.background_fingerprint(bg)
        PA._write_jsonl(results, [{"id": j["id"], "job": CH.fingerprint(j, fp, steps), "refused": [],
                                   "results": Oracle.answer(j, list(j.get("extra") or []) + list(bg.get("rules") or []))} for j in PA._jsonl(jobs)])


BOTH = {"label": "entailment", "ab": "A_entails_B", "ba": "B_entails_A"}
ONE_WAY = {"label": "entailment", "ab": "A_entails_B", "ba": "B_neutral_A"}
NEITHER = {"label": "neutral", "ab": "A_neutral_B", "ba": "B_neutral_A"}


def three(a, b, c):
    return [W("x1", a), W("x2", b), W("x3", c)]


def acted(verb, *who):                                       # the one it is done to as its Patient …
    return three(*who) + [V("v1", verb, "@x1", patient="@x2"), AT("l1", "@v1", "@x3")]


def moved(verb, *who):                                       # … and as its Theme
    return three(*who) + [M("v1", verb, "@x1", moved="@x2"), AT("l1", "@v1", "@x3")]


def into(verb, *who):                                        # where it goes as its Goal …
    return three(*who) + [M("v1", verb, "@x1", moved="@x2", goal="@x3")]


def at(verb, *who):                                          # … and as its Location
    return three(*who) + [M("v1", verb, "@x1", moved="@x2"), AT("l1", "@v1", "@x3", "on")]


def asks(one, other):                                        # who asks whom, exchanged
    return [W("x1", one), W("x2", other), {"t": "communication", "id": "c1", "verb": "ask", "speaker": "@x1", "addressee": "@x2", "tense": "past"}]


UNMAPPED = {"code": "G00"}                                   # (no instance: something the parser could not map)
SMALL = [("m1", "f1", "mine", BOTH, acted("ride", "jockey", "pony", "paddock"), moved("ride", "jockey", "pony", "paddock")),
         ("m2", "f2", "mine", BOTH, acted("drive", "clerk", "van", "yard"), moved("drive", "clerk", "van", "yard")),
         ("m3", "f3", "mine", BOTH, into("pour", "waiter", "syrup", "waffle"), at("pour", "waiter", "syrup", "waffle")),
         ("m4", "f4", "mine", BOTH, into("sprinkle", "baker", "sugar", "bun"), at("sprinkle", "baker", "sugar", "bun")),
         ("m5", "f5", "mine", ONE_WAY, into("pour", "cook", "sauce", "plate"), at("pour", "cook", "sauce", "plate")),
         ("m6", "f6", "mine", NEITHER, into("throw", "child", "pebble", "pond"), at("throw", "child", "pebble", "pond")),
         ("w1", "f7", "mine", BOTH, acted("paint", "nurse", "cushion", "attic"), acted("paint", "nurse", "pillow", "attic")),
         ("w2", "f8", "mine", BOTH, acted("wash", "tailor", "cushion", "cellar"), acted("wash", "tailor", "pillow", "cellar")),
         ("e1", "g1", "evaluate", BOTH, acted("ride", "girl", "donkey", "meadow"), moved("ride", "girl", "donkey", "meadow")),
         ("e2", "g2", "evaluate", NEITHER, acted("push", "farmer", "cart", "lane"), moved("push", "farmer", "cart", "lane")),
         ("e3", "g3", "evaluate", BOTH, into("pour", "maid", "cream", "cake"), at("pour", "maid", "cream", "cake")),
         ("e4", "g4", "evaluate", BOTH, acted("drive", "porter", "cushion", "quay"), moved("drive", "porter", "pillow", "quay")),
         ("e5", "g5", "evaluate", NEITHER, acted("knit", "grocer", "scarf", "porch"), three("grocer", "scarf", "porch") + [UNMAPPED])]      # what is done is lost
CHECKED = [("k1", "h1", BOTH, acted("drive", "nurse", "jeep", "dune"), moved("drive", "nurse", "jeep", "dune")),
           ("k2", "h2", NEITHER, acted("pull", "sailor", "rope", "deck"), moved("pull", "sailor", "rope", "deck")),
           ("k3", "h3", NEITHER, asks("clerk", "judge"), asks("judge", "clerk")),
           ("k4", "h4", BOTH, acted("sew", "widow", "cushion", "porch"), acted("sew", "widow", "pillow", "porch")),
           ("k5", "h5", ONE_WAY, acted("mend", "uncle", "kettle", "shed"), moved("mend", "uncle", "kettle", "shed")),
           ("k6", "h6", ONE_WAY, moved("mend", "aunt", "lantern", "barn"), acted("mend", "aunt", "lantern", "barn")),
           ("k7", "h7", NEITHER, acted("polish", "miner", "helmet", "cabin"), three("miner", "helmet", "cabin") + [UNMAPPED])]


class PageTests(unittest.TestCase):
    def test_a_denied_direction_that_comes_to_hold_is_listed_even_where_the_two_views_agree(self):
        views = {v: {"scores": {"equivalent": 0, "holds": 0}, "relation_rules_answer": {}} for v in RF.VIEWS}
        b = {"pairs": 4, "missed_questions": 9, **views, "whole": {"pairs": 3, **views}, "in_part": {"pairs": 1, **views}}

        def moved_(pair, label, denied, general, in_place):
            return {"pair": pair, "dir": "x>y", "label": label, "denied": denied, "whole": pair != "p3", "before": "fails", "general": general,
                    "in_place": in_place, "rules": {"general": ["G"], "in_place": ["P"]}, "texts": ["one", "two"]}
        moves = [moved_("p1", "entails", False, "holds", "holds"), moved_("p2", "neutral", True, "holds", "holds"),
                 moved_("p3", "entails", False, "holds", "fails"), moved_("p4", "non-paraphrase", False, "holds", "holds")]
        lines = RF._share("A share", b, moves, "A note.")
        rows = [x for x in lines if x.startswith("| p") and not x.startswith("| pair")]
        self.assertEqual([r.split(" | ")[:6] for r in rows], [["| p2 x>y", "neutral", "whole", "holds", "holds", "P"],
                                                              ["| p3 x>y", "entails", "in part", "holds", "fails", "G"]])
        self.assertTrue(any(x.startswith("To be read, 2 directions") for x in lines))
        self.assertIn("- §5.4's admitted rewrites: 4 directions come to hold (entails 2, neutral 1, non-paraphrase 1)", lines)
        self.assertIn("- the two agree on every direction, and no denied one comes to hold", RF._share("A share", b, moves[:1], "A note."))

    def test_too_little_support_in_words(self):
        tests = {**{w: {"fails": [], "undecided": []} for w in RF.DIRS}, "together": {"held_back": []}}
        for classes, words in ((["hop"], "1 yes family of its own, 1 for its change over 1 class"), (["hop", "skip"], "1 yes family of its own, 1 for its change over 2 classes")):
            r = {"tests": tests, "support": {"families": 1, "change": 1, "classes": classes, "enough": False}}
            self.assertEqual(RF._why(r), "too little support: " + words)


def admitted(name: str, mapping: list, ways: list, uid: str) -> dict:
    """An admitted unit as the record of a run, as far as the review reads it."""
    u = U(name, name, mapping, [("f1", "yes")], uid=uid)
    return {"id": uid, "status": "admitted" if len(ways) == 2 else "split",
            "pattern": {"atoms": [u["name"]], "a": name, "b": name, "map": u["map"], "admitted": ways,
                        "rules": {w: RF.rules_of(RF.directed(u, w)) for w in RF.DIRS}}}


def names_of(record: dict, way: str) -> list[str]:
    return [r.split(" ", 2)[1] for r in record["pattern"]["rules"][way]]


def tables(lines: list[str]) -> list[list[str]]:
    """The tables of a page, each as its lines — after the check that every row has the cells of its first one."""
    out: list = []
    for prev, x in zip([""] + lines, lines):
        if x.startswith("|"):
            if not prev.startswith("|"):
                out.append([])
            out[-1].append(x)
    for rows in out:
        assert {x.count("|") for x in rows} == {rows[0].count("|")}, rows
    return out


class ReviewTests(unittest.TestCase):
    """The manual evaluation: a file written by hand after the mining, read beside what the method admitted."""

    def setUp(self):
        self.ride = admitted("ride", [("Patient", "Theme")], ["forward", "back"], "U1")
        self.pour = admitted("pour", [("Goal", "Location")], ["forward"], "U2")          # split: the other way was not admitted
        self.review = {"date": "2026-12-18", "read": "every sentence with the word", "verdicts": [
            {"rules": names_of(self.ride, "back"), "verdict": "remove", "reason": "nothing changes the pony", "conclusions": 3, "wrong": 1,
             "comes_back_with": "a premise that tells the senses apart",
             "examples": [{"sentence": "The jockey rode the pony.", "concludes": "(Patient sk_ride_1 sk_pony_1)", "then": "(Member sk_pony_1 changed)"}]},
            {"rules": names_of(self.pour, "forward"), "verdict": "keep", "remark": "where it goes is where it then is"},
            {"correspondence": "pour: Goal ⇄ Location", "direction": "Location → Goal", "rules": names_of(self.pour, "back"), "verdict": "keep"},
            {"rules": ["p52_000000000000"], "verdict": "remove", "reason": "a rule of another run"}]}

    def write(self, review) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(setattr, RF, "RUNS", RF.RUNS)
        RF.RUNS = tmp.name
        os.makedirs(os.path.join(tmp.name, "t"))
        if review is not None:
            with open(os.path.join(tmp.name, "t", RF.REVIEW), "w", encoding="utf-8") as fh:
                fh.write(review if isinstance(review, str) else json.dumps(review))

    def test_a_verdict_is_a_direction_s_by_the_names_of_its_rules(self):
        held = {"pair": "e1", "before": "fails", "in_place": "holds"}
        moves = {"sick": [{**held, "dir": "x>y", "rules": {"in_place": ["ride: Patient ⇄ Theme (back)", "cushion → pillow"]}},
                          {**held, "dir": "y>x", "rules": {"in_place": ["ride: Patient ⇄ Theme (forward)"]}},
                          {**held, "pair": "e2", "dir": "x>y", "in_place": "contradicts", "rules": {"in_place": ["ride: Patient ⇄ Theme (back)"]}}],     # it does not hold
                 "mrpc": []}
        got = RF.reviewed([self.ride, self.pour], self.review, moves)
        self.assertEqual([(d["correspondence"], d["direction"], d["verdict"]) for d in got["directions"]],
                         [("ride: Patient ⇄ Theme", "Patient → Theme", None), ("ride: Patient ⇄ Theme", "Theme → Patient", "remove"),
                          ("pour: Goal ⇄ Location", "Goal → Location", "keep")])
        self.assertEqual(got["counts"], {"admitted": 3, "keep": 1, "remove": 1, "not_reviewed": 1})
        self.assertEqual((got["file"], got["date"], got["read"]), (True, "2026-12-18", "every sentence with the word"))
        self.assertEqual(got["to_remove"], names_of(self.ride, "back"))
        self.assertEqual(got["directions"][1]["rules"], self.ride["pattern"]["rules"]["back"])            # the rules as the run has them
        self.assertEqual((got["directions"][1]["wrong"], got["directions"][2]["remark"]), (1, "where it goes is where it then is"))
        # a verdict on the way that was not admitted, and one on a rule this run does not have, are shown and bind nothing
        self.assertEqual([(v["rules"], v["rules_of"]) for v in got["unmatched"]], [(names_of(self.pour, "back"), None), (["p52_000000000000"], None)])
        self.assertEqual(got["holding_with_a_rule_to_remove"], {"sick": ["e1 x>y"], "mrpc": []})

    def test_a_verdict_whose_words_mean_another_direction_than_its_rules_binds_nothing(self):
        said = {"rules": names_of(self.ride, "back"), "verdict": "remove", "reason": "nothing changes the pony"}       # the rules of Theme → Patient
        for words in ({"direction": "Patient → Theme"}, {"correspondence": "drive: Patient ⇄ Theme"},
                      {"correspondence": "ride: Patient ⇄ Theme", "direction": "Theme -> Patient"}):
            with self.subTest(words):
                got = RF.reviewed([self.ride], {"verdicts": [{**said, **words}]}, {})
                self.assertEqual((got["counts"], got["to_remove"]), ({"admitted": 2, "keep": 0, "remove": 0, "not_reviewed": 2}, []))
                self.assertEqual([v["rules_of"] for v in got["unmatched"]], ["ride: Patient ⇄ Theme, Theme → Patient"])       # what was written under them
        for words in ({}, {"direction": "Theme → Patient"}, {"correspondence": "ride: Patient ⇄ Theme", "direction": "Theme → Patient"}):
            with self.subTest(words):
                got = RF.reviewed([self.ride], {"verdicts": [{**said, **words}]}, {})
                self.assertEqual((got["counts"]["remove"], got["unmatched"]), (1, []))
        lines = RF._review({"run": "t", "review": RF.reviewed([self.ride], {"verdicts": [{**said, "direction": "Patient → Theme"}]}, {})})
        self.assertIn("| — | Patient → Theme | remove | " + ", ".join(f"`{n}`" for n in names_of(self.ride, "back"))
                      + " | ride: Patient ⇄ Theme, Theme → Patient | nothing changes the pony |", lines)

    def test_a_verdict_on_a_part_of_a_direction_s_rules_is_no_verdict_on_it(self):
        hand = {**admitted("hand", [("PartOf", "Possession")], ["forward", "back"], "U3")}
        hand["pattern"]["rules"] = {w: RF.rules_of(RF.directed({**U("hand", "hand", [("PartOf", "Possession")], [("f1", "yes")]), "event": False}, w)) for w in RF.DIRS}
        one, both = names_of(hand, "back")[:1], names_of(hand, "back")
        self.assertEqual(len(both), 2)                                                                    # a thing is stated of one or of several
        got = RF.reviewed([hand], {"verdicts": [{"rules": one, "verdict": "remove", "reason": "of one alone"}]}, {})
        self.assertEqual((got["counts"]["not_reviewed"], len(got["unmatched"])), (2, 1))
        got = RF.reviewed([hand], {"verdicts": [{"rules": both[::-1], "verdict": "remove", "reason": "of both, in any order"}]}, {})
        self.assertEqual((got["counts"]["remove"], got["unmatched"]), (1, []))

    def test_without_a_review_every_direction_is_unread(self):
        got = RF.reviewed([self.ride, self.pour], None, {"sick": []})
        self.assertEqual((got["file"], got["counts"], got["to_remove"], got["unmatched"]),
                         (False, {"admitted": 3, "keep": 0, "remove": 0, "not_reviewed": 3}, [], []))
        lines = RF._review({"run": "t", "review": got})
        self.assertTrue(any("None is recorded for this run" in x for x in lines))
        self.assertEqual(tables(lines)[0][2:], [f"| {c} | {d} | `{names_of(r, w)[0]}` | not reviewed | — | — | — |"         # the names a verdict is written with
                                                for r, w, c, d in ((self.ride, "forward", "ride: Patient ⇄ Theme", "Patient → Theme"),
                                                                   (self.ride, "back", "ride: Patient ⇄ Theme", "Theme → Patient"),
                                                                   (self.pour, "forward", "pour: Goal ⇄ Location", "Goal → Location"))])
        self.assertEqual(len(tables(RF._review({"run": "t"}))), 1)                                        # (a report of before the review: a table with no row)

    def test_the_file_is_read_as_it_stands_or_not_at_all(self):
        self.write(None)
        self.assertIsNone(RF.review_of("t"))                                                              # no review: nothing to read
        self.write(self.review)
        self.assertEqual(RF.review_of("t"), self.review)
        v = self.review["verdicts"]
        one = v[1]["rules"][0]
        for wrong, why in (("{", "cannot be read as JSON"), ("[]", "the file is no object"), ({"verdicts": {}}, 'no list "verdicts"'),
                           ({"verdicts": ["keep"]}, "verdict 1 is no object"), ({"verdict": []}, "does not have: verdict"),
                           ({"verdicts": [{**v[1], "remarks": "…"}]}, "verdict 1 has a field that a review does not have: remarks"),
                           ({"verdicts": [{**v[1], "verdict": "drop"}]}, '"verdict" is keep or remove'),
                           ({"verdicts": [{k: x for k, x in v[0].items() if k != "reason"}]}, "a rule to remove has a reason"),
                           ({"verdicts": [{**v[1], "rules": []}]}, '"rules" are the names'), ({"verdicts": [{**v[1], "rules": ["pour"]}]}, '"rules" are the names'),
                           ({"verdicts": [v[0], {**v[1], "rules": v[0]["rules"][:1]}]}, r"is under two verdicts \(1 and 2\)"),
                           ({"verdicts": [{**v[1], "rules": v[1]["rules"] * 2}]}, "verdict 1 names a rule twice"),
                           ({"verdicts": [{**v[0], "wrong": "one"}]}, '"wrong" is a count'), ({"verdicts": [{**v[0], "conclusions": True}]}, '"conclusions" is a count'),
                           ({"verdicts": [{**v[0], "wrong": 4}]}, 'how many of the "conclusions" read'),
                           ({"verdicts": [{k: x for k, x in v[0].items() if k != "conclusions"}]}, 'how many of the "conclusions" read'),
                           ({"verdicts": [{**v[0], "examples": [{"sentence": "The jockey rode the pony."}]}]}, "is a sentence and what the rule concludes there"),
                           ({"verdicts": [{**v[0], "examples": ["The jockey rode the pony."]}]}, "an example of verdict 1 is no object"),
                           ({"verdicts": [{**v[0], "remark": "…"}]}, '"remark" is said of a keep, and this is a remove'),
                           ({"verdicts": [{**v[1], "reason": "…"}]}, '"reason" is said of a remove, and this is a keep'),
                           ({"verdicts": [{**v[1], "comes_back_with": "…"}]}, '"comes_back_with" is said of a remove'),
                           ({"verdicts": [{**v[1], "examples": v[0]["examples"]}]}, '"examples" is said of a remove'),
                           ({"verdicts": [{**v[1], "remark": "one\n# two"}]}, '"remark" is one line of text'), ({"read": "one\rtwo", "verdicts": []}, '"read" is one line of text'),
                           ({"verdicts": [{**v[1], "remark": "  "}]}, '"remark" is no text'), ({"date": 20261218, "verdicts": []}, '"date" is no text'),
                           ({"date": "the 18th", "verdicts": []}, '"date" is a day'),
                           ('{"verdicts": [{"rules": ["%s"], "verdict": "remove", "reason": "…", "verdict": "keep"}]}' % one, "a field is written twice: verdict"),
                           ('{"verdicts": [{"rules": ["%s"], "verdict": "keep", "remark": "\\ud83d"}]}' % one, '"remark" holds half a character'),
                           ('{"verdicts": ' + "[" * 100000 + "]" * 100000 + "}", "cannot be read as JSON")):
            with self.subTest(why):
                self.write(wrong)
                with self.assertRaisesRegex(RuntimeError, "is no review: .*" + why):                      # refused, and for this
                    RF.review_of("t")
        self.write({"verdicts": [{**v[1], "remark": "one\ttwo"}]})                                         # a tab breaks no line
        self.assertEqual(RF.review_of("t")["verdicts"][0]["remark"], "one\ttwo")
        self.write(None)
        os.makedirs(os.path.join(RF.RUNS, "t", RF.REVIEW))                                                # a folder of that name
        with self.assertRaisesRegex(RuntimeError, "is no review: it cannot be read"):
            RF.review_of("t")

    def test_two_directions_with_the_same_rules_share_a_verdict_and_the_rule_is_listed_once(self):
        both = {**self.ride, "pattern": {**self.ride["pattern"], "rules": {w: self.ride["pattern"]["rules"]["back"] for w in RF.DIRS}}}
        got = RF.reviewed([both], {"verdicts": [self.review["verdicts"][0]]}, {})
        self.assertEqual((got["counts"]["remove"], got["to_remove"], got["unmatched"]), (2, names_of(self.ride, "back"), []))

    def test_whatever_a_text_holds_the_page_keeps_its_form(self):
        long = "a remark that is longer than a line of a table is wide: " + "so it goes on " * 40 + "to its end"
        v = self.review["verdicts"]
        review = {"verdicts": [{**v[0], "reason": 'he said "no."', "comes_back_with": " a | premise ",
                                "examples": [{"sentence": "# One | two", "concludes": "(Of sk_a `b`)"},
                                             {"sentence": "> Three", "concludes": "(Of sk_c sk_d)", "then": "(Member sk_c ``e``)"}]},
                               {**v[1], "remark": long}, {**v[2], "correspondence": "pour | sprinkle", "direction": "back | forth"}]}
        lines = RF._review({"run": "t", "review": RF.reviewed([self.ride, self.pour], review, {})})
        self.assertTrue(any(x.endswith(f" | {long} |") for x in lines))                                   # nothing is cut
        self.assertIn('**ride: Patient ⇄ Theme, Theme → Patient.** he said "no." It would come back with: a | premise.', lines)
        main, examples, nothing = tables(lines)                                                           # every row with the cells of its table
        self.assertEqual(examples, ["| in the sentence | the rule concludes | and then, through another rule |", "|---|---|---|",
                                    "| # One ¦ two | ``(Of sk_a `b`)`` | — |",                             # a sentence is a cell, an atom is code,
                                    "| > Three | `(Of sk_c sk_d)` | ```(Member sk_c ``e``)``` |"])         # what follows is there for one of the two
        self.assertEqual(nothing[2:], ["| pour ¦ sprinkle | back ¦ forth | keep | " + ", ".join(f"`{n}`" for n in names_of(self.pour, "back")) + " | — | — |"])
        self.assertEqual((len(main), [x for x in lines if x.startswith("```")]), (5, ["```", "```"]))

    def test_the_page_prints_the_verdicts_and_what_is_to_be_removed(self):
        got = RF.reviewed([self.ride, self.pour], self.review, {"sick": [{"pair": "e1", "dir": "x>y", "before": "fails", "in_place": "holds",
                                                                          "rules": {"in_place": ["ride: Patient ⇄ Theme (back)"]}}]})
        lines = RF._review({"run": "t", "review": got})
        name = {(r["pattern"]["a"], w): ", ".join(f"`{n}`" for n in names_of(r, w)) for r in (self.ride, self.pour) for w in RF.DIRS}
        for line in ("## Manual evaluation", "- admitted directions: 3 — keep 1, remove for now 1, not reviewed 1",
                     "- verdicts in the file that bind nothing: 2, listed last",
                     f"| ride: Patient ⇄ Theme | Patient → Theme | {name['ride', 'forward']} | not reviewed | — | — | — |",
                     f"| ride: Patient ⇄ Theme | Theme → Patient | {name['ride', 'back']} | **remove for now** | 3 | 1 | nothing changes the pony |",
                     f"| pour: Goal ⇄ Location | Goal → Location | {name['pour', 'forward']} | keep | — | — | where it goes is where it then is |",
                     "| The jockey rode the pony. | `(Patient sk_ride_1 sk_pony_1)` | `(Member sk_pony_1 changed)` |",
                     "(: " + names_of(self.ride, "back")[0] + " (Implication (And (Member $e ride) (Theme $e $p1)) (Patient $e $p1)))",
                     "### Verdicts that bind nothing",
                     f"| pour: Goal ⇄ Location | Location → Goal | keep | {name['pour', 'back']} | — | — |",      # the way that was not admitted
                     "| — | — | remove | `p52_000000000000` | — | a rule of another run |"):
            self.assertIn(line, lines)
        self.assertEqual([len(x) for x in tables(lines)], [5, 3, 4])                                      # the directions, the examples, what binds nothing
        self.assertTrue(any(x.startswith("- directions that come to hold below with a rule to remove in a proof: SICK, evaluation share 1 (e1 x>y)") for x in lines))
        self.assertTrue(any("It would come back with: a premise that tells the senses apart." in x for x in lines))


class RunTests(unittest.TestCase):
    """The whole method on a small run of written sentences, §5.4's own steps before it. §5.4 admits "Patient ⇄ Theme"
    for every verb there (riding and driving support it), and "cushion ⇄ pillow"; this method admits the first for
    riding and for driving."""

    def sentences(self, small, checked):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        for module, name, value in ((PA, "RUNS", tmp.name), (RF, "RUNS", tmp.name), (PA, "PAIR_FILES", {"sick": os.path.join(tmp.name, "pairs.jsonl")}),
                                    (RF, "CHECK", {**RF.CHECK, "pairs": os.path.join(tmp.name, "check.jsonl"), "parsed": os.path.join(tmp.name, "check.parsed.jsonl")})):
            self.addCleanup(setattr, module, name, getattr(module, name))
            setattr(module, name, value)
        rows, pairs = [], []
        for pid, fam, role, labels, a, b in small + [(p, f, "later", la, a, b) for p, f, la, a, b in checked]:
            for s, inst in (("a", a), ("b", b)):
                r = row(f"{pid} {s}", [x for x in inst if x is not UNMAPPED], f"{pid}{s}")
                if UNMAPPED in inst:
                    r["reply"]["response"]["unmapped"] = [UNMAPPED]
                rows.append({**r, "family": fam, "role": role, "dataset": "sick" if role != "later" else "gluediag"})
            pairs.append({"pair": pid, "family": fam, "role": role, "a": f"{pid}a", "b": f"{pid}b", **labels})
        parsed, held = [r for r in rows if r["role"] != "later"], [r for r in rows if r["role"] == "later"]
        PA._write_jsonl(PA.PAIR_FILES["sick"], [p for p in pairs if p["role"] != "later"])
        PA._write_jsonl(RF.CHECK["pairs"], [p for p in pairs if p["role"] == "later"])
        PA._write_jsonl(RF.CHECK["parsed"], held)
        PA._write_jsonl(os.path.join(tmp.name, "parsed.jsonl"), parsed)
        self.out = os.path.join(tmp.name, "t")
        A.write_graphs([A.graph_of(r, CATALOG) for r in parsed], os.path.join(self.out, "graphs.jsonl"))
        self.small = [os.path.join(tmp.name, "parsed.jsonl")]

    def paraphrase(self):
        params = PA.params_of(datasets=["sick"])
        PA.step_align("t", self.small, params)
        src = os.path.join(self.out, "paraphrase")
        self.ask(src, 1, "background.json", params["steps"])
        PA.step_classify("t", params)
        self.ask(src, 2, "background.json", params["steps"])
        info = PA.step_admit("t", params)
        if info["admitted"]:
            self.ask(src, 3, "round3.background.json", params["steps"])
        return info

    def ask(self, folder, rnd, background, steps):
        Oracle.run(os.path.join(folder, f"round{rnd}.jobs.jsonl"), os.path.join(folder, f"round{rnd}.results.jsonl"), os.path.join(folder, background), steps)

    def test_the_whole_method_on_a_small_run(self):
        self.sentences(SMALL, CHECKED)
        with self.assertRaises(RuntimeError):                                   # it reads §5.4's results
            RF.step_propose("t", PARAMS)
        self.assertEqual(self.paraphrase()["admitted"], 2)                      # Patient ⇄ Theme, whatever the verb, and a word
        mine = os.path.join(self.out, "role_filler")
        info = RF.step_propose("t", PARAMS)
        self.assertEqual((info["units"], info["tested"], info["check"]["pairs"]), (5, 4, 7))        # throwing is in no yes pair
        with self.assertRaises(RuntimeError):                                   # no round asked yet: nothing is read as passed
            RF.step_support("t", PARAMS)
        self.ask(mine, 1, "background.json", PARAMS["steps"])
        rows = PA._jsonl(os.path.join(mine, "round1.results.jsonl"))
        PA._write_jsonl(os.path.join(mine, "round1.results.jsonl"), rows[1:])
        with self.assertRaises(RuntimeError):                                   # … nor is a round that lacks one job's answers
            RF.step_support("t", PARAMS)
        PA._write_jsonl(os.path.join(mine, "round1.results.jsonl"), rows)
        info = RF.step_support("t", PARAMS)
        self.assertEqual((info["passing"], info["tested_directions"], info["units_checked"]), (8, 8, 4))
        self.ask(mine, 2, "background.json", PARAMS["steps"])
        info = RF.step_admit("t", PARAMS)
        self.assertEqual(info["status"], {"admitted": 3, "split": 1, "note": 1})
        self.assertIn("pour: Goal ⇄ Location (forward)", info["accepted"])      # the label denies Location → Goal of pouring
        self.ask(mine, 3, "background.json", PARAMS["steps"])
        self.assertEqual(RF.step_settle("t", PARAMS)["held_back_together"], [])
        self.ask(mine, 4, "background.json", PARAMS["steps"])
        scores = RF.step_evaluate("t", PARAMS)
        sick = scores["sick"]
        self.assertEqual([sick[v]["equivalent"] for v in RF.VIEWS], [0, 3, 2])                        # e4 takes the word and the role
        self.assertEqual([sick[v]["neutral_or_contradicts_holding"] for v in RF.VIEWS], [1, 3, 1])    # pushing: the general rewrite's error
        self.assertEqual([scores["gluediag"][v]["neutral_or_contradicts_holding"] for v in RF.VIEWS], [1, 5, 1])
        self.assertEqual([scores["gluediag"][v]["equivalent"] for v in RF.VIEWS], [0, 5, 2])
        self.assertEqual([scores["gluediag"][v]["non_paraphrase_equivalent"] for v in RF.VIEWS], [0, 3, 0])     # mending one way is no paraphrase
        report = PA._json(os.path.join(self.out, "role_filler.report.json"))
        parts = {part: report["shares"]["sick"][part] for part in ("whole", "in_part")}                  # what holds without a rule is e5, to its half
        self.assertEqual({k: (p["pairs"], [p[v]["scores"]["neutral_or_contradicts_holding"] for v in RF.VIEWS]) for k, p in parts.items()},
                         {"whole": (4, [0, 2, 0]), "in_part": (1, [1, 1, 1])})
        self.assertEqual([report["shares"]["gluediag"][part]["pairs"] for part in ("whole", "in_part")], [6, 1])
        self.assertEqual([report["shares"]["sick"][v]["relation_rules_answer"] for v in ("general", "in_place")],
                         [{"entails": {"questions": 4, "directions": 4}, "neutral": {"questions": 2, "directions": 2}},       # e1 and e4; e2
                          {"entails": {"questions": 5, "directions": 5}}])                                                    # e1, e4, one way of e3
        self.assertEqual(report["shares"]["sick"]["missed_questions"], 9)     # one a direction — what e4 drives, "a pillow", is one — and e5's knitting
        self.assertEqual((report["apart_from_5.4"], set(report["unanswered"].values())), ([], {0}))
        self.assertEqual(len(report["final_rules"]), 7)                         # ride and drive both ways, sprinkle both ways, pour one way
        gained = [m for m in report["moves"]["sick"] if m["pair"] == "e3"]
        self.assertEqual([(m["dir"], m["before"], m["general"], m["in_place"]) for m in gained], [("x>y", "fails", "fails", "holds")])
        self.assertEqual(gained[0]["rules"]["in_place"], ["pour: Goal ⇄ Location (forward)"])
        self.assertEqual({m["pair"] for m in report["moves"]["sick"] if m["denied"]}, {"e2"})
        refuted = {c["change"]: (c["labels"], c["refuted"]) for c in report["check_changes"]}
        self.assertEqual(refuted["ask: Agent ⇄ Recipient, Recipient ⇄ Agent"], (["neutral", "neutral"], ["swap"]))
        self.assertEqual(refuted["pull: Patient ⇄ Theme"], (["neutral", "neutral"], []))           # right in form: the tests cannot tell
        mending = {c["pair"]: c["labels"] for c in report["check_changes"] if c["change"] == "mend: Patient ⇄ Theme"}
        self.assertEqual(mending, {"k5": ["entails", "neutral"], "k6": ["neutral", "entails"]})    # from the side with the Patient, then back
        records = {r["id"]: r for r in PA._jsonl(os.path.join(mine, "candidates.jsonl"))}
        pour, ride = (next(r for r in records.values() if r["pattern"]["a"] == verb) for verb in ("pour", "ride"))
        self.assertEqual((pour["support"]["applies"], ride["support"]["applies"]), ([2, 2], [2, 2]))
        self.assertEqual(ride["tests"]["forward"]["clash"]["sources"], 1)                          # the mining share alone
        self.assertEqual((pour["status"], pour["pattern"]["admitted"], pour["tests"]["back"]["fails"]), ("split", ["forward"], ["labels"]))
        with open(os.path.join(self.out, "role_filler.md"), encoding="utf-8") as fh:
            text = fh.read()
        for line in ("ride: Patient ⇄ Theme", "pour: Goal ⇄ Location", "| 1, one or both parsed in part | no mined rule |",
                     "| no mined rule | 0 / 1 | 0 | 0 / 1 |", "| §5.4's admitted rewrites | 3 / 7 | 0 | 5 / 11 |",     # (equivalent / holding, a share each)
                     "| these rules in place of §5.4's general rewrites | 2 / 6 | 0 | 2 / 5 |",
                     "- the manual evaluation, below: none is recorded for this run",
                     f"| pour: Goal ⇄ Location | Goal → Location | `{names_of(pour, 'forward')[0]}` | not reviewed | — | — | — |"):
            self.assertIn(line, text)
        self.assertEqual((report["review"]["file"], report["review"]["counts"]), (False, {"admitted": 7, "keep": 0, "remove": 0, "not_reviewed": 7}))
        written = [os.path.join(self.out, "role_filler.report.json"), os.path.join(self.out, "role_filler.md"), os.path.join(mine, "candidates.jsonl")]

        def stand():
            return [(os.path.getmtime(f), open(f, "rb").read()) for f in written]
        before = stand()
        with open(os.path.join(self.out, RF.REVIEW), "w", encoding="utf-8") as fh:        # somebody writes a verdict down, mistyped
            json.dump({"verdicts": [{"rules": names_of(pour, "forward"), "verdict": "drop", "reason": "a waffle is no place"}]}, fh)
        with self.assertRaisesRegex(RuntimeError, "is no review"):
            RF.step_evaluate("t", PARAMS)
        self.assertEqual(stand(), before)                                       # … and nothing was written over
        with open(os.path.join(self.out, RF.REVIEW), "w", encoding="utf-8") as fh:        # then as it is meant
            json.dump({"verdicts": [{"rules": names_of(pour, "forward"), "verdict": "remove", "reason": "a waffle is no place"}]}, fh)
        self.assertEqual(RF.step_evaluate("t", PARAMS), scores)                 # a review changes no score …
        read = PA._json(os.path.join(self.out, "role_filler.report.json"))
        self.assertEqual({k: read[k] for k in read if k != "review"}, {k: report[k] for k in report if k != "review"})       # … and nothing else the method found
        self.assertEqual(read["review"]["counts"], {"admitted": 7, "keep": 0, "remove": 1, "not_reviewed": 6})
        self.assertEqual((read["review"]["to_remove"], read["review"]["holding_with_a_rule_to_remove"]),
                         (names_of(pour, "forward"), {"sick": ["e3 x>y"], "mrpc": [], "gluediag": []}))     # e3 holds by the rule that is to go
        with open(os.path.join(self.out, "role_filler.md"), encoding="utf-8") as fh:
            text = fh.read()
        for line in ("- the manual evaluation, below: of the 7 admitted directions keep 0, remove for now 1, not reviewed 6",
                     f"| pour: Goal ⇄ Location | Goal → Location | `{names_of(pour, 'forward')[0]}` | **remove for now** | — | — | a waffle is no place |"):
            self.assertIn(line, text)
        tables(text.split("\n"))                                                # (every row of every table of the page has its table's cells)
        third = os.path.join(mine, "round3.results.jsonl")                      # say the engine had given pouring one wrong answer
        wrong = next(q["id"] for j in PA._jsonl(os.path.join(mine, "round3.jobs.jsonl")) for q in j["queries"]
                     if q["test"] == "together" and any("pour" in x for x in j["statements"]))
        rule = pour["pattern"]["rules"]["forward"][0].split(" ", 2)[1]
        rows = PA._jsonl(third)
        for r in rows:
            if wrong in r["results"]:
                r["results"][wrong] = [f"(: (by {rule}) (Holds x) (STV 1.0 0.95))"]
        PA._write_jsonl(third, rows)
        self.assertEqual(RF.step_settle("t", PARAMS)["held_back_together"], ["pour: Goal ⇄ Location"])
        settled = PA._json(os.path.join(mine, "settle.json"))
        self.assertEqual((settled["units"][pour["id"]]["status"] if pour["id"] in settled["units"] else None, rule in " ".join(settled["rules"])),
                         ("candidate", False))
        self.assertNotIn(rule, " ".join(x for j in PA._jsonl(os.path.join(mine, "round4.jobs.jsonl")) for x in j["extra"]))
        with self.assertRaises(RuntimeError):                                   # a looser parameter was never asked about
            RF.step_admit("t", RF.params_of(min_change_families=1))
        proposed = os.path.join(mine, "proposed.jsonl")
        PA._write_jsonl(proposed, PA._jsonl(proposed)[1:])                      # … nor were other units
        with self.assertRaises(RuntimeError):
            RF.step_admit("t", PARAMS)

    def test_a_run_in_which_nothing_is_admitted(self):
        self.sentences([SMALL[0], SMALL[5], SMALL[8]], CHECKED[:1])
        self.assertEqual(self.paraphrase()["admitted"], 0)
        mine = os.path.join(self.out, "role_filler")
        for step, rnd in ((RF.step_propose, 1), (RF.step_support, 2), (RF.step_admit, 3), (RF.step_settle, 4)):
            step("t", PARAMS)
            self.ask(mine, rnd, "background.json", PARAMS["steps"])
        scores = RF.step_evaluate("t", PARAMS)
        self.assertEqual([scores["sick"][v]["holds"] for v in RF.VIEWS], [0, 0, 0])
        self.assertEqual(PA._json(os.path.join(self.out, "role_filler.report.json"))["status"], {"candidate": 1, "note": 1})


@unittest.skipUnless(CH.available(), "needs the chainer's own environment")
class OnTheEngine(unittest.TestCase):
    """On upstream PeTTaChainer master: the contrast tests of a change of relations and of a converse, every one as
    wanted, and of two participants exchanged, which they must refute."""

    @classmethod
    def setUpClass(cls):
        if ANS.installed_target() != CH.MASTER:
            raise unittest.SkipTest("the chainer installed here is no upstream master")

    def asked(self, x, y):
        """The one unit the two sentences propose, and the questions that came out otherwise than wanted."""
        units, _ = RF.units_of([{"pair": "p", "family": "f", "dataset": "sick", "x": x.id, "y": y.id, "alignment": {"phi": AL.align(x, y)["phi"]}}],
                               {x.id: x.graph, y.id: y.graph}, {x.id: described(x), y.id: described(y)}, FORMS)
        u, = units
        u["id"] = "U1"
        jobs = RF.test_jobs(u, 1, "t", {x.id: x.graph, y.id: y.graph}, {x.id: described(x), y.id: described(y)})
        answers = {}
        for j in jobs:
            res = CH.run_job(j, None, PARAMS["steps"])
            self.assertEqual(res["refused"], [])
            answers.update(res["results"])
        tests = RF.test_results([u], jobs, answers, PARAMS)
        self.assertEqual(set(tests), {("U1", w) for w in RF.DIRS})
        return u, [(p["test"], p["outcome"]) for r in tests.values() for p in r["problems"]]

    def test_a_change_of_relations(self):
        u, problems = self.asked(RIDE_A, RIDE_T)
        self.assertEqual((u["name"], problems), ("ride: Patient ⇄ Theme", []))

    def test_a_converse_is_a_second_event(self):
        u, problems = self.asked(SELL, BUY)
        self.assertEqual((u["name"], u["second"], problems), ("buy ⇄ sell: Recipient, Source ⇄ Agent, Theme", True, []))

    def test_two_participants_exchanged_are_refuted(self):
        u, problems = self.asked(side("The clerk asked the judge.", asks("clerk", "judge"), "ask_a"),
                                 side("The judge asked the clerk.", asks("judge", "clerk"), "ask_b"))
        self.assertEqual(u["name"], "ask: Agent ⇄ Recipient, Recipient ⇄ Agent")
        self.assertEqual({t for t, o in problems if o == "fail"}, {"swap"})


if __name__ == "__main__":
    unittest.main()
