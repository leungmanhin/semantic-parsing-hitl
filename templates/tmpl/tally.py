"""THE TALLY: what a set of parse records could not carry with the catalog as it stands, COUNTED — the templates the
parser declared of its own (the improvise mode), the catalog templates it says it stretched, the words it reported
unmapped by their gap code, the pieces the emission left out. For whoever decides what the catalog learns next: a
construction that keeps coming back is a template the catalog lacks.

    python -m tmpl.tally RECORDS… [--json] [--names] [--top N]

RECORDS: files of run records as the parse command writes them (``semantic-parse.py``: ``mode``, ``response``,
``improvised``, ``validation``) — a ``.json`` file holding one record or a list of them, or a ``.jsonl`` file with a
record a line; a row that wraps its record under ``reply`` or ``record`` is read too, and so is a stored reply of
the suite.

NOTHING OF A TEXT IS PRINTED. Every count is keyed by words of the CATALOG alone — a template's id, a head of the
substrate, a gap code, a kind — and no span, note, title or sentence is shown, so a team whose texts are private can
run the tally and pass the result on as it is. What the parser itself named — the ids and titles of its own
templates, the heads it coined — are its words, and may echo the text it read: ``--names`` lists them too, for
whoever may read the texts.

A template of the reply's own is counted under its SHAPE: its kind and the catalog heads its statements use, with
the number of heads it coined (``scope · Or``, ``attachment · Member + Or``, ``attachment · 1 own head``). Twelve
names for one construction are one line.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys

from .catalog import CATALOG_DIR
from .lower import SUBSTRATE

NOTE_KEY = "improvised"                                   # the improvise mode's note on an instance (the parse command's)
KINDS = ("predication", "scope", "attachment", "link")    # the kinds a reply may give a template of its own (tmpl.imagine)
MODES = ("default", "improvise")                          # the parse command's
_HEAD = re.compile(r"\(\s*([^\s()]+)")
_CODE = re.compile(r"G\d\d")


def catalog_heads() -> set:
    """The heads the catalog's statements are written with: the substrate's, and its open list of prepositions."""
    with open(SUBSTRATE, encoding="utf-8") as fh:
        sub = json.load(fh)
    return set(sub["heads"]) | set(sub["open_class"].get("oblique_prepositions") or [])


def template_ids() -> set:
    """The ids of the catalog's templates: its files' names (a template's id is its file's)."""
    return {os.path.splitext(f)[0] for f in os.listdir(CATALOG_DIR) if f.endswith(".yaml") and not f.startswith("_")}


def records_of(path: str):
    """The run records of one file, each as ``(record, None)`` — or ``(None, why)`` for a row that holds none."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    rows = []
    if path.endswith(".jsonl"):
        for n, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    yield None, f"{path}:{n}: not JSON"
    else:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            yield None, f"{path}: not JSON"
            return
        rows = data if isinstance(data, list) else [data]
    for row in rows:
        for key in ("reply", "record"):                   # a runner's row around the record: the mode it ran in is the row's
            if isinstance(row, dict) and isinstance(row.get(key), dict) and "response" in row[key]:
                row = {**row[key], **({"mode": row["mode"]} if isinstance(row.get("mode"), str) else {})}
        if isinstance(row, dict) and isinstance(row.get("response"), dict):
            yield row, None
        elif isinstance(row, dict) and row.get("kind") == "prime":
            continue                                      # a runner's note of a cache prime: no parse
        else:
            yield None, f"{path}: a row with no parsed reply"


def shape_of(declaration: dict, known: set) -> tuple[str, list, list, int]:
    """A template of the reply's own as ``(its shape, the catalog heads it uses, the heads it coined, heads it takes
    from a slot)`` — the shape names nothing but the kind and catalog heads."""
    heads = []
    for render in declaration.get("renders") or []:
        heads += _HEAD.findall(render) if isinstance(render, str) else []
    from_slot = sum(1 for h in heads if h.startswith("{"))
    named = [h for h in dict.fromkeys(heads) if not h.startswith("{")]
    ours = sorted(h for h in named if h in known)
    coined = sorted(h for h in named if h not in known)
    parts = [" + ".join(ours)] if ours else []
    if coined:
        parts.append(f"{len(coined)} own head{'s' if len(coined) > 1 else ''}")
    if from_slot:
        parts.append("a head from a slot")
    kind = declaration.get("kind") if declaration.get("kind") in KINDS else "another kind"   # (never a word of the reply's)
    return f"{kind} · {', '.join(parts) if parts else 'no statement'}", ours, coined, from_slot


