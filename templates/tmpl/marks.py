"""THE IMPROVISE MODE'S MARKS, ON THE STATEMENTS — where a consumer reads them.

In the improvise mode the parser says two things about its own parse: a NOTE on each instance it wrote by stretching
a template of the catalog (``"improvised": "<what was stretched>"``, kept in the record's ``improvised``), and the
TEMPLATES it declared itself where the catalog had none (``tmpl.imagine``). Both are said of INSTANCES; a consumer
reads STATEMENTS — the emitter's, the engine's, the claims. This module carries the one to the other: every
statement gets the notes and the own templates of the instances it is written from —

    its own instance (the record's ``inst``), and
    every instance the emitter wrote inside it or with it (the emitter's ``holds``: a scope's clauses, a rule's range,
    an attachment under its head, an instance that states the same statement again).

The join cannot be made from the statements alone: a negation, a modal and a rule have no symbol, so nothing in a
statement names the negation that is written inside it. The emitter knows, and says so in ``holds``.

A MARK IS A FIELD. No statement is added, changed or left out for it and no truth value moves; what a consumer does
with a marked statement — reviews it, weighs it, keeps it apart, nothing — is the consumer's.

    {"<statement name>": {"improvised":    [{"id", "t", "note"}, …],     the parser's notes, in the reply's order
                          "own_templates": [{"id", "title"}, …]}}        the reply's own templates, in order of use

Only a statement with a mark is listed, and only the kinds it has. A note is on every statement its instance is
written in (an instance of three statements marks the three: a note is about the instance). A note whose instance
is in no statement — it was left out, or nothing renders it — is returned apart, never dropped.

Where the marks are (each only for a parse made in the improvise mode):

    tmpl.validate.inspect / validate    ``marks`` and ``notes_without_statement`` in the result;
    semantic-parse.py                   the same two under the record's ``validation``;
    tmpl.blocks.block_records           ``marks`` in a sentence's record (ids as the block names them, ``s<k>.<id>``);
    tmpl.lower_pettachainer.lower       ``marks`` in the result when the emitted dict it is given says them;
    tmpl.lower_clerk.proposals          ``improvised`` and ``own_templates`` in each claim's ``detail`` (those of all
                                        its records) and on an entry of ``folded`` / ``kept`` / ``not_carried`` that
                                        has any; ``improvised`` on a ``left_out`` piece; ``notes_without_statement``.
"""
from __future__ import annotations

NOTE_KEY = "improvised"                                   # the note the mode's instruction asks for, on an instance


def notes_of(instances, notes=None) -> list:
    """The parser's notes as one list ``[{"id", "t", "note"}]``, in instance order: those still on the instances (a
    reply as received) followed by those already taken out of them (``notes``: a record's ``improvised``). The same
    note is never listed twice."""
    out = [{"id": r.get("id"), "t": r.get("t"), "note": r[NOTE_KEY]}
           for r in instances or [] if isinstance(r, dict) and r.get(NOTE_KEY) is not None]
    for n in notes or []:
        if isinstance(n, dict) and n.get("note") is not None:
            n = {"id": n.get("id"), "t": n.get("t"), "note": n["note"]}
            if n not in out:
                out.append(n)
    return out


def of_statements(records, holds, instances, notes, own=()) -> tuple[dict, list]:
    """``(the marks by statement name, the notes that are in no statement)`` — the module doc. ``records`` and
    ``holds`` are the emitter's, ``instances`` the instances the statements are made of, ``notes`` the parser's
    (``notes_of``), ``own`` the reply's own templates as read (``tmpl.imagine.public``: ``id`` and ``title``)."""
    template_of = {r.get("id"): r.get("t") for r in instances or [] if isinstance(r, dict)}
    titles = {t["id"]: t.get("title") for t in own or [] if isinstance(t, dict) and t.get("id")}
    notes = list(notes or [])
    marks, placed = {}, set()
    for r in records or []:
        ids = list(dict.fromkeys(i for i in [r.get("inst"), *((holds or {}).get(r["name"]) or [])] if i is not None))
        said = [dict(n) for n in notes if n.get("id") in ids]
        templates = list(dict.fromkeys(t for t in (template_of.get(i) for i in ids) if t in titles))
        mark = {}
        if said:
            mark["improvised"] = said
            placed.update(n["id"] for n in said)
        if templates:
            mark["own_templates"] = [{"id": t, "title": titles[t]} for t in templates]
        if mark:
            marks[r["name"]] = mark
    return marks, [dict(n) for n in notes if n.get("id") not in placed]


def together(marks: dict, names) -> dict:
    """The marks of several statements as those of one thing written from them all (a claim): ``{"improvised": […],
    "own_templates": […]}``, each note and each template once, in order; both keys always there."""
    said, templates = [], []
    for name in names or []:
        mark = (marks or {}).get(name) or {}
        said += [n for n in mark.get("improvised") or [] if n not in said]
        templates += [t for t in mark.get("own_templates") or [] if t not in templates]
    return {"improvised": said, "own_templates": templates}


def on_left_out(left_out: list, notes: list) -> tuple[list, list]:
    """``(the left-out pieces, each with the notes of the instances that went with it under "improvised" when it has
    any; the notes that are on none of them)``."""
    out, placed = [], set()
    for piece in left_out or []:
        said = [dict(n) for n in notes or [] if n.get("id") in (piece.get("ids") or [])]
        placed.update(n["id"] for n in said)
        out.append({**piece, NOTE_KEY: said} if said else piece)
    return out, [n for n in notes or [] if n.get("id") not in placed]
