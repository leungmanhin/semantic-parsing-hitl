"""WHAT A STATEMENT MUST BE — the structural half of the type check, with no engine.

The type check (``tmpl.typecheck``, C9 of ``tmpl.validate``) asks the engine for a statement's type, and a term whose
head has the wrong number of arguments has none: an empty conjunction ``(And)`` fails it, and so does a leaked
``None``. It REPORTS: the validator runs it over every reply it validates, and the statement is in the result with a
``type`` finding beside it. It does not run where there is no engine (``skipped``), on a question (its records are a
query's content), or for a caller that takes the emitter's statements as they come; and what it reports was still
written. The emitter rendered whatever its tables gave it: a clause whose every conjunct had gone was ``(And)`` —
``(Not (And))`` under a denial —, a slot a shape needed and the reply left out was ``None``, an argument was dropped.

``problems(term)`` reads one term — the emitter's tree (lists, symbols, ``$`` variables, numbers, ``lower.Str``
literals) or a reader's (a string literal as its quoted token) — and says what is wrong with it:

  EVERYWHERE
    · an empty term ``()``, and a head with nothing under it: ``(And)``, ``(Not)``, ``(Past)``;
    · a head that is no symbol: a variable, a number, a string literal, a nested term;
    · a CONNECTIVE (a head the substrate declares ``variadic``: ``And``, ``Or``) with fewer members than it declares
      — a bundle of one is that one, a bundle of none is nothing;
    · a leaf that is no leaf of the notation: nothing at all (``None``), a truth value of the program (``True``), an
      instance reference (``@x1``), a slot's placeholder (``{over}``), an empty word or string, a word that is not
      ONE token (a space or a bracket inside it would change the term's shape when it is read back);
  AND, outside the argument positions the substrate types ``Atom`` (a narrowed class's description, which leaves the
  described thing out of every atom — ``(Narrow kettle (Member old))`` —, an asked word: unchecked by design, here
  as in the type check),
    · a DECLARED head with a number of arguments it does not declare (``atom-type-substrates.json``, from which the
      type declarations are generated: ``Not`` 1, ``Implication`` 2, a role 2, …).

``truth_problems`` holds a truth value to two numbers between 0 and 1; ``record_problems`` a statement record to
both, and its name to one token.

WHO CALLS IT. The emitter, for every statement as it adds it (``emit._Emitter.add``), IN THE DEFAULT MODE: a statement
that is not well formed is not written, and the reply is refused with the instance that would have stated it named —
as the default mode refuses any reply it cannot write whole. THE IMPROVISE MODE (``tmpl.partial``, which asks the
emitter with ``well_formed_only=False``) writes such a statement as it comes, as it always did: that mode never
withholds what it could write, and those who use it would rather have the statement with a finding beside it than
lose the instance that states it and what hangs on that instance. The finding is the validator's, from this module
(``validate.wellformed_findings``: ``not-well-formed``, on every such statement) — the type check reports most of
them as well, but not one inside a narrowed class's description, and none where it does not run. Nothing else calls
it at run time; ``tests/test_wellformed.py`` holds every question's patterns and every statement of the lowering for
upstream master to it over the catalog's cases.
"""
from __future__ import annotations

import math
import re

from . import typecheck as TC
from .lower import Str, render

_TOKEN = re.compile(r'[^\s()"]+')
_PROGRAM = ("None", "True", "False")
_heads: dict | None = None


def heads() -> dict:
    """The substrate's heads (``typecheck.load_substrate``: the open-class prepositions among them), read once."""
    global _heads
    if _heads is None:
        _heads = TC.load_substrate()["heads"]
    return _heads


def arities(entry: dict) -> tuple[set, int | None]:
    """``(the argument counts a head declares, None)`` — or, for a variadic head, ``(set(), its least count)``."""
    if entry.get("variadic"):
        return set(), min(TC.arities_of(entry) or [1])
    counts = {len(a) for a, _ in TC.signatures(entry)}
    if entry.get("oblique_types"):                           # a declared head that is also a preposition written as itself
        counts.add(len(entry["oblique_types"]))
    return counts, None


