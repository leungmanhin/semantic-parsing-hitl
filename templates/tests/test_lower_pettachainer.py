"""The lowering for PeTTaChainer (tmpl.lower_pettachainer), and what the lowerings share (tmpl.lower): the term
syntax and the emitter's own notation. The emitter's records written as text, and in one consumer's syntax.

    python tests/test_lower_pettachainer.py        (from templates/)
"""
from __future__ import annotations

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))

from tmpl import catalog as CAT, emit as E, lower as L, lower_pettachainer as LP, typecheck as T  # noqa: E402

CATALOG = CAT.load()


class LoweringTests(unittest.TestCase):
    def test_records_and_types_are_written_in_the_notation(self):
        emitted = {"records": [{"name": "n1_name", "term": ["Name", "sk_mill_1", L.Str('The "Old" Mill')],
                                "truth": [1.0, 0.99], "owner": "named-entity", "inst": "n1"},
                               {"name": "m1_measure", "term": ["Measure", "sk_teodor_1", "old", 31, "year"],
                                "truth": [0.9, 0.7], "owner": "measure", "inst": "m1"}],
                   "types": {"old": ["Class"], "sk_teodor_1": ["Entity", "Instance"]},
                   "functions": [{"stem": "sk_loom", "arity": 1, "classes": ["Entity", "Instance"]}]}
        out = L.notation(emitted)
        self.assertEqual(out["statements"], ['(: n1_name (Name sk_mill_1 "The \\"Old\\" Mill") (STV 1.0 0.99))',
                                             "(: m1_measure (Measure sk_teodor_1 old 31 year) (STV 0.9 0.7))"])
        self.assertEqual(out["declarations"], ["(: old Class)", "(: sk_teodor_1 Entity)", "(: sk_teodor_1 Instance)",
                                               "(: sk_loom (-> Atom Entity))", "(: sk_loom (-> Atom Instance))"])
        self.assertEqual(sorted(out), ["declarations", "statements"])                     # nothing of a consumer in it
        self.assertEqual([L.statement(r) for r in emitted["records"]], out["statements"])
        self.assertEqual(L.declarations(emitted["types"], emitted["functions"]), out["declarations"])
        self.assertEqual(L.query(["Member", "$x", ["Narrow", "report", ["Mod", "progress"]]]),
                         "(: $prf (Member $x (Narrow report (Mod progress))) $tv)")         # a query: as written
        asked = {"readings": [{"pattern": ["Agent", "$e", "$who"], "definitions": [emitted["records"][1]]},
                              {"pattern": ["Patient", "$e", "$who"], "definitions": [emitted["records"][1]]}]}
        self.assertEqual(L.question(asked), {"queries": ["(: $prf (Agent $e $who) $tv)", "(: $prf (Patient $e $who) $tv)"],
                                             "definitions": [out["statements"][1]]})          # a definition once

    def test_a_call_names_its_target(self):
        """No default: a call without a target used to write the retired line's text, and must not come to mean
        something else unnoticed."""
        emitted = {"records": [], "types": {}, "functions": []}
        for call in (lambda: LP.lower(emitted), lambda: LP.query(["Agent", "$e", "$x"]), lambda: LP.declarations({}, []),
                     lambda: LP.statement({"name": "a", "term": ["Past", "sk_e_1"], "truth": [1.0, 0.99]}),
                     lambda: LP.question({"readings": []}), LP.predicates, LP.specializing, LP.clause_heads):
            with self.assertRaisesRegex(ValueError, "name the target"):
                call()

    def test_an_unknown_target_is_refused_and_the_retired_one_by_name(self):
        emitted = {"records": [], "types": {}, "functions": []}
        with self.assertRaises(ValueError):
            LP.lower(emitted, "some-other-engine")
        for call in (lambda: LP.lower(emitted, "pettachainer"), lambda: LP.query(["Agent", "$e", "$x"], "pettachainer"),
                     lambda: LP.statement({"name": "a", "term": ["Past", "sk_e_1"], "truth": [1.0, 0.99]}, "pettachainer"),
                     lambda: LP.declarations({}, [], "pettachainer"), lambda: LP.specializing("pettachainer"),
                     lambda: LP.clause_heads("pettachainer"), lambda: LP.question({"readings": []}, "pettachainer")):
            with self.assertRaisesRegex(ValueError, "retired"):
                call()

    def test_every_example_emits_records_whose_notation_is_its_text(self):
        """For every catalog example: the text keys are the notation of the records, and a record's leaves are
        the tree a reader of the statement's text gets — what the miner used to re-parse."""
        n = 0
        for tid, t in CATALOG.items():
            for section in ("shown", "held_out"):
                for ex in (t.get("examples") or {}).get(section) or []:
                    if not ex.get("instances") or ex.get("context"):     # a case read after a context: test_blocks
                        continue
                    out = E.emit({"id": "x", "instances": ex["instances"]}, CATALOG)
                    low = L.notation(out)
                    self.assertEqual(low["statements"], out["statements"], (tid, ex["text"]))
                    self.assertEqual(low["declarations"], out["declarations"], (tid, ex["text"]))
                    for rec, text in zip(out["records"], out["statements"]):
                        name, term = T.split_statement(text)
                        self.assertEqual((rec["name"], L.leaves(rec["term"])), (name, term), (tid, ex["text"]))
                    n += 1
        self.assertGreater(n, 1000)