def tally(paths: list, names: bool = False) -> dict:
    """The counts (the module doc). Each table maps a key to ``[how many, in how many records]``."""
    known, ids = catalog_heads(), template_ids()
    n = collections.Counter()
    tables = {k: collections.defaultdict(lambda: [0, set()]) for k in
              ("own_templates", "catalog_heads_in_own_templates", "stretched", "unmapped", "left_out", "issues",
               "own_template_names", "coined_heads")}
    problems = []

    def count(table, key, rid):
        tables[table][key][0] += 1
        tables[table][key][1].add(rid)

    rid = 0
    for path in paths:
        for record, why in records_of(path):
            if record is None:
                problems.append(why)
                continue
            rid += 1
            n["records"] += 1
            mode = record.get("mode") or "default"
            n[f"records in the {mode} mode" if mode in MODES else "records in another mode"] += 1
            resp = record["response"]
            own = [d for d in resp.get("templates") or [] if isinstance(d, dict)]
            n["records that declare a template of their own"] += bool(own)
            for d in own:
                shape, ours, coined, _ = shape_of(d, known)
                count("own_templates", shape, rid)
                for h in ours:
                    count("catalog_heads_in_own_templates", h, rid)
                if names:
                    count("own_template_names", f"{d.get('id')} — {d.get('title')}", rid)
                    for h in coined:
                        count("coined_heads", h, rid)
            notes = [x for x in record.get(NOTE_KEY) or [] if isinstance(x, dict)]
            notes += [{"t": i.get("t")} for i in resp.get("instances") or [] if isinstance(i, dict) and NOTE_KEY in i]
            n["records with a note on a stretched template"] += bool(notes)
            for x in notes:                                   # (a note on an instance of the reply's own template: no name of it here)
                count("stretched", x.get("t") if x.get("t") in ids else "(an instance of a template of the reply's own)", rid)
            unmapped = [u for u in resp.get("unmapped") or [] if isinstance(u, dict)]
            n["records with words reported unmapped"] += bool(unmapped)
            for u in unmapped:
                code = u.get("code")
                count("unmapped", code if isinstance(code, str) and _CODE.fullmatch(code) else "(no gap code)", rid)
            left = [x for x in (record.get("validation") or {}).get("left_out") or [] if isinstance(x, dict)]
            n["records with a piece left out of the statements"] += bool(left)
            for x in left:
                count("left_out", str(x.get("kind")), rid)
            for issue in resp.get("issues") or []:
                if isinstance(issue, dict):                   # the place as the parser names it is shown only when it is a template's id
                    count("issues", issue.get("where") if issue.get("where") in ids else "(a place that is no template's id)", rid)
    out = {"counts": dict(n), "unreadable": problems}
    for name, table in tables.items():
        out[name] = {k: [v[0], len(v[1])] for k, v in sorted(table.items(), key=lambda kv: (-kv[1][0], kv[0]))}
    return out


TITLES = [("own_templates", "TEMPLATES OF THE REPLY'S OWN, by shape (kind · the catalog heads it writes with)", "declarations"),
          ("catalog_heads_in_own_templates", "… the catalog heads those templates write with", "declarations"),
          ("stretched", "CATALOG TEMPLATES THE PARSER SAYS IT STRETCHED", "notes"),
          ("unmapped", "WORDS REPORTED UNMAPPED, by gap code", "spans"),
          ("left_out", "PIECES LEFT OUT OF THE STATEMENTS, by kind", "pieces"),
          ("issues", "REMARKS ON THE INSTRUCTIONS, by the place they name", "remarks"),
          ("own_template_names", "THE PARSER'S OWN NAMES (may echo the texts): its templates", "declarations"),
          ("coined_heads", "THE PARSER'S OWN NAMES (may echo the texts): the heads it coined", "declarations")]


def render(result: dict, top: int = 20) -> str:
    lines = []
    for key, value in result["counts"].items():
        lines.append(f"{value:7d}  {key}")
    for name, title, unit in TITLES:
        table = result.get(name) or {}
        if not table:
            continue
        lines += ["", f"{title} ({sum(v[0] for v in table.values())} {unit}, {len(table)} kinds)"]
        for k, (count, records) in list(table.items())[:top]:
            lines.append(f"{count:7d}  in {records:4d} record{'s' if records != 1 else ' '}  {k}")
        if len(table) > top:
            lines.append(f"         … and {len(table) - top} more (--top)")
    if result["unreadable"]:
        lines += ["", f"NOT READ ({len(result['unreadable'])}):"] + [f"         {w}" for w in result["unreadable"][:top]]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("records", nargs="+", help="files of run records: .json (one record or a list) or .jsonl")
    ap.add_argument("--json", action="store_true", help="the counts as JSON")
    ap.add_argument("--names", action="store_true", help="list the parser's own names too: its templates' ids and titles, "
                                                         "the heads it coined — its words, which may echo the texts")
    ap.add_argument("--top", type=int, default=20, help="rows a table (default 20)")
    args = ap.parse_args(argv)
    result = tally(args.records, names=args.names)
    print(json.dumps(result, ensure_ascii=False, indent=1) if args.json else render(result, args.top))
    return 0 if result["counts"].get("records") else 1


if __name__ == "__main__":
    sys.exit(main())
