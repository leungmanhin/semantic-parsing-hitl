"""TEMPLATES OF THE PARSER'S OWN — the improvise mode only.

The catalog cannot hold a template for every construction a text may use. In the improvise mode the parser first
takes the nearest template; where none carries what the text says, it may DECLARE a template of its own in the reply,
under ``templates``, and use it like any other. This module reads those declarations, checks their form and returns
the catalog the reply is read with: the catalog plus the reply's own templates, each turned into the catalog's own
kind of declaration (``slots``, ``emits``). NOTHING ELSE CHANGES: the emitter and the validator read an instance of
such a template through its declaration exactly as they read every other instance, so every check and every lint
applies to it — a missing slot, a dangling reference, a clause named where a thing is expected, a variable outside a
rule. In the default mode ``templates`` is not read and a template the catalog lacks is refused as it always was.

A declaration, as the mode's instruction asks for it:

    {"id":      "<a name of its own, lowercase with hyphens>",        (underscores are read too)
     "kind":    "predication" | "scope" | "attachment" | "link",
     "title":   "<one line: what the construction says>",
     "slots":   {"<slot>": "event" | "thing" | "clauses" | "word" | "text" | "number", …},
     "attaches": "<slot>",                                    (an attachment only)
     "renders": ["(<Head> {<slot>} …)", …]}

``kind`` is the catalog's own division (the sections of the prompt):
  predication  a statement of its own — an event, a state, a relation. When a shape writes ``@id`` it mints a
               symbol that other instances may name; when none does it mints nothing (it can still stand among a
               scope's clauses, and nothing can name it as an event);
  scope        an operator over clauses: its ``clauses`` slots hold instances that are written inside its shapes and
               asserted nowhere else;
  attachment   something said of one instance, named by the slot ``attaches`` gives: it is written wherever that
               instance is written — at the top level, inside a rule, under a negation;
  link         a relation between instances that are each stated on their own.
A slot's kind says what the instance puts there: ``event`` the ``"@id"`` of a predication, ``thing`` the ``"@id"``
of a referent (or a bare noun), ``clauses`` a list of ``"@id"`` whose content the template holds, ``word`` a lemma,
``text`` words kept as written, ``number`` a number. Every declared slot is required (the template is made for the
sentence at hand). A slot that no shape renders is read all the same — the catalog's own templates keep the word as
written that way — and NOTED (``notes``: the advisory finding ``slot-not-rendered``), since what it holds is in no
statement. A plain word a shape writes (a fixed class: ``(Member @id swap)``) is declared a Class with that shape, as
the catalog's own shapes declare theirs.

Two rules of the first draft are gone since the first paid check (pass 6, 2026-12-01): "a predication writes @id" and
"every slot is in a shape" refused four replies whose statements the emitter writes without complaint.

``renders`` are the statements one instance stands for, in the notation the prompt's examples show: a head, then
``{slot}`` for a slot's value, ``@id`` for a predication's own symbol, a bare lowercase word for a class, a number,
``"{slot}"`` in quotes for a text slot. A head is one the catalog already uses (``Or``, ``Not``, ``By`` …: its
meaning and its type stay what they are) or a NEW one, named in CamelCase for what it says.

What comes back from ``catalog_for``:
  the catalog to read the reply with (the catalog itself when the reply declares nothing);
  the problems, each a sentence — any of them makes the reply malformed, as a malformed instance does;
  the declarations as read (``imagined``: id, kind, title, the new heads) — the run record keeps them: every
  imagined template is a note on what the catalog lacks, and a candidate for it.
A key of a declaration that is none of the six is not read (a note the parser added is no fault of the template); an
empty ``attaches`` counts as none.

A NEW HEAD AND THE TYPE CHECK (C9). The substrate types every head of the catalog; a head a reply coins is in no
substrate, and a statement that holds one inside a known head, or over a rule's skolem term, would fail the type
check for that reason alone. So a new head is typed from its own template: each argument by the kind of the slot
that fills it (``ARG_TYPES``), the result a Proposition. ``head_declarations`` gives the lines the checker loads
(``(: Head (-> <argument types> Proposition))``, one per use) and ``head_entries`` the same as substrate entries,
which ``tmpl.typecheck`` reads for that record alone. A head the substrate knows keeps its own type, so a template
of the reply's own that misuses one (an entity where ``Agent`` takes an event) is a type finding like any other.
"""
from __future__ import annotations

