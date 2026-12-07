"""The sentence-by-sentence path and the templates a reply declares itself (tmpl.blocks + tmpl.imagine; the improvise
mode): a template of a sentence's reply is named ``s<k>.<id>`` in the block; two sentences may each declare one of the
same name; a later sentence never changes an earlier record and may use an earlier template by its qualified id; a
declaration that cannot be read refuses its sentence alone; ``walk`` carries the templates of an improvise reply and
shows the qualified name in the next sentence's context; a default-mode reply's are not read.

    python tests/test_blocks_imagine.py        (from templates/)
"""
from __future__ import annotations

import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import blocks as B, catalog as CAT  # noqa: E402

CATALOG = CAT.load()

# "Ottoline left."
LEFT = [{"t": "named-entity", "id": "n1", "name": "Ottoline", "span": "Ottoline"},
        {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "Ottoline left"}]
# "Teodor whistled as if Lamine had won." — an attachment of the reply's own, over a clause the text does not assert
AS_IF = {"id": "as-if", "kind": "attachment", "title": "the event happens in the way a supposed clause would make it",
         "slots": {"event": "event", "supposed": "clauses"}, "attaches": "event", "renders": ["(AsIf {event} {supposed})"]}
WHISTLED = [{"t": "named-entity", "id": "n1", "name": "Teodor", "span": "Teodor"},
            {"t": "named-entity", "id": "n2", "name": "Lamine", "span": "Lamine"},
            {"t": "activity", "id": "v1", "verb": "whistle", "actor": "@n1", "tense": "past", "span": "Teodor whistled"},
            {"t": "activity", "id": "v2", "verb": "win", "actor": "@n2", "tense": "past", "span": "Lamine had won"},
            {"t": "as-if", "id": "a1", "event": "@v1", "supposed": ["@v2"], "span": "as if Lamine had won"}]
# "Yusra laughed as if the roof leaked." — the same name, another shape
AS_IF_2 = {**AS_IF, "renders": ["(AsThough {event} {supposed})"]}
LAUGHED = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
           {"t": "witness", "id": "x1", "class": "roof", "definite": True, "span": "the roof"},
           {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@n1", "tense": "past", "span": "Yusra laughed"},
           {"t": "activity", "id": "v2", "verb": "leak", "actor": "@x1", "tense": "past", "span": "the roof leaked"},
           {"t": "as-if", "id": "a1", "event": "@v1", "supposed": ["@v2"], "span": "as if the roof leaked"}]
SUPPOSED = "(AsIf sk_whistle_1 (And (Member sk_win_1 win) (Agent sk_win_1 sk_lamine_1) (Past sk_win_1)))"


def block(*parts):
    """``(text, instances)`` per sentence, or ``(text, instances, templates)``."""
    return [{"k": k, "text": p[0], "instances": B.qualify(p[1], k), **({"templates": p[2], "mode": "improvise"} if len(p) > 2 else {})}
            for k, p in enumerate(parts, start=1)]


def terms(rec):
    return [s.split(" ", 2)[2].rsplit(" (STV", 1)[0] for s in rec["statements"]]


