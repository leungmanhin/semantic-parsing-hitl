"""LOWERING, THE SHARED PART: a term as text.

The emitter (``tmpl.emit``) decides WHAT a parse states: per statement a RECORD — its label, its term (a tree of heads,
symbols, ``$`` variables, numbers and string literals), its truth value as numbers — and the symbols' types as DATA.
HOW ONE CONSUMER WRITES THEM is a lowering, a module of its own for each kind of consumer:

    tmpl.lower_pettachainer   PeTTaChainer — our engine line (target ``pettachainer``) and upstream master (target
                              ``pettachainer-master``): statements, declarations, queries, and what that engine is
                              told before it loads them
    tmpl.lower_clerk          an intake that keys and prices CLAIMS by who said them: the claim forms

What the lowerings share is here:

    Str                 a string literal among a term's leaves
    render(term)        -> the term as a MeTTa s-expression (a string literal in quotes)
    fmt_num(v)          -> a number as the corpus writes it
    leaves(term)        -> the term as an s-expression reader sees its text (numbers and string literals in their
                           written form): for consumers that work on token trees
    SUBSTRATE           the typed substrate's file: the heads with their kinds, the catalog's open lists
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