def shown(term, limit: int = 160) -> str:
    """A term as text, cut short for a message."""
    text = render(term)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _leaf(x) -> str | None:
    """What is wrong with a leaf, or None."""
    if isinstance(x, Str):
        return "an empty string literal" if x == "" else None
    if x is None:
        return "nothing where a leaf should be (None)"
    if isinstance(x, bool):
        return f"the program's truth value {x!r} as a leaf"
    if isinstance(x, (int, float)):
        return None if math.isfinite(x) else f"the number {x!r}"
    if not isinstance(x, str):
        return f"a leaf that is no word, number or string: {type(x).__name__}"
    if len(x) >= 2 and x[0] == '"' and x[-1] == '"':         # a string literal as a reader sees it: its quoted token
        return "an empty string literal" if x == '""' else None
    if x in _PROGRAM:
        return f"the program's value {x} as a symbol"
    if x.startswith("@"):
        return f"an instance reference left in the statement: {x}"
    if "{" in x or "}" in x:
        return f"a slot's placeholder left in the statement: {x}"
    if not _TOKEN.fullmatch(x):
        return f"a word that is not one token of the notation: {x!r}"
    if x == "$":
        return "a variable with no name"
    return None


def problems(term, declared: bool = True) -> list[str]:
    """What is wrong with a term (the module doc), each thing once, in the order met; [] when it is well formed.
    ``declared=False``: the declared heads are not held to their argument counts (a consumer's spelling)."""
    table = heads()
    out: list[str] = []

    def walk(t, unchecked: bool):
        if not isinstance(t, list):
            why = _leaf(t)
            if why:
                out.append(why)
            return
        if not t:
            out.append("an empty term ()")
            return
        head, args = t[0], t[1:]
        types: list = []
        if isinstance(head, (list, Str)) or not TC.is_symbol(head):
            out.append(f"a term whose head is no symbol: {shown(t)}")
            if isinstance(head, list):
                walk(head, unchecked)
        else:
            why = _leaf(head)
            if why:
                out.append(why)
            entry = table.get(head)
            if not args:
                out.append(f"({head}) — {head} with nothing under it")
            elif entry is not None:
                counts, least = arities(entry)
                if least is not None:
                    if len(args) < least:
                        out.append(f"{head} bundles {least} or more and has {len(args)}: {shown(t)}")
                elif declared and not unchecked and len(args) not in counts:
                    out.append(f"{head} takes {' or '.join(str(n) for n in sorted(counts))} argument(s) and has {len(args)}: {shown(t)}")
                types = TC.arg_types_here_for(entry, len(args))
        for i, a in enumerate(args):
            walk(a, unchecked or (i < len(types) and types[i] == "Atom"))

    walk(term, False)
    return list(dict.fromkeys(out))


def truth_problems(truth) -> list[str]:
    """A truth value is two numbers between 0 and 1: its strength and its confidence."""
    if not (isinstance(truth, (list, tuple)) and len(truth) == 2):
        return [f"a truth value that is no pair of numbers: {truth!r}"]
    return [f"a truth value's {name} is no number between 0 and 1: {v!r}"
            for name, v in zip(("strength", "confidence"), truth)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not 0.0 <= v <= 1.0]


def record_problems(record: dict, declared: bool = True) -> list[str]:
    """A statement record ``{"name", "term", "truth"}``: its term, its truth value, and its name as one token."""
    out = problems(record.get("term"), declared) + truth_problems(record.get("truth"))
    name = record.get("name")
    if not (isinstance(name, str) and _TOKEN.fullmatch(name) and not name.startswith("$")):
        out.append(f"a statement name that is not one token: {name!r}")
    return out
