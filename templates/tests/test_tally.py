"""The tally (tmpl.tally): parse records counted by what the catalog could not carry.

    python tests/test_tally.py        (from templates/)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, os.pardir))

from tmpl import tally as T  # noqa: E402

SECRET = "Ottoline hid the Calderwick ledger"            # a text no output may show
OWN = {"id": "ledger-hiding", "kind": "attachment", "title": "what Ottoline did with the ledger", "slots": {"event": "event", "what": "thing"},
       "attaches": "event", "renders": ["(Concealing {event} {what})", "(Or (Member {what} hidden) (Member {what} lost))"]}
PLAIN = {"id": "either-way", "kind": "scope", "title": "one of two clauses", "slots": {"first": "clauses", "second": "clauses"},
         "renders": ["(Or {first} {second})"]}


def record(mode="improvise", templates=(), notes=(), unmapped=(), left=(), instances=(), issues=()):
    return {"mode": mode, "item": {"id": "x", "text": SECRET},
            "response": {"instances": list(instances), "templates": list(templates), "unmapped": list(unmapped), "issues": list(issues)},
            "improvised": list(notes), "validation": {"left_out": list(left)}}


class TheTally(unittest.TestCase):
    def files(self, rows, wrapped=()):
        d = tempfile.mkdtemp()
        one, many = os.path.join(d, "one.json"), os.path.join(d, "many.jsonl")
        with open(one, "w", encoding="utf-8") as fh:
            json.dump(rows[0], fh)
        with open(many, "w", encoding="utf-8") as fh:
            for r in rows[1:]:
                fh.write(json.dumps(r) + "\n")
            for r in wrapped:
                fh.write(json.dumps({"id": "c1", "run": "a", "mode": "improvise", "reply": {**r, "mode": "default"}}) + "\n")
            fh.write(json.dumps({"kind": "prime", "cost": 0.1}) + "\n")      # a runner's note: no parse, no complaint
            fh.write("{broken\n")
        return [one, many]

    def test_own_templates_are_counted_by_shape_and_twelve_names_for_one_construction_are_one_line(self):
        rows = [record(templates=[PLAIN]), record(templates=[{**PLAIN, "id": "or-clauses", "title": "another name"}]),
                record(templates=[OWN]), record(mode="default", unmapped=[{"span": "the Calderwick ledger", "code": "G00"}])]
        res = T.tally(self.files(rows))
        self.assertEqual(res["own_templates"], {"scope · Or": [2, 2], "attachment · Member + Or, 1 own head": [1, 1]})
        self.assertEqual(res["catalog_heads_in_own_templates"], {"Or": [3, 3], "Member": [1, 1]})
        self.assertEqual((res["counts"]["records"], res["counts"]["records in the improvise mode"], res["counts"]["records in the default mode"]), (4, 3, 1))
        self.assertEqual(res["counts"]["records that declare a template of their own"], 3)
        self.assertEqual(res["unreadable"][0].split(":")[-1].strip(), "not JSON")

    def test_notes_unmapped_words_left_out_pieces_and_remarks_are_counted_by_catalog_words(self):
        rows = [record(notes=[{"id": "r1", "t": "conditional", "note": "unless: the ledger stays hidden"}, {"id": "s1", "t": "negation", "note": "x"}],
                       unmapped=[{"span": "Calderwick", "code": "G02"}, {"span": "ledger", "code": "G02"}],
                       left=[{"kind": "claim", "ids": ["v1"]}], issues=[{"where": "conditional", "what": "the ledger case"}]),
                record(instances=[{"t": "conditional", "id": "r1", "improvised": "a note still on its instance"}])]
        res = T.tally(self.files(rows))
        self.assertEqual(res["stretched"], {"conditional": [2, 2], "negation": [1, 1]})
        self.assertEqual((res["unmapped"], res["left_out"], res["issues"]), ({"G02": [2, 1]}, {"claim": [1, 1]}, {"conditional": [1, 1]}))

    def test_nothing_of_a_text_is_printed_unless_the_names_are_asked_for(self):
        rows = [record(templates=[OWN], notes=[{"id": "a1", "t": "oblique", "note": "the Calderwick ledger"}],
                       unmapped=[{"span": "Calderwick", "code": "G00"}], issues=[{"where": "oblique", "what": "Ottoline"}])]
        quiet = T.tally(self.files(rows, wrapped=rows))
        shown = T.render(quiet) + json.dumps(quiet)
        for word in ("Ottoline", "Calderwick", "ledger", "Concealing", "hid"):
            self.assertNotIn(word, shown)
        self.assertEqual((quiet["counts"]["records"], quiet["counts"]["records in the improvise mode"]), (2, 2))   # a wrapped row is a record, in the mode its runner names
        named = T.tally(self.files(rows), names=True)
        self.assertEqual(named["coined_heads"], {"Concealing": [1, 1]})
        self.assertIn("ledger-hiding — what Ottoline did with the ledger", named["own_template_names"])

    def test_a_word_of_the_replys_in_a_place_meant_for_a_catalog_word_is_never_printed(self):
        ugly = record(mode="Ottoline's mode", templates=[{**OWN, "kind": "the Calderwick kind"}],
                      notes=[{"id": "a1", "t": "ledger-hiding", "note": "x"}],          # a note on an instance of its own template
                      unmapped=[{"span": "hid", "code": "Calderwick"}], issues=[{"where": "the ledger sentence", "what": "x"}])
        res = T.tally(self.files([ugly]))
        shown = T.render(res) + json.dumps(res)
        for word in ("Ottoline", "Calderwick", "ledger", "Concealing"):
            self.assertNotIn(word, shown)
        self.assertEqual(list(res["own_templates"]), ["another kind · Member + Or, 1 own head"])
        self.assertEqual((list(res["stretched"]), list(res["unmapped"]), list(res["issues"])),
                         (["(an instance of a template of the reply's own)"], ["(no gap code)"], ["(a place that is no template's id)"]))
        self.assertEqual(res["counts"]["records in another mode"], 1)

    def test_the_command_prints_and_fails_on_nothing_to_count(self):
        d = tempfile.mkdtemp()
        empty = os.path.join(d, "none.jsonl")
        with open(empty, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"kind": "prime"}) + "\n")
        self.assertEqual(T.main([empty]), 1)
        self.assertEqual(T.main(self.files([record(templates=[PLAIN])]) + ["--json"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=1)
