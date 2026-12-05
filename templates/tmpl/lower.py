"""LOWERING, THE SHARED PART: a term as text, and the emitter's own NOTATION.

The emitter (``tmpl.emit``) decides WHAT a parse states: per statement a RECORD — its label, its term (a tree of heads,
symbols, ``$`` variables, numbers and string literals), its truth value as numbers — and the symbols' types as DATA.
HOW ONE CONSUMER WRITES THEM is a lowering, a module of its own for each kind of consumer:

    tmpl.lower_pettachainer   PeTTaChainer (upstream master, target ``pettachainer-master``): statements,
                              declarations, queries, and what that engine is told before it loads them
    tmpl.lower_clerk          an intake that keys and prices CLAIMS by who said them: the claim forms

What the lowerings share is here:

    Str                 a string literal among a term's leaves
    render(term)        -> the term as a MeTTa s-expression (a string literal in quotes)
    fmt_num(v)          -> a number as the corpus writes it
    leaves(term)        -> the term as an s-expression reader sees its text (numbers and string literals in their
                           written form): for consumers that work on token trees
    SUBSTRATE           the typed substrate's file: the heads with their kinds, the catalog's open lists

and so is THE NOTATION: the records as text with nothing of a consumer in it — the form in which the emitter's callers,
the stored suite records, the validator's type check and the tests read a parse:

    statement(record)   -> ``(: <label> <term> (STV <strength> <confidence>))``
    declarations(types, functions)   -> a symbol's type ``(: <symbol> <Type>)``, a skolem function's
                           ``(: <stem> (-> Atom … <Type>))``
    notation(emitted)   -> an emitter result as ``{"statements": [...], "declarations": [...]}``
    query(pattern)      -> ``(: $prf <pattern> $tv)``: the proof and the truth value left open (a question asks for both)
    question(asked)     -> a question (``tmpl.query.ask``) as ``{"queries": [one per reading], "definitions": [the
                           statements its readings need beside the knowledge base]}``

The notation is read, not loaded: a consumer loads what its lowering writes (upstream PeTTaChainer master refuses a
narrowed class as the notation writes it).
"""
from __future__ import annotations

import os

#: the typed substrate: what a lowering reads about a head (its kind) and the catalog's open lists
SUBSTRATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "atom-type-substrates.json")


class Str(str):
    """A string literal (rendered with quotes)."""


def fmt_num(v) -> str:
    """Numbers as the corpus writes them: floats keep a decimal point (1.0), ints stay ints."""
    if isinstance(v, bool):
        return str(v).lower()
    return str(v)


def render(term) -> str:
    """A term as a MeTTa s-expression."""
    if isinstance(term, list):
        return "(" + " ".join(render(x) for x in term) + ")"
    if isinstance(term, Str):
        return '"' + term.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(term, (int, float)):
        return fmt_num(term)
    return str(term)


def leaves(term):
    """The term with every leaf in its written form — the tree an s-expression reader returns for ``render(term)``
    (a string literal keeps its quotes, a number is its text): what a consumer of statement texts saw."""
    if isinstance(term, list):
        return [leaves(x) for x in term]
    if isinstance(term, (Str, int, float, bool)):
        return render(term)
    return str(term)


# ------------------------------------------------------------------ the notation: the records as text

def statement(record: dict) -> str:
    """One statement record ``{"name", "term", "truth": [strength, confidence], …}`` in the notation."""
    s, c = record["truth"]
    return f"(: {record['name']} {render(record['term'])} (STV {fmt_num(s)} {fmt_num(c)}))"


def declarations(types: dict, functions: list) -> list[str]:
    """The type declarations of a parse's symbols (``types``: symbol → classes, in the order given) and of its
    skolem functions (``functions``: ``{"stem", "arity", "classes"}``)."""
    lines = []
    for sym, classes in types.items():
        lines += [f"(: {sym} {c})" for c in classes]
    for f in functions:
        args = " ".join(["Atom"] * f["arity"])
        lines += [f"(: {f['stem']} (-> {args} {c}))" for c in f["classes"]]
    return lines


def notation(emitted: dict) -> dict:
    """An emitter result (``records``, ``types``, ``functions``) in the notation: its statements and declarations."""
    return {"statements": [statement(r) for r in emitted["records"]],
            "declarations": declarations(emitted["types"], emitted["functions"])}


def query(pattern) -> str:
    """A query pattern (a term with ``$`` variables) in the notation: the proof and the truth value open."""
    return f"(: $prf {render(pattern)} $tv)"


def question(asked: dict) -> dict:
    """A question's readings (``tmpl.query.ask``) in the notation: one query per reading, and the definitions the
    readings need beside the knowledge base (each once)."""
    queries = [query(rd["pattern"]) for rd in asked["readings"]]
    defs, seen = [], set()
    for rd in asked["readings"]:
        for d in rd["definitions"]:
            text = statement(d)
            if text not in seen:
                seen.add(text)
                defs.append(text)
    return {"queries": queries, "definitions": defs}
