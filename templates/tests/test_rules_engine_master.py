"""The background rules lowered for upstream PeTTaChainer master, on that engine: the generated file loads whole, the
rules derive what they state, at their values, and with the predicates declared a question that
nothing derives gets no answer.

Needs upstream master's own environment (the engine that refuses a narrowed class under ``Member``); skipped on
another engine and where no chainer is installed:
    cd <upstream PeTTaChainer checkout> && .venv/bin/python <this file>
"""
from __future__ import annotations

import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))

from tmpl import answers as A, lower as L, lower_pettachainer as LP  # noqa: E402  (pure Python: runs in the chainer's environment too)

try:
    from pettachainer import PeTTaChainer
except Exception:  # not the chainer's environment
    PeTTaChainer = None

RULES = os.path.join(HERE, os.pardir, "generated", "seeded_rules.pettachainer-master.metta")
CLOSURE = os.path.join(HERE, os.pardir, "generated", "closure_rules.pettachainer-master.metta")
TV = "(STV 1.0 0.99)"
# "She washed the barn." after a sentence about Marisol, a weaver: the mention's role and class, the link at its value.
WASH = [f"(: f1 (Member sk_wash_1 wash) {TV})", f"(: f2 (Agent sk_wash_1 sk_she_1) {TV})",
        "(: f3 (Coref sk_she_1 sk_marisol_1) (STV 0.99 0.9))", f"(: f4 (Member sk_she_1 weaver) {TV})",
        f"(: f5 (Member sk_pieter_1 glazier) {TV})"]
# "The shed is in the yard. The yard is on the farm. The farm is in the county."
PLACES = [f"(: p1 (LocatedIn sk_shed_1 sk_yard_1) {TV})", f"(: p2 (LocatedIn sk_yard_1 sk_farm_1) {TV})",
          f"(: p3 (LocatedIn sk_farm_1 sk_county_1) {TV})"]


def rules() -> list[str]:
    with open(RULES, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.startswith("(: ")]


def _upstream_master() -> bool:
    """Is the installed chainer the one this target is for? It refuses a narrowed class under Member."""
    if PeTTaChainer is None:
        return False
    try:
        h = PeTTaChainer()
        h.add_atom("(: probe_fact (Member sk_probe_1 probe) (STV 1.0 0.99))")
    except Exception:  # a chainer that is installed but does not run here
        return False
    try:
        h.add_atom("(: probe (Member sk_probe_1 (Narrow report (Mod progress))) (STV 1.0 0.99))")
    except Exception:
        return True
    return False


def kb(facts: list[str], declare: bool = True, specializing: bool = True):
    """A knowledge base as a consumer builds it (``tmpl.answers.chainer``): the specializing heads in a logic-config
    file and the predicates declared, then the rules file, then the text's class symbols declared (here read off the
    facts: the class of each Member), then its statements."""
    h = A.chainer(LP.predicates("pettachainer-master") if declare else (), LP.specializing("pettachainer-master") if specializing else ())
    for st in rules():
        h.add_atom(st)
    if declare:
        for name in sorted(set(re.findall(r"\(Member \S+ ([a-z][a-z_0-9]*)\)", " ".join(facts)))):
            h.set_positive_only_predicate(name)
    for st in facts:
        h.add_atom(st)
    return h


def values(h, pattern: str, steps: int = 400) -> list[tuple]:
    out = []
    for a in h.query(f"(: $prf {pattern} $tv)", steps=steps, timeout_sec=0):
        m = re.search(r"\(STV ([0-9.e-]+) ([0-9.e-]+)\)\)$", str(a).strip())
        out.append((float(m.group(1)), float(m.group(2))))
    return out


