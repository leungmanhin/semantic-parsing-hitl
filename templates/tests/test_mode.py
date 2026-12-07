"""The parser's modes (semantic-parse.py: MODES; tmpl/blocks.py: parse --mode), with no network and no key.

* the default mode's request is the item alone, exactly as before the modes existed; the improvise mode's instruction
  stands between the context and the item, and the catalog turn is the same in both modes (one cache);
* the run record says the mode; in the improvise mode it holds the instruction's hash and the parser's notes, taken
  out of the instances — what the validator and a later sentence's context read holds no note —, while the reply as
  received is kept; in the default mode nothing is taken out;
* the sentence-by-sentence mode: a stored reply is reused only in the mode it was made in, each sentence's record
  carries its mode and notes, and the statements are those the same instances make in the default mode; a parse script
  without the mode is refused before any call, and one that answers in another mode is stored as a failure, once;
* the mode's instruction quotes no sentence of the catalog's examples, and no template has a slot named like the note.

Run from ``templates/``: ``python tests/test_mode.py``
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(TEMPLATES, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import blocks as B, catalog as CAT, validate as V  # noqa: E402

_spec = importlib.util.spec_from_file_location("semantic_parse", os.path.join(ROOT, "semantic-parse.py"))
SP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SP)

CATALOG = CAT.load()
ITEM = 'Item id: item\nTEXT: Ottoline hummed.\n\nWrite the JSON object for this item.'
NOTE = "no template for humming a tune: written as an activity"
HUMMED = [{"t": "named-entity", "id": "n1", "name": "Ottoline", "span": "Ottoline"},
          {"t": "activity", "id": "e1", "verb": "hum", "actor": "@n1", "tense": "past", "span": "Ottoline hummed",
           "improvised": NOTE}]


def args(*argv):
    ap = argparse.ArgumentParser()
    SP.add_provider_args(ap)
    SP.add_mode_arg(ap)
    ap.add_argument("--dry-run", action="store_true")
    return ap.parse_args(["--provider", "chat-completions", "--base-url", "http://h/v1", "--model", "m", *argv])


def answered(instances):
    content = json.dumps({"id": "item", "instances": instances, "unmapped": [], "issues": []})
    return {"choices": [{"message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]}


def parse(*argv, instances=HUMMED, context=None):
    """One parse with the network replaced: (the run record, the messages that were sent)."""
    with mock.patch.dict(os.environ, {"CHAT_COMPLETIONS_API_KEY": "k"}, clear=True), \
            mock.patch.object(SP, "_post_json", return_value=answered(instances)) as post:
        record = SP.parse_sentence("Ottoline hummed.", args(*argv), context=context)
    return record, post.call_args[0][2]["messages"]


class TheRequest(unittest.TestCase):
    def test_the_default_item_is_what_it_was(self):
        self.assertEqual(SP.item_message("item", "Ottoline hummed."), ITEM)
        self.assertEqual(SP.item_message("item", "Ottoline hummed.", "CONTEXT"), "CONTEXT\n\n" + ITEM)
        self.assertIsNone(SP.mode_instruction("default"))
        self.assertIsNone(SP.mode_instruction(None))

    def test_a_modes_instruction_stands_between_the_context_and_the_item(self):
        text = SP.mode_instruction("improvise")
        self.assertTrue(text.startswith("MODE FOR THIS ITEM: IMPROVISE."))
        self.assertEqual(SP.item_message("item", "Ottoline hummed.", None, text), text + "\n\n" + ITEM)
        self.assertEqual(SP.item_message("item", "Ottoline hummed.", "CONTEXT", text), "CONTEXT\n\n" + text + "\n\n" + ITEM)
        with self.assertRaises(ValueError):
            SP.mode_instruction("freestyle")

    def test_both_modes_send_the_same_catalog(self):
        _, plain = parse()
        _, improvised = parse("--mode", "improvise")
        self.assertEqual(plain[:-1], improvised[:-1])                         # the catalog turn: one cache for both modes
        self.assertEqual(plain[-1]["content"], ITEM)
        self.assertEqual(improvised[-1]["content"], SP.mode_instruction("improvise") + "\n\n" + ITEM)
        _, after_context = parse("--mode", "improvise", context="CONTEXT")
        self.assertTrue(after_context[-1]["content"].startswith("CONTEXT\n\nMODE FOR THIS ITEM: IMPROVISE."))


class TheRunRecord(unittest.TestCase):
    def test_an_improvised_parse_says_so_and_its_notes_leave_the_instances(self):
        record, _ = parse("--mode", "improvise")
        self.assertEqual(record["mode"], "improvise")
        self.assertEqual(record["mode_sha256"], hashlib.sha256(SP.mode_instruction("improvise").encode("utf-8")).hexdigest())
        self.assertEqual(record["improvised"], [{"id": "e1", "t": "activity", "note": NOTE}])
        self.assertFalse(any("improvised" in i for i in record["response"]["instances"]))
        self.assertIn(NOTE, record["raw_text"])                               # the reply as received is kept
        res = V.validate(record["response"], text="Ottoline hummed.")
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertIn('(: e1_member (Member sk_hum_1 hum) (STV 1.0 0.99))', res["statements"])
        self.assertFalse(any("improvised" in s.lower() for s in res["statements"]))   # no statement carries a mark

    def test_a_parse_with_nothing_stretched_has_an_empty_list(self):
        record, _ = parse("--mode", "improvise", instances=[{k: v for k, v in i.items() if k != "improvised"} for i in HUMMED])
        self.assertEqual((record["mode"], record["improvised"]), ("improvise", []))

    def test_the_default_mode_takes_nothing_out(self):
        record, _ = parse()
        self.assertEqual(record["mode"], "default")
        self.assertNotIn("mode_sha256", record)
        self.assertNotIn("improvised", record)
        self.assertEqual(record["response"]["instances"][1]["improvised"], NOTE)   # as the parser wrote it …
        res = V.validate(record["response"], text="Ottoline hummed.")
        self.assertEqual(res["status"], "malformed")                               # … and the catalog has no such slot
        self.assertIn("unknown slot improvised", res["findings"][0]["detail"])

    def test_the_command_prints_the_mode_and_the_notes(self):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        argv = ["Ottoline hummed.", "--provider", "chat-completions", "--base-url", "http://h/v1", "--model", "m", "--statements-only"]
        with mock.patch.dict(os.environ, {"CHAT_COMPLETIONS_API_KEY": "k"}, clear=True), \
                mock.patch.object(SP, "_post_json", return_value=answered(HUMMED)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = SP.main(argv + ["--mode", "improvise"])
        self.assertEqual(status, 0, err.getvalue())
        self.assertEqual(out.getvalue().splitlines(), ['(: n1_name (Name sk_ottoline_1 "Ottoline") (STV 1.0 0.99))',
                                                       "(: e1_member (Member sk_hum_1 hum) (STV 1.0 0.99))",
                                                       "(: e1_agent (Agent sk_hum_1 sk_ottoline_1) (STV 1.0 0.99))",
                                                       "(: e1_past (Past sk_hum_1) (STV 1.0 0.99))"])
        self.assertIn(" mode=improvise]", err.getvalue())
        self.assertIn(f"improvised e1 (activity): {NOTE}", err.getvalue())

    def run_command(self, instances, *more):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        argv = ["Ottoline hummed.", "--provider", "chat-completions", "--base-url", "http://h/v1", "--model", "m", "--statements-only"]
        with mock.patch.dict(os.environ, {"CHAT_COMPLETIONS_API_KEY": "k"}, clear=True), \
                mock.patch.object(SP, "_post_json", return_value=answered(instances)), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            status = SP.main(argv + list(more))
        return status, out.getvalue().splitlines(), err.getvalue()

    def test_in_the_improvise_mode_a_finding_is_a_report_and_never_a_verdict(self):
        plain = [{k: v for k, v in i.items() if k != "improvised"} for i in HUMMED]
        off = [dict(i, span="Ottoline sang") if i["id"] == "e1" else i for i in plain]       # a span the text does not have
        status, stated, err = self.run_command(off)
        self.assertEqual((status, len(stated)), (3, 4))
        self.assertIn("span-not-verbatim", err)
        status, loose, err = self.run_command(off, "--mode", "improvise")
        self.assertEqual((status, loose), (0, stated))                 # the same statements, the same finding, no failure
        self.assertIn("span-not-verbatim", err)

    def test_in_the_improvise_mode_what_cannot_be_written_is_left_out_and_the_rest_is_printed(self):
        plain = [{k: v for k, v in i.items() if k != "improvised"} for i in HUMMED]
        hung = plain + [{"t": "aside", "id": "z1", "about": "@n1", "span": "Ottoline"}]       # a template nobody declared
        status, stated, err = self.run_command(hung)
        self.assertEqual((status, stated), (3, []))                    # the default mode: the reply is refused whole
        self.assertIn("unknown template", err)
        status, stated, err = self.run_command(hung, "--mode", "improvise")
        self.assertEqual((status, len(stated)), (0, 4))
        self.assertIn("left-out: left out a whole claim (aside z1)", err)


FAKE = r'''
import hashlib, json, os
MODES = %(modes)r
class ProviderError(Exception):
    pass
class FatalProviderError(ProviderError):
    pass
with open(os.environ["MODE_FAKE_REPLIES"]) as _fh:
    REPLIES = json.load(_fh)
def parse_sentence(text, args, item_id="item", context=None):
    mode = getattr(args, "mode", None) or "default"
    with open(os.environ["MODE_FAKE_LOG"], "a") as fh:
        fh.write(json.dumps({"id": item_id, "mode": mode}) + "\n")
    item = {"id": item_id, "text": text}
    if context:
        item["context_sha256"] = hashlib.sha256(context.encode("utf-8")).hexdigest()
    instances = json.loads(json.dumps(REPLIES[text]))
    record = {"provider": "google", "model": "fake-1", "item": item, "response": {"id": item_id, "instances": instances, "unmapped": []}}
    if %(answers)s:
        record["mode"] = mode
        if mode != "default":
            record["improvised"] = [{"id": i["id"], "t": i["t"], "note": i.pop("improvised")} for i in instances if "improvised" in i]
    return record
'''
LEFT = [{"t": "named-entity", "id": "n1", "name": "Teodor", "span": "Teodor"},
        {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past", "span": "Teodor left"}]


class SentenceBySentence(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        with open(os.path.join(self.dir, "replies.json"), "w") as fh:
            json.dump({"Ottoline hummed.": HUMMED, "Teodor left.": LEFT}, fh)
        self.sample = os.path.join(self.dir, "sample.jsonl")
        with open(self.sample, "w") as fh:
            for i, t in enumerate(["Ottoline hummed.", "Teodor left."]):
                fh.write(json.dumps({"id": f"doc-a-{i:03d}", "dataset": "toy", "doc": "a", "sent": i, "text": t}) + "\n")
        self.out = os.path.join(self.dir, "parsed.jsonl")
        self.log = os.path.join(self.dir, "calls.log")
        os.environ["MODE_FAKE_REPLIES"] = os.path.join(self.dir, "replies.json")
        os.environ["MODE_FAKE_LOG"] = self.log

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        os.environ.pop("MODE_FAKE_REPLIES", None)
        os.environ.pop("MODE_FAKE_LOG", None)

    def script(self, modes=("default", "improvise"), answers=True):
        path = os.path.join(self.dir, f"fake_{len(modes)}_{int(answers)}.py")
        with open(path, "w") as fh:
            fh.write(FAKE % {"modes": tuple(modes), "answers": answers})
        return path

    def run_parse(self, *more, script=None):
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return B.main(["parse", "--sample", self.sample, "--out", self.out, "--parse-script", script or self.script(),
                           "--provider", "google", "--no-prime", *more])

    def calls(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as fh:
            return [json.loads(l)["mode"] for l in fh if l.strip()]

    def block(self):
        with open(self.sample) as fh:
            return B.blocks_of([json.loads(l) for l in fh if l.strip()])[0]

    def test_a_stored_reply_is_reused_in_its_own_mode_only(self):
        self.assertEqual(self.run_parse(), 0)
        self.assertEqual(self.calls(), ["default", "default"])
        self.assertEqual(self.run_parse("--mode", "improvise"), 0)            # the default replies are not an improvised parse
        self.assertEqual(self.calls(), ["default", "default", "improvise", "improvise"])
        self.assertEqual(self.run_parse("--mode", "improvise"), 0)            # resumable: nothing left in this mode
        self.assertEqual(len(self.calls()), 4)
        replies = B.read_replies(self.out)                                    # the later reply of a sentence wins
        self.assertEqual(len(B.walk(self.block(), replies, "improvise")[0]), 2)
        self.assertEqual(len(B.walk(self.block(), replies, "default")[0]), 0)
        self.assertEqual(len(B.walk(self.block(), replies)[0]), 2)            # whatever mode: what the records are made of

    def test_each_record_carries_its_mode_and_notes_and_the_same_statements(self):
        self.assertEqual(self.run_parse("--mode", "improvise"), 0)
        prior, nxt = B.walk(self.block(), B.read_replies(self.out))
        self.assertIsNone(nxt)
        records = B.block_records(prior, CATALOG)
        self.assertEqual([r["mode"] for r in records], ["improvise", "improvise"])
        self.assertEqual(records[0]["improvised"], [{"id": "e1", "t": "activity", "note": NOTE}])
        self.assertEqual(records[1]["improvised"], [])
        self.assertTrue(records[0]["statements"][1].startswith("(: s1_e1_member (Member sk_hum_1 hum)"))   # s<k>_<id>_…: the note's instance
        self.assertFalse(any("improvised" in i for s in prior for i in s["instances"]))
        self.assertNotIn(NOTE, B.context_section(prior))                      # a later sentence's context holds no note
        plain = B.block_records([{k: v for k, v in s.items() if k not in ("mode", "improvised")} for s in prior], CATALOG)
        self.assertEqual([r["statements"] for r in records], [r["statements"] for r in plain])
        self.assertNotIn("mode", plain[0])                                    # a hand-written sentence states no mode

    def test_a_default_record_says_default(self):
        self.assertEqual(self.run_parse(script=self.script(answers=False)), 0)   # a reply stored before the modes existed
        prior, _ = B.walk(self.block(), B.read_replies(self.out), "default")
        self.assertEqual([s["mode"] for s in prior], ["default", "default"])
        self.assertNotIn("improvised", prior[0])

    def test_a_parse_script_without_the_mode_is_refused_before_any_call(self):
        self.assertEqual(self.run_parse("--mode", "improvise", script=self.script(modes=("default",))), 2)
        self.assertEqual(self.calls(), [])

    def test_an_answer_in_another_mode_is_a_failure_and_is_not_asked_again(self):
        self.assertEqual(self.run_parse("--mode", "improvise", script=self.script(answers=False)), 0)
        self.assertEqual(self.calls(), ["improvise"])                         # one call: the block waits for the next run
        self.assertEqual(B.read_replies(self.out), {})
        with open(self.out) as fh:
            self.assertIn("not in the improvise mode", json.loads(fh.readline())["reply"]["error"])


class TheInstruction(unittest.TestCase):
    def test_it_quotes_no_example_of_the_catalog(self):
        text = SP.mode_instruction("improvise")
        quoted = [ex["text"] for t in CATALOG.values() for section in (t.get("examples") or {}).values()
                  for ex in section or [] if isinstance(ex, dict) and ex.get("text") and ex["text"] in text]
        self.assertEqual(quoted, [])

    def test_the_note_is_no_slot_of_any_template(self):
        self.assertEqual([tid for tid, t in CATALOG.items() if SP.NOTE_KEY in (t.get("slots") or {})], [])
        self.assertIn(f'"{SP.NOTE_KEY}"', SP.mode_instruction("improvise"))


if __name__ == "__main__":
    unittest.main()
