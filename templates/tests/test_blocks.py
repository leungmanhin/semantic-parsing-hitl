"""The sentence-by-sentence mode (tmpl.blocks): qualified ids, one symbol table per block, per-sentence records by
prefix difference, REVISIONS (a label names one statement; what a record supersedes; what stands is the text so far),
what was not read (unmapped spans, issues, the validator's lints per sentence), and PREFIX INVARIANCE end to end with
a stand-in parser — the records and the contexts of the earlier sentences do not change when a later sentence is
changed or appended.

    python -m unittest tests.test_blocks        (from templates/)
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import blocks as B, catalog as CAT, emit as E, lower as L, lower_pettachainer as LP  # noqa: E402

CATALOG = CAT.load()

SOLD = [{"t": "named-entity", "id": "n1", "name": "Lamine", "span": "Lamine"},
        {"t": "witness", "id": "x1", "class": "quilt", "span": "a quilt"},
        {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past",
         "span": "Lamine sold a quilt"}]
BLUE = [{"t": "mention", "id": "m1", "word": "it", "span": "It"},
        {"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@s1.x1", "certainty": "certain", "span": "It"},
        {"t": "copular", "id": "c1", "subject": "@m1", "predicate": "blue", "form": "adjective", "tense": "past",
         "span": "It was blue"}]
OTHER = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
         {"t": "witness", "id": "x1", "class": "quilt", "span": "a quilt"},
         {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past",
          "span": "Yusra sold a quilt"}]
LEFT = [{"t": "named-entity", "id": "n1", "name": "Teodor", "span": "Teodor"},
        {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "Teodor left"}]
NOT_TRUE = [{"t": "negation", "id": "s1", "over": ["@s1.e1"], "span": "That is not true"}]
# a command about an indefinite thing, and later sentences that refer to the thing
BRING = [{"t": "witness", "id": "x1", "class": "anvil", "span": "an anvil"},
         {"t": "motion", "id": "m1", "verb": "bring", "moved": "@x1", "tense": "present", "span": "Bring an anvil"},
         {"t": "imperative", "id": "s1", "over": ["@m1"], "span": "Bring an anvil"}]


def said_of_it(adjective, antecedent="@s1.x1"):
    return [{"t": "mention", "id": "m1", "word": "it", "span": "It"},
            {"t": "coref", "id": "k1", "mention": "@m1", "antecedent": antecedent, "certainty": "certain", "span": "It"},
            {"t": "copular", "id": "c1", "subject": "@m1", "predicate": adjective, "form": "adjective", "tense": "present",
             "span": f"It is {adjective}"}]


# a rule over a class, and a sentence that distributes over a group (the emitter then names the rule's variable anew)
DOZE = [{"t": "range", "id": "q1", "class": "otter", "span": "Otters"},
        {"t": "activity", "id": "v1", "verb": "doze", "actor": "@q1", "tense": "present", "span": "Otters doze"},
        {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": "Otters doze"}]
CLAP = [{"t": "group", "id": "g1", "class": "juggler", "quantity": "several", "span": "Several jugglers"},
        {"t": "activity", "id": "v1", "verb": "clap", "actor": "@g1", "tense": "past", "span": "Several jugglers clapped"},
        {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@v1"], "span": "Several jugglers clapped"}]


def read_jsonl(path):
    with open(path) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def block(*parts):
    """``(text, instances)`` per sentence, or ``(text, instances, {"unmapped": …, "issues": …})``."""
    return [{"k": k, "text": part[0], "instances": B.qualify(part[1], k), **(part[2] if len(part) > 2 else {})}
            for k, part in enumerate(parts, start=1)]


class UnderstoodStandard(unittest.TestCase):
    def test_a_later_sentence_s_comparison_is_linked_to_an_earlier_thing(self):
        """"The shed is old. The barn is older.": the second sentence's record holds the comparison against its own
        unknown standard and the link to the first sentence's shed; nothing is reported. A link to what a rule of the
        same sentence binds is reported there too (the check reads the whole prefix's statements)."""
        old = [{"t": "witness", "id": "x1", "class": "shed", "definite": True, "span": "The shed"},
               {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "old", "form": "adjective", "tense": "present", "span": "The shed is old"}]
        older = [{"t": "witness", "id": "x1", "class": "barn", "definite": True, "span": "The barn"},
                 {"t": "comparative", "id": "c1", "subject": "@x1", "scale": "old", "relation": "more", "tense": "present",
                  "standard_understood": "@s1.x1", "standard_certainty": "certain", "span": "The barn is older"}]
        recs = B.block_records(block(("The shed is old.", old), ("The barn is older.", older)), CATALOG)
        self.assertEqual([r["findings"] for r in recs], [[], []])
        self.assertEqual(recs[1]["statements"], ["(: s2_x1_member (Member sk_barn_1 barn) (STV 1.0 0.99))",
                                                 "(: s2_c1_more (More old sk_barn_1 sk_standard_1) (STV 1.0 0.99))",
                                                 "(: s2_c1_coref (Coref sk_standard_1 sk_shed_1) (STV 0.99 0.9))"])
        rule = [{"t": "range", "id": "q1", "class": "weaver", "quantifier": "every", "span": "Every weaver"},
                {"t": "witness", "id": "x1", "class": "spindle", "span": "a spindle"}, {"t": "witness", "id": "x2", "class": "loom", "span": "a loom"},
                {"t": "possession", "id": "e1", "verb": "own", "holder": "@q1", "possessed": "@x1", "tense": "present", "span": "owns a spindle"},
                {"t": "possession", "id": "e2", "verb": "own", "holder": "@q1", "possessed": "@x2", "tense": "present", "span": "owns a loom"},
                {"t": "comparative", "id": "c1", "subject": "@x2", "scale": "old", "relation": "more", "tense": "present",
                 "standard_understood": "@x1", "standard_certainty": "certain", "span": "the loom is older"},
                {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@e1", "@e2"], "over": ["@c1"], "span": "Every weaver"}]
        recs = B.block_records(block(("The shed is old.", old), ("For every weaver who owns a spindle and a loom the loom is older.", rule)), CATALOG)
        self.assertIn("standard-bound-by-rule", [f["kind"] for f in recs[1]["findings"]])


class QualifiedIds(unittest.TestCase):
    def test_local_ids_are_qualified_and_earlier_references_kept(self):
        q = B.qualify(BLUE + [{"t": "time", "id": "t1", "event": "@c1", "deictic": "yesterday", "anchor": "@now",
                               "span": "@c1 stays text"}], 2)
        self.assertEqual([i["id"] for i in q], ["s2.m1", "s2.k1", "s2.c1", "s2.t1"])
        self.assertEqual(q[1]["mention"], "@s2.m1")
        self.assertEqual(q[1]["antecedent"], "@s1.x1")                  # already qualified: an earlier sentence's
        self.assertEqual(q[3]["anchor"], "@now")                        # reserved
        self.assertEqual(q[3]["span"], "@c1 stays text")                # a span is words, never a reference

    def test_a_name_that_starts_with_an_at_sign_is_a_name(self):
        """A slot that holds words as written holds no reference: the company @Stake keeps its name, and its sentence
        is no breach of prefix causality."""
        said = [{"t": "named-entity", "id": "n1", "name": "@Stake", "span": "@Stake"},
                {"t": "motion", "id": "m1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "@Stake left"}]
        q = B.qualify(said, 2)
        self.assertEqual((q[0]["name"], q[1]["mover"]), ("@Stake", "@s2.n1"))
        self.assertEqual(B.prefix_problems(q, 2, set()), [])
        recs = B.block_records(block(("Teodor left.", LEFT), ("@Stake left.", said)), CATALOG)
        self.assertEqual([r["status"] for r in recs], ["ok", "ok"])
        self.assertIn('(: s2_n1_name (Name sk_stake_1 "@Stake") (STV 1.0 0.99))', recs[1]["statements"])

    def test_prefix_problems(self):
        later = B.qualify([{"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@s3.x1", "certainty": "certain"},
                           {"t": "mention", "id": "m1", "word": "it"}], 2)
        self.assertTrue(any("later sentence" in p for p in B.prefix_problems(later, 2, {"s1.x1"})))
        unknown = B.qualify([{"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@s1.x9", "certainty": "certain"},
                             {"t": "mention", "id": "m1", "word": "it"}], 2)
        self.assertTrue(any("does not hold" in p for p in B.prefix_problems(unknown, 2, {"s1.x1"})))
        foreign = [{"t": "witness", "id": "s1.x5", "class": "quilt"}]
        self.assertTrue(any("only its own instances" in p for p in B.prefix_problems(foreign, 2, {"s1.x1"})))
        self.assertEqual(B.prefix_problems(B.qualify(BLUE, 2), 2, {"s1.n1", "s1.x1", "s1.e1"}), [])


class BlockRecords(unittest.TestCase):
    def test_one_symbol_table_per_block_and_a_link_back(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("It was blue.", BLUE),
                                     ("Yusra sold a quilt.", OTHER)), CATALOG)
        self.assertEqual([r["available_from"] for r in recs], [1, 2, 3])
        self.assertTrue(all(r["status"] == "ok" and not r["findings"] for r in recs))
        self.assertIn("(: s1_x1_member (Member sk_quilt_1 quilt) (STV 1.0 0.99))", recs[0]["statements"])
        self.assertIn("(: s2_k1_coref (Coref sk_it_1 sk_quilt_1) (STV 0.99 0.9))", recs[1]["statements"])   # the link back
        self.assertFalse(any("sk_lamine_1" in st and "Name" in st for st in recs[1]["statements"]))       # never repeated
        self.assertIn("(: s3_x1_member (Member sk_quilt_2 quilt) (STV 1.0 0.99))", recs[2]["statements"])  # a second quilt
        self.assertEqual(len(recs[2]["records"]), len(recs[2]["statements"]))
        self.assertIn("(: sk_quilt_2 Entity)", recs[2]["declarations"])
        self.assertNotIn("(: sk_quilt_1 Entity)", recs[2]["declarations"])                                # declared once, at s1

    def test_a_sentences_record_lowers_on_its_own_for_another_consumer(self):
        """A record carries what the lowering takes — the emitter's records, the types of the symbols its sentence adds
        and its skolem functions — so it can be written for another consumer sentence by sentence; for upstream master
        the sentence's class symbols come back as the predicates to declare before its statements are loaded."""
        one, two = B.block_records(block(("Lamine sold a quilt.", SOLD), ("It was blue.", BLUE)), CATALOG)
        self.assertEqual(one["types"]["quilt"], ["Class"])
        self.assertIn("sk_quilt_1", one["types"])
        self.assertNotIn("quilt", two["types"])                                 # typed by the first sentence, once
        self.assertEqual(two["types"]["blue"], ["Class"])
        self.assertEqual(one["functions"], [])
        self.assertEqual(sorted(sym for sym, kinds in two["types"].items() for k in kinds),
                         sorted(d[3:-1].split(" ")[0] for d in two["declarations"]))     # the same symbols as the declarations
        for rec in (one, two):
            low = LP.lower({"records": rec["records"], "types": rec["types"], "functions": rec["functions"]}, "pettachainer-master")
            self.assertEqual(len(low["statements"]), len(rec["statements"]))
            ours = L.notation({"records": rec["records"], "types": rec["types"], "functions": rec["functions"]})
            self.assertEqual(ours["statements"], rec["statements"])            # the notation: the record's own text
            self.assertEqual(ours["declarations"], rec["declarations"])
        self.assertEqual(LP.lower({"records": one["records"], "types": one["types"], "functions": one["functions"]},
                                 "pettachainer-master")["predicates"], ["quilt", "sell"])
        self.assertEqual(LP.lower({"records": two["records"], "types": two["types"], "functions": two["functions"]},
                                 "pettachainer-master")["predicates"], ["blue"])

    def test_a_sentence_that_scopes_over_an_earlier_claim_needs_a_revision(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("That is not true.", NOT_TRUE)), CATALOG)
        self.assertIn("(: s1_e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", recs[0]["statements"])   # kept as said
        self.assertTrue(any(st.startswith("(: s2_s1_not (Not (And (Member sk_sell_1 sell)") for st in recs[1]["statements"]))
        self.assertEqual([f["kind"] for f in recs[1]["findings"]], ["revision-needed"])
        # the claim's statements stand no longer, nor does the quilt it introduced: each is named, and none has a
        # statement in its place (they are inside the negation now); the name, which a negation leaves alone, is not
        self.assertEqual(sorted(g["label"] for g in recs[1]["supersedes"]),
                         ["s1_e1_agent", "s1_e1_member", "s1_e1_past", "s1_e1_theme", "s1_x1_member"])
        self.assertTrue(all(g == {"label": g["label"], "k": 1, "by": None} for g in recs[1]["supersedes"]))
        self.assertEqual([L.statement(r) for r in B.standing(recs)],
                         ['(: s1_n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))', recs[1]["statements"][0]])
        self.assertEqual([r["name"] for r in recs[1]["records"]], ["s2_s1_not"])

    def test_a_sentence_breaking_prefix_causality_is_malformed_and_left_out(self):
        bad = [{"t": "mention", "id": "m1", "word": "it"},
               {"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@s3.x1", "certainty": "certain"}]
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("It was blue.", bad), ("Teodor left.", LEFT)), CATALOG)
        self.assertEqual([r["status"] for r in recs], ["ok", "malformed", "ok"])
        self.assertFalse(any("sk_it_1" in st for st in recs[2]["statements"]))

    def test_the_context_grows_as_a_prefix(self):
        b = block(("Lamine sold a quilt.", SOLD), ("It was blue.", BLUE))
        c1, c2 = B.context_section(b[:1]), B.context_section(b[:2])
        self.assertEqual(B.context_section([]), "")
        self.assertTrue(c2.startswith(c1))
        self.assertIn('[s1] Lamine sold a quilt.', c1)
        self.assertIn('"id": "s1.x1"', c1)
        self.assertNotIn('"span"', c1)


def contents(records):
    return sorted(B._content(r) for r in records)


class Revisions(unittest.TestCase):
    """A label names ONE statement of its block; a record tells which earlier statements no longer stand as written;
    what stands after sentence k is what the emitter states for sentences 1..k as one text."""

    def test_a_statement_that_takes_an_earlier_ones_place_has_its_own_label(self):
        """The anvil of the command is stated inside the command while nothing else mentions it; once a later sentence
        refers to it, that it is an anvil is stated outside, and the command is restated without it."""
        recs = B.block_records(block(("Bring an anvil.", BRING), ("It is rusty.", said_of_it("rusty")),
                                     ("It is heavy.", said_of_it("heavy"))), CATALOG)
        self.assertEqual(recs[0]["statements"], [
            "(: s1_s1_directive (Directive (And (Member sk_bring_1 bring) (Theme sk_bring_1 sk_anvil_1) "
            "(Member sk_anvil_1 anvil))) (STV 1.0 0.99))"])
        self.assertEqual(recs[1]["statements"], [
            "(: s1_x1_member (Member sk_anvil_1 anvil) (STV 1.0 0.99))",
            "(: s1_s1_directive__r2 (Directive (And (Member sk_bring_1 bring) (Theme sk_bring_1 sk_anvil_1))) (STV 1.0 0.99))",
            "(: s2_k1_coref (Coref sk_it_1 sk_anvil_1) (STV 0.99 0.9))",
            "(: s2_c1_member (Member sk_it_1 rusty) (STV 1.0 0.99))"])
        self.assertEqual(recs[1]["supersedes"], [{"label": "s1_s1_directive", "k": 1, "by": "s1_s1_directive__r2"}])
        self.assertEqual([f["kind"] for f in recs[1]["findings"]], ["revision-needed"])
        self.assertEqual(recs[2]["statements"], ["(: s3_k1_coref (Coref sk_it_2 sk_anvil_1) (STV 0.99 0.9))",
                                                 "(: s3_c1_member (Member sk_it_2 heavy) (STV 1.0 0.99))"])
        self.assertEqual((recs[2]["supersedes"], recs[2]["findings"]), ([], []))    # a second reference changes nothing more
        for target in LP.TARGETS:                                                   # every consumer gets the same labels
            low = LP.lower({"records": recs[1]["records"], "types": recs[1]["types"], "functions": recs[1]["functions"]}, target)
            self.assertEqual([st.split()[1] for st in low["statements"]],
                             ["s1_x1_member", "s1_s1_directive__r2", "s2_k1_coref", "s2_c1_member"])

    def test_no_label_names_two_statements_and_what_stands_is_the_text_so_far(self):
        blocks = [block(("Bring an anvil.", BRING), ("It is rusty.", said_of_it("rusty")), ("It is heavy.", said_of_it("heavy"))),
                  block(("Lamine sold a quilt.", SOLD), ("It was blue.", BLUE), ("That is not true.", NOT_TRUE)),
                  block(("Bring an anvil.", BRING), ("Otters doze.", DOZE), ("It is rusty.", said_of_it("rusty")),
                        ("Several jugglers clapped.", CLAP), ("Teodor left.", LEFT)),
                  block(("Otters doze.", DOZE), ("Several jugglers clapped.", CLAP), ("Yusra sold a quilt.", OTHER))]
        for sentences in blocks:
            recs = B.block_records(sentences, CATALOG)
            self.assertTrue(all(r["status"] == "ok" for r in recs))
            named = {}
            for rec in recs:
                for st in rec["statements"]:
                    self.assertEqual(named.setdefault(st.split()[1], st), st)      # one label, one statement
            for k in range(1, len(sentences) + 1):
                as_one_text = E.emit({"id": "t", "instances": [i for s in sentences[:k] for i in s["instances"]]}, CATALOG)
                self.assertEqual(contents(B.standing(recs, k)), contents(as_one_text["records"]))

    def test_a_rule_whose_variables_a_later_sentence_renames_is_the_same_statement(self):
        """The emitter names a text's variables as a whole: with a distribution in the text the rule over the otters
        is written with $y. It states what it stated with $x, so the later sentence's record holds nothing of it."""
        sentences = block(("Otters doze.", DOZE), ("Several jugglers clapped.", CLAP))
        one, two = B.block_records(sentences, CATALOG)
        rule = "(: s1_r1_implication (Implication (Member $x otter) (And (Member (sk_doze $x) doze) (Agent (sk_doze $x) $x))) (STV 0.9 0.7))"
        self.assertEqual(one["statements"], [rule])
        as_one_text = E.emit({"id": "t", "instances": [i for s in sentences for i in s["instances"]]}, CATALOG)["statements"]
        self.assertIn(rule.replace("$x", "$y"), as_one_text)                        # the renaming this test is about
        self.assertFalse(any(st.split()[1].startswith("s1_") for st in two["statements"]))
        self.assertEqual((two["supersedes"], two["findings"]), ([], []))
        self.assertEqual(B._content({"term": ["Implication", ["Member", "$x", "otter"], ["Member", "$x", "tame"]], "truth": [1.0, 0.9]}),
                         B._content({"term": ["Implication", ["Member", "$y", "otter"], ["Member", "$y", "tame"]], "truth": [1.0, 0.9]}))
        self.assertNotEqual(B._content({"term": ["Member", "$x", "tame"], "truth": [1.0, 0.9]}),     # bound by no rule:
                            B._content({"term": ["Member", "$y", "tame"], "truth": [1.0, 0.9]}))     # the name is all it has


def link(kind, target, certainty="certain", span="That is false", **more):
    return {"t": "revision", "id": "v1", "kind": kind, "target": target, "certainty": certainty, "span": span, **more}


class ARevisionTheTextMakes(unittest.TestCase):
    """A sentence that denies, replaces or takes back an earlier claim (``catalog/revision.yaml``): the earlier
    record keeps what it said, and the sentence's record tells — ``supersedes`` with the link that caused it, and
    ``revisions``."""
    LENT = [{"t": "mention", "id": "m1", "word": "he", "span": "he"},
            {"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@s1.n1", "certainty": "certain", "span": "he"},
            {"t": "mention", "id": "m2", "word": "it", "span": "it"},
            {"t": "coref", "id": "k2", "mention": "@m2", "antecedent": "@s1.x1", "certainty": "certain", "span": "it"},
            {"t": "transfer", "id": "e1", "verb": "lend", "giver": "@m1", "object": "@m2", "tense": "past", "span": "he lent it"}]

    def test_a_denial_takes_the_claim_back_and_the_record_says_which_link_did(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("That is false.", [link("denies", ["@s1.e1"])])), CATALOG)
        self.assertIn("(: s1_e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", recs[0]["statements"])    # kept as said
        self.assertEqual((recs[0]["supersedes"], recs[0]["revisions"]), ([], []))
        self.assertEqual(recs[1]["statements"], [
            "(: s2_v1_not (Not (And (Member sk_sell_1 sell) (Agent sk_sell_1 sk_lamine_1) (Theme sk_sell_1 sk_quilt_1) "
            "(Past sk_sell_1) (Member sk_quilt_1 quilt))) (STV 1.0 0.99))"])
        gone = ["s1_x1_member", "s1_e1_member", "s1_e1_agent", "s1_e1_theme", "s1_e1_past"]
        self.assertEqual(recs[1]["supersedes"], [{"label": g, "k": 1, "by": None, "revision": "s2.v1"} for g in gone])
        self.assertEqual(recs[1]["revisions"], [{"id": "s2.v1", "kind": "denies", "certainty": "certain", "target": ["s1.e1"],
                                                 "by": [], "applied": True, "stated": ["s2_v1_not"], "withdrawn": gone}])
        self.assertEqual([f["kind"] for f in recs[1]["findings"]], ["revision-needed"])
        self.assertEqual([L.statement(r) for r in B.standing(recs)],
                         ['(: s1_n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))', recs[1]["statements"][0]])
        self.assertEqual([L.statement(r) for r in B.standing(recs, 1)], recs[0]["statements"])     # the history is whole

    def test_a_replacement_names_what_stands_in_the_claims_place(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD),
                                     ("No, he lent it.", self.LENT + [link("replaces", ["@s1.e1"], span="No", by=["@e1"])])), CATALOG)
        two = recs[1]
        self.assertEqual([g["label"] for g in two["supersedes"]], ["s1_e1_member", "s1_e1_agent", "s1_e1_theme", "s1_e1_past"])
        self.assertEqual(two["revisions"][0]["stated"], ["s2_e1_member", "s2_e1_agent", "s2_e1_theme", "s2_e1_past"])
        self.assertEqual(two["revisions"][0]["by"], ["s2.e1"])
        standing = [L.statement(r) for r in B.standing(recs)]
        self.assertIn("(: s1_x1_member (Member sk_quilt_1 quilt) (STV 1.0 0.99))", standing)       # the quilt is still spoken of
        self.assertFalse(any("sk_sell_1" in st for st in standing))

    def test_a_withdrawal_states_nothing_and_a_later_sentence_tells_nothing_of_it_again(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("Forget that.", [link("withdraws", ["@s1.e1"], span="Forget that")]),
                                     ("Teodor left.", LEFT)), CATALOG)
        self.assertEqual((recs[1]["statements"], recs[1]["revisions"][0]["stated"]), ([], []))
        self.assertEqual(len(recs[1]["supersedes"]), 5)
        self.assertEqual((recs[2]["supersedes"], recs[2]["revisions"], recs[2]["findings"]), ([], [], []))
        self.assertEqual([L.statement(r) for r in B.standing(recs)],
                         ['(: s1_n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))'] + recs[2]["statements"])

    def test_a_link_at_less_than_certain_is_recorded_and_takes_nothing_back(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD),
                                     ("No, he lent it.", self.LENT + [link("replaces", ["@s1.e1"], "likely", span="No", by=["@e1"])])), CATALOG)
        two = recs[1]
        self.assertEqual(two["supersedes"], [])
        self.assertEqual(two["revisions"], [{
            "id": "s2.v1", "kind": "replaces", "certainty": "likely", "target": ["s1.e1"], "by": ["s2.e1"], "applied": False,
            "stated": ["s2_e1_member", "s2_e1_agent", "s2_e1_theme", "s2_e1_past"],
            "reason": "certainty likely: a claim is taken back only when the parser is certain", "withdrawn": []}])
        self.assertEqual([f["kind"] for f in two["findings"]], ["revision-open"])
        standing = [L.statement(r) for r in B.standing(recs)]                     # both claims stand
        self.assertIn("(: s1_e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", standing)
        self.assertIn("(: s2_e1_member (Member sk_lend_1 lend) (STV 1.0 0.99))", standing)

    def test_a_claim_the_text_only_reported_is_not_taken_back(self):
        report = [{"t": "named-entity", "id": "n1", "name": "Wren", "span": "Wren"},
                  {"t": "witness", "id": "x1", "class": "well", "definite": True, "span": "the well"},
                  {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "dry", "form": "adjective", "tense": "past",
                   "span": "the well was dry"},
                  {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n1", "content": ["@c1"], "factive": False,
                   "tense": "past", "span": "Wren said that the well was dry"}]
        recs = B.block_records(block(("Wren said that the well was dry.", report), ("That is false.", [link("denies", ["@s1.c1"])])), CATALOG)
        two = recs[1]
        self.assertEqual((two["status"], two["statements"], two["supersedes"]), ("ok", [], []))
        self.assertEqual((two["revisions"][0]["applied"], two["revisions"][0]["reason"]), (False, "@s1.c1: attitude s1.a1 holds it"))
        self.assertEqual([f["kind"] for f in two["findings"]], ["revision-not-applied"])
        self.assertEqual([L.statement(r) for r in B.standing(recs)], recs[0]["statements"])

    def test_a_claim_already_denied_leaves_nothing_to_take_and_the_new_clause_stands_beside_the_denial(self):
        sold = [dict(i, span=i["span"].replace("a quilt", "the quilt"), **({"definite": True} if i["t"] == "witness" else {}))
                for i in SOLD]                                 # a definite thing: mentioning it again changes no statement
        again = link("replaces", ["@s1.e1"], span="In fact", by=["@e1"])
        recs = B.block_records(block(("Lamine sold the quilt.", sold), ("That is false.", [link("denies", ["@s1.e1"])]),
                                     ("In fact he lent it.", self.LENT + [again])), CATALOG)
        three = recs[2]
        self.assertEqual((three["status"], three["supersedes"]), ("ok", []))
        self.assertEqual(three["revisions"], [{
            "id": "s3.v1", "kind": "replaces", "certainty": "certain", "target": ["s1.e1"], "by": ["s3.e1"], "applied": False,
            "stated": ["s3_e1_member", "s3_e1_agent", "s3_e1_theme", "s3_e1_past"],
            "reason": "@s1.e1: revision s2.v1 has taken it back already and put nothing in its place", "already": ["s2.v1"],
            "withdrawn": []}])
        self.assertEqual([f["kind"] for f in three["findings"]], ["revision-already-taken"])      # advisory: nothing is wrong
        standing = [L.statement(r) for r in B.standing(recs)]
        self.assertIn(recs[1]["statements"][0], standing)                                          # the denial …
        self.assertIn("(: s3_e1_member (Member sk_lend_1 lend) (STV 1.0 0.99))", standing)        # … and what holds instead
        # after a CORRECTION the earlier version goes on standing beside the later one: that still counts
        pawned = [dict(i, verb="pawn", span="he pawned it") if i["t"] == "transfer" else i for i in self.LENT]
        recs = B.block_records(block(("Lamine sold the quilt.", sold),
                                     ("No, he lent it.", self.LENT + [link("replaces", ["@s1.e1"], span="No", by=["@e1"])]),
                                     ("In fact he pawned it.", pawned + [again])), CATALOG)
        self.assertEqual([f["kind"] for f in recs[2]["findings"]], ["revision-not-applied"])
        self.assertNotIn("already", recs[2]["revisions"][0])

    def test_the_improvise_mode_keeps_the_link_when_its_clause_cannot_be_written(self):
        clause = [dict(i, manner_of="x") if i["t"] == "transfer" else i for i in self.LENT]      # a slot nobody knows
        sentences = block(("Lamine sold a quilt.", SOLD), ("No, he lent it.", clause + [link("replaces", ["@s1.e1"], span="No", by=["@e1"])]))
        refused = B.block_records(sentences, CATALOG)[1]
        self.assertEqual((refused["status"], refused["revisions"]), ("malformed", []))             # the default mode: whole
        sentences[1]["mode"] = "improvise"
        two = B.block_records(sentences, CATALOG)[1]
        self.assertEqual(two["status"], "ok")
        self.assertEqual([x["ids"] for x in two["left_out"]], [["s2.e1"]])                        # the clause alone went
        self.assertEqual((two["revisions"][0]["applied"], two["revisions"][0]["by"], two["revisions"][0]["stated"]), (True, [], []))
        self.assertEqual(len(two["supersedes"]), 4)                                                # the claim is still taken back
        self.assertFalse(any("sk_lend" in st for st in two["statements"]))

    def test_the_improvise_mode_leaves_an_unusable_link_out_and_the_earlier_claim_stays(self):
        bad = dict(link("replaces", ["@s1.e1"], span="No", by=["@e1"]), kind="corrects")
        sentences = block(("Lamine sold a quilt.", SOLD), ("No, he lent it.", self.LENT + [bad]))
        sentences[1]["mode"] = "improvise"
        recs = B.block_records(sentences, CATALOG)
        two = recs[1]
        self.assertEqual((two["status"], two["supersedes"], two["revisions"]), ("ok", [], []))
        self.assertEqual([x["ids"] for x in two["left_out"]], [["s2.v1"]])
        self.assertIn("(: s2_e1_member (Member sk_lend_1 lend) (STV 1.0 0.99))", two["statements"])
        self.assertIn("(: s1_e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", [L.statement(r) for r in B.standing(recs)])

    def test_a_denial_taken_back_states_the_claim_again_in_the_later_record(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("That is false.", [link("denies", ["@s1.e1"])]),
                                     ("Forget that.", [link("withdraws", ["@s2.v1"], span="Forget that")])), CATALOG)
        three = recs[2]
        self.assertEqual(three["statements"], recs[0]["statements"][1:])                        # under the labels they had
        self.assertEqual(three["supersedes"], [{"label": "s2_v1_not", "k": 2, "by": None, "revision": "s3.v1"}])
        self.assertEqual(three["revisions"], [{
            "id": "s3.v1", "kind": "withdraws", "certainty": "certain", "target": ["s2.v1"], "by": [], "applied": True, "stated": [],
            "undoes": ["s2.v1"], "withdrawn": ["s2_v1_not"],
            "restored": ["s1_x1_member", "s1_e1_member", "s1_e1_agent", "s1_e1_theme", "s1_e1_past"]}])
        self.assertEqual(sorted(L.statement(r) for r in B.standing(recs)), sorted(recs[0]["statements"]))   # the text so far
        self.assertEqual([L.statement(r) for r in B.standing(recs, 2)],
                         ['(: s1_n1_name (Name sk_lamine_1 "Lamine") (STV 1.0 0.99))', recs[1]["statements"][0]])   # the history

    def test_a_withdrawal_and_a_correction_taken_back(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("Forget that.", [link("withdraws", ["@s1.e1"], span="Forget that")]),
                                     ("No, forget THAT.", [link("withdraws", ["@s2.v1"], span="forget THAT")])), CATALOG)
        self.assertEqual((recs[2]["supersedes"], recs[2]["revisions"][0]["withdrawn"]), ([], []))
        self.assertEqual(len(recs[2]["revisions"][0]["restored"]), 5)
        self.assertEqual(sorted(L.statement(r) for r in B.standing(recs)), sorted(recs[0]["statements"]))
        for target in (["@s2.v1"], ["@s2.e1"]):                        # the correction's link, or what the correction stated
            recs = B.block_records(block(("Lamine sold a quilt.", SOLD),
                                         ("No, he lent it.", self.LENT + [link("replaces", ["@s1.e1"], span="No", by=["@e1"])]),
                                         ("Forget that.", [link("withdraws", target, span="Forget that")])), CATALOG)
            three = recs[2]
            self.assertEqual([g["label"] for g in three["supersedes"]], ["s2_e1_member", "s2_e1_agent", "s2_e1_theme", "s2_e1_past"], target)
            self.assertEqual({g["revision"] for g in three["supersedes"]}, {"s3.v1"})
            self.assertEqual((three["revisions"][0]["undoes"], three["revisions"][0]["restored"]),
                             (["s2.v1"], ["s1_e1_member", "s1_e1_agent", "s1_e1_theme", "s1_e1_past"]), target)
            standing = [L.statement(r) for r in B.standing(recs)]
            self.assertIn("(: s1_e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", standing)
            self.assertFalse(any("sk_lend" in st for st in standing))

    def test_a_taking_back_taken_back_in_its_turn_names_the_earlier_link_that_holds_the_claim_again(self):
        recs = B.block_records(block(("Lamine sold a quilt.", SOLD), ("That is false.", [link("denies", ["@s1.e1"])]),
                                     ("Forget that.", [link("withdraws", ["@s2.v1"], span="Forget that")]),
                                     ("No, forget THAT.", [link("withdraws", ["@s3.v1"], span="forget THAT")]),
                                     ("Forget it all.", [link("withdraws", ["@s2.v1"], span="Forget it all")])), CATALOG)
        four, five = recs[3], recs[4]
        self.assertEqual(four["statements"], recs[1]["statements"])                             # the denial, stated again
        self.assertEqual({(g["label"], g["revision"]) for g in four["supersedes"]},
                         {(label, "s2.v1") for label in ("s1_x1_member", "s1_e1_member", "s1_e1_agent", "s1_e1_theme", "s1_e1_past")})
        self.assertEqual((four["revisions"][0]["undoes"], four["revisions"][0]["restored"]), (["s3.v1"], ["s2_v1_not"]))
        self.assertEqual([L.statement(r) for r in B.standing(recs, 4)], [L.statement(r) for r in B.standing(recs, 2)])
        # … and the denial taken back once more: the claim is back, and the record names its statements again
        self.assertEqual(five["revisions"][0]["restored"], ["s1_x1_member", "s1_e1_member", "s1_e1_agent", "s1_e1_theme", "s1_e1_past"])
        self.assertEqual(sorted(L.statement(r) for r in B.standing(recs)), sorted(recs[0]["statements"]))

    def test_the_improvise_mode_leaves_out_a_link_that_had_undone_a_taking_and_the_taking_stands(self):
        bad = dict(link("withdraws", ["@s2.v1", "@s9.zz"], span="Forget that"))   # one of its targets is no instance at all
        sentences = block(("Lamine sold a quilt.", SOLD), ("That is false.", [link("denies", ["@s1.e1"])]), ("Forget that.", [bad]))
        self.assertEqual(B.block_records(sentences, CATALOG)[2]["status"], "malformed")           # the default mode: whole
        sentences[2]["mode"] = "improvise"
        recs = B.block_records(sentences, CATALOG)
        three = recs[2]
        self.assertEqual((three["status"], three["statements"], three["supersedes"], three["revisions"]), ("ok", [], [], []))
        self.assertEqual([x["ids"] for x in three["left_out"]], [["s3.v1"]])
        self.assertEqual([L.statement(r) for r in B.standing(recs)], [L.statement(r) for r in B.standing(recs, 2)])   # still denied

    def test_the_cases_of_the_template_read_after_their_contexts(self):
        from tmpl import suite as S
        cases = [c for c in S.cases_of(CATALOG, "revision", ("held_out",)) if c.get("instances") and c.get("context")]
        self.assertGreaterEqual(len(cases), 9)
        for c in cases:
            statements, links = S.case_said(c, c["instances"], CATALOG)
            self.assertTrue(links, c["text"])
            for v in links:
                self.assertEqual(v["applied"], v["certainty"] == "certain", c["text"])
                self.assertEqual(bool(v["withdrawn"]), v["applied"], c["text"])


