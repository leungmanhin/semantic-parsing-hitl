"""A PROPOSED CATALOG CHANGE, CHECKED WITHOUT A MODEL CALL — the free half of the change procedure (PROPOSING.md).

A proposal is a tree that differs from a BASE, the commit it was written against. ``check`` shows what the difference
does to everything that is already there and stops what a proposal may not do. It calls no model, writes nothing into
either tree, and its report holds no time and no path of the machine, so a second run on the same two trees writes the
same bytes: whoever receives a proposal applies its patch to a fresh copy of the base, runs the check again and
compares the two reports.

    python -m tmpl.propose regenerate                    # after an edit: the generated files, in the order they need
    python -m tmpl.propose check --base <commit | directory> --out DIR [--targets TARGETS.jsonl]
                                 [--maintainer] [--no-tests] [--keep-rows]
    python -m tmpl.propose accept --handback DIR --work DIR [--base <commit>]      # a received proposal, checked again
    python -m tmpl.propose show "<a case's sentence>"    # what the catalog's cases with that sentence emit
    python -m tmpl.propose show --reading TARGET.json    # one target object from a file outside the tree: what its
                                                         # intended reading gives, read after its context

THE GATES (``check`` FAILS when one of them does)

  scope       a proposal is DATA: it changes template files (``catalog/<id>.yaml``), ADDS heads to
              ``atom-type-substrates.json`` (plain names, the keys a head has) and carries the generated files that
              follow. It may REWORD the shared prompt text (``catalog/_general.yaml``) — never the parts that say what
              a reply looks like (``output_contract``, ``unmapped``, ``gap_codes``, ``issues``), which consumers' code
              reads; a rewording is marked in the verdict line and shown old against new, and its paid test is the
              whole suite, since every sentence is read with that text. The rest is the maintainer's and is
              described in a proposal's report, never changed by it: the code (``tmpl/``, ``semantic-parse.py``), a
              test or any other file, a head that exists, ``rules.yaml``, ``modes/``, a template's removal, and the
              stored run records (``suite/``) — and whatever differs in the clone outside ``templates/``.
              ``--maintainer`` lists such changes instead of failing on them, and then every difference below is
              listed whichever template it is in. When the tree holds a file that could be code and is no part of
              a proposal, the check names it and STOPS before it runs anything of the tree.
  generated   the generated files are what the generators write from the proposal's sources (``regenerate``).
  catalog     ``python -m tmpl.suite check`` finds nothing (every example emits; no overlap, no leak between the
              prompt's examples and the held-out cases, no quote of the prompt in a case).
  records     every stored run record — a reply a model gave under the base — is scored under the base and under the
              proposal. A difference in a record whose reply uses none of the templates the proposal touches is a
              failure. One that passed and fails under the proposal although it uses a touched template is LISTED:
              its case has to be collected again, which is a paid call the maintainer decides on.
  examples    every example of the base emits under the proposal what it emitted under the base. A difference in an
              example that uses no touched template is a failure; an example of a touched template that was edited
              or removed is LISTED by name, to be accounted for in the proposal's report. Every example of the
              proposal emits, and a NEW template carries at least one example the prompt shows, three held-out
              cases that fire it and one held-out case of what it must not claim (abstain or contrast). No name is
              in both an example the prompt shows and a held-out case: each section keeps to its own cast.
  types       every example's statements type-check against the substrate (C9; needs the ``petta`` package), and so
              does a target's intended reading — one read after a context together with its context.
  lowerings   every example is written for each consumer (the engine targets, the claim forms) without an error
              the base did not have; a case read after a context as its text is, the context's instances first.
  targets     with ``--targets``: for each target sentence the INTENDED reading — a reply written by hand in the
              parser's own format, spans included — passes the validator under the proposal, and its verdict agrees
              with what the base can express (below). When the proposal changes a template or the shared text, a
              target under ``COVERED``, ``SHARED``, ``EXTEND`` or ``NEW`` is a held-out case of the proposal that expects the intended
              reading — so a collect measures it — and never an example the prompt shows. A target whose sentence
              must stay out of the catalog (``keep_out``) is nowhere in the catalog's files or the rendered prompt;
              neither are the sentences of its context, nor those named under ``keep_out_also``. Its ``stand_ins``
              are held-out cases that fire, each read after as many context sentences as the target, and at least
              one of them gives the statements of the intended reading with nothing but the names changed.
  tests       every ``tests/test_*.py`` passes.

A gate that could not run (no ``petta`` package, ``--no-tests``) makes the result INCOMPLETE, never a pass. What a
proposal does to what was there without failing a gate — an example edited or removed, a stored record that passed
and now fails, an advisory finding on an intended reading — is listed under TO ACCOUNT FOR: each line is answered in
the proposal's report and weighed by whoever accepts it. NOT COVERED BY THIS RUN names what a pass does not include:
the model's reading, the test files that need an engine when none is installed, and the tests that a file skipped
while it ran its others (a test of a rule the installed engine has no means for).

TARGETS.jsonl — one object a line:

  {"id": "t1", "text": "<the sentence>", "verdict": "NEW",
   "context": [{"text": …, "instances": […]}],        optional: the earlier sentences of its text, as in a catalog case
   "reference_time": "2026-03-14",                    optional
   "stand_in": true,                                  optional: an invented sentence in place of one that is private
   "keep_out": true, "stand_ins": ["<sentence>", …],  optional: the sentence comes from a dataset or from another team's
                                                      test set and must not enter the catalog; the invented
                                                      sentences that are the proposal's held-out cases for it
   "keep_out_also": ["<sentence>", …],                optional, with keep_out: the other sentences of its text, which
                                                      stay out with it (its context sentences do without being named)
   "reported": {"instances": […], "unmapped": […]},   optional: the parser's reply as it was received (left out when
                                                      there is none)
   "reporter_says": "<the reporter's own summary>",   optional
   "reported_with": {"commit": …, "manifest": …, "model": …, "mode": …},     optional: in the reporter's own words
   "intended": {"instances": […], "unmapped": […]}}   the reading the proposal means the parser to give

VERDICTS: ``COVERED`` (the base already expresses the intended reading, whatever the prompt's wording steered the
parser to: the proposal rewords what steers — a boundary line, a trigger phrase, a slot's doc, an example — or changes
nothing), ``EXTEND`` (a template that exists gains a slot, a value or a shape; a value outside the ones a slot's doc
names counts, whatever the validator lets through), ``NEW`` (a new template), ``SHARED`` (the cause is a line of the shared prompt text, which the proposal
rewords), ``MAINTAINER`` (the reading needs what a proposal may not change), ``NOT-A-GAP`` (the reported reply is right
as it stands), ``UNDECIDED`` (more than one faithful representation: the options are in the report). Under ``COVERED``,
``SHARED`` and ``NOT-A-GAP`` the intended reading must give the same statements under the base as under the proposal;
under ``EXTEND`` and ``NEW`` it must not.

ACCEPT is the maintainer's first step with a proposal that was handed back (``change.patch``, ``targets.jsonl``,
``check/``). A hand-back is data from outside: the patch is REFUSED, before anything is applied or run, when it
reaches beyond a proposal's files (a test, a script or any other file would be code run here), deletes or renames
a file, changes a mode or carries a binary. Its source files are then applied to a fresh clone of this repository
at the base, the generated files are made THERE (never taken from the patch), the base's own check is run, and its
report is compared with the one handed back: the same bytes, or the differences. What it does not do: it does not
make the content of a template safe to believe — that is what reading the report, the paid test and the decision
are for.

WHAT THE CHECK CANNOT SHOW: that a model, given the changed prompt, gives the intended reading, or reads the other
cases as before. That takes parses, which are paid; the report's last section counts the calls a re-collection of
what the proposal touches would take: three runs of every new case, of every case of a template whose TEXT IN THE
PROMPT changes, and of every case whose stored replies use such a template. A template whose file changed and whose
text in the prompt reads as before — a held-out case added, a note, a comment — is read by the parser as it was: it
is named, and none of its cases is counted for it.

Exit status: 0 pass · 1 fail (accept: refused, not applicable or not reproduced) · 3 incomplete · 2 the command could
not run.  Tests: ``python tests/test_propose.py``.
"""
import argparse
import collections
import difflib
import fnmatch
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
REPO = os.path.abspath(os.path.join(TEMPLATES, os.pardir))
WORKER = os.path.join(HERE, "_propose_rows.py")
BOOT = "import runpy, sys; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')"
#: The generators, in the order a change needs them: the illustration blocks are part of the catalog the prompt is
#: rendered from, and the manifest is written last, over everything.
GENERATORS = ("tmpl.gen_substrate", "tmpl.refresh_illustrations", "tmpl.render_prompt", "tmpl.rules", "tmpl.manifest")
BESIDE = ("semantic-parse.py", "suite.py")                  # the repository's files outside templates/ that are code
VERDICTS = ("COVERED", "EXTEND", "NEW", "SHARED", "MAINTAINER", "NOT-A-GAP", "UNDECIDED")
SAME_AT_BASE = ("COVERED", "SHARED", "NOT-A-GAP")           # the base expresses the intended reading
NOT_AT_BASE = ("EXTEND", "NEW")                             # it does not
NEEDS_CASE = ("COVERED", "SHARED", "EXTEND", "NEW")         # the proposal claims the target: a held-out case measures it
MAINTAINER_ZONES = {"code": "code", "rules": "the background rules", "modes": "a mode's instruction",
                    "records": "stored run records and scores", "test": "a test, which is code",
                    "other": "no part of a proposal"}
