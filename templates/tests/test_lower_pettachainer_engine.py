"""The lowering for upstream PeTTaChainer master, on that engine: what ``tmpl.lower_pettachainer`` writes for it loads
whole, and the definitions beside the statements keep a narrowed class usable — its noun follows from it, and its parts
can be asked for.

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

from tmpl import lower as L, lower_pettachainer as LP  # noqa: E402  (pure Python: runs in the chainer's environment too)

try:
    from pettachainer import PeTTaChainer
except Exception:  # not the chainer's environment
    PeTTaChainer = None

TV = [1.0, 0.99]
# "A hive progress report arrived. A yellow bike fell. Three young men sang. Post it as a status report." — the records
# the emitter writes for such sentences, by hand: the narrowed classes under Member, as an argument, inside a sealed
# clause, in a class statement, and one that names an individual of the text.
RECORDS = [
    {"name": "x1_member", "term": ["Member", "sk_report_1", "report"], "truth": TV},
    {"name": "x1_member_2", "term": ["Member", "sk_report_1", ["Narrow", "report", ["Mod", "progress"]]], "truth": TV},
    {"name": "x1_member_3", "term": ["Member", "sk_report_1", ["Narrow", "report", ["And", ["Mod", "hive"], ["Mod", "progress"]]]], "truth": TV},
    {"name": "x2_member_2", "term": ["Member", "sk_bike_1", ["Narrow", "bike", ["Member", "yellow"]]], "truth": TV},
    {"name": "x2_implication", "term": ["Implication", ["Member", "sk_bike_1", ["Narrow", "bike", ["Member", "yellow"]]],
                                        ["Member", "sk_bike_1", "yellow"]], "truth": [0.9, 0.7]},
    {"name": "g1_groupof_2", "term": ["GroupOf", "sk_group_1", ["Narrow", "man", ["Member", "young"]]], "truth": TV},
    {"name": "s1_directive", "term": ["Directive", ["And", ["Member", "sk_post_1", "post"],
                                                    ["As", "sk_post_1", ["Narrow", "report", ["Mod", "status"]]]]], "truth": TV},
    {"name": "c1_inheritance", "term": ["Inheritance", ["Narrow", "cat", ["Mod", "farm"]], "lean"], "truth": [0.9, 0.7]},
    {"name": "x3_member_2", "term": ["Member", "sk_memo_1", ["Narrow", "memo", ["Mod", "sk_brackenford_1"]]], "truth": TV},
]
EMITTED = {"records": RECORDS, "types": {}, "functions": []}


def _refusals(statements: list[str]) -> list[str]:
    h = PeTTaChainer()
    bad = []
    for st in statements:
        try:
            h.add_atom(st)
        except Exception:
            bad.append(st)
    return bad


def _upstream_master() -> bool:
    """Is the installed chainer the one this target is for? It refuses a narrowed class under Member."""
    if PeTTaChainer is None:
        return False
    try:
        return bool(_refusals(["(: probe (Member sk_probe_1 (Narrow report (Mod progress))) (STV 1.0 0.99))"]))
    except Exception:  # a chainer that is installed but does not start here
        return False


def _values(statements: list[str], query: str) -> list[tuple]:
    h = PeTTaChainer()
    for st in statements:
        h.add_atom(st)
    out = []
    for a in h.query(query, steps=400, timeout_sec=0):
        m = re.search(r"^\(: (.*) \(STV ([0-9.e-]+) ([0-9.e-]+)\)\)$", str(a), re.S)
        out.append((m.group(1), float(m.group(2)), float(m.group(3))))
    return out


@unittest.skipUnless(_upstream_master(), "needs upstream PeTTaChainer master (the engine that takes a class as one symbol)")
class UpstreamMasterEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.low = LP.lower(EMITTED, "pettachainer-master")
        cls.kb = cls.low["statements"] + cls.low["definitions"]

    def test_the_lowering_loads_whole_where_the_notation_is_refused(self):
        self.assertEqual(_refusals(self.kb), [])
        refused = _refusals(L.notation(EMITTED)["statements"])
        self.assertEqual(len(refused), 7)                # every statement with a narrowed class but the one inside As

    def test_the_asked_word_of_a_sealed_question_loads_as_a_symbol(self):
        """ "Yusra asked who mended the barn." The notation's statement holds the asked word as a variable its term
        binds; this engine refuses a variable in a stored fact. The lowering's statement, the word a symbol, loads,
        and a question with a variable in the word's place finds it at its truth value."""
        body = ["And", ["Member", "sk_mend_1", "mend"], ["Agent", "sk_mend_1", "$who"], ["Patient", "sk_mend_1", "sk_barn_1"]]
        emitted = {"records": [{"name": "c1_member", "term": ["Member", "sk_ask_1", "ask"], "truth": TV},
                               {"name": "c1_theme", "term": ["Theme", "sk_ask_1", ["Question", "$who", body]], "truth": TV}],
                   "types": {}, "functions": []}
        low = LP.lower(emitted, "pettachainer-master")
        self.assertEqual(len(_refusals(L.notation(emitted)["statements"])), 1)
        self.assertEqual(_refusals(low["statements"]), [])
        found = _values(low["statements"], "(: $prf (Theme sk_ask_1 (Question $w (And (Member sk_mend_1 mend) (Agent sk_mend_1 $w) "
                                           "(Patient sk_mend_1 sk_barn_1)))) $tv)")
        self.assertEqual([(s, c) for _p, s, c in found], [(1.0, 0.99)])

    def test_every_example_of_the_catalog_loads_whole(self):
        """Every statement and every definition the lowering writes for the catalog's examples is one this engine
        stores. A refusal here is a spelling the lowering owes: a narrowed class under Member was one, a variable in
        a stored fact another (the asked word of a sealed question). Left out: a question text (its records are a
        query's content), an example read after a context, and an example the emitter itself refuses."""
        try:
            from tmpl import catalog as CAT, emit as E
        except Exception:                                    # the chainer's own environment, without the catalog's needs
            self.skipTest("needs the catalog (run from the repository's environment)")
        catalog = CAT.load()
        base = LP.predicates("pettachainer-master")
        refused, n, h = [], 0, None
        for tid in sorted(catalog):
            for section in ("shown", "held_out"):
                for ex in (catalog[tid].get("examples") or {}).get(section) or []:
                    insts = ex.get("instances")
                    if not insts or ex.get("context") or \
                            any((catalog.get(i.get("t")) or {}).get("family") == "question" for i in insts if isinstance(i, dict)):
                        continue
                    try:
                        low = LP.lower(E.emit({"id": "x", "instances": insts}, catalog), "pettachainer-master")
                    except E.EmitError:
                        continue
                    if n % 40 == 0:                          # a fresh engine now and then: the texts are unrelated
                        h = PeTTaChainer()
                        for name in base:
                            h.set_positive_only_predicate(name)
                    for name in low["predicates"]:
                        h.set_positive_only_predicate(name)
                    n += 1
                    for st in low["statements"] + low["definitions"]:
                        try:
                            h.add_atom(st.replace("(: ", f"(: e{n}_", 1))   # labels belong to one text: kept apart here
                        except Exception as exc:
                            refused.append((tid, ex["text"], st, str(exc)[:80]))
        self.assertEqual(refused, [])
        self.assertGreater(n, 1200)

    def test_a_things_noun_follows_from_its_narrowed_class(self):
        # the memo is stated only as a Brackenford memo: that it is a memo comes through the kind-of definition
        memo = [v for v in _values(self.kb, "(: $prf (Member sk_memo_1 memo) $tv)") if "kind__sk_memo__mod_sk_brackenford_1" in v[0]]
        self.assertEqual(len(memo), 1)
        self.assertEqual(memo[0][1], 1.0)
        self.assertGreater(memo[0][2], 0.95)

    def test_a_stated_noun_keeps_its_stated_value_beside_the_definitions(self):
        # the report is stated to be a report, and is one twice more through its two narrowed classes: still (1.0 0.99)
        self.assertEqual([(s, c) for _p, s, c in _values(self.kb, "(: $prf (Member sk_report_1 report) $tv)")], [(1.0, 0.99)])

    def test_an_adjectives_default_still_follows_from_the_class(self):
        yellow = _values(self.kb, "(: $prf (Member sk_bike_1 yellow) $tv)")
        self.assertEqual([(s, round(c, 3)) for _p, s, c in yellow], [(0.9, 0.7)])

    def test_a_class_named_after_the_consumers_symbol_loads_and_keeps_its_noun(self):
        low = LP.lower(EMITTED, "pettachainer-master", symbols={"sk_brackenford_1": "brackenford"})
        kb = low["statements"] + low["definitions"]
        self.assertEqual(_refusals(kb), [])
        self.assertIn("(: x3_member_2 (Member sk_memo_1 memo__mod_brackenford) (STV 1.0 0.99))", low["statements"])
        memo = [v for v in _values(kb, "(: $prf (Member sk_memo_1 memo) $tv)") if "kind__memo__mod_brackenford" in v[0]]
        self.assertEqual(len(memo), 1)
        self.assertGreater(memo[0][2], 0.95)

    def test_a_texts_class_symbols_are_declared_before_its_statements(self):
        """On that engine a kind-of definition is also read backwards, as weak evidence: is the plain cat a farm cat?
        gets a prior of almost no confidence — unless the text's class symbols (the ``predicates`` of its lowering)
        were declared positive-only BEFORE its statements were loaded. Declared afterwards they change nothing."""
        records = [{"name": "b1", "term": ["Member", "sk_cat_1", "cat"], "truth": TV},
                   {"name": "b2", "term": ["Member", "sk_cat_1", ["Narrow", "cat", ["Mod", "farm"]]], "truth": TV},
                   {"name": "b3", "term": ["Member", "sk_cat_2", "cat"], "truth": TV}]
        low = LP.lower({"records": records, "types": {"cat": ["Class"]}, "functions": []}, "pettachainer-master")
        self.assertEqual(low["predicates"], ["cat", "cat__mod_farm"])
        kb = low["statements"] + low["definitions"]

        def ask(when: str) -> list:
            h = PeTTaChainer()
            for name in LP.predicates("pettachainer-master") + (low["predicates"] if when == "before" else []):
                h.set_positive_only_predicate(name)
            for st in kb:
                h.add_atom(st)
            for name in low["predicates"] if when == "after" else []:
                h.set_positive_only_predicate(name)
            return [str(a) for a in h.query("(: $prf (Member sk_cat_2 cat__mod_farm) $tv)", steps=800, timeout_sec=0)]

        self.assertEqual(ask("before"), [])
        for when in ("never", "after"):
            got = ask(when)
            self.assertTrue(got and float(re.search(r"\(STV [0-9.e-]+ ([0-9.e-]+)\)\)$", got[0]).group(1)) < 0.05, (when, got))

    def test_a_class_can_be_asked_for_by_its_parts(self):
        query = LP.query(["Member", "$x", ["Narrow", "report", ["Mod", "$m"]]], "pettachainer-master")
        sure = {re.search(r"\(NarrowBy (\S+) \(Mod ([^\s()]+)\)\)", p).groups() for p, s, c in _values(self.kb, query) if s == 1.0 and c > 0.9}
        self.assertEqual(sure, {("report__mod_progress", "progress"), ("report__mod_hive__mod_progress", "hive"),
                                ("report__mod_hive__mod_progress", "progress")})


if __name__ == "__main__":
    unittest.main()