class WhatWasNotRead(unittest.TestCase):
    """A record carries its sentence's unmapped spans and issues as reported and, unless turned off, what the
    validator's lints say of the sentence alone."""

    def test_unmapped_spans_issues_and_the_lints_of_each_sentence(self):
        frankly = [dict(i, span=["it is", "rusty"] if i["t"] == "copular" else "it") for i in said_of_it("rusty")]
        reported = {"unmapped": [{"span": "Frankly", "code": "G02"}, {"span": "quite", "code": "G02"}],
                    "issues": [{"code": "P00", "note": "no slot for a degree word on an adjective"}]}
        one, two = B.block_records(block(("Bring an anvil.", BRING), ("Frankly, it is quite rusty.", frankly, reported)), CATALOG)
        self.assertEqual((one["unmapped"], one["issues"], one["findings"]), ([], [], []))
        self.assertEqual(two["unmapped"], reported["unmapped"])
        self.assertEqual(two["issues"], reported["issues"])
        self.assertEqual([f["kind"] for f in two["findings"]], ["revision-needed"])     # every word parsed or reported
        dropped = dict(reported, unmapped=reported["unmapped"][:1])                     # "quite" neither parsed nor reported
        two = B.block_records(block(("Bring an anvil.", BRING), ("Frankly, it is quite rusty.", frankly, dropped)), CATALOG)[1]
        lint = [f for f in two["findings"] if f["kind"] == "content-unaccounted"]
        self.assertEqual(len(lint), 1)
        self.assertIn("'quite'", lint[0]["detail"])
        two = B.block_records(block(("Bring an anvil.", BRING), ("Frankly, it is quite rusty.", frankly, dropped)), CATALOG,
                              lint=False)[1]
        self.assertEqual([f["kind"] for f in two["findings"]], ["revision-needed"])     # no lint asked for
        self.assertEqual(two["unmapped"], dropped["unmapped"])                          # what was reported is always there

    def test_the_lints_are_each_sentences_own(self):
        """A witness that nothing in its own sentence mentions is that sentence's finding, once; a reference to an
        earlier sentence's instance is no fault; a span is checked against its own sentence's text."""
        stray = BRING + [{"t": "witness", "id": "x2", "class": "sieve", "span": "a sieve"}]
        wrong_span = [dict(i, span="It was dusty") if i["t"] == "copular" else i for i in said_of_it("rusty")]
        recs = B.block_records(block(("Bring an anvil and a sieve.", stray), ("It is rusty.", said_of_it("rusty")),
                                     ("It is rusty.", wrong_span)), CATALOG)
        self.assertEqual([(f["kind"], f["instance"]) for f in recs[0]["findings"]], [("dangling-referent", "s1.x2")])
        self.assertEqual([f["kind"] for f in recs[1]["findings"]], ["revision-needed"])
        self.assertEqual([(f["kind"], f["instance"]) for f in recs[2]["findings"]], [("span-not-verbatim", "s3.c1")])

    def test_walk_keeps_what_the_parser_reported(self):
        row = {"id": "doc-a-000", "dataset": "toy", "doc": "a", "sent": 0, "text": "Bring an anvil."}
        reply = {"item": {"id": row["id"], "text": row["text"]},
                 "response": {"instances": BRING, "unmapped": [{"span": "Bring", "code": "G00"}],
                              "issues": [{"code": "P01", "note": "n"}]}}
        prior, nxt = B.walk([row], {row["id"]: reply})
        self.assertIsNone(nxt)
        self.assertEqual((prior[0]["unmapped"], prior[0]["issues"]),
                         ([{"span": "Bring", "code": "G00"}], [{"code": "P01", "note": "n"}]))
        rec = B.block_records(prior, CATALOG)[0]
        self.assertEqual((rec["unmapped"], rec["issues"]), (prior[0]["unmapped"], prior[0]["issues"]))


