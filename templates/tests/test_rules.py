"""The catalog's background rules: the neutral source (rules.yaml) validates, lowers to the chainer's
form (upstream PeTTaChainer master's), the generated files are fresh, the rules as stated type-check under C9
(inference mode, as the goldens do: rules carry variables, not declarations), and the validator catches unsound rules.

Run from ``templates/``: ``python tests/test_rules.py``
"""
from __future__ import annotations

import collections
import copy
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import lower_pettachainer as LP, rules as R, typecheck as T  # noqa: E402

RULES = R.load()


class SourceTests(unittest.TestCase):
    def test_source_validates_and_is_not_empty(self):
        self.assertGreaterEqual(len(RULES), 20)
        self.assertEqual(R.check(RULES, R.substrate_heads(), R.catalog_ids()), [])

    def test_lowering_form(self):
        for r in R.concrete(RULES):
            st = R.lower(r)
            name, atom = T.split_statement(st)
            if r.get("semantics") == "equivalence":                      # a two-way conditional, a denied side denying the other
                s = float(r["truth"]["strength"])
                self.assertTrue(st.startswith(f"(: {r['id']} (BiImplication "), st)
                self.assertTrue(st.endswith(f"(CTV (STV {2 * s / (1 + s)!r} {float(r['truth']['confidence'])!r}) (STV 0.0 1.0)))"), st)
                self.assertEqual(atom[0], "BiImplication")
                continue
            self.assertTrue(st.startswith(f"(: {r['id']} (Implication "), st)
            self.assertTrue(st.endswith("(STV 0.0 0.001)))"), st)        # nothing follows from a failed premise
            self.assertEqual(atom[0], "Implication")
        days = next(r for r in RULES if r["id"] == "days_before_day")
        self.assertIn("(Compute - ($d $n) -> $e)", R.lower(days))
        single = next(r for r in RULES if r["id"] == "result_holds")
        self.assertNotIn("(And ", R.lower(single))                       # one premise, no conjunction

    def test_a_rule_as_stated_is_in_the_notation(self):
        """``stated``: the rule as the source states it, no consumer's spelling — the role as the role, an equivalence
        as the substrate's link, a plain truth value."""
        continued = next(r for r in RULES if r["id"] == "state_continued")
        self.assertEqual(R.stated(continued), "(: state_continued (Implication (And (Continues $m) (Theme $m $c)) $c) (STV 1.0 0.9))")
        sym = next(r for r in RULES if r["id"] == "samedegree_sym")
        self.assertEqual(R.stated(sym), "(: samedegree_sym (Equivalence (SameDegree $s $x $y) (SameDegree $s $y $x)) (STV 1.0 0.99))")
        days = next(r for r in RULES if r["id"] == "days_before_day")
        self.assertIn("(Compute - ($d $n) -> $e)", R.stated(days))

    def test_the_retired_engine_line_has_no_lowering(self):
        rule = next(r for r in RULES if r["id"] == "coref_agent")
        with self.assertRaisesRegex(R.RulesError, "retired"):
            R.lower(rule, "pettachainer")
        with self.assertRaisesRegex(ValueError, "retired"):
            LP.predicates("pettachainer")
        self.assertEqual((R.TARGETS, LP.TARGETS), ((R.MASTER,), (LP.MASTER,)))

    def test_sealed_clause_rules_expand_by_tense_and_lower_when_the_chainer_can(self):
        """A rule over a sealed clause stands for one rule per matrix tense, the tense carried
        onto the clause's event named by the clause-event computation, a capability it requires: the engine
        lacks it, so the rule is listed as not written; for a consumer with the capability it lowers; a
        placeholder without ``expand`` is a problem."""
        src = next(r for r in RULES if r["id"] == "theme_entailed")
        variants = R.expand(src)
        self.assertEqual([v["id"] for v in variants], ["theme_entailed", "theme_entailed_past", "theme_entailed_future"])
        none, past = variants[0], variants[1]
        self.assertEqual(none["premises"], ["(Entails $m)", "(Theme $m $c)"])
        self.assertEqual(none["conclusion"], "$c")
        self.assertEqual(past["premises"], ["(Entails $m)", "(Theme $m $c)", "(Past $m)"])
        self.assertEqual(past["conclusion"], "(And $c (Past $o))")
        self.assertIn("(Compute clause-event ($c) -> $o)", R.lower(past))
        self.assertEqual(R.expand(next(r for r in RULES if r["id"] == "theme_precluded"))[2]["conclusion"], "(Not (And $c (Future $o)))")
        self.assertNotIn("expand", past)
        self.assertFalse(R.runnable(src))                                # the engine cannot name the event inside a sealed clause
        pending = R.render(RULES)
        self.assertNotIn("(: theme_entailed", pending)
        self.assertIn("theme_entailed — an entailing event's sealed Theme holds", pending)
        caps = R.TARGET_CAPABILITIES[R.MASTER]                           # the same consumer with the capability
        R.TARGET_CAPABILITIES[R.MASTER] = caps | {"clause-event"}
        try:
            self.assertTrue(R.runnable(src))
            rendered = R.render(RULES)
            self.assertEqual(rendered.count("(: theme_entailed"), 3)
            self.assertEqual(rendered.count("(: theme_precluded"), 3)
            self.assertNotIn("theme_entailed —", rendered.split(";; ===== ")[0])
        finally:
            R.TARGET_CAPABILITIES[R.MASTER] = caps
        stray = copy.deepcopy(next(r for r in RULES if r["id"] == "result_holds"))
        stray["conclusion"] = "{tensed}"
        self.assertTrue(any("placeholder" in p for p in R.check([stray], R.substrate_heads(), R.catalog_ids())))
        unknown = copy.deepcopy(src); unknown["requires"] = "telepathy"
        self.assertTrue(any("unknown capability" in p for p in R.check([unknown], R.substrate_heads(), R.catalog_ids())))

    def test_equivalences_lower_to_a_two_way_conditional_and_validate(self):
        """A rule with semantics equivalence lowers to a two-way conditional whose denied side denies the
        other; the validator wants one premise, the same variables on both sides, no computation,
        no skolem term."""
        sym = next(r for r in RULES if r["id"] == "samedegree_sym")
        self.assertEqual(R.lower(sym), "(: samedegree_sym (BiImplication (SameDegree $s $x $y) (SameDegree $s $y $x)) "
                                       "(CTV (STV 1.0 0.99) (STV 0.0 1.0)))")
        self.assertGreaterEqual(sum(1 for r in RULES if r.get("semantics") == "equivalence"), 3)
        heads, ids = R.substrate_heads(), R.catalog_ids()
        bad = copy.deepcopy(sym); bad["conclusion"] = "(SameDegree $s $y $z)"
        self.assertTrue(any("same variables" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(sym); bad["premises"] = ["(SameDegree $s $x $y)", "(Member $x $s)"]
        self.assertTrue(any("exactly one premise" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(sym); bad["computations"] = [{"result": "$q", "op": "+", "args": ["$x", 1]}]
        self.assertTrue(any("no computations" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(sym); bad["conclusion"] = "(SameDegree $s (sk_sym $x) $y)"
        self.assertTrue(any("skolem" in p for p in R.check([bad], heads, ids)))

    def test_a_rule_over_one_stated_fact_also_stands_for_that_fact_in_the_past_and_the_future(self):
        """A state is stated flat in the present and under its tense otherwise; a rule that declares its one such
        premise as ``tensed`` stands for three: as written, and with that premise and the conclusion under the tense."""
        unit = next(r for r in RULES if r["id"] == "unit_measure")
        self.assertEqual(unit["tensed"], "(Measure $x $d $n $u)")
        plain, past, future = R.expand(unit)
        self.assertEqual([v["id"] for v in (plain, past, future)], ["unit_measure", "unit_measure_past", "unit_measure_future"])
        self.assertEqual((plain["premises"], plain["conclusion"]), (unit["premises"], unit["conclusion"]))
        self.assertNotIn("tensed", plain)
        self.assertEqual(past["premises"], ["(Past (Measure $x $d $n $u))", "(UnitFactor $u $c $f)"])   # the lexicon fact as written
        self.assertEqual(past["conclusion"], "(Past (Measure $x $d $m $c))")
        self.assertEqual(R.lower(past, R.MASTER),
                         "(: unit_measure_past (Implication (And (Past (Measure $x $d $n $u)) (UnitFactor $u $c $f) "
                         "(Compute * ($n $f) -> $m)) (Past (Measure $x $d $m $c))) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))")
        self.assertEqual(future["conclusion"], "(Future (Measure $x $d $m $c))")
        link = next(r for r in RULES if r["id"] == "coref_member")                # an identity link holds at any time
        self.assertEqual(link["premises"], ["(Member $m $k)", "(Coref $m $a)"])
        self.assertEqual(R.expand(link)[1]["premises"], ["(Past (Member $m $k))", "(Coref $m $a)"])   # the stated fact first
        turned = {**link, "premises": link["premises"][::-1]}                     # … however the rule is written
        self.assertEqual(R.expand(turned)[1]["premises"], ["(Past (Member $m $k))", "(Coref $m $a)"])
        for rid in ("pole_more", "pole_moreby", "pole_samedegree", "coref_member", "coref_locatedin"):
            written = next(r for r in RULES if r["id"] == rid)                    # as written too: before the link or the
            self.assertEqual(written["premises"][0], written["tensed"], rid)      # lexicon fact (a measured cost)
        for src in RULES:                                                         # in every variant, whatever the rule's order —
            for variant in R.expand(src)[1:] if src.get("tensed") else []:        # unless the rule keeps its own (the link first)
                under = [bool(re.match(r"\((?:Not \()?(?:Past|Future) ", p)) for p in variant["premises"]]   # a denied fact: (Not (Past …))
                if src.get("tensed_order") == "as_written":
                    self.assertEqual(under, [p in R.tensed_facts(src) for p in src["premises"]], variant["id"])
                    continue
                self.assertEqual(under, sorted(under, reverse=True), variant["id"])
                self.assertEqual(sorted(re.sub(r"^\((?:Past|Future) (.*)\)$", r"\1", p) for p in variant["premises"]),
                                 sorted(src["premises"]), variant["id"])
        sym = R.expand(next(r for r in RULES if r["id"] == "samedegree_sym"))[1]  # an equivalence: both sides
        self.assertEqual(R.lower(sym), "(: samedegree_sym_past (BiImplication (Past (SameDegree $s $x $y)) "
                                       "(Past (SameDegree $s $y $x))) (CTV (STV 1.0 0.99) (STV 0.0 1.0)))")
        text = R.render(RULES)
        for rid in ("unit_measure_past", "unit_measure_future", "coref_member_past", "most_rank_one_past"):
            self.assertIn(f"(: {rid} ", text)
        for src in RULES:                                                         # one fact: as reliable as the rule
            if isinstance(src.get("tensed"), str):
                self.assertTrue(all(v["truth"] == src["truth"] for v in R.expand(src)), src["id"])
        heads, ids = R.substrate_heads(), R.catalog_ids()
        self.assertEqual(R.check([copy.deepcopy(unit)], heads, ids), [])
        bad = copy.deepcopy(unit); bad["tensed"] = "(Measure $x $d $n $v)"        # not a premise of the rule
        self.assertTrue(any("one of the rule's premises as written there" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(unit); bad["tensed_truth"] = {"strength": 0.9, "confidence": 0.7}  # one fact: no default
        self.assertTrue(any("keep its truth" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(next(r for r in RULES if r["id"] == "theme_entailed")); bad["tensed"] = bad["premises"][0]
        self.assertTrue(any("neither expands" in p for p in R.check([bad], heads, ids)))
        taken = {k: v for k, v in copy.deepcopy(unit).items() if k != "tensed"}
        taken["id"] = "unit_measure_past"                                                      # a variant's id is an id
        self.assertTrue(any("duplicate id" in p for p in R.check([copy.deepcopy(unit), taken], heads, ids)))

    def test_a_denied_fact_keeps_its_denial_outside_the_tense(self):
        """The catalog writes a denied state with the denial outside its tense — the keg did not hold 30: ``(Not (Past
        (Measure sk_keg_1 capacity 30 unspecified)))`` —, so the variants of a rule that reads a DENIED fact state it that
        way, and conclude that way: the three rules that carry a denied figure into the unit the text leaves out."""
        for rid, head in (("unit_implied_denied", "Measure"), ("unit_implied_atleast_denied", "MeasureAtLeast"),
                          ("unit_implied_atmost_denied", "MeasureAtMost")):
            src = next(r for r in RULES if r["id"] == rid)
            self.assertEqual(src["premises"], ["(ImpliedUnit $x $d $u)", f"(Not ({head} $x $d $n unspecified))"])
            self.assertEqual(src["conclusion"], f"(Not ({head} $x $d $n $u))")
            plain, past, future = R.expand(src)
            self.assertEqual((plain["premises"], plain["conclusion"]), (src["premises"], src["conclusion"]))
            for variant, tense in ((past, "Past"), (future, "Future")):                # the link first, as the rule is written
                self.assertEqual(variant["premises"], ["(ImpliedUnit $x $d $u)", f"(Not ({tense} ({head} $x $d $n unspecified)))"])
                self.assertEqual(variant["conclusion"], f"(Not ({tense} ({head} $x $d $n $u)))")
                self.assertEqual(variant["truth"], src["truth"])
        past = R.expand(next(r for r in RULES if r["id"] == "unit_implied_denied"))[1]
        self.assertEqual(R.lower(past, R.MASTER),
                         "(: unit_implied_denied_past (Implication (And (ImpliedUnit $x $d $u) (Not (Past (Measure $x $d $n unspecified)))) "
                         "(Not (Past (Measure $x $d $n $u)))) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))")
        self.assertNotIn("(Past (Not ", R.render(RULES))                               # nowhere the other way round
        positive = R.expand(next(r for r in RULES if r["id"] == "unit_implied"))[1]    # a stated fact as before
        self.assertEqual(positive["premises"], ["(ImpliedUnit $x $d $u)", "(Past (Measure $x $d $n unspecified))"])

    def test_a_rule_over_two_stated_facts_reads_them_under_one_tense_as_a_default(self):
        """Two things said in the past need not have held together: a rule over two stated facts lists both as
        ``tensed`` and states the truth of its variants — a default at the catalog's weakest claim kind, never the
        rule's own reliability. No variant mixes a fact under a tense with a flat one."""
        chain = next(r for r in RULES if r["id"] == "located_trans")
        self.assertEqual(chain["tensed"], ["(LocatedIn $x $y)", "(LocatedIn $y $z)"])
        self.assertEqual(chain["tensed_truth"], {"strength": 0.9, "confidence": 0.7})
        plain, past, future = R.expand(chain)
        self.assertEqual((plain["premises"], plain["conclusion"], plain["truth"]),
                         (chain["premises"], chain["conclusion"], chain["truth"]))
        self.assertNotIn("tensed_truth", plain)
        self.assertEqual(past["premises"], ["(Past (LocatedIn $x $y))", "(Past (LocatedIn $y $z))"])
        self.assertEqual(R.lower(past, R.MASTER),
                         "(: located_trans_past (Implication (And (Past (LocatedIn $x $y)) (Past (LocatedIn $y $z))) "
                         "(Past (LocatedIn $x $z))) (CTV (STV 0.9 0.7) (STV 0.0 0.001)))")
        self.assertEqual(R.lower(future),
                         "(: located_trans_future (Implication (And (Future (LocatedIn $x $y)) (Future (LocatedIn $y $z))) "
                         "(Future (LocatedIn $x $z))) (CTV (STV 0.9 0.7) (STV 0.0 0.001)))")
        gap = R.expand(next(r for r in RULES if r["id"] == "measure_moreby"))[1]      # a computation and a guard as written
        self.assertEqual(R.lower(gap),
                         "(: measure_moreby_past (Implication (And (Past (Measure $x $d $a $u)) (Past (Measure $y $d $b $u)) "
                         "(Compute - ($a $b) -> $g) (Compute > ($g 0) -> true)) (Past (MoreBy $d $x $y $g $u))) "
                         "(CTV (STV 0.9 0.7) (STV 0.0 0.001)))")
        kept = R.expand(next(r for r in RULES if r["id"] == "coref_measure"))        # a rule that keeps its order: the link first
        self.assertEqual([v["premises"] for v in kept], [["(Coref $m $a)", "(Measure $m $d $n $u)"], ["(Coref $m $a)", "(Past (Measure $m $d $n $u))"],
                                                         ["(Coref $m $a)", "(Future (Measure $m $d $n $u))"]])
        self.assertTrue(all("tensed_order" not in v for v in kept))
        self.assertEqual(R.expand(next(r for r in RULES if r["id"] == "coref_member"))[1]["premises"], ["(Past (Member $m $k))", "(Coref $m $a)"])
        bound = R.expand(next(r for r in RULES if r["id"] == "most_bounds"))[1]       # a denial stays outside the tense,
        self.assertEqual(bound["premises"], ["(Past (Most $s $x $c))", "(Past (Member $y $c))"])
        self.assertEqual(bound["conclusion"], "(Not (Past (More $s $y $x)))")         # as the catalog writes a denied state
        two = ("measure_same", "measure_moreby", "located_trans", "located_in_part", "part_located", "partof_trans",
               "more_trans", "morebydiff_trans", "rank_orders", "most_exceeds", "most_bounds")
        self.assertEqual({r["id"] for r in RULES if isinstance(r.get("tensed"), list)}, set(two))
        text = R.render(RULES)
        for rid in two:
            src = next(r for r in RULES if r["id"] == rid)
            self.assertEqual(len(src["tensed"]), 2, rid)
            for head, v in zip(("Past", "Future"), R.expand(src)[1:]):
                self.assertEqual(v["truth"], {"strength": 0.9, "confidence": 0.7}, v["id"])
                self.assertEqual(sum(p.startswith(f"({head} ") for p in v["premises"]), 2, v["id"])   # both, under one tense
                self.assertIn(f"(: {v['id']} ", text)
        heads, ids = R.substrate_heads(), R.catalog_ids()
        self.assertEqual(R.check([copy.deepcopy(chain)], heads, ids), [])
        bad = copy.deepcopy(chain); del bad["tensed_truth"]                           # a default states its truth
        self.assertTrue(any("states tensed_truth" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(chain); bad["tensed"] = ["(LocatedIn $x $y)"]             # a list names two or more
        self.assertTrue(any("two or more" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(chain); bad["tensed"] = ["(LocatedIn $x $y)", "(LocatedIn $x $y)"]
        self.assertTrue(any("two or more" in p for p in R.check([bad], heads, ids)))
        bad = copy.deepcopy(next(r for r in RULES if r["id"] == "coref_agent"))       # a truth for variants it has not
        bad["tensed_truth"] = {"strength": 0.9, "confidence": 0.7}
        self.assertTrue(any("tensed must be" in p for p in R.check([bad], heads, ids)))

    def test_an_offset_from_an_event_reads_the_events_time(self):
        rule = next(r for r in RULES if r["id"] == "days_before_event_day")
        self.assertEqual(R.lower(rule, R.MASTER),
                         "(: days_before_event_day (Implication (And (BeforeBy $t $a $n day) (Time $a $ta) (Day $ta $d) "
                         "(Compute - ($d $n) -> $e)) (Day $t $e)) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))")
        ids = {r["id"] for r in RULES}
        for unit in ("day", "month", "year"):                                     # a twin for each rule on a time anchor
            for side in ("before", "after"):
                self.assertIn(f"days_{side}_{unit}", ids)
                self.assertIn(f"days_{side}_event_{unit}", ids)

    def test_validator_catches_unsound_rules(self):
        base = copy.deepcopy(next(r for r in RULES if r["id"] == "coref_agent"))
        heads, ids = R.substrate_heads(), R.catalog_ids()
        unbound = copy.deepcopy(base); unbound["conclusion"] = "(Agent $e $z)"
        self.assertTrue(any("$z" in p for p in R.check([unbound], heads, ids)))
        unknown = copy.deepcopy(base); unknown["premises"] = ["(Coref $m $a)", "(Agentt $e $m)"]
        self.assertTrue(any("unknown head" in p for p in R.check([unknown], heads, ids)))
        badop = copy.deepcopy(base); badop["computations"] = [{"result": "$q", "op": "^", "args": ["$e"]}]
        self.assertTrue(any("op must be" in p for p in R.check([badop], heads, ids)))
        dup = [copy.deepcopy(base), copy.deepcopy(base)]
        self.assertTrue(any("duplicate id" in p for p in R.check(dup, heads, ids)))
        badtruth = copy.deepcopy(base); badtruth["truth"] = {"strength": 1.5, "confidence": 0.9}
        self.assertTrue(any("truth" in p for p in R.check([badtruth], heads, ids)))


class UpstreamMasterTests(unittest.TestCase):
    """The target: the rules in upstream PeTTaChainer master's spelling, in the two generated files."""

    def test_an_implication_keeps_its_form_with_that_engines_negative_branch(self):
        rule = next(r for r in RULES if r["id"] == "coref_agent")
        self.assertEqual(R.lower(rule, R.MASTER),
                         "(: coref_agent (Implication (And (Coref $m $a) (Agent $e $m)) (Agent $e $a)) (CTV (STV 1.0 0.99) (STV 0.0 0.001)))")
        self.assertEqual(R.lower(rule), R.lower(rule, R.MASTER))                             # the default target
        days = next(r for r in RULES if r["id"] == "days_before_day")
        self.assertIn("(Compute - ($d $n) -> $e)", R.lower(days, R.MASTER))                  # a computation is spelled the same
        with self.assertRaises(R.RulesError):
            R.lower(rule, "some-other-engine")

    def test_an_equivalence_is_a_two_way_conditional_there(self):
        sym = next(r for r in RULES if r["id"] == "samedegree_sym")
        self.assertEqual(R.lower(sym, R.MASTER),
                         "(: samedegree_sym (BiImplication (SameDegree $s $x $y) (SameDegree $s $y $x)) (CTV (STV 1.0 0.99) (STV 0.0 1.0)))")
        weaker = copy.deepcopy(sym); weaker["truth"] = {"strength": 0.5, "confidence": 0.9}
        self.assertIn("(CTV (STV 0.6666666666666666 0.9) (STV 0.0 1.0))", R.lower(weaker, R.MASTER))   # 2s / (1 + s): an equivalence of strength s, in one direction

    def test_what_that_engine_cannot_run_is_listed_and_not_written(self):
        closures = R.load_closures(rules=RULES)
        left = R.unwritten(RULES, closures, R.MASTER)
        self.assertEqual(collections.Counter(why for _r, why in left),
                         {"requires clause-event": 2, "requires evidence-tracking": 3})
        ids = {r["id"] for r, _why in left}
        self.assertEqual({r["id"] for r, why in left if why == "requires evidence-tracking"},    # the SECOND place of a relation
                         {"coref_whole", "coref_place", "coref_moreby_second"})
        self.assertEqual({r["id"] for r, why in left if why == "requires clause-event"}, {"theme_entailed", "theme_precluded"})
        low = R.lowered(RULES, closures, R.MASTER)
        written = {r["id"] for r in low}
        self.assertFalse(written & {v["id"] for v in R.concrete([r for r in RULES if r["id"] in ids])})   # none of their variants
        self.assertTrue({"coref_part", "coref_locatedin", "coref_moreby_first", "coref_part_past"} <= written)   # the first place stays
        # the rules that conclude a bound term are written (the specializing heads make them usable), and the closure
        # is unrolled whole: no rule of that stage is left out
        self.assertTrue({"look_holds", "state_continued", "counterfactual_antecedent_false", "obligation_permits",
                         "kin_state_theme"} <= written)
        self.assertEqual([r["id"] for r in low if r["stage"] == "closure"],
                         [v["id"] for src in R.unroll(RULES, closures) if R.stage_of(src) == "closure" for v in R.expand(src)])
        text = R.render(RULES, R.MASTER)
        self.assertIn(";;   theme_entailed — an entailing event's sealed Theme holds, at the event's tense (requires clause-event)", text)
        self.assertNotIn("look_holds —", text.split(";; ===== ")[0])                           # no longer among the unwritten
        statements = [ln for ln in text.splitlines() if ln.startswith("(: ")]
        rules = [ln for ln in statements if "(Implication " in ln or "(BiImplication " in ln]
        self.assertEqual(len(rules), sum(1 for r in low if r["stage"] == "query"))
        self.assertFalse([ln for ln in rules if "clause-event" in ln or ln.startswith(("(: kin_compose", "(: kin_lift", "(: kin_stated"))])
        closure_text = R.render_closure(RULES, R.MASTER, closures)                            # the closure stage: a file of its own
        closure_rules = [ln for ln in closure_text.splitlines() if ln.startswith("(: ")]
        self.assertEqual(closure_rules, [r["text"] for r in low if r["stage"] == "closure"])
        self.assertTrue(closure_rules and all(ln.endswith("(STV 0.0 0.001)))") for ln in closure_rules))
        self.assertTrue(closure_text.startswith(";; The CLOSURE stage") and "UPSTREAM PeTTaChainer" in closure_text.splitlines()[0])
        self.assertFalse([ln for ln in statements if "(Equivalence " in ln or "(STV 0.0 0.0)))" in ln])
        self.assertEqual(sum("(BiImplication " in ln for ln in rules),
                         sum(1 for r in R.concrete(RULES) if r.get("semantics") == "equivalence"))
        facts = R.load_facts(rules=RULES)
        self.assertEqual([ln for ln in statements if ln not in rules], R.statements_of(facts))   # the lexicon: plain statements

    def test_the_generated_file_for_that_engine_is_fresh(self):
        self.assertEqual(open(R.GENERATED_MASTER, encoding="utf-8").read(), R.render(RULES, R.MASTER))
        self.assertEqual(open(R.GENERATED_MASTER_CLOSURE, encoding="utf-8").read(), R.render_closure(RULES, R.MASTER))

    def test_the_heads_that_bind_a_concluded_term_are_declared_specializing(self):
        """A rule that concludes the variable a premise binds, bare or denied, is usable on that engine once the binding
        premise's head is specializing; a rule whose conclusion has a head of its own needs none."""
        closures = R.load_closures(rules=RULES)
        heads = R.specializing(RULES, R.MASTER, closures)
        self.assertEqual(heads, ["Counterfactual", "Look", "Sound", "Feel", "Smell", "Taste", "Seem", "Appear", "ThemeClause", "Kin"])
        self.assertNotIn("Obligated", heads)                                                  # (Obligated $p) → (Permitted $p)
        # a ROLE is never declared: the rule that binds its clause through one reads the role's clause head on that
        # engine, and that head is the one declared (every premise on a declared head reads stored statements alone)
        self.assertFalse(set(heads) & R.substrate_roles())
        self.assertEqual(R.clause_heads(RULES, R.MASTER), {"Theme": "ThemeClause"})
        continued = next(r for r in RULES if r["id"] == "state_continued")
        self.assertEqual(continued["premises"], ["(Continues $m)", "(Theme $m $c)"])          # the source: the role
        self.assertEqual(R.target_premises(continued, R.MASTER), ["(Continues $m)", "(ThemeClause $m $c)"])
        self.assertIn("(: state_continued (Implication (And (Continues $m) (ThemeClause $m $c)) $c) (CTV (STV 1.0 0.9) (STV 0.0 0.001)))",
                      R.render(RULES, R.MASTER).splitlines())
        link = next(r for r in RULES if r["id"] == "coref_theme")                             # a role premise that binds no concluded clause
        self.assertEqual(R.target_premises(link, R.MASTER), link["premises"])
        self.assertIn(f"{R.CLAUSE_HEADS_LINE} Theme=ThemeClause", R.render(RULES, R.MASTER).splitlines())
        # a closure's head: its relation read back as a state is a class atom whose class is a variable (kin_state_member)
        self.assertEqual(R.specializing(RULES, R.MASTER), heads[:-1])                         # without the closures: the bound terms only
        reader = [r for r in RULES if r["id"] == "kin_state_member"]
        self.assertEqual(R.specializing(reader, R.MASTER, closures), ["Kin"])
        for other in ("coref_member", "weekday_class", "kin_gender", "kin_state_bearer"):     # a class a text's fact binds, a closure's
            self.assertEqual(R.specializing([r for r in RULES if r["id"] == other], R.MASTER, closures), [], other)   # own rule, a role
        self.assertEqual(LP.specializing(R.MASTER), heads)                                    # the generated file's header says the same
        self.assertIn(f"{R.SPECIALIZING_LINE} {' '.join(heads)}", R.render(RULES, R.MASTER).splitlines())
        only = [r for r in RULES if r["id"] == "obligation_permits"]
        self.assertEqual(R.specializing(only, R.MASTER), [])

    def test_the_classes_the_rules_state_are_declared_with_the_predicates(self):
        """On that engine a class is a predicate: the ones the rules themselves state or ask for — written out, or the
        values the lexicon gives a class variable — are declared with the heads, before anything is loaded."""
        facts, closures = R.load_facts(rules=RULES), R.load_closures(rules=RULES)
        classes = R.rule_classes(RULES, facts, closures, R.MASTER)
        self.assertEqual(classes, sorted(set(classes)))
        for name in ("male", "female", "daughter", "uncle", "aunt_or_uncle", "grandparent", "sibling_in_law", "tired"):
            self.assertIn(name, classes)                    # a word's gender, the words, the relations a closure builds, a feeling
        for name in ("metre", "tall", "north", "monday"):   # lexicon symbols that are no class of anything a rule states
            self.assertNotIn(name, classes)
        self.assertFalse(set(classes) & R.substrate_heads())
        self.assertTrue(set(classes) <= set(LP.predicates(R.MASTER)))
        self.assertIn(f"{R.CLASSES_LINE} {' '.join(classes)}", R.render(RULES, R.MASTER).splitlines())

    def test_every_head_the_rules_use_is_a_predicate_the_consumer_declares(self):
        names = set(LP.predicates(R.MASTER))
        heads = R.substrate_heads()
        classes = set(R.rule_classes(RULES, R.load_facts(rules=RULES), R.load_closures(rules=RULES), R.MASTER))
        self.assertEqual(sorted(names - heads - classes), ["Is", "NarrowBy", "ThemeClause"])   # the lowering's own heads: a class's definition (two), a role's clause
        used = {h for r in RULES for a in r["premises"] + [r["conclusion"]] for h in R._heads(T.parse(a), set())}
        logical = {"And", "Or", "Not", "Member", "Inheritance", "Implication"}
        self.assertEqual(sorted((used & heads) - logical - names), [])
        facts = {g["head"] for g in R.load_facts(rules=RULES)}
        self.assertEqual(sorted(facts - names), [])
        self.assertIn('tmpl.lower_pettachainer.predicates("pettachainer-master")', R.render(RULES, R.MASTER))


class FactsTests(unittest.TestCase):
    def test_facts_validate_and_lower(self):
        facts = R.load_facts(rules=RULES)
        self.assertGreaterEqual(len(R.statements_of(facts)), 40)
        groups = {g["id"]: g for g in facts}
        self.assertEqual(groups["pole"]["head"], "ScaleOpposite")
        self.assertEqual(R.lower_fact(groups["pole"], ["short", "tall"]), "(: pole_short_tall (ScaleOpposite short tall) (STV 1.0 0.99))")
        self.assertIn("(: unit_centimetre_metre (UnitFactor centimetre metre 0.01) (STV 1.0 0.99))", R.statements_of(facts))
        rendered = R.render(RULES, facts=facts)
        self.assertLess(rendered.index("(: pole_short_tall"), rendered.index("(: result_holds"))      # facts before rules
        self.assertEqual(R.render(RULES), rendered)                                                     # the default loads the same facts

    def test_facts_validator(self):
        arities, ids = R.substrate_arities(), R.catalog_ids()
        base = {"id": "pole", "meaning": "m", "head": "ScaleOpposite", "truth": {"strength": 1.0, "confidence": 0.99},
                "reads": ["comparative"], "entries": [["short", "tall"]]}
        self.assertEqual(R.check_facts([base], arities, ids), [])
        bad = copy.deepcopy(base); bad["head"] = "ScaleOpposit"
        self.assertTrue(any("unknown head" in p for p in R.check_facts([bad], arities, ids)))
        bad = copy.deepcopy(base); bad["entries"] = [["short"]]
        self.assertTrue(any("takes 2" in p for p in R.check_facts([bad], arities, ids)))
        bad = copy.deepcopy(base); bad["entries"] = [["short", "$x"]]
        self.assertTrue(any("not a lowercase symbol" in p for p in R.check_facts([bad], arities, ids)))
        bad = copy.deepcopy(base); bad["entries"] = [["short", "tall"], ["short", "tall"]]
        self.assertTrue(any("duplicate entry" in p for p in R.check_facts([bad], arities, ids)))
        self.assertTrue(any("already used" in p for p in R.check_facts([base], arities, ids, seen={"pole_short_tall"})))
        bad = copy.deepcopy(base); bad["reads"] = ["nowhere"]
        self.assertTrue(any("unknown template" in p for p in R.check_facts([bad], arities, ids)))


class TypecheckTests(unittest.TestCase):
    def test_the_rules_as_stated_typecheck(self):
        try:
            import petta  # noqa: F401
        except Exception:
            self.skipTest("petta package not importable")
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            # every rule as the source states it (the ones the engine cannot run included), and the lexicon
            fh.write(json.dumps({"id": "rules", "statements": [R.stated(r) for r in R.concrete(RULES)] + R.statements_of(R.load_facts(rules=RULES))}) + "\n")
            path = fh.name
        report = path + ".report.json"
        try:
            T.main([path, "--report", report])
            with open(report, encoding="utf-8") as fh:
                rep = json.load(fh)
        finally:
            for p in (path, report):
                if os.path.exists(p):
                    os.remove(p)
        bad = [f for f in rep["findings"] if f["kind"] in ("type", "type-conflict", "parse-error")]
        self.assertEqual(bad, [], bad[:2])


if __name__ == "__main__":
    unittest.main()
