"""ANSWERS: an engine's proofs for a question's query → the bindings of its asked variables → readable answers.

Pure Python — no catalog, no YAML — so it runs beside the engine as well as here. The engine (PeTTaChainer)
answers a query ``(: $prf <pattern> $tv)`` with one proof line per derivation, ``(: <proof> <instantiated pattern>
(STV s c))``. ``bindings`` reads back what each pattern variable was bound to; ``index`` reads a knowledge base's
statements for what can name a symbol (its Name atoms, its classes, and the coreference links that make several
symbols one referent); ``answers`` groups the proofs by the referents the asked variables were bound to. Grouping
is a reading aid, never a filter: every proof is kept, with its truth value.

A symbol the knowledge base names is answered by its names (through the coreference links: "her" in "her daughter
Annie" is answered by the name of the referent it corefers with); a value that is no symbol of the knowledge base is
a word — the class a relation question asks for (daughter).

    python -m tmpl.answers run JOB.json OUT.json      (inside the engine's environment: the queries asked)

A job is ``{"statements": [...], "rules": [<file or statements>], "queries": [...], "steps": n}``, optionally with
``saturate`` (the closure stage to forward-chain first: ``tmpl.reason``); the output lists per query the raw proof
lines, and what saturation derived. A file of jobs (a list) gives a list of outputs.

THE ENGINE'S PROTOCOL (upstream PeTTaChainer master). A job (``tmpl.reason`` builds it) also names what the engine is
told before it loads anything — ``predicates`` (declared positive-only: ``tmpl.lower_pettachainer.predicates``),
``specializing`` (the heads declared specializing, in a logic-config file: ``tmpl.lower_pettachainer.specializing``) —
and the text's own class symbols, ``classes`` (declared after the rules, before the text's statements). ``chainer``
builds such an engine, and ``run_job`` then loads in that engine's order: the rules, the text's classes, the
statements. THE CLOSURE STAGE'S ENGINE is built without the heads its own rules conclude (``stage_specializing``):
that engine grounds every premise on a specializing head by the STORED facts, so a head the stage derives itself
(kinship's ``Kin``) would leave the rules that compose it without an instance. Such a head is specializing only in
the engine that asks the question, where what the stage derived is stored. OF WHAT THAT FORWARD RUN RETURNS, ONLY THE
ATOMS ITS RULES CAN CONCLUDE ARE HANDED ON (``concluded_atoms``, ``derived_statements``). That engine holds the
text's own rules too, so its run also returns what THEY conclude — which the asking engine, holding the same rules,
derives again: stored beside its rule a conclusion is counted twice — and what the engine works out about the
statements themselves: each part of a denied clause at almost no confidence, which costs a rule that reads the
denial its confidence. A job that names none of them is loaded in the same order, with nothing declared.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import tempfile

_TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+')


def parse(text: str):
    """One s-expression → a tree of lists and tokens (a string literal keeps its quotes)."""
    toks = _TOKEN.findall(text)
    pos = 0

    def read():
        nonlocal pos
        tok = toks[pos]
        pos += 1
        if tok == "(":
            items = []
            while toks[pos] != ")":
                items.append(read())
            pos += 1
            return items
        return tok

    return read()


def render(tree) -> str:
    return "(" + " ".join(render(x) for x in tree) + ")" if isinstance(tree, list) else str(tree)


def statement_parts(text: str):
    """``(: <name or proof> <term> (STV s c))`` → ``(name, term, (s, c))``; None when it is no such line."""
    try:
        t = parse(text)
    except (IndexError, ValueError):
        return None
    if not (isinstance(t, list) and len(t) == 4 and t[0] == ":"):
        return None
    tv = t[3]
    if isinstance(tv, list) and len(tv) == 3 and tv[0] == "STV":
        try:
            return t[1], t[2], (float(tv[1]), float(tv[2]))
        except ValueError:
            return t[1], t[2], None
    return t[1], t[2], None


def bindings(pattern, term) -> dict | None:
    """What each ``$`` variable of the pattern is bound to in an instantiated term (the engine returns the pattern
    with its variables filled, in the pattern's order); None when the two do not line up."""
    out: dict = {}

    def walk(p, t):
        if isinstance(p, list):
            if not isinstance(t, list):
                return False
            if len(p) == 3 and p[0] == "Member" and len(t) == 2:
                return walk(p[1], t[1]) and walk(p[2], t[0])      # upstream master prints a class atom as (class x)
            if len(p) != len(t):
                return False
            return all(walk(a, b) for a, b in zip(p, t))
        if isinstance(p, str) and p.startswith("$"):
            if p in out and out[p] != t:
                return False
            out[p] = t
            return True
        return p == t

    return out if walk(pattern, term) else None


def index(statements: list[str], coref_threshold: float = 0.5) -> dict:
    """What can name a symbol in a knowledge base: ``names`` (symbol → its Name strings), ``classes`` (symbol → the
    classes a Member atom gives it) and ``group`` (symbol → the referent it belongs to: the symbols joined by a
    Coref atom whose strength is above the threshold)."""
    names: dict = {}
    classes: dict = {}
    attributes: dict = {}                                  # symbol -> "(Weekday monday)": a word or a number said of it
    parent: dict = {}

    def find(x):
        while parent.get(x, x) != x:
            parent[x] = parent.get(parent[x], parent[x])
            x = parent[x]
        return x

    for st in statements:
        parts = statement_parts(st)
        if not parts:
            continue
        _name, term, tv = parts
        if not isinstance(term, list) or len(term) != 3:
            continue
        head, a, b = term
        if head == "Name" and isinstance(a, str) and isinstance(b, str) and b.startswith('"'):
            names.setdefault(a, []).append(json.loads(b))
        elif head == "Member" and isinstance(a, str) and isinstance(b, str) and (tv is None or tv[0] > 0.5):
            classes.setdefault(a, []).append(b)
        elif head == "Coref" and isinstance(a, str) and isinstance(b, str) and (tv is None or tv[0] > coref_threshold):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[max(ra, rb)] = min(ra, rb)
        elif isinstance(head, str) and isinstance(a, str) and isinstance(b, str) and not b.startswith(("sk_", "$", '"')) \
                and (tv is None or tv[0] > 0.5):
            attributes.setdefault(a, []).append(f"({head} {b})")   # a time's weekday, year, hour; a measure's unit …
    group = {s: find(s) for s in set(names) | set(classes) | set(parent) | set(attributes)}
    return {"names": names, "classes": classes, "attributes": attributes, "group": group}


def describe(value, idx: dict) -> dict:
    """A bound value read through the knowledge base: a symbol's referent (its group) with the names and classes of
    every symbol in it, or a word the knowledge base does not hold as a referent."""
    if isinstance(value, list):
        return {"value": render(value), "term": True}
    g = idx["group"].get(value)
    if g is None:
        return {"value": value, "word": True}
    members = sorted(s for s, h in idx["group"].items() if h == g)
    names = sorted({n for s in members for n in idx["names"].get(s, [])})
    classes = sorted({c for s in members for c in idx["classes"].get(s, [])})
    attributes = sorted({x for s in members for x in idx.get("attributes", {}).get(s, [])})
    return {"value": value, "referent": g, "names": names, "classes": classes, "attributes": attributes}


def answers(results: list[str], pattern, asked_vars: list[str], statements: list[str]) -> dict:
    """The engine's proof lines for one query → ``{"proofs": n, "unread": n, "best": (s, c) | None, "answers":
    [{"key", "bindings": {var: describe}, "best": (s, c), "proofs": n}]}``, one answer per combination of the
    asked variables' referents (or words), the best truth value first (confidence, then strength)."""
    idx = index(statements)
    pat = parse(pattern) if isinstance(pattern, str) else pattern
    grouped: dict = {}
    unread, best = 0, None
    for line in results:
        parts = statement_parts(line)
        if not parts:
            unread += 1
            continue
        _proof, term, tv = parts
        b = bindings(pat, term)
        if b is None:
            unread += 1
            continue
        if tv is not None and (best is None or (tv[1], tv[0]) > (best[1], best[0])):
            best = tv
        described = {v: describe(b.get(v), idx) for v in asked_vars}
        key = tuple(d.get("referent") or d.get("value") for d in described.values())
        g = grouped.setdefault(key, {"key": list(key), "bindings": described, "best": tv, "proofs": 0})
        g["proofs"] += 1
        if tv is not None and (g["best"] is None or (tv[1], tv[0]) > (g["best"][1], g["best"][0])):
            g["best"] = tv
    ranked = sorted(grouped.values(), key=lambda g: (-(g["best"] or (0, 0))[1], -(g["best"] or (0, 0))[0], str(g["key"])))
    return {"proofs": len(results), "unread": unread, "best": best, "answers": ranked}


# --------------------------------------------------------------------------
# asking the engine (inside its environment)
# --------------------------------------------------------------------------


def statements_of(text: str) -> list[str]:
    """The top-level s-expressions of a MeTTa text (``;`` comment lines dropped): a rules file's statements."""
    out, depth, start = [], 0, None
    text = "\n".join(ln for ln in text.splitlines() if not ln.strip().startswith(";"))
    in_str = False
    for i, ch in enumerate(text):
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
        if in_str:
            continue
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and start is not None:
                out.append(text[start:i + 1])
                start = None
    return out


def _expand(items: list) -> list[str]:
    """Statements and rule texts; an item that is no s-expression is a file of them."""
    out = []
    for r in items or []:
        if isinstance(r, str) and not r.lstrip().startswith("("):
            with open(r, encoding="utf-8") as fh:
                out += statements_of(fh.read())
        else:
            out.append(r)
    return out


def derived_statements(lines: list[str], stored: set, concluded: set | None = None) -> list[str]:
    """What a forward-chaining run returns — ``(<term> <context> <proof> (STV s c))`` per changed fact — as statements to
    load: one per atom the stage's rules can conclude (``concluded``: ``concluded_atoms``; None — any atom), an atom
    already stored left as stored (the engine prints a class atom ``(Member x c)`` as ``(c x)``). The run returns more
    than its rules conclude, and none of that is a fact to load. WHAT A RULE OF THE TEXT CONCLUDES: the stage's engine
    holds the text's rules, its run fires them, and the asking engine, which holds them too, derives the conclusion
    again — stored beside its rule it is counted twice ("If Yusra does not sing, Lamine leaves. Yusra did not sing.":
    the leaving at (1.0 0.97) with its atoms stored, (1.0 0.91) without, the engine's own answer). A derived COMPOUND
    is no fact of its own — a conjunction, and a disjunction: for one stored denial the engine returns every ordered
    sub-list of the clause's parts as both (123 lines for four parts), and the sixty ``Or`` statements among them,
    stored beside the denial, keep a question about the clause from returning. Nor is a PART of a denied clause: the
    run returns each at a counted strength and almost no confidence ((0.43 0.0014) for one of three parts), and stored
    beside the denial the parts cost a rule that reads the denial its confidence ("… Lamine does not leave. Yusra did
    not sing.": that Lamine does not leave at (0.96 0.006) with them, (1.0 0.91) without)."""
    out, seen = [], set(stored)
    for line in lines:
        try:
            t = parse(line)
        except (IndexError, ValueError):
            continue
        if not (isinstance(t, list) and len(t) == 4 and isinstance(t[0], list) and t[0][:1] not in (["And"], ["Or"])):
            continue
        if concluded is not None and not (t[0] and isinstance(t[0][0], str) and t[0][0] in concluded):
            continue
        key = render(t[0])
        if key in seen or (len(t[0]) == 2 and render(["Member", t[0][1], t[0][0]]) in seen):
            continue
        seen.add(key)
        out.append(f"(: derived_{len(out) + 1} {key} {render(t[3])})")
    return out


def installed_target() -> str | None:
    """The lowering target (``tmpl.lower_pettachainer``) of the chainer installed here — ``pettachainer-master`` where
    upstream master runs — or None: no chainer runs here, or the one installed is no upstream master (that engine
    refuses a narrowed class under ``Member``; the engine line this repository ran before takes one, and nothing is
    lowered for it any more)."""
    try:
        from pettachainer import PeTTaChainer              # noqa: PLC0415 — only inside the engine's environment
        h = PeTTaChainer()
        h.add_atom("(: probe_fact (Member sk_probe_1 probe) (STV 1.0 0.99))")
    except Exception:                                      # no chainer, or one that does not run here
        return None
    try:
        h.add_atom("(: probe (Member sk_probe_1 (Narrow report (Mod progress))) (STV 1.0 0.99))")
    except Exception:
        return "pettachainer-master"
    return None


def chainer(predicates=(), specializing=()):
    """A fresh PeTTaChainer as a consumer builds one, before anything is loaded: the heads of
    ``specializing`` declared in a logic-config file of our own — that engine's ``pln.metta`` followed by one
    ``!(set-specializing-predicate Head)`` line a head; a query with a timeout runs in a fresh process that loads the
    same file, where a declaration made through a call would be lost — and every name of ``predicates`` declared
    positive-only. With neither, a plain engine. Needs the engine's environment."""
    import pettachainer                                    # noqa: PLC0415 — only inside the engine's environment
    if specializing:
        base = os.path.join(os.path.dirname(pettachainer.__file__), "metta", "core", "logic_configs", "pln.metta")
        with open(base, encoding="utf-8") as fh:
            text = fh.read().rstrip("\n") + "\n" + "".join(f"!(set-specializing-predicate {head})\n" for head in specializing)
        path = os.path.join(tempfile.gettempdir(), f"pln_specializing_{hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]}.metta")
        if not os.path.exists(path):                        # named by its content: written once, the same for every engine
            fd, tmp = tempfile.mkstemp(suffix=".metta", dir=tempfile.gettempdir())
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(text)
            os.replace(tmp, path)
        h = pettachainer.PeTTaChainer(logic_config=path)
    else:
        h = pettachainer.PeTTaChainer()
    for name in predicates:
        h.set_positive_only_predicate(name)
    return h


def concluded_heads(rules: list[str]) -> set:
    """The heads the rules of a stage conclude (each rule a statement text) — what that stage derives itself: of an
    implication the atoms of its conclusion, of a two-way rule those of both sides; a denial or a tense is looked
    through."""
    def heads(term):
        if isinstance(term, list) and term[:1] == ["And"]:
            for part in term[1:]:
                yield from heads(part)
        elif isinstance(term, list) and len(term) == 2 and term[0] in ("Not", "Past", "Future"):
            yield from heads(term[1])
        elif isinstance(term, list) and term and isinstance(term[0], str) and not term[0].startswith("$"):
            yield term[0]

    out: set = set()
    for st in rules:
        term = parse(st)[2]
        if isinstance(term, list) and len(term) == 3 and term[0] in ("Implication", "BiImplication", "Equivalence"):
            for side in ([term[2]] if term[0] == "Implication" else term[1:]):
                out.update(heads(side))
    return out


def concluded_atoms(rules: list, facts: list = ()) -> set | None:
    """What the rules of a stage can conclude, as the engine names it — the atoms a forward run of that stage hands on
    (``derived_statements``): the heads of ``concluded_heads``, and in place of ``Member`` the classes themselves (on
    that engine a class atom ``(Member x c)`` is ``(c x)``) — the class a conclusion names or, where it is a variable,
    each class the stage's own ``facts`` give that variable through a premise of the same rule (kinship's gender:
    ``(KinGender $w $g)`` → female, male). None when a rule concludes a class that no fact of the stage decides — a
    class of the text: any atom the run returns may then be such a conclusion. ``rules`` and ``facts`` are statement
    texts, or files of them."""
    ground: dict = {}
    for st in _expand(list(facts)):
        term = parse(st)[2]
        if isinstance(term, list) and term and all(isinstance(x, str) and not x.startswith("$") for x in term):
            ground.setdefault((term[0], len(term)), []).append(term)

    def atoms(term):                                       # a side's atoms: a conjunction, a denial, a tense looked through
        if isinstance(term, list) and term[:1] == ["And"]:
            for part in term[1:]:
                yield from atoms(part)
        elif isinstance(term, list) and len(term) == 2 and term[0] in ("Not", "Past", "Future"):
            yield from atoms(term[1])
        elif isinstance(term, list) and term and isinstance(term[0], str) and not term[0].startswith("$"):
            yield term

    out: set = set()
    for st in _expand(list(rules)):
        term = parse(st)[2]
        if not (isinstance(term, list) and len(term) == 3 and term[0] in ("Implication", "BiImplication", "Equivalence")):
            continue
        for premise, conclusion in [(term[1], term[2])] + ([] if term[0] == "Implication" else [(term[2], term[1])]):
            for atom in atoms(conclusion):
                if not (atom[0] == "Member" and len(atom) == 3):
                    out.add(atom[0])
                    continue
                cls = atom[2]
                if not (isinstance(cls, str) and cls.startswith("$")):
                    out.add(render(cls))
                    continue
                decided = False                             # a variable class: what the stage's facts give it
                for p in atoms(premise):
                    for fact in ground.get((p[0], len(p)), ()) if cls in p else ():
                        decided = True
                        if all(a == b or (isinstance(a, str) and a.startswith("$")) for a, b in zip(p, fact)):
                            out.update(b for a, b in zip(p, fact) if a == cls)
                if not decided:
                    return None
    return out


def stage_specializing(specializing, rules: list[str]) -> list[str]:
    """The specializing heads of an engine that FORWARD-CHAINS the rules (the closure stage): the job's heads without
    the ones those rules conclude (the module doc)."""
    derived = concluded_heads(rules)
    return [h for h in specializing or () if h not in derived]


def run_job(job: dict) -> dict:
    """Load a job's statements and rules into a fresh PeTTaChainer and ask each query: ``{"results": [[proof lines] per
    query], "refused": [statements the engine refused], "derived": [what saturation added]}``. With ``saturate``
    (``{"facts", "rules", "steps"}``: the closure stage, ``tmpl.reason``) those rules are first forward-chained over the
    statements in an engine of their own (built without the specializing heads those rules conclude), and what they
    derive — of what that run returns, the atoms those rules can conclude: ``concluded_atoms`` — is loaded beside the
    statements of the asking engine, which holds the job's other rules only. Each engine
    is built by ``chainer`` and loaded in that engine's order (the module doc). Needs the engine's environment."""
    refused = []

    def load(h, items):
        for st in items:
            try:
                h.add_atom(st)
            except Exception as exc:                        # an engine refusal is reported, never hidden
                refused.append({"statement": st, "error": str(exc).splitlines()[0][:200]})

    def build(rules, statements, specializing=None):
        h = chainer(job.get("predicates") or (), (job.get("specializing") if specializing is None else specializing) or ())
        load(h, rules)
        for name in job.get("classes") or []:
            h.set_positive_only_predicate(name)
        load(h, statements)
        return h

    statements = list(job.get("statements") or [])
    derived: list[str] = []
    sat = job.get("saturate") or {}
    if sat.get("rules"):
        closure, facts = _expand(sat["rules"]), _expand(sat.get("facts"))
        h0 = build(facts + closure, statements, stage_specializing(job.get("specializing"), closure))
        lines = h0.forward_chain(h0.all_facts(), steps=int(sat.get("steps") or 2000))
        stored = {render(p[1]) for p in (statement_parts(s) for s in statements) if p}
        derived = derived_statements(list(lines), stored, concluded_atoms(closure, facts))
    h = build(_expand(job.get("rules")), statements + derived)
    steps = int(job.get("steps") or 2000)
    results = []
    for q in job.get("queries") or []:
        try:
            results.append(list(h.query(q, steps=steps, timeout_sec=0)))
        except Exception as exc:
            results.append([f"ERROR {str(exc).splitlines()[0][:200]}"])
    return {"results": results, "refused": refused, "derived": derived}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 3 or argv[0] != "run":
        print(__doc__.strip().splitlines()[0])
        print("usage: python -m tmpl.answers run JOB.json OUT.json     (a job, or a list of jobs)")
        return 2
    with open(argv[1], encoding="utf-8") as fh:
        jobs = json.load(fh)
    many = isinstance(jobs, list)
    outs = []
    for i, job in enumerate(jobs if many else [jobs], 1):
        out = run_job(job)
        outs.append(out)
        print(f"[{i}] {job.get('question') or ''} {len(out['results'])} queries · {sum(len(r) for r in out['results'])} proofs · "
              f"{len(out['derived'])} derived · {len(out['refused'])} refused", flush=True)
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(outs if many else outs[0], fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