class SuiteCasesWithContext(unittest.TestCase):
    """A catalog case may carry a context (the earlier sentences with their instances): its key covers the context,
    its request carries the context without spans, and a reply is scored as the sentence's share of the block."""

    def case(self, text):
        from tmpl import suite as S
        return next(c for c in S.cases_of(CATALOG, "coref", ("held_out",)) if c.get("context") and c["text"] == text)

    def test_key_request_and_expected_statements(self):
        from tmpl import suite as S
        c = self.case("He smiled.")
        self.assertNotEqual(c["key"], S.key_of("He smiled."))                     # the context is part of the case
        ctx = S.case_context(c)
        self.assertTrue(ctx.startswith("CONTEXT"))
        self.assertIn("[s1] Lamine sold a quilt.", ctx)
        self.assertNotIn('"span"', ctx)                                            # full records without spans
        st = S.case_statements(c, c["instances"], CATALOG)
        self.assertIn("(: s2_c1_coref (Coref sk_he_1 sk_lamine_1) (STV 0.99 0.9))", st)
        self.assertFalse(any("Lamine" in x for x in st))                          # the context is not restated

    def test_a_reply_in_context_is_scored_as_the_sentences_share(self):
        from tmpl import suite as S, typecheck as T
        c = self.case("The ferret escaped.")
        spans = {"x1": "The ferret", "c1": "The ferret", "m1": "The ferret escaped"}
        good = [dict(i, span=spans[i["id"]]) for i in c["instances"]]
        heads = T.load_substrate()["heads"]
        row = S.score_record(c, {"run": 1, "response": {"instances": good, "unmapped": []}}, CATALOG, heads, None)
        self.assertTrue(row["pass"], row["reasons"])
        self.assertEqual(row["fired"], {"witness": 1, "coref": 1, "motion": 1})   # the sentence's own templates
        later = [dict(i, antecedent="@s4.x1") if i["t"] == "coref" else i for i in good]
        row = S.score_record(c, {"run": 1, "response": {"instances": later, "unmapped": []}}, CATALOG, heads, None)
        self.assertEqual(row["status"], "malformed")                               # prefix causality broken
        stated = [i for i in good if i["t"] != "coref"] + [
            {"t": "witness", "id": "x9", "class": "ferret", "span": "The ferret"}]   # a second ferret, no link back
        row = S.score_record(c, {"run": 1, "response": {"instances": stated, "unmapped": []}}, CATALOG, heads, None)
        self.assertFalse(row["pass"])