@unittest.skipUnless(_upstream_master(), "needs upstream PeTTaChainer master (the engine this file is lowered for)")
class BackgroundRulesOnUpstreamMaster(unittest.TestCase):
    def near(self, got: list, strength: float, confidence: float):
        self.assertTrue(got, "no answer")
        self.assertAlmostEqual(got[0][0], strength, delta=0.01, msg=got)
        self.assertAlmostEqual(got[0][1], confidence, delta=0.01, msg=got)

    def test_the_file_loads_whole_and_every_listed_predicate_is_accepted(self):
        h = PeTTaChainer()
        for name in LP.predicates("pettachainer-master"):
            h.set_positive_only_predicate(name)
        refused = []
        for st in rules():
            try:
                h.add_atom(st)
            except Exception:
                refused.append(st)
        self.assertEqual(refused, [])
        self.assertGreater(len(rules()), 250)
        with open(CLOSURE, encoding="utf-8") as fh:                              # the closure stage: a file of its own
            closure = [ln.strip() for ln in fh if ln.startswith("(: ")]
        h = A.chainer(LP.predicates("pettachainer-master"), LP.specializing("pettachainer-master"))
        for st in [s for s in rules() if "(Implication " not in s and "(BiImplication " not in s] + closure:
            h.add_atom(st)                                                        # the lexicon facts and the closure rules
        self.assertGreater(len(closure), 10)

    def test_the_rules_over_a_sealed_clause_run_once_their_heads_are_specializing(self):
        """A rule that concludes the term a premise binds — a continued state, what looks so — answers on this engine
        with the binding heads declared specializing, and leaves the other derivations their budget; undeclared, the
        same knowledge base answers nothing that needs a chain."""
        # "The ferret remained in the hut."  "The ferret looks tired."  + the three places
        facts = PLACES + [f"(: e1_member (Member sk_remain_1 remain) {TV})", f"(: e1_continues (Continues sk_remain_1) {TV})",
                          f"(: e1_theme (Theme sk_remain_1 (LocatedIn sk_ferret_1 sk_hut_1)) {TV})",
                          f"(: clause__e1_theme (ThemeClause sk_remain_1 (LocatedIn sk_ferret_1 sk_hut_1)) {TV})",   # as tmpl.lower_pettachainer writes it
                          f"(: a1 (Look (Member sk_ferret_1 tired)) {TV})"]
        self.near(values(kb(facts), "(LocatedIn sk_ferret_1 sk_hut_1)"), 1.0, 0.884)         # the continued state
        self.near(values(kb(facts), "(Member sk_ferret_1 tired)"), 0.9, 0.7)                 # the appearance default
        self.near(values(kb(facts), "(LocatedIn sk_shed_1 sk_farm_1)"), 1.0, 0.884)          # a chain beside them
        self.assertEqual(values(kb(facts, specializing=False), "(LocatedIn sk_shed_1 sk_farm_1)"), [])   # the budget is used up

    def test_two_rules_of_a_text_chain_through_a_role_beside_the_rules_over_a_sealed_clause(self):
        """ "Every glazier sells vases. Whoever sells vases owns a kiln. Ottoline is a glazier." — Ottoline owns a
        kiln: the second rule asks the Theme that the first one derives. A declared head is read from the stored
        statements alone, by every rule; so the role is not declared (the continued-state rule reads its clause
        head), and the chain answers — as does a link that carries a Theme a rule derives."""
        cond = "(CTV (STV 1.0 0.9) (STV 0.0 0.001))"
        facts = [f"(: g1 (Implication (glazier $x) (And (sell (sk_sell $x)) (Agent (sk_sell $x) $x) (Theme (sk_sell $x) vase))) {cond})",
                 f"(: g2 (Implication (And (sell $e) (Agent $e $x) (Theme $e vase)) (And (own (sk_own $x $e)) (Holder (sk_own $x $e) $x) "
                 f"(Theme (sk_own $x $e) kiln))) {cond})",
                 f"(: m1 (Member sk_ottoline_1 glazier) {TV})",
                 f"(: r1 (Implication (dusk $t) (And (chase (sk_chase $t)) (Agent (sk_chase $t) sk_ferret_1) (Theme (sk_chase $t) sk_her_1))) {cond})",
                 f"(: t1 (Member sk_dusk_1 dusk) {TV})", "(: k1 (Coref sk_her_1 sk_yusra_1) (STV 0.99 0.9))"]
        h = A.chainer(LP.predicates("pettachainer-master"), LP.specializing("pettachainer-master"))
        for st in rules():
            h.add_atom(st)
        for name in ("glazier", "sell", "own", "dusk", "chase", "vase", "kiln"):
            h.set_positive_only_predicate(name)
        for st in facts:
            h.add_atom(st)
        self.near(values(h, "(And (own $o) (Holder $o sk_ottoline_1) (Theme $o kiln))"), 1.0, 0.811)
        self.near(values(h, "(Theme (sk_chase sk_dusk_1) sk_yusra_1)"), 0.99, 0.897)

    def test_an_open_kind_of_question_is_answered_with_the_kinship_readers_loaded(self):
        """Which breeds are dogs? The rules that read a kinship relation back as a state conclude a class atom whose
        class is a variable; with the closure's head declared specializing they are ground by the stored relations
        (none here), and the open question over the kinds answers. Undeclared, it exhausts this engine's stack."""
        facts = [f"(: c1 (Inheritance lurcher dog) {TV})", f"(: c2 (ClassProperty lurcher breed) {TV})",
                 f"(: c3 (Member sk_rex_1 lurcher) {TV})"]
        h = A.chainer(LP.predicates("pettachainer-master"), LP.specializing("pettachainer-master"))
        for st in rules():
            h.add_atom(st)
        for name in ("lurcher", "dog"):
            h.set_positive_only_predicate(name)
        for st in facts:
            h.add_atom(st)
        self.near(values(h, "(And (ClassProperty $b breed) (Inheritance $b dog))"), 1.0, 0.98)
        # and a relation the closure stage derived is read back as its state, in the neutral word and the gendered one
        kin = kb(['(: n1 (Name sk_elliott_1 "Elliott") (STV 1.0 0.99))', '(: n2 (Name sk_annie_1 "Annie") (STV 1.0 0.99))',
                  "(: d1 (Kin 2 aunt_or_uncle sk_elliott_1 sk_annie_1) (STV 1.0 0.41))", "(: g1 (Member sk_elliott_1 male) (STV 1.0 0.94))"])
        got = [str(a) for a in kin.query("(: $prf (And (Member $wh_1 $how) (Bearer $wh_1 sk_elliott_1) (Theme $wh_1 sk_annie_1)) $tv)",
                                         steps=2000, timeout_sec=0)]
        self.assertEqual(len(got), 2, got)
        self.assertTrue(any(" aunt_or_uncle)" in a for a in got) and any(" uncle)" in a for a in got), got)

    def test_a_query_with_a_timeout_keeps_the_specializing_heads(self):
        """The heads are declared in a logic-config file, which the fresh process of a timed query loads again; declared
        through a call they would be lost there, and the chain below would come back empty."""
        h = kb(PLACES)
        got = [str(a) for a in h.query("(: $prf (LocatedIn sk_shed_1 sk_farm_1) $tv)", steps=400, timeout_sec=300)]
        self.assertTrue(got and got[0].rstrip().endswith("(STV 1.0 0.883923978399615))"), got)

    def test_a_question_about_a_symmetric_state_names_the_other_bearer(self):
        """Yusra and Lamine are married: one state with two bearers. Asked as written, this engine binds both conjuncts
        to Yusra's own atom first; the query lowered for it says the two bearers differ
        (tmpl.lower_pettachainer.query)."""
        facts = ['(: n1 (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))', '(: n2 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))',
                 f"(: p1_member (Member sk_married_1 married) {TV})", f"(: p1_bearer (Bearer sk_married_1 sk_yusra_1) {TV})",
                 f"(: p1_bearer_2 (Bearer sk_married_1 sk_lamine_1) {TV})"]
        asked = ["And", ["Member", "$s", "married"], ["Bearer", "$s", "sk_yusra_1"], ["Bearer", "$s", "$who"]]
        lowered = [str(a) for a in kb(facts).query(LP.query(asked, "pettachainer-master"), steps=400, timeout_sec=0)]
        self.assertEqual(len(lowered), 1, lowered)
        self.assertIn("(Bearer sk_married_1 sk_lamine_1)", lowered[0])
        written = [str(a) for a in kb(facts).query(L.query(asked), steps=400, timeout_sec=0)]   # asked as the notation writes it
        self.assertTrue(any("(Bearer sk_married_1 sk_yusra_1) (Bearer sk_married_1 sk_yusra_1)" in a for a in written), written)

    def test_a_role_and_a_class_cross_a_coreference_link_at_the_links_value(self):
        h = kb(WASH)
        self.near(values(h, "(Agent sk_wash_1 sk_marisol_1)"), 0.99, 0.9)       # the link's value
        self.near(values(kb(WASH), "(Member sk_marisol_1 weaver)"), 0.99, 0.9)
        self.near(values(kb(WASH), "(Agent sk_wash_1 sk_she_1)"), 1.0, 0.99)    # what was stated reads back

    def test_an_equivalence_is_read_both_ways_and_a_denied_side_denies_the_other(self):
        self.near(values(kb(WASH), "(Coref sk_marisol_1 sk_she_1)"), 0.99, 0.9)
        denied = kb([f"(: d1 (Not (Coref sk_she_1 sk_marisol_1)) {TV})"])
        self.near(values(denied, "(Coref sk_marisol_1 sk_she_1)"), 0.0, 0.99)

    def test_places_chain_at_our_lines_confidence(self):
        self.near(values(kb(PLACES[:2]), "(LocatedIn sk_shed_1 sk_farm_1)"), 1.0, 0.884)                 # one step
        self.near(values(kb(PLACES), "(LocatedIn sk_shed_1 sk_county_1)", steps=1500), 1.0, 0.798)       # two steps

    def test_a_rule_with_a_computation_computes(self):
        day = kb([f"(: t1 (BeforeBy sk_time_1 sk_time_2 3 day) {TV})", f"(: t2 (Day sk_time_2 10) {TV})"])
        got = [str(a) for a in day.query("(: $prf (Day sk_time_1 $d) $tv)", steps=400, timeout_sec=0)]
        self.assertTrue(got and "(Day sk_time_1 7" in got[0], got)                # three days before the 10th
        metres = kb([f"(: m1 (Measure sk_plank_1 long 30 centimetre) {TV})"])
        got = [str(a) for a in metres.query("(: $prf (Measure sk_plank_1 long $n metre) $tv)", steps=1500, timeout_sec=0)]
        self.assertTrue(got and re.search(r"\(Measure sk_plank_1 long 0\.3\d* metre\)", got[0]), got)

    def test_an_offset_from_an_event_reads_the_events_time(self):
        """The sound check is two days before the concert. The concert is on the 10th of March."""
        facts = [f"(: t1 (BeforeBy sk_time_1 sk_concert_1 2 day) {TV})", f"(: t2 (Time sk_concert_1 sk_time_2) {TV})",
                 f"(: t3 (Day sk_time_2 10) {TV})", f"(: t4 (Month sk_time_2 march) {TV})"]
        got = [str(a) for a in kb(facts).query("(: $prf (Day sk_time_1 $d) $tv)", steps=400, timeout_sec=0)]
        self.assertTrue(got and "(Day sk_time_1 8" in got[0], got)
        got = [str(a) for a in kb(facts).query("(: $prf (Month sk_time_1 $m) $tv)", steps=400, timeout_sec=0)]
        self.assertTrue(got and "(Month sk_time_1 march)" in got[0], got)
        after = [facts[0].replace("(BeforeBy sk_time_1 sk_concert_1 2 day)", "(BeforeBy sk_concert_1 sk_time_1 2 day)")] + facts[1:]
        got = [str(a) for a in kb(after).query("(: $prf (Day sk_time_1 $d) $tv)", steps=400, timeout_sec=0)]
        self.assertTrue(got and "(Day sk_time_1 12" in got[0], got)
        # across two sentences the second mention of the concert is a witness of its own, linked to the first
        linked = [facts[0], f"(: t2 (Time sk_concert_2 sk_time_2) {TV})", "(: c1 (Coref sk_concert_2 sk_concert_1) (STV 0.99 0.9))"] + facts[2:]
        got = [str(a) for a in kb(linked).query("(: $prf (Day sk_time_1 $d) $tv)", steps=400, timeout_sec=0)]
        self.assertTrue(got and "(Day sk_time_1 8" in got[0], got)

    def test_a_fact_stated_in_the_past_is_read_in_the_past(self):
        """The rope was 300 centimetres long. / It was blue, of a quilt."""
        rope = [f"(: m1 (Past (Measure sk_rope_1 long 300 centimetre)) {TV})"]
        got = [str(a) for a in kb(rope).query("(: $prf (Past (Measure sk_rope_1 long $n metre)) $tv)", steps=1500, timeout_sec=0)]
        self.assertTrue(got and re.search(r"\(Past \(Measure sk_rope_1 long 3\.0\d* metre\)\)", got[0]), got)
        self.assertEqual(values(kb(rope), "(Measure sk_rope_1 long $n metre)", steps=1500), [])        # nothing about now
        quilt = ["(: c1 (Coref sk_it_1 sk_quilt_1) (STV 0.99 0.9))", f"(: c2 (Past (Member sk_it_1 blue)) {TV})"]
        self.near(values(kb(quilt), "(Past (Member sk_quilt_1 blue))"), 0.99, 0.9)                     # the link's value
        self.assertEqual(values(kb(quilt), "(Member sk_quilt_1 blue)"), [])

    def test_two_facts_stated_in_the_past_are_read_together_only_as_a_default(self):
        """The mixer was in the booth. The booth was in the main hall. / The cable was 300 centimetres long. The rope
        was 2 metres long. — two past statements need not have held together: a default at (0.9 0.7), never about now,
        never mixed with a flat fact, and a stated denial wins."""
        places = [f"(: p1 (Past (LocatedIn sk_mixer_1 sk_booth_1)) {TV})", f"(: p2 (Past (LocatedIn sk_booth_1 sk_hall_1)) {TV})"]
        self.near(values(kb(places), "(Past (LocatedIn sk_mixer_1 sk_hall_1))", steps=1500), 0.9, 0.7)
        self.assertEqual(values(kb(places), "(LocatedIn sk_mixer_1 sk_hall_1)", steps=1500), [])
        mixed = [places[0], f"(: p3 (LocatedIn sk_booth_1 sk_hall_1) {TV})"]                            # the booth IS in the hall
        self.assertEqual(values(kb(mixed), "(Past (LocatedIn sk_mixer_1 sk_hall_1))", steps=1500), [])
        ropes = [f"(: m1 (Past (Measure sk_cable_1 long 300 centimetre)) {TV})", f"(: m2 (Past (Measure sk_rope_1 long 2 metre)) {TV})"]
        self.near(values(kb(ropes), "(Past (More long sk_cable_1 sk_rope_1))", steps=4000), 0.9, 0.7)
        denied = places + [f"(: p9 (Not (Past (LocatedIn sk_mixer_1 sk_hall_1))) {TV})"]
        no = values(kb(denied), "(Past (LocatedIn sk_mixer_1 sk_hall_1))", steps=1500)
        self.assertTrue(no and no[0][0] < 0.1, no)

    def test_an_abbreviated_unit_converts_like_the_unit_it_stands_for(self):
        facts = [f"(: m1 (Measure sk_amp_1 weight 12 kg) {TV})", f"(: m2 (Measure sk_plank_1 long 30 cm) {TV})"]
        got = [str(a) for a in kb(facts).query("(: $prf (Measure sk_amp_1 weight $n kilogram) $tv)", steps=1500, timeout_sec=0)]
        self.assertTrue(got and re.search(r"\(Measure sk_amp_1 weight 12\.0\d* kilogram\)", got[0]), got)
        got = [str(a) for a in kb(facts).query("(: $prf (Measure sk_plank_1 long $n metre) $tv)", steps=1500, timeout_sec=0)]
        self.assertTrue(got and re.search(r"\(Measure sk_plank_1 long 0\.3\d* metre\)", got[0]), got)

    def test_a_link_carries_a_measure_a_part_and_an_order(self):
        """The rope is new. It is 3 metres long. The beam is 2 metres long. — and the other facts said of a mention."""
        link = "(: k1 (Coref sk_it_1 sk_rope_1) (STV 0.99 0.9))"
        ropes = [link, f"(: m1 (Measure sk_it_1 long 3 metre) {TV})", f"(: m2 (Measure sk_beam_1 long 2 metre) {TV})"]
        h = kb(ropes)
        self.near(values(h, "(Measure sk_rope_1 long 3 metre)"), 0.99, 0.9)
        got = [str(a) for a in h.query("(: $prf (MoreBy long sk_rope_1 sk_beam_1 $g $u) $tv)", steps=1500, timeout_sec=0)]
        self.assertTrue(got and "(MoreBy long sk_rope_1 sk_beam_1 1" in got[0], got)
        said = {"(More tall sk_it_1 sk_bob_1)": "(More tall sk_rope_1 sk_bob_1)", "(More tall sk_cal_1 sk_it_1)": "(More tall sk_cal_1 sk_rope_1)",
                "(Ordinal sk_it_1 2 long cord)": "(Ordinal sk_rope_1 2 long cord)",
                "(BeforeBy sk_talk_1 sk_it_1 2 day)": "(BeforeBy sk_talk_1 sk_rope_1 2 day)",
                "(PartOf sk_it_1 sk_kit_1)": "(PartOf sk_rope_1 sk_kit_1)",
                "(Before sk_it_1 sk_show_1)": "(Before sk_rope_1 sk_show_1)", "(BeforeBy sk_it_1 sk_show_1 2 day)": "(BeforeBy sk_rope_1 sk_show_1 2 day)",
                "(During sk_it_1 sk_fair_1)": "(During sk_rope_1 sk_fair_1)", "(During sk_row_1 sk_it_1)": "(During sk_row_1 sk_rope_1)",
                "(Past (MeasureAtMost sk_it_1 weight 4 kilogram))": "(Past (MeasureAtMost sk_rope_1 weight 4 kilogram))"}
        waiting = {"(PartOf sk_knot_1 sk_it_1)": "(PartOf sk_knot_1 sk_rope_1)",          # the whole of a part, the place a thing is in:
                   "(LocatedIn sk_hook_1 sk_it_1)": "(LocatedIn sk_hook_1 sk_rope_1)"}    # not written for this engine (tmpl/rules.py)
        h = kb([link] + [f"(: f{i} {fact} {TV})" for i, fact in enumerate(list(said) + list(waiting))])
        for fact, question in said.items():
            self.near(values(h, question, steps=1500), 0.99, 0.9)
        for question in waiting.values():
            self.assertEqual(values(h, question, steps=1500), [], question)
        self.assertEqual(values(kb(ropes[1:]), "(Measure sk_rope_1 long 3 metre)"), [])            # no link, no measure

    def test_a_chain_through_a_linked_mention_is_counted_once(self):
        """The mixer was in the booth. The booth was in the main hall. / The lid was part of the box. It was in the shed.
        — the second booth and the pronoun are mentions of their own, linked to the first. The chain reads as the
        default it is, the link's strength taken off. This engine would count it twice — (0.891 0.831) — with the
        link rules for BOTH places of a relation written, the middle term then being resolved from either fact; its
        file leaves the second place out (tmpl/rules.py)."""
        chain = [f"(: p1 (Past (LocatedIn sk_mixer_1 sk_booth_1)) {TV})", f"(: p2 (Past (LocatedIn sk_booth_2 sk_hall_1)) {TV})",
                 "(: k1 (Coref sk_booth_2 sk_booth_1) (STV 0.99 0.9))",
                 f"(: q1 (Past (PartOf sk_lid_1 sk_box_1)) {TV})", f"(: q2 (Past (LocatedIn sk_it_1 sk_shed_1)) {TV})",
                 "(: k2 (Coref sk_it_1 sk_box_1) (STV 0.99 0.9))"]
        h = kb(chain)
        self.near(values(h, "(Past (LocatedIn sk_mixer_1 sk_hall_1))", steps=1500), 0.891, 0.715)
        self.near(values(h, "(Past (LocatedIn sk_lid_1 sk_shed_1))", steps=1500), 0.891, 0.715)

    def test_a_unit_the_text_leaves_out_is_read_at_the_links_strength(self):
        """The main hall seats 300 people and the side room seats 120."""
        halls = [f"(: m1 (Measure sk_hall_1 capacity 300 person) {TV})", f"(: m2 (Measure sk_room_1 capacity 120 unspecified) {TV})"]
        linked = halls + ["(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.99 0.9))"]
        h = kb(linked)
        self.near(values(h, "(Measure sk_room_1 capacity 120 unspecified)"), 1.0, 0.99)            # what was stated reads back
        self.near(values(h, "(Measure sk_room_1 capacity 120 person)"), 0.99, 0.9)
        got = [str(a) for a in h.query("(: $prf (MoreBy capacity sk_hall_1 sk_room_1 $g $u) $tv)", steps=1500, timeout_sec=0)]
        self.assertTrue(got and "(MoreBy capacity sk_hall_1 sk_room_1 180 person)" in got[0].replace("180.0", "180"), got)
        likely = halls + ["(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.8 0.9))"]
        self.near(values(kb(likely), "(Measure sk_room_1 capacity 120 person)"), 0.8, 0.9)
        self.assertEqual(values(kb(halls), "(MoreBy capacity sk_hall_1 sk_room_1 $g $u)", steps=1500), [])   # no link, no comparison

    def test_a_denied_figure_is_denied_in_the_unit_the_text_leaves_out(self):
        """The main hall seats 300 people and the side room does not seat 120. / … did not seat at least 120."""
        hall, link = f"(: m1 (Measure sk_hall_1 capacity 300 person) {TV})", "(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.99 0.9))"
        denied = [hall, f"(: s1_not (Not (Measure sk_room_1 capacity 120 unspecified)) {TV})"]
        h = kb(denied + [link])
        self.near(values(h, "(Measure sk_room_1 capacity 120 unspecified)"), 0.0, 0.99)            # the denial as stated
        self.near(values(h, "(Measure sk_room_1 capacity 120 person)"), 0.01, 0.9)                 # … and in the understood unit
        self.near(values(h, "(Not (Measure sk_room_1 capacity 120 person))"), 0.99, 0.9)
        self.assertEqual(values(h, "(Measure sk_room_1 capacity 130 person)"), [])                 # another figure: nothing
        self.assertEqual(values(kb(denied), "(Measure sk_room_1 capacity 120 person)"), [])        # no link: nothing
        self.near(values(kb(denied + [link.replace("(STV 0.99 0.9)", "(STV 0.8 0.9)")]), "(Measure sk_room_1 capacity 120 person)"), 0.2, 0.9)
        past = [hall, f"(: s1_not (Not (Past (MeasureAtLeast sk_room_1 capacity 120 unspecified))) {TV})", link]
        self.near(values(kb(past), "(Past (MeasureAtLeast sk_room_1 capacity 120 person))"), 0.01, 0.9)

    def test_a_question_nothing_derives_gets_no_answer_once_the_predicates_are_declared(self):
        for goal in ("(Agent sk_wash_1 sk_pieter_1)", "(Member sk_marisol_1 glazier)", "(Member sk_marisol_1 potter)"):
            self.assertEqual(values(kb(WASH), goal), [], goal)
        self.assertEqual(values(kb(PLACES[:2] + [f"(: p9 (LocatedIn sk_mill_1 sk_town_1) {TV})"]), "(LocatedIn sk_shed_1 sk_town_1)"), [])
        prior = values(kb(WASH, declare=False), "(Agent sk_wash_1 sk_pieter_1)")   # undeclared: a prior, at almost no confidence
        self.assertTrue(prior and prior[0][1] < 0.05, prior)


if __name__ == "__main__":
    unittest.main()
