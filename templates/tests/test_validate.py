"""Tests for the post-parse validator (tmpl/validate.py) and its two callers.

* contract: a reply that is not an object, instances that are not a list, null slots stripped
  and counted;
* instances: the emitter's checks surface as findings and stop the record (missing required
  slot, a filler pointing at a scope instance, a scope cycle, an empty required refs list);
* lints: dangling referent (suppressed when something is unmapped), bare predication, empty
  optional scope, a per-member rule outside the scope of what it restates, a later mention with certain links
  to several antecedents, an instance that reaches no statement; with the text, the content lints (a content word outside every span, a quotation
  whose wording alone was reported);
* C9 through ``validate``: the live transfer example validates clean; a well-formed but
  ill-typed emission is reported (skipped without ``petta``);
* the parse script: ``semantic-parse.py`` run with a fake provider validates its reply,
  prints the summary, stores the validation in the run record, honours ``--atoms`` and
  ``--no-validate``, and exits 3 on findings.

Run from ``templates/``: ``python tests/test_validate.py``
"""
from __future__ import annotations

import contextlib
import copy
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
REPO = os.path.abspath(os.path.join(TEMPLATES, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import catalog as CAT, validate as V  # noqa: E402

try:
    import petta  # noqa: F401

    HAVE_PETTA = True
except Exception:  # pragma: no cover
    HAVE_PETTA = False

CATALOG = CAT.load()
EXAMPLE = CATALOG["transfer"]["examples"]["shown"][0]


def reply(instances, unmapped=None, issues=None, **extra):
    return {"id": "x", "instances": instances, "unmapped": unmapped or [], "issues": issues or [], **extra}


def kinds(res):
    return sorted(f["kind"] for f in res["findings"])


class ARefusalNotACrash(unittest.TestCase):
    def test_a_shape_that_names_the_event_of_a_clause_without_one_is_refused(self):
        """A frequency names the event of what it ranges over, (Time {over} {occasion}); over a part-whole — here
        through a norm — there is none: a flat predication mints a symbol only when an Event filler names it. The
        emitter raised KeyError there; it refuses the reply and says why."""
        lathe = [{"t": "range", "id": "q1", "class": "lathe", "props": ["portable"]},        # A portable lathe should
                 {"t": "range", "id": "q2", "class": "occasion"},                            # always come with a blade guard.
                 {"t": "witness", "id": "x1", "class": "guard", "mods": ["blade"]},
                 {"t": "part-whole", "id": "p1", "part": "@x1", "whole": "@q1", "word": "come with", "tense": "present"},
                 {"t": "norm", "id": "s1", "over": ["@p1"], "kind": "obligation", "weak": True, "word": "should"},
                 {"t": "frequency", "id": "f1", "occasion": ["@q2"], "ranges": ["@q1"], "over": ["@s1"], "level": "always", "word": "always"}]
        res = V.inspect(reply(lathe), CATALOG)
        self.assertEqual((res["status"], kinds(res)), ("malformed", ["instance"]))
        self.assertEqual(res["findings"][0]["detail"],
                         "frequency f1: slot over reaches @p1, which mints no symbol of its own, and a shape names its event "
                         "(a flat predication is named only by an Event filler, which mints its state)")


class ContractTests(unittest.TestCase):
    def test_props_on_a_name_with_no_class_are_its_own_properties(self):
        """A name's props narrow its class when there is one; with no class noun (the venerable Kestrel) the
        adjective stands alone as the name's property instead of tripping the empty-base check, while a mod
        still needs the class it narrows."""
        ok = V.inspect({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Kestrel", "props": ["venerable"]},
            {"t": "activity", "id": "v1", "verb": "sail", "actor": "@n1", "tense": "past"}], "unmapped": [], "issues": []}, CATALOG)
        self.assertFalse([f for f in ok["findings"] if f["kind"] in ("contract", "instance")], ok["findings"])
        self.assertTrue(any("(Member sk_kestrel_1 venerable)" in s for s in ok["statements"]), ok["statements"])
        bad = V.inspect({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Kestrel", "mods": ["harbour"]},
            {"t": "activity", "id": "v1", "verb": "sail", "actor": "@n1", "tense": "past"}], "unmapped": [], "issues": []}, CATALOG)
        self.assertTrue(any("mods narrows class, which is empty" in f["detail"] for f in bad["findings"]), bad["findings"])

    def test_at_most_one_group_and_an_existential_content(self):
        """A communication may state neither a message nor a content (a topic alone) but never both; an
        attitude's content may be an indefinite witness (an existential claim), never a presupposed one."""
        both = V.inspect({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Yusra"}, {"t": "witness", "id": "x1", "class": "secret"},
            {"t": "activity", "id": "v1", "verb": "leave", "actor": "@n1", "tense": "past"},
            {"t": "communication", "id": "e1", "verb": "tell", "speaker": "@n1", "message": "@x1", "content": ["@v1"], "tense": "past"}],
            "unmapped": [], "issues": []}, CATALOG)
        self.assertTrue(any("at most one of message, content" in f["detail"] for f in both["findings"]), both["findings"])
        neither = V.inspect({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Yusra"},
            {"t": "communication", "id": "e1", "verb": "ask", "addressee": "@n1", "tense": "past"}], "unmapped": [], "issues": []}, CATALOG)
        self.assertFalse([f for f in neither["findings"] if f["kind"] in ("contract", "instance")], neither["findings"])
        ok = V.inspect({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "witness", "id": "x1", "class": "ghost"},
            {"t": "attitude", "id": "a1", "verb": "think", "holder": "@n1", "content": ["@x1"], "factive": False, "tense": "present"}],
            "unmapped": [], "issues": []}, CATALOG)
        self.assertFalse([f for f in ok["findings"] if f["kind"] in ("contract", "instance")], ok["findings"])
        self.assertTrue(any("(Theme sk_think_1 (Member sk_ghost_1 ghost))" in s for s in ok["statements"]), ok["statements"])
        bad = V.inspect({"id": "t", "instances": [
            {"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "witness", "id": "x1", "class": "ghost", "definite": True},
            {"t": "attitude", "id": "a1", "verb": "think", "holder": "@n1", "content": ["@x1"], "factive": False, "tense": "present"}],
            "unmapped": [], "issues": []}, CATALOG)
        self.assertTrue(any("a presupposed referent" in f["detail"] for f in bad["findings"]), bad["findings"])

    def test_optional_non_participant_filler_is_not_bare(self):
        """A predication whose only filler is marked participant: false (class-property's restriction)
        trips no bare-predication lint when the filler is empty; a verb-class predication with no
        participant still does."""
        ok = V.inspect({"id": "t", "instances": [
            {"t": "class-property", "id": "k1", "subject": "heron", "property": "widespread", "tense": "present"}],
            "unmapped": [], "issues": []}, CATALOG)
        self.assertFalse([f for f in ok["findings"] if f["kind"] == "bare-predication"], ok["findings"])
        bare = V.inspect({"id": "t", "instances": [
            {"t": "activity", "id": "v1", "verb": "run", "tense": "present"}], "unmapped": [], "issues": []}, CATALOG)
        self.assertTrue([f for f in bare["findings"] if f["kind"] == "bare-predication"])

    def test_not_an_object(self):
        res = V.inspect("just text", CATALOG)
        self.assertEqual(res["status"], "not-an-object")
        self.assertEqual(kinds(res), ["contract"])

    def test_instances_not_a_list(self):
        res = V.inspect({"instances": {"t": "witness"}}, CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertEqual(kinds(res), ["contract"])

    def test_null_slots_stripped_and_non_object_entries_reported(self):
        insts = copy.deepcopy(EXAMPLE["instances"])
        insts[3]["aspect"] = None
        res = V.inspect(reply(insts + ["stray"], unmapped=["not a record"]), CATALOG)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["null_slots"], 1)
        self.assertEqual(kinds(res), ["contract", "contract"])
        self.assertEqual(len(res["statements"]), 8)


class InstanceTests(unittest.TestCase):
    def test_missing_required_slot(self):
        insts = copy.deepcopy(EXAMPLE["instances"])
        del insts[3]["tense"]
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertTrue(any("missing required slot tense" in f["detail"] for f in res["findings"]))
        self.assertIsNone(res["statements"])

    def test_filler_pointing_at_a_scope_instance(self):
        insts = copy.deepcopy(EXAMPLE["instances"]) + [{"t": "negation", "id": "s1", "over": ["@e1"]}]
        insts[3]["object"] = "@s1"
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertTrue(any("mints no symbol" in f["detail"] for f in res["findings"]), res["findings"])

    def test_scope_cycle_and_empty_required_refs(self):
        insts = copy.deepcopy(EXAMPLE["instances"]) + [{"t": "negation", "id": "s1", "over": ["@s2"]},
                                                      {"t": "modal", "id": "s2", "over": ["@s1"], "head": "Might"}]
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertTrue(any(f["detail"].startswith("scope cycle: ") for f in res["findings"]), res["findings"])
        insts = copy.deepcopy(EXAMPLE["instances"]) + [{"t": "negation", "id": "s1", "over": []}]
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertTrue(any("missing required slot over" in f["detail"] for f in res["findings"]))

    def test_refs_must_hold_references(self):
        insts = copy.deepcopy(EXAMPLE["instances"]) + [{"t": "negation", "id": "s1", "over": "@e1"}]
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual(res["status"], "malformed")
        self.assertTrue(any("must be a list of references" in f["detail"] for f in res["findings"]))


class LintTests(unittest.TestCase):
    def test_bare_phrase_text_is_its_referent_alone(self):
        """A text that is only a noun phrase parses to a referent nothing mentions; when its span
        covers the whole text nothing was dropped, so it is not dangling. A lone name whose span
        leaves words of the text uncovered (a dropped clause) still is; so is the same reply with
        no text to check against."""
        alone = [{"t": "named-entity", "id": "n1", "name": "Yusra", "class": "locksmith", "span": "Yusra, a locksmith"}]
        self.assertEqual(kinds(V.inspect(reply(alone), CATALOG, text="Yusra, a locksmith")), [])
        self.assertEqual(kinds(V.inspect(reply(alone), CATALOG)), ["dangling-referent"])
        dropped = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"}]
        self.assertEqual(kinds(V.inspect(reply(dropped), CATALOG, text="Yusra laughed.")),
                         ["content-unaccounted", "dangling-referent"])          # laughed: neither parsed nor reported

    def test_an_asked_word_is_no_lone_referent_where_the_question_names_it(self):
        """How many: the group's count holds the asked word. Why: the asked word names its event. Neither hangs on
        the spans covering the text (no text is given here). An asked word that nothing names, and that names
        nothing, is still reported."""
        lamine = {"t": "named-entity", "id": "n1", "name": "Lamine"}
        sell = {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@g1", "tense": "past"}
        many = [{"t": "wh", "id": "w1", "word": "how many"}, {"t": "group", "id": "g1", "class": "quilt", "count": "@w1"},
                lamine, sell, {"t": "question", "id": "a1"}]
        self.assertEqual(kinds(V.inspect(reply(many), CATALOG)), [])
        leave = {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past"}
        why = [lamine, leave, {"t": "wh", "id": "w1", "word": "why", "reason_of": "@e1"}, {"t": "question", "id": "a1"}]
        self.assertEqual(kinds(V.inspect(reply(why), CATALOG)), [])
        lone = [lamine, leave, {"t": "wh", "id": "w1", "word": "who"}, {"t": "question", "id": "a1"}]
        self.assertEqual(kinds(V.inspect(reply(lone), CATALOG)), ["dangling-referent"])

    def test_dangling_name_only_when_nothing_is_unmapped_but_a_witness_always(self):
        names = [{"t": "named-entity", "id": "n1", "name": "Yusra"}]
        res = V.inspect(reply(names), CATALOG)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(kinds(res), ["dangling-referent"])
        gap = [{"span": "gave up", "code": "G00"}]
        res = V.inspect(reply(names, unmapped=gap), CATALOG)
        self.assertEqual(kinds(res), [])
        with_witness = names + [{"t": "witness", "id": "x1", "class": "quilt", "definite": True}]
        res = V.inspect(reply(with_witness, unmapped=[{"span": "wants to send the quilt", "code": "G00"}]), CATALOG)
        self.assertEqual(kinds(res), ["dangling-referent"])
        self.assertIn("witness x1", res["findings"][0]["detail"])

    def test_clean_parse_has_no_lints(self):
        res = V.inspect(reply(EXAMPLE["instances"]), CATALOG)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(kinds(res), [])
        self.assertEqual(res["fired"], {"named-entity": 2, "witness": 1, "transfer": 1})

    def test_a_variable_outside_every_rule_is_reported(self):
        """A range's variable in a plain statement is reported, since such a statement is no fact. The emitter
        takes a referent the rule USES into the rule ("no heron preening its wing": clean); what is left is a
        referent tied to the range that the rule never uses (the wing, of a heron said only to be wading), or
        a range no rule ranges over."""
        base = [{"t": "range", "id": "q1", "class": "heron", "quantifier": "no"},
                {"t": "witness", "id": "x1", "class": "wing", "definite": True},
                {"t": "activity", "id": "e1", "verb": "preen", "actor": "@q1", "patient": "@x1", "tense": "present", "aspect": "progressive"},
                {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@e1"]}]
        tie = {"t": "part-whole", "id": "w1", "part": "@x1", "whole": "@q1", "word": "its", "tense": "present"}
        self.assertNotIn("free-variable", kinds(V.inspect(reply(base), CATALOG)))
        self.assertNotIn("free-variable", kinds(V.inspect(reply(base + [tie]), CATALOG)))     # used by the rule: taken inside
        unused = [base[0], base[1], dict(base[2], verb="wade", patient=None), base[3], tie]
        res = V.inspect(reply(unused), CATALOG)
        found = [f for f in res["findings"] if f["kind"] == "free-variable"]
        self.assertEqual(len(found), 1, res["findings"])
        self.assertEqual(found[0]["instance"], "w1")
        self.assertIn("$x outside every rule", found[0]["detail"])
        self.assertEqual(res["status"], "ok")                                # a lint: the record is not stopped
        unbound = V.inspect(reply([base[0], dict(base[2], patient=None)]), CATALOG)
        self.assertIn("free-variable", kinds(unbound))                       # a range no rule ranges over
        self.assertEqual(V.free_variables(["Implication", ["Member", "$x", "heron"], ["Member", "$x", "bird"]]), set())
        self.assertEqual(V.free_variables(["Not", ["Implication", ["P", "$x"], ["Q", "$x"]]]), set())
        self.assertEqual(V.free_variables(["PartOf", "sk_wing_1", "$x"]), {"$x"})
        self.assertEqual(V.free_variables(["Agent", ["sk_preen", "$x"], "sk_a_1"]), {"$x"})   # also inside a skolem term

    def test_a_directive_licenses_a_bare_predication(self):
        """An imperative's content may fill no participant slot (the addressee is implicit), also
        through a negation under the imperative; the same clause on its own is still bare."""
        wait = {"t": "activity", "id": "v1", "verb": "wait", "tense": "present"}
        self.assertEqual(kinds(V.inspect(reply([wait]), CATALOG)), ["bare-predication"])
        direct = [wait, {"t": "imperative", "id": "s1", "over": ["@v1"]}]
        self.assertEqual(kinds(V.inspect(reply(direct), CATALOG)), [])
        nested = [wait, {"t": "negation", "id": "s1", "over": ["@v1"]}, {"t": "imperative", "id": "s2", "over": ["@s1"]}]
        self.assertEqual(kinds(V.inspect(reply(nested), CATALOG)), [])

    def test_a_verb_that_stands_alone_in_a_note_is_no_bare_predication(self):
        """Note style leaves the subject out ("Waiting.", "Logging off."): a clause whose span is its verb alone and
        opens a clause of the text has no participant to fill. With a subject before it in the text the lint still
        fires (the actor was forgotten), and so it does with no span."""
        waiting = {"t": "activity", "id": "v1", "verb": "wait", "tense": "present", "aspect": "progressive", "span": "Waiting"}
        self.assertEqual(kinds(V.inspect(reply([waiting]), CATALOG, text="Waiting.")), [])
        later = dict(waiting, span="waiting")
        self.assertEqual(kinds(V.inspect(reply([later]), CATALOG, text="Done; waiting.")),
                         ["content-unaccounted"])                               # no bare predication; Done is not parsed here
        particle = {"t": "activity", "id": "v1", "verb": "log_off", "tense": "present", "aspect": "progressive", "span": "Logging off"}
        self.assertEqual(kinds(V.inspect(reply([particle]), CATALOG, text="Logging off.")), [])
        forgotten = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
                     {"t": "activity", "id": "v1", "verb": "sing", "tense": "past", "span": "sang"}]
        self.assertIn("bare-predication", kinds(V.inspect(reply(forgotten), CATALOG, text="Yusra sang.")))
        self.assertEqual(kinds(V.inspect(reply([{k: v for k, v in waiting.items() if k != "span"}]), CATALOG)), ["bare-predication"])

    def test_a_tag_is_written_in_the_text(self):
        """A slot marked verbatim keeps words of the text as written: a tag the parser decoded or respelled is reported
        (report only), a tag copied from the text is not, and with no text there is nothing to check against."""
        name = {"t": "named-entity", "id": "n1", "name": "Harrow Mills", "tags": ["HRW.N"], "span": "Harrow Mills HRW.N"}
        sing = {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "past", "span": "sang"}
        text = "Harrow Mills HRW.N sang."
        self.assertEqual(kinds(V.inspect(reply([name, sing]), CATALOG, text=text)), [])
        decoded = dict(name, tags=["HRW.N", "New York Stock Exchange"])
        res = V.inspect(reply([decoded, sing]), CATALOG, text=text)
        self.assertEqual(res["status"], "ok")                       # the record stands; the finding is a report
        self.assertEqual(kinds(res), ["value-not-verbatim"])
        self.assertIn("'New York Stock Exchange' is not written in the text", res["findings"][0]["detail"])
        self.assertEqual(kinds(V.inspect(reply([decoded, sing]), CATALOG)), [])
        self.assertIn('(Tag sk_harrow_mills_1 "HRW.N")', " ".join(res["statements"]))

    def test_verbatim_is_a_key_of_string_slots_only(self):
        t = copy.deepcopy(CATALOG["named-entity"])
        self.assertEqual(CAT.check_template(t, "catalog/named-entity.yaml"), [])
        t["slots"]["class"]["verbatim"] = True
        problems = CAT.check_template(t, "catalog/named-entity.yaml")
        self.assertTrue(any(p.startswith("slot class: verbatim: true applies to a string slot") for p in problems), problems)

    def test_bare_predication_and_empty_optional_scope(self):
        """A predication with no participant and a scope over nothing are reported, and what they state is well
        formed: a saying with no clause has no Theme. (Until 2026-12-10 this test read a made-up template whose
        statements were ``(Theme sk_rain_1 None)`` and ``(Not (And))``, and looked at the lints alone.)"""
        insts = [{"t": "activity", "id": "e1", "verb": "rain", "tense": "past"},
                 {"t": "named-entity", "id": "n1", "name": "Ilse"},
                 {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n1", "content": [], "factive": False, "tense": "past"}]
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(kinds(res), ["bare-predication", "empty-scope"])
        self.assertFalse([s for s in res["statements"] if "None" in s or "(And)" in s], res["statements"])
        # a catalog that let a denial be over nothing would write (Not (And)): the default mode refuses the
        # statement, the improvise mode writes it as it comes (the type check reports it)
        cat = copy.deepcopy(CATALOG)
        cat["negation"]["slots"]["over"]["required"] = False
        over_nothing = reply([insts[0], {"t": "negation", "id": "s1", "over": []}])
        res = V.inspect(over_nothing, cat)
        self.assertEqual(res["status"], "malformed")
        self.assertIn("the statement (Not (And)) is not well formed", res["findings"][0]["detail"])
        res = V.inspect(over_nothing, cat, imagine=True)
        self.assertEqual((res["status"], res["left_out"]), ("ok", []))
        self.assertTrue(any(s.startswith("(: s1_not (Not (And)) ") for s in res["statements"]), res["statements"])
        self.assertIn("not-well-formed", kinds(res))                    # … and says so, with no engine


class ScopeAndLinkLintTests(unittest.TestCase):
    """Two parses that say more than their text once they are loaded: a per-member rule outside the command it
    belongs to, and a plural pronoun linked as identical to two things."""
    HINGES = [{"t": "group", "id": "g1", "class": "hinge", "definite": True},
              {"t": "activity", "id": "e1", "verb": "oil", "patient": "@g1", "tense": "present"},
              {"t": "imperative", "id": "s1", "over": ["@e1"]}]

    def test_a_rule_over_the_command_is_clean_and_one_over_its_content_is_reported(self):
        over_the_command = self.HINGES + [{"t": "distribution", "id": "d1", "group": "@g1", "over": ["@s1"]}]
        res = V.inspect(reply(over_the_command), CATALOG)
        self.assertEqual((res["status"], kinds(res)), ("ok", []))
        self.assertTrue(any("(Implication (PartOf $x sk_group_1) (Directive " in s for s in res["statements"]), res["statements"])
        over_the_content = self.HINGES + [{"t": "distribution", "id": "d1", "group": "@g1", "over": ["@e1"]}]
        res = V.inspect(reply(over_the_content), CATALOG)
        self.assertEqual((res["status"], kinds(res)), ("ok", ["rule-outside-scope"]))
        self.assertIn("imperative s1", res["findings"][0]["detail"])
        # what the finding is about: the rule as emitted states, outside the command, that each hinge is oiled
        self.assertTrue(any("(Implication (PartOf $x sk_group_1) (And (Member (sk_oil $x) oil)" in s for s in res["statements"]),
                        res["statements"])

    def test_a_rule_over_an_asserted_predication_is_clean(self):
        insts = [{"t": "group", "id": "g1", "class": "hinge", "definite": True},
                 {"t": "activity", "id": "e1", "verb": "creak", "actor": "@g1", "tense": "past"},
                 {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@e1"]}]
        self.assertEqual(kinds(V.inspect(reply(insts), CATALOG)), [])

    def test_a_rule_sealed_inside_the_same_scope_is_not_outside_it(self):
        """A belief whose content lists the per-member rule beside the predication: the rule is believed, not stated."""
        insts = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                 {"t": "group", "id": "g1", "class": "hinge", "definite": True},
                 {"t": "activity", "id": "e1", "verb": "creak", "actor": "@g1", "tense": "present"},
                 {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@e1"]},
                 {"t": "attitude", "id": "a1", "verb": "think", "holder": "@n1", "content": ["@e1", "@d1"], "factive": False,
                  "tense": "present"}]
        res = V.inspect(reply(insts), CATALOG)
        self.assertEqual((res["status"], kinds(res)), ("ok", []))
        self.assertFalse(any(s.startswith("(: d1_implication") for s in res["statements"]), res["statements"])
        over_the_belief = insts[:3] + [{"t": "attitude", "id": "a1", "verb": "think", "holder": "@n1", "content": ["@e1"],
                                        "factive": False, "tense": "present"},
                                       {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@a1"]}]
        self.assertEqual(kinds(V.inspect(reply(over_the_belief), CATALOG)), [])

    def test_part_links_are_no_identities_and_an_understood_unit_is_one_the_text_states(self):
        things = [{"t": "witness", "id": "x1", "class": "hinge"}, {"t": "witness", "id": "x2", "class": "latch"},
                  {"t": "activity", "id": "e1", "verb": "oil", "patient": "@x1", "tense": "past"},
                  {"t": "activity", "id": "e2", "verb": "oil", "patient": "@x2", "tense": "past"},
                  {"t": "mention", "id": "m1", "word": "them"},
                  {"t": "activity", "id": "e3", "verb": "test", "patient": "@m1", "tense": "past"}]
        links = [{"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain"},
                 {"t": "coref", "id": "c2", "mention": "@m1", "antecedent": "@x2", "certainty": "certain"}]
        self.assertEqual(kinds(V.inspect(reply(things + links), CATALOG)), ["mention-several-antecedents"])
        self.assertEqual(kinds(V.inspect(reply(things + [dict(k, part=True) for k in links]), CATALOG)), [])
        hall = [{"t": "witness", "id": "x1", "class": "hall", "definite": True},
                {"t": "measure", "id": "m1", "bearer": "@x1", "head": "Measure", "dimension": "capacity", "magnitude": 300, "unit": "person",
                 "tense": "present"}]
        room = [{"t": "witness", "id": "x2", "class": "room", "definite": True},
                {"t": "measure", "id": "m2", "bearer": "@x2", "head": "Measure", "dimension": "capacity", "magnitude": 120, "unit": "unspecified",
                 "unit_understood": "person", "unit_certainty": "certain", "tense": "present"}]
        self.assertEqual(kinds(V.inspect(reply(hall + room), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply(room), CATALOG)), ["unit-not-in-text"])            # no measure states the unit
        seats = [dict(hall[0]), dict(hall[1], unit="seat")]
        self.assertEqual(kinds(V.inspect(reply(seats + room), CATALOG)), ["unit-not-in-text"])    # another unit is stated
        self.assertEqual([f["kind"] for f in V.lints(room, CATALOG, [], context=hall)], [])       # stated in an earlier sentence

    def test_the_understood_standard_is_another_thing_and_none_a_rule_binds(self):
        """The link beside a comparison with no stated standard is an identity, stated at the top level: it may not
        name the comparison's own subject, nor a thing that only a rule binds (there it is a variable)."""
        shed = [{"t": "witness", "id": "x1", "class": "shed", "definite": True},
                {"t": "copular", "id": "p1", "subject": "@x1", "predicate": "old", "form": "adjective", "tense": "present"}]
        barn = {"t": "witness", "id": "x2", "class": "barn", "definite": True}

        def older(than):
            return {"t": "comparative", "id": "c1", "subject": "@x2", "scale": "old", "relation": "more", "tense": "present",
                    "standard_understood": than, "standard_certainty": "certain"}

        self.assertEqual(kinds(V.inspect(reply(shed + [barn, older("@x1")]), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply([barn, older("@x2")]), CATALOG)), ["standard-is-subject"])
        word = kinds(V.inspect(reply([barn, older("shed")]), CATALOG))          # a word where an id belongs: said once, by its name
        self.assertIn("standard-is-a-word", word)
        self.assertNotIn("standard-bound-by-rule", word)
        rule = [{"t": "range", "id": "q1", "class": "weaver", "quantifier": "every"},
                {"t": "witness", "id": "x1", "class": "spindle"}, {"t": "witness", "id": "x2", "class": "loom"},
                {"t": "possession", "id": "e1", "verb": "own", "holder": "@q1", "possessed": "@x1", "tense": "present"},
                {"t": "possession", "id": "e2", "verb": "own", "holder": "@q1", "possessed": "@x2", "tense": "present"},
                older("@x1"), {"t": "generic", "id": "r1", "ranges": ["@q1"], "condition": ["@e1", "@e2"], "over": ["@c1"]}]
        self.assertEqual(kinds(V.inspect(reply(rule), CATALOG)), ["standard-bound-by-rule"])
        unlinked = [dict(r) for r in rule]
        del unlinked[5]["standard_understood"], unlinked[5]["standard_certainty"]
        self.assertEqual(kinds(V.inspect(reply(unlinked), CATALOG)), [])                   # the standard stays unknown: nothing to report

    def test_a_particle_over_a_denial_names_the_negation_and_stands_with_it(self):
        """``over`` is for still not / not yet: it names the one negation the particle is over (which may be over a
        modal: still cannot), and the particle stands where that denial stands — whatever lists the negation lists it."""
        bram = {"t": "named-entity", "id": "n1", "name": "Bram"}
        swim = {"t": "activity", "id": "v1", "verb": "swim", "actor": "@n1", "tense": "present"}
        still = {"t": "particle", "id": "p1", "over": ["@s1"], "head": "Still"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"]}
        self.assertEqual(kinds(V.inspect(reply([bram, swim, no, still]), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply([bram, swim, dict(still, over=["@v1"])]), CATALOG)), ["particle-over-no-denial"])
        cannot = [bram, swim, {"t": "modal", "id": "s2", "head": "Can", "over": ["@v1"]}, {"t": "negation", "id": "s1", "over": ["@s2"]}, still]
        self.assertEqual(kinds(V.inspect(reply(cannot), CATALOG)), [])
        ines = {"t": "named-entity", "id": "n2", "name": "Ines"}

        def said(*content):
            return {"t": "communication", "id": "c1", "verb": "say", "speaker": "@n2", "content": list(content), "tense": "past"}

        self.assertEqual(kinds(V.inspect(reply([bram, swim, no, still, ines, said("@s1", "@p1")]), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply([bram, swim, no, still, ines, said("@s1")]), CATALOG)), ["particle-apart-from-denial"])

    def test_a_judgment_names_its_clause_as_stated_and_stands_with_it(self):
        """An evaluation's ``over`` names the clause the adverb judges by its outermost instance — the predication, or the
        negation over it — never a rule and nothing of a question; and the judgment stands where that clause stands. A
        slot that only names what it lists holds nothing: a particle and a judgment may both be said of one denial."""
        ines = {"t": "named-entity", "id": "n1", "name": "Ines"}
        skate = {"t": "activity", "id": "v1", "verb": "skate", "actor": "@n1", "tense": "past"}
        no = {"t": "negation", "id": "s1", "over": ["@v1"]}

        def sadly(*over):
            return {"t": "evaluation", "id": "y1", "over": list(over), "word": "sadly"}

        self.assertEqual(kinds(V.inspect(reply([ines, skate, sadly("@v1")]), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply([ines, skate, no, sadly("@s1")]), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply([ines, skate, no, sadly("@v1")]), CATALOG)), ["evaluation-under-a-scope"])
        denied_with = [ines, skate, sadly("@v1"), {"t": "negation", "id": "s1", "over": ["@v1", "@y1"]}]
        self.assertEqual(kinds(V.inspect(reply(denied_with), CATALOG)), ["evaluation-under-a-scope"])
        yet = {"t": "particle", "id": "p1", "over": ["@s1"], "head": "Still"}
        self.assertEqual(kinds(V.inspect(reply([ines, skate, no, yet, sadly("@s1")]), CATALOG)), [])
        bram = {"t": "named-entity", "id": "n2", "name": "Bram"}

        def said(*content):
            return {"t": "communication", "id": "c1", "verb": "say", "speaker": "@n2", "content": list(content), "tense": "past"}

        self.assertEqual(kinds(V.inspect(reply([ines, skate, sadly("@v1"), bram, said("@v1", "@y1")]), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply([ines, skate, sadly("@v1"), bram, said("@v1")]), CATALOG)),
                         ["evaluation-apart-from-clause"])
        herons = [{"t": "range", "id": "q1", "class": "heron"},
                  {"t": "activity", "id": "v1", "verb": "stumble", "actor": "@q1", "tense": "present"},
                  {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"]}]
        self.assertEqual(kinds(V.inspect(reply(herons), CATALOG)), [])
        self.assertEqual(kinds(V.inspect(reply(herons + [sadly("@r1")]), CATALOG)), ["evaluation-over-no-clause"])
        self.assertEqual(kinds(V.inspect(reply(herons + [sadly("@v1")]), CATALOG)),      # (and the rule's variable would
                         ["evaluation-over-no-clause", "free-variable"])                 # stand in a stored statement)
        asked = [ines, skate, sadly("@v1"), {"t": "question", "id": "a1"}]
        self.assertEqual(kinds(V.inspect(reply(asked), CATALOG)), ["evaluation-over-no-clause"])

    def test_an_instance_no_statement_carries_is_reported(self):
        """``instance-not-stated``: what the parser wrote and the emitter rendered nowhere. With the catalog's
        shapes nothing is left out; a rule shape that renders a clause without its attachments (the conditional's,
        before its condition was rendered whole) leaves the place and its barn in no statement — reported."""
        said = [{"t": "named-entity", "id": "n1", "name": "Teodor"}, {"t": "named-entity", "id": "n2", "name": "Ottoline"},
                {"t": "witness", "id": "x1", "class": "barn"},
                {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "present"},
                {"t": "location", "id": "l1", "event": "@v1", "place": "@x1", "head": "Location", "preposition": "in"},
                {"t": "motion", "id": "m2", "verb": "leave", "mover": "@n2", "tense": "present"},
                {"t": "conditional", "id": "r1", "condition": ["@v1"], "over": ["@m2"]}]
        res = V.inspect(reply(said), CATALOG)
        self.assertEqual((res["status"], kinds(res)), ("ok", []))
        self.assertIn("(Location $e $x) (Member $x barn)", " ".join(res["statements"]))
        leaky = copy.deepcopy(CATALOG)
        for e in leaky["conditional"]["emits"]:
            e["atom"] = e["atom"].replace("{condition|whole}", "{condition|own}")
        res = V.inspect(reply(said), leaky)
        self.assertEqual((res["status"], kinds(res)), ("ok", ["instance-not-stated", "instance-not-stated"]))
        self.assertEqual(sorted(f["instance"] for f in res["findings"]), ["l1", "x1"])
        self.assertNotIn("barn", " ".join(res["statements"]))

    def test_a_question_option_inside_a_scope_is_no_rule(self):
        """A question's options do not consume either, but they make no rule: nothing is stated outside the belief."""
        insts = [{"t": "named-entity", "id": "n1", "name": "Yusra"},
                 {"t": "group", "id": "g1", "class": "hinge", "definite": True},
                 {"t": "activity", "id": "e1", "verb": "creak", "actor": "@g1", "tense": "present"},
                 {"t": "activity", "id": "e2", "verb": "squeak", "actor": "@g1", "tense": "present"},
                 {"t": "attitude", "id": "a1", "verb": "think", "holder": "@n1", "content": ["@e1"], "factive": False,
                  "tense": "present"},
                 {"t": "question", "id": "q1", "options": ["@e1", "@e2"]}]
        self.assertEqual(kinds(V.inspect(reply(insts), CATALOG)), [])

    def test_one_mention_with_certain_links_to_two_antecedents(self):
        base = [{"t": "witness", "id": "x1", "class": "ladle"}, {"t": "witness", "id": "x2", "class": "sieve"},
                {"t": "named-entity", "id": "n1", "name": "Yusra"},
                {"t": "activity", "id": "e1", "verb": "scrub", "actor": "@n1", "patient": "@x1", "tense": "past"},
                {"t": "activity", "id": "e2", "verb": "scrub", "actor": "@n1", "patient": "@x2", "tense": "past"},
                {"t": "mention", "id": "m1", "word": "them"},
                {"t": "copular", "id": "c1", "subject": "@m1", "predicate": "rusty", "form": "adjective", "tense": "past"}]
        two = base + [{"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain"},
                      {"t": "coref", "id": "k2", "mention": "@m1", "antecedent": "@x2", "certainty": "certain"}]
        res = V.inspect(reply(two), CATALOG)
        self.assertEqual((res["status"], kinds(res)), ("ok", ["mention-several-antecedents"]))
        self.assertIn("@x1, @x2", res["findings"][0]["detail"])
        # an open choice between two candidates is the template's own form: graded links, no finding
        graded = base + [{"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@x1", "certainty": "likely"},
                         {"t": "coref", "id": "k2", "mention": "@m1", "antecedent": "@x2", "certainty": "unlikely"}]
        self.assertEqual(kinds(V.inspect(reply(graded), CATALOG)), [])
        one = base + [{"t": "coref", "id": "k1", "mention": "@m1", "antecedent": "@x1", "certainty": "certain"}]
        self.assertEqual(kinds(V.inspect(reply(one), CATALOG)), [])


class ContentLintTests(unittest.TestCase):
    """Silent drops, with the text (report only): a content word that no span reaches, a quotation whose wording
    alone was reported (G10)."""
    YUSRA = {"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"}
    TEODOR = {"t": "named-entity", "id": "n2", "name": "Teodor", "span": "Teodor"}

    def test_a_content_word_outside_every_span_is_reported(self):
        """A word that no instance span and no unmapped span reaches is unaccounted; an unmapped span of any code
        accounts for it, and so does an instance's span. The record stands, and with no text nothing is checked."""
        kite = {"t": "witness", "id": "x1", "class": "kite", "definite": True, "span": "the kite"}
        mend = {"t": "activity", "id": "e1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past",
                "span": "Yusra mended the kite"}
        text = "Yusra mended the kite hastily."
        res = V.inspect(reply([self.YUSRA, kite, mend]), CATALOG, text=text)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(kinds(res), ["content-unaccounted"])
        self.assertTrue(res["findings"][0]["detail"].startswith("'hastily': outside every span"), res["findings"])
        self.assertIsNotNone(res["statements"])
        gap = reply([self.YUSRA, kite, mend], unmapped=[{"span": "hastily", "code": "G02"}])
        self.assertEqual(kinds(V.inspect(gap, CATALOG, text=text)), [])
        manner = {"t": "manner", "id": "a1", "event": "@e1", "manner": "hastily", "span": "hastily"}
        self.assertEqual(kinds(V.inspect(reply([self.YUSRA, kite, mend, manner]), CATALOG, text=text)), [])
        self.assertEqual(kinds(V.inspect(reply([self.YUSRA, kite, mend]), CATALOG)), [])
        no_span = [self.YUSRA, {k: v for k, v in kite.items() if k != "span"}, mend]
        self.assertEqual(kinds(V.inspect(reply(no_span), CATALOG, text=text)), ["span-missing"])   # what it covers is unknown

    def test_function_words_and_marks_are_no_content_a_number_is(self):
        """An article, a preposition, a pronoun or a mark beside a word is no content (a span may end before the comma
        after a number); a clitic is read off its word (Yusra's is reached by the name's span); a number and a negation
        are content."""
        self.assertFalse(V.is_content_word("the") or V.is_content_word("It’s") or V.is_content_word("there's"))
        self.assertTrue(V.is_content_word("Yusra's") and V.is_content_word("1,250") and V.is_content_word("wasn't"))
        text = "Teodor counted 1,250, and Yusra's kite fell."
        insts = [self.TEODOR, self.YUSRA,
                 {"t": "witness", "id": "x1", "class": "kite", "possessor": "@n1", "span": "kite"},
                 {"t": "motion", "id": "e1", "verb": "fall", "mover": "@x1", "tense": "past", "span": "kite fell"}]
        counted = {"span": "Teodor counted 1,250", "code": "G00"}
        self.assertEqual(kinds(V.inspect(reply(insts, unmapped=[counted]), CATALOG, text=text)), [])
        short = V.inspect(reply(insts, unmapped=[dict(counted, span="Teodor counted")]), CATALOG, text=text)
        self.assertEqual([f["detail"] for f in short["findings"]], ["'1,250': outside every span, neither parsed nor reported"])

    def test_a_word_held_as_a_slot_value_is_carried(self):
        """A content word that no span reaches but an instance holds as a slot value is carried, not flagged: a bare-lemma
        filler, each word of an underscored value. The match is exact (no stemming), and a span is no slot value: a word
        another span holds elsewhere in the text is still flagged."""
        kiln = {"t": "witness", "id": "x1", "class": "kiln", "definite": True, "span": "the kiln"}
        scratch = {"t": "activity", "id": "e1", "verb": "scratch", "actor": "gravel", "patient": "@x1", "tense": "past",
                   "span": "scratched the kiln"}
        self.assertEqual(kinds(V.inspect(reply([kiln, scratch]), CATALOG, text="Gravel scratched the kiln.")), [])
        unheld = {k: v for k, v in scratch.items() if k != "actor"}
        res = V.inspect(reply([kiln, unheld]), CATALOG, text="Gravel scratched the kiln.")
        self.assertEqual([f["detail"] for f in res["findings"]], ["'Gravel': outside every span, neither parsed nor reported"])
        sold = {"t": "activity", "id": "e1", "verb": "sell", "actor": "@n2", "patient": "rock_salt", "tense": "past",
                "span": "Teodor sold"}
        self.assertEqual(kinds(V.inspect(reply([self.TEODOR, sold]), CATALOG, text="Teodor sold rock salt.")), [])
        res = V.inspect(reply([self.TEODOR, dict(sold, patient="salt")]), CATALOG, text="Teodor sold salts.")
        self.assertEqual([f["detail"] for f in res["findings"]], ["'salts': outside every span, neither parsed nor reported"])
        whistled = [self.TEODOR, self.YUSRA, {"t": "activity", "id": "e1", "verb": "whistle", "actor": "@n2", "tense": "past",
                                              "span": "Teodor whistled"}]
        res = V.inspect(reply(whistled), CATALOG, text="Teodor whistled, and Yusra whistled too.")
        self.assertEqual([f["detail"] for f in res["findings"] if f["kind"] == "content-unaccounted"],
                         ["'whistled', 'too': outside every span, neither parsed nor reported"])

    def test_a_list_span_reported_spans_and_a_loose_unmapped_span(self):
        """Each part of a discontinuous span accounts for its words, at every place they are written; a span reported by
        convention (an opening connective, G05) accounts for its words; an unmapped span that is not verbatim accounts
        for the words it holds."""
        sang = [self.YUSRA, self.TEODOR,
                {"t": "activity", "id": "e1", "verb": "sing", "actor": "@n1", "tense": "past", "span": ["Yusra", "sang"]},
                {"t": "activity", "id": "e2", "verb": "sing", "actor": "@n2", "tense": "past", "span": ["Teodor", "sang"]}]
        text = "But Yusra sang alone, and Teodor sang."
        alone = {"span": "alone", "code": "G00"}
        self.assertEqual(kinds(V.inspect(reply(sang, unmapped=[alone, {"span": "But", "code": "G05"}]), CATALOG, text=text)), [])
        res = V.inspect(reply(sang, unmapped=[alone]), CATALOG, text=text)
        self.assertEqual([f["detail"] for f in res["findings"]], ["'But': outside every span, neither parsed nor reported"])
        frame = [self.TEODOR, {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n2", "factive": False, "tense": "past",
                               "span": "Teodor said"}]
        loose = {"span": "Yusra sang all evening", "code": "G00"}                  # the speech tag left out of the middle
        self.assertEqual(kinds(V.inspect(reply(frame, unmapped=[loose]), CATALOG, text="Yusra sang, Teodor said, all evening.")), [])

    def test_a_speech_verb_dropped_beside_its_reported_quotation(self):
        """The shape of a real drop: the quotation reported (its wording G10, its content G00), the speaker's name kept
        and the speech verb in no span."""
        text = '"The kiln was never lit," Teodor said.'
        quote = [{"span": '"The kiln was never lit,"', "code": "G10"}, {"span": "The kiln was never lit", "code": "G00"}]
        res = V.inspect(reply([self.TEODOR], unmapped=quote), CATALOG, text=text)
        self.assertEqual(kinds(res), ["content-unaccounted"])
        self.assertIn("'said'", res["findings"][0]["detail"])
        say = {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n2", "factive": False, "tense": "past", "span": "Teodor said"}
        self.assertEqual(kinds(V.inspect(reply([self.TEODOR, say], unmapped=quote), CATALOG, text=text)), [])

    def test_a_quotation_whose_wording_alone_is_reported(self):
        """The shape of a real drop that counts as covered: the speech frame parsed, the quotation reported as its wording
        (G10) and its content neither parsed nor reported. Parsed content clears it, and so does a gap span over it; a
        quotation mark alone is no quotation."""
        text = '"The kiln is cold," Teodor warned Yusra.'
        warn = {"t": "communication", "id": "e1", "verb": "warn", "speaker": "@n2", "addressee": "@n1", "tense": "past",
                "span": "Teodor warned Yusra"}
        g10 = {"span": '"The kiln is cold,"', "code": "G10"}
        res = V.inspect(reply([self.YUSRA, self.TEODOR, warn], unmapped=[g10]), CATALOG, text=text)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(kinds(res), ["quotation-content-missing"])               # the G10 span covers the words themselves
        self.assertIn("'\"The kiln is cold,\"'", res["findings"][0]["detail"])
        content = [{"t": "witness", "id": "x1", "class": "kiln", "definite": True, "span": "The kiln"},
                   {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "cold", "form": "adjective", "tense": "present",
                    "span": "The kiln is cold"}, dict(warn, content=["@c1"])]
        self.assertEqual(kinds(V.inspect(reply([self.YUSRA, self.TEODOR] + content, unmapped=[g10]), CATALOG, text=text)), [])
        gap = [g10, {"span": "The kiln is cold", "code": "G00"}]
        self.assertEqual(kinds(V.inspect(reply([self.YUSRA, self.TEODOR, warn], unmapped=gap), CATALOG, text=text)), [])
        mark = [{"span": '"', "code": "G10"}]
        self.assertEqual(kinds(V.inspect(reply([self.YUSRA, self.TEODOR] + content, unmapped=mark), CATALOG, text=text)), [])

    def test_a_name_in_a_quotation_is_no_parsed_content(self):
        """The catalog gives a name its instance even inside an unmapped span: a name in the quotation says nothing of its
        content. A quotation that is only a name is that name's instance."""
        say = {"t": "attitude", "id": "a1", "verb": "say", "holder": "@n1", "factive": False, "tense": "past", "span": "Yusra said"}
        text = '"Teodor fixed the kiln," Yusra said.'
        res = V.inspect(reply([self.YUSRA, self.TEODOR, say], unmapped=[{"span": '"Teodor fixed the kiln,"', "code": "G10"}]),
                        CATALOG, text=text)
        self.assertEqual(kinds(res), ["quotation-content-missing"])
        shout = {"t": "communication", "id": "e1", "verb": "shout", "speaker": "@n1", "message": "@n2", "tense": "past",
                 "span": 'Yusra shouted "Teodor"'}
        named = reply([self.YUSRA, self.TEODOR, shout], unmapped=[{"span": '"Teodor"', "code": "G10"}])
        self.assertEqual(kinds(V.inspect(named, CATALOG, text='Yusra shouted "Teodor".')), [])


@unittest.skipUnless(HAVE_PETTA, "petta package not importable")
class PartLintTests(unittest.TestCase):
    """A statement for which the instructions turn the entailment test round — one over a class or under a condition,
    or a denial — that is kept while a part of its own clause is reported unmapped (advisory): the shape of a parse
    that may say more than its sentence."""
    GAP = [{"span": "from Aldmoor", "code": "G00"}]
    MARSH = [{"span": "in the marsh", "code": "G00"}]
    TEODOR = {"t": "named-entity", "id": "n1", "name": "Teodor", "span": "Teodor"}
    LAMINE = {"t": "named-entity", "id": "n1", "name": "Lamine", "span": "Lamine"}

    def ledgers(self, text, unmapped, span):
        k = {"t": "class-statement", "id": "k1", "subject": "ledger", "subject_props": ["unstamped"], "predicate": "void",
             "form": "adjective", "definitional": False, "quantifier": "every", "tense": "present", "span": span}
        return V.inspect(reply([k], unmapped), CATALOG, text=text)

    def herons(self, text, rule_span, verb_span, unmapped, quantifier="every"):
        first = text.split(" hunts")[0].split(" in the marsh")[0]                 # "Every heron" / "No heron"
        return V.inspect(reply([{"t": "range", "id": "q1", "class": "heron", "quantifier": quantifier, "predicate": "hunt", "span": first},
                                {"t": "activity", "id": "v1", "verb": "hunt", "actor": "@q1", "tense": "present", "span": verb_span},
                                {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": rule_span}], unmapped),
                         CATALOG, text=text)

    def weavers(self, text, bulletin):
        return V.inspect(reply([{"t": "range", "id": "q1", "class": "weaver", "quantifier": "every", "span": "Every weaver"},
                                bulletin,
                                {"t": "activity", "id": "v1", "verb": "read", "actor": "@q1", "patient": "@x1", "tense": "past", "span": text.rstrip(".")},
                                {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": text.rstrip(".")}],
                               [{"span": "March", "code": "G00"}]), CATALOG, text=text)

    def kettle(self, text, kettle, unmapped):
        return V.inspect(reply([self.TEODOR, kettle,
                                {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past",
                                 "span": "Teodor did not mend " + kettle["span"]},
                                {"t": "negation", "id": "s1", "over": ["@v1"], "span": "did not"}], unmapped), CATALOG, text=text)

    def found(self, res):
        return [(f["kind"], f["instance"]) for f in res["findings"]]

    def test_a_statement_over_a_class_beside_an_unmapped_part_of_its_clause_is_listed(self):
        text = "Every unstamped ledger from Aldmoor is void."
        res = self.ledgers(text, self.GAP, ["Every unstamped ledger", "is void"])
        self.assertEqual((res["status"], kinds(res)), ("ok", ["rule-part-unmapped"]))        # the record stands
        self.assertIn("rule-part-unmapped", V.ADVISORY_LINTS)
        self.assertIn("class-statement k1 is kept while «from Aldmoor» (G00)", res["findings"][0]["detail"])
        self.assertIn("if that part narrows its class or its condition,", res["findings"][0]["detail"])
        self.assertEqual(kinds(self.ledgers(text, self.GAP, text.rstrip("."))), ["rule-part-unmapped"])
        # a rule over a range; and the clause takes in the instances the rule lists, where its own span stops short
        self.assertEqual(self.found(self.herons("Every heron in the marsh hunts.", ["Every heron", "hunts"], "hunts", self.MARSH)),
                         [("rule-part-unmapped", "r1")])
        self.assertEqual(self.found(self.herons("Every heron hunts in the marsh.", "Every heron", "hunts in the marsh", self.MARSH)),
                         [("rule-part-unmapped", "r1")])
        # a conditional: a part left out of its condition widens it
        names = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"}, {"t": "named-entity", "id": "n2", "name": "Lamine", "span": "Lamine"}]
        cond = names + [{"t": "motion", "id": "m1", "verb": "arrive", "mover": "@n1", "tense": "present", "span": "Yusra arrives"},
                        {"t": "motion", "id": "m2", "verb": "leave", "mover": "@n2", "tense": "present", "span": "Lamine leaves"},
                        {"t": "conditional", "id": "r1", "condition": ["@m1"], "over": ["@m2"], "span": ["If Yusra arrives", "Lamine leaves"]}]
        res = V.inspect(reply(cond, [{"span": "before noon", "code": "G00"}]), CATALOG, text="If Yusra arrives before noon, Lamine leaves.")
        self.assertEqual(self.found(res), [("rule-part-unmapped", "r1")])
        # a conditional about particular things: its rule holds no variable
        cellar = [{"t": "witness", "id": "x1", "class": "cellar", "definite": True, "span": "The cellar"},
                  {"t": "witness", "id": "x2", "class": "hatch", "definite": True, "span": "the hatch"},
                  {"t": "copular", "id": "c1", "subject": "@x1", "predicate": "damp", "form": "adjective", "tense": "present", "span": "The cellar is damp"},
                  {"t": "copular", "id": "c2", "subject": "@x2", "predicate": "open", "form": "adjective", "tense": "present", "span": ["the hatch is", "open"]},
                  {"t": "conditional", "id": "r1", "condition": ["@c2"], "over": ["@c1"], "word": "when", "span": "The cellar is damp when the hatch is half open"}]
        res = V.inspect(reply(cellar, [{"span": "half", "code": "G02"}]), CATALOG, text="The cellar is damp when the hatch is half open.")
        self.assertEqual(self.found(res), [("rule-part-unmapped", "r1")])
        # a rule that a hedge holds: the hedge states it
        hedged = [{"t": "range", "id": "q1", "class": "heron", "span": "Herons"},
                  {"t": "activity", "id": "v1", "verb": "hunt", "actor": "@q1", "tense": "present", "span": ["Herons", "hunt"]},
                  {"t": "generic", "id": "r1", "ranges": ["@q1"], "over": ["@v1"], "span": ["Herons", "hunt"]},
                  {"t": "hedge", "id": "s1", "over": ["@r1"], "word": "probably", "span": "probably"}]
        res = V.inspect(reply(hedged, self.MARSH), CATALOG, text="Herons in the marsh probably hunt.")
        self.assertEqual(self.found(res), [("rule-part-unmapped", "s1")])
        # what is said of a class as a whole; a degree word narrows nothing — only a reader can tell, so it is listed
        common = V.inspect(reply([{"t": "class-property", "id": "k1", "subject": "cormorant", "property": "common", "tense": "present",
                                   "span": "Cormorants are very common"}], [{"span": "very", "code": "G02"}]), CATALOG, text="Cormorants are very common.")
        self.assertEqual(self.found(common), [("rule-part-unmapped", "k1")])
        # a word on a noun that is no particular thing, inside the rule
        self.assertEqual(self.found(self.weavers("Every weaver read a March bulletin.",
                                                 {"t": "witness", "id": "x1", "class": "bulletin", "span": "a March bulletin"})),
                         [("rule-part-unmapped", "r1")])

    def test_a_rule_that_denies_takes_a_part_beside_its_clause_too(self):
        """Under every, a part that only follows the clause can only weaken the rule; under no, few or rarely any part
        that narrows the claim makes it stronger."""
        every = self.herons("Every heron hunts in the marsh.", "Every heron hunts", "hunts", self.MARSH)
        self.assertEqual(kinds(every), [])
        none = self.herons("No heron hunts in the marsh.", "No heron hunts", ["No heron", "hunts"], self.MARSH, quantifier="no")
        self.assertEqual(self.found(none), [("rule-part-unmapped", "r1")])
        self.assertIn("generic r1, stated at a strength below 0.5 (no, few, rarely), is kept while «in the marsh» (G00)", none["findings"][0]["detail"])
        self.assertIn("if that part narrows the claim,", none["findings"][0]["detail"])

    def test_a_denial_beside_an_unmapped_part_of_its_clause_is_listed(self):
        tongs = self.kettle("Teodor did not mend a kettle with tongs.", {"t": "witness", "id": "x1", "class": "kettle", "span": "a kettle"},
                            [{"span": "with tongs", "code": "G00"}])
        self.assertEqual((tongs["status"], self.found(tongs)), ("ok", [("denial-part-unmapped", "s1")]))       # a phrase after the clause
        self.assertIn("denial-part-unmapped", V.ADVISORY_LINTS)
        self.assertIn("negation s1, a denial, is kept while «with tongs» (G00)", tongs["findings"][0]["detail"])
        self.assertIn("if that part narrows what is denied,", tongs["findings"][0]["detail"])
        copper = self.kettle("Teodor did not mend a copper kettle.", {"t": "witness", "id": "x1", "class": "kettle", "span": "a copper kettle"},
                             [{"span": "copper", "code": "G00"}])
        self.assertEqual(self.found(copper), [("denial-part-unmapped", "s1")])               # a word on a noun that is no particular thing
        # a denial under another scope: the scope states it, and its clause is what the denial holds
        early = V.inspect(reply([self.LAMINE, {"t": "motion", "id": "e1", "verb": "leave", "mover": "@n1", "tense": "past", "span": ["Lamine", "leave"]},
                                 {"t": "negation", "id": "s1", "over": ["@e1"], "span": "did not"},
                                 {"t": "hedge", "id": "s2", "over": ["@s1"], "word": "probably", "span": "probably"}],
                                [{"span": "early", "code": "G00"}]), CATALOG, text="Lamine probably did not leave early.")
        self.assertEqual(self.found(early), [("denial-part-unmapped", "s2")])
        # a denial by its strength
        dawn = V.inspect(reply([self.LAMINE, {"t": "activity", "id": "v1", "verb": "sing", "actor": "@n1", "tense": "present", "span": ["Lamine", "sing"]},
                                {"t": "hedge", "id": "s1", "over": ["@v1"], "word": "unlikely", "span": "is unlikely to"}],
                               [{"span": "at dawn", "code": "G00"}]), CATALOG, text="Lamine is unlikely to sing at dawn.")
        self.assertEqual(self.found(dawn), [("denial-part-unmapped", "s1")])
        # a prohibition
        weir = V.inspect(reply([{"t": "activity", "id": "v1", "verb": "whistle", "tense": "present", "span": "Whistling"},
                                {"t": "norm", "id": "s1", "over": ["@v1"], "kind": "prohibition", "word": "forbidden", "span": "is forbidden"}],
                               [{"span": "near the weir", "code": "G00"}]), CATALOG, text="Whistling is forbidden near the weir.")
        self.assertEqual(self.found(weir), [("denial-part-unmapped", "s1")])

    def test_what_narrows_no_claim_what_lies_outside_and_what_is_about_particular_things_is_not(self):
        outside = self.ledgers("Every unstamped ledger is void, the clerk said.", [{"span": "the clerk said", "code": "G00"}], "Every unstamped ledger is void")
        self.assertEqual(kinds(outside), [])                                                 # another clause of the sentence
        layout = self.ledgers("Every unstamped ledger (2) is void.", [{"span": "(2)", "code": "G13"}], ["Every unstamped ledger", "is void"])
        self.assertEqual(kinds(layout), [])                                                  # a note's layout states nothing
        said = self.ledgers("Every unstamped ledger (LEJ-er) is void.", [{"span": "(LEJ-er)", "code": "G03"}], ["Every unstamped ledger", "is void"])
        self.assertEqual(kinds(said), [])                                                    # nor does a pronunciation
        # a word inside the phrase of a particular thing is reported by itself (the instructions' own exception)
        self.assertEqual(kinds(self.weavers("Every weaver read the March bulletin.",
                                            {"t": "witness", "id": "x1", "class": "bulletin", "definite": True, "span": "the March bulletin"})), [])
        the = self.kettle("Teodor did not mend the copper kettle.", {"t": "witness", "id": "x1", "class": "kettle", "definite": True, "span": "the copper kettle"},
                          [{"span": "copper", "code": "G00"}])
        self.assertEqual(kinds(the), [])
        sadly = self.kettle("Teodor did not mend a kettle, sadly.", {"t": "witness", "id": "x1", "class": "kettle", "span": "a kettle"},
                            [{"span": "sadly", "code": "G02"}])
        self.assertEqual(kinds(sadly), [])                                                   # set off from the clause: more than a space between
        kite = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
                {"t": "witness", "id": "x1", "class": "kite", "props": ["old"], "span": "a very old kite"},
                {"t": "activity", "id": "e1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Yusra mended a very old kite"}]
        thing = V.inspect(reply(kite, [{"span": "very", "code": "G02"}]), CATALOG, text="Yusra mended a very old kite.")
        self.assertEqual(kinds(thing), [])                                                   # a statement about one thing is no rule,
        self.assertTrue(any(r["term"][0] == "Implication" for r in thing["records"]))        # … whatever the emitter derives beside it
        self.assertEqual(V.rule_statements(thing["records"], thing["instances"], CATALOG), {})
        clerks = [{"t": "group", "id": "g1", "class": "clerk", "quantity": "several", "span": "Several clerks"},
                  {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@g1", "tense": "past", "span": ["Several clerks", "laughed"]},
                  {"t": "distribution", "id": "d1", "group": "@g1", "over": ["@v1"], "span": "Several clerks from Aldmoor laughed"}]
        group = V.inspect(reply(clerks, self.GAP), CATALOG, text="Several clerks from Aldmoor laughed.")
        self.assertEqual(kinds(group), [])                                                   # a rule over the members of ONE group: a particular thing
        miller = [{"t": "witness", "id": "x1", "class": "miller", "former": True, "span": "A former miller"},
                  {"t": "activity", "id": "v1", "verb": "laugh", "actor": "@x1", "tense": "past", "span": ["A former miller", "laughed"]}]
        former = V.inspect(reply(miller, self.GAP), CATALOG, text="A former miller from Aldmoor laughed.")
        self.assertEqual(kinds(former), [])                                                  # "former" denies a class, not a clause
        self.assertTrue(any(r["term"][0] == "Not" for r in former["records"]))
        self.assertEqual(V.denial_statements(former["records"], former["instances"], CATALOG), {})
        no_text = V.inspect(reply([{"t": "class-statement", "id": "k1", "subject": "ledger", "predicate": "void", "form": "adjective", "definitional": False,
                                    "tense": "present", "span": "Ledgers are void"}], self.GAP), CATALOG)
        self.assertEqual(kinds(no_text), [])                                                 # with no text no span is placed

    def test_a_sentence_of_a_text_carries_them_too(self):
        from tmpl import blocks as B
        k = {"t": "class-statement", "id": "k1", "subject": "ledger", "subject_props": ["unstamped"], "predicate": "void", "form": "adjective",
             "definitional": False, "quantifier": "every", "tense": "present", "span": ["Every unstamped ledger", "is void"]}
        deny = [self.TEODOR, {"t": "witness", "id": "x1", "class": "kettle", "span": "a kettle"},
                {"t": "activity", "id": "v1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past", "span": "Teodor did not mend a kettle"},
                {"t": "negation", "id": "s1", "over": ["@v1"], "span": "did not"}]
        recs = B.block_records([{"k": 1, "text": "Every unstamped ledger from Aldmoor is void.", "instances": B.qualify([k], 1), "unmapped": self.GAP},
                                {"k": 2, "text": "Teodor did not mend a kettle with tongs.", "instances": B.qualify(deny, 2),
                                 "unmapped": [{"span": "with tongs", "code": "G00"}]}], CATALOG)
        self.assertEqual([[f["kind"] for f in r["findings"]] for r in recs], [["rule-part-unmapped"], ["denial-part-unmapped"]])
        self.assertEqual([r["status"] for r in recs], ["ok", "ok"])


class SpanTests(unittest.TestCase):
    """Span lints run only when the text is supplied; the live example's spans are verbatim."""

    def test_no_text_no_span_lints(self):
        insts = copy.deepcopy(EXAMPLE["instances"])
        del insts[0]["span"]
        self.assertEqual(kinds(V.inspect(reply(insts), CATALOG)), [])

    def test_live_example_spans_are_verbatim(self):
        res = V.inspect(reply(copy.deepcopy(EXAMPLE["instances"])), CATALOG, text=EXAMPLE["text"])
        self.assertEqual(res["status"], "ok")
        self.assertEqual(kinds(res), [])

    def test_missing_malformed_and_non_verbatim(self):
        insts = copy.deepcopy(EXAMPLE["instances"])
        del insts[0]["span"]
        insts[1]["span"] = 42
        insts[2]["span"] = ["a flask", "the moon"]
        res = V.inspect(reply(insts), CATALOG, text=EXAMPLE["text"])
        self.assertEqual(res["status"], "ok")                       # spans never stop the record
        self.assertEqual(kinds(res), ["span-malformed", "span-missing", "span-not-verbatim"])
        self.assertIsNotNone(res["statements"])

    def test_verbatim_tolerates_whitespace_and_curly_apostrophes(self):
        self.assertTrue(CAT.span_in_text("Yusra’s  quilt", "Yusra's quilt"))
        self.assertFalse(CAT.span_in_text("", "Yusra's quilt"))

    def test_catalog_check_insists_on_shown_spans(self):
        t = copy.deepcopy(CATALOG["transfer"])
        del t["examples"]["shown"][0]["instances"][0]["span"]
        t["examples"]["shown"][0]["instances"][1]["span"] = "not in the text"
        problems = CAT.check_template(t, "/anywhere/transfer.yaml")
        self.assertTrue(any("has no span" in p for p in problems), problems)
        self.assertTrue(any("is not verbatim" in p for p in problems), problems)


class TypecheckTests(unittest.TestCase):
    def test_live_example_validates_clean(self):
        res = V.validate(reply(EXAMPLE["instances"]), CATALOG)
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["typecheck"], "ran")
        self.assertEqual(res["findings"], [])
        self.assertIn("C9 8/8", V.summary(res))

    def test_ill_typed_emission_is_reported(self):
        records = [{"statements": ["(: s1 (Agent sk_teodor_1 sk_give_1) (STV 1.0 0.99))"],
                    "declarations": ["(: sk_teodor_1 Entity)", "(: sk_teodor_1 Instance)", "(: sk_give_1 Event)", "(: sk_give_1 Instance)"]},
                   {"statements": ["(: s1 (Agent sk_give_1 sk_teodor_1) (STV 1.0 0.99))"],
                    "declarations": ["(: sk_teodor_1 Entity)", "(: sk_teodor_1 Instance)", "(: sk_give_1 Event)", "(: sk_give_1 Instance)"]}]
        typed = V.typecheck_records(records)
        self.assertEqual(sorted(typed), [0])
        self.assertEqual(typed[0][0]["kind"], "type")


FAKE_REPLY = {"id": "item", "instances": EXAMPLE["instances"], "unmapped": [], "issues": []}


def load_script():
    spec = importlib.util.spec_from_file_location("semantic_parse_under_test", os.path.join(REPO, "semantic-parse.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ScriptTests(unittest.TestCase):
    def run_script(self, reply_obj, *argv, text=None):
        mod = load_script()

        class Fake:
            name = "google"
            default_model = "fake-1"

            def __init__(self, args):
                pass

            def complete(self, system, user, model):
                r = mod.Reply(json.dumps(reply_obj), {"input": 1, "output": 1, "thinking": None, "total": 2}, {})
                return r

        mod.PROVIDERS["google"] = Fake
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = mod.main([text or EXAMPLE["text"], *argv])
        return rc, out.getvalue(), err.getvalue()

    def test_valid_reply_is_validated_and_recorded(self):
        with tempfile.TemporaryDirectory() as d:
            rec_path = os.path.join(d, "run.json")
            rc, out, err = self.run_script(FAKE_REPLY, "--out", rec_path, "--atoms")
            self.assertEqual(rc, 0, err)
            self.assertIn("validation ok · 8 statements", err)
            self.assertIn("; statements", out)
            self.assertIn("(Agent sk_give_1 sk_pieter_1)", out)
            with open(rec_path, encoding="utf-8") as fh:
                rec = json.load(fh)
            self.assertEqual(rec["validation"]["status"], "ok")
            self.assertEqual(len(rec["validation"]["statements"]), 8)
            self.assertEqual(rec["validation"]["findings"], [])

    def test_a_finding_that_only_advises_is_printed_and_the_command_succeeds(self):
        """An advisory finding (``validate.ADVISORY_LINTS``) goes to stderr and leaves the exit status 0; any other
        finding makes it 3."""
        yusra = {"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"}
        kite = {"t": "witness", "id": "x1", "class": "kite", "definite": True, "span": "the kite"}
        mend = {"t": "activity", "id": "e1", "verb": "mend", "actor": "@n1", "patient": "@x1", "tense": "past",
                "span": "Yusra mended the kite"}
        text = "Yusra mended the kite hastily."
        rc, _out, err = self.run_script(reply([yusra, kite, mend]), text=text)
        self.assertEqual(rc, 0, err)
        self.assertIn("- content-unaccounted: 'hastily'", err)
        stray = {"t": "witness", "id": "x2", "class": "ladder", "span": "the kite"}        # a witness nothing mentions
        rc, _out, err = self.run_script(reply([yusra, kite, mend, stray]), text=text)
        self.assertEqual(rc, 3, err)
        self.assertIn("- content-unaccounted: 'hastily'", err)

    def test_statements_only_prints_the_chainer_input_alone(self):
        rc, out, err = self.run_script(FAKE_REPLY, "--statements-only")
        self.assertEqual(rc, 0, err)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 8)
        self.assertTrue(all(l.startswith("(: ") and l.endswith(")") for l in lines), lines)
        self.assertIn("(Agent sk_give_1 sk_pieter_1)", out)
        self.assertNotIn("{", out)                                   # no JSON reply on stdout
        self.assertNotIn("; declarations", out)
        self.assertIn("validation ok", err)                          # the summary still goes to stderr
        with self.assertRaises(SystemExit):                          # it needs the validator
            with contextlib.redirect_stderr(io.StringIO()):
                load_script().main(["x", "--statements-only", "--no-validate"])

    def test_findings_give_exit_3_and_no_validate_skips(self):
        bad = copy.deepcopy(FAKE_REPLY)
        del bad["instances"][3]["tense"]
        rc, out, err = self.run_script(bad)
        self.assertEqual(rc, 3)
        self.assertIn("validation malformed", err)
        self.assertIn("missing required slot tense", err)
        rc, out, err = self.run_script(bad, "--no-validate")
        self.assertEqual(rc, 0)
        self.assertNotIn("validation", err)


class ALinkThatRevises(unittest.TestCase):
    """A text of two sentences in one item: the links as data (``revisions``) and the two findings."""
    SOLD = [{"t": "named-entity", "id": "n1", "name": "Lamine", "span": "Lamine"},
            {"t": "witness", "id": "x1", "class": "quilt", "definite": True, "span": "the quilt"},
            {"t": "transfer", "id": "e1", "verb": "sell", "giver": "@n1", "object": "@x1", "tense": "past", "span": "Lamine sold the quilt"}]
    TEXT = "Lamine sold the quilt. That is false."

    def link(self, **kw):
        return {"t": "revision", "id": "v1", "kind": "denies", "target": ["@e1"], "certainty": "certain", "span": "That is false", **kw}

    def test_a_certain_link_is_applied_and_no_finding(self):
        res = V.inspect({"instances": self.SOLD + [self.link()]}, CATALOG, text=self.TEXT)
        self.assertEqual((res["status"], res["findings"]), ("ok", []))
        self.assertEqual(res["revisions"], [{"id": "v1", "kind": "denies", "certainty": "certain", "target": ["e1"], "by": [],
                                             "applied": True, "stated": ["v1_not"]}])
        self.assertEqual(V.inspect({"instances": self.SOLD}, CATALOG)["revisions"], [])

    def test_an_open_link_is_an_advisory_finding(self):
        res = V.inspect({"instances": self.SOLD + [self.link(certainty="unsure")]}, CATALOG, text=self.TEXT)
        self.assertEqual([f["kind"] for f in res["findings"]], ["revision-open"])
        self.assertIn("revision-open", V.ADVISORY_LINTS)
        self.assertEqual((res["revisions"][0]["applied"], res["revisions"][0]["stated"]), (False, []))
        self.assertIn("(: e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", res["statements"])

    def test_a_link_to_a_claim_something_else_holds_is_a_finding_that_counts(self):
        hedged = self.SOLD + [{"t": "hedge", "id": "s1", "over": ["@e1"], "word": "probably", "span": "Lamine sold the quilt"}]
        res = V.inspect({"instances": hedged + [self.link()]}, CATALOG, text=self.TEXT)
        self.assertEqual([f["kind"] for f in res["findings"]], ["revision-not-applied"])
        self.assertNotIn("revision-not-applied", V.ADVISORY_LINTS)
        self.assertIn("hedge s1 holds it", res["findings"][0]["detail"])
        self.assertEqual(res["revisions"][0]["reason"], "@e1: hedge s1 holds it")

    def test_a_link_to_a_claim_already_taken_back_is_an_advisory_finding(self):
        lent = [{"t": "mention", "id": "m1", "word": "he", "span": "he"},
                {"t": "coref", "id": "c1", "mention": "@m1", "antecedent": "@n1", "certainty": "certain", "span": ["Lamine", "he"]},
                {"t": "mention", "id": "m2", "word": "it", "span": "it"},
                {"t": "coref", "id": "c2", "mention": "@m2", "antecedent": "@x1", "certainty": "certain", "span": ["the quilt", "it"]},
                {"t": "transfer", "id": "e2", "verb": "lend", "giver": "@m1", "object": "@m2", "tense": "past", "span": "he lent it"}]
        again = {"t": "revision", "id": "v2", "kind": "replaces", "target": ["@e1"], "by": ["@e2"], "certainty": "certain", "span": "In fact"}
        res = V.inspect({"instances": self.SOLD + [self.link()] + lent + [again]}, CATALOG, text=self.TEXT + " In fact he lent it.")
        self.assertEqual((res["status"], [f["kind"] for f in res["findings"]]), ("ok", ["revision-already-taken"]))
        self.assertIn("revision-already-taken", V.ADVISORY_LINTS)
        self.assertIn("revision v1 has taken it back already", res["findings"][0]["detail"])
        self.assertEqual(res["revisions"][1], {
            "id": "v2", "kind": "replaces", "certainty": "certain", "target": ["e1"], "by": ["e2"], "applied": False,
            "stated": ["e2_member", "e2_agent", "e2_theme", "e2_past"],
            "reason": "@e1: revision v1 has taken it back already and put nothing in its place", "already": ["v1"]})
        self.assertTrue(any(st.startswith("(: v1_not (Not ") for st in res["statements"]))      # the denial stands …
        self.assertIn("(: e2_member (Member sk_lend_1 lend) (STV 1.0 0.99))", res["statements"])   # … beside what holds instead
        # a second bare denial of the claim still counts: nothing says that it did not mean the denial itself
        res = V.inspect({"instances": self.SOLD + [self.link(), self.link(id="v2")]}, CATALOG)
        self.assertEqual([f["kind"] for f in res["findings"]], ["revision-not-applied"])
        self.assertNotIn("already", res["revisions"][1])

    def test_a_link_that_a_later_one_took_back_says_so_and_is_no_finding(self):
        back = {"t": "revision", "id": "v2", "kind": "withdraws", "target": ["@v1"], "certainty": "certain", "span": "Forget that"}
        res = V.inspect({"instances": self.SOLD + [self.link(), back]}, CATALOG, text=self.TEXT + " Forget that.")
        self.assertEqual((res["status"], res["findings"]), ("ok", []))
        self.assertEqual(res["revisions"], [
            {"id": "v1", "kind": "denies", "certainty": "certain", "target": ["e1"], "by": [], "applied": False, "stated": [],
             "reason": "@v2 took it back: what it had taken back stands again"},
            {"id": "v2", "kind": "withdraws", "certainty": "certain", "target": ["v1"], "by": [], "applied": True, "stated": [],
             "undoes": ["v1"]}])
        self.assertIn("(: e1_member (Member sk_sell_1 sell) (STV 1.0 0.99))", res["statements"])
        # a denial that names a link which writes nothing is a finding that counts, and no statement
        deny = {"t": "revision", "id": "v2", "kind": "denies", "target": ["@v1"], "certainty": "certain", "span": "That is not so"}
        res = V.inspect({"instances": self.SOLD + [self.link(kind="withdraws", span="Forget that"), deny]}, CATALOG,
                        text="Lamine sold the quilt. Forget that. That is not so.")
        self.assertEqual([f["kind"] for f in res["findings"]], ["revision-not-applied"])
        self.assertFalse(any("(And)" in st for st in res["statements"]))


if __name__ == "__main__":
    unittest.main(verbosity=1)
