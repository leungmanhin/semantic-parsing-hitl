"""Templates of the parser's own (tmpl/imagine.py; the improvise mode), with no network and no key.

* a declaration the reply makes under ``templates`` joins the catalog for that reply, and the UNCHANGED emitter writes
  its instances as it writes any other: an attachment inside the rule its head sits in, a scope's clause sealed and
  asserted nowhere else, a predication with a symbol others name, a link between two stated events;
* every check still applies to such an instance (a missing slot, a dangling reference), and what a check finds is
  LEFT OUT AND SAID, never the whole reply refused: the instance with the claim it qualifies, and nothing that it
  did not name; a declaration that cannot be read is not read — a sentence says why, one test per reason —, the
  reply's other declarations are, and an instance of it goes with everything it names;
* what the first paid check (pass 6) showed to be no fault of a template is read: a predication that writes no @id
  mints nothing and stands among a scope's clauses; a slot no shape renders is an advisory note; and the form the
  instruction asks for an alternative of two clauses — one slot each — is written as an Or of two and types;
* outside the improvise mode nothing changed: ``templates`` is not read and the instance is of an unknown template;
  a reply that asks and declares one is read and told so;
* the type check (C9, skipped without ``petta``): a head the reply coined is typed from its template's slots — inside
  a rule too —, and an entity put where the template says an event is a type finding;
* ``semantic-parse.py`` validates an improvise reply with its own templates and keeps them under ``imagined``;
* the mode's instruction shows a declaration, its instances and what the program renders: the three agree.

Run from ``templates/``: ``python tests/test_imagine.py``
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(TEMPLATES, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import catalog as CAT, emit as E, imagine as IM, validate as V  # noqa: E402

_spec = importlib.util.spec_from_file_location("semantic_parse", os.path.join(ROOT, "semantic-parse.py"))
SP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SP)

try:
    import petta  # noqa: F401
    HAVE_PETTA = True
except Exception:
    HAVE_PETTA = False

CATALOG = CAT.load()

# "Weavers travel by barge or on foot." — an alternative of two ways, inside a rule over weavers
WAYS = {"id": "either-way", "kind": "attachment", "title": "the event is done in one of two stated ways",
        "slots": {"event": "event", "first": "word", "second": "word"}, "attaches": "event",
        "renders": ["(Or (By {event} {first}) (On {event} {second}))"]}
TRAVEL = {"id": "t", "templates": [WAYS], "unmapped": [], "issues": [], "instances": [
    {"t": "range", "id": "q1", "class": "weaver", "span": "Weavers"},
    {"t": "activity", "id": "v1", "verb": "travel", "actor": "@q1", "tense": "present", "span": "Weavers travel"},
    {"t": "either-way", "id": "a1", "event": "@v1", "first": "barge", "second": "foot", "span": "by barge or on foot"},
    {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": "Weavers travel"}]}
# "Ottoline pretended that Teodor snored." — an operator over a clause the text does not assert, with a head of its own
PRETENCE = {"id": "pretence", "kind": "scope", "title": "the clause is acted out as true and is not asserted",
            "slots": {"by": "thing", "over": "clauses"}, "renders": ["(Pretend {by} {over})"]}
PRETENDED = {"id": "p", "templates": [PRETENCE], "unmapped": [], "issues": [], "instances": [
    {"t": "named-entity", "id": "n1", "name": "Ottoline", "span": "Ottoline"},
    {"t": "named-entity", "id": "n2", "name": "Teodor", "span": "Teodor"},
    {"t": "activity", "id": "v1", "verb": "snore", "actor": "@n2", "tense": "past", "span": "Teodor snored"},
    {"t": "pretence", "id": "s1", "by": "@n1", "over": ["@v1"], "span": "Ottoline pretended that"}]}
# "Yusra swapped the loom for a kiln at dawn." — an event of its own, which a time names
SWAP = {"id": "exchange", "kind": "predication", "title": "one thing is given up and another is taken for it",
        "slots": {"who": "thing", "given": "thing", "taken": "thing"},
        "renders": ["(Member @id swap)", "(Agent @id {who})", "(Theme @id {given})", "(For @id {taken})", "(Past @id)"]}
SWAPPED = {"id": "s", "templates": [SWAP], "unmapped": [], "issues": [], "instances": [
    {"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
    {"t": "witness", "id": "x1", "class": "loom", "definite": True, "span": "the loom"},
    {"t": "witness", "id": "x2", "class": "kiln", "span": "a kiln"},
    {"t": "exchange", "id": "e1", "who": "@n1", "given": "@x1", "taken": "@x2", "span": "Yusra swapped the loom for a kiln"},
    {"t": "manner", "id": "a1", "event": "@e1", "manner": "gladly", "span": "gladly"}]}
# "Yusra laughed, whereas Lamine frowned." — a relation between two events, each stated
CONTRAST = {"id": "set-against", "kind": "link", "title": "one event is set against another; both happen",
            "slots": {"first": "event", "second": "event"}, "renders": ["(Whereas {first} {second})"]}
LAUGHED = {"id": "l", "templates": [CONTRAST], "unmapped": [], "issues": [], "instances": [
    {"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
    {"t": "named-entity", "id": "n2", "name": "Lamine", "span": "Lamine"},
    {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@n1", "tense": "past", "span": "Yusra laughed"},
    {"t": "activity", "id": "v2", "verb": "frown", "actor": "@n2", "tense": "past", "span": "Lamine frowned"},
    {"t": "set-against", "id": "k1", "first": "@v1", "second": "@v2", "span": "whereas"}]}


def read(reply, **kw):
    return V.inspect(reply, CATALOG, imagine=True, **kw)


def terms(res):
    return [d["term"] for d in res["detail"]]


def problems(template, **reply):
    res = read({"id": "x", "templates": [template], "instances": [], **reply})
    return [f["detail"] for f in res["findings"] if f["kind"] == "template"], res


class TheEmitterWritesThemAsItWritesAnyOther(unittest.TestCase):
    def test_an_attachment_is_written_where_its_head_is_inside_the_rule(self):
        res = read(TRAVEL)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertEqual(terms(res), ["(Implication (Member $x weaver) (And (Member (sk_travel $x) travel) (Agent (sk_travel $x) $x) "
                                      "(Or (By (sk_travel $x) barge) (On (sk_travel $x) foot))))"])
        self.assertEqual([i["id"] for i in res["imagined"]], ["either-way"])
        self.assertEqual(res["imagined"][0]["new_heads"], [])                   # Or, By and On are the substrate's
        self.assertEqual(res["fired"]["either-way"], 1)
        self.assertNotIn("heads", res)

    def test_a_scope_seals_its_clause(self):
        res = read(PRETENDED)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertIn("(Pretend sk_ottoline_1 (And (Member sk_snore_1 snore) (Agent sk_snore_1 sk_teodor_1) (Past sk_snore_1)))", terms(res))
        self.assertFalse(any(t.startswith("(Member sk_snore_1") or t.startswith("(Past sk_snore_1") for t in terms(res)))   # not asserted
        self.assertEqual(res["imagined"][0]["new_heads"], ["Pretend"])
        self.assertIn("(: Pretend (-> Instance Proposition Proposition))", res["declarations"])

    def test_a_predication_mints_a_symbol_that_others_name(self):
        res = read(SWAPPED)
        self.assertEqual(res["status"], "ok", res["findings"])
        for term in ("(Member sk_exchange_1 swap)", "(Agent sk_exchange_1 sk_yusra_1)", "(Theme sk_exchange_1 sk_loom_1)",
                     "(For sk_exchange_1 sk_kiln_1)", "(Past sk_exchange_1)", "(Manner sk_exchange_1 gladly)"):
            self.assertIn(term, terms(res))
        self.assertIn("(: sk_exchange_1 Event)", res["declarations"])

    def test_a_link_relates_two_events_that_are_each_stated(self):
        res = read(LAUGHED)
        self.assertEqual(res["status"], "ok", res["findings"])
        for term in ("(Member sk_laugh_1 laugh)", "(Member sk_frown_1 frown)", "(Whereas sk_laugh_1 sk_frown_1)"):
            self.assertIn(term, terms(res))

    def test_the_catalog_itself_is_not_changed(self):
        before = set(CATALOG)
        merged, probs, _ = IM.catalog_for(TRAVEL, CATALOG)
        self.assertEqual(probs, [])
        self.assertEqual(set(CATALOG), before)
        self.assertEqual(set(merged) - before, {"either-way"})
        self.assertIs(IM.catalog_for({"instances": []}, CATALOG)[0], CATALOG)       # nothing declared: the catalog as it is


class EveryCheckStillAppliesAndWhatItFindsIsLeftOut(unittest.TestCase):
    def left(self, reply, needle):
        res = read(reply)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertTrue(any(needle in x["reason"] for x in res["left_out"]), res["left_out"])
        self.assertTrue(any(f["kind"] == "left-out" and needle in f["detail"] for f in res["findings"]), res["findings"])
        strict = V.inspect({k: v for k, v in reply.items() if k != "templates"}, CATALOG)       # the default mode: refused whole
        self.assertEqual((strict["status"], strict["statements"]), ("malformed", None))
        return res

    def test_an_instance_that_does_not_fill_its_templates_slots_goes_with_its_claim(self):
        short = [dict(i) for i in TRAVEL["instances"]]
        del short[2]["second"]
        res = self.left({**TRAVEL, "instances": short}, "missing required slot second")
        # what a template of the reply's own adds to its claim is not known (it may limit it): no rule without it
        self.assertEqual((terms(res), res["left_out"][0]["kind"], res["left_out"][0]["ids"]), ([], "claim", ["q1", "v1", "a1", "r1"]))

    def test_a_dangling_reference_and_an_unknown_slot(self):
        loose = [dict(i) for i in TRAVEL["instances"]]
        loose[2]["event"] = "@v9"
        res = self.left({**TRAVEL, "instances": loose}, "references unknown instance @v9")
        self.assertEqual(res["left_out"][0]["ids"], ["a1"])              # it named nothing of the reply: nothing else goes
        self.assertEqual(terms(res), ["(Implication (Member $x weaver) (And (Member (sk_travel $x) travel) (Agent (sk_travel $x) $x)))"])
        extra = [dict(i) for i in TRAVEL["instances"]]
        extra[2]["third"] = "cart"
        res = self.left({**TRAVEL, "instances": extra}, "unknown slot third")
        self.assertEqual(terms(res), [])

    def test_a_thing_slot_does_not_take_a_clause_with_no_symbol(self):
        # "The loom is idle, whereas …": a flat predication has no symbol unless something names it as an EVENT
        flat = {"id": "f", "templates": [{**CONTRAST, "slots": {"first": "thing", "second": "event"}}], "instances": [
            {"t": "witness", "id": "x1", "class": "loom", "definite": True, "span": "The loom"},
            {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "idle", "form": "adjective", "tense": "present", "span": "The loom is idle"},
            {"t": "named-entity", "id": "n1", "name": "Lamine", "span": "Lamine"},
            {"t": "activity", "id": "v1", "verb": "frown", "actor": "@n1", "tense": "past", "span": "Lamine frowned"},
            {"t": "set-against", "id": "k1", "first": "@c1", "second": "@v1", "span": "whereas"}]}
        res = self.left(flat, "mints no symbol of its own")
        self.assertEqual([(x["kind"], x["ids"]) for x in res["left_out"]], [("claim", ["k1"])])     # the link: both clauses stay stated
        self.assertIn("(Member sk_loom_1 idle)", terms(res))
        self.assertIn("(Member sk_frown_1 frown)", terms(res))
        as_event = {**flat, "templates": [CONTRAST]}
        res = read(as_event)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertEqual(res["left_out"], [])
        self.assertTrue(any(t.startswith("(Whereas sk_idle_1 sk_frown_1)") for t in terms(res)), terms(res))


class ADeclarationThatCannotBeRead(unittest.TestCase):
    def one(self, change, needle, drop=()):
        t = {k: v for k, v in {**WAYS, **change}.items() if k not in drop}
        found, res = problems(t)
        self.assertEqual(res["status"], "ok")                 # it is not read, and said: nothing else is refused for it
        self.assertEqual(res["imagined"], [])
        self.assertTrue(any(needle in p for p in found), found)

    def test_its_name(self):
        self.one({"id": "Either Way"}, "is not a name")
        self.one({"id": "oblique"}, "the catalog has a template of that name")
        found, _ = problems(WAYS, templates=[WAYS, WAYS])
        self.assertTrue(any("declared twice" in p for p in found), found)

    def test_its_kind_and_what_the_kind_needs(self):
        self.one({"kind": "rule"}, "is not one of predication, scope, attachment, link")
        self.one({}, "an attachment names, under attaches", drop=("attaches",))
        self.one({"attaches": "first"}, "an attachment names, under attaches")           # a word slot is no instance
        self.one({"kind": "link"}, "attaches belongs to an attachment")
        self.one({"kind": "scope"}, "a scope holds clauses", drop=("attaches",))
        self.one({"renders": ["(Or (By @id {first}) (On {event} {second}))"]}, "@id is the symbol a predication mints")

    def test_its_slots(self):
        self.one({"slots": {}}, "slots must name at least one slot")
        self.one({"slots": {"event": "event", "first": "word", "second": "noun"}}, "slot second is 'noun'")
        self.one({"slots": {"event": "event", "first": "word", "span": "word"}}, "'span' cannot name a slot")

    def test_its_shapes(self):
        self.one({"renders": []}, "renders must list at least one shape")
        self.one({"renders": ["(Or (By {event} {first}) (On {event} {second})"]}, "is not one parenthesized expression")
        self.one({"renders": ["(or (By {event} {first}) (On {event} {second}))"]}, "stands where a head is expected")
        self.one({"renders": ["(Or (By {event} {first}) (On {event} {other}))"]}, "{other} is not a slot")
        self.one({"renders": ["(Or (By $e {first}) (On {event} {second}))"]}, "is neither a slot")
        self.one({"renders": ["(Or (By {event} \"{first}\") (On {event} {second}))"]}, "only a text slot is written in quotes")
        self.one({"slots": {"event": "event", "first": "text", "second": "word"}}, "a text slot is written in quotes")

    def test_what_is_no_fault_of_the_template_is_not_refused(self):
        for change in ({"note": "an alternative of two ways"}, {"id": "either_way"}):     # a key of the parser's own; an underscore
            reply = json.loads(json.dumps(TRAVEL))
            reply["templates"] = [{**WAYS, **change}]
            reply["instances"][2]["t"] = reply["templates"][0]["id"]
            self.assertEqual(read(reply)["status"], "ok")
        link = {**LAUGHED, "templates": [{**CONTRAST, "attaches": ""}]}                    # an empty attaches is none
        self.assertEqual(read(link)["status"], "ok")

    def test_templates_is_a_list_of_objects(self):
        res = read({"id": "x", "templates": {"id": "a"}, "instances": []})
        self.assertEqual([f["detail"] for f in res["findings"]], ["`templates` is not a list"])
        res = read({"id": "x", "templates": ["either-way"], "instances": []})
        self.assertEqual((res["status"], [f["detail"] for f in res["findings"]]), ("ok", ["templates: an entry is not an object"]))

    def test_an_instance_of_it_is_left_out_with_everything_it_names(self):
        res = read({**TRAVEL, "templates": [{**WAYS, "kind": "rule"}]})
        self.assertEqual((res["status"], res["imagined"], terms(res)), ("ok", [], []))
        (left,) = res["left_out"]
        self.assertEqual((left["kind"], left["ids"]), ("claim", ["a1", "q1", "v1", "r1"]))
        self.assertIn("no template 'either-way'", left["reason"])
        clash = {**TRAVEL, "templates": [{**WAYS, "id": "oblique"}],        # … also under a name the catalog has: what the
                 "instances": [dict(i, t="oblique") if i["t"] == "either-way" else i for i in TRAVEL["instances"]]}   # reply meant by it is not known
        res = read(clash)
        self.assertEqual((res["status"], terms(res)), ("ok", []))
        self.assertIn("no template 'oblique'", res["left_out"][0]["reason"])

    def test_the_other_declarations_of_the_reply_are_read(self):
        res = read({**PRETENDED, "templates": [PRETENCE, {**WAYS, "kind": "rule"}]})
        self.assertEqual((res["status"], [t["id"] for t in res["imagined"]], res["left_out"]), ("ok", ["pretence"], []))
        self.assertTrue(any(t.startswith("(Pretend sk_ottoline_1 ") for t in terms(res)), terms(res))
        self.assertEqual([f["kind"] for f in res["findings"] if f["kind"] == "template"], ["template", "template"])

    def test_a_reply_declares_as_many_as_it_needs(self):
        many = [{**CONTRAST, "id": f"set-against-{n}"} for n in range(12)]
        merged, probs, declared = IM.catalog_for({"templates": many}, CATALOG)
        self.assertEqual((probs, len(declared), "set-against-11" in merged), ([], 12, True))

    def test_what_the_parser_declares_meets_the_catalogs_own_invariants(self):
        merged, probs, _ = IM.catalog_for({"templates": [WAYS, PRETENCE, SWAP, CONTRAST]}, CATALOG)
        self.assertEqual(probs, [])
        for tid in ("either-way", "pretence", "exchange", "set-against"):
            self.assertEqual(CAT.check_template(merged[tid], tid + ".yaml"), [])
        self.assertEqual(merged["either-way"]["slots"]["event"], {"type": "filler", "class": "Event", "required": True, "attaches": True})
        self.assertEqual(merged["exchange"]["mints"], {"id": "Event"})


# "Yusra does not outrank Lamine." — a relation stated flat: a predication that writes no @id
RANK = {"id": "rank-above", "kind": "predication", "title": "one person ranks above another",
        "slots": {"who": "thing", "whom": "thing"}, "renders": ["(Outranks {who} {whom})"]}
OUTRANK = {"id": "o", "templates": [RANK], "unmapped": [], "issues": [], "instances": [
    {"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
    {"t": "named-entity", "id": "n2", "name": "Lamine", "span": "Lamine"},
    {"t": "rank-above", "id": "p1", "who": "@n1", "whom": "@n2", "span": "Yusra does not outrank Lamine"},
    {"t": "negation", "id": "s1", "over": ["@p1"], "span": "not"}]}
# "Nobody packed a lantern or a kettle." — an alternative of two clauses: one slot for each
EITHER = {"id": "one-or-other", "kind": "scope", "title": "one or the other of two clauses holds",
          "slots": {"first": "clauses", "second": "clauses"}, "renders": ["(Or {first} {second})"]}
PACKED = {"id": "k", "templates": [EITHER], "unmapped": [], "issues": [], "instances": [
    {"t": "range", "id": "q1", "class": "person", "quantifier": "no", "span": "Nobody"},
    {"t": "activity", "id": "v1", "verb": "pack", "actor": "@q1", "patient": "lantern", "tense": "past", "span": "Nobody packed a lantern"},
    {"t": "activity", "id": "v2", "verb": "pack", "actor": "@q1", "patient": "kettle", "tense": "past", "span": ["Nobody packed", "a kettle"]},
    {"t": "one-or-other", "id": "s1", "first": ["@v1"], "second": ["@v2"], "span": "a lantern or a kettle"},
    {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@s1"], "span": "Nobody packed a lantern or a kettle"}]}


class WhatTheFirstCheckShowedIsNoFault(unittest.TestCase):
    def test_a_predication_that_writes_no_symbol_mints_none_and_stands_in_a_scope(self):
        merged, probs, _ = IM.catalog_for(OUTRANK, CATALOG)
        self.assertEqual(probs, [])
        self.assertNotIn("mints", merged["rank-above"])
        res = read(OUTRANK)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertIn("(Not (Outranks sk_yusra_1 sk_lamine_1))", terms(res))
        named = {**OUTRANK, "instances": OUTRANK["instances"][:3] + [
            {"t": "manner", "id": "a1", "event": "@p1", "manner": "clearly", "span": "clearly"}]}
        res = read(named)                                  # nothing can name it as an event: it has no symbol
        self.assertEqual(res["status"], "ok")
        self.assertEqual([(x["kind"], x["ids"]) for x in res["left_out"]], [("instance", ["a1"])])   # the manner goes, alone
        self.assertTrue(any("which mints no symbol" in f["detail"] for f in res["findings"]), res["findings"])
        self.assertIn("(Outranks sk_yusra_1 sk_lamine_1)", terms(res))

    def test_a_slot_that_no_shape_renders_is_noted_and_refuses_nothing(self):
        reply = json.loads(json.dumps(TRAVEL))
        reply["templates"][0]["slots"]["word"] = "word"
        reply["instances"][2]["word"] = "or"
        res = read(reply)
        self.assertEqual(res["status"], "ok", res["findings"])
        noted = [f for f in res["findings"] if f["kind"] == "slot-not-rendered"]
        self.assertEqual([f["detail"] for f in noted], ["template either-way: slot word is in no shape — its value is in no statement"])
        self.assertIn("slot-not-rendered", V.ADVISORY_LINTS)
        self.assertEqual(terms(res), terms(read(TRAVEL)))

    def test_an_alternative_of_two_clauses_takes_one_slot_each(self):
        res = read(PACKED)
        self.assertEqual(res["status"], "ok", res["findings"])
        (rule,) = terms(res)
        self.assertTrue(rule.startswith("(Implication (Member $x person) (Or (And (Member (sk_pack $x) pack)"), rule)
        self.assertIn(" (And (Member (sk_pack_2 $x) pack)", rule)          # the second alternative: an argument of its own
        self.assertEqual(res["records"][0]["truth"], [0.0, 0.9])
        both = json.loads(json.dumps(PACKED))                              # … and one slot for both is one conjunction
        both["templates"][0] = {**EITHER, "slots": {"options": "clauses"}, "renders": ["(Or {options})"]}
        both["instances"][3] = {"t": "one-or-other", "id": "s1", "options": ["@v1", "@v2"], "span": "a lantern or a kettle"}
        (wrong,) = terms(read(both))
        self.assertIn("(Or (And (Member (sk_pack $x) pack)", wrong)
        self.assertNotIn(") (And (Member (sk_pack_2 $x) pack)", wrong)


class OutsideTheModeNothingChanged(unittest.TestCase):
    def test_the_default_mode_does_not_read_templates(self):
        res = V.inspect(TRAVEL, CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertTrue(any("unknown template" in f["detail"] for f in res["findings"]), res["findings"])
        self.assertNotIn("imagined", res)

    def test_a_reply_without_templates_reads_the_same_in_both(self):
        plain = {"id": "x", "instances": [i for i in TRAVEL["instances"] if i["t"] != "either-way"], "unmapped": [], "issues": []}
        a, b = V.inspect(plain, CATALOG), read(plain)
        self.assertEqual(a["statements"], b["statements"])
        self.assertEqual(a["declarations"], b["declarations"])
        self.assertEqual(b["imagined"], [])

    def test_a_question_that_declares_a_template_is_read_and_told(self):
        asks = {"id": "q", "templates": [WAYS], "unmapped": [], "issues": [], "instances": [
            {"t": "wh", "id": "w1", "word": "who", "span": "Who"},
            {"t": "activity", "id": "v1", "verb": "travel", "actor": "@w1", "tense": "present", "span": "Who travels"},
            {"t": "either-way", "id": "a1", "event": "@v1", "first": "barge", "second": "foot", "span": "by barge or on foot"},
            {"t": "question", "id": "a2", "span": "Who travels by barge or on foot?"}]}
        res = read(asks)
        self.assertEqual((res["status"], res["question"], res["left_out"]), ("ok", True, []))
        self.assertTrue(any("a TEXT that asks declares templates of its own (either-way)" in f["detail"] for f in res["findings"]), res["findings"])
        self.assertTrue(any(t.startswith("(Or (By ") for t in terms(res)), terms(res))       # what it holds, its answer must match

    def test_the_parsers_note_is_no_slot(self):
        noted = {**TRAVEL, "instances": [dict(i, improvised="stretched") if i["id"] == "v1" else i for i in TRAVEL["instances"]]}
        res = read(noted)                                    # a reply read before its notes were moved out
        self.assertEqual((res["status"], res["left_out"], terms(res)), ("ok", [], terms(read(TRAVEL))))


@unittest.skipUnless(HAVE_PETTA, "petta package not importable")
class TheTypeCheck(unittest.TestCase):
    def typed(self, reply):
        res = V.validate(reply, CATALOG, imagine=True)
        self.assertEqual(res["typecheck"], "ran")
        return res, [f for f in res["findings"] if f["kind"] == "type"]

    def test_the_substrates_heads_keep_their_types(self):
        res, bad = self.typed(TRAVEL)
        self.assertEqual(bad, [])

    def test_a_coined_head_is_typed_from_its_templates_slots_inside_a_rule_too(self):
        coined = {**TRAVEL, "templates": [{**WAYS, "renders": ["(EitherWay {event} {first} {second})"]}]}
        res, bad = self.typed(coined)
        self.assertEqual(res["heads"]["EitherWay"]["arg_types"], ["Event", "Class", "Class"])
        self.assertEqual(bad, [], bad)
        for reply in (PRETENDED, SWAPPED, LAUGHED):
            self.assertEqual(self.typed(reply)[1], [])

    def test_an_or_of_two_types_and_an_or_of_one_conjunction_does_not(self):
        self.assertEqual(self.typed(PACKED)[1], [])
        both = json.loads(json.dumps(PACKED))
        both["templates"][0] = {**EITHER, "slots": {"options": "clauses"}, "renders": ["(Or {options})"]}
        both["instances"][3] = {"t": "one-or-other", "id": "s1", "options": ["@v1", "@v2"], "span": "a lantern or a kettle"}
        res, bad = self.typed(both)
        self.assertEqual(len(bad), 1, res["findings"])       # the check that caught "a tent AND a stove" in pass 6

    def test_an_entity_where_the_template_says_an_event(self):
        wrong = [dict(i) for i in LAUGHED["instances"]]
        wrong[4]["second"] = "@n2"                              # Lamine, not his frowning
        res, bad = self.typed({**LAUGHED, "instances": wrong})
        self.assertEqual(res["status"], "ok")                    # the emitter writes it; the type check reports it
        self.assertEqual(len(bad), 1, res["findings"])
        self.assertIn("(Whereas sk_laugh_1 sk_lamine_1)", bad[0]["detail"])

    def test_two_replies_that_coin_one_head_do_not_lend_each_other_its_type(self):
        """A head a reply coins is typed for that reply alone: named apart in the engine, as its symbols are. One
        reply sets an event against a PERSON, (Whereas sk_laugh_1 sk_lamine_1), and types; the same statement under
        a template that says an event does not — whether the other reply was checked before it in another call, or
        beside it in one session."""
        person = {**CONTRAST, "slots": {"first": "event", "second": "thing"}}
        other = {**LAUGHED, "templates": [person], "instances": LAUGHED["instances"][:3] + [
            {"t": "set-against", "id": "k1", "first": "@v1", "second": "@n2", "span": "whereas"}]}
        wrong = [dict(i) for i in LAUGHED["instances"]]
        wrong[4]["second"] = "@n2"
        wrong = {**LAUGHED, "instances": wrong}
        res, bad = self.typed(other)
        self.assertEqual(bad, [], res["findings"])
        self.assertIn("(: k1_whereas (Whereas sk_laugh_1 sk_lamine_1) (STV 1.0 0.99))", res["statements"])
        both = [V.inspect(other, CATALOG, imagine=True), V.inspect(wrong, CATALOG, imagine=True)]
        self.assertEqual(sorted(V.typecheck_records(both)), [1])                         # one session for the two
        if hasattr(V.T, "_RECORD"):      # the type check names records apart for the whole process (its own fix):
            self.assertEqual(len(self.typed(wrong)[1]), 1)                               # then a later call too


class TheParserScript(unittest.TestCase):
    def test_an_improvise_reply_is_validated_with_its_own_templates(self):
        v = SP.validate_reply(json.loads(json.dumps(TRAVEL)), text="Weavers travel by barge or on foot.", imagine=True)
        self.assertEqual(v["status"], "ok", v["findings"])
        self.assertEqual([t["id"] for t in v["imagined"]], ["either-way"])
        self.assertEqual(len(v["statements"]), 1)
        self.assertEqual([f for f in v["findings"] if f["kind"] not in v["advisory"]], [])

    def test_a_default_reply_is_validated_as_before(self):
        v = SP.validate_reply(json.loads(json.dumps(TRAVEL)), text="Weavers travel by barge or on foot.")
        self.assertEqual(v["status"], "malformed")
        self.assertNotIn("imagined", v)


class TheInstructionsExample(unittest.TestCase):
    """The mode's instruction shows one declaration with its instances and their rendering: what it shows is what
    the program does."""

    def test_the_example_renders_as_the_instruction_says(self):
        text = SP.mode_instruction("improvise")
        start = text.index("Example. TEXT:")
        end = text.index("3. NEVER FLATTEN A CLAIM")
        block = text[start:end]
        sentence = block.splitlines()[0].split("TEXT:", 1)[1].strip()
        shown, rendered = block.split("The program renders these instances as:")
        reply = json.loads("{" + shown.split("\n", 1)[1].strip().rstrip(",") + "}")
        res = read({"id": "x", **reply}, text=sentence)
        self.assertEqual(res["status"], "ok", res["findings"])
        self.assertEqual([f for f in res["findings"] if f["kind"] not in V.ADVISORY_LINTS], [])
        self.assertEqual(terms(res), [line.strip() for line in rendered.strip().splitlines() if line.strip()])

    def test_the_format_the_instruction_gives_is_the_one_the_program_reads(self):
        text = SP.mode_instruction("improvise")
        for kind in IM.KINDS:
            self.assertRegex(text, r'"%s"' % kind)
        for slot_kind in IM.SLOT_KINDS:
            self.assertRegex(text, r'"%s"' % slot_kind)
        for key in ("id", "kind", "title", "slots", "attaches", "renders"):
            self.assertIn(f'"{key}":', text)

    def test_the_instruction_states_the_limits_the_program_has(self):
        text = SP.mode_instruction("improvise")
        for said in ("HAS A SYMBOL", "NEVER AN ATTACHMENT", "ONE CONJUNCTION", "never taken from a slot",
                     'A RULE THAT DENIES — nobody, no, none, few, never — IS NEVER LISTED IN A "clauses" SLOT',
                     'A CLAUSE THE TEXT ASSERTS IS NEVER LISTED IN A "clauses" SLOT EITHER'):
            self.assertIn(said, text)

    def test_what_the_instruction_asks_for_an_asserted_clause_is_what_the_program_writes(self):
        """A denied clause stays a statement; a LINK of the reply's own names its event. As an attachment the same
        template would be written inside the negation — which is why the instruction says link."""
        def reply(kind):
            own = {"id": "all-the-more", "kind": kind, "title": "what the first clause says holds all the more of a further action",
                   "slots": {"main": "event", "further": "clauses"}, "renders": ["(AllTheMore {main} {further})"],
                   **({"attaches": "main"} if kind == "attachment" else {})}
            return {"id": "x", "templates": [own], "instances": [
                {"t": "named-entity", "id": "n1", "name": "Corvin", "span": "Corvin"},
                {"t": "witness", "id": "x1", "class": "hatch", "definite": True, "span": "the hatch"},
                {"t": "activity", "id": "v1", "verb": "open", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Corvin did not open the hatch"},
                {"t": "activity", "id": "v2", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "present", "span": "mend the hatch"},
                {"t": "negation", "id": "s1", "over": ["@v1"], "span": "not"},
                {"t": "all-the-more", "id": "k1", "main": "@v1", "further": ["@v2"], "span": "never mind mend the hatch"}]}
        denied = "(Not (And (Member sk_open_1 open) (Agent sk_open_1 sk_corvin_1) (Patient sk_open_1 sk_hatch_1) (Past sk_open_1)))"
        mend = "(And (Member sk_mend_1 mend) (Agent sk_mend_1 sk_corvin_1) (Patient sk_mend_1 sk_hatch_1))"
        linked = terms(read(reply("link"), text="Corvin did not open the hatch, never mind mend the hatch."))
        self.assertIn(denied, linked)                                   # the text's denial, a statement of its own
        self.assertIn(f"(AllTheMore sk_open_1 {mend})", linked)
        attached = terms(read(reply("attachment"), text="Corvin did not open the hatch, never mind mend the hatch."))
        self.assertNotIn(denied, attached)                              # … an attachment goes under the negation with its event
        self.assertTrue(any(t.startswith("(Not (And ") and "AllTheMore" in t for t in attached))

    def test_the_example_is_no_regression_sentence(self):
        text = SP.mode_instruction("improvise")
        sentence = re.search(r"Example\. TEXT: (.+)", text).group(1).strip()
        for t in CATALOG.values():
            for section in ("shown", "held_out"):
                for ex in (t.get("examples") or {}).get(section) or []:
                    self.assertNotEqual(CAT.norm_span(ex.get("text") or ""), CAT.norm_span(sentence))


if __name__ == "__main__":
    unittest.main()
