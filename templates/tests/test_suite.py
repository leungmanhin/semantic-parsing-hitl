"""Tests for the suite runner (tmpl/suite.py).

* the label-independent comparison: relabelled and reordered instances are the same emission;
  a changed slot value is not, and the diff names the leaf and its kind; two witnesses of one
  stem with swapped roles are shape-equal but not the same;
* the catalog-wide checks on the real catalog (no findings, the pending targets listed) and on
  doctored catalogs (unclaimed, claim-conflict, overlap, held-out leak, stale gap, unknown code);
* scoring: every outcome class from synthetic parser replies;
* collect + score end to end against a fake parse script (no LLM): resumable, all pass, the
  report and the scores file are written.

Run from ``templates/``: ``python tests/test_suite.py``
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import catalog as CAT, emit as E, suite as S, typecheck as T  # noqa: E402

CATALOG = CAT.load()
HEADS = T.load_substrate()["heads"]


def case(tid, section, text):
    return next(c for c in S.cases_of(CATALOG, tid, (section,)) if c["text"] == text)


def pending_targets(catalog=CATALOG) -> set:
    """The abstain targets no template covers yet, derived from the catalog itself."""
    out = set()
    for t in catalog.values():
        for section in ("shown", "held_out"):
            for ex in (t.get("examples") or {}).get(section) or []:
                target = (ex.get("expected") or {}).get("template")
                if ex.get("category") == "abstain" and target and target not in catalog:
                    out.add(target)
    return out


def units(instances, catalog=CATALOG):
    return S.units_of(E.emit({"id": "u", "instances": instances}, catalog)["statements"])


def reply(instances=None, unmapped=None, issues=None):
    return {"response": {"id": "x", "instances": instances or [], "unmapped": unmapped or [], "issues": issues or []},
            "usage": {"input": 10, "output": 5, "thinking": None, "total": 15}, "run": 1, "model": "fake", "effort": "low"}


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.neg = case("transfer", "held_out", "Lamine did not hand Teodor an envelope.")

    def test_relabelled_and_reordered_instances_are_the_same(self):
        relabel = {"n1": "a", "n2": "b", "x1": "w", "e1": "ev", "s1": "sc"}

        def rl(v):
            if isinstance(v, list):
                return [rl(x) for x in v]
            return "@" + relabel[v[1:]] if isinstance(v, str) and v.startswith("@") else v

        insts = [{k: (relabel[v] if k == "id" else rl(v)) for k, v in r.items()} for r in self.neg["instances"]]
        insts = [insts[2], insts[1], insts[0], insts[4], insts[3]]
        self.assertTrue(S.same(units(self.neg["instances"]), units(insts)))

    def test_changed_slot_is_not_the_same_and_the_diff_names_it(self):
        insts = copy.deepcopy(self.neg["instances"])
        insts[3]["tense"] = "present"
        a, b = units(self.neg["instances"]), units(insts)
        self.assertFalse(S.same(a, b))
        d = S.diff(a, b, HEADS)
        self.assertEqual(d["only_expected"], ["Not/And/(Past sk_hand_*)"])
        self.assertEqual(d["only_parse"], [])
        self.assertEqual(d["kinds"], ["temporal"])
        self.assertFalse(d["shape"])

    def test_swapped_witness_identity_is_shape_equal_but_not_the_same(self):
        a = [{"t": "witness", "id": "x1", "class": "clerk"}, {"t": "witness", "id": "x2", "class": "clerk", "definite": True},
             {"t": "transfer", "id": "e1", "verb": "hand", "giver": "@x1", "recipient": "@x2", "object": "@x1", "tense": "past"}]
        b = copy.deepcopy(a)
        b[2]["object"] = "@x2"
        ua, ub = units(a), units(b)
        self.assertFalse(S.same(ua, ub))
        self.assertTrue(S.diff(ua, ub, HEADS)["shape"])

    def test_different_stems_never_unify(self):
        a = [{"t": "witness", "id": "x1", "class": "quilt"}]
        b = [{"t": "witness", "id": "x1", "class": "thermos"}]
        self.assertFalse(S.same(units(a), units(b)))


class CheckTests(unittest.TestCase):
    def test_real_catalog_has_no_findings_and_lists_pending_targets(self):
        checks = S.catalog_checks(CATALOG)
        self.assertEqual(checks["findings"], [])
        expected = pending_targets()
        self.assertEqual(set(checks["pending"]), expected)       # empty once every target is claimed
        self.assertGreater(checks["examples"], 10)

    def test_unknown_trigger_key_or_section_is_refused(self):
        """Text under a trigger key or a section the prompt does not render would never reach the parser."""
        t = copy.deepcopy(CATALOG["perception"])
        self.assertEqual(CAT.check_template(t, "catalog/perception.yaml"), [])
        t["trigger"]["event_note"] = "a rule the prompt would never show"
        t["remarks"] = "a misspelt section"
        problems = CAT.check_template(t, "catalog/perception.yaml")
        self.assertTrue(any(p.startswith("trigger: unknown key 'event_note'") for p in problems), problems)
        self.assertIn("unknown section 'remarks'", problems)

    def test_a_held_out_sentence_in_the_prompt_is_a_prompt_quote(self):
        """A test sentence the parser has seen is no test: the whole sentence, or five words of it, in the prompt."""
        general = CAT.load_general()
        whole = case("transfer", "held_out", "Lamine handed Teodor an envelope.")["text"]
        part = case("transfer", "held_out", "Lamine did not hand Teodor an envelope.")["text"]
        cat = copy.deepcopy(CATALOG)
        cat["copular"]["trigger"]["construction"] += f" For instance: {whole} Or one that did not hand Teodor an envelope."
        found = {(q["template"], q["text"]): q["detail"] for q in S.prompt_quotes(cat, general)}
        self.assertEqual(found.get(("transfer", whole)), "the whole sentence is in the rendered prompt")
        self.assertRegex(found.get(("transfer", part), ""), r"^«(\S+ ){4}\S+» is in the rendered prompt$")   # a five-word run

    PHRASE_TEXT = "Zed quibbled the zither at dusk."

    def _with_phrase(self, expected, in_prompt):
        """A doctored catalog: transfer abstains on a sentence of words no template uses, and the copular trigger holds
        ``in_prompt``."""
        cat = copy.deepcopy(CATALOG)
        cat["transfer"]["examples"]["held_out"].append({"category": "abstain", "text": self.PHRASE_TEXT, "expected": expected})
        cat["copular"]["trigger"]["construction"] += f" Not, for instance, one who {in_prompt}."
        return cat

    def _phrases(self, cat):
        return [(p["template"], p["phrase"]) for p in S.prompt_phrases(cat, CAT.load_general())["found"] if p["text"] == self.PHRASE_TEXT]

    def test_what_a_case_tests_by_its_wording(self):
        """An abstain case tests the span it expects — its whole sentence when it names none; a firing case tests the
        spans it expects reported as unmapped, and nothing else by its wording."""
        gap = {"category": "abstain", "text": self.PHRASE_TEXT, "expected": {"abstain": True, "gap": "G00", "span": "quibbled the zither"}}
        other = {"category": "abstain", "text": self.PHRASE_TEXT, "expected": {"abstain": True, "template": "activity"}}
        firing = {"category": "positive", "text": self.PHRASE_TEXT, "instances": [], "unmapped": [{"span": "at dusk", "code": "G02"}]}
        self.assertEqual(S.tested_phrases(gap), ["quibbled the zither"])
        self.assertEqual(S.tested_phrases(other), [self.PHRASE_TEXT])
        self.assertEqual(S.tested_phrases(firing), ["at dusk"])
        self.assertEqual(S.tested_phrases({**firing, "unmapped": []}), [])
        held = [c for tid in CATALOG for c in S.cases_of(CATALOG, tid, ("held_out",))]
        self.assertTrue(all(len(S.tested_phrases(c)) == 1 for c in held if c["category"] == "abstain"))
        self.assertEqual(S.prompt_phrases(CATALOG, CAT.load_general())["spans"], sum(len(S.tested_phrases(c)) for c in held))

    def test_a_tested_phrase_in_the_prompt_is_found(self):
        """What a case tests is not in the prompt, not even in another sentence: a run of its span that the prompt holds
        is found, with the heading it stands under — every such run once, the longest ones, two content words or more."""
        span = {"abstain": True, "gap": "G00", "span": "quibbled the zither"}
        whole = {"abstain": True, "template": "activity"}
        cat = self._with_phrase(span, "quibbled the zither")
        self.assertEqual(self._phrases(cat), [("transfer", "quibbled the zither")])
        found = next(p for p in S.prompt_phrases(cat, CAT.load_general())["found"] if p["text"] == self.PHRASE_TEXT)
        self.assertTrue(found["where"].startswith("copular"), found)
        self.assertEqual(self._phrases(self._with_phrase(span, "zither at dusk")), [])              # outside the span
        self.assertEqual(self._phrases(self._with_phrase(span, "the zither")), [])                  # one content word
        self.assertEqual(self._phrases(self._with_phrase(whole, "zither at dusk")), [("transfer", "zither at dusk")])   # no span: the sentence
        self.assertEqual(self._phrases(self._with_phrase(whole, "Zed quibbled, and the zither at dusk")),
                         [("transfer", "zed quibbled"), ("transfer", "the zither at dusk")])        # two runs; none inside another
        self.assertEqual(self._phrases(self._with_phrase(whole, "Zed never quibbled")), [])
        unmapped = copy.deepcopy(CATALOG)
        firing = next(c for c in unmapped["transfer"]["examples"]["held_out"] if c["category"] == "positive")
        firing.setdefault("unmapped", []).append({"span": "quibbled the zither", "code": "G00"})
        unmapped["copular"]["trigger"]["construction"] += " Not, for instance, one who quibbled the zither."
        self.assertIn(("transfer", firing["text"], "quibbled the zither"),
                      [(p["template"], p["text"], p["phrase"]) for p in S.prompt_phrases(unmapped, CAT.load_general())["found"]])

    def test_a_found_phrase_is_a_finding_unless_it_is_recorded(self):
        """The check fails on a case whose tested phrase is in the prompt and that the recorded list does not hold; a
        recorded one is counted by its status; an entry that is no longer found is listed, to be taken out."""
        general = CAT.load_general()
        cat = self._with_phrase({"abstain": True, "gap": "G00", "span": "quibbled the zither"}, "quibbled the zither")
        entry = {"template": "transfer", "text": self.PHRASE_TEXT, "phrase": "quibbled the zither", "status": "reword"}
        real = S.catalog_checks(CATALOG, general, freshness=False)["phrases"]
        self.assertEqual(real["settled"], [])

        def new(checks):
            return [(f["template"], f["text"], f["detail"]) for f in checks["findings"] if f["kind"] == "prompt-phrase"]

        checks = S.catalog_checks(cat, general, freshness=False)
        self.assertEqual([f[:2] for f in new(checks)], [("transfer", self.PHRASE_TEXT)])
        self.assertRegex(new(checks)[0][2], r"^«quibbled the zither», of what this case tests, is in the rendered prompt \(under: copular .*\) — word the case differently$")
        self.assertEqual(checks["phrases"], {**real, "spans": real["spans"] + 1})
        recorded = S.catalog_checks(cat, general, freshness=False, known=S.known_phrases() + [entry])
        self.assertEqual(new(recorded), [])
        self.assertEqual(recorded["phrases"], {**real, "spans": real["spans"] + 1, "reword": real["reword"] + 1})
        accepted = S.catalog_checks(cat, general, freshness=False, known=S.known_phrases() + [{**entry, "status": "accepted", "why": "a marker"}])
        self.assertEqual((new(accepted), accepted["phrases"]["accepted"]), ([], real["accepted"] + 1))
        other = S.catalog_checks(cat, general, freshness=False, known=S.known_phrases() + [{**entry, "phrase": "the zither at"}])
        self.assertEqual(len(new(other)), 1)                                    # an entry holds for its own phrase
        gone = S.catalog_checks(CATALOG, general, freshness=False, known=S.known_phrases() + [entry])
        self.assertEqual((new(gone), gone["phrases"]["settled"]), ([], [{k: entry[k] for k in ("template", "text", "phrase")}]))
        self.assertIn(f"- recorded and no longer found, take the entry out of suite/prompt_phrases.json: transfer · \"{self.PHRASE_TEXT}\" «quibbled the zither»",
                      S._checks_lines(gone))
        line = next(l for l in S._checks_lines(recorded) if l.startswith("tested phrases:"))
        self.assertEqual(line, f"tested phrases: {real['spans'] + 1} held against the prompt — {real['reword'] + real['accepted'] + 1} recorded as "
                               f"standing in it (suite/prompt_phrases.json: {real['reword'] + 1} to word differently, {real['accepted']} accepted)")
        self.assertFalse(any(l.startswith("tested phrases:") for l in S._checks_lines({"examples": 3, "findings": [], "pending": {}, "shared": []})))

    def test_the_recorded_list_says_what_is_to_be_done_with_each_entry(self):
        """An entry is to be worded differently, or accepted with its reason; no entry twice; no file, no entry."""
        known = S.known_phrases()
        self.assertEqual(len({(e["template"], e["text"], e["phrase"]) for e in known}), len(known))
        self.assertTrue(all(e["template"] in CATALOG for e in known))
        self.assertEqual(S.known_phrases(os.path.join(tempfile.gettempdir(), "no-such-list.json")), [])
        entry = {"template": "transfer", "text": self.PHRASE_TEXT, "phrase": "quibbled the zither"}
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "prompt_phrases.json")
            for status, why, good in (("reword", None, True), ("accepted", "a marker", True), ("accepted", None, False),
                                      ("reword", "later", False), ("later", None, False), (None, None, False)):
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump({"known": [{**entry, **({"status": status} if status else {}), **({"why": why} if why else {})}]}, fh)
                if good:
                    self.assertEqual(S.known_phrases(path)[0]["status"], status)
                else:
                    with self.assertRaises(ValueError, msg=(status, why)):
                        S.known_phrases(path)

    MIRROR_TEXT = "Zed took the zither from Quill."

    def _with_mirror(self, claim_instances=None):
        """A doctored catalog: transfer abstains on a sentence to a fake template `mirror`,
        which claims it with `claim_instances` when given."""
        cat = copy.deepcopy(CATALOG)
        mirror = copy.deepcopy(cat["transfer"])
        mirror["id"] = "mirror"
        mirror["examples"] = {"shown": [], "held_out": []}
        cat["transfer"]["examples"]["held_out"].append(
            {"category": "abstain", "text": self.MIRROR_TEXT, "expected": {"abstain": True, "template": "mirror"}})
        if claim_instances:
            mirror["examples"]["held_out"].append({"category": "positive", "text": self.MIRROR_TEXT, "instances": claim_instances})
        cat["mirror"] = mirror
        return cat

    def test_existing_target_must_claim_the_sentence(self):
        kinds = [f["kind"] for f in S.catalog_checks(self._with_mirror(), freshness=False)["findings"]]
        self.assertEqual(kinds, ["unclaimed"])

    def test_claim_that_fires_the_abstaining_template_conflicts(self):
        insts = [{"t": "named-entity", "id": "n1", "name": "Zed"}, {"t": "witness", "id": "x1", "class": "zither", "definite": True},
                 {"t": "named-entity", "id": "n2", "name": "Quill"},
                 {"t": "transfer", "id": "e1", "verb": "take", "giver": "@n2", "recipient": "@n1", "object": "@x1", "tense": "past"}]
        kinds = [f["kind"] for f in S.catalog_checks(self._with_mirror(insts), freshness=False)["findings"]]
        self.assertEqual(kinds, ["never-fires", "claim-conflict"])     # the claim holds no instance of its own template either

    def test_a_firing_case_holds_its_own_template(self):
        """A positive, contrast, scoped or optional case passes only when its template fires: instances that hold
        none of it make a case no reply can pass. What the template leaves to another is an abstain case."""
        cat = copy.deepcopy(CATALOG)
        claim = case("copular", "held_out", "The ladder is crooked.")
        cat["transfer"]["examples"]["held_out"].append({"category": "contrast", "text": "The ladder is bent.", "instances": claim["instances"]})
        found = [f for f in S.catalog_checks(cat, freshness=False)["findings"]]
        self.assertEqual([f["kind"] for f in found], ["never-fires"])
        self.assertEqual((found[0]["template"], found[0]["text"]), ("transfer", "The ladder is bent."))
        self.assertIn("abstain", found[0]["detail"])

    def test_overlap_and_shared(self):
        pos = case("transfer", "held_out", "Lamine handed Teodor an envelope.")
        cat = copy.deepcopy(CATALOG)
        other = copy.deepcopy(cat["transfer"])
        other["id"] = "other"
        own = copy.deepcopy(pos["instances"])
        own[3]["t"] = "other"                                      # the copy's own instance: a firing case holds its template
        other["examples"] = {"shown": [], "held_out": [{"category": "positive", "text": pos["text"], "instances": own}]}
        cat["other"] = other
        checks = S.catalog_checks(cat, freshness=False)
        self.assertEqual([f["kind"] for f in checks["findings"]], [])
        self.assertIn(["other", "transfer"], [sh["templates"] for sh in checks["shared"]])   # beside the catalog's own compositions
        insts = copy.deepcopy(own)
        insts[3]["tense"] = "future"
        other["examples"]["held_out"][0]["instances"] = insts
        kinds = [f["kind"] for f in S.catalog_checks(cat, freshness=False)["findings"]]
        self.assertEqual(kinds, ["overlap"])

    def test_held_out_leak_stale_gap_and_unknown_code(self):
        cat = copy.deepcopy(CATALOG)
        shown0 = cat["transfer"]["examples"]["shown"][0]
        cat["witness"]["examples"]["held_out"].append({"category": "positive", "text": shown0["text"], "instances": shown0["instances"]})
        cat["transfer"]["examples"]["held_out"].append({"category": "abstain", "text": shown0["text"],
                                                        "expected": {"abstain": True, "gap": "G99", "span": "x"}})
        kinds = sorted(f["kind"] for f in S.catalog_checks(cat, freshness=False)["findings"])
        self.assertEqual(kinds, ["held-out-leak", "held-out-leak", "prompt-quote", "prompt-quote", "stale-gap",
                                 "unknown-gap-code"])   # both added examples leak, and a shown example is in the prompt


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.pos = case("transfer", "held_out", "Lamine handed Teodor an envelope.")
        # a case that expects a gap code, whatever the catalog comes to say of its sentence
        self.abst_gap = dict(case("transfer", "held_out", "Lamine paid Yusra a visit."),
                             expected={"abstain": True, "gap": "G00", "span": "paid a visit"})
        # a case whose target no template covers, whatever the catalog grows into
        self.abst_pending = dict(case("transfer", "held_out", "Yusra gave up."),
                                 expected={"abstain": True, "template": "never-written"})

    def score(self, c, rec, fill_spans=True):
        """Score a fake reply; by default instances lacking a span get the case text as a placeholder
        span (verbatim, so the strict span lints stay quiet and the test can be about something else)."""
        resp = rec.get("response")
        if fill_spans and isinstance(resp, dict) and isinstance(resp.get("instances"), list):
            insts = [dict(r, span=r.get("span", c["text"].rstrip(".?!"))) if isinstance(r, dict) else r
                     for r in resp["instances"]]                        # copies: the case instances are the catalog's own
            rec = {**rec, "response": {**resp, "instances": insts}}
        return S.score_record(c, rec, CATALOG, HEADS, None)

    def test_positive_exact_passes(self):
        relabelled = [dict(r, id=r["id"] + "9") for r in self.pos["instances"]]
        for r in relabelled:
            for k, v in r.items():
                if isinstance(v, str) and v.startswith("@"):
                    r[k] = v + "9"
        row = self.score(self.pos, reply(relabelled))
        self.assertTrue(row["pass"], row)
        self.assertTrue(row["exact"] and row["fired_template"])
        self.assertEqual(row["fired"], {"named-entity": 2, "witness": 1, "transfer": 1})

    def test_spans_are_counted_and_decide_pass(self):
        """A record without spans fails (span lints are strict) and is counted as all-missing, with the
        atoms still scored; a record with verbatim spans passes and counts clean; a non-verbatim span
        fails the record on its own."""
        row = self.score(self.pos, reply(copy.deepcopy(self.pos["instances"])), fill_spans=False)
        self.assertFalse(row["pass"])
        self.assertTrue(row["exact"] and row["fired_template"])
        self.assertEqual(row["reasons"], ["span lints: span-missing, span-missing, span-missing, span-missing"])
        self.assertEqual(row["spans"], {"instances": 4, "with_span": 0, "missing": 4, "not_verbatim": 0, "malformed": 0})
        self.assertEqual(row["lints"], [])
        spanned = copy.deepcopy(self.pos["instances"])
        words = {"named-entity": lambda r: r["name"], "witness": lambda r: "an envelope", "transfer": lambda r: self.pos["text"].rstrip(".")}
        for r in spanned:
            r["span"] = words[r["t"]](r)
        row = self.score(self.pos, reply(spanned), fill_spans=False)
        self.assertTrue(row["pass"], row["reasons"])
        self.assertEqual(row["spans"]["missing"] + row["spans"]["not_verbatim"], 0)
        spanned[0]["span"] = "the moon"
        row = self.score(self.pos, reply(spanned), fill_spans=False)
        self.assertFalse(row["pass"])
        self.assertEqual(row["reasons"], ["span lints: span-not-verbatim"])
        self.assertEqual(row["spans"]["not_verbatim"], 1)
        self.assertEqual([f["kind"] for f in row["span_lints"]], ["span-not-verbatim"])

    def test_positive_with_wrong_slot_fails_with_diff(self):
        insts = copy.deepcopy(self.pos["instances"])
        insts[3]["giver"], insts[3]["recipient"] = insts[3]["recipient"], insts[3]["giver"]
        row = self.score(self.pos, reply(insts))
        self.assertFalse(row["pass"])
        self.assertEqual(row["diff"]["kinds"], ["role"])
        self.assertIn("atoms differ", row["reasons"])

    def test_positive_with_unmapped_or_no_fire_fails(self):
        row = self.score(self.pos, reply(self.pos["instances"], unmapped=[{"span": "an envelope", "code": "G00"}]))
        self.assertFalse(row["pass"])
        self.assertIn("unmapped spans in a covered sentence", row["reasons"])
        row = self.score(self.pos, reply(self.pos["instances"][:3]))
        self.assertFalse(row["pass"])
        self.assertIn("transfer did not fire", row["reasons"])

    def test_malformed_no_json_and_failed(self):
        bad = [dict(r) for r in self.pos["instances"]]
        del bad[3]["tense"]
        row = self.score(self.pos, reply(bad))
        self.assertEqual(row["status"], "malformed")
        self.assertFalse(row["pass"])
        row = self.score(self.pos, {"response": None, "error": "the reply is not valid JSON: x", "run": 1})
        self.assertEqual(row["status"], "no_json")
        row = self.score(self.pos, {"response": None, "error": "request failed: HTTP 500", "run": 1})
        self.assertEqual(row["status"], "failed")

    def test_abstain_outcomes(self):
        names = [{"t": "named-entity", "id": "n1", "name": "Lamine"}, {"t": "named-entity", "id": "n2", "name": "Yusra"}]
        row = self.score(self.abst_gap, reply(names, unmapped=[{"span": "paid Yusra a visit", "code": "G00"}]))
        self.assertEqual(row["outcome"], "gap_reported")
        self.assertTrue(row["pass"] and row["span_match"])
        row = self.score(self.abst_gap, reply(names, unmapped=[{"span": "paid Yusra a visit", "code": "G02"}]))
        self.assertEqual(row["outcome"], "unmapped_other_code")
        self.assertFalse(row["pass"])
        row = self.score(self.abst_gap, reply(names))
        self.assertEqual(row["outcome"], "silent_drop")
        fire = names + [{"t": "witness", "id": "x1", "class": "visit"},
                        {"t": "transfer", "id": "e1", "verb": "pay", "giver": "@n1", "recipient": "@n2", "object": "@x1", "tense": "past"}]
        row = self.score(self.abst_gap, reply(fire))
        self.assertEqual(row["outcome"], "false_fire")
        self.assertFalse(row["pass"])
        row = self.score(self.abst_pending, reply(names[:1], unmapped=[{"span": "gave up", "code": "G00"}]))
        self.assertEqual(row["outcome"], "pending_unmapped")
        self.assertTrue(row["pass"])
        stray = names[:1] + [{"t": "witness", "id": "x1", "class": "quilt", "definite": True}]
        row = self.score(self.abst_pending, reply(stray, unmapped=[{"span": "gave up", "code": "G00"}]), fill_spans=False)
        self.assertEqual(row["outcome"], "pending_unmapped")              # no placeholder spans here: a whole-text span would
        self.assertFalse(row["pass"])                                     # cover the text and exempt the stray witness
        self.assertTrue(any(r.startswith("graph lints: dangling-referent") for r in row["reasons"]))

    def test_expected_unmapped_on_a_firing_case(self):
        c = case("class-property", "held_out", "Herons are very common.")        # a firing case that expects an unmapped degree word
        row = self.score(c, reply(c["instances"], unmapped=[{"span": "very", "code": "G02"}]))
        self.assertTrue(row["pass"], row["reasons"])
        row = self.score(c, reply(c["instances"]))
        self.assertFalse(row["pass"])
        self.assertIn("unmapped spans differ from the expected ones", row["reasons"])
        row = self.score(c, reply(c["instances"], unmapped=[{"span": "very", "code": "G00"}]))
        self.assertFalse(row["pass"])                                          # the code must match too
        row = self.score(c, reply(c["instances"], unmapped=[{"span": "very", "code": "G02"}, {"span": "Herons", "code": "G00"}]))
        self.assertFalse(row["pass"])                                          # an extra report fails too

    def test_an_advisory_lint_is_listed_and_never_fails_a_record(self):
        """content-unaccounted is advisory: a record whose spans leave a content word out passes, the finding kept with the
        record and listed in the report on its own line, never among the reasons; quotation-content-missing still fails."""
        insts = [{"t": "named-entity", "id": "n1", "name": "Yusra", "span": "Yusra"},
                 {"t": "named-entity", "id": "n2", "name": "Teodor", "span": "Teodor"},
                 {"t": "witness", "id": "x1", "class": "ladle", "span": "a ladle"},
                 {"t": "transfer", "id": "e1", "verb": "toss", "giver": "@n1", "recipient": "@n2", "object": "@x1",
                  "tense": "past", "span": ["Yusra", "Teodor a ladle"]}]
        plain = dict(self.pos, text="Yusra tossed Teodor a ladle.", key="k1",
                     instances=[{k: v for k, v in r.items() if k != "span"} for r in insts])
        row = self.score(plain, reply(insts), fill_spans=False)
        self.assertTrue(row["pass"], row["reasons"])
        self.assertEqual((row["lints"], [f["kind"] for f in row["advisory"]]), ([], ["content-unaccounted"]))
        self.assertIn("'tossed'", row["advisory"][0]["detail"])
        g10 = [{"span": '"tossed"', "code": "G10"}]                          # the verb in quotation marks, its content dropped
        quoted = dict(plain, text='Yusra "tossed" Teodor a ladle.', key="k2", unmapped=g10)
        strict = self.score(quoted, reply(insts, unmapped=g10), fill_spans=False)
        self.assertFalse(strict["pass"])
        self.assertEqual((strict["reasons"], strict["advisory"]), (["graph lints: quotation-content-missing"], []))
        summary = S.summarize([row, strict])
        self.assertEqual((summary["advisory"], summary["lints"]), ({"content-unaccounted": 1}, {"quotation-content-missing": 1}))
        report = S.render_report({"prompt": "p", "manifest": {"id": "m"}, "typecheck": "skipped",
                                  "checks": {"examples": 0, "findings": [], "pending": {}, "shared": []},
                                  "templates": {"transfer": {"held_out": summary}}}, [row, strict])
        self.assertIn("- graph lints: quotation-content-missing 1", report)
        self.assertIn("- advisory lints (reported, never a failure): content-unaccounted 1", report)
        self.assertIn("  - r1 \"Yusra tossed Teodor a ladle.\": content-unaccounted: 'tossed'", report)

    def test_null_slots_are_stripped_and_counted(self):
        insts = copy.deepcopy(self.pos["instances"])
        insts[3]["aspect"] = None
        row = self.score(self.pos, reply(insts))
        self.assertTrue(row["pass"])
        self.assertEqual(row["null_slots"], 1)


FAKE_SCRIPT = textwrap.dedent('''
    import json, os, sys
    sys.path.insert(0, %r)
    from tmpl import catalog as CAT
    CATALOG = CAT.load()
    class ProviderError(Exception):
        pass
    class Fake:
        default_model = "fake-1"
    PROVIDERS = {"google": Fake, "openai": Fake, "anthropic": Fake}
    def add_provider_args(ap):
        ap.add_argument("--provider", default="google"); ap.add_argument("--model", default=None)
        ap.add_argument("--effort", default="low"); ap.add_argument("--prompt", default=%r)
        ap.add_argument("--temperature", type=float, default=0.0)
    CALLS = %r
    def parse_sentence(text, args, item_id="item"):
        with open(CALLS, "a") as fh:
            fh.write(text + "\\n")
        if args.dry_run:
            return {"request": {"url": "fake", "body": {"text": text}}}
        matches = [ex for t in CATALOG.values() for section in ("shown", "held_out")
                   for ex in (t.get("examples") or {}).get(section) or [] if ex["text"] == text]
        if not matches:
            raise ProviderError("unknown sentence")
        ex = next((m for m in matches if m.get("instances")), matches[0])   # a claim beats an abstain
        if ex.get("instances"):
            insts = [dict(r, span=r.get("span", text.rstrip(".?!"))) for r in ex["instances"]]   # held-out expectations carry no spans
            resp = {"id": item_id, "instances": insts, "unmapped": ex.get("unmapped") or [], "issues": []}
        else:
            exp = ex["expected"]
            resp = {"id": item_id, "instances": [], "issues": [],
                    "unmapped": [{"span": exp.get("span") or text, "code": exp.get("gap") or "G00"}]}
        return {"provider": "google", "model": "fake-1", "effort": "low", "temperature": 0.0,
                "prompt_sha256": "0", "item": {"id": item_id, "text": text},
                "usage": {"input": 100, "output": 20, "thinking": 7 if "might" in text else None, "total": 127},
                "raw_text": json.dumps(resp), "response": resp}
''')


class RevisionUnits(unittest.TestCase):
    """A case's comparison units hold its links: a reply without the link, with another kind, at another certainty
    or to another claim differs — although the statements of a replacement are the same with or without it."""

    def setUp(self):
        self.case = next(c for c in S.cases_of(CATALOG, "revision", ("held_out",)) if c["text"] == "No, he painted it on Wednesday.")

    def units(self, instances):
        return S.case_units(self.case, instances, CATALOG)

    def test_the_link_is_part_of_what_is_compared(self):
        want = self.units(self.case["instances"])
        relabelled = [dict(i, id="z9") if i["t"] == "revision" else i for i in self.case["instances"]]
        self.assertTrue(S.same(want, self.units(relabelled)))                              # whatever the link is called
        self.assertEqual(sum(1 for atom, _tv in want if atom[0] == "Revision"), 1)
        without = [i for i in self.case["instances"] if i["t"] != "revision"]
        self.assertFalse(S.same(want, self.units(without)))                                # no link: the earlier claim stays
        for change in ({"kind": "withdraws"}, {"certainty": "likely"}, {"target": ["@s1.v1"]}, {"by": []}):
            other = [dict(i, **change) if i["t"] == "revision" else i for i in self.case["instances"]]
            self.assertFalse(S.same(want, self.units(other)), change)

    def test_what_a_replacement_states_is_the_same_with_and_without_its_link(self):
        without = [i for i in self.case["instances"] if i["t"] != "revision"]
        self.assertEqual(S.case_statements(self.case, self.case["instances"], CATALOG),
                         S.case_statements(self.case, without, CATALOG))                   # … which is why the unit is there

    def test_a_reply_is_scored_with_its_link(self):
        heads = T.load_substrate()["heads"]
        spans = {"m1": "he", "c1": "he", "m2": "it", "c2": "it", "v1": "he painted it", "t1": "on Wednesday", "r1": "No"}
        good = [dict(i, span=spans[i["id"]]) for i in self.case["instances"]]
        row = S.score_record(self.case, {"run": 1, "response": {"instances": good, "unmapped": []}}, CATALOG, heads, None)
        self.assertTrue(row["pass"], row["reasons"])
        row = S.score_record(self.case, {"run": 1, "response": {"instances": [i for i in good if i["t"] != "revision"],
                                                                "unmapped": []}}, CATALOG, heads, None)
        self.assertFalse(row["pass"])
        self.assertIn("revision did not fire", row["reasons"])

    def test_a_case_without_a_link_has_no_such_unit(self):
        c = case("transfer", "held_out", "Lamine handed Teodor an envelope.")
        self.assertEqual(S.case_units(c, c["instances"], CATALOG), units(c["instances"]))


class EndToEndTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.calls = os.path.join(self.dir, "calls.txt")
        self.script = os.path.join(self.dir, "fake-parse.py")
        with open(self.script, "w", encoding="utf-8") as fh:
            fh.write(FAKE_SCRIPT % (TEMPLATES, os.path.join(TEMPLATES, "generated", "PROMPT_CATALOG.txt"), self.calls))
        self.raw = os.path.join(self.dir, "raw")
        self.out = os.path.join(self.dir, "out")

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def collect(self, *extra):
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = S.main(["collect", "--template", "transfer", "--runs", "2", "--raw-dir", self.raw,
                         "--parse-script", self.script, *extra])
        return rc, buf.getvalue()

    def test_collect_is_resumable_and_score_passes(self):
        n_cases = len(S.cases_of(CATALOG, "transfer"))
        rc, out = self.collect()
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(os.listdir(os.path.join(self.raw, "transfer"))), 2 * n_cases)
        with open(self.calls) as fh:
            self.assertEqual(len(fh.read().splitlines()), 2 * n_cases)
        rc, out = self.collect()
        self.assertIn("planned 0 calls", out)
        with open(self.calls) as fh:
            self.assertEqual(len(fh.read().splitlines()), 2 * n_cases)   # nothing re-requested
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = S.main(["score", "--template", "transfer", "--raw-dir", self.raw, "--out-dir", self.out])
        self.assertEqual(rc, 0, buf.getvalue())
        with open(os.path.join(self.out, "summary.json"), encoding="utf-8") as fh:
            summary = json.load(fh)
        s = summary["templates"]["transfer"]["held_out"]
        self.assertEqual(s["pass"], s["records"])
        self.assertRegex(summary["manifest"]["id"], r"^[0-9a-f]{12}$")                 # the catalog version the score ran under
        self.assertEqual((s["stale_manifest"], s["unstamped"]), (0, 0))               # every record stamped with it
        one = sorted(os.listdir(os.path.join(self.raw, "transfer")))[0]
        with open(os.path.join(self.raw, "transfer", one), encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["manifest_id"], summary["manifest"]["id"])
        self.assertEqual(s["selection"]["false_fires"], 0)
        self.assertEqual(s["fill"]["rate"], 1.0)
        self.assertEqual(s["stability"]["pairwise_agreement"], 1.0)
        self.assertEqual(s["usage"]["calls"], 2 * n_cases)
        self.assertEqual(s["usage"]["thinking_calls"], 2)          # the fake thinks on "might"
        self.assertEqual(s["stale_prompt"], 0)
        self.assertEqual(set(summary["checks"]["pending"]), pending_targets())
        with open(os.path.join(self.out, "REPORT.md"), encoding="utf-8") as fh:
            report = fh.read()
        self.assertIn("## transfer — held_out", report)
        self.assertIn("Mismatches: none", report)
        with open(os.path.join(self.out, "transfer.scores.jsonl"), encoding="utf-8") as fh:
            rows = [json.loads(ln) for ln in fh]
        self.assertEqual(len(rows), 2 * n_cases)
        if summary["typecheck"] == "ran":
            self.assertTrue(all(r.get("typed") for r in rows if r.get("statements")))

    def test_dry_run_calls_nothing_and_limit_only_filter(self):
        rc, out = self.collect("--dry-run")
        self.assertEqual(rc, 0)
        self.assertFalse(os.path.exists(self.raw))
        rc, out = self.collect("--only", "gave up", "--limit", "1")
        self.assertIn("planned 1 calls", out)
        self.assertEqual(len(os.listdir(os.path.join(self.raw, "transfer"))), 1)


class FreshnessTests(unittest.TestCase):
    def test_the_check_says_what_its_sentences_were_held_against(self):
        sources = S.freshness_sources()
        self.assertEqual(set(sources), {"files", "of", "corpora", "samples"})
        self.assertEqual(sources["of"], len(S.FRESHNESS_FILES))
        base = {"examples": 3, "findings": [], "pending": {}, "shared": []}
        self.assertFalse(any(line.startswith("freshness:") for line in S._checks_lines(base)))     # a stored summary carries none
        lines = S._checks_lines({**base, "freshness": {"sentences": 120, "files": 0, "of": 2, "corpora": 0, "samples": 3}})
        self.assertEqual(lines[-1], "freshness: held against 120 sentences — the legacy prompt and the goldens: 0 of 2 files here; "
                                    "corpora: 0 files; the coverage sample: 3 files")
        self.assertEqual(S._checks_lines({**base, "freshness": None})[-1], "freshness: not checked")
        checks = S.catalog_checks(S.CAT.load())
        self.assertEqual(checks["freshness"], {"sentences": len(S._seen_sentences()), **sources})
        self.assertIsNone(S.catalog_checks(S.CAT.load(), freshness=False)["freshness"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
