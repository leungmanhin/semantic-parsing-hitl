"""The engine runner with no engine — its bookkeeping (a stored result is kept only for the job it was computed from),
what it does at an engine error on a question (the job is asked again one question a process) and what it hands the
engine for a mined rule (as written, as a statement of the job, or as its instances in the job) — and, where upstream
PeTTaChainer master is installed, a class family firing through its instance.
Run from the repo root: ``python -m unittest discover -s fusenf/mine/tests``; the engine's part in the chainer's own
environment: ``cd <the PeTTaChainer checkout> && .venv/bin/python <this file>`` (skipped elsewhere)."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir, os.pardir))
sys.path.insert(0, REPO)

from fusenf.mine import chainer as CH  # noqa: E402
from tmpl import answers as ANS, reason as RSN  # noqa: E402

BACKGROUND = {"target": "pettachainer-master", "statements": ["(: bg_1 (Member tabby cat) (STV 1.0 0.99))"]}
MORE = {**BACKGROUND, "statements": BACKGROUND["statements"] + ["(: bg_2 (Member rex dog) (STV 1.0 0.99))"]}
JOBS = [{"id": "j1", "statements": ["(: a (Member sk_a_1 cat) (STV 1.0 0.99))"], "queries": [{"id": "j1|0", "q": "(: $prf (Member sk_a_1 cat) $tv)"}]},
        {"id": "j2", "statements": ["(: b (Member sk_b_1 dog) (STV 1.0 0.99))"], "extra": ["(: r (Implication (Member $x dog) (Member $x animal)) (STV 1.0 0.9))"],
         "queries": [{"id": "j2|0", "q": "(: $prf (Member sk_b_1 animal) $tv)"}]},
        {"id": "j3", "statements": [], "queries": [{"id": "j3|0", "q": "(: $prf (Member tabby cat) $tv)"}]}]

RULE_TV = "(CTV (STV 1.0 0.99) (STV 0.0 0.001))"
# "A rusty wooden ferry docked.", the ferry as the emitter states a noun with two adjectives: the noun, the class each
# adjective narrows it to, the class of both, and an adjective's default.
FERRY = ["(: x1_member (Member sk_ferry_1 ferry) (STV 1.0 0.99))",
         "(: x1_member_2 (Member sk_ferry_1 (Narrow ferry (Member rusty))) (STV 1.0 0.99))",
         "(: x1_member_3 (Member sk_ferry_1 (Narrow ferry (Member wooden))) (STV 1.0 0.99))",
         "(: x1_member_4 (Member sk_ferry_1 (Narrow ferry (And (Member rusty) (Member wooden)))) (STV 1.0 0.99))",
         "(: x1_implication (Implication (Member sk_ferry_1 (Narrow ferry (Member rusty))) (Member sk_ferry_1 rusty)) (STV 0.9 0.7))"]
RUSTY_FERRY = [FERRY[0], FERRY[1], FERRY[4]]                         # "A rusty ferry docked."
# mined rules as fusenf.mine.align writes them: "rusty" rewritten whatever the noun, "ferry" whatever the adjective
# (two class families), "ferry" as a class of its own (no narrowed class), and a rule over ground classes
RUSTY = f"(: r_rusty (Implication (Member $v1 (Narrow $k1 (Member rusty))) (Member $v1 (Narrow $k1 (Member corroded)))) {RULE_TV})"
BOAT = f"(: r_boat (Implication (Member $v1 (Narrow ferry (Member $k1))) (Member $v1 (Narrow boat (Member $k1)))) {RULE_TV})"
PLAIN = f"(: r_plain (Implication (Member $v1 ferry) (Member $v1 boat)) {RULE_TV})"
WRECK = f"(: r_wreck (Implication (Member $v1 (Narrow ferry (Member rusty))) (Member $v1 (Narrow wreck (Mod harbour)))) {RULE_TV})"
# a class named after an individual that the rule itself makes: no symbol can stand for it
OPEN = f"(: r_open (Implication (Possession $v1 $v2) (Member $v1 (Narrow ferry (Mod (sk_p54_ab12cd34_1 $v1 $v2))))) {RULE_TV})"


def _instance(name, before, after, tv="(STV 1.0 0.99)"):
    return f"(: {name} (Implication (Member $v1 {before}) (Member $v1 {after})) {tv})"


def _write(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def _ids(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l)["id"] for l in fh]


class SettleTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = self.dir.name
        self.jobs, self.out, self.bg = os.path.join(d, "jobs.jsonl"), os.path.join(d, "results.jsonl"), os.path.join(d, "bg.json")
        _write(self.jobs, JOBS)
        with open(self.bg, "w", encoding="utf-8") as fh:
            json.dump(BACKGROUND, fh)
        self.fp = {j["id"]: CH.fingerprint(j, CH.background_fingerprint(BACKGROUND), 400) for j in JOBS}

    def tearDown(self):
        self.dir.cleanup()

    def test_a_fingerprint_follows_everything_the_answer_depends_on(self):
        bg = CH.background_fingerprint(BACKGROUND)
        base = CH.fingerprint(JOBS[1], bg, 400)
        self.assertEqual(base, CH.fingerprint(json.loads(json.dumps(JOBS[1])), bg, 400))
        changed = [dict(JOBS[1], statements=[]), dict(JOBS[1], extra=[]), dict(JOBS[1], queries=[{"id": "j2|0", "q": "(: $prf (Member sk_b_1 dog) $tv)"}]),
                   dict(JOBS[1], queries=[{"id": "j2|1", "q": JOBS[1]["queries"][0]["q"]}])]
        for job in changed:
            self.assertNotEqual(base, CH.fingerprint(job, bg, 400))
        self.assertNotEqual(base, CH.fingerprint(JOBS[1], bg, 800))
        self.assertNotEqual(base, CH.fingerprint(JOBS[1], CH.background_fingerprint(MORE), 400))

    def test_a_background_names_the_engine_it_is_for(self):
        """A background is an object that names upstream master; none at all is an empty one for it. A plain list of
        statements — the form of the engine line this repository ran before — is refused wherever a background is
        read, so a result stored under it is never taken for this engine's."""
        statements = BACKGROUND["statements"]
        self.assertEqual((CH.background_target(BACKGROUND), CH.background_statements(BACKGROUND)), ("pettachainer-master", statements))
        self.assertEqual(CH.background_fingerprint(BACKGROUND), CH.background_fingerprint({"statements": statements, "target": CH.MASTER}))
        for nothing in (None, [], {}):
            self.assertEqual(CH.background_of(nothing), {"target": CH.MASTER, "statements": []})
        self.assertNotEqual(CH.background_fingerprint(None), CH.background_fingerprint(BACKGROUND))
        for old in (statements, {"statements": statements}, {"target": "pettachainer", "statements": statements}):
            for read in (CH.background_of, CH.background_target, CH.background_statements, CH.background_fingerprint):
                with self.assertRaisesRegex(ValueError, "names its engine"):
                    read(old)
        with open(self.bg, "w", encoding="utf-8") as fh:              # a run folder written before: its rounds are not read
            json.dump(statements, fh)
        with self.assertRaisesRegex(ValueError, "names its engine"):
            CH.settle(self.jobs, self.out, self.bg, 400, dry=True)
        self.assertEqual(CH.settle(self.jobs, self.out, None, 400, dry=True)[2:], (set(), 0))   # no background: an empty one

    def test_only_a_result_computed_from_the_job_as_it_stands_is_kept(self):
        _write(self.out, [{"id": "j1", "job": self.fp["j1"], "results": {"j1|0": ["kept"]}},
                          {"id": "j2", "job": "computed-from-other-queries", "results": {"j2|0": ["stale"]}},
                          {"id": "j3", "results": {"j3|0": ["no fingerprint"]}},
                          {"id": "gone", "job": "x", "results": {}}])
        ids, fp_of, done, stale = CH.settle(self.jobs, self.out, self.bg, 400, dry=True)
        self.assertEqual((ids, fp_of, done, stale), (["j1", "j2", "j3"], self.fp, {"j1"}, 3))
        self.assertEqual(len(_ids(self.out)), 4)                                    # a dry look changes nothing
        CH.settle(self.jobs, self.out, self.bg, 400)
        self.assertEqual(_ids(self.out), ["j1"])

    def test_the_parts_of_an_interrupted_run_are_folded_in(self):
        _write(self.out, [{"id": "j1", "job": self.fp["j1"], "results": {}}])
        part = self.out + ".part00003"
        _write(part, [{"id": "j2", "job": self.fp["j2"], "results": {}}, {"id": "j3#0", "job": "a part of a split job", "results": {}}])
        open(part + ".log", "w").close()
        open(self.out + ".split.jobs", "w").close()
        ids, fp_of, done, stale = CH.settle(self.jobs, self.out, self.bg, 400)
        self.assertEqual((done, stale), ({"j1", "j2"}, 0))
        self.assertEqual(_ids(self.out), ["j1", "j2"])
        self.assertEqual(sorted(os.listdir(self.dir.name)), ["bg.json", "jobs.jsonl", "results.jsonl"])

    def test_the_form_a_mined_rule_is_handed_on_in_is_part_of_the_fingerprint_where_there_is_a_rule(self):
        """A job with a rule of its own, and a background with rules, follow ``RULE_FORM``: a result computed when
        the rules were handed on otherwise is stale. A job without one keeps the fingerprint it had before."""
        bg = CH.background_fingerprint(BACKGROUND)
        body = [JOBS[0]["statements"], [], [["j1|0", JOBS[0]["queries"][0]["q"]]], 400, bg]
        self.assertEqual(CH.fingerprint(JOBS[0], bg, 400), hashlib.md5(json.dumps(body, ensure_ascii=False).encode("utf-8")).hexdigest()[:16])
        self.assertEqual(bg, hashlib.md5(json.dumps(BACKGROUND, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16])
        with_rules = {**BACKGROUND, "rules": [RUSTY]}
        self.assertEqual(CH.background_rules(with_rules), [RUSTY])
        self.assertEqual((CH.background_rules(BACKGROUND), CH.background_rules(None)), ([], []))
        self.assertNotEqual(CH.background_fingerprint(with_rules), bg)
        self.assertNotEqual(CH.background_fingerprint(with_rules), CH.background_fingerprint({**BACKGROUND, "rules": [BOAT]}))
        before = [CH.fingerprint(JOBS[0], bg, 400), CH.fingerprint(JOBS[1], bg, 400), bg, CH.background_fingerprint(with_rules)]
        with mock.patch.object(CH, "RULE_FORM", "another-form"):
            after = [CH.fingerprint(JOBS[0], bg, 400), CH.fingerprint(JOBS[1], bg, 400), bg, CH.background_fingerprint(with_rules)]
        self.assertEqual([a == b for a, b in zip(before, after)], [True, False, True, False])

    def test_a_changed_background_makes_every_result_stale(self):
        _write(self.out, [{"id": j["id"], "job": self.fp[j["id"]], "results": {}} for j in JOBS])
        self.assertEqual(CH.settle(self.jobs, self.out, self.bg, 400, dry=True)[2], {"j1", "j2", "j3"})
        with open(self.bg, "w", encoding="utf-8") as fh:
            json.dump(MORE, fh)
        self.assertEqual(CH.settle(self.jobs, self.out, self.bg, 400, dry=True)[2:], (set(), 3))


class _Process:
    """A worker process that runs inside the test's own: the real ``_worker`` over an engine that is a table. A
    question errors when it is listed ``after`` and something was asked before it in its process, or listed ``alone``
    (always); whatever is asked after an error in the same process errors too, which a correct runner never sees."""
    started: list = []                                                # one entry a process: the job ids it was handed
    asked: list = []                                                  # one entry a process: the questions it was asked
    after: set = set()
    alone: set = set()

    def __init__(self, cmd, **_kw):
        argv = cmd[cmd.index("worker") + 1:]
        with open(argv[1], encoding="utf-8") as fh:
            type(self).started.append([l.strip() for l in fh if l.strip()])
        type(self).asked.append([])
        self.code = CH._worker(argv)

    def poll(self):
        return self.code

    @classmethod
    def run_job(cls, job, background, steps=400, background_fp=None, first_error_ends=False):
        mine, results = cls.asked[-1], {}
        for q in job["queries"]:
            poisoned = any(a in cls.after | cls.alone for a in mine)
            failed = q["id"] in cls.alone or (q["id"] in cls.after and mine) or poisoned
            mine.append(q["id"])
            results[q["id"]] = ["ERROR Stack limit (7.5Gb) exceeded"] if failed else [f"answer to {q['id']}" + (" (poisoned)" if poisoned else "")]
            if failed and first_error_ends:
                break
        return {"id": job["id"], "job": "set by the runner", "results": results, "refused": [], "seconds": 0.0}


def _job(name, questions):
    return {"id": name, "statements": [], "queries": [{"id": f"{name}|{k}", "q": f"(: $prf (Member sk_{name}_{k} cat) $tv)"} for k in range(questions)]}


class EngineErrorTests(unittest.TestCase):
    """An engine error on a question is trusted only from a process that was asked nothing else, and nothing is
    trusted from that process after it: the job is asked again one question a process."""
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        d = self.dir.name
        self.jobs, self.out = os.path.join(d, "jobs.jsonl"), os.path.join(d, "results.jsonl")
        _Process.started, _Process.asked, _Process.after, _Process.alone = [], [], set(), set()

    def tearDown(self):
        self.dir.cleanup()

    def run_all(self, jobs, **errors):
        _write(self.jobs, jobs)
        _Process.after, _Process.alone = set(errors.get("after", ())), set(errors.get("alone", ()))
        with mock.patch.object(CH.subprocess, "Popen", _Process), mock.patch.object(CH, "run_job", _Process.run_job), \
                mock.patch.object(CH.time, "sleep"), mock.patch("resource.setrlimit"), contextlib.redirect_stdout(io.StringIO()):
            summary = CH.run(self.jobs, self.out, None, workers=1, chunk=5)
        with open(self.out, encoding="utf-8") as fh:
            return summary, {r["id"]: r for r in map(json.loads, fh)}

    def test_the_helper_tells_an_engines_error_from_the_runners_own_marks(self):
        self.assertTrue(CH.engine_error({"results": {"a": ["fine"], "b": ["ERROR Stack limit (7.5Gb) exceeded"]}}))
        for other in ({"results": {"a": ["fine"], "b": []}}, {"results": {"a": ["ERROR timeout"]}}, {"results": {}, "error": "exit -9"}, {}):
            self.assertFalse(CH.engine_error(other))

    def test_a_job_that_meets_an_engine_error_is_asked_again_one_question_a_process(self):
        """The third question of ``b`` errors after the two before it and answers alone: the process stops there, ``b``
        is asked again a question a process, and ``c`` — next in the chunk — goes to a fresh process."""
        summary, res = self.run_all([_job("a", 2), _job("b", 3), _job("c", 1)], after=["b|2"])
        self.assertEqual(_Process.started, [["a", "b", "c"], ["c"], ["b#0"], ["b#1"], ["b#2"]])
        self.assertEqual(_Process.asked, [["a|0", "a|1", "b|0", "b|1", "b|2"], ["c|0"], ["b|0"], ["b|1"], ["b|2"]])
        self.assertEqual(res["b"]["results"], {"b|0": ["answer to b|0"], "b|1": ["answer to b|1"], "b|2": ["answer to b|2"]})
        self.assertEqual((res["b"]["split"], res["a"].get("split"), res["c"]["results"]), (3, None, {"c|0": ["answer to c|0"]}))
        self.assertEqual({k: summary[k] for k in ("ran", "errors", "split", "query_errors")}, {"ran": 3, "errors": 0, "split": 1, "query_errors": 0})
        self.assertEqual(sorted(os.listdir(self.dir.name)), ["jobs.jsonl", "results.jsonl"])

    def test_an_error_that_a_question_has_alone_is_its_own(self):
        """``b|1`` errors whatever was asked before: alone too. Its error is kept, the questions around it are
        answered in processes of their own, and the stored result stands at the next run."""
        summary, res = self.run_all([_job("a", 1), _job("b", 3)], alone=["b|1"])
        self.assertEqual(_Process.started, [["a", "b"], ["b#0"], ["b#1"], ["b#2"]])
        self.assertEqual(res["b"]["results"], {"b|0": ["answer to b|0"], "b|1": ["ERROR Stack limit (7.5Gb) exceeded"], "b|2": ["answer to b|2"]})
        self.assertEqual((res["b"]["split"], summary["query_errors"], summary["split"]), (3, 1, 1))
        self.assertFalse(any("poisoned" in a for r in res.values() for answers in r["results"].values() for a in answers))
        _Process.started = []
        again, _res = self.run_all([_job("a", 1), _job("b", 3)], alone=["b|1"])
        self.assertEqual((_Process.started, again["kept"], again["ran"], again["query_errors"]), ([], 2, 0, 1))

    def test_a_single_question_is_asked_first_in_a_process_before_its_error_counts(self):
        summary, res = self.run_all([_job("a", 1), _job("b", 1), _job("c", 1)], alone=["b|0"])
        self.assertEqual(_Process.started, [["a", "b", "c"], ["c"], ["b"]])
        self.assertEqual((res["b"]["results"], res["b"]["split"]), ({"b|0": ["ERROR Stack limit (7.5Gb) exceeded"]}, 1))
        self.assertEqual((res["c"]["results"], summary["query_errors"], summary["split"]), ({"c|0": ["answer to c|0"]}, 1, 0))

    def test_an_error_first_in_its_process_still_ends_the_process(self):
        """``a`` is one question, asked first, and errors: it is written as it is, and ``b`` is not asked after it."""
        _summary, res = self.run_all([_job("a", 1), _job("b", 2)], alone=["a|0"])
        self.assertEqual((_Process.started, _Process.asked), ([["a", "b"], ["b"]], [["a|0"], ["b|0", "b|1"]]))
        self.assertEqual((res["a"]["split"], res["b"]["results"]), (1, {"b|0": ["answer to b|0"], "b|1": ["answer to b|1"]}))

    def test_a_stored_engine_error_that_was_not_asked_alone_is_run_again(self):
        """A result stored by a runner that kept asking after an engine error: the job runs again, and what it was
        asked after the error is asked again with it."""
        jobs = [_job("a", 2), _job("b", 1)]
        _write(self.jobs, jobs)
        fp = {j["id"]: CH.fingerprint(j, CH.background_fingerprint(None), 400) for j in jobs}
        _write(self.out, [{"id": "a", "job": fp["a"], "results": {"a|0": ["ERROR Stack limit (7.5Gb) exceeded"], "a|1": ["a right proof at confidence 0.0"]}},
                          {"id": "b", "job": fp["b"], "results": {"b|0": ["kept"]}}])
        self.assertEqual(CH.settle(self.jobs, self.out, None, 400, dry=True)[2:], ({"b"}, 1))
        _write(self.out, [{"id": "a", "job": fp["a"], "split": 2, "results": {"a|0": ["ERROR Stack limit (7.5Gb) exceeded"], "a|1": ["fine"]}},
                          {"id": "b", "job": fp["b"], "results": {"b|0": ["kept"]}}])
        self.assertEqual(CH.settle(self.jobs, self.out, None, 400, dry=True)[2:], ({"a", "b"}, 0))


class MinedRuleTests(unittest.TestCase):
    """What the runner hands the engine for a mined rule (``handed_on``; the module doc of ``fusenf.mine.chainer``)."""

    def test_a_rule_that_names_no_narrowed_class_is_loaded_as_written(self):
        h = CH.handed_on(FERRY, [PLAIN])
        self.assertEqual(h, {"plain": [PLAIN], "statements": [], "of": {}, "instances": {}, "refused": [], "chain_cut": False})
        self.assertEqual(CH.handed_on(FERRY, []), {**h, "plain": []})
        self.assertEqual(CH.handed_on(FERRY, [PLAIN, PLAIN])["plain"], [PLAIN])           # given twice: handed on once

    def test_a_class_family_is_handed_on_as_its_instances_in_the_job(self):
        """One instance for each class of the job that the premise's narrowed class matches: the variables bound
        throughout the rule, the instance a statement in the emitter's notation at the rule's own strength and
        confidence, named after its rule."""
        h = CH.handed_on(FERRY, [RUSTY, BOAT])
        rusty, wooden = "(Narrow ferry (Member rusty))", "(Narrow ferry (Member wooden))"
        self.assertEqual(h["statements"][:1], [_instance("r_rusty__i1", rusty, "(Narrow ferry (Member corroded))")])
        self.assertEqual(h["statements"][2:4], [_instance("r_boat__i1", rusty, "(Narrow boat (Member rusty))"),
                                                _instance("r_boat__i2", wooden, "(Narrow boat (Member wooden))")])
        self.assertEqual((h["plain"], h["refused"], h["chain_cut"]), ([], [], False))
        self.assertEqual({name: rule for name, rule in h["of"].items() if name in ("r_rusty__i1", "r_boat__i2")},
                         {"r_rusty__i1": RUSTY, "r_boat__i2": BOAT})

    def test_the_lowering_gives_an_instance_its_symbols_its_definitions_and_the_rules_truth_value(self):
        h = CH.handed_on(RUSTY_FERRY, [RUSTY])
        low = RSN.lowered(RUSTY_FERRY + h["statements"], ["(: $prf (Member sk_ferry_1 (Narrow ferry (Member corroded))) $tv)"], CH.MASTER)
        self.assertIn(_instance("r_rusty__i1", "ferry__member_rusty", "ferry__member_corroded", RULE_TV), low["statements"])
        for definition in ("(: kind__ferry__member_corroded (Inheritance ferry__member_corroded ferry) (STV 1.0 0.99))",
                           "(: by_1__ferry__member_corroded (NarrowBy ferry__member_corroded (Is corroded)) (STV 1.0 0.99))"):
            self.assertIn(definition, low["definitions"])
        self.assertIn("ferry__member_corroded", low["classes"])                         # declared before the statements
        self.assertEqual(low["queries"], ["(: $prf (Member sk_ferry_1 ferry__member_corroded) $tv)"])   # the class asked for

    def test_a_rule_that_no_class_of_the_job_matches_is_not_loaded(self):
        plain_ferry = FERRY[:1]                                                         # "A ferry docked.": no narrowed class
        for statements in (plain_ferry, [], ["(: x2_member_2 (Member sk_barge_1 (Narrow barge (Member wooden))) (STV 1.0 0.99))"]):
            h = CH.handed_on(statements, [RUSTY])
            self.assertEqual((h["statements"], h["instances"], h["refused"], h["plain"]), ([], {}, [], []))

    def test_a_pattern_is_matched_position_by_position_against_the_class_as_the_emitter_writes_it(self):
        """The restrictions of a class stand in their canonical order (sorted by their text), in a statement and in
        a concluded class alike; a pattern reaches the classes that have its words at its places."""
        def two(name, first, second, becomes):
            return (f"(: {name} (Implication (Member $v1 (Narrow $k1 (And {first} {second}))) "
                    f"(Member $v1 (Narrow $k1 (And {becomes})))) {RULE_TV})")
        both = "(Narrow ferry (And (Member rusty) (Member wooden)))"
        h = CH.handed_on(FERRY, [two("r_ashen", "(Member $k2)", "(Member wooden)", "(Member $k2) (Member ashen)")])
        self.assertEqual(h["statements"], [_instance("r_ashen__i1", both, "(Narrow ferry (And (Member ashen) (Member rusty)))")])
        low = RSN.lowered(FERRY + h["statements"], [], CH.MASTER)
        self.assertIn(_instance("r_ashen__i1", "ferry__member_rusty__member_wooden", "ferry__member_ashen__member_rusty", RULE_TV), low["statements"])
        h = CH.handed_on(FERRY, [two("r_first", "(Member wooden)", "(Member $k2)", "(Member ashen) (Member $k2)")])
        self.assertEqual((h["statements"], h["refused"]), ([], []))                     # "wooden" is the second word there
        unsorted = ["(: x1_member_4 (Member sk_ferry_1 (Narrow ferry (And (Member wooden) (Member rusty)))) (STV 1.0 0.99))"]
        h = CH.handed_on(unsorted, [two("r_ashen", "(Member $k2)", "(Member wooden)", "(Member $k2) (Member ashen)")])
        self.assertEqual(h["instances"], {"r_ashen": 1})                                # a class is read in the canonical order

    def test_rewrites_chain_through_the_classes_they_conclude(self):
        """"rusty" → "corroded" and "ferry" → "boat" inside one class: the corroded boat is reached, both ways."""
        h = CH.handed_on(RUSTY_FERRY, [RUSTY, BOAT])
        rusty_ferry, corroded_ferry = "(Narrow ferry (Member rusty))", "(Narrow ferry (Member corroded))"
        rusty_boat, corroded_boat = "(Narrow boat (Member rusty))", "(Narrow boat (Member corroded))"
        self.assertEqual(h["statements"], [_instance("r_rusty__i1", rusty_ferry, corroded_ferry), _instance("r_rusty__i2", rusty_boat, corroded_boat),
                                           _instance("r_boat__i1", rusty_ferry, rusty_boat), _instance("r_boat__i2", corroded_ferry, corroded_boat)])
        self.assertEqual((h["instances"], h["chain_cut"]), ({"r_rusty": 2, "r_boat": 2}, False))
        for rounds, instances, cut in ((1, 1, True),        # the classes the first round concludes are never matched
                                       (2, 2, True),        # nor is the corroded boat, which the second concludes
                                       (3, 2, False)):      # the third round concludes nothing new: the job is whole
            with mock.patch.object(CH, "CHAIN", rounds):
                h = CH.handed_on(RUSTY_FERRY, [RUSTY, BOAT])
            self.assertEqual((h["instances"], h["chain_cut"]), ({"r_rusty": instances, "r_boat": instances}, cut), rounds)

    def test_the_same_instance_from_two_rules_is_stated_once(self):
        again = RUSTY.replace("(: r_rusty ", "(: r_rusty_again ", 1)
        h = CH.handed_on(RUSTY_FERRY, [RUSTY, again])
        self.assertEqual(([s.split(" ", 2)[1] for s in h["statements"]], h["instances"]), (["r_rusty__i1"], {"r_rusty": 1}))
        weaker = again.replace(RULE_TV, "(CTV (STV 0.9 0.9) (STV 0.0 0.001))")           # another value: another piece of evidence
        h = CH.handed_on(RUSTY_FERRY, [RUSTY, weaker])
        self.assertEqual([s.split(" ", 2)[1] for s in h["statements"]], ["r_rusty__i1", "r_rusty_again__i1"])
        self.assertTrue(h["statements"][1].endswith("(STV 0.9 0.9))"))

    def test_an_individual_inside_a_class_is_bound_with_the_class(self):
        port = ["(: x1_member_2 (Member sk_ferry_1 (Narrow ferry (Mod sk_port_1))) (STV 1.0 0.99))"]
        rule = f"(: r_port (Implication (Member $v1 (Narrow ferry (Mod $v2))) (Near $v1 $v2)) {RULE_TV})"
        h = CH.handed_on(port, [rule])
        self.assertEqual(h["statements"], ["(: r_port__i1 (Implication (Member $v1 (Narrow ferry (Mod sk_port_1))) (Near $v1 sk_port_1)) (STV 1.0 0.99))"])

    def test_a_rule_over_ground_classes_is_one_statement_of_the_job_under_its_own_name(self):
        for statements in (RUSTY_FERRY, []):                                            # whatever the job states
            h = CH.handed_on(statements, [WRECK])
            self.assertEqual(h["statements"], [_instance("r_wreck", "(Narrow ferry (Member rusty))", "(Narrow wreck (Mod harbour))")])
            self.assertEqual((h["of"], h["instances"], h["plain"], h["refused"]), ({"r_wreck": WRECK}, {}, [], []))
        h = CH.handed_on(RUSTY_FERRY, [WRECK, f"(: r_tug (Implication (Member $v1 (Narrow wreck (Mod $k1))) (Member $v1 (Narrow tug (Mod $k1)))) {RULE_TV})"])
        self.assertEqual(h["instances"], {"r_tug": 1})                                  # the class it concludes is matched too

    def test_what_cannot_be_written_is_refused_with_its_reason(self):
        stated = RUSTY.replace(RULE_TV, "(STV 1.0 0.9)")                                # the engine would estimate its other branch
        fact = "(: r_fact (Member sk_ferry_1 (Narrow ferry (Member rusty))) (STV 1.0 0.99))"
        h = CH.handed_on(RUSTY_FERRY, [OPEN, stated, fact, PLAIN])
        self.assertEqual([r["statement"] for r in h["refused"]], [OPEN, stated, fact])
        for r, why in zip(h["refused"], ("no class symbol: a narrowed class of the conclusion holds $v1 $v2", "conditional truth value", "no rule")):
            self.assertIn(why, r["error"])
        self.assertEqual((h["plain"], h["statements"]), ([PLAIN], []))

    def test_an_instance_is_named_after_its_rule(self):
        self.assertEqual([CH.rule_name(n) for n in ("p54_0f3a__i12", "p54_0f3a", "kind__ferry__member_rusty", "x1_member_2", "r__i2x")],
                         ["p54_0f3a", "p54_0f3a", "kind__ferry__member_rusty", "x1_member_2", "r__i2x"])


class _Space:
    """A stand-in for the engine: it records what it is handed, in order, and refuses the statements named."""

    def __init__(self, refuse=()):
        self.log, self.refuse = [], tuple(refuse)

    def add_atoms_no_check(self, atoms):
        self.log += [("stored", a) for a in atoms]

    def set_positive_only_predicate(self, name):
        self.log.append(("class", name))

    def add_atom(self, atom):
        if atom.split(" ", 2)[1] in self.refuse:
            raise ValueError("member_class: a class must be a symbol\nand a second line")
        self.log.append(("atom", atom))

    def query(self, text, steps=400, timeout_sec=0):
        self.log.append(("query", text))
        return ["(: proof (Member sk_ferry_1 boat__member_corroded) (STV 1.0 0.98))"]


class RunJobTests(unittest.TestCase):
    """A job as the engine gets it, on a stand-in for the engine."""

    JOB = {"id": "j", "statements": RUSTY_FERRY, "extra": [RUSTY, PLAIN, OPEN],
           "queries": [{"id": "j|0", "q": "(: $prf (Member sk_ferry_1 (Narrow boat (Member corroded))) $tv)"}]}
    WITH_RULES = {**BACKGROUND, "rules": [BOAT, RUSTY]}                                 # (one of them the job's own as well)

    def run_job(self, refuse=()):
        space = _Space(refuse)
        with mock.patch.object(CH.ANS, "chainer", lambda predicates=(), specializing=(): space):
            return CH.run_job(self.JOB, self.WITH_RULES), space.log

    def test_a_job_hands_on_its_own_rules_and_its_backgrounds(self):
        res, log = self.run_job()
        kinds = [k for k, _ in log]
        self.assertEqual(kinds, sorted(kinds, key=["stored", "class", "atom", "query"].index))   # the engine's protocol: in this order
        self.assertEqual([a for k, a in log if k == "stored"], BACKGROUND["statements"])        # the rules are no stored statements
        self.assertLessEqual({"ferry__member_corroded", "boat__member_rusty", "boat__member_corroded"}, {a for k, a in log if k == "class"})
        atoms = [a for k, a in log if k == "atom"]
        self.assertEqual([a.split(" ", 2)[1] for a in atoms][:7],
                         ["x1_member", "x1_member_2", "x1_implication", "r_rusty__i1", "r_rusty__i2", "r_boat__i1", "r_boat__i2"])
        self.assertIn(_instance("r_boat__i2", "ferry__member_corroded", "boat__member_corroded", RULE_TV), atoms)
        self.assertIn("(: kind__boat__member_corroded (Inheritance boat__member_corroded boat) (STV 1.0 0.99))", atoms)
        self.assertEqual(atoms[-1], PLAIN)                                              # as written, after the statements
        self.assertEqual([a for k, a in log if k == "query"], ["(: $prf (Member sk_ferry_1 boat__member_corroded) $tv)"])
        self.assertEqual((res["instances"], "chain_cut" in res), ({"r_rusty": 2, "r_boat": 2}, False))
        self.assertEqual([(r["statement"], "rule" in r) for r in res["refused"]], [(OPEN, False)])   # refused where it is handed on
        self.assertEqual(res["job"], CH.fingerprint(self.JOB, CH.background_fingerprint(self.WITH_RULES), 400))

    def test_a_refused_instance_names_its_rule(self):
        res, log = self.run_job(refuse=["r_boat__i2", "x1_implication"])
        by_name = {r["statement"].split(" ", 2)[1]: r for r in res["refused"]}
        self.assertEqual(sorted(by_name), ["r_boat__i2", "r_open", "x1_implication"])
        self.assertEqual(by_name["r_boat__i2"]["rule"], BOAT)
        self.assertEqual(by_name["r_boat__i2"]["error"], "member_class: a class must be a symbol")
        self.assertNotIn("rule", by_name["x1_implication"])                             # a statement of the sentence: no mined rule
        self.assertNotIn("r_boat__i2", [a.split(" ", 2)[1] for k, a in log if k == "atom"])


@unittest.skipUnless(CH.available(), "needs the chainer's own environment")
class OnTheEngine(unittest.TestCase):
    """On upstream PeTTaChainer master: a class family that the engine refuses as written fires through its
    instance, from a job's own rules and from a background's alike."""

    CORRODED = "(: $prf (Member sk_ferry_1 (Narrow ferry (Member corroded))) $tv)"

    @classmethod
    def setUpClass(cls):
        if ANS.installed_target() != CH.MASTER:
            raise unittest.SkipTest("the chainer installed here is no upstream master")

    def ask(self, question, extra=(), rules=()):
        job = {"id": "j", "statements": RUSTY_FERRY, "extra": list(extra), "queries": [{"id": "q", "q": question}]}
        res = CH.run_job(job, {"target": CH.MASTER, "statements": [], "rules": list(rules)} if rules else None)
        return res, CH.tv(res["results"]["q"])

    def test_the_engine_refuses_the_family_as_written(self):
        with self.assertRaises(Exception):
            ANS.chainer().add_atom(RUSTY)

    def test_a_class_family_fires_through_its_instance(self):
        res, tv = self.ask(self.CORRODED)
        self.assertTrue(tv is None or tv[1] < 0.1, tv)                                  # nothing says it without the rule
        for how in ({"extra": [RUSTY]}, {"rules": [RUSTY]}):
            res, tv = self.ask(self.CORRODED, **how)
            self.assertEqual((res["refused"], res["instances"]), ([], {"r_rusty": 1}), how)
            self.assertEqual(tv[0], 1.0, how)
            self.assertGreater(tv[1], 0.9, how)
            self.assertIn("r_rusty__i1", res["results"]["q"][0])                        # the proof names the instance

    def test_a_rule_over_a_ground_class_fires_as_a_statement_of_the_job(self):
        res, tv = self.ask("(: $prf (Member sk_ferry_1 (Narrow wreck (Mod harbour))) $tv)", extra=[WRECK])
        self.assertEqual(res["refused"], [])
        self.assertEqual(tv[0], 1.0)
        self.assertGreater(tv[1], 0.9)


if __name__ == "__main__":
    unittest.main()