class ASentencesOwnTemplates(unittest.TestCase):
    def test_a_sentence_is_read_with_the_templates_its_reply_declares(self):
        one, two = B.block_records(block(("Ottoline left.", LEFT), ("Teodor whistled as if Lamine had won.", WHISTLED, [AS_IF])), CATALOG)
        self.assertEqual((one["status"], two["status"]), ("ok", "ok"), two["findings"])
        self.assertIn(SUPPOSED, terms(two))
        self.assertNotIn("(Member sk_win_1 win)", terms(two))                       # the supposed clause is asserted nowhere
        self.assertEqual([(t["id"], t["kind"], t["new_heads"]) for t in two["imagined"]], [("s2.as-if", "attachment", ["AsIf"])])
        self.assertEqual(two["heads"]["AsIf"]["arg_types"], ["Event", "Proposition"])
        self.assertIn("(: AsIf (-> Event Proposition Proposition))", two["declarations"])
        self.assertNotIn("imagined", one)

    def test_two_sentences_may_declare_one_name_and_the_earlier_record_does_not_change(self):
        two = B.block_records(block(("Ottoline left.", LEFT), ("Teodor whistled as if Lamine had won.", WHISTLED, [AS_IF])), CATALOG)
        three = B.block_records(block(("Ottoline left.", LEFT), ("Teodor whistled as if Lamine had won.", WHISTLED, [AS_IF]),
                                      ("Yusra laughed as if the roof leaked.", LAUGHED, [AS_IF_2])), CATALOG)
        self.assertEqual([r["status"] for r in three], ["ok", "ok", "ok"], three[2]["findings"])
        self.assertEqual(three[:2], two)                                            # prefix invariance
        self.assertEqual(three[2]["imagined"][0]["id"], "s3.as-if")
        self.assertTrue(any(t.startswith("(AsThough sk_laugh_1 (And (Member sk_leak_1 leak)") for t in terms(three[2])), terms(three[2]))
        self.assertFalse(any("AsIf" in t for t in terms(three[2])))

    def test_a_later_sentence_may_use_an_earlier_sentences_template_by_its_qualified_name(self):
        again = [dict(i) for i in LAUGHED]
        again[4]["t"] = "s2.as-if"                                                  # as the context shows it on sentence 2's instance
        recs = B.block_records(block(("Ottoline left.", LEFT), ("Teodor whistled as if Lamine had won.", WHISTLED, [AS_IF]),
                                     ("Yusra laughed as if the roof leaked.", again)), CATALOG)
        self.assertEqual(recs[2]["status"], "ok", recs[2]["findings"])
        self.assertTrue(any(t.startswith("(AsIf sk_laugh_1 (And (Member sk_leak_1 leak)") for t in terms(recs[2])), terms(recs[2]))
        self.assertNotIn("imagined", recs[2])

    def test_a_declaration_that_cannot_be_read_costs_its_sentence_only_what_names_it(self):
        bad = {**AS_IF, "kind": "adverbial"}
        recs = B.block_records(block(("Ottoline left.", LEFT), ("Teodor whistled as if Lamine had won.", WHISTLED, [bad]),
                                     ("Yusra laughed as if the roof leaked.", LAUGHED, [AS_IF_2])), CATALOG)
        self.assertEqual([r["status"] for r in recs], ["ok", "ok", "ok"])
        self.assertEqual({f["kind"] for f in recs[1]["findings"]}, {"template", "left-out"})   # tmpl.imagine's reasons, and what went
        self.assertTrue(any("kind" in f["detail"] for f in recs[1]["findings"]), recs[1]["findings"])
        self.assertEqual(recs[1]["imagined"], [])
        (left,) = recs[1]["left_out"]                        # the instance of no template, and the two clauses it named
        self.assertEqual((left["kind"], left["ids"]), ("claim", ["s2.a1", "s2.v1", "s2.v2"]))
        self.assertEqual([s.split(" ", 2)[2] for s in recs[1]["statements"]],
                         ['(Name sk_teodor_1 "Teodor") (STV 1.0 0.99))', '(Name sk_lamine_1 "Lamine") (STV 1.0 0.99))'])
        self.assertEqual(recs[2]["imagined"][0]["id"], "s3.as-if")

    def test_without_a_declaration_the_template_is_unknown_as_before(self):
        recs = B.block_records(block(("Ottoline left.", LEFT), ("Teodor whistled as if Lamine had won.", WHISTLED)), CATALOG)
        self.assertEqual(recs[1]["status"], "malformed")
        self.assertEqual([f["kind"] for f in recs[1]["findings"]], ["instance"])


class TheWalkCarriesThem(unittest.TestCase):
    ROWS = [{"id": "d1.1", "doc": "d1", "sent": 1, "text": "Ottoline left."},
            {"id": "d1.2", "doc": "d1", "sent": 2, "text": "Teodor whistled as if Lamine had won."},
            {"id": "d1.3", "doc": "d1", "sent": 3, "text": "Yusra laughed as if the roof leaked."}]

    def stored(self, mode):
        """Replies stored as the runner stores them: each under the context its earlier sentences make."""
        replies = {}
        responses = [{"instances": LEFT}, {"instances": WHISTLED, "templates": [AS_IF]}, {"instances": LAUGHED, "templates": [AS_IF_2]}]
        for row, resp in zip(self.ROWS, responses):
            prior, nxt = B.walk(self.ROWS, replies, mode)
            self.assertEqual(nxt, row)
            context = B.context_section(prior)
            item = {"id": row["id"], "text": row["text"]}
            if context:
                item["context_sha256"] = hashlib.sha256(context.encode("utf-8")).hexdigest()
            replies[row["id"]] = {"item": item, "response": resp, "mode": mode}
        return replies

    def test_an_improvise_reply_brings_its_templates_and_the_context_shows_the_qualified_name(self):
        prior, nxt = B.walk(self.ROWS, self.stored("improvise"), "improvise")
        self.assertIsNone(nxt)
        self.assertEqual([p.get("templates") for p in prior], [None, [AS_IF], [AS_IF_2]])
        self.assertEqual(prior[1]["instances"][4]["t"], "s2.as-if")
        self.assertIn('"t": "s2.as-if"', B.context_section(prior[:2]))
        recs = B.block_records(prior, CATALOG)
        self.assertEqual([r["status"] for r in recs], ["ok", "ok", "ok"], [r["findings"] for r in recs])
        self.assertEqual([[t["id"] for t in r.get("imagined") or []] for r in recs], [[], ["s2.as-if"], ["s3.as-if"]])

    def test_a_default_reply_declares_nothing(self):
        prior, _ = B.walk(self.ROWS, self.stored("default"), "default")
        self.assertEqual([p.get("templates") for p in prior], [None, None, None])
        self.assertEqual(prior[1]["instances"][4]["t"], "as-if")
        self.assertEqual([r["status"] for r in B.block_records(prior, CATALOG)], ["ok", "malformed", "malformed"])


if __name__ == "__main__":
    unittest.main()