import re

from . import catalog as CAT, emit as E

KINDS = ("predication", "scope", "attachment", "link")
#: what the parser writes for a slot → the catalog's slot declaration (every slot of an imagined template is required)
SLOT_KINDS = {
    "event": {"type": "filler", "class": "Event"},
    "thing": {"type": "filler", "class": "Entity"},
    "clauses": {"type": "refs", "class": "Proposition"},
    "word": {"type": "lemma", "class": "Class"},
    "text": {"type": "string"},
    "number": {"type": "number"},
}
#: … and the type a NEW head gets for an argument of that kind (``Instance``: a thing may be an entity or a time)
ARG_TYPES = {"event": "Event", "thing": "Instance", "clauses": "Proposition", "word": "Class", "text": "String",
             "number": "Number"}
RESERVED = ("t", "id", "span", "improvised")
MAX_TEMPLATES = 8                                         # in one reply

_ID = re.compile(r"[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*")
_SLOT = re.compile(r"[a-z][a-z0-9_]*")
_HEAD = re.compile(r"[A-Z][A-Za-z0-9]*")
_WORD = re.compile(r"[a-z][a-z0-9_]*")
_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
_PLACE = re.compile(r"\{([^{}]*)\}")


def _parse(atom: str):
    """One shape as a tree of tokens, or None when it is not one parenthesized expression."""
    toks = E._TOKEN.findall(atom)
    pos = 0

    def read():
        nonlocal pos
        if pos >= len(toks):
            raise ValueError
        tok = toks[pos]
        pos += 1
        if tok == "(":
            items = []
            while pos < len(toks) and toks[pos] != ")":
                items.append(read())
            if pos >= len(toks):
                raise ValueError
            pos += 1
            return items
        if tok == ")":
            raise ValueError
        return tok

    try:
        tree = read()
    except ValueError:
        return None
    return tree if pos == len(toks) and isinstance(tree, list) else None


def _walk(tree):
    """Every sub-expression of a shape (the lists), outermost first."""
    yield tree
    for x in tree[1:]:
        if isinstance(x, list):
            yield from _walk(x)


def _check_shape(tid: str, n: int, atom, slots: dict, mints: bool) -> tuple[list, set, list, list]:
    """``(problems, slots the shape renders, its sub-expressions, the plain words it writes)`` for one entry of
    ``renders``."""
    where = f"template {tid}: renders[{n}]"
    if not isinstance(atom, str) or not atom.strip():
        return [f"{where} is not a shape (a string like \"(Head {{slot}} …)\")"], set(), [], []
    tree = _parse(atom)
    if tree is None:
        return [f"{where} {atom!r} is not one parenthesized expression"], set(), [], []
    problems, used, exprs, words = [], set(), [], []
    for expr in _walk(tree):
        if not expr:
            problems.append(f"{where}: an empty expression ()")
            continue
        exprs.append(expr)
        head = expr[0]
        if not isinstance(head, str) or not _HEAD.fullmatch(head):
            problems.append(f"{where}: {head if isinstance(head, str) else '(…)'!r} stands where a head is expected "
                            f"(a head is a CamelCase word: Or, InsteadOf)")
        for tok in expr[1:]:
            if isinstance(tok, list):
                continue
            if tok == "@id":
                if not mints:
                    problems.append(f"{where}: @id is the symbol a predication mints; this template is no predication")
                continue
            quoted = tok.startswith('"')
            names = _PLACE.findall(tok)
            if quoted:
                if len(names) != 1 or tok != '"{' + names[0] + '}"':
                    problems.append(f"{where}: {tok} — a quoted string holds exactly one text slot, \"{{slot}}\"")
                    continue
            elif names:
                if tok != "{" + names[0] + "}":
                    problems.append(f"{where}: {tok!r} — a placeholder stands alone, {{slot}}")
                    continue
            else:
                if _WORD.fullmatch(tok):
                    words.append(tok)
                elif not _NUMBER.fullmatch(tok):
                    problems.append(f"{where}: {tok!r} is neither a slot ({{slot}}), a lowercase word nor a number "
                                    f"(a variable or a symbol of the program's is not written in a template)")
                continue
            name = names[0]
            if name not in slots:
                problems.append(f"{where}: {{{name}}} is not a slot of the template")
                continue
            used.add(name)
            if quoted != (slots[name] == "text"):
                problems.append(f"{where}: {{{name}}} is a {slots[name]} slot — "
                                + ("only a text slot is written in quotes" if quoted else "a text slot is written in quotes, \"{" + name + "}\""))
    return problems, used, exprs, words


