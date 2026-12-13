"""Tests for the generic emitter (tmpl/emit.py) over the catalog (templates/catalog/*.yaml).

* the catalog loads and passes its structural checks;
* every example that carries an illustration (``emitted`` / ``declarations``) emits exactly
  the illustrated atoms and declarations;
* an attitude seals its complement; a factive also states it flat, and that presupposition
  projects out of a negation over the attitude;
* every example with instances emits, deterministically, and type-checks strictly (C9) with
  the emitter's own declarations;
* scope: an indefinite witness mentioned only inside a negated clause is rendered inside the
  Not, a definite one stays at the top level;
* malformed instances are refused with a reason.

Run from ``templates/``: ``python tests/test_emit.py``
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import catalog as CAT, emit as E, typecheck as T  # noqa: E402

CATALOG = CAT.load()


def atoms_of(statements):
    """The atom texts of statements, proof names dropped."""
    out = []
    for st in statements:
        _, atom = T.split_statement(st)
        out.append(T.render(atom))
    return out


def example(tid: str, text: str) -> dict:
    """The catalog example of a template with this text (shown or held out)."""
    for section in ("shown", "held_out"):
        for ex in CATALOG[tid]["examples"][section]:
            if ex["text"] == text:
                return ex
    raise KeyError(text)


def all_examples():
    for tid, t in CATALOG.items():
        for section in ("shown", "held_out"):
            for ex in (t.get("examples") or {}).get(section) or []:
                if ex.get("instances") and not ex.get("context"):     # a case read after a context: tests/test_blocks.py
                    yield tid, section, ex


class CatalogTests(unittest.TestCase):
    def test_catalog_loads_without_problems(self):
        self.assertIn("transfer", CATALOG)
        for tid, t in CATALOG.items():
            self.assertEqual(t["id"], tid)

    def test_when_conditions_are_checked_by_slot_type(self):
        """A ``when`` clause compares a slot with one of its values (enum), true / false (bool) or
        any lowercase word (lemma, string); an unknown slot or value is a problem."""
        slots = {"level": {"type": "lemma", "class": "Level"}, "for_class": {"type": "lemma", "class": "Class"},
                 "tense": {"type": "enum", "values": ["past", "present"]}, "definite": {"type": "bool"}}
        self.assertEqual(CAT.check_when("not for_class and level != almost and tense == past or definite == true", slots), [])
        self.assertTrue(CAT.check_when("tense == sometime", slots))
        self.assertTrue(CAT.check_when("definite == yes", slots))
        self.assertTrue(CAT.check_when("mood == past", slots))
        self.assertTrue(CAT.check_when("level != Almost", slots))


class EmitTests(unittest.TestCase):
    def test_illustrations_match_the_emitter(self):
        n = 0
        for tid, section, ex in all_examples():
            if not ex.get("emitted"):
                continue
            n += 1
            out = E.emit({"id": "x", "instances": ex["instances"]}, CATALOG)
            self.assertEqual(sorted(atoms_of(out["statements"])), sorted(ex["emitted"]), (tid, ex["text"]))
            want = set(ex["declarations"]) | {d.replace(f" {c})", " Instance)") for d in ex["declarations"]
                                              for c in E.INSTANCE_SUBTYPES if f" {c})" in d}
            self.assertEqual(set(out["declarations"]), want, (tid, ex["text"]))
        self.assertGreaterEqual(n, 2)

    def test_attitude_seals_and_factives_project(self):
        def atoms_for(text):
            ex = next(e for _, _, e in all_examples() if e["text"] == text)
            return atoms_of(E.emit({"id": "a", "instances": ex["instances"]}, CATALOG)["statements"])

        belief = atoms_for("Pieter believes that Odile lent Henrike the trowel.")
        self.assertTrue(any(a.startswith("(Theme sk_believe_1 (And (Member sk_lend_1 lend)") for a in belief))
        self.assertFalse(any(a.startswith("(Member sk_lend_1") or a.startswith("(Agent sk_lend_1") for a in belief))
        know = atoms_for("Marisol knows that Pieter sold the bobbin.")
        self.assertIn("(Agent sk_sell_1 sk_pieter_1)", know)                      # the presupposed complement, flat
        self.assertIn("(Member sk_bobbin_1 bobbin)", know)
        self.assertEqual(sum(a.startswith("(Theme sk_know_1 ") for a in know), 1)
        neg_know = atoms_for("Yusra does not know that Teodor sold the spindle.")
        self.assertEqual(sum(a.startswith("(Not (And (Member sk_know_1 know)") for a in neg_know), 1)
        self.assertIn("(Agent sk_sell_1 sk_teodor_1)", neg_know)                  # projects through the negation
        neg_belief = atoms_for("Teodor does not believe that Lamine sold the spindle.")
        self.assertFalse(any(a.startswith("(Agent sk_sell_1") for a in neg_belief))
        self.assertEqual(len([a for a in neg_belief if a.startswith("(Not ")]), 1)
        modal = atoms_for("Teodor believes that Lamine might lend Ottoline the trowel.")
        self.assertTrue(any(a.startswith("(Theme sk_believe_1 (Might (And ") for a in modal))

    def test_truth_rule_sets_the_confidence(self):
        def stmts(text):
            ex = next(e for _, _, e in all_examples() if e["text"] == text)
            return E.emit({"id": "t", "instances": ex["instances"]}, CATALOG)["statements"]

        self.assertTrue(all(st.endswith("(STV 1.0 0.99))") for st in stmts("Badgers are mustelids.")))
        self.assertTrue(all(st.endswith("(STV 0.9 0.7))") for st in stmts("Badgers are curious.")))   # bare: no proportion stated
        quant = stmts("All badgers are curious.")
        self.assertIn("(: k1_inheritance (Inheritance badger curious) (STV 1.0 0.9))", quant)
        self.assertFalse(any("QuantifierPhrase" in st for st in quant))       # the word stays in the instance record
        neg = stmts("Ferrets are not rodents.")
        self.assertEqual(len(neg), 1)
        self.assertTrue(neg[0].startswith("(: s1_not (Not (Inheritance ferret rodent))") and neg[0].endswith("(STV 1.0 0.99))"))
        self.assertTrue(stmts("Badgers sleep.")[0].endswith("(STV 0.9 0.7))"))                        # a bare generic rule
        self.assertTrue(stmts("Most students laugh.")[0].endswith("(STV 0.9 0.9))"))                  # an explicit quantifier

    def test_scope_atoms_inherit_the_truth_value_of_their_content(self):
        """A negation or a modal over one statement carries that statement's truth value (the
        operand's dial survives the operator); over an event bundle, or over several statements,
        the default stands."""
        empirical = [{"t": "class-statement", "id": "k1", "subject": "ferret", "predicate": "curious", "form": "adjective",
                      "definitional": False, "tense": "present"}, {"t": "negation", "id": "s1", "over": ["@k1"]}]
        self.assertEqual(E.emit({"id": "t", "instances": empirical}, CATALOG)["statements"],
                         ["(: s1_not (Not (Inheritance ferret curious)) (STV 0.9 0.7))"])
        most = [dict(empirical[0], quantifier="most"), empirical[1]]
        out = E.emit({"id": "t", "instances": most}, CATALOG)["statements"]
        self.assertEqual(out, ["(: s1_not (Not (Inheritance ferret curious)) (STV 0.9 0.9))"])   # no companion atom
        modal = [{"t": "class-property", "id": "k1", "subject": "newt", "property": "endangered", "tense": "present"},
                 {"t": "modal", "id": "s1", "over": ["@k1"], "head": "Might", "surface": "might"}]
        self.assertEqual(E.emit({"id": "t", "instances": modal}, CATALOG)["statements"],
                         ["(: s1_might (Might (ClassProperty newt endangered)) (STV 1.0 0.9))"])
        nested = empirical + [{"t": "modal", "id": "s2", "over": ["@s1"], "head": "Might", "surface": "might"}]
        self.assertTrue(E.emit({"id": "t", "instances": nested}, CATALOG)["statements"][0].endswith("(STV 0.9 0.7))"))
        event = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                 {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@n1", "tense": "past"},
                 {"t": "negation", "id": "s1", "over": ["@v1"]}]
        self.assertTrue(E.emit({"id": "t", "instances": event}, CATALOG)["statements"][-1].endswith("(STV 1.0 0.99))"))

    def test_distribution_rule_keeps_the_group_statement_and_skolemizes(self):
        ex = next(e for _, _, e in all_examples() if e["text"] == "Several badgers slept.")
        out = E.emit({"id": "g", "instances": ex["instances"]}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertIn("(Agent sk_sleep_1 sk_group_1)", atoms)                 # the group-level statement stays
        rule = next(a for a in atoms if a.startswith("(Implication"))
        self.assertEqual(rule, "(Implication (PartOf $x sk_group_1) (And (Member (sk_sleep $x) sleep) (Agent (sk_sleep $x) $x) (Past (sk_sleep $x))))")
        self.assertTrue(next(st for st in out["statements"] if "(Implication" in st).endswith("(STV 1.0 0.9))"))
        neg = next(e for _, _, e in all_examples() if e["text"] == "The ferrets did not sleep.")
        natoms = atoms_of(E.emit({"id": "n", "instances": neg["instances"]}, CATALOG)["statements"])
        self.assertTrue(any(a.startswith("(Not (And (Member sk_sleep_1 sleep)") for a in natoms))
        self.assertTrue(any(a.startswith("(Implication (PartOf $x sk_group_1) (Not (And (Member (sk_sleep $x) sleep)") for a in natoms))

    def test_a_distributed_measure_is_stated_in_the_rule_alone(self):
        """Both sacks weigh 20 kilograms: each does. The pair's own measure would be a total the text does not
        state; a group's total with no distribution stays, and so does any other distributed predication."""
        group = {"t": "group", "id": "g1", "class": "sack", "definite": True, "count": 2}
        measure = {"t": "measure", "id": "m1", "bearer": "@g1", "head": "Measure", "dimension": "weight", "magnitude": 20,
                   "unit": "kilogram", "tense": "present"}
        each = E.emit({"id": "m", "instances": [group, measure, {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@m1"]}]},
                      CATALOG)["statements"]
        self.assertIn("(: d1_implication (Implication (PartOf $x sk_group_1) (Measure $x weight 20 kilogram)) (STV 1.0 0.9))", each)
        self.assertFalse(any("(Measure sk_group_1" in s for s in each), each)
        total = E.emit({"id": "t", "instances": [group, measure]}, CATALOG)["statements"]
        self.assertIn("(: m1_measure (Measure sk_group_1 weight 20 kilogram) (STV 1.0 0.99))", total)
        past = dict(measure, tense="past")
        dated = E.emit({"id": "p", "instances": [group, past, {"t": "time", "id": "t1", "event": "@m1", "year": 1990},
                                                 {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@m1"]}]}, CATALOG)["statements"]
        self.assertEqual([s for s in dated if "sk_group_1" in s and "Implication" not in s],
                         ["(: g1_groupof (GroupOf sk_group_1 sack) (STV 1.0 0.99))", "(: g1_cardinality (Cardinality sk_group_1 2) (STV 1.0 0.99))"])
        self.assertFalse(any("sk_weight_1" in s or "sk_time_1" in s for s in dated), dated)   # no state and no time of the pair
        self.assertTrue(any("(Year (sk_time $x) 1990)" in s for s in dated), dated)

    def test_a_comparison_with_no_stated_standard_is_against_an_unknown_of_its_own(self):
        """"The bracket is sturdier and the ladder is longer.": each comparison against an unknown standard of its own —
        never one shared, More is transitive — of the kind of what it stands beside; "less" puts the unknown on the
        greater side; a gap, a factor and "as" keep their shapes; a stated standard mints nothing."""
        things = [{"t": "witness", "id": "x1", "class": "bracket", "definite": True},
                  {"t": "witness", "id": "x2", "class": "ladder", "definite": True}]

        def cmp(i, subject, scale, **more):
            return dict({"t": "comparative", "id": i, "subject": subject, "scale": scale, "relation": "more", "tense": "present"}, **more)

        out = E.emit({"id": "t", "instances": things + [cmp("c1", "@x1", "sturdy"), cmp("c2", "@x2", "long")]}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertIn("(More sturdy sk_bracket_1 sk_standard_1)", atoms)
        self.assertIn("(More long sk_ladder_1 sk_standard_2)", atoms)
        self.assertIn("(: sk_standard_1 Entity)", out["declarations"])
        self.assertIn("(: sk_standard_2 Entity)", out["declarations"])
        for more, atom in (({"relation": "less"}, "(More sturdy sk_standard_1 sk_bracket_1)"),
                           ({"relation": "as"}, "(SameDegree sturdy sk_bracket_1 sk_standard_1)"),
                           ({"relation": "as", "factor": 2}, "(TimesAs sturdy sk_bracket_1 sk_standard_1 2)"),
                           ({"gap": 3, "unit": "metre"}, "(MoreBy sturdy sk_bracket_1 sk_standard_1 3 metre)")):
            self.assertIn(atom, atoms_of(E.emit({"id": "t", "instances": things[:1] + [cmp("c1", "@x1", "sturdy", **more)]}, CATALOG)["statements"]))
        stated = E.emit({"id": "t", "instances": things + [cmp("c1", "@x1", "sturdy", standard="@x2")]}, CATALOG)
        self.assertIn("(More sturdy sk_bracket_1 sk_ladder_1)", atoms_of(stated["statements"]))
        self.assertFalse(any("sk_standard" in s for s in stated["statements"] + stated["declarations"]))
        swim = [{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "activity", "id": "v1", "verb": "swim", "actor": "@n1", "tense": "past"},
                {"t": "comparative", "id": "c1", "subject": "@v1", "scale": "far", "relation": "more"}]
        out = E.emit({"id": "t", "instances": swim}, CATALOG)
        self.assertIn("(More far sk_swim_1 sk_standard_1)", atoms_of(out["statements"]))
        self.assertIn("(: sk_standard_1 Event)", out["declarations"])                      # an event beside an event
        kind = E.emit({"id": "t", "instances": [cmp("c1", "basalt", "hard", classes=True)]}, CATALOG)
        self.assertIn("(More hard basalt sk_standard_1)", atoms_of(kind["statements"]))
        self.assertIn("(: sk_standard_1 Class)", kind["declarations"])                     # a kind beside a kind

    def test_the_standard_the_reader_understands_is_a_link_at_the_top_level(self):
        """"Yusra ran. Teodor did not run faster.": the comparison keeps its unknown standard, inside the denial; what
        the reader takes the standard to be is a coreference link beside it — outside the denial, at its certainty."""
        def stmts(**link):
            insts = [{"t": "named-entity", "id": "n1", "name": "Yusra"}, {"t": "activity", "id": "v1", "verb": "run", "actor": "@n1", "tense": "past"},
                     {"t": "named-entity", "id": "n2", "name": "Teodor"}, {"t": "activity", "id": "v2", "verb": "run", "actor": "@n2", "tense": "past"},
                     dict({"t": "comparative", "id": "c1", "subject": "@v2", "scale": "fast", "relation": "more"}, **link),
                     {"t": "negation", "id": "s1", "over": ["@v2", "@c1"]}]
            return E.emit({"id": "t", "instances": insts}, CATALOG)["statements"]

        denial = "(Not (And (Member sk_run_2 run) (Agent sk_run_2 sk_teodor_1) (Past sk_run_2) (More fast sk_run_2 sk_standard_1)))"
        likely = stmts(standard_understood="@v1", standard_certainty="likely")
        self.assertIn(denial, atoms_of(likely))                                            # the link is no part of what is denied
        self.assertIn("(: c1_coref (Coref sk_standard_1 sk_run_1) (STV 0.8 0.9))", likely)
        self.assertIn("(: c1_coref (Coref sk_standard_1 sk_run_1) (STV 0.99 0.9))", stmts(standard_understood="@v1", standard_certainty="certain"))
        self.assertIn(denial, atoms_of(stmts()))
        self.assertFalse(any("Coref" in s for s in stmts()))
        for bad in ({"standard_understood": "@v1"}, {"standard_certainty": "certain"},                     # one without the other
                    {"standard": "@v1", "standard_understood": "@v1", "standard_certainty": "certain"},   # a stated standard has nothing to understand
                    {"standard_tense": "past"}):                                                           # no standard, no clause of its own
            with self.assertRaises(E.EmitError, msg=bad):
                stmts(**bad)

    def test_when_empty_is_for_an_optional_filler_slot_beside_another(self):
        t = {k: (dict(v) if isinstance(v, dict) else v) for k, v in CATALOG["comparative"].items()}
        self.assertEqual(CAT.check_template(t, "comparative.yaml"), [])
        for spec in ({"type": "filler", "class": "Class", "required": True, "when_empty": {"stem": "standard", "like": "subject"}},
                     {"type": "filler", "class": "Class", "required": False, "when_empty": {"stem": "standard", "like": "standard"}},
                     {"type": "filler", "class": "Class", "required": False, "when_empty": {"stem": "standard", "like": "scale"}},
                     {"type": "filler", "class": "Class", "required": False, "when_empty": "standard"}):
            bad = dict(t, slots=dict(t["slots"], standard=spec))
            self.assertTrue(any("when_empty applies to" in p for p in CAT.check_template(bad, "comparative.yaml")), spec)

    def test_a_unit_the_text_leaves_out_is_a_link_beside_the_measure(self):
        """The chapel seats 90 people and the annex seats 40: the 40 keeps its unit unspecified, and what the reader
        understands is one more statement, at the strength of its certainty."""
        def stmts(**link):
            insts = [{"t": "witness", "id": "x1", "class": "chapel", "definite": True},
                     {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "capacity", "magnitude": 90,
                      "unit": "person", "tense": "present"},
                     {"t": "witness", "id": "x2", "class": "annex", "definite": True},
                     dict({"t": "measure", "id": "m2", "bearer": "@x2", "head": "Measure", "dimension": "capacity", "magnitude": 40,
                           "unit": "unspecified", "tense": "past"}, **link)]
            return E.emit({"id": "u", "instances": insts}, CATALOG)["statements"]

        sure = stmts(unit_understood="person", unit_certainty="certain")
        self.assertIn("(: m2_past (Past (Measure sk_annex_1 capacity 40 unspecified)) (STV 1.0 0.99))", sure)
        self.assertIn("(: m2_impliedunit (ImpliedUnit sk_annex_1 capacity person) (STV 0.99 0.9))", sure)   # the link is not under the tense
        self.assertIn("(: m2_impliedunit (ImpliedUnit sk_annex_1 capacity person) (STV 0.8 0.9))",
                      stmts(unit_understood="person", unit_certainty="likely"))
        self.assertFalse(any("ImpliedUnit" in s for s in stmts()))
        for bad in ({"unit_understood": "person"}, {"unit_certainty": "certain"},                  # one without the other
                    {"unit": "seat", "unit_understood": "person", "unit_certainty": "certain"}):   # a stated unit has nothing to understand
            with self.assertRaises(E.EmitError, msg=bad):
                stmts(**bad)

    def test_the_understood_unit_stands_outside_a_denial_or_a_modal(self):
        """"The lorry weighs nine tonnes and the trailer does not weigh four.": the denial covers the figure, and what
        the reader takes its unit to be is stated beside it — at the top level, at its own certainty."""
        def stmts(scope, certainty="certain"):
            insts = [{"t": "witness", "id": "x1", "class": "lorry", "definite": True},
                     {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "weight", "magnitude": 9,
                      "unit": "tonne", "tense": "present"},
                     {"t": "witness", "id": "x2", "class": "trailer", "definite": True},
                     {"t": "measure", "id": "m2", "bearer": "@x2", "head": "Measure", "dimension": "weight", "magnitude": 4,
                      "unit": "unspecified", "unit_understood": "tonne", "unit_certainty": certainty, "tense": "present"}, scope]
            return E.emit({"id": "t", "instances": insts}, CATALOG)["statements"]

        denied = stmts({"t": "negation", "id": "s1", "over": ["@m2"]})
        self.assertIn("(: s1_not (Not (Measure sk_trailer_1 weight 4 unspecified)) (STV 1.0 0.99))", denied)
        self.assertIn("(: m2_impliedunit (ImpliedUnit sk_trailer_1 weight tonne) (STV 0.99 0.9))", denied)
        might = stmts({"t": "modal", "id": "s1", "head": "Might", "over": ["@m2"]}, "likely")
        self.assertIn("(: s1_might (Might (Measure sk_trailer_1 weight 4 unspecified)) (STV 1.0 0.99))", might)
        self.assertIn("(: m2_impliedunit (ImpliedUnit sk_trailer_1 weight tonne) (STV 0.8 0.9))", might)

    def test_resolves_is_for_a_projected_link_whose_strength_a_slot_gives(self):
        t = {k: (dict(v) if isinstance(v, dict) else v) for k, v in CATALOG["measure"].items()}
        self.assertEqual(CAT.check_template(t, "measure.yaml"), [])
        link = next(e for e in t["emits"] if e.get("resolves"))
        for bad in (dict(link, resolves="units"), {k: v for k, v in link.items() if k != "project"},
                    {k: v for k, v in link.items() if k != "truth"}, {k: v for k, v in link.items() if k != "if_filled"}):
            broken = dict(t, emits=[bad if e is link else e for e in t["emits"]])
            self.assertTrue(any("resolves names" in p for p in CAT.check_template(broken, "measure.yaml")), bad)

    def test_a_denied_condition_is_a_rule_that_a_stated_denial_meets(self):
        """"If Yusra does not sing, Lamine leaves" names the negation in ``condition``: the denied event is the rule's
        variable under the Not and the consequence a function of it, as in the positive rule, so the premise is a
        stated denial's own term with the variable in the event's place; a clause in the present is written once more
        for a past and for a future denial. An indefinite that the denial alone mentions is a variable under the Not,
        one that the consequence names again has its statement beside it; a denied state is the flat atom, and no
        shape names a denied clause as an occasion."""
        def stmts(*insts):
            return E.emit({"id": "t", "instances": list(insts)}, CATALOG)["statements"]

        def rules(*insts):
            return [s for s in stmts(*insts) if "(Implication " in s]

        yusra, lamine = ({"t": "named-entity", "id": i, "name": n} for i, n in (("n1", "Yusra"), ("n2", "Lamine")))
        sing = {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "present"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"]}
        leave = {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n2", "tense": "present"}
        rule = {"t": "conditional", "id": "r1", "condition": ["@s1"], "over": ["@m1"]}
        then = "(And (Member (sk_leave $e) leave) (Agent (sk_leave $e) sk_lamine_1))"
        denied = "(Not (And (Member $e sing) (Agent $e sk_yusra_1){}))"
        three = rules(yusra, lamine, sing, no, leave, rule)
        self.assertEqual(three, [f"(: r1_implication{n} (Implication {denied.format(tense)} {then}) (STV 1.0 0.9))"
                                 for n, tense in (("", ""), ("_2", " (Past $e)"), ("_3", " (Future $e)"))])
        self.assertEqual(rules(yusra, lamine, sing, no, leave, dict(rule, word="unless")), three)      # the word is recorded only …
        for word in ("unless", "Unless"):                                # … and a reply that records it over the clause itself would
            with self.assertRaises(E.EmitError) as caught:               # read as the opposite rule: refused, nothing is repaired
                stmts(yusra, lamine, sing, leave, dict(rule, condition=["@v1"], word=word))
            self.assertIn("condition names a negation when word == unless", str(caught.exception))
        self.assertEqual(len(rules(yusra, lamine, sing, {"t": "activity", "id": "v2", "verb": "hum", "actor": "@n2", "tense": "present"},
                                   dict(no, over=["@v2"]), leave, dict(rule, condition=["@v1", "@s1"], word="unless"))), 3)   # one denial is enough
        # the positive rule is as it was: one rule, any singing
        self.assertEqual(rules(yusra, lamine, sing, leave, dict(rule, condition=["@v1"])),
                         [f"(: r1_implication (Implication (And (Member $e sing) (Agent $e sk_yusra_1)) {then}) (STV 1.0 0.9))"])
        # a stated denial in any tense is the premise of exactly one of the three, the denied event in the variable's place
        premises = [r.split("(Implication ")[1].split(" (And (Member (sk_leave")[0].replace("$e", "sk_sing_1") for r in three]
        for tense in ("present", "past", "future"):
            stated = stmts(yusra, dict(sing, tense=tense), no)[-1]
            self.assertEqual([f"(: s1_not {p} (STV 1.0 0.99))" == stated for p in premises].count(True), 1, tense)
        # a condition with a tense of its own is one rule
        past = rules(yusra, lamine, dict(sing, tense="past"), no, dict(leave, tense="past"), rule)
        self.assertEqual(past, ["(: r1_implication (Implication (Not (And (Member $e sing) (Agent $e sk_yusra_1) (Past $e))) "
                                "(And (Member (sk_leave $e) leave) (Agent (sk_leave $e) sk_lamine_1) (Past (sk_leave $e)))) (STV 1.0 0.9))"])
        perfect = rules(yusra, lamine, dict(sing, aspect="perfect"), no, leave, rule)       # has not sung: the past is its own,
        self.assertEqual([r.count("(Past $e)") + r.count("(Future $e)") for r in perfect], [1, 2])   # and no rule is written twice
        # an indefinite that the denial alone mentions is a variable under it …
        ferret = {"t": "witness", "id": "x1", "class": "ferret"}
        eat = {"t": "activity", "id": "v1", "verb": "eat", "actor": "@x1", "tense": "present"}
        worry = {"t": "activity", "id": "v2", "verb": "worry", "actor": "@n2", "tense": "present"}
        self.assertIn("(Implication (Not (And (Member $e eat) (Agent $e $x) (Member $x ferret))) (And (Member (sk_worry $e) worry)",
                      rules(lamine, ferret, eat, no, worry, dict(rule, over=["@v2"]))[0])
        barn = {"t": "witness", "id": "x1", "class": "barn"}
        place = {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"}
        self.assertIn("(Not (And (Member $e sing) (Agent $e sk_yusra_1) (Location $e $x) (Member $x barn)))",
                      rules(yusra, lamine, barn, sing, place, no, leave, rule)[0])
        # … and one that the consequence names again has its own statement beside the denial, once
        feed = {"t": "activity", "id": "v2", "verb": "feed", "actor": "@n2", "patient": "@x1", "tense": "present"}
        fed = rules(lamine, ferret, eat, no, feed, dict(rule, over=["@v2"]))
        self.assertEqual(len(fed), 3)
        self.assertIn("(Implication (And (Not (And (Member $e eat) (Agent $e $x))) (Member $x ferret)) "
                      "(And (Member (sk_feed $e) feed) (Agent (sk_feed $e) sk_lamine_1) (Patient (sk_feed $e) $x)))", fed[0])
        # a condition beside a denied one: both events are the rule's
        hum = {"t": "activity", "id": "v2", "verb": "hum", "actor": "@n2", "tense": "present"}
        both = rules(yusra, lamine, sing, hum, dict(no, over=["@v2"]), leave, dict(rule, condition=["@v1", "@s1"]))
        self.assertEqual(len(both), 3)
        self.assertIn("(Implication (And (Member $e sing) (Agent $e sk_yusra_1) (Not (And (Member $e2 hum) (Agent $e2 sk_lamine_1)))) "
                      "(And (Member (sk_leave $e $e2) leave)", both[0])
        # a denied state is the flat atom — in the state rule of another condition too — and no During names a denied clause
        gate, hatch = ({"t": "witness", "id": i, "class": c, "definite": True} for i, c in (("x1", "gate"), ("x2", "hatch")))
        is_open = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "open", "form": "adjective", "tense": "present"}
        shut = {"t": "copular", "id": "c2", "subject": "@x2", "predicate": "shut", "form": "adjective", "tense": "present"}
        left = "(And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_lamine_1))"
        self.assertEqual(rules(gate, lamine, is_open, dict(no, over=["@c1"]), leave, rule),
                         [f"(: r1_implication (Implication (Not (Member sk_gate_1 open)) {left}) (STV 1.0 0.9))"])
        self.assertEqual(rules(gate, hatch, lamine, is_open, shut, dict(no, over=["@c2"]), leave, dict(rule, condition=["@c1", "@s1"])), [
            f"(: r1_implication (Implication (And (Member sk_gate_1 open) (Not (Member sk_hatch_1 shut))) {left}) (STV 1.0 0.9))",
            "(: r1_implication_2 (Implication (And (Holds $s (Member sk_gate_1 open)) (Not (Member sk_hatch_1 shut))) "
            "(And (Member (sk_leave $s) leave) (Agent (sk_leave $s) sk_lamine_1) (During (sk_leave $s) $s))) (STV 1.0 0.9))"])
        event = rules(gate, yusra, lamine, is_open, sing, no, leave, dict(rule, condition=["@c1", "@s1"]))
        self.assertEqual(len(event), 6)                                               # the flat rule and the state rule, three tenses each
        self.assertTrue(all("(During" not in r for r in event[:3]))
        self.assertTrue(all(r.count("(During ") == 1 and "(During (sk_leave $e $s) $s)" in r for r in event[3:]))

    def test_a_denied_clause_on_a_class_is_under_the_not_with_its_event_a_variable(self):
        """The same two keys on a generalization's and on a class property's ``condition``: "farmers who do not rest
        grumble" denies any resting by the member — the event a variable under the Not, the member's own grumbling a
        function of both, a rule per tense — where the event was a fixed symbol, a premise nothing could meet. An
        indefinite of the denied clause is a variable under the Not; a denied state of the member (when not warm) was a
        live rule before and reads the same."""
        def rules(*insts):
            return [s for s in E.emit({"id": "t", "instances": list(insts)}, CATALOG)["statements"] if "(Implication " in s]

        farmer = {"t": "range", "id": "q1", "class": "farmer"}
        rest = {"t": "activity", "id": "v1", "verb": "rest", "actor": "@q1", "tense": "present"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"]}
        grumble = {"t": "activity", "id": "v2", "verb": "grumble", "actor": "@q1", "tense": "present"}
        rule = {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@s1"], "over": ["@v2"]}
        then = "(And (Member (sk_grumble $x $e) grumble) (Agent (sk_grumble $x $e) $x))"
        self.assertEqual(rules(farmer, rest, no, grumble, rule), [
            f"(: r1_implication{n} (Implication (And (Member $x farmer) (Not (And (Member $e rest) (Agent $e $x){tense}))) {then}) (STV 0.9 0.7))"
            for n, tense in (("", ""), ("_2", " (Past $e)"), ("_3", " (Future $e)"))])
        fence = {"t": "witness", "id": "x1", "class": "fence"}
        mend = {"t": "activity", "id": "v1", "verb": "mend", "actor": "@q1", "patient": "@x1", "tense": "present"}
        self.assertIn("(Not (And (Member $e mend) (Agent $e $x) (Patient $e $y) (Member $y fence)))", rules(farmer, fence, mend, no, grumble, rule)[0])
        restless = {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "restless", "form": "adjective", "tense": "present"}
        prop = {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@s1"], "over": ["@c1"]}
        got = rules(farmer, rest, no, restless, prop)
        self.assertEqual(len(got), 3)
        self.assertIn("(Implication (And (Member $x farmer) (Not (And (Member $e rest) (Agent $e $x)))) (Member $x restless))", got[0])
        warm = {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "warm", "form": "adjective", "tense": "present"}
        self.assertEqual(rules(farmer, restless, warm, dict(no, over=["@c2"]), prop),
                         ["(: r1_implication (Implication (And (Member $x farmer) (Not (Member $x warm))) (Member $x restless)) (STV 0.9 0.7))"])
        for tid in ("generic", "conditional-property"):
            self.assertEqual([CATALOG[tid]["slots"]["condition"].get(k) for k in ("through_denial", "denied_tenses")], [True, ["past", "future"]], tid)

    def test_the_catalog_check_holds_the_keys_of_a_denied_condition(self):
        fresh = lambda: json.loads(json.dumps(CATALOG["conditional"]))    # noqa: E731
        self.assertEqual([fresh()["slots"]["condition"][k] for k in ("through_denial", "denied_tenses", "denial_when")],
                         [True, ["past", "future"], "word == unless"])
        for change, message in (
                (lambda t: t["slots"]["condition"].pop("as_variable"), "through_denial: true applies to a refs slot with as_variable: true"),
                (lambda t: t["slots"]["over"].update(through_denial=True), "through_denial: true applies to a refs slot with as_variable: true"),
                (lambda t: t["slots"]["word"].update(through_denial=True), "through_denial applies to refs slots only"),
                (lambda t: t["slots"]["condition"].pop("through_denial"), "denied_tenses lists tenses, on a slot with through_denial: true"),
                (lambda t: t["slots"]["condition"].update(denied_tenses=[]), "denied_tenses lists tenses"),
                (lambda t: t["slots"]["over"].update(denial_when="word == unless"), "denial_when applies to a slot with through_denial: true"),
                (lambda t: t["slots"]["condition"].update(denial_when="words == unless"), "denial_when: when mentions 'words', not a slot")):
            t = fresh()
            change(t)
            self.assertIn(message, " | ".join(CAT.check_template(t, "catalog/conditional.yaml")), message)

    def test_a_vague_amount_is_kept_as_written_where_the_number_would_stand(self):
        """Where the text gives no number the phrase is kept as written, a surface record on the same thing: a vague
        distance beside its ordering ("immediately after the audit"), a vague count in the count's place ("many times",
        "several times a year"), a duration with no number on the event ("for hours"). Nothing else changes, the record
        follows its event under a scope, and a phrase never stands beside the number it replaces."""
        def stmts(*insts):
            return E.emit({"id": "t", "instances": list(insts)}, CATALOG)["statements"]

        ines = {"t": "named-entity", "id": "n1", "name": "Ines"}
        audit = {"t": "witness", "id": "x1", "class": "audit", "definite": True, "eventive": True}
        leave = {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past"}
        after = {"t": "time-relation", "id": "r1", "event": "@m1", "reference": "@x1", "head": "After", "word": "after"}
        self.assertEqual(stmts(ines, audit, leave, dict(after, distance="immediately")), stmts(ines, audit, leave, after)
                         + ['(: r1_beforebyphrase (BeforeByPhrase sk_audit_1 sk_leave_1 "immediately") (STV 1.0 0.99))'])
        before = dict(after, head="Before", word="before", distance="long")
        self.assertEqual(stmts(ines, audit, leave, before)[-2:],
                         ["(: r1_before (Before sk_leave_1 sk_audit_1) (STV 1.0 0.99))",
                          '(: r1_beforebyphrase (BeforeByPhrase sk_leave_1 sk_audit_1 "long") (STV 1.0 0.99))'])
        might = {"t": "modal", "id": "s1", "over": ["@m1"], "head": "Might", "surface": "might"}
        self.assertIn('(Before sk_leave_1 sk_audit_1) (BeforeByPhrase sk_leave_1 sk_audit_1 "long")))',
                      stmts(ines, audit, dict(leave, tense="present"), before, might)[-1])
        with self.assertRaises(E.EmitError):                                          # a distance is said of an ordering only
            stmts(ines, audit, leave, dict(after, head="During", word="during", distance="long"))

        cough = {"t": "activity", "id": "v1", "verb": "cough", "actor": "@n1", "tense": "past"}
        twice = {"t": "frequency", "id": "f1", "event": "@v1", "times": 2, "word": "twice"}
        many = {"t": "frequency", "id": "f1", "event": "@v1", "quantity": "many", "word": "many times"}
        self.assertEqual(stmts(ines, cough, many),
                         stmts(ines, cough) + ['(: f1_timesphrase (TimesPhrase sk_cough_1 "many") (STV 1.0 0.99))'])
        with self.assertRaises(E.EmitError):                                          # the phrase or the number, never both
            stmts(ines, cough, dict(twice, quantity="many"))
        meadow = {"t": "witness", "id": "x1", "class": "meadow", "definite": True}
        mow = {"t": "activity", "id": "v1", "verb": "mow", "actor": "@n1", "patient": "@x1", "tense": "present"}
        year = {"t": "range", "id": "q1", "class": "year"}
        rate = {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@v1"], "times": 2, "word": "twice a year"}
        vague = {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@v1"], "quantity": "several", "word": "several times a year"}
        counted = stmts(ines, meadow, mow, year, rate)
        self.assertIn("(Times (sk_mow $x) 2)", counted[-1])
        self.assertEqual(stmts(ines, meadow, mow, year, vague),
                         [s.replace("(Times (sk_mow $x) 2)", '(TimesPhrase (sk_mow $x) "several")') for s in counted])

        work = {"t": "activity", "id": "v1", "verb": "work", "actor": "@n1", "tense": "past"}
        hours = {"t": "duration", "id": "a1", "event": "@v1", "phrase": "hours"}
        self.assertEqual(stmts(ines, work, hours), stmts(ines, work) + ['(: a1_duration (Duration sk_work_1 "hours") (STV 1.0 0.99))'])
        no = {"t": "negation", "id": "s1", "over": ["@v1"]}
        self.assertEqual(stmts(ines, work, dict(hours, phrase="long"), no)[-1],
                         '(: s1_not (Not (And (Member sk_work_1 work) (Agent sk_work_1 sk_ines_1) (Past sk_work_1) '
                         '(Duration sk_work_1 "long"))) (STV 1.0 0.99))')
        loom = {"t": "witness", "id": "x1", "class": "loom", "definite": True}
        idle = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "idle", "form": "adjective", "tense": "past"}
        state = stmts(loom, idle, {"t": "duration", "id": "a1", "event": "@c1", "phrase": "a long time"})
        self.assertIn("(: c1_holds (Holds sk_idle_1 (Member sk_loom_1 idle)) (STV 1.0 0.99))", state)   # the state the phrase hangs on
        self.assertEqual(state[-1], '(: a1_duration (Duration sk_idle_1 "a long time") (STV 1.0 0.99))')

    def test_a_judgment_of_a_fact_is_a_statement_that_holds_the_clause(self):
        """"Regrettably, Teodor sold the loom.": the clause is stated exactly as without the adverb, and the judgment is one
        more statement that holds it, ``(Evaluation (And …) regrettably)``. Over a denial it holds the denial, and a clause
        with no event of its own gets no state for it. In what somebody said it is sealed with its clause."""
        teo = {"t": "named-entity", "id": "n1", "name": "Teodor"}
        loom = {"t": "witness", "id": "x1", "class": "loom", "definite": True}
        sell = {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past"}
        judged = {"t": "evaluation", "id": "y1", "over": ["@e1"], "word": "regrettably"}

        def stmts(*insts):
            return E.emit({"id": "t", "instances": list(insts)}, CATALOG)["statements"]

        sale = "(And (Member sk_sell_1 sell) (Agent sk_sell_1 sk_teodor_1) (Theme sk_sell_1 sk_loom_1) (Past sk_sell_1))"
        self.assertEqual(stmts(teo, loom, sell, judged),
                         stmts(teo, loom, sell) + [f"(: y1_evaluation (Evaluation {sale} regrettably) (STV 1.0 0.99))"])
        thermos = [{"t": "witness", "id": "x1", "class": "thermos", "definite": True},
                   {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "intact", "form": "adjective", "tense": "present"}]
        no = {"t": "negation", "id": "s1", "over": ["@c1"]}
        denied = stmts(*thermos, no, {"t": "evaluation", "id": "y1", "over": ["@s1"], "word": "sadly"})
        self.assertEqual(denied, stmts(*thermos, no)
                         + ["(: y1_evaluation (Evaluation (Not (Member sk_thermos_1 intact)) sadly) (STV 1.0 0.99))"])
        flat = stmts(*thermos, {"t": "evaluation", "id": "y1", "over": ["@c1"], "word": "fortunately"})
        self.assertEqual(flat[-1], "(: y1_evaluation (Evaluation (Member sk_thermos_1 intact) fortunately) (STV 1.0 0.99))")
        self.assertFalse(any("Holds" in s for s in denied + flat))
        lam = {"t": "named-entity", "id": "n2", "name": "Lamine"}
        said = stmts(lam, teo, loom, sell, judged,
                     {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n2", "content": ["@e1", "@y1"], "factive": False, "tense": "past"})
        self.assertIn(f"(: a1_theme (Theme sk_say_1 (And {sale[5:-1]} (Evaluation {sale} regrettably))) (STV 1.0 0.99))", said)
        self.assertFalse(any(s.startswith(("(: y1_", "(: e1_")) for s in said))

    def test_a_particle_over_a_denial_is_a_statement_that_holds_it(self):
        """"Ottoline has not replied yet." / "still has not replied": the not-replying goes on — the denial is stated
        exactly as without the particle, and the particle is a second statement that holds it, ``(Still (Not …))``;
        "did not reply again" denies the particle with its clause. A denied state needs no state symbol. In what
        somebody said the particle is listed with the denial."""
        ott = {"t": "named-entity", "id": "n1", "name": "Ottoline"}
        reply = {"t": "activity", "id": "v1", "verb": "reply", "actor": "@n1", "tense": "past"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"]}
        still = {"t": "particle", "id": "p1", "over": ["@s1"], "head": "Still"}

        def stmts(*more):
            return E.emit({"id": "t", "instances": [ott, reply, *more]}, CATALOG)["statements"]

        denial = "(Not (And (Member sk_reply_1 reply) (Agent sk_reply_1 sk_ottoline_1) (Past sk_reply_1)))"
        self.assertEqual(stmts(no, still), stmts(no) + [f"(: p1_still (Still {denial}) (STV 1.0 0.99))"])
        self.assertIn(f"(: s1_not {denial} (STV 1.0 0.99))", stmts(no, still))
        inside = stmts({"t": "particle", "id": "p1", "event": "@v1", "head": "Again"}, no)
        self.assertIn(f"(: s1_not {denial[:-2]} (Again sk_reply_1))) (STV 1.0 0.99))", inside)
        self.assertFalse(any(s.startswith("(: p1_") for s in inside))
        trench = [{"t": "witness", "id": "x1", "class": "trench", "definite": True},
                  {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "straight", "form": "adjective", "tense": "present"},
                  {"t": "negation", "id": "s1", "over": ["@c1"]}, still]
        state = E.emit({"id": "t", "instances": trench}, CATALOG)["statements"]
        self.assertIn("(: s1_not (Not (Member sk_trench_1 straight)) (STV 1.0 0.99))", state)             # the plain denial, no state minted
        self.assertIn("(: p1_still (Still (Not (Member sk_trench_1 straight))) (STV 1.0 0.99))", state)
        said = stmts(no, still, {"t": "named-entity", "id": "n2", "name": "Ines"},
                     {"t": "communication", "id": "c1", "verb": "say", "speaker": "@n2", "content": ["@s1", "@p1"], "tense": "past"})
        self.assertIn(f"(: c1_theme (Theme sk_say_1 (And {denial} (Still {denial}))) (STV 1.0 0.99))", said)
        self.assertFalse(any(s.startswith(("(: p1_", "(: s1_")) for s in said))
        for bad in ({"event": "@v1", "over": ["@s1"]}, {}):                               # exactly one of the two
            with self.assertRaises(E.EmitError, msg=bad):
                stmts(no, dict({"t": "particle", "id": "p1", "head": "Still"}, **bad))

    def test_a_plural_pronoun_for_several_things_has_them_as_parts(self):
        """A kettle and a lamp … them: with ``part`` each thing is a part of what the pronoun names, at the link's
        strength; a plain link stays an identity."""
        def stmts(**mark):
            insts = [{"t": "witness", "id": "x1", "class": "kettle"}, {"t": "witness", "id": "x2", "class": "lamp"},
                     {"t": "activity", "id": "v1", "verb": "wash", "patient": "@x1", "tense": "past"},
                     {"t": "activity", "id": "v2", "verb": "wash", "patient": "@x2", "tense": "past"},
                     {"t": "mention", "id": "m1", "word": "them"},
                     {"t": "activity", "id": "v3", "verb": "dry", "patient": "@m1", "tense": "past"},
                     dict({"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain"}, **mark),
                     dict({"t": "coref", "id": "c2", "mention": "@m1", "antecedent": "@x2", "certainty": "likely"}, **mark)]
            return E.emit({"id": "p", "instances": insts}, CATALOG)["statements"]

        parts = stmts(part=True)
        self.assertIn("(: c1_partof (PartOf sk_kettle_1 sk_them_1) (STV 0.99 0.9))", parts)
        self.assertIn("(: c2_partof (PartOf sk_lamp_1 sk_them_1) (STV 0.8 0.9))", parts)
        self.assertFalse(any("(Coref " in s for s in parts), parts)
        plain = stmts()
        self.assertIn("(: c1_coref (Coref sk_them_1 sk_kettle_1) (STV 0.99 0.9))", plain)
        self.assertFalse(any("(PartOf " in s for s in plain), plain)

    def test_generic_rules_over_a_variable(self):
        def stmts(text):
            ex = next(e for _, _, e in all_examples() if e["text"] == text)
            return E.emit({"id": "g", "instances": ex["instances"]}, CATALOG)["statements"]

        every = stmts("Every ferret slept.")
        self.assertIn("(: r1_implication (Implication (Member $x ferret) (And (Member (sk_sleep $x) sleep) (Agent (sk_sleep $x) $x) (Past (sk_sleep $x)))) (STV 1.0 0.9))", every)
        self.assertFalse(any("QuantifierPhrase" in st for st in every))       # the word stays in the range instance
        self.assertTrue(next(st for st in stmts("Few ferrets slept.") if "Implication" in st).endswith("(STV 0.1 0.9))"))
        self.assertTrue(next(st for st in stmts("No ferret slept.") if "Implication" in st).endswith("(STV 0.0 0.9))"))
        bare = stmts("Badgers sleep.")
        self.assertEqual(len(bare), 1)
        self.assertTrue(bare[0].endswith("(STV 0.9 0.7))") and "(Past" not in bare[0])          # a bare generic: confidence 0.7
        indef = [a for a in atoms_of(stmts("Every student read a letter.")) if a.startswith("(Implication")]
        self.assertEqual(indef, ["(Implication (Member $x student) (And (Member (sk_read $x) read) (Agent (sk_read $x) $x) (Patient (sk_read $x) (sk_letter $x)) (Past (sk_read $x)) (Member (sk_letter $x) letter)))"])
        defin = atoms_of(stmts("Every student read the letter."))
        self.assertIn("(Member sk_letter_1 letter)", defin)
        self.assertTrue(any("(Patient (sk_read $x) sk_letter_1)" in a for a in defin))
        two = atoms_of(stmts("Every ferret feared every heron."))
        self.assertTrue(any(a.startswith("(Implication (And (Member $x ferret) (Member $y heron)) (And (Member (sk_fear $x $y) fear) (Experiencer (sk_fear $x $y) $x) (Stimulus (sk_fear $x $y) $y)") for a in two))
        neg = atoms_of(stmts("Ferrets do not sleep."))
        self.assertTrue(any(a.startswith("(Implication (Member $x ferret) (Not (And (Member (sk_sleep $x) sleep)") for a in neg))

    def test_when_clauses_are_case_insensitive(self):
        self.assertTrue(E.holds("factive == true", {"factive": True}))
        self.assertFalse(E.holds("factive == true", {"factive": False}))
        self.assertTrue(E.holds("head == might", {"head": "Might"}))
        self.assertTrue(E.holds("tense == past or aspect == perfect", {"tense": "present", "aspect": "perfect"}))
        lists = {"symmetric": ["married", "cousin"]}                      # a list of the template's lexicon
        self.assertTrue(E.holds("relation in symmetric", {"relation": "married"}, lists))
        self.assertFalse(E.holds("relation in symmetric", {"relation": "depend"}, lists))
        self.assertTrue(E.holds("relation not in symmetric", {"relation": "depend"}, lists))
        self.assertFalse(E.holds("relation in symmetric", {"relation": "married"}))         # no lexicon: no membership

    def test_every_example_emits_deterministically(self):
        for tid, section, ex in all_examples():
            item = {"id": f"{tid}-{section}", "instances": ex["instances"]}
            a = E.emit(item, CATALOG)
            b = E.emit(json.loads(json.dumps(item)), CATALOG)
            self.assertEqual(a["statements"], b["statements"], (tid, ex["text"]))
            self.assertTrue(a["statements"], (tid, ex["text"]))

    def test_every_example_typechecks_strictly(self):
        records = []
        for tid, section, ex in all_examples():
            out = E.emit({"id": f"{tid}-{section}", "instances": ex["instances"]}, CATALOG)
            records.append({"id": f"{tid}:{ex['text']}", "statements": out["statements"],
                            "declarations": out["declarations"]})
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            for r in records:
                fh.write(json.dumps(r) + "\n")
            path = fh.name
        report = path + ".report.json"
        try:
            T.main([path, "--no-infer", "--report", report])
            with open(report, encoding="utf-8") as fh:
                rep = json.load(fh)
        finally:
            for p in (path, report):
                if os.path.exists(p):
                    os.unlink(p)
        bad = [f for f in rep["findings"] if f["kind"] in ("type", "type-conflict", "parse-error")]
        self.assertEqual(bad, [], bad[:3])
        self.assertEqual(rep["passed"], rep["statements"])

    def test_negated_transfer_scopes_its_witness(self):
        ex = next(e for _, _, e in all_examples() if e["text"] == "Lamine did not hand Teodor an envelope.")
        out = E.emit({"id": "neg", "instances": ex["instances"]}, CATALOG)
        atoms = atoms_of(out["statements"])
        nots = [a for a in atoms if a.startswith("(Not ")]
        self.assertEqual(len(nots), 1, atoms)
        self.assertIn("(Member sk_envelope_1 envelope)", nots[0])      # the witness lives inside the Not
        self.assertIn("(Past sk_hand_1)", nots[0])                     # tense inside the scope
        self.assertFalse(any(a.startswith("(Member sk_envelope_1") for a in atoms))   # not at top level
        self.assertIn('(Name sk_lamine_1 "Lamine")', atoms)                 # names stay at top level

    def test_attachment_follows_its_head(self):
        """A location is rendered wherever its event is: flat at the top level, inside a negation's
        bundle, inside a generalization's rule; its statement is owned by the attachment instance."""
        def example(tid, text):
            t = CATALOG[tid]
            return next(e for s in ("shown", "held_out") for e in t["examples"][s] if e["text"] == text)
        flat = E.emit({"id": "f", "instances": example("location", "Marisol laughed in the granary.")["instances"]}, CATALOG)
        self.assertIn("(Location sk_laugh_1 sk_granary_1)", atoms_of(flat["statements"]))
        self.assertEqual([d["inst"] for d in flat["detail"] if d["term"].startswith("(Location")], ["l1"])
        neg = E.emit({"id": "n", "instances": example("location", "Teodor did not laugh in the barn.")["instances"]}, CATALOG)
        natoms = atoms_of(neg["statements"])
        self.assertEqual(sum(a.startswith("(Not (And") and "(Location sk_laugh_1 sk_barn_1)" in a for a in natoms), 1)
        self.assertFalse(any(a.startswith("(Location") for a in natoms))          # nothing leaks out of the negation
        self.assertIn("(Member sk_barn_1 barn)", natoms)                           # the definite place stays presupposed
        rule = E.emit({"id": "r", "instances": example("location", "Every ferret slept in the barn.")["instances"]}, CATALOG)
        ratoms = atoms_of(rule["statements"])
        self.assertTrue(any(a.startswith("(Implication") and "(Location (sk_sleep $x) sk_barn_1)" in a for a in ratoms))
        indef = [{"t": "range", "id": "q1", "class": "ferret", "quantifier": "every", "predicate": "sleep"},
                 {"t": "witness", "id": "x1", "class": "barn"},
                 {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@q1", "tense": "past"},
                 {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"},
                 {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"]}]
        iatoms = atoms_of(E.emit({"id": "i", "instances": indef}, CATALOG)["statements"])
        self.assertTrue(any("(Member (sk_barn $x) barn)" in a and "(Location (sk_sleep $x) (sk_barn $x))" in a for a in iatoms))
        with self.assertRaises(E.EmitError):                                        # an attachment needs its head
            E.emit({"id": "b", "instances": [{"t": "location", "id": "l1", "event": "laugh", "place": "barn",
                                              "head": "Location", "preposition": "in"}]}, CATALOG)

    def test_yaml_booleans_are_refused_where_words_belong(self):
        bad = [{"t": "witness", "id": "x1", "class": "ledger", "definite": True},
               {"t": "witness", "id": "x2", "class": "workbench", "definite": True},
               {"t": "locative", "id": "l1", "thing": "@x1", "place": "@x2", "head": True, "preposition": True, "tense": "present"}]
        with self.assertRaises(E.EmitError) as cm:
            E.emit({"id": "b", "instances": bad}, CATALOG)
        self.assertTrue(any("boolean where a word is expected" in p for p in cm.exception.args[0]))

    def test_a_year_before_a_noun_is_only_its_description(self):
        """A time that only narrows a noun (a 1923 tractor) emits and declares nothing of its own;
        a time another instance names as itself (since 2019) keeps its atoms."""
        tractor = next(ex for _, _, ex in all_examples() if ex["text"] == "Bram sold a 1923 tractor.")
        out = E.emit({"id": "t", "instances": [dict(i) for i in tractor["instances"]]}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertIn("(Member sk_tractor_1 (Narrow tractor (Mod (Year 1923))))", atoms)
        self.assertEqual([a for a in atoms if "sk_time" in a], [])
        self.assertEqual([d for d in out["declarations"] if "sk_time" in d], [])
        since = next(ex for _, _, ex in all_examples() if ex["text"] == "Yusra has worked at the mill since 2019.")
        atoms = atoms_of(E.emit({"id": "t", "instances": [dict(i) for i in since["instances"]]}, CATALOG)["statements"])
        self.assertIn("(Year sk_time_1 2019)", atoms)

    def test_time_attaches_names_are_constants_and_eventive_witnesses_are_events(self):
        def example(tid, text):
            t = CATALOG[tid]
            return next(e for s in ("shown", "held_out") for e in t["examples"][s] if e["text"] == text)
        deictic = E.emit({"id": "a", "instances": [dict(i) for i in example("time", "Marisol laughed yesterday.")["instances"]]}, CATALOG)
        datoms = atoms_of(deictic["statements"])
        self.assertIn("(Time sk_laugh_1 sk_time_1)", datoms)
        self.assertIn("(BeforeBy sk_time_1 sk_now_1 1 day)", datoms)                # a deictic is an offset from the anchor
        self.assertTrue({"(: sk_now_1 TimeTerm)", "(: day Class)"} <= set(deictic["declarations"]))
        dated = E.emit({"id": "d", "instances": [dict(i) for i in example("time", "Lamine baked bread today.")["instances"]],
                        "reference_time": "2026-10-18"}, CATALOG)
        self.assertTrue({"(BeforeBy sk_time_1 sk_now_1 0 day)", "(Day sk_now_1 18)", "(Weekday sk_now_1 sunday)"} <= set(atoms_of(dated["statements"])))
        named = E.emit({"id": "n", "instances": [dict(i) for i in example("time", "Ottoline sang at dawn.")["instances"]]}, CATALOG)
        self.assertIn("(Time sk_sing_1 dawn)", atoms_of(named["statements"]))        # a named time is its own constant
        self.assertIn("(: dawn TimeTerm)", named["declarations"])
        self.assertNotIn("(: sk_now_1 TimeTerm)", named["declarations"])             # no anchor conjured for a named time
        neg = E.emit({"id": "n", "instances": example("time", "Teodor did not arrive in 2019.")["instances"]}, CATALOG)
        natoms = atoms_of(neg["statements"])
        self.assertEqual(sum(a.startswith("(Not (And") and "(Time sk_arrive_1 sk_time_1)" in a and "(Year sk_time_1 2019)" in a for a in natoms), 1)
        self.assertFalse(any(a.startswith("(Time") or a.startswith("(Year") for a in natoms))
        audit = E.emit({"id": "e", "instances": example("time", "The audit was on Monday.")["instances"]}, CATALOG)
        aatoms = atoms_of(audit["statements"])
        self.assertIn("(Past sk_audit_1)", aatoms)
        self.assertIn("(Weekday sk_time_1 monday)", aatoms)
        self.assertTrue({"(: sk_audit_1 Entity)", "(: sk_audit_1 Event)"} <= set(audit["declarations"]))
        twice = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                 {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@n1", "tense": "past"},
                 {"t": "activity", "id": "v2", "verb": "sing", "actor": "@n1", "tense": "past"},
                 {"t": "time", "id": "t1", "event": "@v1", "name": "yesterday"},
                 {"t": "time", "id": "t2", "event": "@v2", "name": "yesterday"}]
        tatoms = atoms_of(E.emit({"id": "t", "instances": twice}, CATALOG)["statements"])
        self.assertIn("(Time sk_laugh_1 yesterday)", tatoms)
        self.assertIn("(Time sk_sing_1 yesterday)", tatoms)                        # one constant, not yesterday_2

    def test_mentions_are_rigid_and_coref_links_are_flat(self):
        ex = next(e for e in CATALOG["coref"]["examples"]["held_out"] if e["text"] == "Yusra baked a loaf. She did not eat it.")
        out = E.emit({"id": "c", "instances": ex["instances"]}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertIn("(Coref sk_she_1 sk_yusra_1)", atoms)
        self.assertIn("(Coref sk_it_1 sk_loaf_1)", atoms)
        self.assertIn("(Member sk_loaf_1 loaf)", atoms)                               # the loaf, mentioned by the link, stays flat
        self.assertEqual(sum(a.startswith("(Not (And (Member sk_eat_1 eat) (Agent sk_eat_1 sk_she_1) (Patient sk_eat_1 sk_it_1)") for a in atoms), 1)
        self.assertEqual(sum(a.startswith("(Not") for a in atoms), 1)
        strengths = {d["term"]: s for d, s in zip(out["detail"], out["statements"]) if d["term"].startswith("(Coref")}
        self.assertTrue(all("(STV 0.99 0.9)" in s for s in strengths.values()))        # certain -> 0.99
        two = next(e for e in CATALOG["coref"]["examples"]["held_out"] if e["text"] == "Teodor and Lamine arrived. He laughed.")
        two_out = E.emit({"id": "t", "instances": two["instances"]}, CATALOG)
        self.assertEqual(sum("(STV 0.5 0.9)" in s and "(Coref sk_he_1" in s for s in two_out["statements"]), 2)   # unsure -> 0.5 each

    def test_modal_scopes_over_the_clause(self):
        ex = next(e for _, _, e in all_examples() if e["text"] == "Lamine might lend Ottoline the trowel.")
        out = E.emit({"id": "mod", "instances": ex["instances"]}, CATALOG)
        atoms = atoms_of(out["statements"])
        might = [a for a in atoms if a.startswith("(Might ")]
        self.assertEqual(len(might), 1, atoms)
        self.assertNotIn("(Past", might[0])                            # present tense emits nothing
        self.assertNotIn("(Member sk_trowel_1 trowel)", might[0])      # a definite witness is presupposed: top level
        self.assertIn("(Member sk_trowel_1 trowel)", atoms)

    def test_present_emits_no_tense_and_progressive_emits_ongoing(self):
        ex = next(e for _, _, e in all_examples() if e["text"] == "Ottoline is sending the quilt.")
        atoms = atoms_of(E.emit({"id": "prog", "instances": ex["instances"]}, CATALOG)["statements"])
        self.assertIn("(Ongoing sk_send_1)", atoms)
        self.assertFalse(any(a.startswith("(Past ") or a.startswith("(Future ") for a in atoms))

    def test_a_prospective_aspect_marks_the_event_upcoming(self):
        """about_to / due_to on a predication emit (Prospective e) beside the clause's tense: none
        for a present matrix, Past for a past one; a simple aspect emits no mark."""
        out = E.emit({"id": "p", "instances": [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                                                {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "present", "aspect": "about_to"}]}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertIn("(Prospective sk_leave_1)", atoms)
        self.assertFalse(any(a.startswith("(Past ") or a.startswith("(Future ") for a in atoms))
        out = E.emit({"id": "p", "instances": [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                                                {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "aspect": "due_to"}]}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertIn("(Prospective sk_sing_1)", atoms)
        self.assertIn("(Past sk_sing_1)", atoms)
        out = E.emit({"id": "p", "instances": [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                                                {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past"}]}, CATALOG)
        self.assertFalse(any("Prospective" in a for a in atoms_of(out["statements"])))

    def test_degree_asserts_the_positive_only_where_the_text_does(self):
        """An intensifier keeps the property asserted beside its degree; an approximator or a
        comparison class leaves only the degree; both together record both and no positive; a
        property graded inside a noun phrase has no tense and still renders flat (the default of a
        slot that only ``when`` clauses mention is applied); a degree needs a word or a class."""
        def degree(**slots):
            inst = [{"t": "witness", "id": "x1", "class": "ladder", "definite": True},
                    dict({"t": "degree", "id": "d1", "bearer": "@x1", "scale": "tall"}, **slots)]
            return E.emit({"id": "d", "instances": inst}, CATALOG)
        very = degree(level="very", tense="present")
        self.assertIn("(Member sk_ladder_1 tall)", atoms_of(very["statements"]))
        self.assertIn("(Degree sk_ladder_1 tall very)", atoms_of(very["statements"]))
        self.assertIn("(: very Level)", very["declarations"])
        almost = atoms_of(degree(level="almost", tense="past")["statements"])
        self.assertIn("(Past (Degree sk_ladder_1 tall almost))", almost)
        self.assertFalse(any("(Member sk_ladder_1 tall)" in a for a in almost))
        kind = atoms_of(degree(for_class="stepladder", tense="present")["statements"])
        self.assertIn("(Degree sk_ladder_1 tall (forClass stepladder))", kind)
        self.assertFalse(any("(Member sk_ladder_1 tall)" in a for a in kind))
        both = atoms_of(degree(level="very", for_class="stepladder", tense="present")["statements"])
        self.assertIn("(Degree sk_ladder_1 tall very)", both)
        self.assertIn("(Degree sk_ladder_1 tall (forClass stepladder))", both)
        self.assertFalse(any("(Member sk_ladder_1 tall)" in a for a in both))
        attributive = atoms_of(degree(level="very")["statements"])
        self.assertIn("(Member sk_ladder_1 tall)", attributive)
        self.assertIn("(Degree sk_ladder_1 tall very)", attributive)
        with self.assertRaises(E.EmitError) as cm:
            degree(tense="present")
        self.assertTrue(any("at least one of level, for_class" in p for p in cm.exception.args[0]))

    def test_extent_attaches_to_its_event(self):
        inst = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                {"t": "motion", "id": "m1", "verb": "move", "mover": "@n1", "tense": "past"},
                {"t": "extent", "id": "a1", "event": "@m1", "level": "barely"},
                {"t": "negation", "id": "s1", "over": ["@m1"]}]
        out = E.emit({"id": "e", "instances": inst}, CATALOG)
        atoms = atoms_of(out["statements"])
        self.assertEqual(sum(a.startswith("(Not (And") and "(Extent sk_move_1 barely)" in a for a in atoms), 1)
        self.assertFalse(any(a.startswith("(Extent") for a in atoms))
        self.assertIn("(: barely Level)", out["declarations"])

    def test_imperative_seals_the_command_and_nests_a_negation(self):
        """A directive seals the commanded clause tenseless and actorless; a negative imperative is
        the directive over the negation; a vocative's name stays at the top level while its Agent
        role is sealed; an indefinite object lives only inside the directive."""
        inst = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                {"t": "witness", "id": "x1", "class": "ladder"},
                {"t": "motion", "id": "m1", "verb": "bring", "mover": "@n1", "moved": "@x1", "tense": "present"},
                {"t": "negation", "id": "s1", "over": ["@m1"]},
                {"t": "imperative", "id": "s2", "over": ["@s1"]}]
        atoms = atoms_of(E.emit({"id": "i", "instances": inst}, CATALOG)["statements"])
        self.assertIn('(Name sk_lamine_1 "Lamine")', atoms)
        sealed = [a for a in atoms if a.startswith("(Directive (Not (And")]
        self.assertEqual(len(sealed), 1)
        self.assertIn("(Agent sk_bring_1 sk_lamine_1)", sealed[0])
        self.assertIn("(Member sk_ladder_1 ladder)", sealed[0])
        self.assertFalse(any(a.startswith("(Member sk_ladder_1") or a.startswith("(Not") or "Past" in a for a in atoms))

    def test_complement_verbs_seal_and_mark_their_implication(self):
        """A control verb seals its complement as the Theme and asserts nothing about it; the
        verb's implication is a marker on the matrix event (Entails / Precludes) for the
        background rules, and the marker sits inside a negation over the matrix clause."""
        def control(verb, implication, negated=False):
            inst = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                    {"t": "witness", "id": "x1", "class": "shed", "definite": True},
                    {"t": "change-of-state", "id": "c1", "verb": "open", "agent": "@n1", "undergoer": "@x1", "tense": "present"},
                    {"t": "control", "id": "e1", "verb": verb, "subject": "@n1", "complement": ["@c1"],
                     "implication": implication, "tense": "past"}]
            if negated:
                inst.append({"t": "negation", "id": "s1", "over": ["@e1"]})
            return atoms_of(E.emit({"id": "c", "instances": inst}, CATALOG)["statements"])
        sealed = "(Theme sk_try_1 (And (Member sk_open_1 open) (Agent sk_open_1 sk_lamine_1) (Patient sk_open_1 sk_shed_1)))"
        none = control("try", "none")
        self.assertIn(sealed, none)
        self.assertFalse(any(a.startswith(("(Member sk_open_1", "(Entails", "(Precludes", "(Not")) for a in none))
        positive = control("manage", "positive")
        self.assertIn("(Entails sk_manage_1)", positive)
        self.assertFalse(any(a.startswith(("(Member sk_open_1", "(Not")) for a in positive))     # nothing flat: the rule derives it
        negative = control("fail", "negative")
        self.assertIn("(Precludes sk_fail_1)", negative)
        self.assertFalse(any(a.startswith(("(Member sk_open_1", "(Not")) for a in negative))
        denied = control("manage", "positive", negated=True)
        self.assertFalse(any(a.startswith("(Entails") for a in denied))                         # the marker is inside the Not
        self.assertEqual(sum(a.startswith("(Not (And (Member sk_manage_1 manage)") and "(Entails sk_manage_1)" in a for a in denied), 1)
        self.assertIn("(Member sk_shed_1 shed)", denied)                                          # the definite shed stays presupposed

    def test_a_continued_state_is_sealed_in_its_tense_and_marked_continues(self):
        """An aspectual over a STATE (remain / stay / keep with a property or a place) seals the
        copular or locative clause in its own tense and is marked (Continues e), not (Entails e);
        over an action it keeps (Entails e). The program picks the mark from the complement's
        template; under a negation the mark is inside the Not."""
        def phase(verb, comp, negated=False):
            inst = [{"t": "witness", "id": "x1", "class": "mill", "definite": True}, comp,
                    {"t": "aspectual", "id": "e1", "verb": verb, "complement": [f"@{comp['id']}"], "tense": "past"}]
            if negated:
                inst.append({"t": "negation", "id": "s1", "over": ["@e1"]})
            return atoms_of(E.emit({"id": "a", "instances": inst}, CATALOG)["statements"])
        closed = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "closed", "form": "adjective", "tense": "past"}
        state = phase("remain", closed)
        self.assertIn("(Theme sk_remain_1 (Past (Member sk_mill_1 closed)))", state)
        self.assertIn("(Continues sk_remain_1)", state)
        self.assertFalse(any(a.startswith(("(Entails", "(Past (Member sk_mill_1", "(Member sk_mill_1 closed")) for a in state))
        action = phase("keep", {"t": "change-of-state", "id": "c1", "verb": "turn", "undergoer": "@x1", "tense": "present"})
        self.assertIn("(Entails sk_keep_1)", action)
        self.assertFalse(any(a.startswith("(Continues") for a in action))
        denied = phase("remain", closed, negated=True)
        self.assertFalse(any(a.startswith(("(Continues", "(Entails")) for a in denied))
        self.assertEqual(sum(a.startswith("(Not (And (Member sk_remain_1 remain)") and "(Continues sk_remain_1)" in a for a in denied), 1)

    def test_links_relate_event_symbols_and_a_purpose_seals_its_aim(self):
        """A link is one top-level atom over the two clauses' event symbols, whatever scope a clause
        sits in; a purpose seals the aim as one term, its indefinite inside, nothing asserted."""
        inst = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                {"t": "witness", "id": "x1", "class": "ferret", "definite": True},
                {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past"},
                {"t": "activity", "id": "v2", "verb": "sleep", "actor": "@x1", "tense": "past"},
                {"t": "negation", "id": "s1", "over": ["@v2"]},
                {"t": "link", "id": "k1", "head": "Because", "main": "@v2", "sub": "@v1"}]
        atoms = atoms_of(E.emit({"id": "l", "instances": inst}, CATALOG)["statements"])
        self.assertIn("(Because sk_sleep_1 sk_sing_1)", atoms)
        self.assertEqual(sum(a.startswith("(Not (And (Member sk_sleep_1 sleep)") for a in atoms), 1)
        self.assertIn("(Past sk_sing_1)", atoms)
        aim = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
               {"t": "witness", "id": "x1", "class": "spindle"},
               {"t": "activity", "id": "v1", "verb": "work", "actor": "@n1", "tense": "past"},
               {"t": "acquisition", "id": "e1", "verb": "buy", "acquirer": "@n1", "object": "@x1", "tense": "present"},
               {"t": "purpose", "id": "k1", "head": "To", "action": "@v1", "aim": ["@e1"]}]
        out = E.emit({"id": "p", "instances": aim}, CATALOG)
        patoms = atoms_of(out["statements"])
        sealed = [a for a in patoms if a.startswith("(To sk_work_1 (And")]
        self.assertEqual(len(sealed), 1)
        self.assertIn("(Member sk_spindle_1 spindle)", sealed[0])
        self.assertFalse(any(a.startswith(("(Member sk_buy_1", "(Member sk_spindle_1", "(Theme sk_buy_1")) for a in patoms))
        self.assertIn("(Past sk_work_1)", patoms)
        with self.assertRaises(E.EmitError):                                          # a link needs two event endpoints
            E.emit({"id": "b", "instances": [{"t": "link", "id": "k1", "head": "Because", "main": "sleep", "sub": "@v9"}]}, CATALOG)

    def test_an_attachment_is_never_listed_in_a_scope(self):
        """A manner, a location or a purpose follows its head into a negation or a modal; listing
        it in the scope's ``over`` is refused (it would render twice)."""
        inst = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                {"t": "activity", "id": "v1", "verb": "work", "actor": "@n1", "tense": "present"},
                {"t": "manner", "id": "a1", "event": "@v1", "manner": "hard"},
                {"t": "modal", "id": "s1", "over": ["@v1", "@a1"], "head": "Might", "surface": "might"}]
        with self.assertRaises(E.EmitError) as cm:
            E.emit({"id": "a", "instances": inst}, CATALOG)
        self.assertTrue(any("an attachment" in p for p in cm.exception.args[0]))
        inst[-1]["over"] = ["@v1"]
        atoms = atoms_of(E.emit({"id": "a", "instances": inst}, CATALOG)["statements"])
        self.assertEqual(sum(a.count("(Manner sk_work_1 hard)") for a in atoms), 1)

    def test_a_referents_attachment_follows_it_into_a_scope(self):
        """A postmodifier on an indefinite does not anchor the indefinite at the top level: the
        noun phrase is bound inside the negation that mentions it, its phrase rendered with it;
        an oblique's indefinite object is bound inside the scope of the oblique's event."""
        book = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                {"t": "witness", "id": "x1", "class": "book"},
                {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "About", "object": "ferret"},
                {"t": "activity", "id": "v1", "verb": "read", "actor": "@n1", "patient": "@x1", "tense": "past"},
                {"t": "negation", "id": "s1", "over": ["@v1"]}]
        atoms = atoms_of(E.emit({"id": "b", "instances": book}, CATALOG)["statements"])
        self.assertFalse(any(a.startswith(("(Member sk_book_1", "(About sk_book_1")) for a in atoms))
        self.assertEqual(sum(a.startswith("(Not (And") and "(About sk_book_1 ferret)" in a and "(Member sk_book_1 book)" in a for a in atoms), 1)
        audit = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                 {"t": "witness", "id": "x1", "class": "audit"},
                 {"t": "activity", "id": "v1", "verb": "talk", "actor": "@n1", "tense": "past"},
                 {"t": "oblique", "id": "a1", "event": "@v1", "head": "About", "object": "@x1"},
                 {"t": "negation", "id": "s1", "over": ["@v1"]}]
        atoms = atoms_of(E.emit({"id": "o", "instances": audit}, CATALOG)["statements"])
        self.assertEqual(sum(a.startswith("(Not (And") and "(About sk_talk_1 sk_audit_1)" in a and "(Member sk_audit_1 audit)" in a for a in atoms), 1)
        self.assertFalse(any(a.startswith("(Member sk_audit_1") for a in atoms))

    def test_a_mention_from_inside_a_referents_own_attachment_places_nothing(self):
        """A clause sealed under a noun's phrase that names the noun itself (a quilt to mend) does not anchor an
        indefinite at the top level: the noun is bound in the scope its other mentions share — a negation, a modal,
        a report, a rule — with its phrase; outside every scope nothing changes."""
        def reading(*rest):
            return [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                    {"t": "witness", "id": "x1", "class": "quilt"},
                    {"t": "activity", "id": "v2", "verb": "mend", "patient": "@x1", "tense": "present"},
                    {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "To", "complement": ["@v2"]},
                    *rest]
        find = {"t": "acquisition", "id": "v1", "verb": "find", "acquirer": "@n1", "object": "@x1", "tense": "past"}
        phrase = "(To sk_quilt_1 (And (Member sk_mend_1 mend) (Patient sk_mend_1 sk_quilt_1)))"
        atoms = atoms_of(E.emit({"id": "plain", "instances": reading(find)}, CATALOG)["statements"])
        self.assertIn("(Member sk_quilt_1 quilt)", atoms)
        self.assertIn(phrase, atoms)
        for scope in ({"t": "negation", "id": "s1", "over": ["@v1"]}, {"t": "modal", "id": "s1", "over": ["@v1"], "head": "Might", "surface": "might"}):
            atoms = atoms_of(E.emit({"id": scope["t"], "instances": reading(find, scope)}, CATALOG)["statements"])
            self.assertFalse(any(a.startswith(("(Member sk_quilt_1", "(To sk_quilt_1")) for a in atoms), atoms)
            self.assertEqual(sum("(Member sk_quilt_1 quilt)" in a and phrase in a and "(Theme sk_find_1 sk_quilt_1)" in a for a in atoms), 1, atoms)

    def test_a_class_narrowed_by_a_sealed_clause_is_described_by_the_members_role(self):
        """The best person to ask: the comparison class is the persons to ask — the clause sealed under To described
        by its verb and the member's role, its definition binding the member and the event — never the persons to
        ask the subject."""
        best = [{"t": "named-entity", "id": "n1", "name": "Lamine"},
                {"t": "communication", "id": "c1", "verb": "ask", "addressee": "@n1", "tense": "present"},
                {"t": "postmodifier", "id": "a1", "noun": "@n1", "head": "To", "complement": ["@c1"]},
                {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "good", "class": "person", "kind": "most",
                 "predicative": True, "tense": "present", "within": ["@a1"]}]
        atoms = atoms_of(E.emit({"id": "best", "instances": best}, CATALOG)["statements"])
        kind = "(Narrow person (To (Event ask Recipient)))"
        self.assertIn(f"(Most good sk_lamine_1 {kind})", atoms)
        self.assertIn(f"(Implication (And (Member $y person) (To $y (And (Member $e ask) (Recipient $e $y)))) (Member $y {kind}))", atoms)
        self.assertIn("(To sk_lamine_1 (And (Member sk_ask_1 ask) (Recipient sk_ask_1 sk_lamine_1)))", atoms)   # what is said of Lamine stays
        self.assertEqual([a for a in atoms if "Narrow" in a and "sk_ask_1" in a], [])

    def test_the_clause_sealed_under_a_ranges_phrase_has_its_event_as_a_premise_variable(self):
        """Every barrow to mend is heavy: the mending is described of each barrow, so the premise binds it — one
        constant event would fit no other text's barrow; a clause sealed in the CONSEQUENT stays a function of the
        range (no one has a quilt to mend)."""
        every = [{"t": "range", "id": "q1", "class": "barrow", "quantifier": "every", "predicate": "heavy"},
                 {"t": "activity", "id": "v1", "verb": "mend", "patient": "@q1", "tense": "present"},
                 {"t": "postmodifier", "id": "a1", "noun": "@q1", "head": "To", "complement": ["@v1"]},
                 {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "heavy", "form": "adjective", "tense": "present"},
                 {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@c1"]}]
        atoms = atoms_of(E.emit({"id": "every", "instances": every}, CATALOG)["statements"])
        self.assertEqual(atoms, ["(Implication (And (Member $x barrow) (To $x (And (Member $e mend) (Patient $e $x)))) (Member $x heavy))"])
        noone = [{"t": "range", "id": "q1", "class": "person", "quantifier": "no"},
                 {"t": "witness", "id": "x1", "class": "quilt"},
                 {"t": "activity", "id": "v2", "verb": "mend", "patient": "@x1", "tense": "present"},
                 {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "To", "complement": ["@v2"]},
                 {"t": "possession", "id": "p1", "verb": "have", "holder": "@q1", "possessed": "@x1", "tense": "present"},
                 {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@p1"]}]
        atoms = atoms_of(E.emit({"id": "noone", "instances": noone}, CATALOG)["statements"])
        self.assertEqual(len(atoms), 1)
        self.assertIn("(To (sk_quilt $x) (And (Member (sk_mend $x) mend) (Patient (sk_mend $x) (sk_quilt $x))))", atoms[0])

    def test_a_flat_predication_named_as_a_comparisons_side_is_its_state(self):
        """Had been in Aldmoor longer than Teodor: the two place predications are compared as two events are —
        each gains the state of its holding, with its tense, and the comparison is over the two states. The
        comparative's sides say so (as_state); a slot for a thing goes on refusing a clause with no symbol."""
        longer = [{"t": "named-entity", "id": "n1", "name": "Ottoline"}, {"t": "named-entity", "id": "n2", "name": "Teodor"},
                  {"t": "named-entity", "id": "n3", "name": "Aldmoor"},
                  {"t": "locative", "id": "l1", "thing": "@n1", "place": "@n3", "head": "LocatedIn", "preposition": "in", "tense": "past"},
                  {"t": "locative", "id": "l2", "thing": "@n2", "place": "@n3", "head": "LocatedIn", "preposition": "in", "tense": "past"},
                  {"t": "comparative", "id": "c1", "subject": "@l1", "standard": "@l2", "scale": "long", "relation": "more"}]
        atoms = atoms_of(E.emit({"id": "longer", "instances": longer}, CATALOG)["statements"])
        for a in ("(Holds sk_located_1 (LocatedIn sk_ottoline_1 sk_aldmoor_1))", "(Past sk_located_1)",
                  "(Holds sk_located_2 (LocatedIn sk_teodor_1 sk_aldmoor_1))", "(Past sk_located_2)",
                  "(More long sk_located_1 sk_located_2)"):
            self.assertIn(a, atoms)
        owner = [*longer[:5], {"t": "possession", "id": "p1", "verb": "own", "holder": "@n1", "possessed": "@l1", "tense": "present"}]
        with self.assertRaises(E.EmitError) as caught:
            E.emit({"id": "thing", "instances": owner}, CATALOG)
        self.assertIn("mints no symbol of its own", str(caught.exception))

    def test_a_standard_in_another_tense_is_the_thing_as_it_was_then(self):
        """Taller than Yusra was: the standard is written as a stage when its own clause has another tense than the
        comparison's, inside the comparison's tense; the same tense writes no stage; an event as the standard
        carries its own tense and is refused."""
        people = [{"t": "named-entity", "id": "n1", "name": "Ottoline"}, {"t": "named-entity", "id": "n2", "name": "Yusra"}]
        comparison = {"t": "comparative", "id": "c1", "subject": "@n1", "standard": "@n2", "scale": "tall", "relation": "more"}

        def atoms(**slots):
            return atoms_of(E.emit({"id": "c", "instances": people + [{**comparison, **slots}]}, CATALOG)["statements"])
        self.assertIn("(More tall sk_ottoline_1 (Stage sk_yusra_1 past))", atoms(tense="present", standard_tense="past"))
        self.assertIn("(Past (More tall sk_ottoline_1 (Stage sk_yusra_1 present)))", atoms(tense="past", standard_tense="present"))
        self.assertIn("(More tall (Stage sk_yusra_1 past) sk_ottoline_1)", atoms(relation="less", tense="present", standard_tense="past"))
        self.assertIn("(More tall sk_ottoline_1 sk_yusra_1)", atoms(tense="present", standard_tense="present"))
        swims = people + [{"t": "activity", "id": "v1", "verb": "swim", "actor": "@n1", "tense": "past"},
                          {"t": "activity", "id": "v2", "verb": "swim", "actor": "@n2", "tense": "past"},
                          {"t": "comparative", "id": "c1", "subject": "@v1", "standard": "@v2", "scale": "far", "relation": "more",
                           "standard_tense": "past"}]
        with self.assertRaises(E.EmitError) as caught:
            E.emit({"id": "e", "instances": swims}, CATALOG)
        self.assertIn("carries its own tense", str(caught.exception))

    def test_kind_level_claims(self):
        """A kind-level property is one opaque ClassProperty atom, a restricted one a ConditionalProperty
        atom with the restriction (a referent or a lemma), wrapped by tense; a member-level property
        under a condition is a rule whose premises are the kind and the condition predication over
        the range, with a quantifier word setting the strength beside its companion; a generic
        takes the same condition."""
        out = E.emit({"id": "t", "instances": [
            {"t": "class-property", "id": "k1", "subject": "heron", "property": "widespread", "tense": "present"}]}, CATALOG)
        self.assertEqual(out["statements"], ["(: k1_classproperty (ClassProperty heron widespread) (STV 1.0 0.9))"])
        out = E.emit({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Norfolk"},
            {"t": "class-property", "id": "k1", "subject": "crane", "property": "common", "restriction": "@n1", "tense": "past"}]}, CATALOG)
        self.assertEqual(atoms_of(out["statements"]), ['(Name sk_norfolk_1 "Norfolk")', "(Past (ConditionalProperty crane common sk_norfolk_1))"])
        out = E.emit({"id": "t", "instances": [
            {"t": "class-property", "id": "k1", "subject": "crane", "property": "rare", "restriction": "winter", "tense": "present"}]}, CATALOG)
        self.assertEqual(atoms_of(out["statements"]), ["(ConditionalProperty crane rare winter)"])
        self.assertIn("(: winter Class)", out["declarations"])
        rule = [{"t": "range", "id": "q1", "class": "alloy", "quantifier": "all", "predicate": "brittle"},
                {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "brittle", "form": "adjective", "tense": "present"},
                {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "cold", "form": "adjective", "tense": "present"},
                {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@c2"], "over": ["@c1"]}]
        out = E.emit({"id": "t", "instances": rule}, CATALOG)
        self.assertEqual(out["statements"][0],
            "(: r1_implication (Implication (And (Member $x alloy) (Member $x cold)) (Member $x brittle)) (STV 1.0 0.9))")
        self.assertEqual(len(out["statements"]), 2)                                    # + the rule over the condition's state
        self.assertIn("(Holds $s (Member $x cold))", out["statements"][1])
        denied = rule[:3] + [{"t": "negation", "id": "s1", "over": ["@c1"]},
                             {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@c2"], "over": ["@s1"]}]
        out = E.emit({"id": "t", "instances": denied}, CATALOG)
        self.assertIn("(Implication (And (Member $x alloy) (Member $x cold)) (Not (Member $x brittle)))", atoms_of(out["statements"]))
        two = rule[:3] + [{"t": "copular", "id": "c3", "subject": "@q1", "predicate": "dry", "form": "adjective", "tense": "present"},
                          {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@c2", "@c3"], "over": ["@c1"]}]
        out = E.emit({"id": "t", "instances": two}, CATALOG)                      # a shape's conjunction absorbs the bundles
        self.assertIn("(Implication (And (Member $x alloy) (Member $x cold) (Member $x dry)) (Member $x brittle))", atoms_of(out["statements"]))
        out = E.emit({"id": "t", "instances": [
            {"t": "range", "id": "q1", "class": "ferret"},
            {"t": "activity", "id": "v1", "verb": "bite", "actor": "@q1", "tense": "present"},
            {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "cornered", "form": "adjective", "tense": "present"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@c1"], "over": ["@v1"]}]}, CATALOG)
        self.assertEqual(atoms_of(out["statements"])[0],
                         "(Implication (And (Member $x ferret) (Member $x cornered)) (And (Member (sk_bite $x) bite) (Agent (sk_bite $x) $x)))")
        self.assertEqual(len(out["statements"]), 2)                                    # + the rule over the condition's state

    def test_focus_is_a_top_level_atom_and_negation_targets_the_focus_or_the_prejacent(self):
        """A focus particle is one top-level atom over the clause's event; "not only" negates the
        focus instance and leaves the prejacent asserted (a predication is never pulled into a scope
        by the atom that names it); "only … not" negates the clause with the atom outside; a
        verb-phrase focus names the verb lemma."""
        base = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@n1", "tense": "past"}]
        only = base + [{"t": "focus", "id": "f1", "head": "Only", "filler": "@n1", "event": "@v1", "surface": "only"}]
        atoms = atoms_of(E.emit({"id": "t", "instances": only}, CATALOG)["statements"])
        self.assertIn("(Only sk_yusra_1 sk_laugh_1)", atoms)
        self.assertIn("(Agent sk_laugh_1 sk_yusra_1)", atoms)
        notonly = only + [{"t": "negation", "id": "s1", "over": ["@f1"]}]
        atoms = atoms_of(E.emit({"id": "t", "instances": notonly}, CATALOG)["statements"])
        self.assertIn("(Not (Only sk_yusra_1 sk_laugh_1))", atoms)
        self.assertIn("(Past sk_laugh_1)", atoms)                                        # the prejacent stays asserted
        self.assertFalse(any(a.startswith("(Not (And") for a in atoms))
        onlynot = only + [{"t": "negation", "id": "s1", "over": ["@v1"]}]
        atoms = atoms_of(E.emit({"id": "t", "instances": onlynot}, CATALOG)["statements"])
        self.assertIn("(Only sk_yusra_1 sk_laugh_1)", atoms)                             # outside the denial
        self.assertTrue(any(a.startswith("(Not (And (Member sk_laugh_1 laugh)") for a in atoms))
        vp = base + [{"t": "focus", "id": "f1", "head": "Even", "filler": "laugh", "event": "@v1", "surface": "even"}]
        out = E.emit({"id": "t", "instances": vp}, CATALOG)
        self.assertIn("(Even laugh sk_laugh_1)", atoms_of(out["statements"]))
        self.assertIn("(: laugh Class)", out["declarations"])

    def test_only_before_a_count_is_a_head_of_its_own(self):
        """"Only four herons flew" excludes a fifth heron, not other things: OnlyCount on the counted phrase's
        referent, never Only; "not only four" denies the atom and leaves the flying asserted; for one, the filler is
        the witness."""
        base = [{"t": "group", "id": "g1", "class": "heron", "count": 4},
                {"t": "motion", "id": "m1", "verb": "fly", "mover": "@g1", "tense": "past"}]
        count = base + [{"t": "focus", "id": "f1", "head": "OnlyCount", "filler": "@g1", "event": "@m1", "surface": "only"}]
        atoms = atoms_of(E.emit({"id": "t", "instances": count}, CATALOG)["statements"])
        self.assertIn("(OnlyCount sk_group_1 sk_fly_1)", atoms)
        self.assertIn("(Cardinality sk_group_1 4)", atoms)
        self.assertNotIn("(Only sk_group_1 sk_fly_1)", atoms)
        denied = count + [{"t": "negation", "id": "s1", "over": ["@f1"]}]
        atoms = atoms_of(E.emit({"id": "t", "instances": denied}, CATALOG)["statements"])
        self.assertIn("(Not (OnlyCount sk_group_1 sk_fly_1))", atoms)
        self.assertIn("(Past sk_fly_1)", atoms)                                          # the flying stays asserted
        one = [{"t": "witness", "id": "x1", "class": "weaver"},
               {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@x1", "tense": "past"},
               {"t": "focus", "id": "f1", "head": "OnlyCount", "filler": "@x1", "event": "@v1", "surface": "only"}]
        atoms = atoms_of(E.emit({"id": "t", "instances": one}, CATALOG)["statements"])
        self.assertIn("(OnlyCount sk_weaver_1 sk_laugh_1)", atoms)

    def test_a_norm_under_a_frequency_rule_seals_the_act_with_its_time(self):
        """A frequency whose ``over`` names a norm renders the rule's consequent as the norm over
        the act, with the within shape (the episode's time) inside the sealed act; the truth
        value is the norm's force and confidence; a plain frequency and a negation over a
        frequency are unchanged."""
        out = E.emit({"id": "n", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Lamine"}, {"t": "witness", "id": "x1", "class": "shed", "definite": True},
            {"t": "activity", "id": "v1", "verb": "lock", "actor": "@n1", "patient": "@x1", "tense": "present"},
            {"t": "norm", "id": "s1", "over": ["@v1"], "kind": "obligation", "weak": True, "word": "should"},
            {"t": "range", "id": "q1", "class": "night", "quantifier": "every"},
            {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@s1"], "every": 1, "word": "every night"}]}, CATALOG)
        rule = next(st for st in out["statements"] if "(Implication " in st)
        self.assertIn("(Implication (Member $x night) (Obligated (And (Member (sk_lock $x) lock) (Agent (sk_lock $x) sk_lamine_1) (Patient (sk_lock $x) sk_shed_1) (Time (sk_lock $x) $x))))", rule)
        self.assertTrue(rule.endswith("(STV 0.7 0.99))"), rule)                      # a weak norm's force, a norm's confidence
        self.assertNotIn("(Time", rule.split("(Obligated")[0])                        # the time sits inside the sealed act
        plain = E.emit({"id": "p", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Yusra"}, {"t": "activity", "id": "v1", "verb": "swim", "actor": "@n1", "tense": "present"},
            {"t": "range", "id": "q1", "class": "morning", "quantifier": "every"},
            {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@v1"], "every": 1, "word": "every morning"}]}, CATALOG)
        self.assertTrue(any(st.endswith("(Time (sk_swim $x) $x))) (STV 1.0 0.9))") for st in plain["statements"]), plain["statements"])

    def test_an_anchored_copular_clause_mints_the_state_of_the_fact_holding(self):
        """A copular or locative predication is a flat atom; when a time, a place, a duration, a
        relation, a link or a focus names it, the emitter mints the state of that fact holding
        (Holds state P) with the clause's tense on the state, and the attachment hangs on the
        state; a plain clause mints nothing; under negation the state and its attachment stay
        inside the bundle."""
        plain = E.emit({"id": "p", "instances": [{"t": "witness", "id": "x1", "class": "ladder", "definite": True},
                                                 {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "crooked", "form": "adjective", "tense": "past"}]}, CATALOG)
        self.assertFalse(any("Holds" in st or "sk_crooked" in st for st in plain["statements"]), plain["statements"])
        anchored = E.emit({"id": "a", "instances": [{"t": "witness", "id": "x1", "class": "ladder", "definite": True},
                                                    {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "crooked", "form": "adjective", "tense": "past"},
                                                    {"t": "time", "id": "t1", "weekday": "monday"},
                                                    {"t": "time-relation", "id": "r1", "event": "@c1", "reference": "@t1", "head": "End", "word": "until"}]}, CATALOG)
        terms = [T.split_statement(st)[1] for st in anchored["statements"]]
        self.assertIn(["Past", ["Member", "sk_ladder_1", "crooked"]], terms)                    # the flat atom stays the assertion
        self.assertIn(["Holds", "sk_crooked_1", ["Member", "sk_ladder_1", "crooked"]], terms)   # the state of the fact holding
        self.assertIn(["Past", "sk_crooked_1"], terms)                                           # its tense, as an event's
        self.assertIn(["End", "sk_crooked_1", "sk_time_1"], terms)                               # the relation on the state
        self.assertIn("(: sk_crooked_1 Event)", anchored["declarations"])
        denied = E.emit({"id": "d", "instances": [{"t": "witness", "id": "x1", "class": "ladder", "definite": True},
                                                  {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "crooked", "form": "adjective", "tense": "past"},
                                                  {"t": "time", "id": "t1", "event": "@c1", "deictic": "yesterday", "anchor": "@now"},
                                                  {"t": "negation", "id": "s1", "over": ["@c1"]}]}, CATALOG)
        nots = [st for st in denied["statements"] if "(Not " in st]
        self.assertEqual(len(nots), 1, denied["statements"])
        self.assertIn("(Holds sk_crooked_1 (Member sk_ladder_1 crooked))", nots[0])              # the state inside the denial
        self.assertIn("(Time sk_crooked_1 sk_time_1)", nots[0])

    def test_anchored_graded_compared_classed_part_and_measured_clauses_mint_their_states(self):
        """The degree, comparative, class-statement, part-whole and measure predications mint the
        state of the fact holding on demand like the copular: nothing for a plain clause; when
        anchored, one state per predication with a Holds atom for each atom the text asserts
        (the degree's property and its degree; the degree alone under an approximator), the
        clause's tense on the state and the attachment on it."""
        def emitted(instances):
            r = E.emit({"id": "a", "instances": instances}, CATALOG)
            return [T.split_statement(st)[1] for st in r["statements"]], r
        barn = {"t": "witness", "id": "x1", "class": "barn", "definite": True}
        very_cold = {"t": "degree", "id": "d1", "bearer": "@x1", "scale": "cold", "level": "very", "tense": "past"}
        terms, r = emitted([barn, very_cold])
        self.assertFalse(any("Holds" in st or "sk_cold" in st for st in r["statements"]), r["statements"])   # a plain clause: no state
        terms, r = emitted([barn, very_cold, {"t": "time", "id": "t1", "event": "@d1", "deictic": "yesterday", "anchor": "@now"}])
        self.assertIn(["Past", ["Member", "sk_barn_1", "cold"]], terms)                              # the flat atoms stay
        self.assertIn(["Past", ["Degree", "sk_barn_1", "cold", "very"]], terms)
        self.assertIn(["Holds", "sk_cold_1", ["Member", "sk_barn_1", "cold"]], terms)                # one state, a Holds per asserted atom
        self.assertIn(["Holds", "sk_cold_1", ["Degree", "sk_barn_1", "cold", "very"]], terms)
        self.assertEqual(sum(1 for t in terms if t[0] == "Holds"), 2)
        self.assertIn(["Past", "sk_cold_1"], terms)                                                   # its tense, as an event's
        self.assertIn(["Time", "sk_cold_1", "sk_time_1"], terms)                                      # the time on the state
        self.assertIn("(: sk_cold_1 Event)", r["declarations"])
        terms, r = emitted([{"t": "witness", "id": "x1", "class": "thermos", "definite": True},
                            {"t": "degree", "id": "d1", "bearer": "@x1", "scale": "full", "level": "almost", "tense": "past"},
                            {"t": "time", "id": "t1", "hour": 12},
                            {"t": "time-relation", "id": "r1", "event": "@d1", "reference": "@t1", "head": "End", "word": "until"}])
        self.assertEqual([t for t in terms if t[0] == "Holds"],
                         [["Holds", "sk_full_1", ["Degree", "sk_thermos_1", "full", "almost"]]])    # an approximator: the degree alone
        self.assertIn(["End", "sk_full_1", "sk_time_1"], terms)
        terms, r = emitted([{"t": "named-entity", "id": "n1", "name": "Yusra"}, {"t": "named-entity", "id": "n2", "name": "Lamine"},
                            {"t": "comparative", "id": "c1", "subject": "@n1", "standard": "@n2", "scale": "tall", "relation": "less", "tense": "past"},
                            {"t": "time", "id": "t1", "year": 2019},
                            {"t": "time-relation", "id": "r1", "event": "@c1", "reference": "@t1", "head": "End", "word": "until"}])
        self.assertIn(["Holds", "sk_tall_1", ["More", "tall", "sk_lamine_1", "sk_yusra_1"]], terms)  # less: the pair swapped as in the flat atom
        self.assertIn(["Past", "sk_tall_1"], terms)
        self.assertIn(["End", "sk_tall_1", "sk_time_1"], terms)
        terms, r = emitted([{"t": "class-statement", "id": "k1", "subject": "heron", "predicate": "patient", "form": "adjective", "definitional": False, "tense": "present"},
                            {"t": "focus", "id": "f1", "head": "Only", "filler": "heron", "event": "@k1", "surface": "only"}])
        self.assertIn(["Holds", "sk_patient_1", ["Inheritance", "heron", "patient"]], terms)        # a class statement's state
        self.assertIn(["Only", "heron", "sk_patient_1"], terms)                                      # the particle on it, the class the filler
        self.assertNotIn(["Past", "sk_patient_1"], terms)
        terms, r = emitted([{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "witness", "id": "x1", "class": "guild", "definite": True},
                            {"t": "part-whole", "id": "w1", "part": "@n1", "whole": "@x1", "word": "member of", "tense": "past"},
                            {"t": "measure", "id": "m1", "event": "@w1", "head": "Measure", "dimension": "duration", "magnitude": 10, "unit": "year"}])
        self.assertIn(["Holds", "sk_part_1", ["PartOf", "sk_teodor_1", "sk_guild_1"]], terms)        # a part relation's state
        self.assertTrue(any("(Measure sk_part_1 duration 10 year)" in st for st in r["statements"]), r["statements"])
        terms, r = emitted([{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "witness", "id": "x1", "class": "sack", "definite": True},
                            {"t": "activity", "id": "v1", "verb": "rest", "actor": "@n1", "tense": "past"},
                            {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "weight", "magnitude": 40, "unit": "kilogram", "tense": "past"},
                            {"t": "link", "id": "k1", "head": "Because", "main": "@v1", "sub": "@m1"}])
        self.assertTrue(any("(Holds sk_weight_1 (Measure sk_sack_1 weight 40 kilogram))" in st for st in r["statements"]), r["statements"])
        self.assertIn(["Because", "sk_rest_1", "sk_weight_1"], terms)                                # the measure's state as the cause

    def test_an_eventive_witness_as_a_scopes_content_seals_its_place_and_time(self):
        """An event noun predicated of a place and a time by be under a reporting verb has no predication:
        the attitude's content names the eventive witness. A definite one is presupposed — its class atom
        stays at the top level and only the attachments that take it as an event (its place, its time) are
        sealed; an indefinite one is sealed whole; an attachment that takes it as an entity (a postmodifier)
        stays with it outside the seal."""
        ex = example("attitude", "The audit was in the hall on Sunday, Yusra said.")
        out = E.emit({"id": "t", "instances": [dict(i) for i in ex["instances"]]}, CATALOG)
        top = [s for s in out["statements"] if "(Theme " not in s]
        theme = next(s for s in out["statements"] if "(Theme " in s)
        self.assertTrue(any("(Member sk_audit_1 audit)" in s for s in top), top)         # presupposed, outside the seal
        self.assertNotIn("(Member sk_audit_1 audit)", theme)
        for atom in ("(Location sk_audit_1 sk_hall_1)", "(Time sk_audit_1 sk_time_1)", "(Past sk_audit_1)"):
            self.assertIn(atom, theme)
            self.assertFalse(any(atom in s for s in top), atom)                           # sealed, not asserted
        ex = example("attitude", "A fire was at the mill on Monday, Teodor said.")
        out = E.emit({"id": "t", "instances": [dict(i) for i in ex["instances"]]}, CATALOG)
        theme = next(s for s in out["statements"] if "(Theme " in s)
        self.assertIn("(Member sk_fire_1 fire)", theme)                                    # indefinite: its existence is said
        self.assertFalse(any("(Member sk_fire_1 fire)" in s for s in out["statements"] if "(Theme " not in s))
        insts = [dict(i) for i in example("attitude", "The audit was in the hall on Sunday, Yusra said.")["instances"]]
        insts.insert(2, {"t": "witness", "id": "x3", "class": "forge", "definite": True})
        insts.append({"t": "postmodifier", "id": "p1", "noun": "@x1", "head": "Of", "object": "@x3"})
        out = E.emit({"id": "t", "instances": insts}, CATALOG)
        self.assertTrue(any(s.startswith("(: p1_of (Of sk_audit_1 sk_forge_1)") for s in out["statements"]), out["statements"])
        self.assertNotIn("(Of sk_audit_1", next(s for s in out["statements"] if "(Theme " in s))

    def test_an_event_noun_as_a_clause_with_nothing_said_of_it_is_refused(self):
        """A presupposed event noun that a scope lists as its content states what attaches to it as its event.
        With no time, place or phrase on it there is no clause: the check refuses the entry and names the piece
        (the emitter used to write an empty conjunction — ``(Not (And))`` under a denial). A phrase that takes
        the noun as a thing (of the forge) states no clause either; an indefinite event noun is an existential
        claim, sealed whole, and needs nothing more. The improvise mode asks for the statement as it comes."""
        audit = {"t": "witness", "id": "x1", "class": "audit", "definite": True, "eventive": True}
        audits = {"t": "group", "id": "g1", "class": "audit", "definite": True, "count": 3, "eventive": True}
        holders = [
            ([audit], {"t": "negation", "id": "s1", "over": ["@x1"]}, "over", "@x1"),
            ([audit], {"t": "modal", "id": "s1", "over": ["@x1"], "head": "Might", "surface": "might"}, "over", "@x1"),
            ([audit, {"t": "named-entity", "id": "n1", "name": "Ilse"}],
             {"t": "attitude", "id": "s1", "verb": "say", "holder": "@n1", "content": ["@x1"], "factive": False, "tense": "past"},
             "content", "@x1"),
            ([audits], {"t": "distribution", "id": "s1", "group": "@g1", "over": ["@g1"]}, "over", "@g1"),
        ]
        for referents, holder, slot, entry in holders:
            with self.assertRaises(E.EmitError, msg=holder["t"]) as cm:
                E.emit({"id": "t", "instances": referents + [holder]}, CATALOG)
            self.assertIn("nothing states that clause", cm.exception.args[0][0], holder["t"])
            piece = cm.exception.pieces[0]
            self.assertEqual((piece["id"], piece["slot"], piece["entry"]), ("s1", slot, entry), holder["t"])
            as_it_comes = E.emit({"id": "t", "instances": referents + [holder]}, CATALOG, well_formed_only=False)
            self.assertTrue([s for s in as_it_comes["statements"] if s.startswith("(: s1_") and "(And)" in s], as_it_comes["statements"])
            monday = {"t": "time", "id": "t1", "event": entry, "weekday": "monday", "tense": "past"}
            out = E.emit({"id": "t", "instances": referents + [monday, holder]}, CATALOG)        # with its time: a clause
            self.assertFalse([s for s in out["statements"] if "(And)" in s], out["statements"])
            self.assertTrue(any("monday" in s for s in out["statements"]), out["statements"])
        forge = {"t": "witness", "id": "x3", "class": "forge", "definite": True}
        of = {"t": "postmodifier", "id": "p1", "noun": "@x1", "head": "Of", "object": "@x3"}
        with self.assertRaises(E.EmitError) as cm:                                               # a phrase on the THING: no clause
            E.emit({"id": "t", "instances": [audit, forge, of, {"t": "negation", "id": "s1", "over": ["@x1"]}]}, CATALOG)
        self.assertIn("nothing states that clause", cm.exception.args[0][0])
        fire = {"t": "witness", "id": "x1", "class": "fire", "eventive": True}                  # indefinite: its existence is denied
        out = E.emit({"id": "t", "instances": [fire, {"t": "negation", "id": "s1", "over": ["@x1"]}]}, CATALOG)
        self.assertTrue(any(s.startswith("(: s1_not (Not (Member sk_fire_1 fire))") for s in out["statements"]), out["statements"])
        # the catalog's own case with a place and a time keeps saying both; with the place alone it is still a clause
        insts = [dict(i) for i in example("attitude", "The audit was in the hall on Sunday, Yusra said.")["instances"]]
        out = E.emit({"id": "t", "instances": [i for i in insts if i["t"] != "time"]}, CATALOG)
        theme = next(s for s in out["statements"] if "(Theme " in s)
        self.assertIn("(Location sk_audit_1 sk_hall_1)", theme)
        with self.assertRaises(E.EmitError) as cm:
            E.emit({"id": "t", "instances": [i for i in insts if i["t"] not in ("time", "location")]}, CATALOG)
        self.assertIn("nothing states that clause", cm.exception.args[0][0])

    def test_a_scope_under_a_distribution_nests_its_skolem_functions(self):
        """A rule or a reported clause under a distribution: an event skolemized by both scopes is a function of
        both variables, in order (the member, then the inner binder); a range bound by a scope nested inside
        a bundle is not that bundle's variable (its name starts at $y, since the distribution's member is $x)."""
        group = [{"t": "group", "id": "g1", "class": "ferret", "definite": True}]
        out = E.emit({"id": "t", "instances": group + [
            {"t": "activity", "id": "e1", "verb": "sleep", "actor": "@g1", "tense": "past"},
            {"t": "activity", "id": "e2", "verb": "eat", "actor": "@g1", "tense": "past"},
            {"t": "conditional", "id": "r1", "condition": ["@e2"], "over": ["@e1"], "word": "if"},
            {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@r1"]}]}, CATALOG)
        dist = next(s for s in out["statements"] if "d1_implication" in s)
        self.assertIn("(Member (sk_sleep $x $e) sleep)", dist)                            # a function of the member and the eating
        self.assertIn("(Agent $e $x)", dist)
        out = E.emit({"id": "t", "instances": group + [
            {"t": "range", "id": "q1", "class": "beetle"},
            {"t": "activity", "id": "e1", "verb": "chase", "actor": "@g1", "patient": "@q1", "tense": "present"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"]},
            {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@r1"]}]}, CATALOG)
        dist = next(s for s in out["statements"] if "d1_implication" in s)
        self.assertIn("(Implication (PartOf $x sk_group_1) (Implication (Member $y beetle)", dist)   # the range is $y, never the member's $x
        self.assertIn("(Patient (sk_chase $x $y) $y)", dist)
        out = E.emit({"id": "t", "instances": [
            {"t": "group", "id": "g1", "class": "keeper", "definite": True},
            {"t": "range", "id": "q1", "class": "beetle"},
            {"t": "activity", "id": "e1", "verb": "bite", "actor": "@q1", "tense": "present"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"]},
            {"t": "attitude", "id": "a1", "verb": "say", "holder": "@g1", "content": ["@r1"], "factive": False, "tense": "past"},
            {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@a1"]}]}, CATALOG)
        dist = next(s for s in out["statements"] if "d1_implication" in s)
        self.assertIn("(Member (sk_say $x) say)", dist)                                  # the saying depends on the member only
        self.assertIn("(Theme (sk_say $x) (Implication (Member $y beetle)", dist)        # the generic's variable is bound inside

    def test_a_rule_nested_with_a_distribution_leaves_the_member_variable_to_it(self):
        """A distribution's shape names each member $x. When its rule is part of another rule's consequence (if a ferret
        escapes, the wardens leave; if a farmer and a glazier quarrel, they sulk) or the other rule stands inside its
        bundle (each warden leaves if a ferret escapes), that rule takes its own variables from the names after $x: with
        one name for both, (PartOf $x <group>) would be said of the ferret, and the pair would be a part of itself. A
        rule BESIDE a distribution, nested with none, keeps $x."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        ferret = {"t": "witness", "id": "x1", "class": "ferret"}
        escape = {"t": "motion", "id": "m1", "verb": "escape", "mover": "@x1", "tense": "present"}
        wardens = {"t": "group", "id": "g1", "class": "warden", "definite": True}
        leave = {"t": "motion", "id": "m2", "verb": "leave", "mover": "@g1", "tense": "present"}
        each = {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@m2"]}
        escapes = "(And (Member $e escape) (Agent $e $y) (Member $y ferret))"
        inside = atoms([ferret, escape, wardens, leave, each, {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@m2", "@d1"]}])
        self.assertEqual(inside[1:], [
            f"(Implication {escapes} (And (Member (sk_leave $e) leave) (Agent (sk_leave $e) sk_group_1) "
            "(Implication (PartOf $x sk_group_1) (And (Member (sk_leave $e $x) leave) (Agent (sk_leave $e $x) $x)))))"])
        pair = [{"t": "witness", "id": "x1", "class": "farmer"}, {"t": "witness", "id": "x2", "class": "glazier"},
                {"t": "conjoined", "id": "j1", "members": ["@x1", "@x2"]},
                {"t": "activity", "id": "v1", "verb": "quarrel", "actor": "@j1", "tense": "present"},
                {"t": "activity", "id": "v2", "verb": "sulk", "actor": "@j1", "tense": "present"},
                {"t": "distribution", "id": "d1", "group": "@j1", "over": ["@v2"]},
                {"t": "conditional", "id": "r1", "condition": ["@v1"], "over": ["@v2", "@d1"]}]
        self.assertEqual(atoms(pair), [
            "(Implication (And (Member $e quarrel) (Agent $e $y) (PartOf $z $y) (PartOf $u $y) (Member $z farmer) (Member $u glazier)) "
            "(And (Member (sk_sulk $e) sulk) (Agent (sk_sulk $e) $y) "
            "(Implication (PartOf $x $y) (And (Member (sk_sulk $e $x) sulk) (Agent (sk_sulk $e $x) $x)))))"])
        around = atoms([ferret, escape, wardens, leave, {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@m2"]},
                        {**each, "over": ["@r1"]}])
        self.assertIn(f"(Implication (PartOf $x sk_group_1) (Implication {escapes} "
                      "(And (Member (sk_leave $x $e) leave) (Agent (sk_leave $x $e) $x))))", around)
        wren = {"t": "named-entity", "id": "n1", "name": "Wren"}
        beside = atoms([wardens, {**leave, "tense": "past"}, each, ferret, escape, wren,
                        {"t": "activity", "id": "v1", "verb": "catch", "actor": "@n1", "patient": "@x1", "tense": "present"},
                        {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@v1"]}])
        self.assertIn("(Implication (And (Member $e escape) (Agent $e $x) (Member $x ferret)) "
                      "(And (Member (sk_catch $e) catch) (Agent (sk_catch $e) sk_wren_1) (Patient (sk_catch $e) $x)))", beside)

    def test_a_plural_pronouns_distribution_is_the_rule_over_its_mention(self):
        """A plural pronoun is distributed as a group is: the instance names the pronoun's mention, where the predication
        is, and the rule ranges over the parts of what the pronoun names. The link stays what it is — a part link per
        thing for several separate things, a plain link for one group — and is never filled into the rule. Under a
        denial the rule is over the denial; in the clause a noun seals, the rule is sealed with the predication."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        they = {"t": "mention", "id": "p1", "word": "they"}
        names = [{"t": "named-entity", "id": "n1", "name": "Yusra"}, {"t": "named-entity", "id": "n2", "name": "Lamine"}]
        parts = [{"t": "coref", "id": "k1", "mention": "@p1", "antecedent": "@n1", "certainty": "certain", "part": True},
                 {"t": "coref", "id": "k2", "mention": "@p1", "antecedent": "@n2", "certainty": "certain", "part": True}]
        sleep = {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@p1", "tense": "past"}
        slept = "(And (Member (sk_sleep $x) sleep) (Agent (sk_sleep $x) $x) (Past (sk_sleep $x)))"
        out = atoms(names + [they, *parts, sleep, {"t": "distribution", "id": "d1", "group": "@p1", "over": ["@v1"]}])
        self.assertEqual(out[2:], ["(PartOf sk_yusra_1 sk_they_1)", "(PartOf sk_lamine_1 sk_they_1)", "(Member sk_sleep_1 sleep)",
                                   "(Agent sk_sleep_1 sk_they_1)", "(Past sk_sleep_1)", f"(Implication (PartOf $x sk_they_1) {slept})"])
        denied = atoms(names + [they, *parts, sleep, {"t": "negation", "id": "s1", "over": ["@v1"]},
                                {"t": "distribution", "id": "d1", "group": "@p1", "over": ["@s1"]}])
        self.assertEqual(denied[4:], ["(Not (And (Member sk_sleep_1 sleep) (Agent sk_sleep_1 sk_they_1) (Past sk_sleep_1)))",
                                      f"(Implication (PartOf $x sk_they_1) (Not {slept}))"])
        group = [{"t": "group", "id": "g1", "class": "weaver", "definite": True},
                 {"t": "coref", "id": "k1", "mention": "@p1", "antecedent": "@g1", "certainty": "certain"}]
        linked = atoms(group + [they, sleep, {"t": "distribution", "id": "d1", "group": "@p1", "over": ["@v1"]}])
        self.assertIn("(Coref sk_they_1 sk_group_1)", linked)
        self.assertIn(f"(Implication (PartOf $x sk_they_1) {slept})", linked)      # over the mention: the group is not filled in
        sealed = atoms([{"t": "witness", "id": "x1", "class": "story", "definite": True}, they,
                        {"t": "copular", "id": "c2", "subject": "@p1", "predicate": "giant", "form": "noun", "tense": "present"},
                        {"t": "distribution", "id": "d1", "group": "@p1", "over": ["@c2"]},
                        {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "That", "complement": ["@c2", "@d1"]}])
        self.assertEqual(sealed[1:], ["(That sk_story_1 (And (Member sk_they_1 giant) (Implication (PartOf $x sk_they_1) (Member $x giant))))"])

    def test_a_distribution_inside_another_names_its_member_apart(self):
        """Two per-member rules, one inside the other (the wardens said they will sing: each warden said it, and what
        each said holds of each of them). A distribution's shape names each member $x; one rendered inside another's
        bundle takes the next free name, or the outer member would be read as the inner one too — each warden saying
        that HE, if one of them, will sing. The instance keeps its name wherever it is rendered: where the clause is
        stated outside the outer rule the inner event is a function of its own member, inside it of both, the outer
        first. A range of the reply keeps its name and the inner member takes the one after it; the event under all
        three is a function of them in the order they are bound. Alone, or beside another distribution, a distribution
        keeps $x."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        wardens = {"t": "group", "id": "g1", "class": "warden", "definite": True}
        they = {"t": "mention", "id": "p1", "word": "they"}
        link = {"t": "coref", "id": "k1", "mention": "@p1", "antecedent": "@g1", "certainty": "certain"}
        sing = {"t": "activity", "id": "v1", "verb": "sing", "actor": "@p1", "tense": "future"}
        inner = {"t": "distribution", "id": "d2", "group": "@p1", "over": ["@v1"]}
        say = {"t": "attitude", "id": "a1", "verb": "say", "holder": "@g1", "content": ["@v1", "@d2"], "factive": False, "tense": "past"}
        outer = {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@a1"]}
        sung = "(And (Member sk_sing_1 sing) (Agent sk_sing_1 sk_they_1) (Future sk_sing_1)"
        out = atoms([wardens, they, link, sing, inner, say, outer])
        self.assertIn(f"(Theme sk_say_1 {sung} (Implication (PartOf $y sk_they_1) "
                      "(And (Member (sk_sing $y) sing) (Agent (sk_sing $y) $y) (Future (sk_sing $y))))))", out)
        self.assertEqual(out[-1],
                         "(Implication (PartOf $x sk_group_1) (And (Member (sk_say $x) say) (Experiencer (sk_say $x) $x) "
                         "(Theme (sk_say $x) (And (Member (sk_sing $x) sing) (Agent (sk_sing $x) sk_they_1) (Future (sk_sing $x)) "
                         "(Implication (PartOf $y sk_they_1) "
                         "(And (Member (sk_sing $x $y) sing) (Agent (sk_sing $x $y) $y) (Future (sk_sing $x $y)))))) "
                         "(Past (sk_say $x))))")
        alone = atoms([wardens, they, link, sing, inner, say])                 # no rule over the saying: the member is $x
        self.assertIn(f"(Theme sk_say_1 {sung} (Implication (PartOf $x sk_they_1) "
                      "(And (Member (sk_sing $x) sing) (Agent (sk_sing $x) $x) (Future (sk_sing $x))))))", alone)
        beetle = {"t": "range", "id": "q1", "class": "beetle"}
        chase = {"t": "activity", "id": "v2", "verb": "chase", "actor": "@p1", "patient": "@q1", "tense": "present"}
        every = {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v2"]}
        ranged = atoms([wardens, they, link, beetle, chase, every, {**inner, "over": ["@r1"]}, {**say, "content": ["@r1", "@d2"]}, outer])
        self.assertIn("(Implication (PartOf $z sk_they_1) (Implication (Member $y beetle) "
                      "(And (Member (sk_chase $x $z $y) chase) (Agent (sk_chase $x $z $y) $z) (Patient (sk_chase $x $z $y) $y))))", ranged[-1])
        self.assertIn("(Implication (PartOf $x sk_group_1) (And (Member (sk_say $x) say)", ranged[-1])
        potters = {"t": "group", "id": "g2", "class": "potter", "definite": True}
        beside = atoms([wardens, potters, {"t": "activity", "id": "s1", "verb": "sleep", "actor": "@g1", "tense": "past"},
                        {"t": "activity", "id": "s2", "verb": "wake", "actor": "@g2", "tense": "past"},
                        {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@s1"]},
                        {"t": "distribution", "id": "d2", "group": "@g2", "over": ["@s2"]}])
        self.assertEqual(beside[-2:], [
            "(Implication (PartOf $x sk_group_1) (And (Member (sk_sleep $x) sleep) (Agent (sk_sleep $x) $x) (Past (sk_sleep $x))))",
            "(Implication (PartOf $x sk_group_2) (And (Member (sk_wake $x) wake) (Agent (sk_wake $x) $x) (Past (sk_wake $x))))"])

    def test_what_the_text_attaches_to_a_rules_clause_stands_among_its_premises(self):
        """A conditional's condition and a whenever-clause are rendered WHOLE: the place, the time, the manner or
        the instrument the text attaches to the clause's event is a premise of the rule — it says which events
        the rule is about. What the attachment brings in is bound like an indefinite participant: an indefinite
        place and a time with no name are variables, a definite, a named time and the text's reference time
        constants. The consequent's own attachments stay functions of the event, an adverb's rule over the
        clause's own events still ASSERTS the attachment, and no instance is left without a statement."""
        def rules_of(instances):
            r = E.emit({"id": "a", "instances": instances}, CATALOG)
            self.assertEqual(r["unstated"], [])
            return [st for st in r["statements"] if "Implication" in st], r
        people = [{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "named-entity", "id": "n2", "name": "Ottoline"}]
        sing = [{"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "present"}]
        leave = [{"t": "motion", "id": "m2", "verb": "leave", "mover": "@n2", "tense": "present"}]
        rule = [{"t": "conditional", "id": "r1", "condition": ["@v1"], "over": ["@m2"]}]
        left = "(And (Member (sk_leave $e) leave) (Agent (sk_leave $e) sk_ottoline_1))"

        def premises(extra, rule=rule):
            rules, r = rules_of(people + sing + leave + extra + rule)
            self.assertEqual(len(rules), 1, rules)
            return rules[0], r
        st, _ = premises([{"t": "location", "id": "l1", "event": "@v1", "place": "upstairs", "head": "Location", "preposition": "upstairs"}])
        self.assertIn(f"(Implication (And (Member $e sing) (Agent $e sk_teodor_1) (Location $e upstairs)) {left})", st)
        in_a_barn = [{"t": "witness", "id": "x1", "class": "barn"},
                     {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"}]
        st, r = premises(in_a_barn)                                                               # any barn: a variable
        self.assertIn(f"(Implication (And (Member $e sing) (Agent $e sk_teodor_1) (Location $e $x) (Member $x barn)) {left})", st)
        self.assertFalse(any("sk_barn" in s for s in r["statements"]))
        st, r = premises([dict(in_a_barn[0], definite=True), in_a_barn[1]])                       # the barn: a constant, stated outside
        self.assertIn(f"(Implication (And (Member $e sing) (Agent $e sk_teodor_1) (Location $e sk_barn_1)) {left})", st)
        self.assertIn("(Member sk_barn_1 barn)", " ".join(r["statements"]))
        st, _ = premises([{"t": "time", "id": "t1", "event": "@v1", "weekday": "sunday"}])        # any Sunday
        self.assertIn("(Agent $e sk_teodor_1) (Time $e $x) (Weekday $x sunday) (Member $x day))", st)
        st, _ = premises([{"t": "time", "id": "t1", "event": "@v1", "deictic": "today", "anchor": "@now"}])   # tied to the ONE reference time
        self.assertIn("(Agent $e sk_teodor_1) (Time $e $x) (BeforeBy $x sk_now_1 0 day) (Member $x day))", st)
        st, _ = premises([{"t": "time", "id": "t1", "event": "@v1", "name": "noon"}])             # a named time: a constant
        self.assertIn("(Agent $e sk_teodor_1) (Time $e noon))", st)
        st, _ = premises([{"t": "manner", "id": "a1", "event": "@v1", "manner": "loudly"}])
        self.assertIn("(Agent $e sk_teodor_1) (Manner $e loudly))", st)
        with_a_drum = [{"t": "witness", "id": "x1", "class": "drum"},
                       {"t": "adjunct", "id": "a1", "event": "@v1", "participant": "@x1", "head": "Instrument", "preposition": "with"}]
        st, _ = premises(with_a_drum)
        self.assertIn(f"(Implication (And (Member $e sing) (Agent $e sk_teodor_1) (Instrument $e $x) (Member $x drum)) {left})", st)
        # the same drum in the consequent is the same variable, as an indefinite participant's is
        rules, _ = rules_of(people + sing + with_a_drum + [{"t": "activity", "id": "v2", "verb": "break", "actor": "@n2", "patient": "@x1", "tense": "present"},
                                                           {"t": "conditional", "id": "r1", "condition": ["@v1"], "over": ["@v2"]}])
        self.assertIn("(Instrument $e $x) (Member $x drum)) (And (Member (sk_break $e) break) (Agent (sk_break $e) sk_ottoline_1) (Patient (sk_break $e) $x)", rules[0])
        # only if: the main clause is the condition, with its place
        st, _ = premises([{"t": "location", "id": "l1", "event": "@v1", "place": "upstairs", "head": "Location", "preposition": "upstairs"}],
                         [dict(rule[0], word="only if")])
        self.assertIn("(Agent $e sk_teodor_1) (Location $e upstairs))", st)
        # the consequent's own time: a function of the event, as before
        st, _ = premises([{"t": "time", "id": "t1", "event": "@m2", "hour": 12}])
        self.assertIn("(Implication (And (Member $e sing) (Agent $e sk_teodor_1)) (And (Member (sk_leave $e) leave) (Agent (sk_leave $e) sk_ottoline_1) "
                      "(Time (sk_leave $e) (sk_time $e)) (Hour (sk_time $e) 12)))", st)
        # a whenever-clause is a rule's antecedent too
        tower = [{"t": "witness", "id": "x1", "class": "tower", "definite": True},
                 {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"}]
        st, _ = premises(tower, [{"t": "frequency", "id": "f1", "restrictor": ["@v1"], "over": ["@m2"], "every": 1, "word": "whenever"}])
        self.assertIn("(Implication (And (Member $e sing) (Agent $e sk_teodor_1) (Location $e sk_tower_1)) (And (Member (sk_leave $e) leave) "
                      "(Agent (sk_leave $e) sk_ottoline_1) (During (sk_leave $e) $e)))", st)
        # an adverb on a clause with an attachment: the attachment is what is ASSERTED of each event — unchanged
        rules, _ = rules_of(people[:1] + [{"t": "witness", "id": "x1", "class": "barn"},
                                          {"t": "motion", "id": "m1", "verb": "arrive", "mover": "@n1", "tense": "present"},
                                          {"t": "location", "id": "l1", "event": "@m1", "place": "@x1", "head": "Location", "preposition": "at"},
                                          {"t": "frequency", "id": "f1", "restrictor": ["@m1"], "level": "always", "word": "always"}])
        self.assertIn("(Implication (And (Member $e arrive) (Agent $e sk_teodor_1)) (And (Location $e (sk_barn $e)) (Member (sk_barn $e) barn)))", rules[0])
        # a relative clause on a class: the place it brings in is a variable as well
        rules, _ = rules_of([{"t": "range", "id": "q1", "class": "heron"}, {"t": "witness", "id": "x1", "class": "pond"},
                             {"t": "activity", "id": "v1", "verb": "fish", "actor": "@q1", "tense": "present"},
                             {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"},
                             {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "patient", "form": "adjective", "tense": "present"},
                             {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@v1"], "over": ["@c1"]}])
        self.assertIn("(Implication (And (Member $x heron) (Member $e fish) (Agent $e $x) (Location $e $y) (Member $y pond)) (Member $x patient))", rules[0])
        # a stative condition with a time: its state is minted, and both rules carry the time
        rules, _ = rules_of(people[1:] + leave + [{"t": "witness", "id": "x1", "class": "hatch", "definite": True},
                                                  {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "open", "form": "adjective", "tense": "present"},
                                                  {"t": "time", "id": "t1", "event": "@c1", "noun": "night"},
                                                  {"t": "conditional", "id": "r1", "condition": ["@c1"], "over": ["@m2"]}])
        self.assertEqual(len(rules), 2, rules)
        for st in rules:
            self.assertIn("(Holds $e (Member sk_hatch_1 open)) (Time $e $x) (Member $x night))", st)

    def test_no_instance_of_an_example_is_left_without_a_statement(self):
        """Every instance of every catalog example is rendered in some statement: ``unstated`` is empty."""
        for tid, section, ex in all_examples():
            try:
                r = E.emit({"id": "e", "instances": ex["instances"], "reference_time": ex.get("reference_time")}, CATALOG)
            except E.EmitError:
                continue                                    # a negative example the emitter refuses: tested elsewhere
            self.assertEqual(r["unstated"], [], f"{tid}: {ex['text']}")

    def test_a_stative_condition_yields_a_state_rule_beside_the_flat_one(self):
        """A rule whose condition is a stative predication (a copular, a locative …) is emitted
        twice: between the flat atoms, as before, and over the condition's STATE — the Holds
        binder as the variable, the consequence's state or event a skolem function of the rule's
        variables, placed During it; an eventive condition has no state rule; several conditions
        bind several states; a scoped consequence keeps the state and its During inside the
        operator."""
        def rules_of(instances):
            r = E.emit({"id": "a", "instances": instances}, CATALOG)
            return [st for st in r["statements"] if "Implication" in st], r
        rules, r = rules_of([{"t": "witness", "id": "x1", "class": "barn", "definite": True}, {"t": "witness", "id": "x2", "class": "door", "definite": True},
                             {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "cold", "form": "adjective", "tense": "present"},
                             {"t": "copular", "id": "c2", "subject": "@x2", "predicate": "open", "form": "adjective", "tense": "present"},
                             {"t": "conditional", "id": "r1", "condition": ["@c2"], "over": ["@c1"], "word": "when"}])
        self.assertEqual(len(rules), 2, rules)
        self.assertIn("(Implication (Member sk_door_1 open) (Member sk_barn_1 cold))", rules[0])              # the flat rule, as before
        self.assertIn("(Implication (Holds $s (Member sk_door_1 open)) (And (Holds (sk_cold $s) (Member sk_barn_1 cold)) (During (sk_cold $s) $s)))", rules[1])
        self.assertIn("(: sk_cold (-> Atom Event))", r["declarations"])
        self.assertFalse(any("sk_cold_1" in st for st in r["statements"]))                                   # no state minted outside the rule
        rules, r = rules_of([{"t": "range", "id": "q1", "class": "heron"}, {"t": "witness", "id": "x1", "class": "weather", "definite": True},
                             {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "patient", "form": "adjective", "tense": "present"},
                             {"t": "copular", "id": "c2", "subject": "@x1", "predicate": "sunny", "form": "adjective", "tense": "present"},
                             {"t": "conditional", "id": "r1", "ranges": ["@q1"], "condition": ["@c2"], "over": ["@c1"], "generic": True}])
        self.assertIn("(Implication (And (Member $x heron) (Holds $s (Member sk_weather_1 sunny))) (And (Holds (sk_patient $x $s) (Member $x patient)) (During (sk_patient $x $s) $s)))", rules[1])
        rules, r = rules_of([{"t": "range", "id": "q1", "class": "clay"},
                             {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "soft", "form": "adjective", "tense": "present"},
                             {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "wet", "form": "adjective", "tense": "present"},
                             {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@c2"], "over": ["@c1"]}])
        self.assertIn("(Implication (And (Member $x clay) (Holds $s (Member $x wet))) (And (Holds (sk_soft $x $s) (Member $x soft)) (During (sk_soft $x $s) $s)))", rules[1])
        rules, r = rules_of([{"t": "range", "id": "q1", "class": "ferret"},
                             {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "cornered", "form": "adjective", "tense": "present"},
                             {"t": "activity", "id": "v1", "verb": "bite", "actor": "@q1", "tense": "present"},
                             {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@c2"], "over": ["@v1"]}])
        self.assertIn("(Implication (And (Member $x ferret) (Holds $s (Member $x cornered))) (And (Member (sk_bite $x $s) bite) (Agent (sk_bite $x $s) $x) (During (sk_bite $x $s) $s)))", rules[1])
        rules, r = rules_of([{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "named-entity", "id": "n2", "name": "Ottoline"},
                             {"t": "motion", "id": "m1", "verb": "arrive", "mover": "@n1", "tense": "present"},
                             {"t": "motion", "id": "m2", "verb": "leave", "mover": "@n2", "tense": "present"},
                             {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@m2"]}])
        self.assertEqual(len(rules), 1, rules)                                                                # an eventive condition: no state rule
        rules, r = rules_of([{"t": "range", "id": "q1", "class": "heron"},
                             {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "patient", "form": "adjective", "tense": "present"},
                             {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "healthy", "form": "adjective", "tense": "present"},
                             {"t": "copular", "id": "c3", "subject": "@q1", "predicate": "warm", "form": "adjective", "tense": "present"},
                             {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@c2", "@c3"], "over": ["@c1"]}])
        self.assertIn("(Holds $s (Member $x healthy)) (Holds $s2 (Member $x warm))", rules[1])               # two conditions, two states
        self.assertIn("(During (sk_patient $x $s $s2) $s) (During (sk_patient $x $s $s2) $s2)", rules[1])
        rules, r = rules_of([{"t": "range", "id": "q1", "class": "clay"},
                             {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "soft", "form": "adjective", "tense": "present"},
                             {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "dry", "form": "adjective", "tense": "present"},
                             {"t": "negation", "id": "s1", "over": ["@c1"]},
                             {"t": "conditional-property", "id": "r1", "ranges": ["@q1"], "condition": ["@c2"], "over": ["@s1"]}])
        self.assertIn("(Not (And (Holds (sk_soft $x $s) (Member $x soft)) (During (sk_soft $x $s) $s)))", rules[1])   # the denial keeps the state inside

    def test_a_narrowed_class_is_a_comparison_class_named_by_its_description(self):
        """A superlative or an ordinal whose noun phrase narrows its class (a place, an author or a
        whole listed in `within`; the witness's props or possessor; the predicative `props`)
        compares within a COMPARISON CLASS: a term built from the description, the same in two
        texts that say the same, a pronoun possessor replaced by its certain antecedent, defined by
        one rule per text; nothing narrowed, the class itself and no rule; an instance in `within`
        that says nothing of the subject is refused."""
        def run(insts, iid="a"):
            return atoms_of(E.emit({"id": iid, "instances": insts}, CATALOG)["statements"])
        def town(name):
            return [{"t": "named-entity", "id": "n1", "name": name}, {"t": "named-entity", "id": "n2", "name": "Calderwick"},
                    {"t": "locative", "id": "l1", "thing": "@n1", "place": "@n2", "head": "LocatedIn", "preposition": "in", "tense": "present"}]
        def rank(n, sid="s1", kind="ordinal", scale="tall", subject="@n1"):
            r = {"t": "superlative", "id": sid, "subject": subject, "scale": scale, "class": "weaver", "kind": kind,
                 "predicative": True, "tense": "present", "within": ["@l1"]}
            return dict(r, rank=n) if kind == "ordinal" else r
        term = "(Narrow weaver (LocatedIn sk_calderwick_1))"
        rule = f"(Implication (And (Member $y weaver) (LocatedIn $y sk_calderwick_1)) (Member $y {term}))"
        one, two = run(town("Bram") + [rank(2)]), run(town("Ines") + [rank(3)], "b")
        self.assertIn(f"(Ordinal sk_bram_1 2 tall {term})", one)
        self.assertIn(f"(Ordinal sk_ines_1 3 tall {term})", two)            # another text: the same term
        self.assertIn(rule, one)
        self.assertIn(rule, two)                                               # and the same defining rule
        both = run(town("Bram") + [rank(None, "s1", "most"), rank(None, "s2", "most", "old")])
        self.assertIn(f"(Most tall sk_bram_1 {term})", both)
        self.assertIn(f"(Most old sk_bram_1 {term})", both)
        self.assertEqual(sum(a.startswith("(Implication") for a in both), 1)   # one class, one definition
        pron = run([{"t": "named-entity", "id": "n1", "name": "Ottoline"}, {"t": "mention", "id": "m1", "word": "her"},
                    {"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@n1", "certainty": "certain"},
                    {"t": "witness", "id": "x1", "class": "album", "possessor": "@m1"},
                    {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "album", "class": "album", "kind": "ordinal", "rank": 2}])
        album = "(Narrow album (Possession sk_ottoline_1))"
        self.assertIn(f"(Ordinal sk_album_1 2 {album} {album})", pron)         # a counted ordinal: the ordering is the class
        self.assertIn("(Possession sk_album_1 sk_her_1)", pron)                # the parse's own atom keeps the mention
        bare = run([{"t": "named-entity", "id": "n1", "name": "Bram"},
                    {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "tall", "class": "weaver", "kind": "most", "predicative": True, "tense": "present"}])
        self.assertIn("(Most tall sk_bram_1 weaver)", bare)
        self.assertFalse(any("Implication" in a or "Narrow" in a for a in bare))
        with self.assertRaises(E.EmitError):                                   # within names an atom about someone else
            E.emit({"id": "c", "instances": town("Bram") + [{"t": "named-entity", "id": "n3", "name": "Ines"},
                                                           rank(2, subject="@n3")]}, CATALOG)

    def test_a_relation_and_a_dated_period_narrow_the_comparison_class(self):
        """The relatum of a relational class noun narrows the class as (Relation mayor X), its rule
        testing the relation state alone (no class atom on the member); a dated period narrows it
        as (Within (Century 17)), with no rule — no atom of a member shows a period — and the
        subject's membership stated instead; a symmetric relation's other bearer is the relatum."""
        def run(insts):
            return atoms_of(E.emit({"id": "a", "instances": insts}, CATALOG)["statements"])
        mayor = run([{"t": "named-entity", "id": "n1", "name": "Bram"}, {"t": "named-entity", "id": "n2", "name": "Calderwick"},
                     {"t": "stative-relation", "id": "p1", "relation": "mayor", "subject": "@n1", "object": "@n2", "preposition": "of", "tense": "past"},
                     {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "mayor", "class": "mayor", "kind": "ordinal", "rank": 1,
                      "predicative": True, "tense": "past", "within": ["@p1"]}])
        term = "(Narrow mayor (Relation mayor sk_calderwick_1))"
        self.assertIn(f"(Past (Ordinal sk_bram_1 1 {term} {term}))", mayor)
        self.assertIn(f"(Implication (And (Member $s mayor) (Bearer $s $y) (Theme $s sk_calderwick_1)) (Member $y {term}))", mayor)
        period = run([{"t": "named-entity", "id": "n1", "name": "Bram"}, {"t": "time", "id": "t1", "century": 17},
                      {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "fine", "class": "glazier", "kind": "most",
                       "predicative": True, "tense": "past", "within": ["@t1"]}])
        term = "(Narrow glazier (Within (Century 17)))"
        self.assertIn(f"(Past (Most fine sk_bram_1 {term}))", period)
        self.assertIn(f"(Member sk_bram_1 {term})", period)                 # stated: no rule could show it
        self.assertFalse(any(a.startswith("(Implication") for a in period))
        cousin = run([{"t": "named-entity", "id": "n1", "name": "Bram"}, {"t": "named-entity", "id": "n2", "name": "Ines"},
                      {"t": "stative-relation", "id": "p1", "relation": "cousin", "subject": "@n1", "object": "@n2", "tense": "present"},
                      {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "old", "class": "cousin", "kind": "most",
                       "predicative": True, "tense": "present", "within": ["@p1"]}])
        self.assertIn("(Implication (And (Member $s cousin) (Bearer $s $y) (Bearer $s sk_ines_1)) "
                      "(Member $y (Narrow cousin (Relation cousin sk_ines_1))))", cousin)   # symmetric: the other bearer
        with self.assertRaises(E.EmitError):                                   # a time that names no period
            E.emit({"id": "b", "instances": [{"t": "named-entity", "id": "n1", "name": "Bram"}, {"t": "time", "id": "t1", "hour": 12},
                                             {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "fine", "class": "glazier", "kind": "most",
                                              "predicative": True, "tense": "past", "within": ["@t1"]}]}, CATALOG)

    def test_an_alias_and_a_relative_clause_on_a_generic_subject(self):
        """An alias is a second Name of the same individual, its words never declared as a symbol;
        a relative clause on a generic subject is the rule's condition, its event a variable and an
        indefinite inside it a variable too, while a stative condition keeps its form."""
        r = E.emit({"id": "a", "instances": [{"t": "named-entity", "id": "n1", "name": "Ines", "aliases": ["Nell", "Nella"]}]}, CATALOG)
        atoms = atoms_of(r["statements"])
        self.assertIn('(Name sk_ines_1 "Ines")', atoms)
        self.assertIn('(Name sk_ines_1 "Nell")', atoms)
        self.assertIn('(Name sk_ines_1 "Nella")', atoms)
        self.assertFalse(any("Nell" in d for d in r["declarations"]))
        rule = atoms_of(E.emit({"id": "b", "instances": [
            {"t": "range", "id": "q1", "class": "potter", "quantifier": "every"}, {"t": "witness", "id": "x1", "class": "wheel"},
            {"t": "possession", "id": "e1", "verb": "own", "holder": "@q1", "possessed": "@x1", "tense": "present"},
            {"t": "activity", "id": "v1", "verb": "sing", "actor": "@q1", "tense": "present"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@e1"], "over": ["@v1"]}]}, CATALOG)["statements"])
        self.assertEqual(rule, ["(Implication (And (Member $x potter) (Member $e own) (Holder $e $x) (Theme $e $y) (Member $y wheel)) "
                                "(And (Member (sk_sing $x $e) sing) (Agent (sk_sing $x $e) $x)))"])

    def test_a_relative_clause_narrows_the_comparison_class(self):
        """A relative clause listed in `within` narrows the class by what it says: a copular one by
        its property, an eventive one as (Event verb Role (Role2 filler) …) — an indefinite filler as
        (Some class) and a variable of that class in the rule, the clause's tense left out — so two
        texts saying the same give the same term."""
        def run(name, tense="present"):
            return atoms_of(E.emit({"id": name, "instances": [
                {"t": "named-entity", "id": "n1", "name": name}, {"t": "witness", "id": "x1", "class": "wheel"},
                {"t": "possession", "id": "e1", "verb": "own", "holder": "@n1", "possessed": "@x1", "tense": tense},
                {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "old", "class": "potter", "kind": "most",
                 "predicative": True, "tense": "present", "within": ["@e1"]}]}, CATALOG)["statements"])
        term = "(Narrow potter (Event own Holder (Theme (Some wheel))))"
        one, two = run("Bram"), run("Ines", "past")
        self.assertIn(f"(Most old sk_bram_1 {term})", one)
        self.assertIn(f"(Most old sk_ines_1 {term})", two)                 # another text, another tense: the same class
        self.assertIn(f"(Implication (And (Member $y potter) (Member $e own) (Holder $e $y) (Theme $e $z1_1) (Member $z1_1 wheel)) "
                      f"(Member $y {term}))", one)
        self.assertIn("(Theme sk_own_1 sk_wheel_1)", one)                    # the clause itself stays asserted
        lamp = atoms_of(E.emit({"id": "c", "instances": [
            {"t": "witness", "id": "x1", "class": "lamp", "definite": True},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "broken", "form": "adjective", "tense": "past"},
            {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "cheap", "class": "lamp", "kind": "most", "within": ["@c1"]}]},
            CATALOG)["statements"])
        self.assertIn("(Most cheap sk_lamp_1 (Narrow lamp (Member broken)))", lamp)

    def test_a_phrase_on_a_predicate_noun_narrows_its_class_in_every_scope(self):
        """A danger to the barn: the class, and the class narrowed by the phrase — (Narrow danger (To sk_barn_1)), the
        preposition its head, a referent as its symbol. Both are INSIDE a denial or a belief (nothing of the phrase
        is said of the subject beside it), an indefinite noun of the phrase with them; an adjective narrows alone
        and together with the phrase; a phrase noun with its own narrowers also gives the phrase with the noun
        alone (a genus of water ferns is a genus of ferns); a head with no noun is refused."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        ferret = {"t": "witness", "id": "x1", "class": "ferret", "definite": True}
        barn = {"t": "witness", "id": "x2", "class": "barn", "definite": True}
        danger = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "danger", "form": "noun", "phrase": "To",
                  "phrase_object": "@x2", "tense": "present"}
        narrowed = "(Member sk_ferret_1 (Narrow danger (To sk_barn_1)))"
        plain = atoms([ferret, barn, danger])
        self.assertIn("(Member sk_ferret_1 danger)", plain)
        self.assertIn(narrowed, plain)
        self.assertFalse([a for a in plain if a.startswith("(To ")])            # no phrase said of the subject
        denied = atoms([ferret, barn, danger, {"t": "negation", "id": "s1", "over": ["@c1"]}])
        self.assertIn(f"(Not (And (Member sk_ferret_1 danger) {narrowed}))", denied)
        self.assertNotIn(narrowed, denied)
        self.assertNotIn("(Member sk_ferret_1 danger)", denied)
        self.assertIn("(Member sk_barn_1 barn)", denied)                         # the definite barn stays outside
        a_barn = dict(barn); a_barn.pop("definite")
        denied = atoms([ferret, a_barn, danger, {"t": "negation", "id": "s1", "over": ["@c1"]}])
        self.assertIn(f"(Not (And (Member sk_ferret_1 danger) {narrowed} (Member sk_barn_1 barn)))", denied)
        believed = atoms([{"t": "named-entity", "id": "n1", "name": "Teodor"}, ferret, barn, danger,
                          {"t": "attitude", "id": "a1", "verb": "think", "holder": "@n1", "content": ["@c1"], "factive": False, "tense": "present"}])
        self.assertIn(f"(Theme sk_think_1 (And (Member sk_ferret_1 danger) {narrowed}))", believed)
        self.assertNotIn(narrowed, believed)
        both = atoms([ferret, barn, {**danger, "props": ["serious"]}])
        for want in ("(Member sk_ferret_1 danger)", "(Member sk_ferret_1 (Narrow danger (Member serious)))", narrowed,
                     "(Member sk_ferret_1 (Narrow danger (And (Member serious) (To sk_barn_1))))",
                     "(Implication (Member sk_ferret_1 (Narrow danger (Member serious))) (Member sk_ferret_1 serious))"):
            self.assertIn(want, both)
        past = atoms([{"t": "witness", "id": "x1", "class": "smoke", "definite": True},
                      {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "sign", "form": "noun", "phrase": "Of",
                       "phrase_object": "fire", "tense": "past"}])
        self.assertIn("(Past (Member sk_smoke_1 sign))", past)
        self.assertIn("(Past (Member sk_smoke_1 (Narrow sign (Of fire))))", past)
        genus = atoms([{"t": "named-entity", "id": "n1", "name": "Marenthia"},
                       {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "genus", "form": "noun", "phrase": "Of",
                        "phrase_object": "fern", "phrase_mods": ["water"], "tense": "present"}])
        self.assertEqual(genus[1:], ["(Member sk_marenthia_1 genus)", "(Member sk_marenthia_1 (Narrow genus (Of fern)))",
                                     "(Member sk_marenthia_1 (Narrow genus (Of (Narrow fern (Mod water)))))"])
        with self.assertRaises(E.EmitError) as ctx:
            atoms([ferret, {k: v for k, v in danger.items() if k != "phrase_object"}])
        self.assertIn("both are filled, or neither", str(ctx.exception))
        of_a_class = atoms([{"t": "class-statement", "id": "k1", "subject": "heron", "predicate": "danger", "form": "noun",
                             "phrase": "To", "phrase_object": "trout", "definitional": False, "tense": "present"}])
        self.assertEqual(of_a_class, ["(Inheritance heron danger)", "(Inheritance heron (Narrow danger (To trout)))"])

    def test_a_depictives_state_follows_its_event_into_every_scope(self):
        """Left angry: the leaving, the state of being angry, and During from the one to the other — the statements
        of a stative while-clause. The state is no clause of its own (``carries``): a denial, a modal, a reported
        clause or a rule over the leaving holds it with the event, and nothing says outside that she was angry;
        like an attachment it is never listed in a scope, and it must be a state predication nothing else carries.
        A while-clause's state stays where it was: a clause of its own, outside the denial."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        yusra = {"t": "named-entity", "id": "n1", "name": "Yusra"}
        leave = {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past"}
        angry = {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "angry", "form": "adjective", "tense": "past"}
        dep = {"t": "depictive", "id": "d1", "event": "@m1", "state": "@c1"}
        state = ["(During sk_leave_1 sk_angry_1)", "(Past (Member sk_yusra_1 angry))",
                 "(Holds sk_angry_1 (Member sk_yusra_1 angry))", "(Past sk_angry_1)"]
        clause = ["(Member sk_leave_1 leave)", "(Agent sk_leave_1 sk_yusra_1)", "(Past sk_leave_1)"]
        self.assertEqual(atoms([yusra, leave, angry, dep])[1:], clause + state)
        self.assertEqual(atoms([yusra, angry, dep, leave])[1:], clause + state)           # whatever the order of the reply
        whole = " ".join(clause + state)
        denied = atoms([yusra, leave, angry, dep, {"t": "negation", "id": "s1", "over": ["@m1"]}])
        self.assertEqual(denied[1:], [f"(Not (And {whole}))"])
        might = atoms([yusra, leave, angry, dep, {"t": "modal", "id": "s1", "over": ["@m1"], "head": "Might", "surface": "might"}])
        self.assertEqual(might[1:], [f"(Might (And {whole}))"])
        said = atoms([yusra, {"t": "named-entity", "id": "n2", "name": "Ilse"}, leave, angry, dep,
                      {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n2", "content": ["@m1"], "factive": False, "tense": "past"}])
        self.assertIn(f"(Theme sk_say_1 (And {whole}))", said)
        self.assertFalse([a for a in said if a.startswith("(Past (Member")])                # nothing of the state outside
        every = atoms([{"t": "range", "id": "q1", "class": "ferret", "quantifier": "every", "predicate": "leave"},
                       {**leave, "mover": "@q1"}, {**angry, "subject": "@q1"}, dep,
                       {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@m1"]}])
        self.assertEqual(every, ["(Implication (Member $x ferret) (And (Member (sk_leave $x) leave) (Agent (sk_leave $x) $x) "
                                 "(Past (sk_leave $x)) (During (sk_leave $x) (sk_angry $x)) (Past (Member $x angry)) "
                                 "(Holds (sk_angry $x) (Member $x angry)) (Past (sk_angry $x))))"])
        graded = atoms([yusra, leave, {"t": "degree", "id": "g1", "bearer": "@n1", "scale": "angry", "level": "very", "tense": "past"},
                        {**dep, "state": "@g1"}])
        self.assertIn("(During sk_leave_1 sk_angry_1)", graded)
        self.assertIn("(Holds sk_angry_1 (Degree sk_yusra_1 angry very))", graded)
        for over in (["@m1", "@c1"], ["@c1"]):                                              # never listed in a scope
            with self.assertRaises(E.EmitError) as ctx:
                atoms([yusra, leave, angry, dep, {"t": "negation", "id": "s1", "over": over}])
            self.assertIn("which @d1 carries", str(ctx.exception))
        sing = {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "present"}
        with self.assertRaises(E.EmitError) as ctx:                                         # an event is no state
            atoms([yusra, leave, sing, {**dep, "state": "@v1"}])
        self.assertIn("must be a state predication", str(ctx.exception))
        with self.assertRaises(E.EmitError) as ctx:                                         # one state, one depictive
            atoms([yusra, leave, {**leave, "id": "m2", "verb": "arrive"}, angry, dep, {**dep, "id": "d2", "event": "@m2"}])
        self.assertIn("nothing else carries", str(ctx.exception))
        oven = {"t": "witness", "id": "x1", "class": "oven", "definite": True}
        hot = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "hot", "form": "adjective", "tense": "past"}
        whiled = atoms([yusra, oven, leave, hot, {"t": "time-relation", "id": "r1", "event": "@m1", "reference": "@c1", "head": "During", "word": "while"},
                        {"t": "negation", "id": "s1", "over": ["@m1"]}])
        self.assertIn("(Past (Member sk_oven_1 hot))", whiled)                              # a clause of its own, as before
        self.assertIn("(Not (And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_yusra_1) (Past sk_leave_1) (During sk_leave_1 sk_hot_1)))", whiled)

    def test_coordinated_names_that_act_as_one_are_one_referent(self):
        """Yusra and Teodor quarrelled: the two as ONE plural referent, each a part of it, in the role — one event,
        as a group's collective act, and no partner written. The referent is nothing but its members (``made_of``):
        made of names it is presupposed, so a denial holds the quarrelling alone and the member links stand outside;
        made of indefinites it is placed as an indefinite is, its members with it — inside the denial that alone
        mentions it. A member is the id of its own instance, listed once, and there are two or more."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        yusra = {"t": "named-entity", "id": "n1", "name": "Yusra"}
        teodor = {"t": "named-entity", "id": "n2", "name": "Teodor"}
        pair = {"t": "conjoined", "id": "j1", "members": ["@n1", "@n2"]}
        quarrel = {"t": "activity", "id": "v1", "verb": "quarrel", "actor": "@j1", "tense": "past"}
        links = ["(PartOf sk_yusra_1 sk_group_1)", "(PartOf sk_teodor_1 sk_group_1)"]
        act = ["(Member sk_quarrel_1 quarrel)", "(Agent sk_quarrel_1 sk_group_1)", "(Past sk_quarrel_1)"]
        self.assertEqual(atoms([yusra, teodor, pair, quarrel])[2:], links + act)
        denied = atoms([yusra, teodor, pair, quarrel, {"t": "negation", "id": "s1", "over": ["@v1"]}])
        self.assertEqual(denied[2:], links + [f"(Not (And {' '.join(act)}))"])
        farmer = {"t": "witness", "id": "x1", "class": "farmer"}
        glazier = {"t": "witness", "id": "x2", "class": "glazier"}
        both = {"t": "conjoined", "id": "j1", "members": ["@x1", "@x2"]}
        seen = {"t": "perception", "id": "p1", "verb": "see", "perceiver": "@n1", "stimulus": "@j1", "tense": "past"}
        plain = atoms([yusra, farmer, glazier, both, seen])
        for want in ("(Member sk_farmer_1 farmer)", "(Member sk_glazier_1 glazier)", "(PartOf sk_farmer_1 sk_group_1)",
                     "(PartOf sk_glazier_1 sk_group_1)", "(Stimulus sk_see_1 sk_group_1)"):
            self.assertIn(want, plain)
        unseen = atoms([yusra, farmer, glazier, both, seen, {"t": "negation", "id": "s1", "over": ["@p1"]}])
        self.assertEqual(unseen[1:], ["(Not (And (Member sk_see_1 see) (Experiencer sk_see_1 sk_yusra_1) (Stimulus sk_see_1 sk_group_1) "
                                      "(Past sk_see_1) (Member sk_farmer_1 farmer) (Member sk_glazier_1 glazier) "
                                      "(PartOf sk_farmer_1 sk_group_1) (PartOf sk_glazier_1 sk_group_1)))"])
        mixed = atoms([yusra, farmer, {**both, "members": ["@n1", "@x1"]}, {**quarrel},
                       {"t": "negation", "id": "s1", "over": ["@v1"]}])                    # a name and an indefinite: placed as the indefinite is
        self.assertEqual(mixed[1:], ["(Not (And (Member sk_quarrel_1 quarrel) (Agent sk_quarrel_1 sk_group_1) (Past sk_quarrel_1) "
                                     "(Member sk_farmer_1 farmer) (PartOf sk_yusra_1 sk_group_1) (PartOf sk_farmer_1 sk_group_1)))"])
        wardens = {"t": "group", "id": "g1", "class": "warden", "definite": True}          # a portion of a group is a member as a group is
        two = {"t": "portion", "id": "g2", "whole": "@g1", "members": "warden", "count": 2}
        self.assertEqual(atoms([yusra, wardens, two, {**pair, "members": ["@n1", "@g2"]}, quarrel])[-5:],
                         ["(PartOf sk_yusra_1 sk_group_2)", "(PartOf sk_portion_1 sk_group_2)", "(Member sk_quarrel_1 quarrel)",
                          "(Agent sk_quarrel_1 sk_group_2)", "(Past sk_quarrel_1)"])
        for members, why in ((["@n1", "heron"], "never a lemma"), (["@n1"], "two or more"), (["@n1", "@n1"], "more than once"),
                             (["@n1", "@v1"], "a member is an instance only of")):
            with self.assertRaises(E.EmitError) as ctx:
                atoms([yusra, teodor, {**pair, "members": members}, quarrel])
            self.assertIn(why, str(ctx.exception))

    def test_coordinated_referents_in_a_rules_condition_are_bound_with_their_members(self):
        """If a farmer and a glazier quarrel, Yusra whistles: the condition binds its indefinite participant as a
        variable, and one MADE OF others with its indefinite members — any farmer, any glazier, the two as one. A
        name among the members stays the name; made of names the referent is no variable at all; and a member the
        text also states outside the rule keeps its constant there and here (one symbol is never a variable in the
        rule and a constant outside it)."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        yusra = {"t": "named-entity", "id": "n1", "name": "Yusra"}
        teodor = {"t": "named-entity", "id": "n2", "name": "Teodor"}
        farmer = {"t": "witness", "id": "x1", "class": "farmer"}
        glazier = {"t": "witness", "id": "x2", "class": "glazier"}
        both = {"t": "conjoined", "id": "j1", "members": ["@x1", "@x2"]}
        quarrel = {"t": "activity", "id": "v1", "verb": "quarrel", "actor": "@j1", "tense": "present"}
        whistle = {"t": "activity", "id": "v2", "verb": "whistle", "actor": "@n1", "tense": "present"}
        rule = {"t": "conditional", "id": "r1", "condition": ["@v1"], "over": ["@v2"]}
        then = "(And (Member (sk_whistle $e) whistle) (Agent (sk_whistle $e) sk_yusra_1))"
        self.assertEqual(atoms([yusra, farmer, glazier, both, quarrel, whistle, rule])[1:],
                         ["(Implication (And (Member $e quarrel) (Agent $e $x) (PartOf $y $x) (PartOf $z $x) (Member $y farmer) "
                          f"(Member $z glazier)) {then})"])
        self.assertEqual(atoms([yusra, farmer, {**both, "members": ["@n1", "@x1"]}, quarrel, whistle, rule])[1:],
                         [f"(Implication (And (Member $e quarrel) (Agent $e $x) (PartOf sk_yusra_1 $x) (PartOf $y $x) (Member $y farmer)) {then})"])
        self.assertEqual(atoms([yusra, teodor, {**both, "members": ["@n1", "@n2"]}, quarrel, whistle, rule])[2:],
                         ["(PartOf sk_yusra_1 sk_group_1)", "(PartOf sk_teodor_1 sk_group_1)",
                          f"(Implication (And (Member $e quarrel) (Agent $e sk_group_1)) {then})"])
        mix = {"t": "activity", "id": "v1", "verb": "mix", "actor": "@n1", "patient": "@j1", "tense": "present"}      # the referent as the object
        self.assertEqual(atoms([yusra, farmer, glazier, both, mix, whistle, rule])[1:],
                         ["(Implication (And (Member $e mix) (Agent $e sk_yusra_1) (Patient $e $x) (PartOf $y $x) (PartOf $z $x) "
                          f"(Member $y farmer) (Member $z glazier)) {then})"])
        arrive = {"t": "motion", "id": "m9", "verb": "arrive", "mover": "@x1", "tense": "past"}
        stated = atoms([yusra, farmer, glazier, both, quarrel, whistle, arrive, rule])
        self.assertIn("(Member sk_farmer_1 farmer)", stated)
        self.assertIn(f"(Implication (And (Member $e quarrel) (Agent $e $x) (PartOf sk_farmer_1 $x) (PartOf $y $x) (Member $y glazier)) {then})",
                      stated)
        turned = atoms([yusra, farmer, glazier, both, quarrel, whistle, {**rule, "condition": ["@v2"], "over": ["@v1"]}])   # in the consequence: a function of the event
        self.assertEqual(turned[1:], ["(Implication (And (Member $e whistle) (Agent $e sk_yusra_1)) (And (Member (sk_quarrel $e) quarrel) "
                                      "(Agent (sk_quarrel $e) (sk_group $e)) (Member (sk_farmer $e) farmer) (Member (sk_glazier $e) glazier) "
                                      "(PartOf (sk_farmer $e) (sk_group $e)) (PartOf (sk_glazier $e) (sk_group $e))))"])

    def test_a_pronoun_that_a_rule_binds_is_the_conditions_indefinite(self):
        """If a ferret escapes, Wren catches it: the later clause's slot holds the indefinite's own id, and the rule
        binds it once — a variable of the condition, stated there (its class) and NOT again among the conclusions, which
        would conclude what the condition already requires. The same under a denial in the consequence, for a
        whenever-clause, for the relative clause of a quantified subject and for a group. A referent of the condition
        that the text ALSO mentions outside the rule — by a link from a pronoun written as a mention (which the
        instructions rule out), or by another clause — is one certain thing: stated outside under its constant, and the
        rule keeps that constant. One symbol is never a variable in a rule and a constant outside it."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        wren = {"t": "named-entity", "id": "n1", "name": "Wren"}
        ferret = {"t": "witness", "id": "x1", "class": "ferret"}
        escape = {"t": "motion", "id": "m1", "verb": "escape", "mover": "@x1", "tense": "present"}
        catch = {"t": "activity", "id": "v1", "verb": "catch", "actor": "@n1", "patient": "@x1", "tense": "present"}
        rule = {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@v1"]}
        premise = "(And (Member $e escape) (Agent $e $x) (Member $x ferret))"
        caught = "(Member (sk_catch $e) catch) (Agent (sk_catch $e) sk_wren_1) (Patient (sk_catch $e) $x)"
        self.assertEqual(atoms([ferret, escape, wren, catch, rule])[1:], [f"(Implication {premise} (And {caught}))"])
        denied = atoms([ferret, escape, wren, catch, {"t": "negation", "id": "s1", "over": ["@v1"]}, {**rule, "over": ["@s1"]}])
        self.assertEqual(denied[1:], [f"(Implication {premise} (Not (And {caught})))"])
        whenever = {"t": "frequency", "id": "f1", "restrictor": ["@m1"], "over": ["@v1"], "every": 1, "word": "Whenever"}
        self.assertEqual(atoms([ferret, escape, wren, catch, whenever])[1:],
                         [f"(Implication {premise} (And {caught} (During (sk_catch $e) $e)))"])
        weaver = {"t": "range", "id": "q1", "class": "weaver", "quantifier": "every"}
        loom = {"t": "witness", "id": "x1", "class": "loom"}
        owns = {"t": "possession", "id": "e1", "verb": "own", "holder": "@q1", "possessed": "@x1", "tense": "present"}
        oils = {"t": "activity", "id": "e2", "verb": "oil", "actor": "@q1", "patient": "@x1", "tense": "present"}
        self.assertEqual(atoms([weaver, loom, owns, oils, {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@e1"], "over": ["@e2"]}]),
                         ["(Implication (And (Member $x weaver) (Member $e own) (Holder $e $x) (Theme $e $y) (Member $y loom)) "
                          "(And (Member (sk_oil $x $e) oil) (Agent (sk_oil $x $e) $x) (Patient (sk_oil $x $e) $y)))"])
        wardens = {"t": "group", "id": "g1", "class": "warden", "count": 3}
        gather = {"t": "activity", "id": "v0", "verb": "gather", "actor": "@g1", "tense": "present"}
        greet = {"t": "activity", "id": "v1", "verb": "greet", "actor": "@n1", "patient": "@g1", "tense": "present"}
        self.assertEqual(atoms([wardens, gather, wren, greet, {**rule, "condition": ["@v0"]}])[1:],
                         ["(Implication (And (Member $e gather) (Agent $e $x) (GroupOf $x warden) (Cardinality $x 3)) "
                          "(And (Member (sk_greet $e) greet) (Agent (sk_greet $e) sk_wren_1) (Patient (sk_greet $e) $x)))"])
        # mentioned from outside the rule: by a link …
        it = {"t": "mention", "id": "p1", "word": "it"}
        link = {"t": "coref", "id": "c1", "mention": "@p1", "antecedent": "@x1", "certainty": "certain"}
        self.assertEqual(atoms([ferret, escape, wren, it, link, {**catch, "patient": "@p1"}, rule]),
                         ["(Member sk_ferret_1 ferret)", '(Name sk_wren_1 "Wren")', "(Coref sk_it_1 sk_ferret_1)",
                          "(Implication (And (Member $e escape) (Agent $e sk_ferret_1)) (And (Member (sk_catch $e) catch) "
                          "(Agent (sk_catch $e) sk_wren_1) (Patient (sk_catch $e) sk_it_1)))"])
        # … or by another clause
        arrived = {"t": "motion", "id": "m9", "verb": "arrive", "mover": "@x1", "tense": "past"}
        stated = atoms([ferret, escape, wren, catch, rule, arrived])
        self.assertIn("(Member sk_ferret_1 ferret)", stated)
        self.assertIn("(Implication (And (Member $e escape) (Agent $e sk_ferret_1)) (And (Member (sk_catch $e) catch) "
                      "(Agent (sk_catch $e) sk_wren_1) (Patient (sk_catch $e) sk_ferret_1)))", stated)
        self.assertFalse([a for a in stated if "$x" in a])

    def test_a_state_conditions_indefinite_is_bound_in_both_of_its_rules(self):
        """If a hinge is rusty, Bram greases it: a state condition has no event to bind, and the indefinite it is said
        of was left one constant that nothing asserts — a premise no fact can meet. It is a variable of the flat rule
        and of the state rule, as an event's participant is; the flat rule's consequence, with no event and no state
        to be a function of, is a function of it (of the condition's own participants: a referent made of others
        stands for its members). A definite, a name and whatever the text also mentions outside the rule keep their
        constants, as before."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        bram = {"t": "named-entity", "id": "n1", "name": "Bram"}
        hinge = {"t": "witness", "id": "x1", "class": "hinge"}
        rusty = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "rusty", "form": "adjective", "tense": "present"}
        grease = {"t": "activity", "id": "v1", "verb": "grease", "actor": "@n1", "patient": "@x1", "tense": "present"}
        sigh = {"t": "activity", "id": "v1", "verb": "sigh", "actor": "@n1", "tense": "present"}
        rule = {"t": "conditional", "id": "r1", "condition": ["@c1"], "over": ["@v1"]}
        flat, state = "(And (Member $x rusty) (Member $x hinge))", "(And (Holds $s (Member $x rusty)) (Member $x hinge))"
        self.assertEqual(atoms([hinge, rusty, bram, grease, rule])[1:], [
            f"(Implication {flat} (And (Member (sk_grease $x) grease) (Agent (sk_grease $x) sk_bram_1) (Patient (sk_grease $x) $x)))",
            f"(Implication {state} (And (Member (sk_grease $s) grease) (Agent (sk_grease $s) sk_bram_1) (Patient (sk_grease $s) $x) "
            "(During (sk_grease $s) $s)))"])
        self.assertEqual(atoms([hinge, rusty, bram, sigh, rule])[1:], [                       # no pronoun: any hinge all the same
            f"(Implication {flat} (And (Member (sk_sigh $x) sigh) (Agent (sk_sigh $x) sk_bram_1)))",
            f"(Implication {state} (And (Member (sk_sigh $s) sigh) (Agent (sk_sigh $s) sk_bram_1) (During (sk_sigh $s) $s)))"])
        denied = atoms([hinge, rusty, bram, grease, {"t": "negation", "id": "s1", "over": ["@v1"]}, {**rule, "over": ["@s1"]}])
        self.assertEqual(denied[1], f"(Implication {flat} (Not (And (Member (sk_grease $x) grease) (Agent (sk_grease $x) sk_bram_1) "
                                    "(Patient (sk_grease $x) $x))))")
        loose = {"t": "copular", "id": "c2", "subject": "@x1", "predicate": "loose", "form": "adjective", "tense": "present"}
        self.assertEqual(atoms([hinge, rusty, loose, {**rule, "over": ["@c2"]}]), [             # a state of it as the consequence
            f"(Implication {flat} (Member $x loose))",
            f"(Implication {state} (And (Holds (sk_loose $s) (Member $x loose)) (During (sk_loose $s) $s)))"])
        # a place state: both indefinites, or the place alone beside a definite
        shed = {"t": "witness", "id": "x2", "class": "shed"}
        inside = {"t": "locative", "id": "c1", "thing": "@x1", "place": "@x2", "head": "LocatedIn", "preposition": "in", "tense": "present"}
        self.assertEqual(atoms([hinge, shed, inside, bram, sigh, rule])[1:], [
            "(Implication (And (LocatedIn $x $y) (Member $x hinge) (Member $y shed)) (And (Member (sk_sigh $x $y) sigh) "
            "(Agent (sk_sigh $x $y) sk_bram_1)))",
            "(Implication (And (Holds $s (LocatedIn $x $y)) (Member $x hinge) (Member $y shed)) (And (Member (sk_sigh $s) sigh) "
            "(Agent (sk_sigh $s) sk_bram_1) (During (sk_sigh $s) $s)))"])
        self.assertEqual(atoms([{**hinge, "definite": True}, shed, inside, bram, sigh, rule])[2],
                         "(Implication (And (LocatedIn sk_hinge_1 $x) (Member $x shed)) (And (Member (sk_sigh $x) sigh) "
                         "(Agent (sk_sigh $x) sk_bram_1)))")
        # a state and an event as the condition: the consequence a function of the event and of the state's indefinite
        arrive = {"t": "motion", "id": "m1", "verb": "arrive", "mover": "@n1", "tense": "present"}
        mixed = atoms([hinge, rusty, bram, arrive, grease, {**rule, "condition": ["@c1", "@m1"]}])
        self.assertEqual(mixed[1:], [
            "(Implication (And (Member $x rusty) (Member $e arrive) (Agent $e sk_bram_1) (Member $x hinge)) (And (Member (sk_grease $e $x) grease) "
            "(Agent (sk_grease $e $x) sk_bram_1) (Patient (sk_grease $e $x) $x)))",
            "(Implication (And (Holds $s (Member $x rusty)) (Member $e arrive) (Agent $e sk_bram_1) (Member $x hinge)) (And "
            "(Member (sk_grease $e $s) grease) (Agent (sk_grease $e $s) sk_bram_1) (Patient (sk_grease $e $s) $x) "
            "(During (sk_grease $e $s) $s) (During (sk_grease $e $s) $e)))"])
        # a group; coordinated indefinites (the consequence a function of their one referent)
        wardens = {"t": "group", "id": "x1", "class": "warden", "count": 3}
        self.assertEqual(atoms([wardens, {**rusty, "predicate": "absent"}, bram, sigh, rule])[1],
                         "(Implication (And (Member $x absent) (GroupOf $x warden) (Cardinality $x 3)) (And (Member (sk_sigh $x) sigh) "
                         "(Agent (sk_sigh $x) sk_bram_1)))")
        pair = [{"t": "witness", "id": "x1", "class": "farmer"}, {"t": "witness", "id": "x2", "class": "glazier"},
                {"t": "conjoined", "id": "j1", "members": ["@x1", "@x2"]}]
        self.assertEqual(atoms(pair + [{**rusty, "subject": "@j1", "predicate": "absent"}, bram, sigh, rule])[1],
                         "(Implication (And (Member $x absent) (PartOf $y $x) (PartOf $z $x) (Member $y farmer) (Member $z glazier)) "
                         "(And (Member (sk_sigh $x) sigh) (Agent (sk_sigh $x) sk_bram_1)))")
        # under a quantified subject: every weaver is busy when a loom is free
        weaver = {"t": "range", "id": "q1", "class": "weaver", "quantifier": "every"}
        busy = {"t": "copular", "id": "c2", "subject": "@q1", "predicate": "busy", "form": "adjective", "tense": "present"}
        self.assertEqual(atoms([weaver, {**hinge, "class": "loom"}, {**rusty, "predicate": "free"}, busy,
                                {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@c1"], "over": ["@c2"]}])[0],
                         "(Implication (And (Member $x weaver) (Member $y free) (Member $y loom)) (Member $x busy))")
        # what keeps its constant: a definite; a thing another clause tells of; the thing a pronoun written as a mention links to
        gate = {"t": "witness", "id": "x1", "class": "gate", "definite": True}
        self.assertEqual(atoms([gate, {**rusty, "predicate": "open"}, bram, sigh, rule])[2:], [
            "(Implication (Member sk_gate_1 open) (And (Member sk_sigh_1 sigh) (Agent sk_sigh_1 sk_bram_1)))",
            "(Implication (Holds $s (Member sk_gate_1 open)) (And (Member (sk_sigh $s) sigh) (Agent (sk_sigh $s) sk_bram_1) "
            "(During (sk_sigh $s) $s)))"])
        fell = {"t": "motion", "id": "m9", "verb": "fall", "mover": "@x1", "tense": "past"}
        told = atoms([hinge, rusty, bram, sigh, rule, fell])
        self.assertIn("(Member sk_hinge_1 hinge)", told)
        self.assertIn("(Implication (Member sk_hinge_1 rusty) (And (Member sk_sigh_1 sigh) (Agent sk_sigh_1 sk_bram_1)))", told)
        it = {"t": "mention", "id": "p1", "word": "it"}
        link = {"t": "coref", "id": "k1", "mention": "@p1", "antecedent": "@x1", "certainty": "certain"}
        linked = atoms([hinge, rusty, bram, it, link, {**grease, "patient": "@p1"}, rule])
        self.assertEqual(linked[:3], ["(Member sk_hinge_1 hinge)", '(Name sk_bram_1 "Bram")', "(Coref sk_it_1 sk_hinge_1)"])
        self.assertEqual(linked[3], "(Implication (Member sk_hinge_1 rusty) (And (Member sk_grease_1 grease) (Agent sk_grease_1 sk_bram_1) "
                                    "(Patient sk_grease_1 sk_it_1)))")

    def test_a_noun_before_a_noun_narrows_the_class_and_keeps_its_head(self):
        """A noun, a name or a year before the head narrows the head's class — (Narrow pilot (Mod
        harbour)), a name as its symbol, a year by its description — and a predicated class keeps its
        head beside it (a harbour pilot is a pilot), under the clause's tense; a class a rule or a
        class statement is ABOUT is the narrowed class alone; two modifiers sit in a fixed order."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "m", "instances": insts}, CATALOG)["statements"])
        pilot = "(Narrow pilot (Mod harbour))"
        was = atoms([{"t": "named-entity", "id": "n1", "name": "Bram"},
                     {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "pilot", "form": "noun", "tense": "past",
                      "mods": ["harbour"]}])
        self.assertIn(f"(Past (Member sk_bram_1 {pilot}))", was)
        self.assertIn("(Past (Member sk_bram_1 pilot))", was)                  # the head beside, under the same tense
        named = atoms([{"t": "named-entity", "id": "n1", "name": "Calderwick"},
                       {"t": "time", "id": "t1", "century": 18},
                       {"t": "witness", "id": "x1", "class": "quilt", "mods": ["@n1", "@t1", "wool"]}])
        self.assertIn("(Member sk_quilt_1 (Narrow quilt (And (Mod (Century 18)) (Mod sk_calderwick_1) (Mod wool))))", named)
        self.assertIn("(Member sk_quilt_1 quilt)", named)
        rule = atoms([{"t": "range", "id": "q1", "class": "pilot", "mods": ["harbour"]},
                      {"t": "copular", "id": "c1", "subject": "@q1", "predicate": "careful", "form": "adjective", "tense": "present"},
                      {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@c1"]}])
        self.assertIn(f"(Implication (Member $x {pilot}) (Member $x careful))", rule)    # about harbour pilots only
        cls = atoms([{"t": "class-statement", "id": "c1", "subject": "cat", "subject_mods": ["farm"], "predicate": "dog",
                      "predicate_mods": ["herding"], "form": "noun", "definitional": True, "tense": "present"}])
        self.assertEqual(sorted(cls), ["(Inheritance (Narrow cat (Mod farm)) (Narrow dog (Mod herding)))",
                                       "(Inheritance (Narrow cat (Mod farm)) dog)"])  # never the plain cat
        under = atoms([{"t": "named-entity", "id": "n1", "name": "Ines"}, {"t": "witness", "id": "x1", "class": "net", "mods": ["fishing"]},
                       {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past"},
                       {"t": "negation", "id": "s1", "over": ["@v1"]}])
        self.assertTrue(any("(Member sk_net_1 (Narrow net (Mod fishing)))" in a and a.startswith("(Not") for a in under))
        for bad, why in [([{"t": "witness", "id": "x1", "class": "net", "mods": ["@x2"]},
                           {"t": "witness", "id": "x2", "class": "boat"}], "a noun is its lemma"),
                         ([{"t": "named-entity", "id": "n1", "name": "Bram", "mods": ["harbour"]}], "which is empty"),
                         ([{"t": "time", "id": "t1", "deictic": "yesterday"},
                           {"t": "witness", "id": "x1", "class": "paper", "mods": ["@t1"]}], "a time with no")]:
            with self.assertRaises(E.EmitError) as cm:
                E.emit({"id": "bad", "instances": bad}, CATALOG)
            self.assertTrue(any(why in p for p in cm.exception.args[0]), cm.exception.args[0])

    def test_a_modified_class_noun_narrows_the_comparison_class(self):
        """The witness's mods narrow a superlative's comparison class with its other restrictions
        — the rule shows them through the member's own narrowed class —; a class narrowed by its
        nouns alone is the comparison class itself: no rule, no stated membership beyond the
        noun's own; the predicative form's mods do the same, its membership with the head."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "s", "instances": insts}, CATALOG)["statements"])
        both = atoms([{"t": "named-entity", "id": "n1", "name": "Lamine"},
                      {"t": "witness", "id": "x1", "class": "record", "possessor": "@n1", "mods": ["jazz"]},
                      {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "record", "class": "record", "kind": "ordinal", "rank": 2}])
        cls = "(Narrow record (And (Mod jazz) (Possession sk_lamine_1)))"
        self.assertIn(f"(Ordinal sk_record_1 2 {cls} {cls})", both)
        self.assertIn(f"(Implication (And (Member $y (Narrow record (Mod jazz))) (Possession $y sk_lamine_1)) (Member $y {cls}))", both)
        alone = atoms([{"t": "named-entity", "id": "n1", "name": "The Gull"},
                       {"t": "superlative", "id": "s1", "subject": "@n1", "scale": "old", "class": "boat", "mods": ["fishing"],
                        "kind": "most", "predicative": True, "tense": "present"}])
        self.assertEqual(sorted(alone), sorted(['(Name sk_the_gull_1 "The Gull")', "(Most old sk_the_gull_1 (Narrow boat (Mod fishing)))",
                                                "(Member sk_the_gull_1 boat)", "(Member sk_the_gull_1 (Narrow boat (Mod fishing)))"]))

    def test_a_predicated_superlative_is_not_narrowed_by_its_subjects_own_phrase(self):
        """Predicated of its subject, a superlative compares within the class its own phrase states: the
        subject's adjectives and possessor say which thing is compared (Bram's town is the largest walled
        town: among walled towns, not among Bram's); the phrase that holds the superlative still narrows
        by its own (the tallest eastern loom)."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "s", "instances": insts}, CATALOG)["statements"])
        town = atoms([{"t": "named-entity", "id": "n1", "name": "Bram"},
                      {"t": "witness", "id": "x1", "class": "town", "possessor": "@n1"},
                      {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "large", "class": "town", "props": ["walled"],
                       "kind": "most", "predicative": True, "tense": "present"}])
        self.assertIn("(Most large sk_town_1 (Narrow town (Member walled)))", town)
        self.assertFalse(any("Most" in a and "Possession" in a for a in town))
        self.assertIn("(Possession sk_town_1 sk_bram_1)", town)               # the subject keeps what its phrase says of it
        loom = [{"t": "witness", "id": "x1", "class": "loom", "props": ["eastern"], "definite": True}]
        said = atoms(loom + [{"t": "superlative", "id": "s1", "subject": "@x1", "scale": "old", "class": "loom", "kind": "most",
                              "predicative": True, "tense": "present"}])
        self.assertIn("(Most old sk_loom_1 loom)", said)                       # the eastern loom is the oldest: of the looms
        held = atoms(loom + [{"t": "superlative", "id": "s1", "subject": "@x1", "scale": "tall", "class": "loom", "kind": "most"}])
        self.assertIn("(Most tall sk_loom_1 (Narrow loom (Member eastern)))", held)   # the tallest eastern loom: of the eastern ones

    def test_a_statement_already_written_is_not_written_under_a_second_name(self):
        """What a noun phrase and a predicate both state of one thing is one statement (Bram's town is the
        largest walled town: a town once, named after the noun phrase); stated again at another truth value
        it is another claim and stays; the names of the statements that follow do not skip a number."""
        def named(insts):
            return {d["name"]: d["term"] for d in E.emit({"id": "s", "instances": insts}, CATALOG)["detail"]}
        town = [{"t": "named-entity", "id": "n1", "name": "Bram"}, {"t": "witness", "id": "x1", "class": "town", "possessor": "@n1"}]
        most = named(town + [{"t": "superlative", "id": "s1", "subject": "@x1", "scale": "large", "class": "town", "props": ["walled"],
                              "kind": "most", "predicative": True, "tense": "present"}])
        self.assertEqual([n for n, t in most.items() if t == "(Member sk_town_1 town)"], ["x1_member"])
        self.assertEqual(most["s1_member"], "(Member sk_town_1 (Narrow town (Member walled)))")   # the next one takes the free name
        loom = named([{"t": "witness", "id": "x1", "class": "loom", "props": ["eastern"], "definite": True},
                      {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "old", "class": "loom", "kind": "most",
                       "predicative": True, "tense": "present"}])
        self.assertEqual(sum(t == "(Member sk_loom_1 loom)" for t in loom.values()), 1)       # the subject's own noun as the class
        out = E.emit({"id": "h", "instances": town + [
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "town", "form": "noun", "tense": "present"},
            {"t": "hedge", "id": "s1", "over": ["@c1"], "word": "probably"}]}, CATALOG)["statements"]
        said = [s for s in out if "(Member sk_town_1 town)" in s]
        self.assertEqual(len(said), 2, out)                                                   # stated, and hedged: two claims
        self.assertEqual(len({s.split(") (STV")[1] for s in said}), 2, said)

    def test_a_kind_word_is_the_class_s_membership_and_between_takes_two(self):
        """A kind-of phrase states the kind a property of the class as a whole and the class a
        subclass of the of-phrase's class (kind, type and sort state no kind); a bare-lemma object's adjectives and nouns
        narrow it, its head beside; Between takes its second object only with that head; a second
        object on another head is refused."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "k", "instances": insts}, CATALOG)["statements"])
        self.assertEqual(sorted(atoms([{"t": "class-statement", "id": "c1", "subject": "kestrel", "predicate": "falcon", "kind": "species",
                                        "form": "noun", "definitional": True, "tense": "past"}])),
                         ["(Past (ClassProperty kestrel species))", "(Past (Inheritance kestrel falcon))"])
        self.assertEqual(atoms([{"t": "class-statement", "id": "c1", "subject": "ristretto", "predicate": "espresso", "kind": "kind",
                                 "form": "noun", "definitional": True, "tense": "present"}]), ["(Inheritance ristretto espresso)"])
        of = atoms([{"t": "named-entity", "id": "n1", "name": "Velloria"},
                    {"t": "postmodifier", "id": "a1", "noun": "@n1", "head": "Of", "object": "fern", "object_props": ["tall"], "object_mods": ["tree"]}])
        self.assertIn("(Of sk_velloria_1 (Narrow fern (And (Member tall) (Mod tree))))", of)
        self.assertIn("(Of sk_velloria_1 fern)", of)
        two = atoms([{"t": "named-entity", "id": "n1", "name": "Ines"}, {"t": "named-entity", "id": "n2", "name": "Corvin"},
                     {"t": "witness", "id": "x1", "class": "quarrel", "definite": True},
                     {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "Between", "object": "@n1", "object2": "@n2"}])
        self.assertIn("(Between sk_quarrel_1 sk_ines_1 sk_corvin_1)", two)
        one = atoms([{"t": "group", "id": "g1", "class": "pillow", "definite": True}, {"t": "witness", "id": "x1", "class": "cat", "definite": True},
                     {"t": "activity", "id": "v1", "verb": "sleep", "actor": "@x1", "tense": "past"},
                     {"t": "location", "id": "l1", "event": "@v1", "place": "@g1", "head": "Between", "preposition": "between"}])
        self.assertIn("(Between sk_sleep_1 sk_group_1)", one)                   # one object: the two-place form
        for bad, why in [([{"t": "named-entity", "id": "n1", "name": "Ines"}, {"t": "named-entity", "id": "n2", "name": "Corvin"},
                           {"t": "witness", "id": "x1", "class": "letter"},
                           {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "From", "object": "@n1", "object2": "@n2"}], "only when"),
                         ([{"t": "named-entity", "id": "n1", "name": "Ines"}, {"t": "witness", "id": "x1", "class": "letter"},
                           {"t": "postmodifier", "id": "a1", "noun": "@x1", "head": "From", "object": "@n1", "object_mods": ["harbour"]}],
                          "a referent's words go on its own instance")]:
            with self.assertRaises(E.EmitError) as cm:
                E.emit({"id": "bad", "instances": bad}, CATALOG)
            self.assertTrue(any(why in p for p in cm.exception.args[0]), cm.exception.args[0])

    def test_a_week_and_a_bounded_count(self):
        """A numbered week is a field of the time with its own granularity (a week, not a year,
        even beside a year); a bound or a range on a group's size is CardinalityAtLeast / AtMost."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "w", "instances": insts}, CATALOG)["statements"])
        wk = atoms([{"t": "time", "id": "t1", "year": 2009, "week": 16}])
        self.assertEqual(sorted(wk), ["(Member sk_time_1 week)", "(Week sk_time_1 16)", "(Year sk_time_1 2009)"])
        g = atoms([{"t": "group", "id": "g1", "class": "pilgrim", "count_min": 300, "count_max": 400}])
        self.assertEqual(sorted(g), ["(CardinalityAtLeast sk_group_1 300)", "(CardinalityAtMost sk_group_1 400)", "(GroupOf sk_group_1 pilgrim)"])

    def test_former_a_particle_and_a_weekday_this_week(self):
        """Former: the class in the past (its head beside) and not now (the noun's own class only:
        a former harbour pilot may still pilot elsewhere); a particle is an atom on the clause's event;
        this / last / next with a weekday is the week offset from the reference time."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "f", "instances": insts}, CATALOG)["statements"])
        hp = "(Narrow pilot (Mod harbour))"
        f = atoms([{"t": "named-entity", "id": "n1", "name": "Bram"},
                   {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "pilot", "form": "noun", "tense": "present",
                    "mods": ["harbour"], "former": True}])
        self.assertEqual(sorted(a for a in f if not a.startswith("(Name")),
                         sorted([f"(Past (Member sk_bram_1 {hp}))", "(Past (Member sk_bram_1 pilot))", f"(Not (Member sk_bram_1 {hp}))"]))
        p = atoms([{"t": "named-entity", "id": "n1", "name": "Bram"},
                   {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@n1", "tense": "past"},
                   {"t": "particle", "id": "p1", "event": "@v1", "head": "Again"}])
        self.assertIn("(Again sk_laugh_1)", p)
        w = atoms([{"t": "time", "id": "t1", "weekday": "friday", "relative": "last", "anchor": "@now"}])
        self.assertIn("(BeforeBy sk_time_1 sk_now_1 1 week)", w)
        self.assertIn("(Weekday sk_time_1 friday)", w)

    def test_former_on_a_group(self):
        """Former on a plural noun: the group's class in the past (its head beside) and not now (the noun's own
        class only), as for a witness; a group without it emits what it did."""
        def atoms(insts):
            return atoms_of(E.emit({"id": "f", "instances": insts}, CATALOG)["statements"])
        hp = "(Narrow pilot (Mod harbour))"
        f = atoms([{"t": "group", "id": "g1", "class": "pilot", "mods": ["harbour"], "count": 3, "former": True}])
        self.assertEqual(sorted(f), sorted([f"(Past (GroupOf sk_group_1 {hp}))", "(Past (GroupOf sk_group_1 pilot))",
                                            f"(Not (GroupOf sk_group_1 {hp}))", "(Cardinality sk_group_1 3)"]))
        g = atoms([{"t": "group", "id": "g1", "class": "pilot", "mods": ["harbour"], "count": 3}])
        self.assertEqual(sorted(g), sorted([f"(GroupOf sk_group_1 {hp})", "(GroupOf sk_group_1 pilot)", "(Cardinality sk_group_1 3)"]))

    def test_a_direction_from_a_landmark(self):
        """DirectionFrom takes the compass word as its third argument; the word is refused on any
        other head."""
        out = atoms_of(E.emit({"id": "d", "instances": [
            {"t": "witness", "id": "x1", "class": "well", "definite": True}, {"t": "witness", "id": "x2", "class": "barn", "definite": True},
            {"t": "locative", "id": "l1", "thing": "@x1", "place": "@x2", "head": "DirectionFrom", "direction": "west",
             "preposition": "west of", "tense": "past"}]}, CATALOG)["statements"])
        self.assertIn("(Past (DirectionFrom sk_well_1 sk_barn_1 west))", out)
        with self.assertRaises(E.EmitError) as cm:
            E.emit({"id": "bad", "instances": [
                {"t": "witness", "id": "x1", "class": "well"}, {"t": "witness", "id": "x2", "class": "barn"},
                {"t": "locative", "id": "l1", "thing": "@x1", "place": "@x2", "head": "Near", "direction": "west",
                 "preposition": "near", "tense": "present"}]}, CATALOG)
        self.assertTrue(any("only when" in p for p in cm.exception.args[0]))

    def test_an_adjective_narrows_its_noun_and_derives_the_plain_one(self):
        """An adjective on a class noun states the narrowed class, one per modifier and all of them
        together; the plain adjective is a ground implication at 0.9 / 0.7, written only beside a
        stated fact (none inside a negation); a generic's adjective narrows its premise, one premise
        per modifier."""
        out = E.emit({"id": "a", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Bram"},
            {"t": "copular", "id": "c1", "subject": "@n1", "predicate": "pilot", "form": "noun", "tense": "present",
             "props": ["skilled"], "mods": ["harbour"]}]}, CATALOG)["statements"]
        atoms = atoms_of(out)
        for a in ["(Member sk_bram_1 pilot)", "(Member sk_bram_1 (Narrow pilot (Member skilled)))",
                  "(Member sk_bram_1 (Narrow pilot (Mod harbour)))",
                  "(Member sk_bram_1 (Narrow pilot (And (Member skilled) (Mod harbour))))"]:
            self.assertIn(a, atoms)
        self.assertNotIn("(Member sk_bram_1 skilled)", atoms)                 # no plain fact
        self.assertTrue(any("(Implication (Member sk_bram_1 (Narrow pilot (Member skilled))) (Member sk_bram_1 skilled)) (STV 0.9 0.7)" in s
                            for s in out))
        neg = atoms_of(E.emit({"id": "n", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Ines"}, {"t": "witness", "id": "x1", "class": "chair", "props": ["old"]},
            {"t": "acquisition", "id": "e1", "verb": "buy", "acquirer": "@n1", "object": "@x1", "tense": "past"},
            {"t": "negation", "id": "s1", "over": ["@e1"]}]}, CATALOG)["statements"])
        self.assertFalse(any("Implication" in a for a in neg))                # no derivation from a negated phrase
        rule = atoms_of(E.emit({"id": "g", "instances": [
            {"t": "range", "id": "q1", "class": "heron", "props": ["adult"], "mods": ["marsh"]},
            {"t": "activity", "id": "v1", "verb": "fish", "actor": "@q1", "tense": "present"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"]}]}, CATALOG)["statements"])
        self.assertTrue(any(a.startswith("(Implication (And (Member $x (Narrow heron (Member adult))) (Member $x (Narrow heron (Mod marsh))))")
                            for a in rule), rule)

    def test_a_referent_owned_by_a_rules_range_lives_inside_the_rule(self):
        """Her hair, of no woman: a referent tied to a rule's range — by a part-whole outside the rule, by its own
        possessor, by a kinship state — is a function of the range inside the rule, described in the consequent
        as an indefinite is, and the tie follows it; nothing outside the rule holds the range's variable."""
        def emit(insts):
            return atoms_of(E.emit({"id": "t", "instances": insts}, CATALOG)["statements"])

        def rule(atoms):
            return next(a for a in atoms if a.startswith("(Implication (Member $"))

        heron = {"t": "range", "id": "q1", "class": "heron", "quantifier": "no"}
        preen = {"t": "activity", "id": "e1", "verb": "preen", "actor": "@q1", "patient": "@x1", "tense": "present", "aspect": "progressive"}
        over = {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"]}
        # "No heron is preening its wing": the wing is definite, a part-whole ties it to the range
        atoms = emit([heron, {"t": "witness", "id": "x1", "class": "wing", "definite": True},
                      {"t": "part-whole", "id": "w1", "part": "@x1", "whole": "@q1", "word": "its", "tense": "present"}, preen, over])
        self.assertEqual(atoms, ["(Implication (Member $x heron) (And (Member (sk_preen $x) preen) (Agent (sk_preen $x) $x) "
                                 "(Patient (sk_preen $x) (sk_wing $x)) (Ongoing (sk_preen $x)) (Member (sk_wing $x) wing) (PartOf (sk_wing $x) $x)))"])
        # "Every heron preens its wing", the wing possessed by the range: the same, through the witness's own slot
        every = emit([dict(heron, quantifier="every"), {"t": "witness", "id": "x1", "class": "wing", "possessor": "@q1"},
                      dict(preen, aspect="simple"), over])
        self.assertEqual(len(every), 1)
        self.assertIn("(Member (sk_wing $x) wing) (Possession (sk_wing $x) $x)", every[0])
        # a wing that is somebody's by name stays where it was: nothing depends on the range
        named = emit([heron, {"t": "named-entity", "id": "n1", "name": "Yusra"}, {"t": "witness", "id": "x1", "class": "wing", "definite": True},
                      {"t": "part-whole", "id": "w1", "part": "@x1", "whole": "@n1", "word": "her", "tense": "present"}, preen, over])
        self.assertIn("(PartOf sk_wing_1 sk_yusra_1)", named)
        self.assertIn("(Patient (sk_preen $x) sk_wing_1)", rule(named))
        # "No ferret plays with its mother": the mother and the state of being it are two functions, not one
        mother = emit([{"t": "range", "id": "q1", "class": "ferret", "quantifier": "no"}, {"t": "witness", "id": "x2", "class": "mother"},
                       {"t": "stative-relation", "id": "p1", "relation": "mother", "subject": "@x2", "object": "@q1", "tense": "present"},
                       {"t": "activity", "id": "e1", "verb": "play", "actor": "@q1", "tense": "present"},
                       {"t": "oblique", "id": "a1", "event": "@e1", "head": "With", "object": "@x2"}, over])
        self.assertEqual(len(mother), 1)
        self.assertIn("(With (sk_play $x) (sk_mother $x))", mother[0])
        self.assertIn("(Bearer (sk_mother_2 $x) (sk_mother $x)) (Theme (sk_mother_2 $x) $x)", mother[0])
        # "No heron is flapping its wings": the distribution over the wings lives where the wings live
        wings = emit([heron, {"t": "group", "id": "g1", "class": "wing", "possessor": "@q1"}, dict(preen, verb="flap", patient="@g1"),
                      {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@e1"]}, over])
        self.assertEqual(len(wings), 1)
        self.assertIn("(Implication (PartOf $x (sk_group $y)) (And (Member (sk_flap $y $x) flap) (Agent (sk_flap $y $x) $y) (Patient (sk_flap $y $x) $x)", wings[0])
        self.assertIn("(Possession (sk_group $y) $y)", wings[0])

    def test_two_things_of_one_stem_under_one_rule_stay_two(self):
        """No weaver wears a hat and wears a scarf: two wearings inside the rule are two functions of the range."""
        atoms = atoms_of(E.emit({"id": "t", "instances": [
            {"t": "range", "id": "q1", "class": "weaver", "quantifier": "no"},
            {"t": "witness", "id": "x1", "class": "hat"}, {"t": "witness", "id": "x2", "class": "scarf"},
            {"t": "activity", "id": "e1", "verb": "wear", "actor": "@q1", "patient": "@x1", "tense": "present"},
            {"t": "activity", "id": "e2", "verb": "wear", "actor": "@q1", "patient": "@x2", "tense": "present"},
            {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1", "@e2"]}]}, CATALOG)["statements"])
        self.assertIn("(Patient (sk_wear $x) (sk_hat $x))", atoms[0])
        self.assertIn("(Patient (sk_wear_2 $x) (sk_scarf $x))", atoms[0])

    def test_the_preposition_past_is_not_the_tense(self):
        """Teodor walked past the mill: the parser writes the preposition as its head, Past; the atom's head is
        PastPlace, and Past stays the tense tag alone."""
        atoms = atoms_of(E.emit({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "witness", "id": "x1", "class": "mill", "definite": True},
            {"t": "activity", "id": "e1", "verb": "walk", "actor": "@n1", "tense": "past"},
            {"t": "oblique", "id": "a1", "event": "@e1", "head": "Past", "object": "@x1"}]}, CATALOG)["statements"])
        self.assertIn("(PastPlace sk_walk_1 sk_mill_1)", atoms)
        self.assertIn("(Past sk_walk_1)", atoms)
        self.assertFalse(any(a.startswith("(Past sk_walk_1 ") for a in atoms))

    def test_malformed_instances_are_refused(self):
        bad = [{"t": "transfer", "id": "e1", "verb": "give", "giver": "@n9", "object": "x", "tense": "past"}]
        with self.assertRaises(E.EmitError) as cm:
            E.emit({"id": "bad", "instances": bad}, CATALOG)
        self.assertTrue(any("unknown instance @n9" in p for p in cm.exception.args[0]))
        bad2 = [{"t": "transfer", "id": "e1", "verb": "give", "giver": "bob", "object": "x", "tense": "sometime"}]
        with self.assertRaises(E.EmitError):
            E.emit({"id": "bad2", "instances": bad2}, CATALOG)


def _stated(instances) -> dict:
    return E.emit({"id": "a", "instances": instances}, CATALOG)


class Alternatives(unittest.TestCase):
    """A refs slot of alternatives (the alternative template's ``options``): one term each; one predication but for
    one participant is one event, its shared atoms stated once; or the attachments of one head."""
    SWEEP = [{"t": "named-entity", "id": "n1", "name": "Ines"}, {"t": "named-entity", "id": "n2", "name": "Wren"},
             {"t": "witness", "id": "x1", "class": "yard", "definite": True},
             {"t": "activity", "id": "v1", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "future"},
             {"t": "activity", "id": "v2", "verb": "sweep", "actor": "@n2", "patient": "@x1", "tense": "future"},
             {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]

    def test_one_predication_but_for_one_participant_is_one_event_and_the_or_holds_what_differs(self):
        res = _stated(self.SWEEP)                                 # Either Ines or Wren will sweep the yard.
        self.assertEqual(atoms_of(res["statements"])[3:], [
            "(Member sk_sweep_1 sweep)", "(Patient sk_sweep_1 sk_yard_1)", "(Future sk_sweep_1)",
            "(Or (Agent sk_sweep_1 sk_ines_1) (Agent sk_sweep_1 sk_wren_1))"])
        self.assertEqual([r["name"] for r in res["records"]][3:], ["s1_member", "s1_patient", "s1_future", "s1_or"])
        self.assertEqual({r["truth"][0] for r in res["records"]}, {1.0})
        self.assertEqual((res["unstated"], res["holds"]["s1_or"], res["holds"]["s1_member"]), ([], ["v1", "v2"], ["v1", "v2"]))
        self.assertNotIn("sk_sweep_2", json.dumps(res["types"]))  # no second event was minted …
        later = self.SWEEP + [{"t": "named-entity", "id": "n3", "name": "Bram"},
                              {"t": "activity", "id": "v3", "verb": "sweep", "actor": "@n3", "tense": "past"}]
        self.assertIn("(Agent sk_sweep_2 sk_bram_1)", atoms_of(_stated(later)["statements"]))   # … so the next one is the second

    def test_three_alternatives_are_three_parts_of_one_or(self):
        three = self.SWEEP[:5] + [{"t": "named-entity", "id": "n3", "name": "Bram"},
                                  {"t": "activity", "id": "v3", "verb": "sweep", "actor": "@n3", "patient": "@x1", "tense": "future"},
                                  {"t": "alternative", "id": "s1", "options": ["@v1", "@v2", "@v3"]}]
        self.assertIn("(Or (Agent sk_sweep_1 sk_ines_1) (Agent sk_sweep_1 sk_wren_1) (Agent sk_sweep_1 sk_bram_1))",
                      atoms_of(_stated(three)["statements"]))

    def test_other_clauses_stay_whole_and_neither_is_stated_on_its_own(self):
        hum = [{"t": "named-entity", "id": "n1", "name": "Bram"}, {"t": "named-entity", "id": "n2", "name": "Ilse"},
               {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "past"},
               {"t": "activity", "id": "v2", "verb": "hum", "actor": "@n2", "tense": "past"},
               {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]
        self.assertEqual(atoms_of(_stated(hum)["statements"])[2:], [
            "(Or (And (Member sk_whistle_1 whistle) (Agent sk_whistle_1 sk_bram_1) (Past sk_whistle_1)) "
            "(And (Member sk_hum_1 hum) (Agent sk_hum_1 sk_ilse_1) (Past sk_hum_1)))"])

    def test_an_indefinite_that_one_alternative_alone_mentions_is_stated_inside_it(self):
        rinse = [{"t": "named-entity", "id": "n1", "name": "Teodor"},
                 {"t": "witness", "id": "x1", "class": "pan"}, {"t": "witness", "id": "x2", "class": "pot"},
                 {"t": "activity", "id": "v1", "verb": "rinse", "actor": "@n1", "patient": "@x1", "tense": "past"},
                 {"t": "activity", "id": "v2", "verb": "rinse", "actor": "@n1", "patient": "@x2", "tense": "past"},
                 {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]
        atoms = atoms_of(_stated(rinse)["statements"])
        self.assertEqual(atoms[1:], ["(Member sk_rinse_1 rinse)", "(Agent sk_rinse_1 sk_teodor_1)", "(Past sk_rinse_1)",
                                     "(Or (And (Patient sk_rinse_1 sk_pan_1) (Member sk_pan_1 pan)) (And (Patient sk_rinse_1 sk_pot_1) (Member sk_pot_1 pot)))"])

    WAIT = [{"t": "named-entity", "id": "n1", "name": "Corvin"},
            {"t": "witness", "id": "x1", "class": "loft"}, {"t": "witness", "id": "x2", "class": "cellar"},
            {"t": "activity", "id": "v1", "verb": "wait", "actor": "@n1", "tense": "past"},
            {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"},
            {"t": "location", "id": "l2", "event": "@v1", "place": "@x2", "head": "Location", "preposition": "in"},
            {"t": "alternative", "id": "s1", "options": ["@l1", "@l2"]}]

    def test_the_attachments_of_one_head_as_alternatives_leave_the_head_as_it_is(self):
        res = _stated(self.WAIT)                                  # Corvin waited in a loft or in a cellar.
        self.assertEqual(atoms_of(res["statements"])[1:], [
            "(Member sk_wait_1 wait)", "(Agent sk_wait_1 sk_corvin_1)", "(Past sk_wait_1)",
            "(Or (And (Location sk_wait_1 sk_loft_1) (Member sk_loft_1 loft)) (And (Location sk_wait_1 sk_cellar_1) (Member sk_cellar_1 cellar)))"])
        self.assertEqual([r["name"] for r in res["records"]][1:], ["v1_member", "v1_agent", "v1_past", "s1_or"])
        self.assertEqual(res["unstated"], [])

    def test_the_same_sentence_written_as_two_clauses_states_the_same(self):
        twice = [dict(x) for x in self.WAIT[:4]] + [
            {"t": "activity", "id": "v2", "verb": "wait", "actor": "@n1", "tense": "past"},
            {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"},
            {"t": "location", "id": "l2", "event": "@v2", "place": "@x2", "head": "Location", "preposition": "in"},
            {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]
        self.assertEqual(atoms_of(_stated(twice)["statements"]), atoms_of(_stated(self.WAIT)["statements"]))

    def test_an_alternative_under_a_denial_a_report_and_a_rule_is_sealed_with_what_it_shares(self):
        greet = [{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "named-entity", "id": "n2", "name": "Yusra"},
                 {"t": "named-entity", "id": "n3", "name": "Lamine"},
                 {"t": "activity", "id": "v1", "verb": "greet", "actor": "@n1", "patient": "@n2", "tense": "past"},
                 {"t": "activity", "id": "v2", "verb": "greet", "actor": "@n1", "patient": "@n3", "tense": "past"},
                 {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]
        inside = "(And (Member sk_greet_1 greet) (Agent sk_greet_1 sk_teodor_1) (Past sk_greet_1) " \
                 "(Or (Patient sk_greet_1 sk_yusra_1) (Patient sk_greet_1 sk_lamine_1)))"
        denied = atoms_of(_stated(greet + [{"t": "negation", "id": "s2", "over": ["@s1"]}])["statements"])
        self.assertEqual(denied[3:], [f"(Not {inside})"])         # neither: nothing of the greeting is stated outside the denial
        said = greet + [{"t": "named-entity", "id": "n4", "name": "Ottoline"},
                        {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n4", "content": ["@s1"], "factive": False, "tense": "past"}]
        self.assertIn(f"(Theme sk_say_1 {inside})", atoms_of(_stated(said)["statements"]))
        nobody = [{"t": "range", "id": "q1", "class": "person", "quantifier": "no"},
                  {"t": "witness", "id": "x1", "class": "pan"}, {"t": "witness", "id": "x2", "class": "pot"},
                  {"t": "activity", "id": "v1", "verb": "rinse", "actor": "@q1", "patient": "@x1", "tense": "past"},
                  {"t": "activity", "id": "v2", "verb": "rinse", "actor": "@q1", "patient": "@x2", "tense": "past"},
                  {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]},
                  {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@s1"]}]
        res = _stated(nobody)                                     # one event per member, the same function in both alternatives
        self.assertEqual(atoms_of(res["statements"]), [
            "(Implication (Member $x person) (And (Member (sk_rinse $x) rinse) (Agent (sk_rinse $x) $x) (Past (sk_rinse $x)) "
            "(Or (And (Patient (sk_rinse $x) (sk_pan $x)) (Member (sk_pan $x) pan)) (And (Patient (sk_rinse $x) (sk_pot $x)) (Member (sk_pot $x) pot)))))"])
        self.assertEqual(res["records"][0]["truth"][0], 0.0)

    def test_a_scope_over_the_alternative_puts_its_own_atoms_with_what_is_shared_or_with_the_first(self):
        chime = [dict(x) for x in self.SWEEP[:5]] + [{"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]},
                                  {"t": "range", "id": "q1", "class": "morning", "quantifier": "every"},
                                  {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@s1"], "every": 1, "word": "every morning"}]
        for i in chime[3:5]:
            i["tense"] = "present"                              # Ines or Wren sweeps the yard every morning.
        self.assertEqual(atoms_of(_stated(chime)["statements"])[3:], [
            "(Implication (Member $x morning) (And (Member (sk_sweep $x) sweep) (Patient (sk_sweep $x) sk_yard_1) (Time (sk_sweep $x) $x) "
            "(Or (Agent (sk_sweep $x) sk_ines_1) (Agent (sk_sweep $x) sk_wren_1))))"])   # one event each morning: its time is shared
        hum = [{"t": "named-entity", "id": "n1", "name": "Bram"},
               {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "present"},
               {"t": "activity", "id": "v2", "verb": "hum", "actor": "@n1", "tense": "present"},
               {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]},
               {"t": "range", "id": "q1", "class": "occasion"},
               {"t": "frequency", "id": "f1", "occasion": ["@q1"], "over": ["@s1"], "level": "often", "word": "often"}]
        self.assertEqual(atoms_of(_stated(hum)["statements"])[1:], [    # two events: the time is written once, with the first — never lost
            "(Implication (Member $x occasion) (Or (And (Member (sk_whistle $x) whistle) (Agent (sk_whistle $x) sk_bram_1) (Time (sk_whistle $x) $x)) "
            "(And (Member (sk_hum $x) hum) (Agent (sk_hum $x) sk_bram_1))))"])

    def test_two_properties_of_one_thing_are_two_copulars(self):
        pail = [{"t": "witness", "id": "x1", "class": "pail", "definite": True},
                {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "dented", "form": "adjective", "tense": "present"},
                {"t": "copular", "id": "c2", "subject": "@x1", "predicate": "rusted", "form": "adjective", "tense": "present"},
                {"t": "alternative", "id": "s1", "options": ["@c1", "@c2"]}]
        self.assertEqual(atoms_of(_stated(pail)["statements"]), ["(Member sk_pail_1 pail)", "(Or (Member sk_pail_1 dented) (Member sk_pail_1 rusted))"])

    def test_alternatives_that_are_not_alternatives_are_refused_with_the_reason(self):
        def why(instances):
            with self.assertRaises(E.EmitError) as cm:
                _stated(instances)
            return " | ".join(cm.exception.args[0])
        base = self.SWEEP[:5]
        self.assertIn("lists one alternative", why(base + [{"t": "alternative", "id": "s1", "options": ["@v1"]}]))
        self.assertIn("the same instance twice", why(base + [{"t": "alternative", "id": "s1", "options": ["@v1", "@v1"]}]))
        same = base[:4] + [{"t": "activity", "id": "v2", "verb": "sweep", "actor": "@n1", "patient": "@x1", "tense": "future"},
                           {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]
        self.assertIn("which say the same", why(same))
        both = base + [{"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}, {"t": "negation", "id": "s2", "over": ["@v1", "@v2"]}]
        self.assertIn("which negation @s2 lists too", why(both))
        unknown = base[:3] + [{"t": "zorp", "id": "v1"}, {"t": "zorp", "id": "v2"}, {"t": "alternative", "id": "s1", "options": ["@v1", "@v2"]}]
        self.assertIn("unknown template", why(unknown))             # two options of a template nobody knows: refused, never a crash
        mixed = [dict(x) for x in self.WAIT[:6]] + [{"t": "alternative", "id": "s1", "options": ["@l1", "@v1"]}]
        self.assertIn("the attachments of ONE head", why(mixed))
        two_heads = [dict(x) for x in self.WAIT[:5]] + [
            {"t": "activity", "id": "v2", "verb": "nap", "actor": "@n1", "tense": "past"},
            {"t": "location", "id": "l2", "event": "@v2", "place": "@x2", "head": "Location", "preposition": "in"},
            {"t": "alternative", "id": "s1", "options": ["@l1", "@l2"]}]
        self.assertIn("the attachments of ONE head", why(two_heads))

    def test_the_catalog_check_holds_the_two_parts_to_a_slot_of_alternatives(self):
        t = json.loads(json.dumps(CATALOG["alternative"]))
        self.assertEqual(CAT.check_template(t, "catalog/alternative.yaml"), [])
        t["slots"]["options"].pop("alternatives")
        problems = " | ".join(CAT.check_template(t, "catalog/alternative.yaml"))
        self.assertIn("{options|shared} needs the slot's alternatives: true", problems)
        self.assertIn("{options|apart} needs the slot's alternatives: true", problems)
        t = json.loads(json.dumps(CATALOG["alternative"]))
        t["emits"] = [{"atom": "{options|shared}"}, {"atom": "(Or {options|apart})", "each": "options"}]
        problems = " | ".join(CAT.check_template(t, "catalog/alternative.yaml"))
        self.assertIn("it needs each: options", problems)
        self.assertIn("not under each: options", problems)


class TakingBack(unittest.TestCase):
    """A refs slot that takes back (the revision template's ``target``): while it holds what it names, the claim is
    stated nowhere else — inside the instance's own shape (a denial) or in no statement at all."""
    SOLD = [{"t": "named-entity", "id": "n1", "name": "Lamine"}, {"t": "witness", "id": "x1", "class": "quilt"},
            {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past"}]
    LENT = [{"t": "mention", "id": "m1", "word": "it"},
            {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain"},
            {"t": "transfer", "id": "e2", "verb": "lend", "giver": "@n1", "object": "@m1", "tense": "past"}]
    MEND = [{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "witness", "id": "x1", "class": "fence", "definite": True},
            {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past"},
            {"t": "time", "id": "t1", "event": "@v1", "weekday": "monday"}]
    REPORT = [{"t": "named-entity", "id": "n1", "name": "Wren"}, {"t": "witness", "id": "x1", "class": "well", "definite": True},
              {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "dry", "form": "adjective", "tense": "past"},
              {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n1", "content": ["@c1"], "factive": False, "tense": "past"}]

    @staticmethod
    def link(kind, target, certainty="certain", **more):
        return {"t": "revision", "id": "r9", "kind": kind, "target": ["@" + x for x in target], "certainty": certainty, **more}

    def test_a_denial_holds_the_claim_and_the_indefinite_it_introduced(self):
        res = _stated(self.SOLD + [self.link("denies", ["e1"])])       # Lamine sold a quilt. That is false.
        self.assertEqual(atoms_of(res["statements"]), [
            '(Name sk_lamine_1 "Lamine")',
            "(Not (And (Member sk_sell_1 sell) (Agent sk_sell_1 sk_lamine_1) (Theme sk_sell_1 sk_quilt_1) (Past sk_sell_1) "
            "(Member sk_quilt_1 quilt)))"])
        self.assertEqual(res["records"][1]["truth"], [1.0, 0.99])      # the denier is sure
        self.assertEqual((res["withdrawn"], res["unstated"], res["holds"]["r9_not"]), ([], [], ["e1", "x1"]))
        self.assertEqual(res["revisions"], [{"inst": "r9", "slot": "target", "names": ["e1"], "took": ["e1"], "untaken": [],
                                             "holds": ["e1", "x1"]}])

    def test_a_withdrawal_writes_nothing_from_the_claim_and_says_what_went(self):
        res = _stated(self.SOLD + [self.link("withdraws", ["e1"])])    # Lamine sold a quilt. Forget that.
        self.assertEqual(atoms_of(res["statements"]), ['(Name sk_lamine_1 "Lamine")'])
        self.assertEqual((res["withdrawn"], res["unstated"]), (["x1", "e1"], []))   # taken back: not forgotten
        self.assertEqual(res["revisions"][0]["holds"], ["e1", "x1"])

    def test_a_replacement_that_mentions_the_thing_again_keeps_the_thing(self):
        res = _stated(self.SOLD + self.LENT + [self.link("replaces", ["e1"], by=["@e2"])])   # … No, he lent it.
        got = atoms_of(res["statements"])
        self.assertIn("(Member sk_quilt_1 quilt)", got)                # the quilt is referred to: stated outside
        self.assertIn("(Theme sk_lend_1 sk_it_1)", got)
        self.assertFalse(any("sk_sell_1" in a for a in got))
        self.assertEqual(res["withdrawn"], ["e1"])

    def test_at_less_than_certain_the_slot_only_names_the_claim(self):
        plain = _stated(self.SOLD + self.LENT)
        for certainty in ("likely", "unsure", "unlikely"):
            res = _stated(self.SOLD + self.LENT + [self.link("replaces", ["e1"], certainty, by=["@e2"])])
            self.assertEqual(res["statements"], plain["statements"], certainty)       # both claims stand
            self.assertEqual(res["revisions"], [{"inst": "r9", "slot": "target", "names": ["e1"], "took": [], "untaken": [],
                                                 "holds": []}])
        res = _stated(self.SOLD + [self.link("denies", ["e1"], "likely")])          # an uncertain bare denial states nothing
        self.assertEqual(res["statements"], _stated(self.SOLD)["statements"])

    def test_one_attachment_is_taken_from_its_head_which_stays(self):
        event = ["(Member sk_mend_1 mend)", "(Agent sk_mend_1 sk_teodor_1)", "(Patient sk_mend_1 sk_fence_1)", "(Past sk_mend_1)"]
        res = _stated(self.MEND + [self.link("withdraws", ["t1"])])    # Teodor mended the fence on Monday. Not on Monday.
        self.assertEqual(atoms_of(res["statements"])[2:], event)
        self.assertEqual(res["withdrawn"], ["t1"])
        res = _stated(self.MEND + [self.link("denies", ["t1"])])
        self.assertEqual(atoms_of(res["statements"])[2:], event + [
            "(Not (And (Time sk_mend_1 sk_time_1) (Weekday sk_time_1 monday) (Member sk_time_1 day)))"])
        res = _stated(self.MEND + [self.link("withdraws", ["v1"])])    # the event goes with its time
        self.assertEqual((len(res["statements"]), res["withdrawn"]), (2, ["v1", "t1"]))

    def test_of_a_presupposed_thing_that_is_the_claim_only_its_time_is_taken(self):
        fair = [{"t": "witness", "id": "x1", "class": "fair", "definite": True, "eventive": True},
                {"t": "time", "id": "t1", "event": "@x1", "weekday": "thursday", "tense": "present"}]
        res = _stated(fair + [self.link("denies", ["x1"])])            # The fair is on Thursday. That is false.
        self.assertEqual(atoms_of(res["statements"]), [
            "(Member sk_fair_1 fair)", "(Not (And (Time sk_fair_1 sk_time_1) (Weekday sk_time_1 thursday) (Member sk_time_1 day)))"])
        res = _stated(fair + [self.link("withdraws", ["x1"])])
        self.assertEqual((atoms_of(res["statements"]), res["withdrawn"]), (["(Member sk_fair_1 fair)"], ["t1"]))
        res = _stated(fair[:1] + [self.link("denies", ["x1"])])        # nothing said of it: nothing to take, nothing stated
        self.assertEqual(atoms_of(res["statements"]), ["(Member sk_fair_1 fair)"])
        self.assertIn("no claim to take", res["revisions"][0]["untaken"][0]["reason"])

    def test_a_scope_a_rule_and_an_alternative_are_claims_like_any_other(self):
        res = _stated(self.REPORT + [self.link("denies", ["a1"])])     # Wren said that the well was dry. That is false.
        self.assertEqual(atoms_of(res["statements"])[2:], [
            "(Not (And (Member sk_say_1 say) (Experiencer sk_say_1 sk_wren_1) (Theme sk_say_1 (Past (Member sk_well_1 dry))) (Past sk_say_1)))"])
        none = [{"t": "range", "id": "q1", "class": "stork", "quantifier": "no"},
                {"t": "activity", "id": "v1", "verb": "sing", "actor": "@q1", "tense": "present"},
                {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"]}]
        res = _stated(none + [self.link("denies", ["r1"])])            # No stork sings. That is false.
        self.assertEqual(atoms_of(res["statements"]), [                 # the rule's own denial is in the term
            "(Not (Implication (Member $x stork) (Not (And (Member (sk_sing $x) sing) (Agent (sk_sing $x) $x)))))"])
        hedge = [{"t": "named-entity", "id": "n1", "name": "Bram"},
                 {"t": "activity", "id": "v1", "verb": "leave", "actor": "@n1", "tense": "past"},
                 {"t": "hedge", "id": "s1", "over": ["@v1"], "word": "probably"}]
        res = _stated(hedge + [self.link("denies", ["s1"])])           # Bram probably left. That is false.
        self.assertEqual(res["records"][1]["truth"], [1.0, 0.99])
        self.assertEqual([(d["inst"], d["strength"], d["holder"]) for d in res["dropped_truth"]], [("s1", 0.9, "r9")])

    def test_a_claim_that_something_else_holds_is_not_taken_and_the_link_states_nothing(self):
        plain = _stated(self.REPORT)
        res = _stated(self.REPORT + [self.link("denies", ["c1"])])     # what Wren said is no claim of the text
        self.assertEqual(res["statements"], plain["statements"])
        self.assertEqual(res["revisions"], [{"inst": "r9", "slot": "target", "names": ["c1"], "took": [],
                                             "untaken": [{"id": "c1", "reason": "attitude a1 holds it"}], "holds": []}])
        self.assertEqual((res["withdrawn"], res["unstated"]), ([], []))
        two = _stated(self.SOLD + [self.link("denies", ["e1"]), {**self.link("withdraws", ["e1"]), "id": "r8"}])
        self.assertEqual([(v["inst"], v["took"], [u["reason"] for u in v["untaken"]]) for v in two["revisions"]],
                         [("r9", ["e1"], []), ("r8", [], ["revision r9 holds it"])])

    def test_a_link_that_names_a_link_comes_after_it_wherever_it_stands(self):
        first = self.link("denies", ["e1"])                            # Lamine sold a quilt. That is false.
        second = {**self.link("denies", ["r9"]), "id": "r8"}           # … That is false, too: a double denial
        for links in ([first, second], [second, first]):
            res = _stated(self.SOLD + links)
            self.assertEqual(atoms_of(res["statements"])[1:], [
                "(Not (Not (And (Member sk_sell_1 sell) (Agent sk_sell_1 sk_lamine_1) (Theme sk_sell_1 sk_quilt_1) "
                "(Past sk_sell_1) (Member sk_quilt_1 quilt))))"], links[0]["id"])
            self.assertEqual(res["withdrawn"], [])
            self.assertEqual(res["revisions"], [{"inst": v["id"], "slot": "target", "names": [x[1:] for x in v["target"]],
                                                 "took": [x[1:] for x in v["target"]], "untaken": [],
                                                 "holds": {"r9": ["e1", "x1"], "r8": ["r9", "e1", "x1"]}[v["id"]]} for v in links])

    def test_taking_back_what_took_a_claim_back_puts_the_claim_in_place_again(self):
        plain = atoms_of(_stated(self.SOLD)["statements"])             # Lamine sold a quilt.
        for kind in ("denies", "withdraws"):                           # … That is false. / Forget that.   … Forget THAT.
            first, second = self.link(kind, ["e1"]), {**self.link("withdraws", ["r9"]), "id": "r8"}
            for links in ([first, second], [second, first]):
                res = _stated(self.SOLD + links)
                self.assertEqual(atoms_of(res["statements"]), plain, (kind, links[0]["id"]))     # the claim as it stood
                self.assertEqual((res["withdrawn"], res["unstated"]), (["r9"], []))              # the denial is what went
                by = {v["inst"]: v for v in res["revisions"]}
                self.assertEqual((by["r9"]["took"], by["r9"]["holds"], by["r9"]["undone_by"]), ([], [], "r8"))
                self.assertEqual((by["r8"]["took"], by["r8"]["holds"], by["r8"]["undoes"]), (["r9"], ["r9"], ["r9"]))
                self.assertNotIn("undoes", by["r9"])

    def test_undoing_what_undid_a_taking_puts_the_taking_back(self):
        chain = [self.link("denies", ["e1"]), {**self.link("withdraws", ["r9"]), "id": "r8"},
                 {**self.link("withdraws", ["r8"]), "id": "r7"}]       # … That is false. Forget that. No — forget THAT.
        denied = atoms_of(_stated(self.SOLD + chain[:1])["statements"])
        for links in (chain, chain[::-1], [chain[1], chain[2], chain[0]]):
            res = _stated(self.SOLD + links)
            self.assertEqual(atoms_of(res["statements"]), denied, [x["id"] for x in links])      # the denial stands again
            by = {v["inst"]: v for v in res["revisions"]}
            self.assertEqual((by["r9"]["took"], by["r8"]["took"], by["r8"]["undone_by"], by["r7"]["undoes"]), (["e1"], [], "r7", ["r8"]))
            self.assertNotIn("undone_by", by["r9"])
            self.assertEqual(res["withdrawn"], ["r8"])

    def test_a_correction_taken_back_goes_with_what_it_stated_whichever_of_the_two_is_named(self):
        first = self.link("replaces", ["e1"], by=["@e2"])              # Lamine sold a quilt. No, he lent it.   … Forget that.
        want = sorted(atoms_of(_stated(self.SOLD + self.LENT[:2])["statements"]))                 # the sale, and the pronoun
        for target in (["r9"], ["e2"], ["r9", "e2"]):
            res = _stated(self.SOLD + self.LENT + [first, {**self.link("withdraws", target), "id": "r8"}])
            self.assertEqual(sorted(atoms_of(res["statements"])), want, target)
            self.assertEqual((sorted(res["withdrawn"]), res["unstated"]), (["e2", "r9"], []), target)
            by = {v["inst"]: v for v in res["revisions"]}
            self.assertEqual((by["r9"]["undone_by"], by["r8"]["undoes"], sorted(by["r8"]["holds"])), ("r8", ["r9"], ["e2", "r9"]), target)
        # … corrected in its turn (No, he gave it away): what it stated goes, and the first claim stays taken back
        gave = {"t": "transfer", "id": "e3", "verb": "give", "giver": "@n1", "object": "@m1", "tense": "past"}
        for target in (["r9"], ["e2"]):
            res = _stated(self.SOLD + self.LENT + [first, gave, {**self.link("replaces", target, by=["@e3"]), "id": "r8"}])
            atoms = " ".join(atoms_of(res["statements"]))
            self.assertEqual(("sk_sell" in atoms, "sk_lend" in atoms, "sk_give" in atoms), (False, False, True), target)
            self.assertNotIn("undoes", [v for v in res["revisions"] if v["inst"] == "r8"][0])
        # … and a taking back of only ONE of two things a correction stated leaves the correction in place
        both = self.link("replaces", ["e1"], by=["@e2", "@e3"])
        res = _stated(self.SOLD + self.LENT + [gave, both, {**self.link("withdraws", ["e2"]), "id": "r8"}])
        atoms = " ".join(atoms_of(res["statements"]))
        self.assertEqual(("sk_sell" in atoms, "sk_lend" in atoms, "sk_give" in atoms), (False, False, True))

    def test_a_statement_over_a_link_that_writes_nothing_is_not_written(self):
        for first in (self.link("withdraws", ["e1"]), self.link("replaces", ["e1"], by=["@e2"]), self.link("denies", ["e1"], "unsure")):
            res = _stated(self.SOLD + self.LENT + [first, {**self.link("denies", ["r9"]), "id": "r8"}])   # … That is not true.
            alone = _stated(self.SOLD + self.LENT + [first])
            self.assertEqual(res["statements"], alone["statements"], first["kind"])               # nothing over nothing
            r8 = [v for v in res["revisions"] if v["inst"] == "r8"][0]
            self.assertEqual((r8["took"], [u["id"] for u in r8["untaken"]]), ([], ["r9"]))
            self.assertIn("writes no statement of its own", r8["untaken"][0]["reason"])

    def test_a_claim_taken_back_before_with_nothing_put_in_its_place_leaves_nothing_to_take(self):
        again = {**self.link("replaces", ["e1"], by=["@e2"]), "id": "r8"}                   # … In fact he lent it.
        for first in (self.link("denies", ["e1"]), self.link("withdraws", ["e1"])):         # That is false. / Forget that.
            res = _stated(self.SOLD + [first] + self.LENT + [again])
            self.assertEqual(res["statements"], _stated(self.SOLD + [first] + self.LENT)["statements"], first["kind"])   # side by side
            r8 = [v for v in res["revisions"] if v["inst"] == "r8"][0]
            self.assertEqual((r8["took"], r8["untaken"]), ([], [{
                "id": "e1", "reason": "revision r9 has taken it back already and put nothing in its place", "already": "r9"}]), first["kind"])
        # … and so for what is attached to a claim that was taken back: the clause was denied, the later sentence gives another day
        day = [{"t": "activity", "id": "v2", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past"},
               {"t": "time", "id": "t2", "event": "@v2", "weekday": "friday"}]
        res = _stated(self.MEND + [self.link("denies", ["v1"])] + day + [{**self.link("replaces", ["t1"], by=["@t2"]), "id": "r8"}])
        self.assertEqual([[u.get("already") for u in v["untaken"]] for v in res["revisions"] if v["inst"] == "r8"], [["r9"]])
        # … and for a presupposed thing whose time was the claim (the fair is on Thursday … in fact it is on Saturday)
        fair = [{"t": "witness", "id": "x1", "class": "fair", "definite": True, "eventive": True},
                {"t": "time", "id": "t1", "event": "@x1", "weekday": "thursday", "tense": "present"}, self.link("denies", ["x1"]),
                {"t": "witness", "id": "x2", "class": "fair", "definite": True, "eventive": True},
                {"t": "time", "id": "t2", "event": "@x2", "weekday": "saturday", "tense": "present"}]
        for target in ("x1", "t1"):                                    # the thing, or its time, named again
            res = _stated(fair + [{**self.link("replaces", [target], by=["@t2"]), "id": "r8"}])
            self.assertEqual([[u.get("already") for u in v["untaken"]] for v in res["revisions"] if v["inst"] == "r8"], [["r9"]], target)
            self.assertIn("(Weekday sk_time_2 saturday)", atoms_of(res["statements"]))

    def test_a_claim_in_any_other_hold_is_plainly_not_taken(self):
        def untaken(instances):
            return [v["untaken"] for v in _stated(instances)["revisions"] if v["inst"] == "r8"][0]

        def later(kind, target, **more):
            return {**self.link(kind, target, **more), "id": "r8"}
        pawned = [{"t": "transfer", "id": "e3", "verb": "pawn", "giver": "@n1", "object": "@m1", "tense": "past"}]
        held = [{"id": "e1", "reason": "revision r9 holds it"}]
        # after a CORRECTION: its own claim would go on standing beside the later one
        self.assertEqual(untaken(self.SOLD + self.LENT + [self.link("replaces", ["e1"], by=["@e2"])] + pawned
                                 + [later("replaces", ["e1"], by=["@e3"])]), held)
        # a second bare denial, a withdrawal: nothing says that they did not mean the denial itself
        for kind in ("denies", "withdraws"):
            self.assertEqual(untaken(self.SOLD + [self.link("denies", ["e1"]), later(kind, ["e1"])]), held, kind)
        # one of two claims: the other one still stands, and the link took neither
        left = [{"t": "named-entity", "id": "n2", "name": "Teodor"}, {"t": "motion", "id": "v2", "verb": "leave", "mover": "@n2", "tense": "past"}]
        self.assertEqual(untaken(self.SOLD + left + [self.link("denies", ["e1"])] + self.LENT
                                 + [later("replaces", ["e1", "v2"], by=["@e2"])]), held)
        # what a report holds was never the text's own claim
        full = [{"t": "copular", "id": "c2", "subject": "@x1", "predicate": "full", "form": "adjective", "tense": "past"}]
        self.assertEqual(untaken(self.REPORT + full + [later("replaces", ["c1"], by=["@c2"])]), [{"id": "c1", "reason": "attitude a1 holds it"}])
        # a denial that was denied in its turn states the claim: the place is not empty
        twice = [self.link("denies", ["e1"]), {**self.link("denies", ["r9"]), "id": "r7"}]
        self.assertEqual(untaken(self.SOLD + twice + self.LENT + [later("replaces", ["e1"], by=["@e2"])]), held)
        # … nor is it after a withdrawal that undid a correction: the first claim stands there again
        undo = [self.link("replaces", ["e1"], by=["@e2"]), {**self.link("withdraws", ["r9"]), "id": "r7"}]
        self.assertEqual(untaken(self.SOLD + self.LENT + undo + pawned + [later("replaces", ["r9"], by=["@e3"])]),
                         [{"id": "r9", "reason": "revision r7 holds it"}, {"id": "e2", "reason": "revision r7 holds it"}])

    def test_the_catalog_check_holds_the_keys_of_a_taking_back_taken_back(self):
        fresh = lambda: json.loads(json.dumps(CATALOG["revision"]))    # noqa: E731
        self.assertEqual((fresh()["slots"]["target"]["restores_when"], fresh()["slots"]["by"]["in_place_of"]), ("kind == withdraws", "target"))
        for change, message in (
                (lambda t: t["slots"]["target"].pop("withdraws"), "restores_when applies to a slot with withdraws: true"),
                (lambda t: t["slots"]["target"].update(restores_when="kind == unsays"), "restores_when:"),
                (lambda t: t["slots"]["kind"].update(restores_when="kind == withdraws"), "restores_when applies to refs slots only"),
                (lambda t: t["slots"]["by"].update(in_place_of="certainty"), "in_place_of applies to a list slot with a class"),
                (lambda t: t["slots"]["certainty"].update(in_place_of="target"), "in_place_of applies to a list slot with a class")):
            t = fresh()
            change(t)
            self.assertIn(message, " | ".join(CAT.check_template(t, "catalog/revision.yaml")), message)

    def test_what_takes_back_is_never_the_content_of_a_scope(self):
        said = self.SOLD + [self.link("denies", ["e1"]), {"t": "named-entity", "id": "n2", "name": "Ines"},
                            {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n2", "content": ["@r9"], "factive": False,
                             "tense": "past"}]
        with self.assertRaises(E.EmitError) as cm:                      # Ines said that is false: another voice
            _stated(said)
        self.assertIn("which takes a claim of the text back", cm.exception.args[0][0])
        self.assertEqual(cm.exception.pieces[0]["id"], "a1")           # the piece is the report's entry

    def test_the_catalog_check_holds_the_two_keys_to_their_slot(self):
        t = json.loads(json.dumps(CATALOG["revision"]))
        self.assertEqual(CAT.check_template(t, "catalog/revision.yaml"), [])
        t["slots"]["target"].pop("withdraws")
        self.assertIn("consumes_when applies to a slot with withdraws: true", " | ".join(CAT.check_template(t, "catalog/revision.yaml")))
        t = json.loads(json.dumps(CATALOG["revision"]))
        t["slots"]["target"]["consumes_when"] = "certainty == sure"
        self.assertIn("consumes_when:", " | ".join(CAT.check_template(t, "catalog/revision.yaml")))
        t = json.loads(json.dumps(CATALOG["revision"]))
        t["slots"]["target"]["alternatives"] = True
        self.assertIn("withdraws is true or false, on a refs slot that binds nothing", " | ".join(CAT.check_template(t, "catalog/revision.yaml")))
        t = json.loads(json.dumps(CATALOG["revision"]))
        t["slots"]["kind"]["withdraws"] = True
        self.assertIn("withdraws applies to refs slots only", " | ".join(CAT.check_template(t, "catalog/revision.yaml")))

    def test_consumes_reads_the_slot_for_one_instance(self):
        spec = CATALOG["revision"]["slots"]["target"]
        self.assertTrue(E.consumes(spec, {"certainty": "certain"}))
        self.assertFalse(E.consumes(spec, {"certainty": "likely"}))
        self.assertTrue(E.consumes(CATALOG["negation"]["slots"]["over"], {}))
        self.assertFalse(E.consumes(CATALOG["distribution"]["slots"]["over"], {}))      # consumes: false
        self.assertFalse(E.consumes(CATALOG["revision"]["slots"]["by"], {}))            # a list of ids holds nothing


if __name__ == "__main__":
    unittest.main(verbosity=1)