SUSPECT_ZONES = ("code",)                                   # a change there can alter any row
#: The parts of the shared prompt text (``catalog/_general.yaml``) that say what a reply looks like: consumers' code
#: reads them, so a proposal that rewords the shared text leaves them alone.
RESERVED_SHARED = ("title", "output_contract", "unmapped", "gap_codes", "issues")
HEAD_KEYS = {"kind", "arity", "arg_types", "out", "opaque", "gloss", "variadic", "status"}   # what a proposed head sets
RUNS = 3                                                    # the runs a collect makes of a case
LISTED = 40                                                 # rows a list of the report shows; all are in check.json
FLOOR = {"shown": 1, "held_out": 3, "boundary": 1}          # the least a NEW template is tested with
FLOOR_NAMES = {"shown": "example the prompt shows", "held_out": "held-out cases that fire it",
               "boundary": "held-out case of what it must NOT claim (abstain or contrast)"}


# --------------------------------------------------------------------------
# the two trees
# --------------------------------------------------------------------------


def run(cmd: list, cwd: str) -> tuple[int, str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def regenerate(templates: str = TEMPLATES) -> list[dict]:
    """The generated files of a tree, rewritten in the order they depend on each other."""
    out = []
    for module in GENERATORS:
        rc, text = run([sys.executable, "-m", module], templates)
        out.append({"module": module, "exit": rc, "said": (text.strip().splitlines() or [""])[-1][:200]})
        if rc:
            break
    return out


def export_base(base: str, dest: str, repo: str = REPO) -> str:
    """The base tree's ``templates/`` folder: a directory as it is (a repository root or its ``templates/``), or a
    commit of this repository exported into ``dest``."""
    if os.path.isdir(base):
        root = os.path.abspath(base)
        return root if os.path.isdir(os.path.join(root, "tmpl")) else os.path.join(root, "templates")
    p = subprocess.run(["git", "-C", repo, "archive", "--format=tar", base, "templates", *BESIDE],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode:
        raise SystemExit(f"error: --base {base!r} is neither a directory nor a commit of this repository: "
                         f"{p.stderr.decode(errors='replace').strip()[:300]}")
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tar:
        try:
            tar.extractall(dest, filter="data")
        except TypeError:                                   # a Python without extraction filters
            tar.extractall(dest)
    return os.path.join(dest, "templates")


def base_name(base: str, repo: str = REPO) -> str:
    """How the report names the base: a commit by its full hash, however it was given (``HEAD``, a branch, a short
    hash), so two runs on the same trees write the same report."""
    if os.path.isdir(base):
        return "a directory"
    p = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", "--quiet", base + "^{commit}"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return p.stdout.decode().strip() or base


def _sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_files(templates: str) -> dict:
    """{path relative to ``templates/``: sha256} of a tree's files, ``../semantic-parse.py`` and ``../suite.py``
    included. In a git working tree: what git tracks or would track (so byte-code caches and ignored outputs stay
    out); elsewhere every file but the caches."""
    root = os.path.dirname(templates)
    names = None
    if os.path.exists(os.path.join(root, ".git")):
        p = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--",
                            "templates", *BESIDE], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if p.returncode == 0:
            names = [n for n in p.stdout.decode().split("\0") if n]
    if names is None:
        names = [b for b in BESIDE if os.path.exists(os.path.join(root, b))]
        for folder, dirs, files in os.walk(templates):
            dirs[:] = sorted(d for d in dirs if d != "__pycache__" and not d.startswith("."))
            names += [os.path.relpath(os.path.join(folder, f), root) for f in sorted(files) if not f.endswith(".pyc")]
    out = {}
    for name in names:
        path = os.path.join(root, name)
        if os.path.isfile(path):
            out[os.path.relpath(path, templates).replace(os.sep, "/")] = _sha(path)
    return out


def outside_changes(base: str, repo: str = REPO) -> dict:
    """What differs from the base commit OUTSIDE ``templates/`` and the code files beside it — paths as seen from
    ``templates/`` (``../README.md``). A proposal lives in ``templates/``; a scratch file or a report left elsewhere in
    the clone would ride along in its patch. Nothing when this is no git working tree or the base is a directory."""
    out = {"added": [], "changed": []}
    if os.path.isdir(base) or not os.path.exists(os.path.join(repo, ".git")):
        return out
    beyond = [".", ":(exclude)templates"] + [f":(exclude){b}" for b in BESIDE]
    for key, cmd in (("changed", ["diff", "--name-only", "-z", base, "--"]),
                     ("added", ["ls-files", "-z", "--others", "--exclude-standard", "--"])):
        p = subprocess.run(["git", "-C", repo] + cmd + beyond, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if p.returncode == 0:
            out[key] = sorted("../" + n for n in p.stdout.decode().split("\0") if n)
    return out


def zone(path: str) -> str:
    """What kind of file a path (relative to ``templates/``) is, for the scope gate."""
    if path == "catalog/_general.yaml":
        return "shared"
    if fnmatch.fnmatch(path, "catalog/*.yaml"):
        return "template"
    if path.startswith("generated/"):
        return "generated"
    if path.startswith("suite/"):
        return "records"
    if path.startswith("tests/"):
        return "test"
    if path.startswith("tmpl/") or path in ("../" + b for b in BESIDE):
        return "code"
    if path == "atom-type-substrates.json":
        return "substrate"
    if path == "rules.yaml":
        return "rules"
    if path.startswith("modes/"):
        return "modes"
    return "other"


def file_changes(base: dict, prop: dict) -> dict:
    """{"added" | "changed" | "removed": [paths]} between two ``tree_files`` results."""
    return {"added": sorted(p for p in prop if p not in base),
            "changed": sorted(p for p in prop if p in base and prop[p] != base[p]),
            "removed": sorted(p for p in base if p not in prop)}


def head_problems(name, entry) -> list[str]:
    """Why an ADDED head is not one a proposal may add. Its name and its types are written into the declarations the
    type checker loads, so they are plain names; its entry holds the keys a head has; its gloss is one line."""
    out = []
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", str(name)):
        out.append(f"atom-type-substrates.json: the head name {name!r} is not a plain name")
    if not isinstance(entry, dict):
        return out + [f"atom-type-substrates.json: the entry of {name} is not a mapping"]
    if set(entry) - HEAD_KEYS:
        out.append(f"atom-type-substrates.json: the head {name} sets what a proposal does not: " + ", ".join(sorted(set(entry) - HEAD_KEYS)))

    def names(v):
        return [v] if isinstance(v, str) else [x for i in v for x in names(i)] if isinstance(v, list) else []

    for key in ("kind", "arg_types", "out", "status"):
        bad = [x for x in names(entry.get(key)) if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_|-]*", x)]
        if bad:
            out.append(f"atom-type-substrates.json: the head {name}: {key} holds {bad[0]!r}, which is not a plain name")
    if "\n" in str(entry.get("gloss") or ""):
        out.append(f"atom-type-substrates.json: the head {name}: its gloss runs over more than one line")
    return out


def substrate_delta(base: dict, prop: dict) -> dict:
    """How the typed substrate differs: heads added (and what is wrong with one of them), heads changed or removed,
    and its other parts."""
    b, p = base.get("heads") or {}, prop.get("heads") or {}
    added = sorted(h for h in p if h not in b)
    return {"added": added,
            "problems": [x for h in added for x in head_problems(h, p[h])],
            "changed": sorted(h for h in p if h in b and p[h] != b[h]),
            "removed": sorted(h for h in b if h not in p),
            "other": sorted(k for k in set(base) | set(prop) if k != "heads" and base.get(k) != prop.get(k))}


def shared_delta(base: dict, prop: dict) -> dict:
    """How the shared prompt text (``catalog/_general.yaml``, parsed) differs: the sections reworded, the parts that
    say what a reply looks like (``RESERVED_SHARED``), and sections added or removed."""
    differ = sorted(k for k in set(base) | set(prop) if base.get(k) != prop.get(k))
    return {"changed": [k for k in differ if k in base and k in prop and k not in RESERVED_SHARED],
            "reserved": [k for k in differ if k in RESERVED_SHARED],
            "sections": [k for k in differ if (k in base) != (k in prop) and k not in RESERVED_SHARED]}


def scope(changes: dict, substrate: dict | None, maintainer: bool = False, shared: dict | None = None) -> dict:
    """The scope gate over the changed files. ``touched`` / ``new``: the templates the proposal changes / adds;
    ``shared``: the sections of the shared prompt text it rewords (``shared_delta``); ``failures``: what a proposal may
    not change; ``listed``: what is shown to whoever accepts it; ``suspect``: a change that can alter the reading of
    any row (then no difference is waved through as a touched template's)."""
    out = {"touched": [], "new": [], "shared": [], "failures": [], "listed": [], "suspect": False}
    hold = out["listed"] if maintainer else out["failures"]
    for how in ("added", "changed", "removed"):
        for path in changes[how]:
            z = zone(path)
            if z == "template":
                tid = os.path.basename(path)[:-5]
                if how == "removed":
                    hold.append(f"template {tid} is removed ({path})")
                    out["suspect"] = True
                else:
                    out["new" if how == "added" else "touched"].append(tid)
            elif z == "shared" and how != "changed":
                hold.append(f"{path} is {how}: the shared prompt text")
                out["suspect"] = True
            elif z in MAINTAINER_ZONES:
                hold.append(f"{path} is {how}: {MAINTAINER_ZONES[z]}")
                out["suspect"] = out["suspect"] or z in SUSPECT_ZONES
    if shared is not None:
        if shared.get("error"):
            out["failures"].append(f"catalog/_general.yaml does not load: {shared['error']}")
        if shared["reserved"]:
            hold.append("catalog/_general.yaml: what a reply looks like is changed (" + ", ".join(shared["reserved"])
                        + "): consumers' code reads it")
        if shared["sections"]:
            hold.append("catalog/_general.yaml: a section is added or removed: " + ", ".join(shared["sections"]))
        if shared["changed"]:
            out["shared"] = list(shared["changed"])
            out["listed"].append("THE SHARED PROMPT TEXT is reworded, in: " + ", ".join(shared["changed"]))
        elif not (shared["reserved"] or shared["sections"] or shared.get("error")):
            out["listed"].append("catalog/_general.yaml differs in comments or layout only")
    if substrate:
        if substrate["added"]:
            out["listed"].append("heads added to the substrate: " + ", ".join(substrate["added"]))
        out["failures"].extend(substrate.get("problems") or [])
        for key, what in (("changed", "a head that exists is changed"), ("removed", "a head is removed"),
                          ("other", "a part of the substrate other than its heads is changed")):
            if substrate[key]:
                hold.append(f"atom-type-substrates.json: {what}: " + ", ".join(substrate[key]))
                out["suspect"] = True
    return out


def stale_generated(templates: str, work: str) -> tuple[list[str], str | None]:
    """The generated files (and the illustration blocks inside the template files) that are not what the generators
    write from this tree's sources — the sources are copied, generated afresh, and compared —, and the generator that
    fails on them, if one does."""
    copy = os.path.join(work, "templates")
    os.makedirs(copy)
    for name in ("catalog", "generated", "tmpl", "modes"):
        if os.path.isdir(os.path.join(templates, name)):
            shutil.copytree(os.path.join(templates, name), os.path.join(copy, name), ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("atom-type-substrates.json", "rules.yaml"):
        shutil.copy(os.path.join(templates, name), os.path.join(copy, name))
    for b in BESIDE:                                         # the manifest hashes the emitter's files only, but be whole
        if os.path.exists(os.path.join(os.path.dirname(templates), b)):
            shutil.copy(os.path.join(os.path.dirname(templates), b), os.path.join(work, b))
    steps = regenerate(copy)
    if steps[-1]["exit"]:
        return [], f"{steps[-1]['module']} fails on this tree: {steps[-1]['said']}"
    stale = []
    for folder in ("generated", "catalog"):
        names = set(os.listdir(os.path.join(copy, folder))) | set(os.listdir(os.path.join(templates, folder)))
        for name in sorted(n for n in names if n != "__pycache__"):
            a, b = os.path.join(templates, folder, name), os.path.join(copy, folder, name)
            if not (os.path.isfile(a) and os.path.isfile(b)) or _sha(a) != _sha(b):
                stale.append(f"{folder}/{name}")
    return stale, None


def rows_of(templates: str, raw_dir: str, out: str, targets: str | None) -> tuple[dict, dict]:
    """One tree's rows (``_propose_rows``): ({row id: row}, the worker's counts)."""
    rc, text = run([sys.executable, "-c", BOOT, WORKER, raw_dir, out] + ([targets] if targets else []), templates)
    if rc:
        raise SystemExit(f"error: the rows of {templates} could not be made:\n{text[-2000:]}")
    counts = json.loads(text.strip().splitlines()[-1])
    with open(out, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    return {r["id"]: r for r in rows}, counts


# --------------------------------------------------------------------------
# old against new
# --------------------------------------------------------------------------


def delta(old, new) -> list[str]:
    """What two lists of statements do not share, as ``- old`` / ``+ new`` lines."""
    old, new = [str(x) for x in old or []], [str(x) for x in new or []]
    return [f"- {x}" for x in old if x not in new] + [f"+ {x}" for x in new if x not in old]


def said(row: dict) -> list:
    """What a row states or asks."""
    return row.get("statements") or row.get("queries") or []


def compare(base: dict, prop: dict, touched: set, suspect: bool = False) -> dict:
    """The rows of the base against the rows of the proposal. ``touched``: the templates the proposal changes or
    adds. A difference in a row that uses none of them is ``unexpected`` — a failure; with ``suspect`` (a change to
    the code or the shared text) nothing is unexpected and every difference is listed."""
    out = {"records": {"n": 0, "same": 0, "restated": [], "broken": [], "mended": [], "orphaned": [], "other": []},
           "examples": {"n": 0, "same": 0, "changed": [], "removed": [], "added": []},
           "unexpected": [], "unemitted": [], "lowering": [], "untyped": []}

    def uses(b, p):
        return bool((set((b or {}).get("fired") or []) | set((p or {}).get("fired") or [])) & touched)

    for rid, b in base.items():
        kind = rid.split(" ", 1)[0]
        p = prop.get(rid)
        if kind == "record":
            rec = out["records"]
            rec["n"] += 1
            if p == b:
                rec["same"] += 1
                continue
            entry = {"id": rid, "text": b.get("text"), "fired": sorted(set(b.get("fired") or []) | set((p or {}).get("fired") or []))}
            if p is None or p.get("orphan"):
                rec["orphaned"].append(entry)
            elif b.get("pass") and not p.get("pass"):
                rec["broken"].append({**entry, "reasons": p.get("reasons") or [p.get("error")], "delta": delta(said(b), said(p))})
            elif not b.get("pass") and p.get("pass"):
                rec["mended"].append(entry)
            elif b.get("pass") and p.get("pass"):
                rec["restated"].append({**entry, "delta": delta(said(b), said(p))})
            else:
                rec["other"].append({**entry, "delta": delta(said(b), said(p))})
            if not suspect and not uses(b, p):
                out["unexpected"].append(f"{rid} differs and uses no touched template ({', '.join(entry['fired'])}): \"{b.get('text')}\"")
        elif kind == "example":
            ex = out["examples"]
            ex["n"] += 1
            if p == b:
                ex["same"] += 1
                continue
            entry = {"id": rid, "text": b.get("text"), "category": b.get("category")}
            if p is None:
                ex["removed"].append(entry)
            else:
                ex["changed"].append({**entry, "delta": delta(said(b), said(p)),
                                      "other": sorted(k for k in set(b) | set(p) if b.get(k) != p.get(k) and k not in ("statements", "queries"))})
            if not suspect and not uses(b, p):
                out["unexpected"].append(f"{rid} differs and uses no touched template: \"{b.get('text')}\"")
    for rid, p in prop.items():
        if not rid.startswith("example "):
            continue
        b = base.get(rid)
        if b is None:
            out["examples"]["added"].append(p)
        if p.get("error") and p.get("error") != (b or {}).get("error"):
            out["unemitted"].append(f"{rid} does not emit: {p['error']}")
        for consumer in ("master", "clerk"):
            err = (p.get(consumer) or {}).get("error")
            if err and err != ((b or {}).get(consumer) or {}).get("error"):
                out["lowering"].append(f"{rid}: the lowering '{consumer}' raises: {err}")
        if p.get("type_findings"):
            out["untyped"].append(f"{rid} does not type: " + "; ".join(str(f.get("detail") or f) for f in p["type_findings"])[:300])
    return out


def catalog_text(templates: str) -> dict:
    """{file: its text in lower case, white space collapsed} for the catalog's files and the rendered prompt: where
    a sentence that must stay out of the catalog is looked for."""
    out = {}
    for folder, pattern in (("catalog", "*.yaml"), ("generated", "PROMPT_CATALOG.txt")):
        where = os.path.join(templates, folder)
        for name in sorted(os.listdir(where)) if os.path.isdir(where) else []:
            if fnmatch.fnmatch(name, pattern):
                with open(os.path.join(where, name), encoding="utf-8") as fh:
                    out[f"{folder}/{name}"] = " ".join(fh.read().lower().split())
    return out


def prompt_sections(text: str) -> dict:
    """{template id: its section of the rendered prompt}, from its ``### <id> — <title>`` line to the next heading."""
    out, tid, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^### (\S+) — ", line)
        if m or line.startswith("## ") or line.startswith("### "):
            if tid is not None:
                out[tid] = "\n".join(buf)
            tid, buf = (m.group(1), [line]) if m else (None, [])
        elif tid is not None:
            buf.append(line)
    if tid is not None:
        out[tid] = "\n".join(buf)
    return out


def reworded(base: dict, prop: dict, touched: set) -> set:
    """The touched templates whose text in the prompt differs (``prompt_sections`` of both trees); a new template's is
    all new. A template whose file changed and whose section reads as before is read by the parser as it was."""
    return {t for t in touched if t not in base or t not in prop or base[t] != prop[t]}


def shape(statements) -> tuple:
    """Statements with their names blanked — the labels gone; every symbol, word, number and string a ``_``; a skolem
    function ``sk_`` —, their heads, their nesting, their variables and their truth values as they are, in a fixed
    order: what two readings of one construction share when their words differ."""
    out = []
    for st in statements or []:
        tokens = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', str(st))
        if tokens[:2] == ["(", ":"] and len(tokens) > 4:      # (: label term truth): the label is a name too
            tokens = tokens[3:-1]
        heads, kept, opened = [], [], False
        for tok in tokens:
            if tok == "(":
                kept.append(tok)
                heads.append(None)
                opened = True
                continue
            if tok == ")":
                kept.append(tok)
                if heads:
                    heads.pop()
            elif opened:                                      # the first atom after "(": the head
                heads[-1] = tok
                kept.append("sk_" if tok.startswith("sk_") else tok)
            elif tok.startswith("$") or (heads and heads[-1] in ("STV", "CTV", "Band")):
                kept.append(tok)
            else:
                kept.append("_")
            opened = False
        out.append(" ".join(kept).replace("( ", "(").replace(" )", ")"))
    return tuple(sorted(out))


def _squeeze(sentence) -> str:
    """A sentence as it is looked for in the catalog's files: lower case, white space collapsed, no closing mark."""
    return " ".join(str(sentence or "").lower().split()).rstrip(".!?")


def targets_gate(targets: list[dict], base: dict, prop: dict, advisory: tuple, changed: bool = False, same=None,
                 texts: dict | None = None) -> dict:
    """Each target's intended reading under the proposal, its verdict against what the base expresses and — when the
    proposal changes a template (``changed``) — its place among the proposal's held-out cases: a target the proposal
    claims to cover is a case that expects the intended reading (``same(a, b)``: two lists of statements say the same;
    equality unless given), so a collect measures it, and it is never an example the prompt shows."""
    out = {"failures": [], "targets": [], "account": []}
    same = same or (lambda a, b: a == b)
    cases = {}
    for rid, r in prop.items():
        if rid.startswith("example "):
            cases.setdefault((r.get("text"), r.get("context") or 0), []).append(r)
    seen = set()
    for t in targets:
        tid = str(t.get("id"))
        entry = {"id": tid, "text": t.get("text"), "verdict": t.get("verdict"), "stand_in": bool(t.get("stand_in")),
                 "reported_with": t.get("reported_with"), "reporter_says": t.get("reporter_says"),
                 "context": [c.get("text") for c in t.get("context") or []]}
        out["targets"].append(entry)
        if tid in seen:
            out["failures"].append(f"target {tid}: the id is used twice")
        seen.add(tid)
        if t.get("verdict") not in VERDICTS:
            out["failures"].append(f"target {tid}: the verdict {t.get('verdict')!r} is none of {', '.join(VERDICTS)}")
        if not isinstance(t.get("stand_in", False), bool):    # two keys one letter apart
            out["failures"].append(f"target {tid}: `stand_in` (true or false) marks a target that is itself an invented stand-in for a "
                                   "private sentence; the invented sentences that are a keep_out target's cases go under `stand_ins`")
        stand_ins, also = t.get("stand_ins"), t.get("keep_out_also")
        if stand_ins is not None and not (isinstance(stand_ins, list) and all(isinstance(x, str) for x in stand_ins)):
            out["failures"].append(f"target {tid}: `stand_ins` is the list of the invented sentences that are the proposal's cases for a "
                                   "target that stays out (`stand_in`, true or false, marks a target that is itself invented)")
            stand_ins = []
        if also is not None and not (isinstance(also, list) and all(isinstance(x, str) for x in also)):
            out["failures"].append(f"target {tid}: `keep_out_also` is a list of sentences — the other sentences of the target's text, "
                                   "which stay out of the catalog with it")
            also = []
        for which in ("reported", "intended"):
            entry[which] = {"base": base.get(f"target {tid}/{which}"), "proposal": prop.get(f"target {tid}/{which}")}
        b, p = entry["intended"]["base"], entry["intended"]["proposal"]
        if p is None:
            if t.get("verdict") in SAME_AT_BASE + NOT_AT_BASE:
                out["failures"].append(f"target {tid}: the verdict {t.get('verdict')} needs an intended reading")
            continue
        hard = [f for f in p.get("findings") or [] if f.get("kind") not in advisory]
        if p.get("error") or p.get("status") != "ok" or hard:
            why = p.get("error") or "; ".join(f"{f.get('kind')}: {f.get('detail') or f.get('message') or ''}" for f in hard)[:400] or p.get("status")
            out["failures"].append(f"target {tid}: the intended reading does not pass under the proposal: {why}")
        entry["at_base"] = bool(b) and not b.get("error") and b.get("status") == "ok" and said(b) == said(p)
        if t.get("verdict") in SAME_AT_BASE and not entry["at_base"]:
            out["failures"].append(f"target {tid}: verdict {t['verdict']}, but the base does not give these statements for the intended reading")
        if t.get("verdict") in NOT_AT_BASE and entry["at_base"]:
            out["failures"].append(f"target {tid}: verdict {t['verdict']}, but the base already gives these statements for the intended reading")
        soft = [f for f in p.get("findings") or [] if f.get("kind") in advisory]
        if soft:
            out["account"].append(f"target {tid}: the intended reading has {len(soft)} advisory finding(s): " + ", ".join(sorted({f.get('kind') for f in soft})))
        if p.get("unmapped"):
            out["account"].append(f"target {tid}: the intended reading leaves {len(p['unmapped'])} span(s) unmapped")
        if (p.get("clerk") or {}).get("kept"):
            out["account"].append(f"target {tid}: the claim forms keep {p['clerk']['kept']} record(s) of the intended reading aside: "
                                  "a consumer of that lowering does not get them")
        mine = cases.get((t.get("text"), len(t.get("context") or [])), [])
        if t.get("keep_out"):                                 # its sentence stays out: the stand-ins are the cases
            entry["keep_out"] = True
            needle = _squeeze(t.get("text"))
            found = [r["id"] for r in mine] + [name for name, text in sorted((texts or {}).items()) if needle and needle in text]
            if found:
                out["failures"].append(f"target {tid}: its sentence must stay out of the catalog, but it is in {', '.join(found)}")
            around = [("a sentence of its context", c.get("text")) for c in t.get("context") or [] if isinstance(c, dict)] \
                + [("a sentence named under keep_out_also", s_) for s_ in also or []]
            for what, sentence in around:                     # what came with it from the same text stays out with it
                where = [name for name, text in sorted((texts or {}).items()) if _squeeze(sentence) and _squeeze(sentence) in text]
                if where:
                    out["failures"].append(f"target {tid}: {what} must stay out of the catalog with it, but \"{sentence}\" is in {', '.join(where)}")
            n_ctx = len(t.get("context") or [])

            def fires(rs):
                return [r for r in rs if r.get("section") == "held_out" and r.get("category") != "abstain"]

            stand = [(s_, fires(cases.get((s_, n_ctx), []))) for s_ in stand_ins or []]
            entry["case"] = [r["id"] for _, rs in stand for r in rs]
            entry["alike"] = [r["id"] for _, rs in stand for r in rs if shape(said(r)) == shape(said(p))]
            if changed and t.get("verdict") in NEEDS_CASE:
                if not stand:
                    out["failures"].append(f"target {tid}: verdict {t['verdict']} and the proposal changes a template, but it names no stand-in")
                for s_, rs in stand:
                    if rs:
                        continue
                    other = sorted(k[1] for k, v in cases.items() if k[0] == s_ and fires(v))
                    if other:
                        out["failures"].append(f"target {tid}: its stand-in \"{s_}\" is a held-out case read after {other[0]} sentence(s) of "
                                               f"context, the target after {n_ctx}: a stand-in is read after as many sentences as its target "
                                               "(invented ones)")
                    else:
                        out["failures"].append(f"target {tid}: its stand-in \"{s_}\" is no held-out case of the proposal that fires "
                                               "(an abstain case measures nothing of the reading)")
                if entry["case"] and not entry["alike"] and not p.get("question"):
                    out["failures"].append(f"target {tid}: none of its stand-ins gives the statements of the intended reading, the names aside "
                                           f"({', '.join(entry['case'])}): a stand-in is the target's construction in invented words")
            continue
        if any(r.get("section") == "shown" for r in mine):
            out["failures"].append(f"target {tid}: its sentence is an example the prompt shows; a target is a held-out case")
        held = [r for r in mine if r.get("section") == "held_out"]
        entry["case"] = [r["id"] for r in held]
        if changed and t.get("verdict") in NEEDS_CASE:
            if not held:
                out["failures"].append(f"target {tid}: verdict {t['verdict']} and the proposal changes a template, but its sentence is no held-out case of the proposal")
            elif not p.get("question") and not any(r.get("category") != "abstain" and same(said(r), said(p)) for r in held):
                out["failures"].append(f"target {tid}: its held-out case ({held[0]['id']}) expects other statements than the intended reading")
    return out


def floor(prop: dict, new: list) -> list[str]:
    """What a NEW template lacks of the least a template is tested with: ``FLOOR``."""
    out = []
    for tid in sorted(new):
        mine = [r for rid, r in prop.items() if rid.startswith("example ") and r.get("template") == tid]
        have = {"shown": sum(1 for r in mine if r.get("section") == "shown" and r.get("category") != "abstain"),
                "held_out": sum(1 for r in mine if r.get("section") == "held_out" and r.get("category") != "abstain"),
                "boundary": sum(1 for r in mine if r.get("section") == "held_out" and r.get("category") in ("abstain", "contrast"))}
        lacks = [f"{FLOOR[k]} {FLOOR_NAMES[k]} (it has {have[k]})" for k in FLOOR if have[k] < FLOOR[k]]
        if lacks:
            out.append(f"the new template {tid} needs at least " + ", ".join(lacks))
    return out


def casts(prop: dict) -> list[str]:
    """Names that an example the prompt shows and a held-out case share. The two sections keep to their own cast of
    names and places, so that no case quotes the prompt."""
    seen = {"shown": {}, "held_out": {}}
    for rid, r in sorted(prop.items()):
        if rid.startswith("example ") and r.get("section") in seen:
            for name in r.get("names") or []:
                seen[r["section"]].setdefault(name, rid.split(" ", 1)[1])
    return [f"the name {name!r} is in an example the prompt shows ({seen['shown'][name]}) and in a held-out case "
            f"({seen['held_out'][name]}): each section keeps to its own cast" for name in sorted(set(seen["shown"]) & set(seen["held_out"]))]


def paid_scope(prop: dict, comparison: dict, touched: set, whole: bool = False, reworded: set | None = None) -> dict:
    """The cases a re-collection of what the proposal touches would send (each ``RUNS`` times). ``whole``: the shared
    prompt text is reworded, which every case is read with — the re-collection is every held-out case. ``reworded``:
    the touched templates whose text in the prompt changes (all of them, unless given); a template that was touched
    and reads as before is listed (``cases_only``) and only its new cases are counted."""
    quiet = set() if reworded is None else set(touched) - set(reworded)
    touched = set(touched) - quiet
    held = [r for rid, r in prop.items() if rid.startswith("example ") and r.get("section") == "held_out"]
    new = {r["id"] for r in comparison["examples"]["added"] if r.get("section") == "held_out"}
    own = {r["id"] for r in held if r.get("template") in touched} - new
    beside = {r["id"] for r in held if r["id"] not in new | own and set(r.get("fired") or []) & touched}
    for rid, r in prop.items():                               # a case whose stored replies use a touched template
        if rid.startswith("record ") and r.get("section") == "held_out" and set(r.get("fired") or []) & touched:
            example = f"example {r['template']}/held_out/{rid.split('/', 1)[1].split('.')[0]}"
            if example not in new | own:
                beside.add(example)
    n = {"new cases": len(new), "cases of the touched templates": len(own), "cases of other templates that use them": len(beside)}
    return {**n, "calls": RUNS * (len(held) if whole else sum(n.values())), "runs": RUNS, "whole": whole, "held_out": len(held),
            "cases_only": sorted(quiet)}


# --------------------------------------------------------------------------
# the report
# --------------------------------------------------------------------------


def _manifest_id(templates: str) -> str:
    try:
        with open(os.path.join(templates, "generated", "MANIFEST.json"), encoding="utf-8") as fh:
            return json.load(fh).get("id") or "?"
    except (OSError, ValueError):
        return "?"


def _prompt_chars(templates: str) -> int:
    try:
        with open(os.path.join(templates, "generated", "PROMPT_CATALOG.txt"), encoding="utf-8") as fh:
            return len(fh.read())
    except OSError:
        return 0


def _block(lines: list, items: list, indent: str = "    ") -> None:
    lines.extend(f"{indent}{x}" for x in items)


def _reading(lines: list, label: str, row: dict | None, advisory: tuple) -> None:
    if row is None:
        lines.append(f"- {label}: not given")
        return
    if row.get("error"):
        lines.append(f"- {label}: cannot be read — {row['error']}")
        return
    what = "queries" if row.get("question") else "statements"
    lines.append(f"- {label}: {row.get('status')} · {len(said(row))} {what} · type check: {row.get('typecheck')}"
                 f" · templates: {', '.join(row.get('fired') or []) or 'none'}")
    _block(lines, said(row))
    for u in row.get("unmapped") or []:
        lines.append(f"    unmapped {u.get('code')} «{u.get('span')}»" if isinstance(u, dict) else f"    unmapped {u}")
    for i in row.get("issues") or []:
        lines.append(f"    issue {json.dumps(i, ensure_ascii=False)[:300]}")
    for f in row.get("findings") or []:
        mark = "advisory" if f.get("kind") in advisory else "FINDING"
        lines.append(f"    {mark} {f.get('kind')}: {str(f.get('detail') or f.get('message') or '')[:300]}")
    for s in row.get("supersedes") or []:
        lines.append(f"    supersedes {json.dumps(s, ensure_ascii=False)}")
    for s in row.get("revisions") or []:
        lines.append(f"    revision {json.dumps(s, ensure_ascii=False)}")
    master = row.get("master") or {}
    if master.get("error"):
        lines.append(f"    for upstream master: ERROR {master['error']}")
    elif master:
        lines.append("    for upstream master:")
        _block(lines, (master.get("statements") or []) + (master.get("definitions") or []) + (master.get("queries") or []), "      ")
    clerk = row.get("clerk") or {}
    if clerk.get("error"):
        lines.append(f"    as claim forms: ERROR {clerk['error']}")
    elif clerk:
        lines.append(f"    as claim forms: {clerk.get('proposals', 0)} claims, {clerk.get('kept', 0)} records kept aside,"
                     f" {clerk.get('folded', 0)} inside a claim, {clerk.get('not_carried', 0)} not carried by design")


def render(res: dict) -> str:
    g = res["gates"]
    reworded = (res["changes"].get("shared") or {}).get("changed")
    lines = [f"# Proposal check: {res['verdict']}" + (f" · {len(res['account'])} item(s) to account for" if res["account"] else "")
             + (" · REWORDS THE SHARED PROMPT TEXT" if reworded else ""), "",
             f"base `{res['base']['name']}` (manifest {res['base']['manifest']}) → proposal (manifest {res['proposal']['manifest']})"
             + (" · run with --maintainer" if res["maintainer"] else ""), "",
             "No model was called. Every statement below is the emitter's output for instances written by hand — in an "
             "example of the catalog or in the targets file; none is a parse.", "", "## Gates", ""]
    for name in ("scope", "generated", "catalog", "records", "examples", "types", "lowerings", "targets", "tests"):
        gate = g[name]
        lines.append(f"- {name}: {gate['state']}" + (f" — {gate['note']}" if gate.get("note") else ""))
    lines += ["", "## Not covered by this run", ""] + [f"- {x}" for x in res.get("uncovered") or []]
    failures = [(name, f) for name in g for f in g[name].get("failures") or []]
    if failures:
        lines += ["", f"## Failures ({len(failures)})", ""]
        lines += [f"- [{name}] {f}" for name, f in failures]
    if res["account"]:
        lines += ["", f"## To account for in the proposal's report ({len(res['account'])})", "",
                  "None of these fails the check; each is a thing the proposal does to what was there, to be explained by "
                  "whoever proposes it and weighed by whoever accepts it.", ""]
        lines += [f"- {x}" for x in res["account"]]
    ch = res["changes"]
    lines += ["", "## What the proposal changes", "",
              f"- templates touched: {', '.join(ch['touched']) or 'none'}"]
    if res["paid"].get("cases_only"):
        lines.append(f"- of them, read by the parser as before — their text in the prompt is unchanged (a case, a note or a comment): "
                     f"{', '.join(res['paid']['cases_only'])}")
    lines += [f"- templates added: {', '.join(ch['new']) or 'none'}",
              f"- the prompt: {ch['prompt']['base']} → {ch['prompt']['proposal']} characters ({ch['prompt']['proposal'] - ch['prompt']['base']:+d},"
              f" {100.0 * (ch['prompt']['proposal'] - ch['prompt']['base']) / max(ch['prompt']['base'], 1):+.2f} %)"]
    for how in ("added", "changed", "removed"):
        if ch["files"][how]:
            lines.append(f"- files {how} ({len(ch['files'][how])}): {', '.join(ch['files'][how])}")
    lines += [f"- {x}" for x in ch["listed"]]
    if reworded:
        diff = ch["shared"]["diff"]
        lines += ["", "### The shared prompt text, old against new (`catalog/_general.yaml`)", ""]
        _block(lines, diff[:120])
        if len(diff) > 120:
            lines.append(f"    … and {len(diff) - 120} more lines: check.json")
    if res["targets"]:
        lines += ["", f"## Targets ({len(res['targets'])})"]
        for t in res["targets"]:
            lines += ["", f"### {t['id']} — {t['verdict']}" + (" (an invented stand-in for a private sentence)" if t["stand_in"] else "")
                      + (" (its sentence stays out of the catalog)" if t.get("keep_out") else ""), ""]
            for k, c in enumerate(t["context"], start=1):
                lines.append(f"context s{k}: {c}")
            lines.append(f"> {t['text']}")
            lines.append("")
            if t.get("reported_with"):
                lines.append(f"- reported with: {json.dumps(t['reported_with'], ensure_ascii=False, sort_keys=True)}")
            if t.get("reporter_says"):
                lines.append(f"- its reporter says: {t['reporter_says']}")
            _reading(lines, "the reply as reported, read under the base", t["reported"]["base"], res["advisory"])
            if t["reported"]["proposal"] != t["reported"]["base"]:
                _reading(lines, "the reply as reported, read under the proposal", t["reported"]["proposal"], res["advisory"])
            _reading(lines, "THE INTENDED READING (written by hand), under the proposal", t["intended"]["proposal"], res["advisory"])
            lines.append("- a held-out case of the proposal: " + (", ".join(f"`{c}`" for c in t.get("case") or []) or "no"))
            if t.get("keep_out") and t.get("case"):
                lines.append("- of them, giving the intended reading's statements with other names: "
                             + (", ".join(f"`{c}`" for c in t.get("alike") or []) or "NONE"))
            if t["intended"]["proposal"] is not None:
                b = t["intended"]["base"] or {}
                lines.append("- the base gives the same statements for the intended reading: " + ("yes" if t.get("at_base") else "no"))
                if not t.get("at_base") and not b.get("error") and b.get("status") == "ok":
                    lines.append("    under the base it gives:")
                    _block(lines, said(b), "      ")
                elif not t.get("at_base"):
                    why = b.get("error") or "; ".join(f"{f.get('kind')}: {f.get('detail') or ''}" for f in b.get("findings") or []) or b.get("status") or "not read"
                    lines.append(f"    under the base: {why}"[:500])
    ex = res["comparison"]["examples"]
    lines += ["", "## Examples", "", f"{ex['n']} examples of the base: {ex['same']} emit what they emitted, {len(ex['changed'])} differ,"
              f" {len(ex['removed'])} are gone; {len(ex['added'])} are new."]
    if ex["added"]:
        lines += ["", f"### New examples ({len(ex['added'])})"]
        for r in ex["added"]:
            lines += ["", f"- `{r['id']}` ({r.get('category')}) \"{r.get('text')}\""]
            if r.get("category") == "abstain":
                lines.append(f"    expected: {json.dumps(r.get('expected'), ensure_ascii=False, sort_keys=True)}")
            _block(lines, said(r))
            if r.get("error"):
                lines.append(f"    ERROR {r['error']}")
            kept = (r.get("clerk") or {}).get("kept")
            if kept and r.get("section") == "shown":         # a held-out case has no spans, and the claim forms read them
                lines.append(f"    as claim forms: {kept} of its records are kept aside")
    for key, title in (("changed", "Examples of the base that differ — each to be accounted for"),
                       ("removed", "Examples of the base that are gone (removed, or their sentence edited) — each to be accounted for")):
        if ex[key]:
            lines += ["", f"### {title} ({len(ex[key])})", ""]
            for r in ex[key]:
                lines.append(f"- `{r['id']}` ({r.get('category')}) \"{r.get('text')}\"" + (f" · also differs in: {', '.join(r['other'])}" if r.get("other") else ""))
                _block(lines, r.get("delta") or [])
    rec = res["comparison"]["records"]
    lines += ["", "## Stored run records", "",
              f"{rec['n']} records: {rec['same']} score as before; {len(rec['broken'])} passed and now fail; {len(rec['restated'])} pass"
              f" with other statements; {len(rec['mended'])} failed and now pass; {len(rec['orphaned'])} lost their case;"
              f" {len(rec['other'])} failed before and differ."]
    for key, title in (("broken", "Passed under the base, fail under the proposal — their cases need a new collect, or the change is wrong"),
                       ("orphaned", "Their case is gone from the catalog"), ("restated", "Pass under both, with other statements"),
                       ("mended", "Failed under the base, pass under the proposal"), ("other", "Failed under the base and differ")):
        if rec[key]:
            cases = collections.OrderedDict()
            for r in rec[key]:
                cases.setdefault(r["id"].rsplit(".r", 1)[0], []).append(r)
            lines += ["", f"### {title} ({len(rec[key])} records, {len(cases)} cases)", ""]
            for case, rows in list(cases.items())[:LISTED]:
                lines.append(f"- `{case}` ({len(rows)} runs) \"{rows[0].get('text')}\"" + (f" — {'; '.join(str(x) for x in rows[0].get('reasons') or [])[:200]}" if rows[0].get("reasons") else ""))
                _block(lines, (rows[0].get("delta") or [])[:8])
            if len(cases) > LISTED:
                lines.append(f"- … and {len(cases) - LISTED} more cases: check.json")
    t = g["tests"]
    lines += ["", "## Tests", "", t.get("note") or t["state"]]
    lines += [f"- {x}" for x in (t.get("skipped") or []) + (t.get("skipped_some") or [])]
    paid = res["paid"]
    lines += ["", "## What stays to be measured with parses", "",
              "Whether a model gives the intended readings under the changed prompt, and still reads the other cases as "
              "before, is not shown by anything above."]
    if paid.get("whole"):
        lines += [f"The shared prompt text is reworded, and every sentence is read with it: the re-collection is the whole suite, "
                  f"{paid['calls']} calls ({paid['runs']} runs of {paid['held_out']} held-out cases, {paid['new cases']} of them new).", ""]
    else:
        lines += [f"A re-collection of what the proposal touches is {paid['calls']} calls ({paid['runs']} runs of {paid['new cases']} new cases, "
                  f"{paid['cases of the touched templates']} cases of the templates whose text in the prompt changes and "
                  f"{paid['cases of other templates that use them']} cases of other templates whose replies use them), before any sample "
                  "of the untouched templates.", ""]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# the command
# --------------------------------------------------------------------------


def run_tests(templates: str) -> dict:
    """Every test file of the tree, each in a process of its own, read by its last lines. ``skipped``: the files that
    ran no test of theirs — the ones that need an engine, where none is installed. ``skipped_some``: the files that
    RAN tests and skipped some of them, in unittest's words — a reason of the file's own (a test of a rule the
    installed engine has no means for), not the lack of an engine."""
    out = {"files": 0, "tests": 0, "failures": [], "skipped": [], "skipped_some": []}
    for name in sorted(os.listdir(os.path.join(templates, "tests"))):
        if not fnmatch.fnmatch(name, "test_*.py"):
            continue
        rc, text = run([sys.executable, os.path.join("tests", name)], templates)
        ran = re.findall(r"^Ran (\d+) tests?", text, flags=re.M)
        verdict = re.findall(r"^(OK|FAILED)(.*)$", text, flags=re.M)
        n = int(ran[-1]) if ran else 0
        out["files"] += 1
        out["tests"] += n
        if rc or not verdict or verdict[-1][0] != "OK":
            out["failures"].append(f"tests/{name}: exit {rc} · " + " | ".join(text.strip().splitlines()[-4:])[:400])
        elif "skipped" in verdict[-1][1]:
            k = re.search(r"skipped=(\d+)", verdict[-1][1])
            if k and int(k.group(1)) < n:                    # it ran tests of its own: no engine was missing
                out["skipped_some"].append(f"tests/{name}: Ran {n} tests, OK {verdict[-1][1].strip()}")
            else:
                out["skipped"].append(f"tests/{name}: {verdict[-1][1].strip()} (it needs an engine)")
    return out


def tests_note(tests: dict) -> str:
    """The tests gate's line."""
    some = len(tests["skipped_some"])
    return (f"{tests['files']} test files, {tests['tests']} tests"
            + (f"; {len(tests['skipped'])} files skipped their tests for lack of an engine" if tests["skipped"] else "")
            + ("" if not some else "; 1 file that ran skipped tests of its own" if some == 1
               else f"; {some} files that ran skipped tests of their own"))


def tests_uncovered(tests: dict) -> list:
    """What the test files leave out of a pass (NOT COVERED BY THIS RUN)."""
    out = []
    if tests["skipped"]:
        out.append(f"{len(tests['skipped'])} test files need an engine and skipped their tests ("
                   + ", ".join(x.split(":")[0] for x in tests["skipped"]) + "): no engine loaded anything of the proposal")
    if tests["skipped_some"]:
        out.append("tests that a file skipped while it ran its others (" + "; ".join(tests["skipped_some"])
                   + "): what they check is not checked here")
    return out


def _stopped(args, out_dir: str, stray: list) -> int:
    """The check of a tree that holds what is no part of a proposal and could be code — a test, a module, a file
    anywhere else: it is named and NOTHING of the tree is run, since the check's own steps would import it."""
    failures = [f"{p} is new or changed: {MAINTAINER_ZONES[zone(p)]}" for p in stray]
    lines = ["# Proposal check: FAIL", "",
             "NOTHING OF THE TREE WAS RUN. It holds files that are no part of a proposal and could be code; the check's "
             "own steps would import or run them. Take them out of the tree (a proposal is template files, new heads and "
             "the generated files) and run the check again.", "", f"## Failures ({len(failures)})", ""]
    lines += [f"- [scope] {f}" for f in failures]
    with open(os.path.join(out_dir, "CHECK.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    with open(os.path.join(out_dir, "check.json"), "w", encoding="utf-8") as fh:
        json.dump({"verdict": "FAIL", "stopped": True, "gates": {"scope": {"state": "FAIL", "failures": failures}},
                   "base": {"name": base_name(args.base)}}, fh, indent=1, ensure_ascii=False, sort_keys=True)
    print(f"proposal check: FAIL · scope FAIL · nothing of the tree was run · {len(failures)} failure(s) · report "
          f"{os.path.join(args.out, 'CHECK.md')}")
    return 1


def check(args) -> int:
    out_dir = os.path.abspath(args.out)
    if os.path.commonpath([out_dir, REPO]) == REPO:
        print("error: give --out a folder outside the repository (the check writes nothing into the tree, and a folder "
              "inside it would end up in the proposal's patch)", file=sys.stderr)
        return 2
    targets = []
    if args.targets:
        with open(args.targets, encoding="utf-8") as fh:
            targets = [json.loads(line) for line in fh if line.strip()]
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_dir, prefix=".work-") as work:      # under --out, gone when the check ends
        base_t = export_base(args.base, os.path.join(work, "base"))
        base_files, prop_files = tree_files(base_t), tree_files(TEMPLATES)
        changes = file_changes(base_files, prop_files)
        if not args.maintainer:                              # a proposal lives in templates/: whatever else differs is none of it
            beyond = outside_changes(args.base)
            changes["added"] += beyond["added"]
            changes["changed"] += beyond["changed"]
            stray = sorted(p for how in ("added", "changed") for p in changes[how] if zone(p) in ("code", "test", "other"))
            if stray:                                        # before anything of this tree is imported or run
                return _stopped(args, out_dir, stray)
        from . import validate as V
        advisory = tuple(V.ADVISORY_LINTS)
        sub = None
        if "atom-type-substrates.json" in changes["changed"]:
            with open(os.path.join(base_t, "atom-type-substrates.json"), encoding="utf-8") as a, \
                    open(os.path.join(TEMPLATES, "atom-type-substrates.json"), encoding="utf-8") as b:
                sub = substrate_delta(json.load(a), json.load(b))
        shared = None
        if "catalog/_general.yaml" in changes["changed"]:
            from . import catalog as CAT
            with open(os.path.join(base_t, "catalog", "_general.yaml"), encoding="utf-8") as a, \
                    open(os.path.join(TEMPLATES, "catalog", "_general.yaml"), encoding="utf-8") as b:
                old, new = a.read(), b.read()
            try:
                shared = shared_delta(CAT.load_yaml(old) or {}, CAT.load_yaml(new) or {})
            except Exception as exc:                        # a proposal's file that does not load: the gate says so
                shared = {"changed": [], "reserved": [], "sections": [], "error": f"{type(exc).__name__}: {exc}"[:300]}
            shared["diff"] = list(difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm="", n=0))[2:]
        sc = scope(changes, sub, args.maintainer, shared)
        touched = set(sc["touched"]) | set(sc["new"])
        stale, regen_error = stale_generated(TEMPLATES, os.path.join(work, "regen"))
        rc_suite, suite_text = run([sys.executable, "-m", "tmpl.suite", "check"], TEMPLATES)
        raw = os.path.join(base_t, "suite", "raw")
        tfile = os.path.abspath(args.targets) if args.targets else None
        base_rows, base_counts = rows_of(base_t, raw, os.path.join(work, "rows.base.jsonl"), tfile)
        prop_rows, prop_counts = rows_of(TEMPLATES, raw, os.path.join(work, "rows.proposal.jsonl"), tfile)
        if args.keep_rows:
            for name in ("rows.base.jsonl", "rows.proposal.jsonl"):
                shutil.copy(os.path.join(work, name), os.path.join(out_dir, name))
        cmp_ = compare(base_rows, prop_rows, touched, sc["suspect"])
        from . import suite as S
        tg = targets_gate(targets, base_rows, prop_rows, advisory, bool(touched) or bool(sc["shared"]),
                          lambda a, b: S.same(S.units_of(a), S.units_of(b)), catalog_text(TEMPLATES))
        tests = None if args.no_tests else run_tests(TEMPLATES)
        prompt = {"base": _prompt_chars(base_t), "proposal": _prompt_chars(TEMPLATES)}
        manifests = {"base": _manifest_id(base_t), "proposal": _manifest_id(TEMPLATES)}
        try:                                                 # which of the touched templates the parser reads differently
            with open(os.path.join(base_t, "generated", "PROMPT_CATALOG.txt"), encoding="utf-8") as a, \
                    open(os.path.join(TEMPLATES, "generated", "PROMPT_CATALOG.txt"), encoding="utf-8") as b:
                changed_text = reworded(prompt_sections(a.read()), prompt_sections(b.read()), touched)
        except OSError:
            changed_text = set(touched)

    def gate(failures, note=None, skipped=None):
        state = "SKIPPED" if skipped else ("FAIL" if failures else "ok")
        return {"state": state, "failures": list(failures), **({"note": note} if note else {})}

    rec, ex = cmp_["records"], cmp_["examples"]
    record_rows = [f for f in cmp_["unexpected"] if f.startswith("record ")]
    example_rows = [f for f in cmp_["unexpected"] if f.startswith("example ")]
    typed = prop_counts.get("typecheck") == "ran"
    gates = collections.OrderedDict()
    gates["scope"] = gate(sc["failures"])
    gates["generated"] = gate(([regen_error] if regen_error else [])
                              + [f"{p} is not what the generators write from this tree: run `python -m tmpl.propose regenerate`" for p in stale])
    said_ = suite_text.strip().splitlines() or [""]
    if rc_suite == 0:
        found = []
    elif "Traceback" in suite_text:
        found = ["`python -m tmpl.suite check` stops: " + said_[-1].strip()[:400]]
    else:                                                   # the finding lines: up to the first empty line
        found = [ln.strip()[:400] for ln in said_[1:said_.index("") if "" in said_ else len(said_)]] or [said_[0][:400]]
    held = next((ln for ln in said_ if ln.startswith("freshness:")), "")      # what the sentences were held against here
    gates["catalog"] = gate(found, None if "Traceback" in suite_text else said_[0][:200] + (f" · {held}" if held else ""))
    gates["records"] = gate(record_rows, f"{rec['same']} of {rec['n']} score as before; {len(rec['broken'])} passed and now fail (listed)")
    gates["examples"] = gate(example_rows + cmp_["unemitted"] + floor(prop_rows, sc["new"]) + casts(prop_rows), f"{ex['same']} of {ex['n']} emit what they emitted; {len(ex['changed'])} differ, {len(ex['removed'])} gone, {len(ex['added'])} new")
    gates["types"] = gate(cmp_["untyped"], None if typed else f"NOT RUN: {prop_counts.get('typecheck')}", skipped=not typed)
    gates["lowerings"] = gate(cmp_["lowering"])
    gates["targets"] = gate(tg["failures"], f"{len(targets)} targets" if targets else "no targets file given")
    if tests is None:
        gates["tests"] = gate([], "NOT RUN (--no-tests)", skipped=True)
    else:
        gates["tests"] = gate(tests["failures"], tests_note(tests))
        gates["tests"]["skipped"] = tests["skipped"]
        gates["tests"]["skipped_some"] = tests["skipped_some"]

    def cases(rows):
        return len({r["id"].rsplit(".r", 1)[0] for r in rows})

    account = [f"{len(ex['changed'])} example(s) of the base emit something else"] * bool(ex["changed"]) \
        + [f"{len(ex['removed'])} example(s) of the base are gone"] * bool(ex["removed"]) \
        + [f"{cases(rec['broken'])} case(s) have stored records that passed and now fail ({len(rec['broken'])} records)"] * bool(rec["broken"]) \
        + [f"{cases(rec['orphaned'])} case(s) with stored records are gone from the catalog ({len(rec['orphaned'])} records)"] * bool(rec["orphaned"]) \
        + tg["account"] \
        + ["the shared prompt text is reworded (" + ", ".join(sc["shared"]) + "): every sentence is read with it, and no check "
           "here shows what the rewording does to a model's reading"] * bool(sc["shared"])
    uncovered = ["no model was called: whether a parser gives the intended readings under the changed prompt, and reads "
                 "the other cases as before, is not measured"]
    if tests:
        uncovered += tests_uncovered(tests)
    if any(gt["state"] == "FAIL" for gt in gates.values()):
        verdict, code = "FAIL", 1
    elif any(gt["state"] == "SKIPPED" for gt in gates.values()):
        verdict, code = "INCOMPLETE", 3
    else:
        verdict, code = "PASS", 0
    res = {"verdict": verdict, "maintainer": bool(args.maintainer), "advisory": list(advisory), "gates": gates, "account": account, "uncovered": uncovered,
           "base": {"name": base_name(args.base), "manifest": manifests["base"]},
           "proposal": {"manifest": manifests["proposal"]},
           "changes": {"files": changes, "touched": sorted(sc["touched"]), "new": sorted(sc["new"]), "listed": sc["listed"],
                       "substrate": sub, "shared": shared, "prompt": prompt,
                       "tree": {p: prop_files.get(p) for p in changes["added"] + changes["changed"]}},
           "comparison": cmp_, "targets": tg["targets"], "paid": paid_scope(prop_rows, cmp_, touched, bool(sc["shared"]), changed_text),
           "counts": {"base": base_counts, "proposal": prop_counts}}
    with open(os.path.join(out_dir, "check.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False, sort_keys=True, default=str)
    with open(os.path.join(out_dir, "CHECK.md"), "w", encoding="utf-8") as fh:
        fh.write(render(res))
    n_fail = sum(len(gt["failures"]) for gt in gates.values())
    print(f"proposal check: {verdict}" + (" · REWORDS THE SHARED PROMPT TEXT" if sc["shared"] else "") + " · "
          + " · ".join(f"{k} {v['state']}" for k, v in gates.items())
          + f" · {n_fail} failure(s) · {len(account)} item(s) to account for"
          + (f" · {len(tests['skipped'])} engine test files skipped" if tests and tests["skipped"] else "")
          + f" · report {os.path.join(args.out, 'CHECK.md')}")
    return code


def patch_paths(text: str) -> tuple[list[str], list[str]]:
    """(the paths a patch writes, why it is refused). A hand-back is DATA: template files and the shared prompt text
    (``templates/catalog/*.yaml``), the substrate, generated files. A patch that reaches anywhere else, or deletes,
    renames, changes a file's mode or carries a binary, is refused before anything is applied or run — a test or any
    other code in it would be run by whoever checks it."""
    paths, problems = [], []
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = re.fullmatch(r"diff --git a/(\S+) b/(\S+)", line)
            if not m or m.group(1) != m.group(2):
                problems.append(f"a header that is not a plain change of one path: {line[:120]}")
                paths.append("?")
                continue
            path = m.group(1)
            paths.append(path)
            if not (path == "templates/atom-type-substrates.json"
                    or re.fullmatch(r"templates/catalog/[a-z_][a-z0-9_-]*\.yaml", path)
                    or re.fullmatch(r"templates/generated/[A-Za-z0-9_][A-Za-z0-9_.-]*", path)):
                problems.append(f"{path}: no part of a proposal")
        elif re.match(r"(deleted file mode|old mode|new mode|rename |copy |similarity |dissimilarity |GIT binary patch|Binary files )", line):
            problems.append(f"{paths[-1] if paths else '?'}: {line[:60]}")
        elif line.startswith("new file mode"):
            if not line.strip().endswith(" 100644"):
                problems.append(f"{paths[-1] if paths else '?'}: a new file that is not a plain file ({line.strip()})")
            elif paths and not paths[-1].startswith("templates/catalog/"):
                problems.append(f"{paths[-1]}: a new file outside the catalog")
    if not paths:
        problems.append("the patch names no file")
    return paths, problems


def accept(args) -> int:
    """The maintainer's first step with a hand-back (the module doc): its patch on a fresh clone of the base, the
    generated files made here, the check run again, the two reports compared."""
    hand, work = os.path.abspath(args.handback), os.path.abspath(args.work)

    def stop(why: str, code: int = 2) -> int:
        print(f"{'error' if code == 2 else 'REFUSED'}: {why}", file=sys.stderr if code == 2 else sys.stdout)
        return code

    if os.path.commonpath([work, REPO]) == REPO:
        return stop("give --work a folder outside this repository")
    if os.path.exists(work) and os.listdir(work):
        return stop(f"--work must be a new or an empty folder: {args.work}")
    patch = os.path.join(hand, "change.patch")
    if not os.path.isfile(patch):
        return stop(f"no change.patch in {args.handback}")
    with open(patch, encoding="utf-8", errors="replace") as fh:
        paths, problems = patch_paths(fh.read())
    if problems:
        print("REFUSED before anything was applied or run — the patch is not a proposal's:")
        print("\n".join(f"  - {x}" for x in problems))
        return 1
    theirs = {}
    try:
        with open(os.path.join(hand, "check", "check.json"), encoding="utf-8") as fh:
            theirs = json.load(fh)
    except (OSError, ValueError):
        pass
    named = args.base or (theirs.get("base") or {}).get("name") or ""
    base = base_name(named) if named and not os.path.isdir(named) else ""
    if not re.fullmatch(r"[0-9a-f]{40}", base):
        return stop(f"the base {named!r} is no commit of this repository (give --base)")
    clone = os.path.join(work, "repo")
    os.makedirs(work, exist_ok=True)
    for cmd in (["git", "clone", "-q", "--local", REPO, clone], ["git", "-C", clone, "checkout", "-q", "--detach", base]):
        rc, text = run(cmd, work)
        if rc:
            return stop(f"{' '.join(cmd[:3])} failed: {text.strip()[-300:]}")
    tree = os.path.join(clone, "templates")
    if not os.path.isfile(os.path.join(tree, "tmpl", "propose.py")):
        return stop(f"the base {base[:12]} has no tmpl.propose: its check cannot be run again")
    sources = [x for x in paths if not x.startswith("templates/generated/")]
    if not sources:
        print("REFUSED: the patch changes generated files only")
        return 1
    rc, text = run(["git", "apply"] + [f"--include={x}" for x in sources] + [patch], clone)
    if rc:
        print(f"THE PATCH DOES NOT APPLY to {base[:12]}:\n{text.strip()[-1200:]}")
        return 1
    print(f"applied to a fresh clone at {base[:12]}: " + ", ".join(sources))
    steps = regenerate(tree)                                 # the generated files are made here, never taken from the patch
    if steps[-1]["exit"]:
        print(f"THE GENERATORS FAIL on the patched tree: {steps[-1]['module']}: {steps[-1]['said']}")
        return 1
    out = os.path.join(work, "check")
    targets = os.path.join(hand, "targets.jsonl")
    rc, text = run([sys.executable, "-m", "tmpl.propose", "check", "--base", base, "--out", out]
                   + (["--targets", targets] if os.path.isfile(targets) else []), tree)
    last = (text.strip().splitlines() or [""])[-1]
    print(f"the check, run here: exit {rc} · {last.split(' · report ')[0][:400]}")
    reproduced = True
    for name in ("CHECK.md", "check.json"):
        try:
            with open(os.path.join(hand, "check", name), encoding="utf-8") as a, open(os.path.join(out, name), encoding="utf-8") as b:
                ta, tb = a.read(), b.read()
        except OSError as exc:
            print(f"{name}: cannot be compared ({type(exc).__name__}: the hand-back or the run here has none)")
            reproduced = False
            continue
        if ta == tb:
            print(f"{name}: the same as the hand-back's")
            continue
        reproduced = False
        diff = list(difflib.unified_diff(ta.splitlines(), tb.splitlines(), "handed back", "run here", lineterm="", n=0))
        print(f"{name}: DIFFERS from the hand-back's in {sum(1 for d in diff[2:] if d[:1] in '+-')} lines")
        print("\n".join("    " + d[:240] for d in diff[2:42]))
    print(f"the report of the run here: {os.path.join(args.work, 'check', 'CHECK.md')}")
    print("REPRODUCED: the hand-back's report is what this repository's check writes for its patch" if reproduced
          else "NOT REPRODUCED: read the differences before anything else")
    return rc if reproduced and rc in (0, 3) else 1


def show(sentence: str) -> int:
    """What the catalog's cases with this sentence emit (or expect, for an abstain case): for a report that quotes
    the statements of a case, copied instead of typed."""
    from . import catalog as CAT, lower as NOTATION, suite as S
    catalog = CAT.load()
    want, n = " ".join(sentence.split()), 0
    for tid in sorted(catalog):
        for case in S.cases_of(catalog, tid, ("shown", "held_out")):
            if " ".join(case["text"].split()) != want:
                continue
            n += 1
            print(f"{tid}/{case['section']}/{case['key']} ({case['category']})"
                  + (f", read after {len(case['context'])} sentence(s) of context" if case.get("context") else ""))
            if not case.get("instances"):
                print(f"    expected: {json.dumps(case.get('expected'), ensure_ascii=False, sort_keys=True)}")
                continue
            try:
                if S.is_question_case(case, catalog):
                    lines = NOTATION.question(S.case_query(case, case["instances"], catalog))["queries"]
                else:
                    lines = S.case_statements(case, case["instances"], catalog, case.get("unmapped"))
            except Exception as exc:
                lines = [f"does not emit: {type(exc).__name__}: {exc}"]
            print("\n".join(f"    {x}" for x in lines))
    if not n:
        print("no case of the catalog has this sentence", file=sys.stderr)
    return 0 if n else 1


def show_reading(path: str, which: str = "intended") -> int:
    """What the validator and the emitter make of ONE reading written by hand: a target object — a line of a targets
    file — in a file outside the tree; its ``intended`` reading (``which``: or its ``reported`` reply), read after its
    ``context`` when it has one. No model is called and nothing is written: a quick look before the whole check, which
    alone types and lowers the reading. 0: the reading passes · 1: it does not · 2: nothing to read."""
    from . import catalog as CAT, suite as S, validate as V
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read().strip()
        try:
            t = json.loads(text)
        except ValueError:
            t = json.loads(text.splitlines()[0])             # a targets file: its first line
    except (OSError, ValueError, IndexError) as exc:
        print(f"error: {path} holds no target object: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    reply = t.get(which) if isinstance(t, dict) else None
    if not isinstance(reply, dict) or not isinstance(t.get("text"), str):
        print(f"error: the object in {path} needs a `text` and a reading under `{which}` ({{\"instances\": […], \"unmapped\": […]}})",
              file=sys.stderr)
        return 2
    catalog, ref, context = CAT.load(), t.get("reference_time"), t.get("context") or []
    lines, what = [], "statements"
    try:
        if context:
            from . import blocks as B
            ins, _ = S._inspect_in_context({"text": t["text"], "context": context, "reference_time": ref}, reply, catalog)
            status, findings, unmapped = ins["status"], ins["findings"], ins["unmapped"]
            own = [i for i in reply["instances"] if isinstance(i, dict)] if status == "ok" else []
            case = {"text": t["text"], "context": context, "reference_time": ref, "instances": own}
            if status == "ok" and S.is_question_case(case, catalog):          # a question read after a context: what it asks
                from . import lower as NOTATION
                lines, what = NOTATION.question(S.case_query(case, own, catalog))["queries"], "queries"
            elif status == "ok":
                lines = B.sentence_record(B.context_of(context), t["text"], own, catalog, reply.get("unmapped"), ref)["statements"]
        else:
            res = V.validate(reply, catalog, False, ref, t["text"])
            status, findings, unmapped, lines = res["status"], res["findings"], res["unmapped"], res["statements"] or []
            if status == "ok" and res["question"]:
                from . import lower as NOTATION, query as Q
                lines, what = NOTATION.question(Q.ask(res["instances"], None, None, ref))["queries"], "queries"
    except Exception as exc:
        print(f"the {which} reading cannot be read: {type(exc).__name__}: {exc}")
        return 1
    hard = [f for f in findings if f.get("kind") not in V.ADVISORY_LINTS]
    print(f"the {which} reading of \"{t['text']}\"" + (f", after {len(context)} sentence(s) of context" if context else "")
          + f": {status} · {len(lines)} {what} — "
          + ("the reply as it was received, read by this tree's validator and emitter" if which == "reported"
             else "instances written by hand, the emitter's output; none is a parse"))
    print("\n".join(f"    {x}" for x in lines))
    for u in unmapped or []:
        print(f"    unmapped {u.get('code')} «{u.get('span')}»" if isinstance(u, dict) else f"    unmapped {u}")
    for f in findings:
        print(f"    {'advisory' if f.get('kind') in V.ADVISORY_LINTS else 'FINDING'} {f.get('kind')}: {str(f.get('detail') or f.get('message') or '')[:300]}")
    return 0 if status == "ok" and not hard else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("regenerate", help="rewrite the generated files, in the order they depend on each other")
    c = sub.add_parser("check", help="check this tree as a proposal against a base (no model call)")
    c.add_argument("--base", required=True, help="the commit the proposal was written against, or a directory holding that tree")
    c.add_argument("--out", required=True, help="a folder outside templates/ for CHECK.md and check.json")
    c.add_argument("--targets", default=None, help="the target sentences with their intended readings (JSON lines; the module doc)")
    c.add_argument("--maintainer", action="store_true", help="list changes outside a proposal's scope instead of failing on them")
    c.add_argument("--no-tests", action="store_true", help="skip the test files (the result is then INCOMPLETE at best)")
    c.add_argument("--keep-rows", action="store_true", help="keep both trees' rows beside the report (two files of a few MB)")
    a = sub.add_parser("accept", help="a hand-back's patch on a fresh clone of its base, the check run again, the reports compared")
    a.add_argument("--handback", required=True, help="the folder handed back: change.patch, targets.jsonl, check/")
    a.add_argument("--work", required=True, help="a new folder outside this repository for the clone and the report")
    a.add_argument("--base", default=None, help="the base commit (default: the one the hand-back's check.json names)")
    w = sub.add_parser("show", help="what the catalog's cases with this sentence emit; or, with --reading, what a hand-written reading gives")
    w.add_argument("sentence", nargs="?", default=None)
    w.add_argument("--reading", default=None, help="a file outside the tree holding one target object: its intended reading, read after its context")
    w.add_argument("--reported", action="store_true", help="with --reading: the reply under `reported` instead of the intended reading")
    args = ap.parse_args(argv)
    if args.cmd == "regenerate":
        steps = regenerate()
        for step in steps:                                   # each generator prints a manifest id; only the last one is the tree's
            last = step is steps[-1]
            print(f"{step['module']}: {'ok' if not step['exit'] else 'EXIT ' + str(step['exit'])}"
                  + (f" · {step['said']}" if last or step["exit"] else ""))
        return 1 if steps[-1]["exit"] else 0
    if args.cmd == "show":
        if args.reading:
            return show_reading(args.reading, "reported" if args.reported else "intended")
        if not args.sentence:
            ap.error("show needs a case's sentence, or --reading FILE")
        return show(args.sentence)
    return accept(args) if args.cmd == "accept" else check(args)


if __name__ == "__main__":
    sys.exit(main())