def declare(entry, catalog: dict, taken: set) -> tuple[dict | None, list[str], dict | None]:
    """One declaration of the reply → ``(the catalog declaration, problems, what was read)``; the first and the last
    are None when there are problems."""
    if not isinstance(entry, dict):
        return None, ["templates: an entry is not an object"], None
    tid = entry.get("id")
    if not isinstance(tid, str) or not _ID.fullmatch(tid):
        return None, [f"templates: id {tid!r} is not a name (lowercase words joined by hyphens)"], None
    if tid in RESERVED:
        return None, [f"templates: {tid!r} cannot name a template"], None
    problems = []
    if tid in catalog:
        problems.append(f"template {tid}: the catalog has a template of that name — use it, or give yours a name of its own")
    if tid in taken:
        problems.append(f"template {tid}: declared twice")
    kind = entry.get("kind")
    if kind not in KINDS:
        problems.append(f"template {tid}: kind {kind!r} is not one of {', '.join(KINDS)}")
    slots = entry.get("slots")
    if not isinstance(slots, dict) or not slots:
        problems.append(f"template {tid}: slots must name at least one slot and its kind")
        slots = {}
    for sname, skind in slots.items():
        if not isinstance(sname, str) or not _SLOT.fullmatch(sname) or sname in RESERVED:
            problems.append(f"template {tid}: {sname!r} cannot name a slot")
        if skind not in SLOT_KINDS:
            problems.append(f"template {tid}: slot {sname} is {skind!r}, not one of {', '.join(SLOT_KINDS)}")
    slots = {s: k for s, k in slots.items() if isinstance(s, str) and _SLOT.fullmatch(s) and s not in RESERVED and k in SLOT_KINDS}
    attaches = entry.get("attaches") or None
    if kind == "attachment":
        if attaches not in slots or slots[attaches] not in ("event", "thing"):
            problems.append(f"template {tid}: an attachment names, under attaches, the event or thing slot it is written with")
    elif attaches is not None:
        problems.append(f"template {tid}: attaches belongs to an attachment; this is a {kind}")
    if kind == "scope" and "clauses" not in slots.values():
        problems.append(f"template {tid}: a scope holds clauses — it needs a slot of kind clauses")
    renders = entry.get("renders")
    if not isinstance(renders, list) or not renders:
        problems.append(f"template {tid}: renders must list at least one shape")
        renders = []
    used, exprs, own, fixed = set(), [], False, []
    for n, atom in enumerate(renders):
        p, u, x, w = _check_shape(tid, n, atom, slots, kind == "predication")
        problems += p
        used |= u
        exprs += x
        fixed.append(w)
        own = own or (isinstance(atom, str) and "@id" in atom)
    if problems:
        return None, problems, None
    t = {"id": tid, "family": kind, "shape": "imagined", "trigger": {}, "examples": {},
         "slots": {"id": {"type": "id", "required": True},
                   **{s: {**SLOT_KINDS[k], "required": True, **({"attaches": True} if s == attaches else {})} for s, k in slots.items()}},
         "emits": [{"atom": a, **({"declare": {w: "Class" for w in words}} if words else {})} for a, words in zip(renders, fixed)]}
    if isinstance(entry.get("title"), str) and entry["title"].strip():
        t["title"] = entry["title"].strip()
    if kind == "predication" and own:                     # a symbol of its own only when a shape writes it
        t["mints"] = {"id": "Event"}
    broken = CAT.check_template(t, tid + ".yaml")          # the invariants every template of the catalog meets
    if broken:
        return None, [f"template {tid}: {p}" for p in broken], None
    return t, [], {"id": tid, "kind": kind, "title": t.get("title"), "slots": dict(slots), "attaches": attaches,
                   "renders": list(renders), "exprs": exprs, "unrendered": [s for s in slots if s not in used]}


