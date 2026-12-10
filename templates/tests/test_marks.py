"""The improvise mode's marks on the statements (tmpl/marks.py, the emitter's ``holds``), with no network.

* the emitter says which instances a statement is written from beside its own: what is rendered inside it (a scope's
  clause with its attachments, a hedged clause, a condition's denial), a time written as a noun's description, an
  instance that states the same statement again, an instance that shows only where its symbol is named — and nothing
  for a statement of one instance; over every example of the catalog each instance reaches a statement or is listed
  as unstated;
* the validator's result says, for each statement, the parser's notes and the reply's own templates of those
  instances: a note on a negation lands on the statement the negation is written inside; the notes may still be on
  the instances or have been taken out; a note of a left-out piece goes with the piece; a note whose instance is in
  no statement is listed, never dropped; the default mode has none of it, and no statement differs for a mark;
* the engine lowering hands the marks on when it is given them (a role's clause statement has its role statement's);
  the claim lowering says them in each claim's detail and on the entries of its other buckets;
* a text read sentence by sentence: the marks under the block's labels and ids;
* the parse command's validation carries them.

Run from ``templates/``: ``python tests/test_marks.py``
"""
from __future__ import annotations

import copy
import importlib.util
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(TEMPLATES, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import blocks as B, catalog as CAT, emit as E, lower_clerk as K, lower_pettachainer as LP, marks as MK, validate as V  # noqa: E402

_spec = importlib.util.spec_from_file_location("semantic_parse", os.path.join(ROOT, "semantic-parse.py"))
SP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SP)

CATALOG = CAT.load()
AT = "2026-12-02T09:00:00+08:00"


def name(i: str, n: str) -> dict:
    return {"t": "named-entity", "id": i, "name": n, "span": n}


def holds(instances: list) -> dict:
    return E.emit({"id": "t", "instances": copy.deepcopy(instances)}, CATALOG)["holds"]


def taken(reply: dict) -> tuple[dict, list]:
    """The reply as the parse command keeps it: the notes out of the instances (``take_notes``)."""
    reply = copy.deepcopy(reply)
    return reply, SP.take_notes(reply)


ILSE, WREN = name("n1", "Ilse"), name("n1", "Wren")
KILN = {"t": "witness", "id": "x1", "class": "kiln", "definite": True, "span": "the kiln"}
HOT = {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "hot", "form": "adjective", "tense": "present", "span": "the kiln is hot"}
BAKES = {"t": "activity", "id": "v1", "verb": "bake", "actor": "@n1", "tense": "present", "span": "Ilse bakes"}
# "Unless the kiln is hot, Ilse bakes." — two instances the parser says it stretched; the negation has no statement of its own
NOTE_S1 = {"id": "s1", "t": "negation", "note": "unless read as a denied condition"}
NOTE_R1 = {"id": "r1", "t": "conditional", "note": "unless as a condition that is denied"}
UNLESS_TEXT = "Unless the kiln is hot, Ilse bakes."
UNLESS = {"instances": [ILSE, KILN, HOT, BAKES,
                        {"t": "negation", "id": "s1", "over": ["@c1"], "span": "Unless", "improvised": NOTE_S1["note"]},
                        {"t": "conditional", "id": "r1", "condition": ["@s1"], "over": ["@v1"], "span": "Unless the kiln is hot, Ilse bakes",
                         "improvised": NOTE_R1["note"]}]}
# "Luckily, Wren found the key." — a template of the reply's own, with a head it coins
COMMENT = {"id": "speaker-comment", "kind": "attachment", "title": "the speaker's own comment on the event",
           "slots": {"event": "event", "word": "word"}, "attaches": "event", "renders": ["(Comment {event} {word})"]}