def _emit(instances):
    return E.emit({"id": "x", "instances": instances}, CATALOG)


REPORT = [{"t": "witness", "id": "x1", "class": "report", "mods": ["hive", "progress"]},
          {"t": "activity", "id": "v1", "verb": "arrive", "actor": "@x1", "tense": "past"}]
BIKE = [{"t": "witness", "id": "x1", "class": "bike", "props": ["yellow"]},
        {"t": "activity", "id": "v1", "verb": "fall", "actor": "@x1", "tense": "past"}]


class UpstreamMasterTests(unittest.TestCase):
    """The target: upstream master takes a class as one symbol, so a narrowed class is spelled as one, and what its
    term said is kept beside the statements."""

    def test_a_narrowed_class_gets_one_symbol_from_its_noun_and_its_restrictions(self):
        for term, symbol in (
                (["Narrow", "report", ["Mod", "progress"]], "report__mod_progress"),
                (["Narrow", "bike", ["Member", "yellow"]], "bike__member_yellow"),
                (["Narrow", "juice", ["Mod", "orange"]], "juice__mod_orange"),
                (["Narrow", "juice", ["Member", "orange"]], "juice__member_orange"),      # the fruit's and the colour's: two classes
                (["Narrow", "report", ["And", ["Mod", "hive"], ["Mod", "progress"]]], "report__mod_hive__mod_progress"),
                (["Narrow", "season", ["Possession", "sk_town_1"]], "sk_season__possession_sk_town_1")):
            self.assertEqual(LP.class_symbol(term), symbol)
        # more than a head and one plain symbol: the head and a hash of the restriction's text
        wife = LP.class_symbol(["Narrow", "wife", ["Relation", "wife", "sk_berry_1"]])
        self.assertRegex(wife, r"^sk_wife__relation_[0-9a-f]{8}$")
        self.assertEqual(wife, LP.class_symbol(["Narrow", "wife", ["Relation", "wife", "sk_berry_1"]]))
        self.assertNotEqual(wife, LP.class_symbol(["Narrow", "wife", ["Relation", "wife", "sk_odile_1"]]))
        self.assertRegex(LP.class_symbol(["Narrow", "tractor", ["Mod", ["Year", 1923]]]), r"^tractor__mod_[0-9a-f]{8}$")

    def test_the_statements_name_the_class_and_the_definitions_say_what_it_is(self):
        out = _emit(REPORT)
        low = LP.lower(out, "pettachainer-master")
        self.assertEqual(len(low["statements"]), len(out["statements"]))                  # the same statements, respelled
        self.assertIn("(: x1_member (Member sk_report_1 report) (STV 1.0 0.99))", low["statements"])
        self.assertIn("(: x1_member_3 (Member sk_report_1 report__mod_progress) (STV 1.0 0.99))", low["statements"])
        self.assertIn("(: x1_member_4 (Member sk_report_1 report__mod_hive__mod_progress) (STV 1.0 0.99))", low["statements"])
        self.assertFalse(any("(Narrow " in st for st in low["statements"] + low["definitions"][:0]))
        self.assertEqual(low["definitions"], [
            "(: kind__report__mod_hive (Inheritance report__mod_hive report) (STV 1.0 0.99))",
            "(: by_1__report__mod_hive (NarrowBy report__mod_hive (Mod hive)) (STV 1.0 0.99))",
            "(: kind__report__mod_progress (Inheritance report__mod_progress report) (STV 1.0 0.99))",
            "(: by_1__report__mod_progress (NarrowBy report__mod_progress (Mod progress)) (STV 1.0 0.99))",
            "(: kind__report__mod_hive__mod_progress (Inheritance report__mod_hive__mod_progress report) (STV 1.0 0.99))",
            "(: by_1__report__mod_hive__mod_progress (NarrowBy report__mod_hive__mod_progress (Mod hive)) (STV 1.0 0.99))",
            "(: by_2__report__mod_hive__mod_progress (NarrowBy report__mod_hive__mod_progress (Mod progress)) (STV 1.0 0.99))"])
        self.assertEqual(low["classes"]["report__mod_progress"], "(Narrow report (Mod progress))")
        self.assertIn("(: report__mod_progress Class)", low["declarations"])
        self.assertEqual(low["kept"], [])
        self.assertEqual(L.notation(out)["statements"], out["statements"])                 # the emitter's own text: untouched

    def test_an_adjectives_restriction_is_spelled_is_and_its_default_rule_follows_the_class(self):
        low = LP.lower(_emit(BIKE), "pettachainer-master")
        self.assertIn("(: x1_implication (Implication (Member sk_bike_1 bike__member_yellow) (Member sk_bike_1 yellow)) "
                      "(CTV (STV 0.9 0.7) (STV 0.0 0.001)))", low["statements"])               # a rule of the text: a conditional there
        self.assertEqual(low["definitions"], ["(: kind__bike__member_yellow (Inheritance bike__member_yellow bike) (STV 1.0 0.99))",
                                              "(: by_1__bike__member_yellow (NarrowBy bike__member_yellow (Is yellow)) (STV 1.0 0.99))"])

    def test_a_class_that_names_an_individual_of_the_text_is_the_texts(self):
        low = LP.lower(_emit([{"t": "named-entity", "id": "n1", "name": "Brackenford"},
                             {"t": "witness", "id": "x1", "class": "report", "mods": ["@n1"]},
                             {"t": "activity", "id": "v1", "verb": "arrive", "actor": "@x1", "tense": "past"}]), "pettachainer-master")
        self.assertIn("(: x1_member_2 (Member sk_report_1 sk_report__mod_sk_brackenford_1) (STV 1.0 0.99))", low["statements"])
        self.assertIn("(: by_1__sk_report__mod_sk_brackenford_1 (NarrowBy sk_report__mod_sk_brackenford_1 (Mod sk_brackenford_1)) (STV 1.0 0.99))",
                      low["definitions"])
        self.assertFalse(any(d.split(" ", 2)[1].startswith("sk_") for d in low["definitions"]))   # a statement's name is no symbol

    def test_a_consumers_names_are_applied_before_the_class_is_named(self):
        """A consumer that keeps one symbol for a name across its texts passes it in: the class narrowed by that
        individual is named after the consumer's symbol and is no longer one text's own. Renaming the lowered text
        instead could not reach inside the class symbol."""
        out = _emit([{"t": "named-entity", "id": "n1", "name": "Brackenford"},
                     {"t": "witness", "id": "x1", "class": "report", "mods": ["@n1"]},
                     {"t": "activity", "id": "v1", "verb": "arrive", "actor": "@x1", "tense": "past"}])
        names = {"sk_brackenford_1": "brackenford", "sk_report_1": "sk_report_1__n7", "sk_absent_9": "absent"}
        low = LP.lower(out, "pettachainer-master", symbols=names)
        self.assertIn('(: n1_name (Name brackenford "Brackenford") (STV 1.0 0.99))', low["statements"])
        self.assertIn("(: x1_member_2 (Member sk_report_1__n7 report__mod_brackenford) (STV 1.0 0.99))", low["statements"])
        self.assertEqual(low["definitions"], [
            "(: kind__report__mod_brackenford (Inheritance report__mod_brackenford report) (STV 1.0 0.99))",
            "(: by_1__report__mod_brackenford (NarrowBy report__mod_brackenford (Mod brackenford)) (STV 1.0 0.99))"])
        self.assertEqual(low["classes"], {"report__mod_brackenford": "(Narrow report (Mod brackenford))"})
        everything = low["statements"] + low["definitions"] + low["declarations"]
        self.assertFalse([x for x in everything if "sk_brackenford_1" in x or "sk_report_1 " in x])
        self.assertTrue([x for x in low["declarations"] if x.startswith("(: brackenford ")])
        self.assertEqual(LP.lower(out, "pettachainer-master", symbols={})["statements"], LP.lower(out, "pettachainer-master")["statements"])
        # a string literal is no symbol; a skolem function's stem is one; a query takes the names as well
        recs = {"records": [{"name": "a", "term": ["Name", "sk_mill_1", L.Str("sk_mill_1")], "truth": [1.0, 0.99]},
                            {"name": "b", "term": ["Member", ["sk_loom", "sk_mill_1"], "loom"], "truth": [1.0, 0.9]}],
                "types": {"sk_mill_1": ["Entity"], "sk_mill_2": ["Instance"]},
                "functions": [{"stem": "sk_loom", "arity": 1, "classes": ["Entity"]}]}
        low = LP.lower(recs, "pettachainer-master", symbols={"sk_mill_1": "mill", "sk_mill_2": "mill", "sk_loom": "sk_loom__n7"})
        self.assertEqual(low["statements"], ['(: a (Name mill "sk_mill_1") (STV 1.0 0.99))',
                                             "(: b (Member (sk_loom__n7 mill) loom) (STV 1.0 0.9))"])
        self.assertEqual(low["declarations"], ["(: mill Entity)", "(: mill Instance)", "(: sk_loom__n7 (-> Atom Entity))"])
        self.assertEqual(LP.query(["Member", "$x", ["Narrow", "report", ["Mod", "sk_brackenford_1"]]], "pettachainer-master", names),
                         "(: $prf (Member $x report__mod_brackenford) $tv)")
        self.assertEqual(LP.statement({"name": "c", "term": ["Agent", "sk_wash_1", "sk_brackenford_1"], "truth": [1.0, 0.99]},
                                     "pettachainer-master", names), "(: c (Agent sk_wash_1 brackenford) (STV 1.0 0.99))")
        for bad in ("two words", "$x", "(a)", '"quoted"', ""):
            with self.assertRaises(ValueError):
                LP.lower(out, "pettachainer-master", symbols={"sk_brackenford_1": bad})

    def test_the_restrictions_of_a_class_come_in_one_order_whatever_the_sentence_had(self):
        """The emitter sorts a class's restrictions by their text — an adjective before a noun, each alphabetical — so
        "a yellow hive progress report" and the same words in another order are one class with one symbol."""
        def low(mods):
            return LP.lower(_emit([{"t": "witness", "id": "x1", "class": "report", "mods": mods, "props": ["yellow"]},
                                  {"t": "activity", "id": "v1", "verb": "arrive", "actor": "@x1", "tense": "past"}]), "pettachainer-master")
        a, b = low(["hive", "progress"]), low(["progress", "hive"])
        self.assertIn("report__member_yellow__mod_hive__mod_progress", a["classes"])
        self.assertEqual(a["classes"]["report__member_yellow__mod_hive__mod_progress"],
                         "(Narrow report (And (Member yellow) (Mod hive) (Mod progress)))")
        self.assertEqual(sorted(a["classes"]), sorted(b["classes"]))
        self.assertEqual(sorted(a["definitions"]), sorted(b["definitions"]))
        # under a consumer's own names the order is taken again: two texts whose symbols sort differently, one class
        def named(first, second, names):
            rec = {"name": "a", "term": ["Member", "sk_report_1", ["Narrow", "report", ["And", ["Mod", first], ["Mod", second]]]], "truth": [1.0, 0.99]}
            return LP.lower({"records": [rec], "types": {}, "functions": []}, "pettachainer-master", symbols=names)
        one = named("sk_ibm_1", "sk_india_1", {"sk_ibm_1": "ibm", "sk_india_1": "india"})
        two = named("sk_india_1", "sk_international_business_machines_1", {"sk_india_1": "india", "sk_international_business_machines_1": "ibm"})
        self.assertEqual(list(one["classes"]), ["report__mod_ibm__mod_india"])
        self.assertEqual(list(two["classes"]), ["report__mod_ibm__mod_india"])
        self.assertEqual(one["definitions"], two["definitions"])
        self.assertEqual([d.split(" ")[1] for d in one["definitions"]],
                         ["kind__report__mod_ibm__mod_india", "by_1__report__mod_ibm__mod_india", "by_2__report__mod_ibm__mod_india"])
        self.assertIn("(NarrowBy report__mod_ibm__mod_india (Mod ibm))", one["definitions"][1])
        # each restriction alone and all of them together, never every subset
        self.assertEqual(sorted(a["classes"]), ["report__member_yellow", "report__member_yellow__mod_hive__mod_progress",
                                                "report__mod_hive", "report__mod_progress"])

    def test_a_roles_clause_is_also_stated_under_its_clause_head_there(self):
        """ "The mill remained closed." The state is sealed under the remaining's Theme. For upstream master the same
        statement follows a second time under the role's clause head — the head the continued-state rule reads there,
        declared specializing in the role's place — at its truth value; a Theme that names an individual, or a term
        that names one, has none; the notation is as written."""
        clause = ["Past", ["Member", "sk_mill_1", "closed"]]
        records = [{"name": "e1_member", "term": ["Member", "sk_remain_1", "remain"], "truth": [1.0, 0.99]},
                   {"name": "e1_theme", "term": ["Theme", "sk_remain_1", clause], "truth": [1.0, 0.9]},
                   {"name": "e1_continues", "term": ["Continues", "sk_remain_1"], "truth": [1.0, 0.99]},
                   {"name": "e2_theme", "term": ["Theme", "sk_see_1", "sk_mill_1"], "truth": [1.0, 0.99]},
                   {"name": "e3_theme", "term": ["Theme", "sk_wag_1", ["sk_tail", "sk_dog_1"]], "truth": [1.0, 0.99]},
                   {"name": "e4_agent", "term": ["Agent", "sk_see_1", "sk_yusra_1"], "truth": [1.0, 0.99]}]
        emitted = {"records": records, "types": {}, "functions": []}
        low = LP.lower(emitted, "pettachainer-master")
        self.assertEqual(low["statements"], [
            "(: e1_member (Member sk_remain_1 remain) (STV 1.0 0.99))",
            "(: e1_theme (Theme sk_remain_1 (Past (Member sk_mill_1 closed))) (STV 1.0 0.9))",
            "(: clause__e1_theme (ThemeClause sk_remain_1 (Past (Member sk_mill_1 closed))) (STV 1.0 0.9))",
            "(: e1_continues (Continues sk_remain_1) (STV 1.0 0.99))",
            "(: e2_theme (Theme sk_see_1 sk_mill_1) (STV 1.0 0.99))",
            "(: e3_theme (Theme sk_wag_1 (sk_tail sk_dog_1)) (STV 1.0 0.99))",
            "(: e4_agent (Agent sk_see_1 sk_yusra_1) (STV 1.0 0.99))"])
        self.assertEqual(len(L.notation(emitted)["statements"]), len(records))                 # the notation: one statement a record
        self.assertNotIn("Clause", " ".join(L.notation(emitted)["statements"]))
        self.assertEqual(LP.statement(records[1], "pettachainer-master"),                      # one record's own statement: as before
                         "(: e1_theme (Theme sk_remain_1 (Past (Member sk_mill_1 closed))) (STV 1.0 0.9))")

    def test_a_rule_the_text_states_is_a_conditional_there(self):
        """An Implication record — a generic, a conditional, a default — is written for upstream master with an explicit
        conditional truth value, its no-information branch as the background rules write theirs: given a plain truth
        value that engine estimates the branch itself, and a question that joins the rule's conclusion with a stored
        fact gets no answer. Every other statement keeps its plain truth value; the notation is as written."""
        rule = {"name": "r1_implication", "truth": [0.9, 0.7],
                "term": ["Implication", ["Member", "$x", "badger"], ["And", ["Member", ["sk_sleep", "$x"], "sleep"], ["Agent", ["sk_sleep", "$x"], "$x"]]]}
        fact = {"name": "x1_member", "term": ["Member", "sk_badger_1", "badger"], "truth": [1.0, 0.99]}
        body = "(Implication (Member $x badger) (And (Member (sk_sleep $x) sleep) (Agent (sk_sleep $x) $x)))"
        self.assertEqual(LP.statement(rule, "pettachainer-master"), f"(: r1_implication {body} (CTV (STV 0.9 0.7) (STV 0.0 0.001)))")
        self.assertEqual(L.statement(rule), f"(: r1_implication {body} (STV 0.9 0.7))")    # the notation: the plain truth value
        low = LP.lower({"records": [rule, fact], "types": {}, "functions": []}, "pettachainer-master")
        self.assertEqual(low["statements"], [f"(: r1_implication {body} (CTV (STV 0.9 0.7) (STV 0.0 0.001)))",
                                             "(: x1_member (Member sk_badger_1 badger) (STV 1.0 0.99))"])
        denied = {"name": "f1_implication", "truth": [0.0, 0.9], "term": ["Implication", ["Member", "$t", "evening"], ["Member", ["sk_arrive", "$t"], "arrive"]]}
        self.assertTrue(LP.statement(denied, "pettachainer-master").endswith("(CTV (STV 0.0 0.9) (STV 0.0 0.001)))"))  # "never": the rule's own value

    def test_two_atoms_of_one_role_on_one_state_are_said_to_differ(self):
        """That engine lets two conjuncts of a query bind to one stored atom: where a question holds two atoms of one
        role on one state, one filler stated and one asked, the query says that the two differ."""
        who = ["And", ["Member", "$s", "married"], ["Bearer", "$s", "sk_yusra_1"], ["Bearer", "$s", "$who"]]
        self.assertEqual(LP.query(who, "pettachainer-master"),
                         "(: $prf (And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s $who) (Compute != (sk_yusra_1 $who) -> true)) $tv)")
        self.assertEqual(L.query(who), "(: $prf (And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s $who)) $tv)")  # the notation: as written
        asked_first = ["And", ["Bearer", "$s", "$who"], ["Member", "$s", "married"], ["Bearer", "$s", "sk_yusra_1"]]
        self.assertIn("(Compute != (sk_yusra_1 $who) -> true)", LP.query(asked_first, "pettachainer-master"))
        said = who + [["Compute", "!=", ["sk_yusra_1", "$who"], "->", "true"]]                  # a question that says it itself
        self.assertEqual(LP.query(said, "pettachainer-master").count("Compute"), 1)
        for none in (["And", ["Member", "$s", "married"], ["Bearer", "$s", "sk_yusra_1"], ["Bearer", "$s", "sk_lamine_1"]],   # both stated
                     ["And", ["Bearer", "$s", "$a"], ["Bearer", "$s", "$b"]],                                              # both asked
                     ["And", ["Bearer", "$s", "sk_yusra_1"], ["Theme", "$s", "$who"]],                                     # two roles
                     ["And", ["Agent", "$e", "sk_yusra_1"], ["Agent", "$f", "$who"]],                                      # two events
                     ["And", ["Member", "$x", "glazier"], ["Member", "$x", "$what"]],                                     # a class is no role
                     ["Bearer", "$s", "$who"]):
            self.assertNotIn("Compute", LP.query(none, "pettachainer-master"), none)

    def test_the_predicates_to_declare_are_the_heads_that_state_something(self):
        """Upstream master is told which predicates are positive-only before it loads anything: every head that states
        something of its arguments, never the logical links."""
        names = LP.predicates("pettachainer-master")
        self.assertEqual(names, sorted(set(names)))
        for head in ("Agent", "Coref", "LocatedIn", "Past", "Name", "Tag", "Measure", "Because", "Permitted", "Holds", "UnitFactor",
                     "NarrowBy", "Is"):
            self.assertIn(head, names)
        for head in ("Member", "Inheritance", "Not", "And", "Or", "Implication", "Equivalence", "Narrow", "Compute", "Interpretation"):
            self.assertNotIn(head, names)
        self.assertGreater(len(names), 150)
        for cls in ("male", "female", "uncle", "grandparent"):                                # and the classes the rules themselves state
            self.assertIn(cls, names)
        self.assertEqual(LP.specializing("pettachainer-master")[-2:], ["ThemeClause", "Kin"])  # the heads declared specializing, from the same file
        self.assertEqual(LP.clause_heads("pettachainer-master"), {"Theme": "ThemeClause"})     # and the role whose clause has a head of its own
        self.assertIn("ThemeClause", LP.predicates("pettachainer-master"))
        with self.assertRaises(ValueError):
            LP.predicates("some-other-engine")
        # a text's own predicates on that engine are its class symbols: its words' classes and the narrowed ones
        low = LP.lower(_emit(REPORT), "pettachainer-master", symbols={"sk_report_1": "sk_report_1__n7"})
        self.assertEqual(low["predicates"], sorted(set(low["predicates"])))
        for name in ("report", "arrive", "report__mod_hive", "report__mod_progress", "report__mod_hive__mod_progress"):
            self.assertIn(name, low["predicates"])
        self.assertFalse([n for n in low["predicates"] if n.startswith("sk_report_1")])     # an individual is no predicate
        self.assertEqual(low["predicates"], sorted(d[3:-1].split(" ")[0] for d in low["declarations"] if d.endswith(" Class)")))
        self.assertNotIn("predicates", L.notation(_emit(REPORT)))                           # the notation declares nothing

    def test_a_head_a_replys_own_template_coined_is_declared_with_the_texts_classes(self):
        from tmpl import imagine as IM                       # noqa: PLC0415
        instead = {"id": "replaced-action", "kind": "attachment", "title": "the event happens in place of another action",
                   "slots": {"event": "event", "replaced": "clauses"}, "attaches": "event", "renders": ["(InsteadOf {event} {replaced})"]}
        reply = {"templates": [instead], "instances": [
            {"t": "named-entity", "id": "n1", "name": "Femke"},
            {"t": "activity", "id": "v1", "verb": "walk", "actor": "@n1", "tense": "past"},
            {"t": "activity", "id": "v2", "verb": "row", "actor": "@n1", "tense": "present"},
            {"t": "replaced-action", "id": "a1", "event": "@v1", "replaced": ["@v2"]}]}
        from tmpl import validate as V                       # noqa: PLC0415
        res = V.inspect(reply, CATALOG, imagine=True)        # the validator's result says the heads the reply coined
        self.assertEqual(sorted(res["heads"]), ["InsteadOf"])
        low = LP.lower(res, LP.MASTER)
        self.assertEqual(low["predicates"], ["InsteadOf", "row", "walk"])       # the classes, and the head no substrate has
        self.assertTrue(any("(InsteadOf sk_walk_1 (And " in s for s in low["statements"]), low["statements"])
        bare = LP.lower({k: res[k] for k in ("records", "types", "functions")}, LP.MASTER)     # a caller that leaves them out
        self.assertEqual(bare["predicates"], ["row", "walk"])

    def test_a_narrowed_class_is_interned_wherever_it_stands_and_one_with_a_variable_is_kept(self):
        records = [{"name": "a", "term": ["GroupOf", "sk_group_1", ["Narrow", "man", ["Member", "young"]]], "truth": [1.0, 0.99]},
                   {"name": "b", "term": ["Directive", ["And", ["Member", "sk_post_1", "post"], ["As", "sk_post_1", ["Narrow", "report", ["Mod", "progress"]]]]],
                    "truth": [1.0, 0.99]},
                   {"name": "c", "term": ["Inheritance", ["Narrow", "request", ["Mod", "user"]], "open"], "truth": [0.0, 0.9]},
                   {"name": "d", "term": ["Implication", ["Member", "$x", "dog"], ["Member", ["sk_tail", "$x"], ["Narrow", "tail", ["PartOf", "$x"]]]],
                    "truth": [1.0, 0.9]}]
        low = LP.lower({"records": records, "types": {}, "functions": []}, "pettachainer-master")
        self.assertEqual(low["statements"][:3], [
            "(: a (GroupOf sk_group_1 man__member_young) (STV 1.0 0.99))",
            "(: b (Directive (And (Member sk_post_1 post) (As sk_post_1 report__mod_progress))) (STV 1.0 0.99))",
            "(: c (Inheritance request__mod_user open) (STV 0.0 0.9))"])
        self.assertIn("(Narrow tail (PartOf $x))", low["statements"][3])                  # no one symbol for a class of each $x
        self.assertEqual(low["kept"], ["(Narrow tail (PartOf $x))"])
        self.assertEqual(sorted(low["classes"]), ["man__member_young", "report__mod_progress", "request__mod_user"])

    def test_a_query_names_the_class_or_asks_through_the_definitions(self):
        self.assertEqual(LP.query(["Member", "$x", ["Narrow", "report", ["Mod", "progress"]]], "pettachainer-master"),
                         "(: $prf (Member $x report__mod_progress) $tv)")
        self.assertEqual(LP.query(["Member", "$x", ["Narrow", "report", ["Mod", "$m"]]], "pettachainer-master"),
                         "(: $prf (And (Member $x $class_1) (Inheritance $class_1 report) (NarrowBy $class_1 (Mod $m))) $tv)")
        self.assertEqual(LP.query(["And", ["Member", "$x", ["Narrow", "bike", ["Member", "$a"]]], ["Agent", "$e", "$x"]], "pettachainer-master"),
                         "(: $prf (And (Member $x $class_1) (Agent $e $x) (Inheritance $class_1 bike) (NarrowBy $class_1 (Is $a))) $tv)")
        self.assertEqual(L.query(["Member", "$x", ["Narrow", "report", ["Mod", "progress"]]]),
                         "(: $prf (Member $x (Narrow report (Mod progress))) $tv)")         # the notation: as written

    def test_the_asked_word_of_a_sealed_question_is_a_symbol_there(self):
        """ "Teodor asked who knows who left." In the notation each question binds its asked word, a variable. That
        engine binds a variable in a rule only and refuses one in a stored fact, so the lowering writes each word as
        a symbol, in the question term and where the answer goes — in the statement and in its clause twin; a rule's
        own variable is untouched; a consumer's name for the word comes first; a query keeps the variable."""
        inner = ["Question", "$who_2", ["And", ["Member", "sk_leave_1", "leave"], ["Agent", "sk_leave_1", "$who_2"]]]
        outer = ["Question", "$who", ["And", ["Member", "sk_know_1", "know"], ["Experiencer", "sk_know_1", "$who"],
                                      ["Theme", "sk_know_1", inner]]]
        rule = ["Implication", ["Member", "$x", "person"],
                ["Theme", ["sk_know", "$x"], ["Question", "$how", ["Manner", ["sk_nest", "$x"], "$how"]]]]
        emitted = {"records": [{"name": "c1_theme", "term": ["Theme", "sk_ask_1", outer], "truth": [1.0, 0.99]},
                               {"name": "r1_implication", "term": rule, "truth": [0.0, 0.9]}],
                   "types": {}, "functions": []}
        asked = ("(Question asked__who (And (Member sk_know_1 know) (Experiencer sk_know_1 asked__who) (Theme sk_know_1 "
                 "(Question asked__who_2 (And (Member sk_leave_1 leave) (Agent sk_leave_1 asked__who_2))))))")
        low = LP.lower(emitted, "pettachainer-master")
        self.assertEqual(low["statements"][:2], [f"(: c1_theme (Theme sk_ask_1 {asked}) (STV 1.0 0.99))",
                                                 f"(: clause__c1_theme (ThemeClause sk_ask_1 {asked}) (STV 1.0 0.99))"])
        self.assertIn("(Implication (Member $x person) (Theme (sk_know $x) (Question asked__how (Manner (sk_nest $x) asked__how))))",
                      low["statements"][2])
        self.assertEqual(LP.statement(emitted["records"][0], "pettachainer-master"), low["statements"][0])
        self.assertIn("(Question $who (And", L.notation(emitted)["statements"][0])            # the notation: as written
        named = LP.lower(emitted, "pettachainer-master", symbols={"$who": "who_t7"})
        self.assertIn("(Question who_t7 (And (Member sk_know_1 know) (Experiencer sk_know_1 who_t7)", named["statements"][0])
        self.assertIn("(Question $w (Agent $e $w))", LP.query(["Theme", "sk_ask_1", ["Question", "$w", ["Agent", "$e", "$w"]]], "pettachainer-master"))

    def test_every_example_lowers_to_what_upstream_master_accepts_by_its_stated_contracts(self):
        """Over every catalog example: no narrowed class is left in a statement unless it holds a variable, no unary
        Member is left in a definition, every definition is about an interned class, a statement beyond the records'
        is the clause of a role restated under its clause head directly after its statement, a statement with no rule
        in it holds no variable (that engine refuses a stored fact with one), and the lowering is a function of the
        records (twice the same)."""
        n = narrowed = clauses = 0
        for tid, t in CATALOG.items():
            for section in ("shown", "held_out"):
                for ex in (t.get("examples") or {}).get(section) or []:
                    if not ex.get("instances") or ex.get("context"):
                        continue
                    out = E.emit({"id": "x", "instances": ex["instances"]}, CATALOG)
                    low = LP.lower(out, "pettachainer-master")
                    self.assertEqual(low, LP.lower(out, "pettachainer-master"), (tid, ex["text"]))
                    made = [i for i, st in enumerate(low["statements"]) if st.startswith("(: clause__")]
                    self.assertEqual(len(low["statements"]) - len(made), len(out["statements"]))
                    for i in made:                           # a role's clause: the statement before it, under the clause head
                        name, term = T.split_statement(low["statements"][i])
                        before_name, before = T.split_statement(low["statements"][i - 1])
                        self.assertEqual((name, term[0], term[1:]), (f"clause__{before_name}", "ThemeClause", before[1:]), (tid, ex["text"]))
                        self.assertEqual(before[0], "Theme", (tid, ex["text"]))
                        self.assertTrue(isinstance(term[2], list) and term[2][0][:1].isupper(), (tid, ex["text"]))
                        self.assertEqual(low["statements"][i].rsplit("(STV", 1)[1], low["statements"][i - 1].rsplit("(STV", 1)[1])
                    clauses += len(made)
                    for st in low["statements"]:
                        _name, term = T.split_statement(st)
                        for sub in _narrow_terms(term):
                            self.assertIn(L.render(sub), low["kept"], (tid, ex["text"], st))
                        if not any(sub and sub[0] in ("Implication", "Equivalence") for sub in _subterms(term)):
                            self.assertNotIn("$", st.split(" (STV ")[0].replace('"', ""), (tid, ex["text"]))   # a stored fact: no variable
                    for d in low["definitions"]:
                        name, term = T.split_statement(d)
                        self.assertIn(term[0], ("Inheritance", "NarrowBy"), d)
                        self.assertIn(term[1], low["classes"], d)
                        self.assertFalse(any(len(sub) == 2 and sub[0] == "Member" for sub in _subterms(term)), d)
                    narrowed += bool(low["classes"])
                    n += 1
        self.assertGreater(n, 1000)
        self.assertGreater(narrowed, 30)
        self.assertGreater(clauses, 50)                      # attitudes, continuations, causatives, control verbs


def _subterms(term):
    if isinstance(term, list):
        yield term
        for x in term:
            yield from _subterms(x)


def _narrow_terms(term):
    return [sub for sub in _subterms(term) if sub and sub[0] == "Narrow"]


if __name__ == "__main__":
    unittest.main()
