"""The catalog's seeded rules on the chainer: loaded from the file beside emitted statements, they
derive what they promise and carry a premise's truth value (the conditional form).

The facts and the patterns of every test are written in the emitter's notation. The engine — upstream PeTTaChainer
master — gets the rules file generated for it, and the facts and patterns in its own spelling, in an engine built as
its consumer protocol says (``tmpl.reason.lowered``, ``tmpl.answers.chainer``).

KNOWN GAPS OF UPSTREAM MASTER. What that engine does not do yet stays in the test that shows it, inside ``with
self.gap("why"):`` — what the rules mean it to answer, written as an ordinary assertion. The block is
EXPECTED to fail (measured on that engine's commit 33cca343): the failure is noted and the test goes on — and a block
that passes fails its test, saying that the gap has closed and the block should come out. The gaps met in a run
are listed when the tests are done.

Needs the chainer's own environment; skipped elsewhere:
    cd <PeTTaChainer checkout> && .venv/bin/python <this file>
"""
from __future__ import annotations

import contextlib
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))

from tmpl import answers as A, lower_pettachainer as LP, reason as R  # noqa: E402  (pure Python: runs in the chainer's environment too)

try:
    from pettachainer import PeTTaChainer
except Exception:  # not the chainer's environment
    PeTTaChainer = None

TARGET = A.installed_target()                     # upstream master, or None: no chainer runs here, or another one does
RULES = os.path.join(HERE, os.pardir, "generated", "seeded_rules.pettachainer-master.metta")
GAPS: list = []                                   # (test, why): the known gaps of upstream master met in this run
BAND_GAP = "a band in a question: upstream master has no band in a truth value, the query raises"


def rules() -> list[str]:
    out, depth, start = [], 0, None
    text = "\n".join(ln for ln in open(RULES, encoding="utf-8").read().splitlines() if not ln.strip().startswith(";"))
    for i, ch in enumerate(text):
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and start is not None:
                out.append(text[start:i + 1])
                start = None
    return out


def tv(result):
    m = re.search(r"\(STV ([0-9.e-]+) ([0-9.e-]+)\)\)$", result[0]) if result else None
    return (float(m.group(1)), float(m.group(2))) if m else None


class SeededRulesOnTheEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if PeTTaChainer is None:
            raise unittest.SkipTest("pettachainer not importable: run inside the chainer's environment")
        try:                                                     # the package may import where its interpreter cannot run
            h = PeTTaChainer()
            h.add_atom("(: smoke (Member a b) (STV 1.0 0.99))")
            if not h.query("(: $prf (Member a b) $tv)", steps=10, timeout_sec=0):
                raise RuntimeError("no answer to a stored fact")
        except Exception as exc:
            raise unittest.SkipTest(f"the chainer does not run here: {exc}")
        if TARGET is None:
            raise unittest.SkipTest("needs upstream PeTTaChainer master: the chainer installed here is another engine")

    @classmethod
    def tearDownClass(cls):
        if GAPS:
            print(f"\nknown gaps of upstream master met in this run: {len(GAPS)}")
            for test, why in GAPS:
                print(f"   {test}: {why}")

    def space(self, facts):
        """A knowledge base with the facts and the rules file, built as the engine's consumer protocol says: the
        predicates and the specializing heads declared, the rules, the facts' class symbols declared, then the
        facts in that engine's spelling with the definitions of their narrowed classes."""
        low = R.lowered(facts, [], LP.MASTER)
        h = A.chainer(LP.predicates(LP.MASTER), LP.specializing(LP.MASTER))
        for a in rules():
            h.add_atom(a)
        for name in low["classes"]:
            h.set_positive_only_predicate(name)
        for a in low["statements"] + low["definitions"]:
            h.add_atom(a)
        return h

    def pattern(self, pattern: str) -> str:
        """A pattern in the engine's spelling (``tmpl.lower_pettachainer.query``)."""
        return A.render(A.parse(LP.query(A.parse(pattern), LP.MASTER))[2])

    def query(self, h, pattern, steps=400):
        """A proof query; ``steps`` is the chainer's budget — 400 covers two derivation hops, a
        lexicon chain through a unit, a gap, a dimension and a pole needs about 4000."""
        return h.query(f"(: $prf {self.pattern(pattern)} $tv)", steps=steps, timeout_sec=0)

    def band(self, h, pattern, lo, hi, steps=400):
        """A band query: the pattern asked at a strength within [lo, hi]."""
        return [str(x) for x in (h.query(f"(: $prf {self.pattern(pattern)} (STV (Band {lo} {hi}) $c))", steps=steps, timeout_sec=0) or [])]

    def shows(self, answer: str, atom: str) -> bool:
        """Whether an answer's text holds the atom: as written, or — upstream master prints a class atom inside a
        term as ``(class x)`` — in that form."""
        if atom in answer:
            return True
        m = re.fullmatch(r"\(Member (\S+) (\S+)\)", atom)
        return bool(m and f"({m.group(2)} {m.group(1)})" in answer)

    @contextlib.contextmanager
    def gap(self, why: str):
        """A known gap of upstream master (the module doc): the block is expected to fail — an assertion, or
        the engine's own error —, which is noted; a block that passes fails the test."""
        try:
            yield
        except Exception as exc:  # noqa: BLE001 — the gap, as recorded
            GAPS.append((self._testMethodName, f"{why} [{type(exc).__name__}]"))
            return
        self.fail(f"upstream master passes what is recorded as its gap — {why}: take the gap out of this test")

    def test_every_rule_is_a_conditional(self):
        """Every implication in the generated file is a conditional whose negative branch has almost no
        confidence; the lexicon facts beside them are ground statements with a plain STV."""
        for r in rules():
            self.assertNotIn("(Equivalence ", r, r)                              # no such link on this engine
            if "(BiImplication " in r:
                self.assertIn("$", r, r)                                         # an equivalence rule: variables, and a two-way
                self.assertTrue(r.rstrip().endswith("(CTV (STV 1.0 0.99) (STV 0.0 1.0)))"), r)   # conditional whose denied side denies the other
                continue
            if "(Implication " not in r:
                self.assertNotIn("$", r, r)                                      # a fact: no variables
                self.assertTrue(r.rstrip().endswith("(STV 1.0 0.99))"), r)
                continue
            self.assertIn("(CTV (STV ", r, r)                                    # a negative branch that states nothing:
            self.assertTrue(r.rstrip().endswith("(STV 0.0 0.001)))"), r)        # with almost no confidence (tmpl.rules)

    def test_named_result_holds_afterwards(self):
        h = self.space(['(: n1 (Name sk_teodor_1 "Teodor") (STV 1.0 0.99))',
                        '(: c1_member (Member sk_become_1 become) (STV 1.0 0.99))',
                        '(: c1_patient (Patient sk_become_1 sk_teodor_1) (STV 1.0 0.99))',
                        '(: c1_result (Result sk_become_1 (Member sk_teodor_1 locksmith)) (STV 1.0 0.99))',
                        '(: c1_past (Past sk_become_1) (STV 1.0 0.99))'])
        res = self.query(h, "(Member sk_teodor_1 locksmith)")
        self.assertTrue(res and "(by result_holds" in res[0])
        s, c = tv(res)
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertGreater(c, 0.85)

    def test_coref_carries_the_link_strength(self):
        base = ['(: p1_exp (Experiencer sk_like_1 sk_he_1) (STV 1.0 0.99))']
        h = self.space(base + ['(: c1 (Coref sk_he_1 sk_bob_1) (STV 0.95 0.9))'])
        s, c = tv(self.query(h, "(Experiencer sk_like_1 sk_bob_1)"))
        self.assertAlmostEqual(s, 0.95, places=2)                  # the premise's strength, not 1.0
        self.assertGreater(c, 0.85)                                 # not collapsed
        h = self.space(base + ['(: c1 (Coref sk_he_1 sk_bob_1) (STV 1.0 0.3))'])
        s, c = tv(self.query(h, "(Experiencer sk_like_1 sk_bob_1)"))
        self.assertLess(c, 0.4)                                     # a weak link gives a weak conclusion
        two = self.space(base + ['(: c1 (Coref sk_he_1 sk_bob_1) (STV 0.7 0.9))',
                                 '(: c2 (Coref sk_he_1 sk_teodor_1) (STV 0.3 0.9))'])
        bob = tv(self.query(two, "(Experiencer sk_like_1 sk_bob_1)"))
        teo = tv(self.query(two, "(Experiencer sk_like_1 sk_teodor_1)"))
        self.assertAlmostEqual(bob[0], 0.7, places=2)
        self.assertAlmostEqual(teo[0], 0.3, places=2)
        sym = self.space(['(: e1_agent (Agent sk_eat_1 sk_bob_1) (STV 1.0 0.99))', '(: c1 (Coref sk_he_1 sk_bob_1) (STV 0.95 0.9))'])
        self.assertTrue(self.query(sym, "(Agent sk_eat_1 sk_he_1)"))   # through the symmetry rule
        self.assertFalse(self.query(self.space(base), "(Experiencer sk_like_1 sk_bob_1)"))   # no link, nothing

    def test_sealed_complements_derive_at_the_matrix_tense(self):
        """An entailing event's sealed Theme is derived with the event's tense on the clause's
        event; a precluding event's is derived denied; an unmarked event derives nothing. Runs
        once the chainer projects a bound sealed term (the rules are pending until then)."""
        if not any(r.startswith("(: theme_entailed") for r in rules()):           # listed as not written in the file's header
            self.skipTest("not written for this engine (it cannot name the event inside a sealed clause: clause-event)")
        manage = ['(: n1 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))',
                  '(: x1 (Member sk_shed_1 shed) (STV 1.0 0.99))',
                  '(: e1_member (Member sk_manage_1 manage) (STV 1.0 0.99))',
                  '(: e1_agent (Agent sk_manage_1 sk_lamine_1) (STV 1.0 0.99))',
                  '(: e1_theme (Theme sk_manage_1 (And (Member sk_open_1 open) (Agent sk_open_1 sk_lamine_1) (Patient sk_open_1 sk_shed_1))) (STV 1.0 0.99))',
                  '(: e1_past (Past sk_manage_1) (STV 1.0 0.99))']
        h = self.space(manage + ['(: e1_entails (Entails sk_manage_1) (STV 1.0 0.99))'])
        res = self.query(h, "(Past sk_open_1)")
        self.assertTrue(res and "theme_entailed_past" in res[0], res)
        self.assertGreater(tv(res)[1], 0.85)
        self.assertTrue(self.query(h, "(Patient sk_open_1 sk_shed_1)"))
        self.assertFalse(self.query(self.space(manage), "(Member sk_open_1 open)"))        # no marker: a plain try
        fail = ['(: n1 (Name sk_teodor_1 "Teodor") (STV 1.0 0.99))',
                '(: e1_member (Member sk_fail_1 fail) (STV 1.0 0.99))',
                '(: e1_theme (Theme sk_fail_1 (And (Member sk_arrive_1 arrive) (Agent sk_arrive_1 sk_teodor_1))) (STV 1.0 0.99))',
                '(: e1_past (Past sk_fail_1) (STV 1.0 0.99))',
                '(: e1_precludes (Precludes sk_fail_1) (STV 1.0 0.99))']
        h = self.space(fail)
        denied = self.query(h, "(Not (And (Member sk_arrive_1 arrive) (Agent sk_arrive_1 sk_teodor_1) (Past sk_arrive_1)))")
        self.assertTrue(denied and "theme_precluded_past" in denied[0], denied)
        self.assertFalse(self.query(h, "(Member sk_arrive_1 arrive)"))

    def test_a_continued_state_derives_in_the_tense_it_is_sealed_in(self):
        """A continuation of a state (remained closed, stays in the hut) seals the state in its own
        tense and is marked (Continues e): state_continued derives it as sealed — no tense on the
        thing itself, no untensed copy —; under a negation nothing follows."""
        mill = ['(: x1 (Member sk_mill_1 mill) (STV 1.0 0.99))',
                '(: e1_member (Member sk_remain_1 remain) (STV 1.0 0.99))',
                '(: e1_theme (Theme sk_remain_1 (Past (Member sk_mill_1 closed))) (STV 1.0 0.99))',
                '(: e1_continues (Continues sk_remain_1) (STV 1.0 0.99))',
                '(: e1_past (Past sk_remain_1) (STV 1.0 0.99))']
        h = self.space(mill)
        res = self.query(h, "(Past (Member sk_mill_1 closed))")
        self.assertTrue(res and "state_continued" in res[0], res)
        self.assertGreater(tv(res)[1], 0.85)
        self.assertFalse(self.query(h, "(Past sk_mill_1)"))
        self.assertFalse(self.query(h, "(Member sk_mill_1 closed)"))
        hut = ['(: x1 (Member sk_ferret_1 ferret) (STV 1.0 0.99))',
               '(: e1_member (Member sk_remain_1 remain) (STV 1.0 0.99))',
               '(: e1_theme (Theme sk_remain_1 (LocatedIn sk_ferret_1 sk_hut_1)) (STV 1.0 0.99))',
               '(: e1_continues (Continues sk_remain_1) (STV 1.0 0.99))']
        self.assertTrue(self.query(self.space(hut), "(LocatedIn sk_ferret_1 sk_hut_1)"))
        denied = ['(: x1 (Member sk_mill_1 mill) (STV 1.0 0.99))',
                  '(: s1 (Not (And (Member sk_remain_1 remain) (Theme sk_remain_1 (Past (Member sk_mill_1 closed))) (Continues sk_remain_1) (Past sk_remain_1))) (STV 1.0 0.99))']
        self.assertFalse(self.query(self.space(denied), "(Past (Member sk_mill_1 closed))"))

    def test_dates_resolve_against_the_anchor(self):
        facts = ['(: t1 (Time sk_bake_1 sk_time_1) (STV 1.0 0.99))',
                 '(: t1b (BeforeBy sk_time_1 sk_now_1 1 day) (STV 1.0 0.99))',
                 '(: ny (Year sk_now_1 2026) (STV 1.0 0.99))', '(: nm (Month sk_now_1 october) (STV 1.0 0.99))',
                 '(: nd (Day sk_now_1 18) (STV 1.0 0.99))']
        h = self.space(facts)
        res = self.query(h, "(Day sk_time_1 $d)")
        self.assertTrue(res and "(Day sk_time_1 17)" in res[0])
        self.assertTrue(any("(Month sk_time_1 october)" in r for r in self.query(h, "(Month sk_time_1 $m)")))
        after = self.space([f.replace("(BeforeBy sk_time_1 sk_now_1 1 day)", "(BeforeBy sk_now_1 sk_time_1 1 day)") for f in facts])
        self.assertTrue(any("(Day sk_time_1 19)" in r for r in self.query(after, "(Day sk_time_1 $d)")))
        self.assertFalse(self.query(self.space(facts[:2]), "(Day sk_time_1 $d)"))      # no anchor fields

    def test_an_offset_from_an_event_reads_the_events_time(self):
        """The sound check is two days before the concert. The concert is on the 10th of March."""
        facts = ['(: t1 (BeforeBy sk_time_1 sk_concert_1 2 day) (STV 1.0 0.99))', '(: t2 (Time sk_concert_1 sk_time_2) (STV 1.0 0.99))',
                 '(: t3 (Day sk_time_2 10) (STV 1.0 0.99))', '(: t4 (Month sk_time_2 march) (STV 1.0 0.99))']
        h = self.space(facts)
        res = self.query(h, "(Day sk_time_1 $d)")
        self.assertTrue(res and "(Day sk_time_1 8)" in res[0], res)
        self.assertTrue(any("(Month sk_time_1 march)" in r for r in self.query(h, "(Month sk_time_1 $m)")))
        after = self.space([facts[0].replace("(BeforeBy sk_time_1 sk_concert_1 2 day)", "(BeforeBy sk_concert_1 sk_time_1 2 day)")] + facts[1:])
        self.assertTrue(any("(Day sk_time_1 12)" in r for r in self.query(after, "(Day sk_time_1 $d)")))
        self.assertFalse(self.query(self.space(facts[:2]), "(Day sk_time_1 $d)"))        # the event's time has no day
        # across two sentences the second mention of the concert is a witness of its own, linked to the first
        linked = self.space([facts[0], '(: t2 (Time sk_concert_2 sk_time_2) (STV 1.0 0.99))',
                             '(: c1 (Coref sk_concert_2 sk_concert_1) (STV 0.99 0.9))'] + facts[2:])
        self.assertTrue(any("(Day sk_time_1 8)" in r for r in self.query(linked, "(Day sk_time_1 $d)")))

    def test_a_fact_stated_in_the_past_is_read_in_the_past(self):
        """A state is stated flat in the present and under its tense otherwise. A rule over ONE such fact reads it
        in the past too — a unit converts, a property and a place cross a coreference link, a pole flips, the top of
        a class ranks first, between reads both ways — and concludes in the past, never about now, at the rule's own
        reliability."""
        tv99 = "(STV 1.0 0.99)"
        h = self.space([f"(: m1 (Past (Measure sk_rope_1 long 300 centimetre)) {tv99})",
                        "(: c1 (Coref sk_it_1 sk_quilt_1) (STV 0.99 0.9))", f"(: c2 (Past (Member sk_it_1 blue)) {tv99})",
                        f"(: c3 (Past (LocatedIn sk_it_1 sk_shed_1)) {tv99})",
                        f"(: s1 (Past (More short sk_bob_1 sk_ann_1)) {tv99})",
                        f"(: s2 (Past (Most tall sk_mira_1 player)) {tv99})",
                        f"(: b1 (Past (Between sk_inn_1 sk_mill_1 sk_ford_1)) {tv99})"])
        metres = self.query(h, "(Past (Measure sk_rope_1 long $m metre))", steps=1500)
        self.assertTrue(metres and " 3.0 " in metres[0] and "unit_measure_past" in metres[0], metres)
        self.assertFalse(self.query(h, "(Measure sk_rope_1 long $m metre)", steps=1500))               # nothing about now
        blue = self.query(h, "(Past (Member sk_quilt_1 blue))")
        self.assertTrue(blue and "coref_member_past" in blue[0], blue)
        self.assertAlmostEqual(tv(blue)[0], 0.99, places=2)                                            # the link's value
        self.assertAlmostEqual(tv(blue)[1], 0.9, places=2)
        self.assertFalse(self.query(h, "(Member sk_quilt_1 blue)"))
        self.assertTrue(self.query(h, "(Past (LocatedIn sk_quilt_1 sk_shed_1))"))
        self.assertTrue(self.query(h, "(Past (More tall sk_ann_1 sk_bob_1))"))                         # the pole, in the past
        self.assertFalse(self.query(h, "(More tall sk_ann_1 sk_bob_1)"))
        self.assertTrue(self.query(h, "(Past (Ordinal sk_mira_1 1 tall player))"))
        self.assertTrue(self.query(h, "(Past (Between sk_inn_1 sk_ford_1 sk_mill_1))"))

    def test_two_facts_stated_in_the_past_are_read_together_only_as_a_default(self):
        """Two things said in the past need not have held together, so a rule over TWO stated facts reads them under
        one tense as a default at the catalog's weakest claim kind (0.9 at 0.7): a chain of past places, two past
        measures, the top of a past class against a past member. A stated fact keeps its own value, a stated denial
        overrides the default, and a past fact never meets a flat one."""
        tv99 = "(STV 1.0 0.99)"
        places = [f"(: p1 (Past (LocatedIn sk_mixer_1 sk_booth_1)) {tv99})", f"(: p2 (Past (LocatedIn sk_booth_1 sk_hall_1)) {tv99})"]
        h = self.space(places + [f"(: p3 (LocatedIn sk_hall_1 sk_town_1) {tv99})",
                                 f"(: m1 (Past (Measure sk_cable_1 long 300 centimetre)) {tv99})",
                                 f"(: m2 (Past (Measure sk_rope_1 long 2 metre)) {tv99})",
                                 f"(: s1 (Past (Most old sk_lamine_1 glazier)) {tv99})", f"(: s2 (Past (Member sk_bob_1 glazier)) {tv99})"])
        hall = self.query(h, "(Past (LocatedIn sk_mixer_1 sk_hall_1))", steps=1500)
        self.assertTrue(hall and "located_trans_past" in hall[0], hall)
        self.assertAlmostEqual(tv(hall)[0], 0.9, places=2)
        self.assertAlmostEqual(tv(hall)[1], 0.7, places=2)
        self.assertAlmostEqual(tv(self.query(h, "(Past (LocatedIn sk_mixer_1 sk_booth_1))"))[1], 0.99, places=2)   # as stated
        self.assertFalse(self.query(h, "(LocatedIn sk_mixer_1 sk_hall_1)", steps=1500))                # nothing about now
        self.assertFalse(self.query(h, "(Past (LocatedIn sk_mixer_1 sk_town_1))", steps=1500))         # the hall IS in the town:
        self.assertFalse(self.query(h, "(LocatedIn sk_mixer_1 sk_town_1)", steps=1500))                # not said of then
        longer = self.query(h, "(Past (More long sk_cable_1 sk_rope_1))", steps=4000)                  # 300 cm against 2 m
        self.assertTrue(longer and "measure_moreby_past" in longer[0], longer)
        self.assertAlmostEqual(tv(longer)[0], 0.9, places=2)
        self.assertFalse(self.query(h, "(More long sk_cable_1 sk_rope_1)", steps=4000))
        older = self.query(h, "(Past (More old sk_lamine_1 sk_bob_1))", steps=1500)
        self.assertTrue(older and "most_exceeds_past" in older[0], older)
        denied = self.space(places + [f"(: p9 (Not (Past (LocatedIn sk_mixer_1 sk_hall_1))) {tv99})"])
        no = self.query(denied, "(Past (LocatedIn sk_mixer_1 sk_hall_1))", steps=1500)
        self.assertTrue(no and tv(no)[0] < 0.1, no)                                                    # what is stated wins

    def test_a_link_carries_a_measure_a_part_and_an_order(self):
        """The rope is new. It is 3 metres long. The beam is 2 metres long. — and the other facts said of a mention."""
        link = "(: k1 (Coref sk_it_1 sk_rope_1) (STV 0.99 0.9))"
        ropes = [link, "(: m1 (Measure sk_it_1 long 3 metre) (STV 1.0 0.99))", "(: m2 (Measure sk_beam_1 long 2 metre) (STV 1.0 0.99))"]
        h = self.space(ropes)
        s, c = tv(self.query(h, "(Measure sk_rope_1 long 3 metre)"))
        self.assertAlmostEqual(s, 0.99, places=2)
        self.assertGreater(c, 0.85)
        gap = self.query(self.space(ropes), "(MoreBy long sk_rope_1 sk_beam_1 $g $u)", steps=1500)
        self.assertTrue(any("(MoreBy long sk_rope_1 sk_beam_1 1" in a for a in gap), gap)
        said = {"(More tall sk_it_1 sk_bob_1)": "(More tall sk_rope_1 sk_bob_1)", "(More tall sk_cal_1 sk_it_1)": "(More tall sk_cal_1 sk_rope_1)",
                "(Ordinal sk_it_1 2 long cord)": "(Ordinal sk_rope_1 2 long cord)", "(PartOf sk_knot_1 sk_it_1)": "(PartOf sk_knot_1 sk_rope_1)",
                "(BeforeBy sk_talk_1 sk_it_1 2 day)": "(BeforeBy sk_talk_1 sk_rope_1 2 day)",
                "(LocatedIn sk_hook_1 sk_it_1)": "(LocatedIn sk_hook_1 sk_rope_1)",
                "(PartOf sk_it_1 sk_kit_1)": "(PartOf sk_rope_1 sk_kit_1)",
                "(Before sk_it_1 sk_show_1)": "(Before sk_rope_1 sk_show_1)", "(BeforeBy sk_it_1 sk_show_1 2 day)": "(BeforeBy sk_rope_1 sk_show_1 2 day)",
                "(Past (MeasureAtMost sk_it_1 weight 4 kilogram))": "(Past (MeasureAtMost sk_rope_1 weight 4 kilogram))"}
        h = self.space([link] + [f"(: f{i} {fact} (STV 1.0 0.99))" for i, fact in enumerate(said)])

        def carried(question):
            got = self.query(h, question, steps=1500)
            self.assertTrue(got, question)
            self.assertAlmostEqual(tv(got)[0], 0.99, places=2, msg=question)

        second_place = {"(PartOf sk_knot_1 sk_rope_1)", "(LocatedIn sk_hook_1 sk_rope_1)"}    # the whole of a part, the place of a thing
        for fact, question in said.items():
            if question in second_place:
                with self.gap("the link rule for a relation's second place is not written for upstream master: with both "
                              f"places written it counts a chain through a linked mention twice — {question}"):
                    carried(question)
            else:
                carried(question)
        self.assertFalse(self.query(self.space(ropes[1:]), "(Measure sk_rope_1 long 3 metre)"))          # no link, no measure

    def test_a_chain_through_a_linked_mention_is_counted_once(self):
        """The mixer was in the booth. The booth was in the main hall. / The lid was part of the box. It was in the shed.
        — the second booth and the pronoun are mentions of their own, linked to the first. With the link rules for
        both places of a relation the middle term is resolved from either fact: two proofs of one conclusion from the
        same statements, read as one piece of evidence — the default it is, the link's strength taken off."""
        chain = ["(: p1 (Past (LocatedIn sk_mixer_1 sk_booth_1)) (STV 1.0 0.99))", "(: p2 (Past (LocatedIn sk_booth_2 sk_hall_1)) (STV 1.0 0.99))",
                 "(: k1 (Coref sk_booth_2 sk_booth_1) (STV 0.99 0.9))",
                 "(: q1 (Past (PartOf sk_lid_1 sk_box_1)) (STV 1.0 0.99))", "(: q2 (Past (LocatedIn sk_it_1 sk_shed_1)) (STV 1.0 0.99))",
                 "(: k2 (Coref sk_it_1 sk_box_1) (STV 0.99 0.9))"]
        h = self.space(chain)
        for question in ("(Past (LocatedIn sk_mixer_1 sk_hall_1))", "(Past (LocatedIn sk_lid_1 sk_shed_1))"):
            got = self.query(h, question, steps=1500)
            self.assertTrue(got, question)
            self.assertAlmostEqual(tv(got)[0], 0.891, delta=0.01, msg=question)
            self.assertAlmostEqual(tv(got)[1], 0.715, delta=0.01, msg=question)

    def test_a_unit_the_text_leaves_out_is_read_at_the_links_strength(self):
        """The main hall seats 300 people and the side room seats 120."""
        halls = ["(: m1 (Measure sk_hall_1 capacity 300 person) (STV 1.0 0.99))", "(: m2 (Measure sk_room_1 capacity 120 unspecified) (STV 1.0 0.99))"]
        linked = halls + ["(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.99 0.9))"]
        s, c = tv(self.query(self.space(linked), "(Measure sk_room_1 capacity 120 person)"))
        self.assertAlmostEqual(s, 0.99, places=2)
        self.assertGreater(c, 0.85)
        gap = self.query(self.space(linked), "(MoreBy capacity sk_hall_1 sk_room_1 $g $u)", steps=1500)
        self.assertTrue(any("(MoreBy capacity sk_hall_1 sk_room_1 180 person)" in a.replace("180.0", "180") for a in gap), gap)
        likely = halls + ["(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.8 0.9))"]
        self.assertAlmostEqual(tv(self.query(self.space(likely), "(Measure sk_room_1 capacity 120 person)"))[0], 0.8, places=2)
        self.assertFalse(self.query(self.space(halls), "(MoreBy capacity sk_hall_1 sk_room_1 $g $u)", steps=1500))   # no link, no comparison

    def test_a_denied_figure_is_denied_in_the_unit_the_text_leaves_out(self):
        """The main hall seats 300 people and the side room does not seat 120. — the denial stands beside the link; the
        rules for a stated figure conclude nothing from a denied one, so the denial has rules of its own."""
        hall = "(: m1 (Measure sk_hall_1 capacity 300 person) (STV 1.0 0.99))"
        link = "(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.99 0.9))"
        denied = [hall, "(: s1_not (Not (Measure sk_room_1 capacity 120 unspecified)) (STV 1.0 0.99))"]
        h = self.space(denied + [link])
        s, c = tv(self.query(h, "(Measure sk_room_1 capacity 120 person)"))                    # asked with the unit in place: no,
        self.assertAlmostEqual(s, 0.01, places=2)                                              # at the link's strength
        self.assertGreater(c, 0.85)
        s, c = tv(self.query(h, "(Measure sk_room_1 capacity 120 unspecified)"))               # the denial as stated
        self.assertAlmostEqual(s, 0.0, places=2)
        self.assertGreater(c, 0.95)
        self.assertFalse(self.query(h, "(Measure sk_room_1 capacity 130 person)"))             # another figure: nothing
        self.assertFalse(self.query(self.space(denied), "(Measure sk_room_1 capacity 120 person)"))    # no link: nothing
        likely = denied + ["(: m2_impliedunit (ImpliedUnit sk_room_1 capacity person) (STV 0.8 0.9))"]
        self.assertAlmostEqual(tv(self.query(self.space(likely), "(Measure sk_room_1 capacity 120 person)"))[0], 0.2, places=2)
        for stated, asked in (("(Not (Past (Measure sk_room_1 capacity 120 unspecified)))", "(Past (Measure sk_room_1 capacity 120 person))"),
                              ("(Not (MeasureAtLeast sk_room_1 capacity 120 unspecified))", "(MeasureAtLeast sk_room_1 capacity 120 person)"),
                              ("(Not (Future (MeasureAtMost sk_room_1 capacity 120 unspecified)))", "(Future (MeasureAtMost sk_room_1 capacity 120 person))")):
            s, c = tv(self.query(self.space([hall, f"(: s1_not {stated} (STV 1.0 0.99))", link]), asked))
            self.assertAlmostEqual(s, 0.01, places=2, msg=asked)
            self.assertGreater(c, 0.85, asked)
        with self.gap("a conditional passes a premise's strength on at the premise's confidence whenever that strength is above 0: the "
                      "figure denied in the understood unit is a premise at 0.01 for the rule of differences, and the ordering it feeds "
                      "is then DENIED — that the hall seats more than the room, (0.01 0.83) — where a denied figure says nothing of "
                      "the ordering (a figure denied outright, a premise at strength 0, leaves it at confidence 1e-06)"):
            more = self.query(h, "(More capacity sk_hall_1 sk_room_1)", steps=1500)
            self.assertFalse(more and tv(more)[1] > 0.05, more)

    def test_an_abbreviated_unit_converts_like_the_unit_it_stands_for(self):
        h = self.space(['(: m1 (Measure sk_amp_1 weight 12 kg) (STV 1.0 0.99))', '(: m2 (Measure sk_plank_1 long 30 cm) (STV 1.0 0.99))',
                        '(: m3 (Measure sk_beam_1 long 2 m) (STV 1.0 0.99))'])
        kilos = self.query(h, "(Measure sk_amp_1 weight $n kilogram)", steps=1500)
        self.assertTrue(kilos and " 12.0 " in kilos[0], kilos)
        metres = self.query(h, "(Measure sk_plank_1 long $n metre)", steps=1500)
        self.assertTrue(metres and " 0.3 " in metres[0], metres)
        self.assertTrue(self.query(h, "(More long sk_beam_1 sk_plank_1)", steps=4000))                 # 2 m against 30 cm

    def test_frequency_rule_instantiates_on_a_stated_time(self):
        """A frequency rule quantifies over a class of times; a stated time joins it through the
        weekday_class bridge (a weekday field puts the time in the weekday's class) or its stated
        granularity, and the episode is a function of the occasion. A time of another class gets
        nothing."""
        facts = ['(: n1 (Name sk_ottoline_1 "Ottoline") (STV 1.0 0.99))',
                 '(: f1 (Implication (Member $x sunday) (And (Member (sk_swim $x) swim) (Agent (sk_swim $x) sk_ottoline_1) (Time (sk_swim $x) $x))) (STV 1.0 0.9))',
                 '(: t2 (Weekday sk_time_2 sunday) (STV 1.0 0.99))',
                 '(: t3 (Weekday sk_time_3 monday) (STV 1.0 0.99))']
        h = self.space(facts)
        res = self.query(h, "(Agent (sk_swim sk_time_2) sk_ottoline_1)")
        self.assertTrue(res, res)
        s, c = tv(res)
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertGreater(c, 0.8)
        self.assertTrue(self.query(h, "(Time (sk_swim sk_time_2) sk_time_2)"))
        self.assertFalse(self.query(h, "(Agent (sk_swim sk_time_3) sk_ottoline_1)"))     # a Monday: no occasion
        daily = self.space(['(: n1 (Name sk_teodor_1 "Teodor") (STV 1.0 0.99))',
                            '(: f1 (Implication (Member $x day) (And (Member (sk_read $x) read) (Agent (sk_read $x) sk_teodor_1) (Time (sk_read $x) $x))) (STV 1.0 0.9))',
                            '(: t9 (Day sk_time_9 3) (STV 1.0 0.99))', '(: t9m (Month sk_time_9 may) (STV 1.0 0.99))',
                            '(: t9c (Member sk_time_9 day) (STV 1.0 0.99))'])          # the time template states the granularity
        self.assertTrue(self.query(daily, "(Member (sk_read sk_time_9) read)"))          # a date is a day
        self.assertFalse(self.query(daily, "(Member (sk_read sk_time_8) read)"))         # no such time stated
    def test_comparisons_chain_and_a_gap_entails_the_ordering(self):
        """More is transitive, an equative is symmetric, a measured gap entails the plain ordering
        and gaps add along a chain; nothing is derived about the positive property."""
        facts = ['(: c1 (More tall sk_teodor_1 sk_yusra_1) (STV 1.0 0.99))',
                 '(: c2 (More tall sk_yusra_1 sk_lamine_1) (STV 1.0 0.99))',
                 '(: c3 (SameDegree strong sk_yusra_1 sk_lamine_1) (STV 1.0 0.99))',
                 '(: c4 (MoreBy old sk_yusra_1 sk_teodor_1 2 year) (STV 1.0 0.99))',
                 '(: c5 (MoreBy old sk_teodor_1 sk_lamine_1 3 year) (STV 1.0 0.99))']
        h = self.space(facts)
        res = self.query(h, "(More tall sk_teodor_1 sk_lamine_1)")
        self.assertTrue(res and "more_trans" in res[0], res)
        self.assertTrue(self.query(h, "(SameDegree strong sk_lamine_1 sk_yusra_1)"))
        self.assertTrue(self.query(h, "(More old sk_yusra_1 sk_teodor_1)"))
        gap = self.query(h, "(MoreBy old sk_yusra_1 sk_lamine_1 $n year)")
        self.assertTrue(gap and "5 year" in gap[0], gap)
        self.assertFalse(self.query(h, "(Member sk_teodor_1 tall)"))                 # no positive

    def test_a_restricted_rule_fires_on_a_stated_event(self):
        """An adverb with an attachment restricts to the clause's own events: a stated arrival
        gets the noon time, by instantiation of the skolemized time instance."""
        facts = ['(: n1 (Name sk_teodor_1 "Teodor") (STV 1.0 0.99))',
                 '(: f1 (Implication (And (Member $e arrive) (Agent $e sk_teodor_1)) (And (Time $e (sk_time $e)) (Hour (sk_time $e) 12))) (STV 1.0 0.9))',
                 '(: m1 (Member sk_arrive_1 arrive) (STV 1.0 0.99))',
                 '(: m1a (Agent sk_arrive_1 sk_teodor_1) (STV 1.0 0.99))',
                 '(: m1p (Past sk_arrive_1) (STV 1.0 0.99))',
                 '(: m2 (Member sk_arrive_2 arrive) (STV 1.0 0.99))',
                 '(: m2a (Agent sk_arrive_2 sk_yusra_1) (STV 1.0 0.99))']
        h = self.space(facts)
        res = self.query(h, "(Hour (sk_time sk_arrive_1) $h)")
        self.assertTrue(res and "12" in res[0], res)
        self.assertTrue(self.query(h, "(Time sk_arrive_1 (sk_time sk_arrive_1))"))
        self.assertFalse(self.query(h, "(Hour (sk_time sk_arrive_2) $h)"))      # Yusra's arrival: not restricted

    def test_a_superlative_answers_both_ways_about_another_member(self):
        """Lamine is the oldest glazier, Bob is a glazier: Lamine is older than Bob (yes), Bob is
        older than Lamine (no, at strength 0), nothing about Lamine against herself; and a factor
        entails the ordering by its side of one."""
        facts = ['(: n1 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))', '(: n2 (Name sk_bob_1 "Bob") (STV 1.0 0.99))',
                 '(: s1 (Most old sk_lamine_1 glazier) (STV 1.0 0.99))',
                 '(: s1m (Member sk_lamine_1 glazier) (STV 1.0 0.99))',
                 '(: b1 (Member sk_bob_1 glazier) (STV 1.0 0.99))',
                 '(: t1 (TimesAs tall sk_bob_1 sk_lamine_1 0.5) (STV 1.0 0.99))']
        h = self.space(facts)
        yes = self.query(h, "(More old sk_lamine_1 sk_bob_1)")
        self.assertTrue(yes and "most_exceeds" in yes[0], yes)
        self.assertAlmostEqual(tv(yes)[0], 1.0, places=2)
        no = self.query(h, "(More old sk_bob_1 sk_lamine_1)")
        self.assertTrue(no and "most_bounds" in no[0], no)
        self.assertAlmostEqual(tv(no)[0], 0.0, places=2)                           # answered, as a no
        with self.gap(BAND_GAP):
            self.assertTrue(self.band(h, "(More old sk_bob_1 sk_lamine_1)", 0.0, 0.05))
        herself = self.query(h, "(More old sk_lamine_1 sk_lamine_1)")              # the bounding rule's own instance for the member
        self.assertTrue(herself and tv(herself)[0] < 0.01, herself)                # herself answers, as a no: nothing exceeds itself
        self.assertTrue(self.query(h, "(More tall sk_lamine_1 sk_bob_1)"))        # half as tall: the reverse ordering
        self.assertFalse(self.query(h, "(More tall sk_bob_1 sk_lamine_1)"))

    def test_a_counterfactual_denies_its_antecedent(self):
        """The sealed antecedent of a counterfactual is derived denied as a whole — the catalog's
        own form for a denied past clause — while neither clause is asserted. The engine does not
        project a negated bundle's conjuncts at strength 0, so the denial is queried as the bundle."""
        facts = ['(: n1 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))',
                 '(: k1 (Counterfactual (And (Member sk_sing_1 sing) (Agent sk_sing_1 sk_lamine_1) (Past sk_sing_1)) (And (Member sk_leave_1 leave) (Agent sk_leave_1 sk_yusra_1) (Past sk_leave_1))) (STV 1.0 0.99))']
        h = self.space(facts)
        denied = self.query(h, "(Not (And (Member sk_sing_1 sing) (Agent sk_sing_1 sk_lamine_1) (Past sk_sing_1)))")
        self.assertTrue(denied and "counterfactual_antecedent_false" in denied[0], denied)
        self.assertGreater(tv(denied)[1], 0.8)
        with self.gap("a conjunct of the denied antecedent is answered at almost no confidence, (0.429 0.002), where "
                      "nothing is asserted of it"):
            self.assertFalse(self.query(h, "(Member sk_sing_1 sing)"))              # not asserted
        self.assertFalse(self.query(h, "(Member sk_leave_1 leave)"))                 # nor the consequent


    def test_a_norm_permits_and_a_prohibition_denies(self):
        """An obligation permits the same sealed act (obligation_permits, at the obligation's
        strength); a stored denial of permission answers the permission at strength 0; a class
        norm instantiates for a stated member and chains to the permission; a class prohibition
        answers the member's permission at 0. The sealed act is never asserted."""
        lock = "(And (Member sk_lock_1 lock) (Agent sk_lock_1 sk_lamine_1) (Patient sk_lock_1 sk_shed_1))"
        h = self.space(['(: n1 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))', '(: x1 (Member sk_shed_1 shed) (STV 1.0 0.99))',
                        f'(: s1 (Obligated {lock}) (STV 1.0 0.99))'])
        res = self.query(h, f"(Permitted {lock})")
        self.assertTrue(res and "obligation_permits" in res[0], res)
        self.assertAlmostEqual(tv(res)[0], 1.0, places=2)
        self.assertFalse(self.query(h, "(Member sk_lock_1 lock)"))                      # sealed, not asserted
        wash = "(And (Member sk_wash_1 wash) (Agent sk_wash_1 sk_teodor_1) (Patient sk_wash_1 sk_quilt_1))"
        weak = self.query(self.space([f'(: s1 (Obligated {wash}) (STV 0.7 0.99))']), f"(Permitted {wash})")
        self.assertAlmostEqual(tv(weak)[0], 0.7, places=2)                             # should: permits at 0.7
        touch = "(And (Member sk_touch_1 touch) (Agent sk_touch_1 sk_lamine_1) (Patient sk_touch_1 sk_spindle_1))"
        h = self.space([f'(: s1 (Not (Permitted {touch})) (STV 1.0 0.99))'])
        no = self.query(h, f"(Permitted {touch})")
        self.assertTrue(no, no)
        self.assertAlmostEqual(tv(no)[0], 0.0, places=2)                                 # answered, as a no
        with self.gap(BAND_GAP):
            self.assertTrue(self.band(h, f"(Permitted {touch})", 0.0, 0.05))
        self.assertFalse(self.query(h, f"(Obligated {touch})"))
        wear = "(And (Member (sk_wear sk_bob_1) wear) (Agent (sk_wear sk_bob_1) sk_bob_1) (Patient (sk_wear sk_bob_1) glove))"
        h = self.space(['(: r1 (Implication (Member $x glazier) (Obligated (And (Member (sk_wear $x) wear) (Agent (sk_wear $x) $x) (Patient (sk_wear $x) glove)))) (STV 1.0 0.99))',
                        '(: k1 (Member sk_bob_1 glazier) (STV 1.0 0.99))'])
        self.assertTrue(self.query(h, f"(Obligated {wear})"))                            # Bob's own obligation
        two = self.query(h, f"(Permitted {wear})")
        self.assertTrue(two and "obligation_permits" in two[0], two)                    # and its permission, two steps
        enter = "(And (Member (sk_enter sk_bob_1) enter) (Agent (sk_enter sk_bob_1) sk_bob_1) (Goal (sk_enter sk_bob_1) sk_barn_1))"
        h = self.space(['(: r1 (Implication (Member $x visitor) (Not (Permitted (And (Member (sk_enter $x) enter) (Agent (sk_enter $x) $x) (Goal (sk_enter $x) sk_barn_1))))) (STV 1.0 0.99))',
                        '(: k1 (Member sk_bob_1 visitor) (STV 1.0 0.99))'])
        self.assertAlmostEqual(tv(self.query(h, f"(Permitted {enter})"))[0], 0.0, places=2)   # a class prohibition: no for Bob


    def test_a_symmetric_relation_is_one_state_with_two_bearers(self):
        """A symmetric stative relation is one state whose two relata are both its Bearer:
        the yes/no question holds in either order, the wh-question names the other bearer, no
        trivial self-binding appears, and a != guard is accepted as a query conjunct. Nothing is
        derived: no rule is involved."""
        h = self.space(['(: n1 (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))', '(: n2 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))',
                        '(: p1_member (Member sk_married_1 married) (STV 1.0 0.99))',
                        '(: p1_bearer (Bearer sk_married_1 sk_yusra_1) (STV 1.0 0.99))',
                        '(: p1_bearer_2 (Bearer sk_married_1 sk_lamine_1) (STV 1.0 0.99))'])
        self.assertTrue(self.query(h, "(And (Member $s married) (Bearer $s sk_lamine_1) (Bearer $s sk_yusra_1))"))   # either order
        who = self.query(h, "(And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s $y))")
        self.assertTrue(who and "sk_lamine_1" in who[0], who)
        self.assertEqual(len(who), 1)                                                            # no self-binding
        self.assertAlmostEqual(tv(who)[0], 1.0, places=2)
        guarded = self.query(h, "(And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s $y) (Compute != (sk_yusra_1 $y) -> true))")
        self.assertTrue(guarded and "sk_lamine_1" in guarded[0], guarded)
        self.assertFalse(self.query(h, "(And (Member $s married) (Bearer $s sk_yusra_1) (Bearer $s sk_teodor_1))"))
        asym = self.space(['(: p1_member (Member sk_depend_1 depend) (STV 1.0 0.99))',
                           '(: p1_bearer (Bearer sk_depend_1 sk_mill_1) (STV 1.0 0.99))',
                           '(: p1_theme (Theme sk_depend_1 sk_stream_1) (STV 1.0 0.99))'])
        self.assertFalse(self.query(asym, "(And (Member $s depend) (Bearer $s sk_stream_1) (Theme $s $y))"))   # asymmetric: one way only
        he = self.space(['(: p1_member (Member sk_son_1 son) (STV 1.0 0.99))',
                         '(: p1_bearer (Bearer sk_son_1 sk_he_1) (STV 1.0 0.99))',
                         '(: p1_theme (Theme sk_son_1 sk_yusra_1) (STV 1.0 0.99))',
                         '(: k1_coref (Coref sk_he_1 sk_bram_1) (STV 1.0 0.99))'])
        self.assertTrue(self.query(he, "(And (Member $s son) (Bearer $s sk_bram_1) (Theme $s sk_yusra_1))"))   # a pronoun's Bearer reaches its antecedent (coref_bearer)

    def test_a_reciprocal_state_reaches_the_members_of_its_group(self):
        """"Yusra fed a ferret, and Lamine fed a ferret. They are different ferrets.": the state of being different
        is borne by the pronoun and marked reciprocal, and the two ferrets are parts of the pronoun. Each part bears
        the state (reciprocal_member_bears), so the question about the two ferrets finds one state with both, at the
        strength of the mark and of the part links. A mark the reader is unsure of gives half of it. With no mark
        nothing reaches a member. An event is left alone: its group fills two roles. An asymmetric relation gets its
        members in the first role only, so nothing is said of a member and itself."""
        parts = ['(: c1_partof (PartOf sk_ferret_1 sk_they_1) (STV 0.99 0.9))', '(: c2_partof (PartOf sk_ferret_2 sk_they_1) (STV 0.99 0.9))']
        state = ['(: p1_member (Member sk_different_1 different) (STV 1.0 0.99))', '(: p1_bearer (Bearer sk_different_1 sk_they_1) (STV 1.0 0.99))']
        both = "(And (Member $s different) (Bearer $s sk_ferret_1) (Bearer $s sk_ferret_2))"
        h = self.space(parts + state + ['(: rc1_reciprocal (Reciprocal sk_different_1) (STV 0.99 0.9))'])
        one = self.query(h, "(Bearer sk_different_1 sk_ferret_1)")
        self.assertTrue(one and "reciprocal_member_bears" in one[0], one)
        s, c = tv(one)
        self.assertAlmostEqual(s, 0.98, places=2)                                              # the mark's 0.99 and the part link's
        self.assertGreater(c, 0.85)
        pair = self.query(h, both, steps=1500)
        self.assertTrue(pair and "sk_different_1" in pair[0], pair)
        self.assertGreater(tv(pair)[0], 0.95)
        self.assertFalse(self.query(h, "(Bearer sk_different_1 sk_teodor_1)"))                 # nobody else bears it
        unsure = self.space(parts + state + ['(: rc1_reciprocal (Reciprocal sk_different_1) (STV 0.5 0.9))'])
        self.assertAlmostEqual(tv(self.query(unsure, "(Bearer sk_different_1 sk_ferret_1)"))[0], 0.495, places=2)
        bare = self.space(parts + state)                                                       # no mark: a state of the group alone
        self.assertFalse(self.query(bare, "(Bearer sk_different_1 sk_ferret_1)"))
        self.assertFalse(self.query(bare, both, steps=1500))
        event = self.space(parts + ['(: v1_member (Member sk_groom_1 groom) (STV 1.0 0.99))', '(: v1_agent (Agent sk_groom_1 sk_they_1) (STV 1.0 0.99))',
                                    '(: v1_patient (Patient sk_groom_1 sk_they_1) (STV 1.0 0.99))', '(: rc1_reciprocal (Reciprocal sk_groom_1) (STV 1.0 0.99))'])
        self.assertFalse(self.query(event, "(Agent sk_groom_1 sk_ferret_1)"))
        self.assertFalse(self.query(event, "(Patient sk_groom_1 sk_ferret_1)"))
        asym = self.space(parts + ['(: p1_member (Member sk_depend_1 depend) (STV 1.0 0.99))', '(: p1_bearer (Bearer sk_depend_1 sk_they_1) (STV 1.0 0.99))',
                                   '(: p1_theme (Theme sk_depend_1 sk_they_1) (STV 1.0 0.99))', '(: rc1_reciprocal (Reciprocal sk_depend_1) (STV 1.0 0.99))'])
        self.assertTrue(self.query(asym, "(Bearer sk_depend_1 sk_ferret_1)"))                  # each depends on another member
        self.assertFalse(self.query(asym, "(Theme sk_depend_1 sk_ferret_1)"))                  # and never, by this rule, on itself


    def test_a_comparison_class_compares_within_it_across_texts(self):
        """A superlative or a rank over a comparison class — the term the program builds from the
        noun phrase, (Narrow city (LocatedIn sk_scotland_1)) — compares only the members its
        defining rule admits from their own atoms; two texts saying the same give the same term
        and rule, so their ranks compare (rank_orders); the top is first (most_rank_one); a
        counted ordinal compares nothing."""
        cls = "(Narrow city (LocatedIn sk_scotland_1))"
        rule = f"(Implication (And (Member $y city) (LocatedIn $y sk_scotland_1)) (Member $y {cls}))"
        h = self.space([f"(: t1_class {rule} (STV 1.0 0.99))", f"(: t2_class {rule} (STV 1.0 0.99))",
                        f"(: s0 (Most large sk_glasgow_1 {cls}) (STV 1.0 0.99))",
                        f"(: s1 (Ordinal sk_x_1 2 large {cls}) (STV 1.0 0.99))", f"(: s2 (Ordinal sk_y_1 3 large {cls}) (STV 1.0 0.99))",
                        "(: k1 (Member sk_aberdeen_1 city) (STV 1.0 0.99))", "(: k2 (LocatedIn sk_aberdeen_1 sk_scotland_1) (STV 1.0 0.99))",
                        "(: k3 (Member sk_london_1 city) (STV 1.0 0.99))", "(: k4 (LocatedIn sk_london_1 sk_england_1) (STV 1.0 0.99))"])
        s, c = tv(self.query(h, "(More large sk_glasgow_1 sk_aberdeen_1)", steps=1500))
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertGreater(c, 0.9)
        self.assertFalse(self.query(h, "(More large sk_glasgow_1 sk_london_1)", steps=1500))        # outside the class: no comparison
        s, c = tv(self.query(h, "(More large sk_x_1 sk_y_1)", steps=1500))                          # ranks from two texts
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertTrue(self.query(h, f"(Ordinal sk_glasgow_1 1 large {cls})"))                    # the top is first
        counted = self.space(["(: s1 (Ordinal sk_a_1 2 album album) (STV 1.0 0.99))", "(: s2 (Ordinal sk_b_1 3 album album) (STV 1.0 0.99))"])
        self.assertFalse(self.query(counted, "(More album sk_a_1 sk_b_1)"))                       # a counted ordinal compares nothing

    def test_a_relational_or_a_period_comparison_class(self):
        """A relational comparison class admits a member through its relation state alone (a
        mayor known only as "the mayor of Calderwick"), not a mayor of another town; a period
        class has no rule, and two texts' stated members compare through most_exceeds."""
        rel = "(Narrow mayor (Relation mayor sk_calderwick_1))"
        rule = f"(Implication (And (Member $s mayor) (Bearer $s $y) (Theme $s sk_calderwick_1)) (Member $y {rel}))"
        h = self.space([f"(: d1 {rule} (STV 1.0 0.99))",
                        "(: a1 (Member sk_mayor_7 mayor) (STV 1.0 0.99))", "(: a2 (Bearer sk_mayor_7 sk_ines_1) (STV 1.0 0.99))",
                        "(: a3 (Theme sk_mayor_7 sk_calderwick_1) (STV 1.0 0.99))",
                        "(: b1 (Member sk_mayor_8 mayor) (STV 1.0 0.99))", "(: b2 (Bearer sk_mayor_8 sk_bob_1) (STV 1.0 0.99))",
                        "(: b3 (Theme sk_mayor_8 sk_aldmoor_1) (STV 1.0 0.99))"])
        self.assertTrue(self.query(h, f"(Member sk_ines_1 {rel})", steps=1500))      # through the relation state
        self.assertFalse(self.query(h, f"(Member sk_bob_1 {rel})", steps=1500))      # another town's mayor: not a member
        per = "(Narrow glazier (Within (Century 17)))"
        p = self.space([f"(: s1 (Most fine sk_lamine_1 {per}) (STV 1.0 0.99))", f"(: m1 (Member sk_lamine_1 {per}) (STV 1.0 0.99))",
                        f"(: s2 (Ordinal sk_teodor_1 2 fine {per}) (STV 1.0 0.99))", f"(: m2 (Member sk_teodor_1 {per}) (STV 1.0 0.99))"])
        s, c = tv(self.query(p, "(More fine sk_lamine_1 sk_teodor_1)", steps=1500))   # two texts' stated members compare
        self.assertAlmostEqual(s, 1.0, places=2)

    def test_a_noun_before_a_noun_is_a_narrowed_class_beside_its_head(self):
        """A harbour pilot is a member of (Narrow pilot (Mod harbour)) and of pilot (the program
        states both): a rule about harbour pilots reaches him and a statement about pilots too; the
        modifiers of his two nouns never cross (a harbour pilot and a river guide is no river
        pilot); a statement about a narrowed class reaches its members only; two texts' superlatives
        over the same modified noun compare (the same term, no rule)."""
        hp, rg = "(Narrow pilot (Mod harbour))", "(Narrow guide (Mod river))"
        fc, fb = "(Narrow cat (Mod farm))", "(Narrow boat (Mod fishing))"
        h = self.space(["(: a1 (Member sk_bram_1 pilot) (STV 1.0 0.99))", f"(: a2 (Member sk_bram_1 {hp}) (STV 1.0 0.99))",
                        "(: a3 (Member sk_bram_1 guide) (STV 1.0 0.99))", f"(: a4 (Member sk_bram_1 {rg}) (STV 1.0 0.99))",
                        f"(: r1 (Implication (Member $x {hp}) (Member $x careful)) (STV 0.9 0.7))",
                        "(: c1 (Inheritance pilot patient) (STV 0.9 0.7))",
                        f"(: c2 (Inheritance {fc} lean) (STV 0.9 0.7))",
                        "(: b1 (Member sk_cat_1 cat) (STV 1.0 0.99))", f"(: b2 (Member sk_cat_1 {fc}) (STV 1.0 0.99))",
                        "(: b3 (Member sk_cat_2 cat) (STV 1.0 0.99))",
                        f"(: s1 (Most old sk_gull_1 {fb}) (STV 1.0 0.99))", f"(: s2 (Ordinal sk_wren_1 2 old {fb}) (STV 1.0 0.99))"])
        s, c = tv(self.query(h, "(Member sk_bram_1 careful)", steps=1500))           # the rule about harbour pilots
        self.assertAlmostEqual(s, 0.9, places=2)
        s, c = tv(self.query(h, "(Member sk_bram_1 patient)", steps=1500))           # the statement about pilots, through the head
        self.assertAlmostEqual(s, 0.9, places=2)
        self.assertFalse(self.query(h, "(Member sk_bram_1 (Narrow pilot (Mod river)))", steps=1500))   # the modifiers never cross
        self.assertTrue(self.query(h, "(Member sk_cat_1 lean)", steps=1500))           # a farm cat
        self.assertFalse(self.query(h, "(Member sk_cat_2 lean)", steps=1500))          # a cat with no modifier: not reached
        s, c = tv(self.query(h, "(More old sk_gull_1 sk_wren_1)", steps=1500))       # two texts, one modified class
        self.assertAlmostEqual(s, 1.0, places=2)

    def test_a_kind_a_list_of_members_and_between(self):
        """A kind word is a property of the class as a whole (ClassProperty, as extinct is) and its
        members are of the of-phrase's class, never of the kind; a relation with a group as its bearer reaches
        each listed member through the distribution; between holds in either order (between_sym)."""
        k = self.space(["(: c1 (Inheritance lurcher dog) (STV 1.0 0.99))", "(: c2 (ClassProperty lurcher breed) (STV 1.0 0.99))",
                        "(: c3 (Member sk_rex_1 lurcher) (STV 1.0 0.99))"])
        s, c = tv(self.query(k, "(Member sk_rex_1 dog)"))                         # a lurcher is a dog
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertFalse(self.query(k, "(Member sk_rex_1 breed)", steps=1500))      # a lurcher is not a breed
        self.assertTrue(self.query(k, "(And (ClassProperty $b breed) (Inheritance $b dog))"))   # which breeds are dogs
        g = self.space(["(: g1 (GroupOf sk_group_1 daughter) (STV 1.0 0.99))",
                        "(: p1 (Member sk_daughter_1 daughter) (STV 1.0 0.99))", "(: p2 (Bearer sk_daughter_1 sk_group_1) (STV 1.0 0.99))",
                        "(: p3 (Theme sk_daughter_1 sk_teodor_1) (STV 1.0 0.99))",
                        "(: d1 (Implication (PartOf $x sk_group_1) (And (Member (sk_daughter $x) daughter) (Bearer (sk_daughter $x) $x) "
                        "(Theme (sk_daughter $x) sk_teodor_1))) (STV 1.0 0.9))",
                        "(: w1 (PartOf sk_ines_1 sk_group_1) (STV 1.0 0.99))", "(: w2 (PartOf sk_wren_1 sk_group_1) (STV 1.0 0.99))"])
        s, c = tv(self.query(g, "(And (Member $s daughter) (Bearer $s sk_wren_1) (Theme $s sk_teodor_1))", steps=1500))
        self.assertAlmostEqual(s, 1.0, places=2)                                    # each listed member: the relation
        b = self.space(["(: a1 (Between sk_feud_1 sk_lamine_1 sk_teodor_1) (STV 1.0 0.99))"])
        s, c = tv(self.query(b, "(Between sk_feud_1 sk_teodor_1 sk_lamine_1)"))     # the other order
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertTrue(self.query(b, "(Between sk_feud_1 $who sk_lamine_1)"))

    def test_two_rules_of_a_text_chain_through_a_role_and_a_link_carries_what_a_rule_derives(self):
        """Every glazier sells vases. Whoever sells vases owns a kiln. Ottoline is a glazier. — Ottoline owns a kiln:
        the second rule's premise asks the Theme that the first rule derives. And: at dusk the ferret chases her
        (she: Yusra) — the Theme a rule derives is carried over the link, as an Agent is."""
        h = self.space([
            "(: g1 (Implication (Member $x glazier) (And (Member (sk_sell $x) sell) (Agent (sk_sell $x) $x) (Theme (sk_sell $x) vase))) (STV 1.0 0.9))",
            "(: g2 (Implication (And (Member $e sell) (Agent $e $x) (Theme $e vase)) (And (Member (sk_own $x $e) own) (Holder (sk_own $x $e) $x) "
            "(Theme (sk_own $x $e) kiln))) (STV 1.0 0.9))",
            "(: m1 (Member sk_ottoline_1 glazier) (STV 1.0 0.99))",
            "(: r1 (Implication (Member $t dusk) (And (Member (sk_chase $t) chase) (Agent (sk_chase $t) sk_ferret_1) (Theme (sk_chase $t) sk_her_1))) (STV 1.0 0.9))",
            "(: r2 (Implication (Member $t dusk) (And (Member (sk_bark $t) bark) (Agent (sk_bark $t) sk_it_1))) (STV 1.0 0.9))",
            "(: t1 (Member sk_dusk_1 dusk) (STV 1.0 0.99))",
            "(: k1 (Coref sk_her_1 sk_yusra_1) (STV 0.99 0.9))", "(: k2 (Coref sk_it_1 sk_dog_1) (STV 0.99 0.9))"])
        sells = self.query(h, "(And (Member $s sell) (Agent $s sk_ottoline_1) (Theme $s vase))")
        self.assertTrue(sells and abs(tv(sells)[1] - 0.892) < 0.01, sells)                    # the first rule alone
        owns = self.query(h, "(And (Member $o own) (Holder $o sk_ottoline_1) (Theme $o kiln))")
        self.assertTrue(owns and tv(owns)[0] > 0.99 and abs(tv(owns)[1] - 0.811) < 0.01, owns)   # two rules, through the Theme
        chased = self.query(h, "(Theme (sk_chase sk_dusk_1) sk_yusra_1)")
        self.assertTrue(chased and abs(tv(chased)[0] - 0.99) < 0.01 and tv(chased)[1] > 0.85, chased)   # a derived Theme over the link
        barked = self.query(h, "(Agent (sk_bark sk_dusk_1) sk_dog_1)")
        self.assertTrue(barked and abs(tv(barked)[0] - 0.99) < 0.01 and tv(barked)[1] > 0.85, barked)   # as a derived Agent is

    def test_events_are_ordered_by_their_dates(self):
        """year_order, month_order and day_order order two events by their stated times — a birth in
        1937 before one in 1950, March before July in one year, the 3rd before the 20th in one month
        — and never the reverse; a who-question finds the earlier one."""
        def birth(n, who, y, m=None, d=None):
            out = [f"(: b{n}a (Member sk_bear_{n} bear) (STV 1.0 0.99))", f"(: b{n}b (Patient sk_bear_{n} {who}) (STV 1.0 0.99))",
                   f"(: b{n}c (Time sk_bear_{n} sk_time_{n}) (STV 1.0 0.99))", f"(: b{n}d (Year sk_time_{n} {y}) (STV 1.0 0.99))"]
            out += [f"(: b{n}e (Month sk_time_{n} {m}) (STV 1.0 0.99))"] if m else []
            out += [f"(: b{n}f (Day sk_time_{n} {d}) (STV 1.0 0.99))"] if d else []
            return out
        h = self.space(birth(1, "sk_ines_1", 1937) + birth(2, "sk_bram_1", 1950, "march") + birth(3, "sk_wren_1", 1950, "july", 3)
                       + birth(4, "sk_ilse_1", 1950, "july", 20))
        for a, b in [(1, 2), (2, 3), (3, 4)]:
            s, c = tv(self.query(h, f"(Before sk_bear_{a} sk_bear_{b})", steps=1500))
            self.assertAlmostEqual(s, 1.0, places=2)
            self.assertFalse(self.query(h, f"(Before sk_bear_{b} sk_bear_{a})", steps=1500))
        self.assertTrue(self.query(h, "(And (Before $e sk_bear_2) (Member $e bear) (Patient $e $who))", steps=1500))

    def test_former_was_and_is_not(self):
        """A former locksmith was one and is not one now: the present membership answers at strength
        0 (a NO), the past one at strength 1."""
        h = self.space(["(: c1 (Past (Member sk_teodor_1 locksmith)) (STV 1.0 0.99))",
                        "(: c2 (Not (Member sk_teodor_1 locksmith)) (STV 1.0 0.99))"])
        s, c = tv(self.query(h, "(Member sk_teodor_1 locksmith)"))
        self.assertAlmostEqual(s, 0.0, places=2)
        s, c = tv(self.query(h, "(Past (Member sk_teodor_1 locksmith))"))
        self.assertAlmostEqual(s, 1.0, places=2)

    def test_places_carry_up_and_directions_reverse(self):
        """What is in a part of a place is in the place (located_in_part), being located carries up
        a chain (located_trans, even round a cycle), and a direction read from the landmark is the
        opposite one (direction_converse); nothing is found for an unrelated place or the wrong way."""
        h = self.space(["(: a1 (Member sk_northern_1 northern) (STV 1.0 0.99))", "(: a2 (PartOf sk_northern_1 sk_calderwick_1) (STV 1.0 0.99))",
                        "(: a3 (LocatedIn sk_varnholt_1 sk_northern_1) (STV 1.0 0.99))", "(: a4 (LocatedIn sk_calderwick_1 sk_norland_1) (STV 1.0 0.99))",
                        "(: a5 (LocatedIn sk_norland_1 sk_varnholt_1) (STV 1.0 0.99))",
                        "(: b1 (DirectionFrom sk_mill_1 sk_bridge_1 east) (STV 1.0 0.99))"])
        s, c = tv(self.query(h, "(LocatedIn sk_varnholt_1 sk_calderwick_1)", steps=1500))
        self.assertAlmostEqual(s, 1.0, places=2)
        s, c = tv(self.query(h, "(LocatedIn sk_varnholt_1 sk_norland_1)", steps=1500))
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertFalse(self.query(h, "(LocatedIn sk_varnholt_1 sk_elsewhere_1)", steps=1500))
        s, c = tv(self.query(h, "(DirectionFrom sk_bridge_1 sk_mill_1 west)", steps=1500))
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertFalse(self.query(h, "(DirectionFrom sk_bridge_1 sk_mill_1 east)", steps=1500))

    def test_an_adjective_belongs_to_its_noun(self):
        """Each adjective narrows its own noun: a skilled pilot and a clumsy dancer is no skilled
        dancer; the plain adjective comes from a ground implication at 0.9; a statement about skilled
        pilots reaches the skilled pilot and not a pilot who is a skilled dancer; one narrowed class
        per modifier answers a question about one of them."""
        sp, cd = "(Narrow pilot (Member skilled))", "(Narrow dancer (Member clumsy))"
        h = self.space(["(: a (Member sk_bram_1 pilot) (STV 1.0 0.99))", f"(: b (Member sk_bram_1 {sp}) (STV 1.0 0.99))",
                        f"(: c (Implication (Member sk_bram_1 {sp}) (Member sk_bram_1 skilled)) (STV 0.9 0.7))",
                        "(: d (Member sk_bram_1 dancer) (STV 1.0 0.99))", f"(: e (Member sk_bram_1 {cd}) (STV 1.0 0.99))",
                        "(: f (Member sk_corvin_1 pilot) (STV 1.0 0.99))",
                        "(: g (Member sk_corvin_1 (Narrow dancer (Member skilled))) (STV 1.0 0.99))",
                        f"(: h (Inheritance {sp} careful) (STV 0.9 0.7))",
                        "(: i (Member sk_ines_1 (Narrow trader (Mod cotton))) (STV 1.0 0.99))",
                        "(: j (Member sk_ines_1 (Narrow trader (Mod linen))) (STV 1.0 0.99))"])
        self.assertFalse(self.query(h, "(Member sk_bram_1 (Narrow dancer (Member skilled)))", steps=1500))
        s, c = tv(self.query(h, "(Member sk_bram_1 skilled)", steps=1500))
        self.assertAlmostEqual(s, 0.9, places=2)
        self.assertTrue(self.query(h, "(Member sk_bram_1 careful)", steps=1500))       # the statement about skilled pilots
        self.assertFalse(self.query(h, "(Member sk_corvin_1 careful)", steps=1500))    # a pilot who is a skilled dancer: not reached
        self.assertTrue(self.query(h, "(Member sk_ines_1 (Narrow trader (Mod linen)))", steps=1500))

    def test_a_relative_clause_comparison_class(self):
        """A comparison class narrowed by a relative clause with an indefinite admits a member whose
        own atoms say the same — any event of the verb, the subject in its role, a filler of the
        class — and no member whose filler is of another class."""
        cls = "(Narrow weaver (Event own Holder (Theme (Some loom))))"
        rule = (f"(Implication (And (Member $y weaver) (Member $e own) (Holder $e $y) (Theme $e $z1_1) (Member $z1_1 loom)) "
                f"(Member $y {cls}))")
        h = self.space([f"(: d1 {rule} (STV 1.0 0.99))",
                        "(: a1 (Member sk_ines_1 weaver) (STV 1.0 0.99))", "(: a2 (Member sk_own_4 own) (STV 1.0 0.99))",
                        "(: a3 (Holder sk_own_4 sk_ines_1) (STV 1.0 0.99))", "(: a4 (Theme sk_own_4 sk_loom_9) (STV 1.0 0.99))",
                        "(: a5 (Member sk_loom_9 loom) (STV 1.0 0.99))",
                        "(: b1 (Member sk_bram_1 weaver) (STV 1.0 0.99))", "(: b2 (Member sk_own_5 own) (STV 1.0 0.99))",
                        "(: b3 (Holder sk_own_5 sk_bram_1) (STV 1.0 0.99))", "(: b4 (Theme sk_own_5 sk_lamp_2) (STV 1.0 0.99))",
                        "(: b5 (Member sk_lamp_2 lamp) (STV 1.0 0.99))"])
        self.assertTrue(self.query(h, f"(Member sk_ines_1 {cls})", steps=1500))     # owns a loom: a member
        self.assertFalse(self.query(h, f"(Member sk_bram_1 {cls})", steps=1500))    # owns a lamp: not

    def test_a_part_of_a_part_and_a_part_is_where_its_whole_is(self):
        """partof_trans carries parthood up the chain; part_located places a part where its
        whole is; a group's member is a part of what the group is a part of (the distribution
        premise is the same relation); nothing is derived for an unrelated thing."""
        facts = ['(: w1 (PartOf sk_wick_1 sk_lantern_1) (STV 1.0 0.99))',
                 '(: w2 (PartOf sk_lantern_1 sk_lamp_1) (STV 1.0 0.99))',
                 '(: l1 (LocatedIn sk_lamp_1 sk_shed_1) (STV 1.0 0.99))',
                 '(: x1 (Member sk_spindle_1 spindle) (STV 1.0 0.99))']
        h = self.space(facts)
        up = self.query(h, "(PartOf sk_wick_1 sk_lamp_1)")
        self.assertTrue(up and "partof_trans" in up[0], up)
        self.assertAlmostEqual(tv(up)[0], 1.0, places=2)
        where = self.query(h, "(LocatedIn sk_lantern_1 sk_shed_1)")
        self.assertTrue(where and "part_located" in where[0], where)
        self.assertTrue(self.query(h, "(LocatedIn sk_wick_1 sk_shed_1)"))                  # two steps: up, then where
        self.assertFalse(self.query(h, "(PartOf sk_spindle_1 $w)"))
        legs = ['(: g1 (GroupOf sk_group_1 leg) (STV 1.0 0.99))',
                '(: w1 (PartOf sk_group_1 sk_table_1) (STV 1.0 0.99))',
                '(: d1 (Implication (PartOf $x sk_group_1) (PartOf $x sk_table_1)) (STV 1.0 0.9))',
                '(: m1 (PartOf sk_leg_1 sk_group_1) (STV 1.0 0.99))']
        self.assertTrue(self.query(self.space(legs), "(PartOf sk_leg_1 sk_table_1)"))       # each member a part


    def test_a_measure_binds_its_magnitude_and_takes_a_threshold(self):
        """A stored measure answers a value query by binding the magnitude and the unit; a
        threshold is a boolean Compute guard in the query; a bound (MeasureAtLeast) does not
        answer a value query; a tensed measure answers under its operator."""
        h = self.space(['(: x1 (Member sk_rope_1 rope) (STV 1.0 0.99))',
                        '(: m1 (Measure sk_rope_1 long 3 metre) (STV 1.0 0.99))',
                        '(: x2 (Member sk_wall_1 wall) (STV 1.0 0.99))',
                        '(: m2 (MeasureAtLeast sk_wall_1 high 2 metre) (STV 1.0 0.99))',
                        '(: x3 (Member sk_bridge_1 bridge) (STV 1.0 0.99))',
                        '(: m3 (Past (Measure sk_bridge_1 long 200 metre)) (STV 1.0 0.99))'])
        how = self.query(h, "(Measure sk_rope_1 long $n $u)")
        self.assertTrue(how and " 3 " in how[0] and "metre" in how[0], how)                 # how long is the rope?
        self.assertTrue(self.query(h, "(And (Measure sk_rope_1 long $n metre) (Compute > ($n 2) -> true))"))    # longer than 2 metres?
        self.assertFalse(self.query(h, "(And (Measure sk_rope_1 long $n metre) (Compute > ($n 5) -> true))"))   # longer than 5?
        self.assertFalse(self.query(h, "(Measure sk_wall_1 high $n $u)"))                    # a bound is not a value
        self.assertTrue(self.query(h, "(MeasureAtLeast sk_wall_1 high $n $u)"))
        self.assertTrue(self.query(h, "(Past (Measure sk_bridge_1 long $n $u))"))            # tensed: under its operator


    def test_an_appearance_yields_its_claim_weakly(self):
        """An evidential's sealed claim is derived at the appearance dial (0.9 at 0.7), below any
        stated fact; a negated evidential yields nothing; a fact never yields its appearance."""
        if not any(r.startswith("(: look_holds") for r in rules()):
            self.skipTest("the appearance rules are pending")
        h = self.space(['(: x1 (Member sk_ferret_1 ferret) (STV 1.0 0.99))',
                        '(: s1 (Look (Member sk_ferret_1 tired)) (STV 1.0 0.99))',
                        '(: s2 (Not (Seem (Member sk_teodor_1 tired))) (STV 1.0 0.99))',
                        '(: c1 (Member sk_lamine_1 pale) (STV 1.0 0.99))'])
        looked = self.query(h, "(Member sk_ferret_1 tired)")
        self.assertTrue(looked and "look_holds" in looked[0], looked)
        s, c = tv(looked)
        self.assertAlmostEqual(s, 0.9, places=2)
        self.assertLess(c, 0.75)                                                 # below a stated fact's 0.99
        denied = self.query(h, "(Member sk_teodor_1 tired)")                     # a negated evidential: no information
        self.assertTrue(not denied or tv(denied)[1] < 0.01, denied)              # (a strength-0 answer with no confidence at most)
        self.assertFalse(self.query(h, "(Look (Member sk_lamine_1 pale))"))       # never the other way

    def test_an_adjective_complement_is_a_state_with_its_complement(self):
        """A quality adjective with its complement is a state eventuality whose complement sits
        under the preposition as written: the wh-questions read the bearer and the complement off
        the state, a denied state answers the positive at strength 0, an unstated one answers
        nothing, a class-level one instantiates for a member through the generic's rule, and a
        gerund complement is a sealed term — not asserted, yet reachable as the complement."""
        h = self.space(['(: n1 (Name sk_yusra_1 "Yusra") (STV 1.0 0.99))', '(: n2 (Name sk_teodor_1 "Teodor") (STV 1.0 0.99))',
                        '(: p1_member (Member sk_fond_1 fond) (STV 1.0 0.99))',
                        '(: p1_experiencer (Experiencer sk_fond_1 sk_yusra_1) (STV 1.0 0.99))',
                        '(: p1_of (Of sk_fond_1 sk_teodor_1) (STV 1.0 0.99))',
                        '(: p2_member (Member sk_good_1 good) (STV 1.0 0.99))',
                        '(: p2_experiencer (Experiencer sk_good_1 sk_teodor_1) (STV 1.0 0.99))',
                        '(: p2_at (At sk_good_1 chess) (STV 1.0 0.99))',
                        '(: s1_not (Not (And (Member sk_fond_2 fond) (Experiencer sk_fond_2 sk_lamine_1) (Of sk_fond_2 sk_yusra_1))) (STV 1.0 0.99))',
                        '(: r1_implication (Implication (Member $x heron) (And (Member (sk_sensitive $x) sensitive) (Experiencer (sk_sensitive $x) $x) (To (sk_sensitive $x) noise))) (STV 0.9 0.7))',
                        '(: c1_member (Member sk_ottoline_1 heron) (STV 1.0 0.99))',
                        '(: p3_member (Member sk_tired_1 tired) (STV 1.0 0.99))',
                        '(: p3_experiencer (Experiencer sk_tired_1 sk_lamine_1) (STV 1.0 0.99))',
                        '(: p3_of (Of sk_tired_1 (And (Member sk_wait_1 wait) (Agent sk_wait_1 sk_lamine_1))) (STV 1.0 0.99))'])
        who = self.query(h, "(And (Member $s fond) (Experiencer $s $x) (Of $s sk_teodor_1))")
        self.assertTrue(who and "sk_yusra_1" in who[0], who)                                   # who is fond of Teodor
        what = self.query(h, "(And (Member $s good) (Experiencer $s sk_teodor_1) (At $s $y))")
        self.assertTrue(what and "chess" in what[0], what)                                     # what is Teodor good at
        denied = self.query(h, "(And (Member $s fond) (Experiencer $s sk_lamine_1) (Of $s sk_yusra_1))")
        self.assertTrue(denied and tv(denied)[0] < 0.01, denied)                               # a stored denial answers at strength 0
        self.assertFalse(self.query(h, "(And (Member $s good) (Experiencer $s sk_yusra_1) (At $s chess))"))   # unstated: nothing
        member = self.query(h, "(And (Member $s sensitive) (Experiencer $s sk_ottoline_1) (To $s $what))")
        self.assertTrue(member and "noise" in member[0], member)                               # the class rule instantiates for a member
        s, c = tv(member)
        self.assertAlmostEqual(s, 0.9, places=2)
        self.assertLess(c, 0.75)
        self.assertFalse(self.query(h, "(Member $e wait)"))                                    # the gerund is sealed: no waiting asserted
        sealed = self.query(h, "(And (Member $s tired) (Experiencer $s sk_lamine_1) (Of $s $what))")
        self.assertTrue(sealed and self.shows(sealed[0], "(Member sk_wait_1 wait)"), sealed)   # yet reachable as the complement

    def test_a_portion_is_a_subset_or_a_part_of_its_whole(self):
        """A quantified portion of a definite group is a subset group whose count or proportion
        binds; the distribution rule over it instantiates for a stated member; the member is a
        part of the whole group through subset_is_part and partof_trans; a fraction level binds
        as a Fraction term; a portion of a mass is a part of it; and nothing is claimed of the
        class in general."""
        if not any(r.startswith("(: subset_is_part") for r in rules()):
            self.skipTest("the subset rule is pending")
        h = self.space(['(: g1_groupof (GroupOf sk_group_1 ferret) (STV 1.0 0.99))',
                        '(: g2_groupof (GroupOf sk_portion_1 ferret) (STV 1.0 0.99))',
                        '(: g2_subsetof (SubsetOf sk_portion_1 sk_group_1) (STV 1.0 0.99))',
                        '(: g2_cardinality (Cardinality sk_portion_1 3) (STV 1.0 0.99))',
                        '(: v1_member (Member sk_sleep_1 sleep) (STV 1.0 0.99))',
                        '(: v1_agent (Agent sk_sleep_1 sk_portion_1) (STV 1.0 0.99))',
                        '(: v1_past (Past sk_sleep_1) (STV 1.0 0.99))',
                        '(: d1_implication (Implication (PartOf $x sk_portion_1) (And (Member (sk_sleep $x) sleep) (Agent (sk_sleep $x) $x) (Past (sk_sleep $x)))) (STV 1.0 0.9))',
                        '(: f9 (Member sk_ferret_9 ferret) (STV 1.0 0.99))',
                        '(: f9p (PartOf sk_ferret_9 sk_portion_1) (STV 1.0 0.99))',
                        '(: g3_groupof (GroupOf sk_group_2 quilt) (STV 1.0 0.99))',
                        '(: g4_groupof (GroupOf sk_portion_2 quilt) (STV 1.0 0.99))',
                        '(: g4_subsetof (SubsetOf sk_portion_2 sk_group_2) (STV 1.0 0.99))',
                        '(: g4_proportionof (ProportionOf sk_portion_2 sk_group_2 most) (STV 1.0 0.99))',
                        '(: c1_member (Member sk_portion_2 damp) (STV 1.0 0.99))',
                        '(: g6_proportionof (ProportionOf sk_portion_3 sk_group_3 (Fraction 40 100)) (STV 1.0 0.99))',
                        '(: x1_member (Member sk_loaf_1 loaf) (STV 1.0 0.99))',
                        '(: g7_partof (PartOf sk_portion_4 sk_loaf_1) (STV 1.0 0.99))',
                        '(: g7_proportionof (ProportionOf sk_portion_4 sk_loaf_1 half) (STV 1.0 0.99))',
                        '(: c2_member (Member sk_portion_4 stale) (STV 1.0 0.99))'])
        how_many = self.query(h, "(And (SubsetOf $s sk_group_1) (Cardinality $s $n) (Member $e sleep) (Agent $e $s))")
        self.assertTrue(how_many and "(Cardinality sk_portion_1 3)" in how_many[0], how_many)      # how many of the ferrets slept
        member = self.query(h, "(And (Member (sk_sleep sk_ferret_9) sleep) (Agent (sk_sleep sk_ferret_9) sk_ferret_9))")
        self.assertTrue(member and "d1_implication" in member[0], member)                            # a stated member slept, by the distribution
        whole = self.query(h, "(PartOf sk_ferret_9 sk_group_1)")
        self.assertTrue(whole and "subset_is_part" in whole[0] and "partof_trans" in whole[0], whole)   # a member of the portion is a member of the whole
        share = self.query(h, "(And (ProportionOf $p sk_group_2 $level) (Member $p damp))")
        self.assertTrue(share and " most)" in share[0], share)                                       # what share of the quilts is damp
        fraction = self.query(h, "(ProportionOf $p sk_group_3 (Fraction $n $d))")
        self.assertTrue(fraction and "(Fraction 40 100)" in fraction[0], fraction)                   # a fraction level binds
        self.assertTrue(self.query(h, "(And (PartOf $p sk_loaf_1) (ProportionOf $p sk_loaf_1 half) (Member $p stale))"))   # a portion of a mass
        self.assertFalse(self.query(h, "(Implication (Member $x quilt) (Member $x damp))"))         # no claim about quilts in general

    def test_the_lexicon_bridges_poles_units_and_dimensions(self):
        """The background lexicon: a comparison on one pole answers a question on the opposite
        pole and a measured gap flips with it; a measure in a non-canonical unit holds in the
        canonical unit; two measures on one dimension give the gap, the ordering and, when equal,
        the equative; a dimension noun's ordering reaches its adjective scale and then the
        opposite pole; nothing is derived the wrong way round."""
        if not any(r.startswith("(: pole_short_tall") for r in rules()):
            self.skipTest("the lexicon is pending")
        h = self.space(['(: c1 (More short sk_bob_1 sk_alice_1) (STV 1.0 0.99))',
                        '(: c2 (MoreBy light sk_pony_1 sk_horse_1 30 kilogram) (STV 1.0 0.99))',
                        '(: m1 (Measure sk_rope_1 long 300 centimetre) (STV 1.0 0.99))',
                        '(: m2 (Measure sk_beam_1 long 2 metre) (STV 1.0 0.99))',
                        '(: m3 (Measure sk_crate_1 weight 12 kilogram) (STV 1.0 0.99))',
                        '(: m4 (Measure sk_box_1 weight 10 kilogram) (STV 1.0 0.99))',
                        '(: m5 (Measure sk_yusra_1 old 30 year) (STV 1.0 0.99))',
                        '(: m6 (Measure sk_teodor_1 old 30 year) (STV 1.0 0.99))'])
        flipped = self.query(h, "(More tall sk_alice_1 sk_bob_1)")
        self.assertTrue(flipped and "pole_more" in flipped[0], flipped)                   # shorter than = taller than, reversed
        self.assertFalse(self.query(h, "(More tall sk_bob_1 sk_alice_1)"))                # never the wrong way round
        self.assertTrue(self.query(h, "(More heavy sk_horse_1 sk_pony_1)"))               # the gap flips, then the ordering
        metres = self.query(h, "(Measure sk_rope_1 long $m metre)")
        self.assertTrue(metres and " 3.0 " in metres[0], metres)                          # 300 centimetres in the canonical unit
        gap = self.query(h, "(MoreBy long sk_rope_1 sk_beam_1 $g metre)")
        self.assertTrue(gap and " 1.0 " in gap[0], gap)                                   # the gap across units
        self.assertTrue(self.query(h, "(More long sk_rope_1 sk_beam_1)", steps=1500))     # and the ordering: three hops
        self.assertFalse(self.query(h, "(More long sk_beam_1 sk_rope_1)", steps=1500))
        self.assertTrue(self.query(h, "(More heavy sk_crate_1 sk_box_1)", steps=1500))    # weight → heavy
        self.assertTrue(self.query(h, "(More light sk_box_1 sk_crate_1)", steps=4000))    # → light, the opposite pole: five hops
        self.assertTrue(self.query(h, "(SameDegree old sk_yusra_1 sk_teodor_1)"))         # equal measures: the equative
        self.assertFalse(self.query(h, "(More old sk_yusra_1 sk_teodor_1)"))

    def test_an_equivalence_rule_holds_both_ways_and_carries_a_denial(self):
        """A rule lowered to a two-way conditional (the symmetry rules) answers from
        either side with the rule in its proof, carries a stored denial to the other side,
        keeps a link's own strength, chains with the deductive rules, and answers nothing it
        was not given."""
        if not any(r.startswith("(: samedegree_sym (BiImplication") for r in rules()):
            self.skipTest("the equivalence lowering is pending")
        h = self.space(['(: c3 (SameDegree strong sk_yusra_1 sk_lamine_1) (STV 1.0 0.99))',
                        '(: c4 (Not (SameDegree tall sk_lamine_1 sk_yusra_1)) (STV 1.0 0.99))',
                        '(: k1 (Coref sk_she_1 sk_yusra_1) (STV 0.99 0.9))'])
        flipped = self.query(h, "(SameDegree strong sk_lamine_1 sk_yusra_1)")
        self.assertTrue(flipped and "samedegree_sym" in flipped[0], flipped)                  # a two-way conditional: the rule in the proof
        with self.gap("a stated relation read the other way round is merged with a proof through the coreference link "
                      "on one of its terms and comes at the link's value, (0.99 0.9), not at (1.0 0.98)"):
            self.assertAlmostEqual(tv(flipped)[0], 1.0, places=2)
        denied = self.query(h, "(SameDegree tall sk_yusra_1 sk_lamine_1)")
        with self.gap("a stated denial of one side of a two-way rule reaches the other side at almost no confidence, "
                      "(0.0 0.00003); the coreference link's own denial does cross"):
            self.assertTrue(denied and tv(denied)[0] < 0.01 and tv(denied)[1] > 0.9, denied)  # the denial crosses the symmetry
        coref = self.query(h, "(Coref sk_yusra_1 sk_she_1)")
        self.assertTrue(coref and abs(tv(coref)[0] - 0.99) < 0.01, coref)                   # the link's own strength
        pole = self.query(h, "(ScaleOpposite strong weak)")
        self.assertTrue(pole and "so_sym" in pole[0], pole)                                   # a lexicon fact read the other way
        chained = self.query(h, "(SameDegree weak sk_lamine_1 sk_yusra_1)", steps=1500)
        self.assertTrue(chained, chained)                                                     # through pole_samedegree and both equivalences
        self.assertFalse(self.query(h, "(SameDegree strong sk_teodor_1 sk_yusra_1)"))

    def test_a_norm_over_a_frequency_rule_instantiates_on_a_stated_occasion(self):
        """A norm with a frequency is a rule over the occasions whose consequent is the norm over
        the act: a stated night instantiates the obligation to lock that night, and the
        obligation permits the act; nothing says the shed was locked, and an occasion of another
        class instantiates nothing."""
        h = self.space(['(: n1 (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))',
                        '(: x1 (Member sk_shed_1 shed) (STV 1.0 0.99))',
                        '(: f1 (Implication (Member $x night) (Obligated (And (Member (sk_lock $x) lock) (Agent (sk_lock $x) sk_lamine_1) (Patient (sk_lock $x) sk_shed_1) (Time (sk_lock $x) $x)))) (STV 1.0 0.99))',
                        '(: t7 (Member sk_night_7 night) (STV 1.0 0.99))',
                        '(: t8 (Member sk_morning_2 morning) (STV 1.0 0.99))'])
        must = self.query(h, "(Obligated (And (Member (sk_lock sk_night_7) lock) (Agent (sk_lock sk_night_7) sk_lamine_1) (Patient (sk_lock sk_night_7) sk_shed_1) (Time (sk_lock sk_night_7) sk_night_7)))")
        self.assertTrue(must and "f1" in must[0], must)                                        # tonight's obligation
        self.assertAlmostEqual(tv(must)[0], 1.0, places=2)
        may = self.query(h, "(Permitted (And (Member (sk_lock sk_night_7) lock) (Agent (sk_lock sk_night_7) sk_lamine_1) (Patient (sk_lock sk_night_7) sk_shed_1) (Time (sk_lock sk_night_7) sk_night_7)))", steps=1500)
        self.assertTrue(may and "obligation_permits" in may[0], may)                           # and its permission
        self.assertFalse(self.query(h, "(Member (sk_lock sk_night_7) lock)"))                   # nothing happened
        self.assertFalse(self.query(h, "(Obligated (And (Member (sk_lock sk_morning_2) lock) (Agent (sk_lock sk_morning_2) sk_lamine_1) (Patient (sk_lock sk_morning_2) sk_shed_1) (Time (sk_lock sk_morning_2) sk_morning_2)))"))

    def test_an_anchored_state_and_the_transparent_bridge(self):
        """An anchored copular clause keeps its flat atom and gains the state of the fact
        holding: the flat question is answered as before, the state is found by unifying into
        Holds and carries the relation (until when; what happened during it); a transparent
        felt or complemented state yields the bearer's bare property through the lexicon, an
        opaque one does not, and the copular state has no experiencer for the bridge to read."""
        if not any(r.startswith("(: felt_state_holds") for r in rules()):
            self.skipTest("the bridge is pending")
        h = self.space(['(: x1 (Member sk_ladder_1 ladder) (STV 1.0 0.99))',
                        '(: c1_past (Past (Member sk_ladder_1 crooked)) (STV 1.0 0.99))',
                        '(: c1_holds (Holds sk_crooked_1 (Member sk_ladder_1 crooked)) (STV 1.0 0.99))',
                        '(: c1_past_2 (Past sk_crooked_1) (STV 1.0 0.99))',
                        '(: r1_end (End sk_crooked_1 sk_time_1) (STV 1.0 0.99))',
                        '(: t1_weekday (Weekday sk_time_1 monday) (STV 1.0 0.99))',
                        '(: v1_member (Member sk_sing_1 sing) (STV 1.0 0.99))',
                        '(: v1_agent (Agent sk_sing_1 sk_lamine_1) (STV 1.0 0.99))',
                        '(: r2_during (During sk_sing_1 sk_crooked_1) (STV 1.0 0.99))',
                        '(: p1_member (Member sk_tired_1 tired) (STV 1.0 0.99))',
                        '(: p1_experiencer (Experiencer sk_tired_1 sk_yusra_1) (STV 1.0 0.99))',
                        '(: p2_member (Member sk_afraid_1 afraid) (STV 1.0 0.99))',
                        '(: p2_experiencer (Experiencer sk_afraid_1 sk_teodor_1) (STV 1.0 0.99))',
                        '(: p2_of (Of sk_afraid_1 sk_ferret_1) (STV 1.0 0.99))',
                        '(: p3_member (Member sk_good_1 good) (STV 1.0 0.99))',
                        '(: p3_experiencer (Experiencer sk_good_1 sk_teodor_1) (STV 1.0 0.99))',
                        '(: p3_at (At sk_good_1 chess) (STV 1.0 0.99))',
                        '(: p4_member (Member sk_guilty_1 guilty) (STV 1.0 0.99))',
                        '(: p4_experiencer (Experiencer sk_guilty_1 sk_lamine_1) (STV 1.0 0.99))'])
        self.assertTrue(self.query(h, "(Past (Member sk_ladder_1 crooked))"))                                  # the flat fact
        until = self.query(h, "(And (Holds $s (Member sk_ladder_1 crooked)) (End $s $t))")
        self.assertTrue(until and "sk_time_1" in until[0], until)                                            # until when
        during = self.query(h, "(And (Holds $s (Member sk_ladder_1 crooked)) (During $e $s) (Member $e sing))")
        self.assertTrue(during and "sk_sing_1" in during[0], during)                                         # what happened meanwhile
        tired = self.query(h, "(Member sk_yusra_1 tired)")
        self.assertTrue(tired and "felt_state_holds" in tired[0], tired)                                     # feels tired → tired
        self.assertLess(tv(tired)[1], 0.95)                                                                  # at the generalization confidence
        self.assertTrue(self.query(h, "(Member sk_teodor_1 afraid)"))                                        # afraid of → afraid
        self.assertFalse(self.query(h, "(Member sk_teodor_1 good)"))                                         # good at → nothing
        self.assertFalse(self.query(h, "(Member sk_lamine_1 guilty)"))                                       # feels guilty → nothing
        self.assertFalse(self.query(h, "(Experiencer sk_crooked_1 $x)"))                                     # the copular state has no bearer role

    def test_anchored_graded_compared_classed_part_and_measured_states_are_found_by_their_facts(self):
        """The degree, comparative, class-statement, part-whole and measure predications gain the
        state of the fact holding when anchored, as the copular does: the flat question is
        answered as before; the state is found by unifying into Holds — from either of a graded
        clause's two atoms — and carries the time, the end, the duration or the cause."""
        h = self.space(['(: a_member (Member sk_barn_1 barn) (STV 1.0 0.99))',
                        '(: a_past (Past (Member sk_barn_1 cold)) (STV 1.0 0.99))',
                        '(: a_past_2 (Past (Degree sk_barn_1 cold very)) (STV 1.0 0.99))',
                        '(: a_holds (Holds sk_cold_1 (Member sk_barn_1 cold)) (STV 1.0 0.99))',
                        '(: a_holds_2 (Holds sk_cold_1 (Degree sk_barn_1 cold very)) (STV 1.0 0.99))',
                        '(: a_past_3 (Past sk_cold_1) (STV 1.0 0.99))',
                        '(: a_time (Time sk_cold_1 sk_time_1) (STV 1.0 0.99))',
                        '(: a_beforeby (BeforeBy sk_time_1 sk_now_1 1 day) (STV 1.0 0.99))',
                        '(: b_past (Past (More tall sk_yusra_1 sk_lamine_1)) (STV 1.0 0.99))',
                        '(: b_holds (Holds sk_tall_1 (More tall sk_yusra_1 sk_lamine_1)) (STV 1.0 0.99))',
                        '(: b_past_2 (Past sk_tall_1) (STV 1.0 0.99))',
                        '(: b_end (End sk_tall_1 sk_time_2) (STV 1.0 0.99))',
                        '(: b_year (Year sk_time_2 2019) (STV 1.0 0.99))',
                        '(: c_member (Member sk_rest_1 rest) (STV 1.0 0.99))',
                        '(: c_agent (Agent sk_rest_1 sk_teodor_1) (STV 1.0 0.99))',
                        '(: c_past (Past (Measure sk_sack_1 weight 40 kilogram)) (STV 1.0 0.99))',
                        '(: c_holds (Holds sk_weight_1 (Measure sk_sack_1 weight 40 kilogram)) (STV 1.0 0.99))',
                        '(: c_because (Because sk_rest_1 sk_weight_1) (STV 1.0 0.99))',
                        '(: d_past (Past (PartOf sk_teodor_1 sk_guild_1)) (STV 1.0 0.99))',
                        '(: d_holds (Holds sk_part_1 (PartOf sk_teodor_1 sk_guild_1)) (STV 1.0 0.99))',
                        '(: d_measure (Measure sk_part_1 duration 10 year) (STV 1.0 0.99))',
                        '(: e_past (Past (Inheritance spindle tool)) (STV 1.0 0.99))',
                        '(: e_holds (Holds sk_tool_1 (Inheritance spindle tool)) (STV 1.0 0.99))',
                        '(: e_end (End sk_tool_1 sk_time_3) (STV 1.0 0.99))',
                        '(: e_year (Year sk_time_3 1900) (STV 1.0 0.99))'])
        self.assertTrue(self.query(h, "(Past (Degree sk_barn_1 cold very))"))                                 # the flat facts
        self.assertTrue(self.query(h, "(Past (More tall sk_yusra_1 sk_lamine_1))"))
        by_property = self.query(h, "(And (Holds $s (Member sk_barn_1 cold)) (Time $s $t))")
        self.assertTrue(by_property and "sk_time_1" in by_property[0], by_property)                           # the state from the property
        by_degree = self.query(h, "(And (Holds $s (Degree sk_barn_1 cold $l)) (Time $s $t))")
        self.assertTrue(by_degree and "sk_time_1" in by_degree[0] and "very" in by_degree[0], by_degree)    # and from its degree
        self.assertFalse(self.query(h, "(Holds $s (Member sk_barn_1 warm))"))                                 # no such state
        until = self.query(h, "(And (Holds $s (More tall sk_yusra_1 sk_lamine_1)) (End $s $t) (Year $t $y))")
        self.assertTrue(until and "2019" in until[0], until)                                                  # the comparison held until when
        cause = self.query(h, "(And (Because $e $s) (Holds $s (Measure sk_sack_1 weight $n kilogram)) (Agent $e $who))")
        self.assertTrue(cause and "sk_teodor_1" in cause[0] and "40" in cause[0], cause)                     # who rested, and the weight
        lasted = self.query(h, "(And (Holds $s (PartOf sk_teodor_1 sk_guild_1)) (Measure $s duration $n year))")
        self.assertTrue(lasted and "10" in lasted[0], lasted)                                                 # how long the membership held
        bounded = self.query(h, "(And (Holds $s (Inheritance spindle tool)) (End $s $t) (Year $t $y))")
        self.assertTrue(bounded and "1900" in bounded[0], bounded)                                            # the statement held until when

    def test_a_stative_condition_fires_flat_on_a_plain_statement_and_by_state_on_an_anchored_one(self):
        """The two rules of a stative conditional: the flat rule fires on a plain statement and
        says nothing of a past one; the state rule fires on an anchored state and places the
        consequence's state during it — the barn's cold state during yesterday's open state, a
        heron's patience during a stated sunny spell, at that spell's time."""
        flat = '(: r_flat (Implication (Member sk_door_1 open) (Member sk_barn_1 cold)) (STV 1.0 0.9))'
        state = '(: r_state (Implication (Holds $s (Member sk_door_1 open)) (And (Holds (sk_cold $s) (Member sk_barn_1 cold)) (During (sk_cold $s) $s))) (STV 1.0 0.9))'
        plain = self.space([flat, state, '(: d_open (Member sk_door_1 open) (STV 1.0 0.99))'])
        self.assertTrue(self.query(plain, "(Member sk_barn_1 cold)"))                                      # the plain statement: the flat rule
        self.assertFalse(self.query(plain, "(Holds $c (Member sk_barn_1 cold))"))                          # no state to bind
        past = self.space([flat, state,
                           '(: d_past (Past (Member sk_door_1 open)) (STV 1.0 0.99))',
                           '(: d_holds (Holds sk_open_1 (Member sk_door_1 open)) (STV 1.0 0.99))',
                           '(: d_past_2 (Past sk_open_1) (STV 1.0 0.99))',
                           '(: d_time (Time sk_open_1 sk_time_1) (STV 1.0 0.99))'])
        self.assertFalse(self.query(past, "(Member sk_barn_1 cold)"))                                      # a past open state: no present claim
        during = self.query(past, "(And (Holds $c (Member sk_barn_1 cold)) (During $c sk_open_1))")
        self.assertTrue(during and "sk_cold" in during[0], during)                                        # the cold state during the open state
        herons = self.space(['(: r_state (Implication (And (Member $x heron) (Holds $s (Member sk_weather_1 sunny))) (And (Holds (sk_patient $x $s) (Member $x patient)) (During (sk_patient $x $s) $s))) (STV 0.9 0.7))',
                             '(: h1 (Member sk_heron_1 heron) (STV 1.0 0.99))',
                             '(: w_holds (Holds sk_sunny_1 (Member sk_weather_1 sunny)) (STV 1.0 0.99))',
                             '(: w_time (Time sk_sunny_1 sk_time_1) (STV 1.0 0.99))'])
        res = self.query(herons, "(And (Holds $p (Member sk_heron_1 patient)) (During $p $s) (Time $s $t))", steps=1500)
        self.assertTrue(res and "sk_time_1" in res[0], res)                                                # the patience during the sunny spell, at its time
        self.assertLess(tv(res)[1], 0.8)                                                                   # at the generalization's confidence

    def test_a_causal_preposition_is_read_as_because(self):
        """A cause stated by a preposition keeps its words as the head and is read as Because by
        the background rules: a why-question worded with Because finds the rain behind the delay
        and the laughing; a concession (in spite of) yields no cause."""
        if not any(r.startswith("(: dueto_cause") for r in rules()):
            self.skipTest("the causal-preposition rules are pending")
        h = self.space(['(: x1 (Member sk_delay_1 delay) (STV 1.0 0.99))',
                        '(: x2 (Member sk_rain_1 rain) (STV 1.0 0.99))',
                        '(: a1 (DueTo sk_delay_1 sk_rain_1) (STV 1.0 0.99))',
                        '(: a1_past (Past sk_delay_1) (STV 1.0 0.99))',
                        '(: v1 (Member sk_laugh_1 laugh) (STV 1.0 0.99))',
                        '(: v1_agent (Agent sk_laugh_1 sk_yusra_1) (STV 1.0 0.99))',
                        '(: a2 (BecauseOf sk_laugh_1 sk_rain_1) (STV 1.0 0.99))',
                        '(: v2 (Member sk_sing_1 sing) (STV 1.0 0.99))',
                        '(: a3 (InSpiteOf sk_sing_1 sk_rain_1) (STV 1.0 0.99))'])
        why = self.query(h, "(And (Because sk_delay_1 $c) (Member $c rain))")
        self.assertTrue(why and "dueto_cause" in why[0], why)                                     # due to → Because
        s, c = tv(why)
        self.assertGreater(c, 0.9)
        self.assertTrue(self.query(h, "(Because sk_laugh_1 sk_rain_1)"))                           # because of → Because
        self.assertTrue(self.query(h, "(DueTo sk_delay_1 $c)"))                                    # the surface head stays queryable
        self.assertFalse(self.query(h, "(Because sk_sing_1 $c)"))                                  # a concession is not a cause

    def test_a_hedge_sets_the_dial_and_a_band_query_reads_it(self):
        """A hedged clause is its own statements at the hedge's truth value, no operator: a band
        query on the strength tells a probable fact from an unlikely one, an unlikely fact is a
        weak denial WITH confidence (unlike a no-information answer), a strong hedge keeps the
        strength and lowers only the confidence, and a hedged denial is the Not statement at the
        dial, answering the positive at strength 0.1."""
        h = self.space(['(: p1_member (Member sk_leave_1 leave) (STV 0.9 0.7))', '(: p1_agent (Agent sk_leave_1 sk_yusra_1) (STV 0.9 0.7))',
                        '(: u1_member (Member sk_sing_1 sing) (STV 0.1 0.7))', '(: u1_agent (Agent sk_sing_1 sk_lamine_1) (STV 0.1 0.7))',
                        '(: f1_member (Member sk_lock_1 lock) (STV 1.0 0.99))',
                        '(: c1_member (Member sk_teodor_1 late) (STV 1.0 0.9))',
                        '(: n1_not (Not (And (Member sk_leave_2 leave) (Agent sk_leave_2 sk_ottoline_1))) (STV 0.9 0.7))'])
        with self.gap(BAND_GAP):
            self.assertTrue(self.band(h, "(Member sk_leave_1 leave)", 0.8, 1.0))               # probably left: likely
            self.assertFalse(self.band(h, "(Member sk_leave_1 leave)", 0.0, 0.2))
            unlikely = self.band(h, "(Member sk_sing_1 sing)", 0.0, 0.2)
            self.assertTrue(unlikely and tv(unlikely)[1] > 0.5, unlikely)                      # unlikely to sing: a weak denial with confidence
        self.assertAlmostEqual(tv(self.query(h, "(Member sk_lock_1 lock)"))[1], 0.99, places=2)   # a plain fact
        strong = self.query(h, "(Member sk_teodor_1 late)")
        self.assertAlmostEqual(tv(strong)[0], 1.0, places=2)                                    # bound to be late: full strength
        self.assertLess(tv(strong)[1], 0.95)                                                    # at a confidence below a plain fact's
        denied = self.query(h, "(And (Member sk_leave_2 leave) (Agent sk_leave_2 sk_ottoline_1))")
        self.assertTrue(denied and tv(denied)[0] < 0.2 and tv(denied)[1] > 0.5, denied)        # probably did not leave


if __name__ == "__main__":
    unittest.main()