def catalog_for(reply, catalog: dict) -> tuple[dict, list[str], list[dict]]:
    """``(the catalog to read the reply with, problems, the declarations as read)`` — the module doc."""
    declared = reply.get("templates") if isinstance(reply, dict) else None
    if declared is None or declared == []:
        return catalog, [], []
    if not isinstance(declared, list):
        return catalog, ["`templates` is not a list"], []
    problems, imagined, own = [], [], {}
    if len(declared) > MAX_TEMPLATES:
        problems.append(f"templates: {len(declared)} templates of the reply's own (at most {MAX_TEMPLATES}): the catalog's templates come first")
    for entry in declared:
        t, p, read = declare(entry, catalog, set(own))
        problems += p
        if t is not None:
            own[t["id"]] = t
            imagined.append(read)
    if problems:
        return catalog, problems, []
    return {**catalog, **own}, [], imagined


def new_heads(imagined: list, known) -> dict:
    """``{head: [signature, …]}`` for the heads of the imagined templates' shapes that ``known`` (the substrate's
    heads) does not hold; a signature is the list of its argument types, by the slots that fill it."""
    out: dict = {}
    for read in imagined:
        for expr in read["exprs"]:
            head = expr[0]
            if head in known:
                continue
            sig = []
            for tok in expr[1:]:
                if isinstance(tok, list):
                    sig.append("Proposition")
                elif tok == "@id":
                    sig.append("Event")
                elif _PLACE.search(tok):
                    sig.append(ARG_TYPES[read["slots"][_PLACE.findall(tok)[0]]])
                elif _NUMBER.fullmatch(tok):
                    sig.append("Number")
                else:
                    sig.append("Class")
            if sig not in out.setdefault(head, []):
                out[head].append(sig)
    return out


def head_declarations(imagined: list, known) -> list[str]:
    """The type of every new head, one line per use (the module doc)."""
    return [f"(: {head} (-> {' '.join(sig + ['Proposition'])}))"
            for head, sigs in sorted(new_heads(imagined, known).items()) for sig in sigs]


def head_entries(imagined: list, known) -> dict:
    """The new heads as substrate entries (``tmpl.typecheck``): per head its arities and, per position, the types
    its uses give it (a position two uses type differently takes either)."""
    out = {}
    for head, sigs in sorted(new_heads(imagined, known).items()):
        by_arity: dict = {}
        for sig in sigs:
            have = by_arity.setdefault(len(sig), [[] for _ in sig])
            for pos, ty in enumerate(sig):
                if ty not in have[pos]:
                    have[pos].append(ty)
        arities = sorted(by_arity)
        first = ["|".join(types) for types in by_arity[arities[0]]]
        entry = {"kind": "imagined", "arity": arities[0] if len(arities) == 1 else arities, "arg_types": first,
                 "out": "Proposition"}
        if len(arities) > 1:                              # the other arities, in the form the checker reads them
            entry["arity"] = arities[0]
            entry["legacy_type_defs"] = [f"(: {head} (-> {' '.join('|'.join(t) for t in by_arity[n])} Proposition))"
                                         for n in arities[1:]]
        out[head] = entry
    return out


_KNOWN: dict | None = None


def known_heads() -> dict:
    """The substrate's heads (read once): what a shape may use as it stands."""
    global _KNOWN
    if _KNOWN is None:
        from . import typecheck as T
        _KNOWN = T.load_substrate()["heads"]
    return _KNOWN


def public(imagined: list) -> list[dict]:
    """The declarations as the run record keeps them (id, kind, title, slots, attaches, renders, the new heads)."""
    known = known_heads()
    return [{**{k: im[k] for k in ("id", "kind", "title", "slots", "attaches", "renders")},
             "new_heads": sorted(new_heads([im], known))} for im in imagined]


def notes(imagined: list) -> list[dict]:
    """What is worth a reader's eye and refuses nothing: a slot no shape renders (its value is in no statement)."""
    return [{"kind": "slot-not-rendered",
             "detail": f"template {im['id']}: slot {s} is in no shape — its value is in no statement"}
            for im in imagined for s in im["unrendered"]]