FAKE = r'''
import json, os, threading
class ProviderError(Exception):
    pass
class FatalProviderError(ProviderError):
    pass
class _P:
    default_model = "fake-1"
PROVIDERS = {"google": _P}
with open(os.environ["BLOCKS_FAKE_REPLIES"]) as _fh:
    REPLIES = json.load(_fh)
LOG = os.environ["BLOCKS_FAKE_LOG"]
lock = threading.Lock()
def parse_sentence(text, args, item_id="item", context=None):
    import hashlib
    with lock:
        with open(LOG, "a") as fh:
            fh.write(json.dumps({"id": item_id, "text": text, "context": context}) + "\n")
    if text not in REPLIES:
        raise ProviderError("no canned reply")
    item = {"id": item_id, "text": text}
    if context:
        item["context_sha256"] = hashlib.sha256(context.encode("utf-8")).hexdigest()
    return {"provider": "google", "model": "fake-1", "item": item,
            "response": {"id": item_id, "instances": REPLIES[text], "unmapped": []}, "usage": {"input": 10, "cached": 8}}
'''


class PrefixInvariance(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.script = os.path.join(self.dir, "fake_parse.py")
        with open(self.script, "w") as fh:
            fh.write(FAKE)
        replies = {"Lamine sold a quilt.": SOLD, "It was blue.": BLUE, "Yusra sold a quilt.": OTHER, "Teodor left.": LEFT}
        with open(os.path.join(self.dir, "replies.json"), "w") as fh:
            json.dump(replies, fh)
        os.environ["BLOCKS_FAKE_REPLIES"] = os.path.join(self.dir, "replies.json")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        os.environ.pop("BLOCKS_FAKE_REPLIES", None)
        os.environ.pop("BLOCKS_FAKE_LOG", None)

    def run_block(self, name, texts):
        sample = os.path.join(self.dir, f"{name}.jsonl")
        with open(sample, "w") as fh:
            for i, t in enumerate(texts):
                fh.write(json.dumps({"id": f"doc-a-{i:03d}", "dataset": "toy", "doc": "a", "sent": i, "text": t}) + "\n")
        out = os.path.join(self.dir, f"{name}.parsed.jsonl")
        os.environ["BLOCKS_FAKE_LOG"] = os.path.join(self.dir, f"{name}.log")
        argv = ["parse", "--sample", sample, "--out", out, "--parse-script", self.script, "--provider", "google", "--no-prime"]
        self.assertEqual(B.main(argv), 0)
        rows = read_jsonl(sample)
        prior, nxt = B.walk(B.blocks_of(rows)[0], B.read_replies(out))
        log = read_jsonl(os.environ["BLOCKS_FAKE_LOG"])
        return B.block_records(prior, CATALOG), log, nxt, argv

    def test_earlier_records_and_contexts_do_not_depend_on_later_sentences(self):
        base, log_base, nxt, argv = self.run_block("base", ["Lamine sold a quilt.", "It was blue.", "Yusra sold a quilt."])
        self.assertIsNone(nxt)
        changed, log_changed, _, _ = self.run_block("changed", ["Lamine sold a quilt.", "It was blue.", "Teodor left."])
        longer, log_longer, _, _ = self.run_block("longer", ["Lamine sold a quilt.", "It was blue.", "Yusra sold a quilt.",
                                                             "Teodor left."])
        for other in (changed, longer):
            for i in (0, 1):
                self.assertEqual(base[i]["statements"], other[i]["statements"])
                self.assertEqual(base[i]["declarations"], other[i]["declarations"])
        for other in (log_changed, log_longer):
            self.assertEqual([e["context"] for e in log_base[:2]], [e["context"] for e in other[:2]])
        self.assertIsNone(log_base[0]["context"])                                   # the first sentence has none
        self.assertIn("[s1] Lamine sold a quilt.", log_base[2]["context"])
        self.assertIn("[s2] It was blue.", log_base[2]["context"])
        self.assertNotIn("Yusra", log_base[2]["context"])                           # never its own or a later text
        self.assertEqual(longer[3]["statements"][0].split()[1], "s4_n1_name")
        os.environ["BLOCKS_FAKE_LOG"] = os.path.join(self.dir, "base.log")
        self.assertEqual(B.main(argv), 0)                                           # resumable: nothing left to parse
        self.assertEqual(len(read_jsonl(os.environ["BLOCKS_FAKE_LOG"])), 3)

    def test_a_failed_sentence_stops_its_block_until_the_next_run(self):
        _, log, nxt, argv = self.run_block("gap", ["Lamine sold a quilt.", "Nobody knows this one.", "It was blue."])
        self.assertEqual(nxt["text"], "Nobody knows this one.")                     # the block waits at the failure
        self.assertEqual([e["text"] for e in log], ["Lamine sold a quilt.", "Nobody knows this one."])


if __name__ == "__main__":
    unittest.main()