OWN = {"id": "speaker-comment", "title": "the speaker's own comment on the event"}
LUCKILY_TEXT = "Luckily, Wren found the key."
LUCKILY = {"templates": [COMMENT], "instances": [
    WREN, {"t": "witness", "id": "x1", "class": "key", "definite": True, "span": "the key"},
    {"t": "activity", "id": "v1", "verb": "find", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Wren found the key"},
    {"t": "speaker-comment", "id": "a1", "event": "@v1", "word": "luckily", "span": "Luckily"}]}


class TheEmitterSaysWhatAStatementIsWrittenFrom(unittest.TestCase):
    def test_a_statement_of_one_instance_is_not_listed(self):
        self.assertEqual(holds([ILSE, {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "past", "span": "Ilse rowed"}]), {})

    def test_what_is_rendered_inside_a_scope_with_its_attachments(self):
        rowed = {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "past", "span": "Ilse rowed"}
        dawn = {"t": "time", "id": "t1", "event": "@v1", "noun": "dawn", "span": "at dawn"}
        self.assertEqual(holds([ILSE, rowed, dawn, {"t": "negation", "id": "s1", "over": ["@v1"], "span": "not"}]), {"s1_not": ["v1", "t1"]})

    def test_a_negation_inside_a_condition_has_no_statement_and_no_symbol_and_is_held(self):
        insts = [{k: v for k, v in i.items() if k != "improvised"} for i in UNLESS["instances"]]
        self.assertEqual(holds(insts), {"r1_implication": ["s1", "c1", "v1"]})

    def test_a_hedged_clause_whose_conjuncts_are_each_a_statement(self):
        rowed = {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "past", "span": "Ilse rowed"}
        got = holds([ILSE, rowed, {"t": "hedge", "id": "s1", "over": ["@v1"], "word": "probably", "span": "probably"}])
        self.assertEqual(got, {"s1_member": ["v1"], "s1_agent": ["v1"], "s1_past": ["v1"]})

    def test_a_time_written_as_a_nouns_description(self):
        got = holds([ILSE, {"t": "time", "id": "t1", "year": 1923, "span": "1923"},
                     {"t": "witness", "id": "x1", "class": "tractor", "mods": ["@t1"], "span": "a 1923 tractor"},
                     {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Ilse mended a 1923 tractor"}])
        self.assertEqual(got, {"x1_member_2": ["t1"]})         # (Member sk_tractor_1 (Narrow tractor (Mod (Year 1923))))

    def test_an_instance_that_states_the_same_statement_again(self):
        got = holds([name("n1", "Bram"), {"t": "witness", "id": "x1", "class": "boat", "possessor": "@n1", "span": "Bram's boat"},
                     {"t": "superlative", "id": "s1", "subject": "@x1", "scale": "old", "class": "boat", "kind": "most", "predicative": True,
                      "tense": "present", "span": "Bram's boat is the oldest boat"}])
        self.assertEqual(got, {"x1_member": ["s1"]})           # (Member sk_boat_1 boat): the phrase's and the predicate's, once

    def test_an_instance_no_statement_is_written_from_is_held_where_its_symbol_is_named(self):
        got = holds([ILSE, {"t": "witness", "id": "x1", "class": "key", "span": "a key"},
                     {"t": "activity", "id": "v1", "verb": "find", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Ilse found a key"},
                     {"t": "mention", "id": "m1", "word": "it", "span": "it"},
                     {"t": "activity", "id": "v2", "verb": "lose", "actor": "@n1", "patient": "@m1", "tense": "past", "span": "lost it"},
                     {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain", "span": ["a key", "it"]}])
        self.assertEqual(got, {"v2_patient": ["m1"], "c1_coref": ["m1"]})      # "it" has no gender to state

    def test_an_attachment_no_statement_is_written_from_is_held_where_its_head_is_named(self):
        quilt = {"t": "witness", "id": "x1", "class": "quilt", "span": "a quilt"}
        there_is = {"t": "existential", "id": "e1", "thing": "@x1", "tense": "present", "span": "There is"}
        self.assertEqual(holds([quilt, there_is]), {"x1_member": ["e1"]})      # the clause it reads is the witness's statement
        got = holds([quilt, there_is, {"t": "modal", "id": "s1", "over": ["@x1"], "head": "Might", "surface": "might", "span": "might"}])
        self.assertEqual(got, {"s1_might": ["x1", "e1"]})                      # sealed under a modal: where the witness is
        strike = {"t": "witness", "id": "x1", "class": "strike", "eventive": True, "span": "a strike"}
        got = holds([strike, {"t": "existential", "id": "e1", "event": "@x1", "tense": "past", "span": "There was"}])
        self.assertEqual(got, {})                                              # with a statement of its own (Past) nothing is held

    def test_over_every_example_of_the_catalog_each_instance_reaches_a_statement(self):
        checked = 0
        for tid, t in CATALOG.items():
            for section in (t.get("examples") or {}).values():
                for ex in section or []:
                    if not (isinstance(ex, dict) and isinstance(ex.get("instances"), list)) or ex.get("context"):
                        continue
                    insts = [i for i in ex["instances"] if isinstance(i, dict)]
                    if any((CATALOG.get(i.get("t")) or {}).get("family") == "question" for i in insts):
                        continue                              # a question states nothing: its records are a query's
                    item = {"id": "x", "instances": copy.deepcopy(ex["instances"]), "unmapped": ex.get("unmapped", [])}
                    if ex.get("reference_time"):
                        item["reference_time"] = ex["reference_time"]
                    try:
                        out = E.emit(item, CATALOG)
                    except E.EmitError:
                        continue
                    checked += 1
                    names = {r["name"] for r in out["records"]}
                    ids = {i.get("id") for i in insts} | {"now"}
                    self.assertLessEqual(set(out["holds"]), names, tid)
                    for r in out["records"]:
                        held = out["holds"].get(r["name"], [])
                        self.assertLessEqual(set(held), ids - {r["inst"]}, (tid, r["name"]))
                        self.assertEqual(len(held), len(set(held)), (tid, r["name"]))
                    reached = {r["inst"] for r in out["records"]} | {i for v in out["holds"].values() for i in v}
                    # … or the text took it back (``withdrawn``), or it is the link that did (``revisions``)
                    named = set(out["unstated"]) | set(out["withdrawn"]) | {v["inst"] for v in out["revisions"]}
                    lost = [i["id"] for i in insts if i.get("id") not in reached and i.get("id") not in named]
                    self.assertEqual(lost, [], (tid, ex.get("text")))
        self.assertGreater(checked, 900)


class TheMarksOfAStatement(unittest.TestCase):
    def marks(self, reply, text, **kw):
        res = V.inspect(copy.deepcopy(reply), CATALOG, None, text, imagine=True, **kw)
        self.assertEqual(res["status"], "ok", res["findings"])
        return res

    def test_a_note_lands_on_the_statement_its_instance_is_written_inside(self):
        res = self.marks(UNLESS, UNLESS_TEXT)
        self.assertEqual(res["marks"], {"r1_implication": {"improvised": [NOTE_S1, NOTE_R1]}})
        self.assertEqual(res["notes_without_statement"], [])
        self.assertIn("(: r1_implication (Implication (Not (Member sk_kiln_1 hot)) (And (Member sk_bake_1 bake) (Agent sk_bake_1 sk_ilse_1))) "
                      "(STV 1.0 0.9))", res["statements"])

    def test_the_notes_may_have_been_taken_out_of_the_instances(self):
        reply, notes = taken(UNLESS)
        self.assertEqual(notes, [NOTE_S1, NOTE_R1])
        self.assertEqual(self.marks(reply, UNLESS_TEXT, notes=notes)["marks"], self.marks(UNLESS, UNLESS_TEXT)["marks"])
        self.assertEqual(self.marks(reply, UNLESS_TEXT)["marks"], {})                      # no note given, none found: no mark
        self.assertEqual(self.marks(UNLESS, UNLESS_TEXT, notes=notes)["marks"]["r1_implication"]["improvised"], [NOTE_S1, NOTE_R1])   # never twice

    def test_a_template_of_the_replys_own_marks_its_statement_with_its_title(self):
        res = self.marks(LUCKILY, LUCKILY_TEXT)
        self.assertEqual(res["marks"], {"a1_comment": {"own_templates": [OWN]}})
        self.assertIn("(: a1_comment (Comment sk_find_1 luckily) (STV 1.0 0.99))", res["statements"])

    def test_a_note_is_on_every_statement_of_its_instance(self):
        stretched = copy.deepcopy(LUCKILY)
        stretched["instances"][2]["improvised"] = "find for come upon"
        note = {"id": "v1", "t": "activity", "note": "find for come upon"}
        res = self.marks(stretched, LUCKILY_TEXT)
        self.assertEqual({k: v for k, v in res["marks"].items() if k.startswith("v1_")},
                         {k: {"improvised": [note]} for k in ("v1_member", "v1_agent", "v1_patient", "v1_past")})
        self.assertEqual(res["marks"]["a1_comment"], {"own_templates": [OWN]})             # the comment is written from a1 alone

    def test_a_note_of_a_left_out_piece_goes_with_the_piece(self):
        yard = {"t": "witness", "id": "x1", "class": "yard", "definite": True, "span": "The yard"}
        maze = {"instances": [yard, {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "maze", "form": "noun", "tense": "past",
                                     "span": "The yard was a maze"},
                              {"t": "postmodifier", "id": "a1", "noun": "@c1", "head": "Of", "object": "crate", "span": "of crates",
                               "improvised": "of-phrase on the predicate noun"}]}
        res = self.marks(maze, "The yard was a maze of crates.")
        (piece,) = res["left_out"]
        self.assertEqual((piece["ids"], piece["improvised"]), (["a1"], [{"id": "a1", "t": "postmodifier", "note": "of-phrase on the predicate noun"}]))
        self.assertEqual((res["marks"], res["notes_without_statement"]), ({}, []))

    def test_a_note_whose_instance_is_in_no_statement_is_listed_never_dropped(self):
        aside = {"id": "aside", "kind": "scope", "title": "a clause the speaker only mentions", "slots": {"over": "clauses", "word": "word"},
                 "renders": ["(Aside {word})"]}                                           # its shape renders no clause
        reply = {"templates": [aside], "instances": [
            ILSE, {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "past", "span": "Ilse rowed", "improvised": "row for paddle"},
            {"t": "aside", "id": "s1", "over": ["@v1"], "word": "allegedly", "span": "allegedly"}]}
        res = self.marks(reply, "Allegedly, Ilse rowed.")
        self.assertEqual(res["notes_without_statement"], [{"id": "v1", "t": "activity", "note": "row for paddle"}])
        self.assertEqual(res["marks"], {"s1_aside": {"own_templates": [{"id": "aside", "title": "a clause the speaker only mentions"}]}})

    def test_the_default_mode_has_no_marks_and_no_statement_differs_for_one(self):
        plain = {"instances": [{k: v for k, v in i.items() if k != "improvised"} for i in UNLESS["instances"]]}
        default = V.inspect(copy.deepcopy(plain), CATALOG, None, UNLESS_TEXT)
        self.assertEqual([k for k in default if "mark" in k or "notes" in k], [])
        marked = self.marks(UNLESS, UNLESS_TEXT)
        self.assertEqual((marked["statements"], marked["declarations"]), (default["statements"], default["declarations"]))
        self.assertEqual(marked["records"], default["records"])

    def test_the_helpers(self):
        self.assertEqual(MK.notes_of([{"id": "v1", "t": "activity", "improvised": "a"}, "junk", {"id": "v2", "t": "activity"}],
                                     [{"id": "v1", "t": "activity", "note": "a"}, {"id": "s1", "t": "negation", "note": "b"}]),
                         [{"id": "v1", "t": "activity", "note": "a"}, {"id": "s1", "t": "negation", "note": "b"}])
        one, two = {"improvised": [NOTE_S1]}, {"improvised": [NOTE_S1, NOTE_R1], "own_templates": [OWN]}
        self.assertEqual(MK.together({"a": one, "b": two}, ["a", "b", "c"]), {"improvised": [NOTE_S1, NOTE_R1], "own_templates": [OWN]})
        self.assertEqual(MK.together({}, ["a"]), {"improvised": [], "own_templates": []})


class TheLoweringsHandThemOn(unittest.TestCase):
    def test_the_engine_lowering_when_it_is_given_them(self):
        res = V.inspect(copy.deepcopy(UNLESS), CATALOG, None, UNLESS_TEXT, imagine=True)
        low = LP.lower(res, LP.MASTER)
        self.assertEqual(low["marks"], res["marks"])
        emitted = {"records": res["records"], "types": res["types"], "functions": res["functions"]}
        self.assertNotIn("marks", LP.lower(emitted, LP.MASTER))                             # not given, not said
        self.assertEqual(LP.lower({**emitted, "marks": res["marks"]}, LP.MASTER)["statements"], LP.lower(emitted, LP.MASTER)["statements"])

    def test_a_roles_clause_statement_has_the_marks_of_its_role_statement(self):
        said = {"instances": [name("n1", "Ines"), name("n2", "Bram"),
                              {"t": "activity", "id": "v1", "verb": "row", "actor": "@n2", "tense": "past", "span": "Bram rowed", "improvised": "row for paddle"},
                              {"t": "communication", "id": "c1", "verb": "say", "speaker": "@n1", "content": ["@v1"], "tense": "past", "span": "Ines said"}]}
        res = V.inspect(copy.deepcopy(said), CATALOG, None, "Ines said that Bram rowed.", imagine=True)
        note = {"improvised": [{"id": "v1", "t": "activity", "note": "row for paddle"}]}
        self.assertEqual(res["marks"], {"c1_theme": note})                                  # the other statements of the saying hold nothing
        low = LP.lower(res, LP.MASTER)
        self.assertEqual(low["marks"], {"c1_theme": note, "clause__c1_theme": note})
        self.assertTrue(any(s.startswith("(: clause__c1_theme (ThemeClause ") for s in low["statements"]))

    def claims(self, reply, text, **kw):
        return K.proposals({**copy.deepcopy(reply), "text": text}, speaker="narrator", utterance_time=AT, mode="improvise", **kw)

    def test_the_claim_lowering_says_them_in_each_claims_detail(self):
        res = self.claims(UNLESS, UNLESS_TEXT)
        by_term = dict(zip([p["term"] for p in res["proposals"]], res["detail"]))
        rule = by_term['(implies (not (hot (unresolved "the kiln"))) (exists ($e) (and (bake $e) (agent $e ilse-1))))']
        self.assertEqual((rule["improvised"], rule["own_templates"]), ([NOTE_S1, NOTE_R1], []))
        called = by_term['(called ilse-1 "ilse")']
        self.assertEqual((called["improvised"], called["own_templates"]), ([], []))        # both keys, always, in that mode
        self.assertEqual(res["notes_without_statement"], [])
        reply, notes = taken(UNLESS)                                                        # the run record's form: the notes beside the reply
        self.assertEqual(self.claims(reply, UNLESS_TEXT, notes=notes)["detail"], res["detail"])
        self.assertEqual(self.claims({**reply, "improvised": notes}, UNLESS_TEXT)["detail"], res["detail"])

    def test_a_claim_of_an_own_template_and_an_entry_of_another_bucket(self):
        res = self.claims(LUCKILY, LUCKILY_TEXT)
        (found,) = [d for d in res["detail"] if "a1_comment" in d["records"]]
        self.assertEqual((found["own_heads"], found["own_templates"], found["improvised"]), (["comment"], [OWN], []))
        stretched = copy.deepcopy(LUCKILY)
        stretched["instances"][1]["improvised"] = "the key for a spare key"                 # a definite phrase: its kind is folded
        res = self.claims(stretched, LUCKILY_TEXT)
        (folded,) = [x for x in res["folded"] if x["record"] == "x1_member"]
        self.assertEqual(folded["improvised"], [{"id": "x1", "t": "witness", "note": "the key for a spare key"}])
        self.assertTrue(all("improvised" not in d or d["improvised"] == [] for d in res["detail"]))   # the claim is written from v1 and a1

    def test_the_default_mode_claims_are_what_they_were(self):
        plain = {"instances": [{k: v for k, v in i.items() if k != "improvised"} for i in UNLESS["instances"]], "text": UNLESS_TEXT}
        res = K.proposals(plain, speaker="narrator", utterance_time=AT)
        self.assertEqual({k for d in res["detail"] for k in d}, {"records", "own_roles", "own_heads", "notes"})
        self.assertNotIn("notes_without_statement", res)
        marked = self.claims(UNLESS, UNLESS_TEXT)
        self.assertEqual(marked["proposals"], res["proposals"])                             # no claim differs for a mark


class ATextReadSentenceBySentence(unittest.TestCase):
    def test_the_marks_under_the_blocks_labels_and_ids(self):
        rowed = [ILSE, {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "past", "span": "Ilse rowed"}]
        reply, notes = taken({"templates": [COMMENT], "instances": [
            {"t": "mention", "id": "m1", "word": "she", "span": "she"},
            {"t": "witness", "id": "x1", "class": "key", "definite": True, "span": "the key"},
            {"t": "activity", "id": "v1", "verb": "find", "actor": "@m1", "patient": "@x1", "tense": "past", "span": "she found the key",
             "improvised": "find for come upon"},
            {"t": "speaker-comment", "id": "a1", "event": "@v1", "word": "luckily", "span": "Luckily"},
            {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@s1.n1", "certainty": "certain", "span": ["Ilse", "she"]}]})
        sentences = [{"k": 1, "text": "Ilse rowed.", "instances": B.qualify(rowed, 1), "mode": "improvise", "improvised": []},
                     {"k": 2, "text": "Luckily, she found the key.", "instances": B.qualify_templates(B.qualify(reply["instances"], 2), 2, [COMMENT]),
                      "mode": "improvise", "improvised": notes, "templates": [COMMENT]}]
        one, two = B.block_records(sentences, CATALOG)
        self.assertEqual((one["status"], two["status"]), ("ok", "ok"), two["findings"])
        self.assertEqual((one["marks"], one["notes_without_statement"]), ({}, []))
        note = {"id": "s2.v1", "t": "activity", "note": "find for come upon"}               # the block's id; the record's own list keeps the local one
        self.assertEqual(two["improvised"], notes)
        self.assertEqual({k: v for k, v in two["marks"].items() if "_v1_" in k},
                         {k: {"improvised": [note]} for k in ("s2_v1_member", "s2_v1_agent", "s2_v1_patient", "s2_v1_past")})
        self.assertEqual(two["marks"]["s2_a1_comment"], {"own_templates": [{"id": "s2.speaker-comment", "title": COMMENT["title"]}]})
        self.assertEqual(two["notes_without_statement"], [])
        low = LP.lower({"records": two["records"], "types": two["types"], "functions": two["functions"], "heads": two.get("heads"),
                        "marks": two["marks"]}, LP.MASTER)
        self.assertEqual(low["marks"], two["marks"])

    def test_a_default_sentence_has_none(self):
        rowed = [ILSE, {"t": "activity", "id": "v1", "verb": "row", "actor": "@n1", "tense": "past", "span": "Ilse rowed"}]
        (one,) = B.block_records([{"k": 1, "text": "Ilse rowed.", "instances": B.qualify(rowed, 1)}], CATALOG)
        self.assertEqual([k for k in one if "mark" in k or "notes" in k], [])


class TheParseCommand(unittest.TestCase):
    def test_its_validation_carries_the_marks(self):
        reply, notes = taken(UNLESS)
        v = SP.validate_reply({"id": "item", **reply, "unmapped": [], "issues": []}, text=UNLESS_TEXT, imagine=True, notes=notes)
        self.assertEqual(v["marks"], {"r1_implication": {"improvised": [NOTE_S1, NOTE_R1]}})
        self.assertEqual(v["notes_without_statement"], [])
        strict = SP.validate_reply({"id": "item", **reply, "unmapped": [], "issues": []}, text=UNLESS_TEXT)
        self.assertEqual([k for k in strict if "mark" in k or "notes" in k], [])
        self.assertEqual(v["statements"], strict["statements"])


if __name__ == "__main__":
    unittest.main()
