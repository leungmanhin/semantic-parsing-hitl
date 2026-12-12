"""THE SENTENCE-BY-SENTENCE MODE (NESS recommendations §9.3, prefix causality): a text of several sentences is parsed
one sentence at a time. Each call sees the earlier sentences of its text and their instance records as CONTEXT, and
each sentence's record becomes available at its own boundary — never earlier, and never rewritten by a later
sentence (decided with the owner 2026-11-08: sentence-level availability; additive links first).

A BLOCK is the ordered sentences of one document: the selection rows sharing ``dataset`` and ``doc``, in ``sent``
order; the k-th sentence of a block is ``s<k>`` (from 1).

IDS. The parser writes a sentence's own instances with LOCAL ids (n1, x1, e1 …) and refers to an earlier
sentence's instance by its QUALIFIED id, ``s<k>.<id>``, as the context shows it (``"antecedent": "@s1.x1"``).
``qualify`` renames sentence k's local ids to ``s<k>.<id>`` and rewrites its local references (the reserved
``@now`` stays); ``prefix_problems`` refuses an instance id of another sentence, a reference to a later sentence
and a reference to an earlier id the context does not hold. A slot that holds words as written (the catalog's type
``string``: a name, a tag) holds no reference, whatever its first character: the name ``@Stake`` stays a name.

RECORDS. ``block_records`` emits each PREFIX (sentences 1..k) as one item — one symbol table per block, so the quilt
of sentence 1 is ``sk_quilt_1`` in every later record and a second quilt in sentence 3 is ``sk_quilt_2`` — and gives
sentence k the statements of prefix 1..k that the earlier records do not hold, and its new declarations, with
``available_from`` = k. A statement is WHAT IT STATES: its term — the variables of a rule under any names — at its
truth value. The emitter names the variables and the labels of a text as a whole, so reading a later sentence may
rename an earlier rule's variables or move a label while the statement stays what it was: nothing is issued again
for that, and no record is told of it.

REVISIONS. When reading sentence k CHANGES OR DROPS a statement an earlier record holds — the sentence refers to a
thing that an earlier command, negation, report or rule introduced, so that the thing is now stated outside it; the
sentence negates or scopes over an earlier claim — the earlier record keeps what it said, and sentence k's record
tells: ``supersedes`` lists each such statement, ``{"label", "k", "by"}`` — its label, the sentence whose record
holds it, and the label in THIS record of the statement the same instance now makes in its place (``None`` when it
makes none: the claim now stands inside another statement) —, and a ``revision-needed`` finding counts them. A LABEL
NAMES ONE STATEMENT of its block: a statement that takes the place of an earlier one comes under a label of its own,
``<label>__r<k>`` (the emitter spells no label with a double underscore). A consumer that adds each record's
statements and withdraws what the record supersedes holds exactly what the text so far states, statement for
statement (``standing``); a consumer that only adds holds the earlier forms beside the later ones.

A REVISION THE TEXT ITSELF MAKES. A sentence that denies, replaces or takes back an earlier claim says so in an
instance of the template ``revision`` (``catalog/revision.yaml``): the parser's judgement of WHICH claim is meant, at
its certainty. While the parser is certain, the emitter stops stating that claim (``tmpl.emit``: Taking back), so its
statements come under ``supersedes`` like any other that no longer stands — each such entry with ``revision``, the id
of the instance that took it back — and the record's ``revisions`` holds the link itself: ``{"id", "kind",
"certainty", "target", "by", "applied", "withdrawn", "stated"}`` — the instance, its kind (denies / replaces /
withdraws) and its certainty, the earlier instances it names, the sentence's own instances that state the claim anew,
whether the claim was taken back, the labels of the statements that went with it, and the labels of this record's
statements that stand in its place (the denial; what the ``by`` instances state). A sentence that takes back a
sentence which had itself taken a claim back, and puts nothing in its place (that is not true … forget that), undoes
it: the earlier claim's statements are stated again in this record under the labels they had, and the link's entry
names the links so undone (``undoes``) and those labels (``restored``). A link that took nothing back says
why (``reason``) and is a finding: at less than ``certain`` nothing is taken back, both claims stand
(``revision-open``, advisory); a claim that an earlier sentence's link had taken back already, with nothing put in
its place (that is untrue … in fact she left), leaves nothing to take — the entry names that link (``already``)
and what the two sentences state stands side by side (``revision-already-taken``, advisory); a claim that something
else holds — the content of a report, a clause of a rule, an earlier correction — is not taken back
(``revision-not-applied``).

WHAT WAS NOT READ. Each record carries its sentence's ``unmapped`` spans and ``issues`` as the parser reported them,
and — unless ``lint`` is turned off — its findings hold what the validator's lints say of the sentence alone
(``tmpl.validate``): of its instances (a witness nothing in its sentence mentions …), of its statements (a variable
outside every rule) and, against its text, of its spans, its verbatim values and its content — the content words that
no span reaches, neither parsed nor reported (``content-unaccounted``, advisory: ``validate.ADVISORY_LINTS``). A truth
value the emitter wrote into no statement (``denial-not-stated``, ``strength-not-stated``: ``validate.truth_lints``)
is reported once, with the sentence whose instances bring it about.

QUESTIONS. A sentence that asks (an instance of the ``question`` family: ``catalog/question.yaml``) states nothing:
its record carries no statement and no declaration but the QUERY (``tmpl.query``) — its pattern read against the
prefix before it, the context's referents named by their symbols through the question's corefs — and its
instances never join the prefix, so no later sentence's record holds anything the question only asked.

CONTEXT. ``context_section`` writes the earlier sentences and their qualified instances for the request, the
earliest first, each instance as the parser wrote it WITHOUT its span (the sentence line above it holds those
words; decided with the owner 2026-11-09: "full without spans", 71 % of the full size); the context of sentence
k+1 extends the context of sentence k, so it is a growing, cacheable prefix. The parser's instructions for it are
the prompt's section "Earlier sentences as context" (``catalog/_general.yaml``, key ``context``).

THE PARSER'S MODE. ``parse --mode improvise`` sends the improvise instruction with every sentence (``semantic-parse.py``:
MODES); a stored reply is reused only when it was made in the mode the command runs in, and each sentence's record
carries ``mode`` — and, in the improvise mode, ``improvised``: the parser's notes on the instances it stretched,
``[{"id", "t", "note"}]`` with the sentence's local ids (the labels of such an instance's statements start with
``s<k>_<id>_``). The statements themselves carry no mark: the record's ``marks`` says, for each of its statements by
its label, the notes and the own templates of the instances it is written from (``tmpl.marks``; ids as the block
names them, ``s<k>.<id>``; an earlier record's statement that this sentence is written into is listed too), and
``notes_without_statement`` a note of the sentence whose instance is in no statement. A reply of that mode may
declare templates of its own
(``tmpl.imagine``): in a block such a template has the id ``s<k>.<id>`` — qualified as an instance id is, so two
sentences may each declare one of the same name and a later sentence never touches an earlier one's —, the
sentence's instances name it so (the next sentence's CONTEXT shows them so, and a later sentence may use it by that
id), the prefix is read with the catalog and the templates of the accepted sentences, and the record holds
``imagined``, the declarations as read (one that cannot be read is not read, and is a ``template`` finding).
A PIECE OF AN IMPROVISE SENTENCE THE EMITTER CANNOT WRITE is left out and the rest stated (``tmpl.partial``: that
piece alone where the claim still follows, else the whole claim): the record lists it under ``left_out`` with a
``left-out`` finding, only the kept instances join the prefix, and a later sentence's reference to a left-out
instance is itself such a piece (the CONTEXT a later sentence is parsed under still shows it: the context is the
stored reply). Only the sentence's OWN instances are ever left out: a piece that would take an earlier sentence's
instance, or move one into another scope, leaves the sentence refused whole, as a default-mode sentence always is.

    python -m tmpl.blocks parse --sample SEL.jsonl --out OUT.parsed.jsonl [provider flags]   # walk the blocks in order
    python -m tmpl.blocks records --sample SEL.jsonl --parsed OUT.parsed.jsonl [--doc DOC]   # the per-sentence records
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import catalog as CAT
from . import emit as E
from . import imagine as IM
from . import marks as MK
from . import partial as P
from . import lower as L
from . import lower as NOTATION
from . import manifest as MF
from . import suite as S
from . import validate as V

RESERVED = {"now"}                                   # ids the program supplies (the text's reference time)
QUALIFIED = re.compile(r"^s(\d+)\.(.+)$")

CONTEXT_HEADER = "CONTEXT — the earlier sentences of this text, already parsed (Earlier sentences as context):"
REISSUED = "__r"                                     # <label>__r<k>: the statement that takes the label's place at sentence k


# --------------------------------------------------------------------------
# ids
# --------------------------------------------------------------------------


_CATALOG: dict | None = None


def _catalog(catalog: dict | None = None) -> dict:
    """The catalog given, else the one on disk (loaded once for the process)."""
    global _CATALOG
    if catalog is not None:
        return catalog
    if _CATALOG is None:
        _CATALOG = CAT.load()
    return _CATALOG


def _as_written(inst: dict, key: str, catalog: dict) -> bool:
    """A slot that holds words as written (type ``string``) and so never a reference: a name may start with ``@``."""
    spec = ((catalog.get(inst.get("t")) or {}).get("slots") or {}).get(key) or {}
    return spec.get("type") == "string"


def qualify(instances: list, k: int, catalog: dict | None = None) -> list:
    """Sentence k's instances with their local ids made ``s<k>.<id>`` and their local references rewritten; a
    reference that is already qualified (to an earlier sentence) and the reserved ``@now`` are kept, and so are the
    words of a slot that holds words as written."""
    catalog = _catalog(catalog)

    def ref(v):
        if E.is_ref(v):
            body = v[1:]
            return v if body in RESERVED or QUALIFIED.match(body) else f"@s{k}.{body}"
        if isinstance(v, list):
            return [ref(x) for x in v]
        return v
    out = []
    for inst in instances or []:
        if not isinstance(inst, dict):
            out.append(inst)
            continue
        new = {}
        for key, val in inst.items():
            if key == "id" and isinstance(val, str) and not QUALIFIED.match(val):
                new[key] = f"s{k}.{val}"
            elif key in ("t", "span") or _as_written(inst, key, catalog):
                new[key] = val
            else:
                new[key] = ref(val)
        out.append(new)
    return out


def own_templates(templates, k: int) -> dict:
    """The templates sentence k's reply declares itself (the improvise mode, ``tmpl.imagine``): the id the reply gave
    each → the id it has in the block, ``s<k>.<id>``."""
    return {t["id"]: f"s{k}.{t['id']}" for t in templates or []
            if isinstance(t, dict) and isinstance(t.get("id"), str) and not QUALIFIED.match(t["id"])}


def qualify_templates(instances: list, k: int, templates) -> list:
    """Sentence k's instances, each instance of a template its reply declared naming it by the qualified id."""
    own = own_templates(templates, k)
    return [{**i, "t": own[i["t"]]} if isinstance(i, dict) and isinstance(i.get("t"), str) and i["t"] in own else i
            for i in instances or []]


def _block_id(iid, k: int):
    """An instance id of sentence k as the block names it (``qualify``): ``s<k>.<id>``, unless it is so already."""
    return iid if not isinstance(iid, str) or iid in RESERVED or QUALIFIED.match(iid) else f"s{k}.{iid}"


def _refs(v):
    if E.is_ref(v):
        yield v[1:]
    elif isinstance(v, list):
        for x in v:
            yield from _refs(x)


def prefix_problems(qualified: list, k: int, earlier_ids: set, catalog: dict | None = None) -> list[str]:
    """What breaks prefix causality in sentence k's qualified instances: an instance id of another sentence, a
    reference to a later sentence, a reference to an earlier instance the context does not hold."""
    catalog = _catalog(catalog)
    problems = []
    own = {i.get("id") for i in qualified if isinstance(i, dict)}
    for inst in qualified:
        if not isinstance(inst, dict):
            continue
        m = QUALIFIED.match(str(inst.get("id") or ""))
        if not m or int(m.group(1)) != k:
            problems.append(f"instance {inst.get('id')}: a sentence writes only its own instances (local ids)")
        for key, val in inst.items():
            if key in ("t", "id", "span") or _as_written(inst, key, catalog):
                continue
            for body in _refs(val):
                if body in RESERVED:
                    continue
                q = QUALIFIED.match(body)
                if not q:
                    continue
                j = int(q.group(1))
                if j > k:
                    problems.append(f"{inst.get('id')}.{key} refers to @{body}, in a later sentence")
                elif j < k and body not in earlier_ids:
                    problems.append(f"{inst.get('id')}.{key} refers to @{body}, which the context does not hold")
                elif j == k and body not in own:
                    problems.append(f"{inst.get('id')}.{key} refers to @{body}, which this sentence does not define")
    return problems


# --------------------------------------------------------------------------
# records
# --------------------------------------------------------------------------


def _content(record: dict) -> tuple:
    """What a statement states, whatever it is called: its term with the variables of its rules named in their order
    of first use — a rule states the same under any names for its variables —, and its truth value. A variable that
    also stands outside every rule (the validator's ``free-variable``) is bound by nothing here and keeps its name."""
    names: dict = {}
    free: set = set()

    def variable(x) -> bool:
        return isinstance(x, str) and not isinstance(x, L.Str) and x.startswith("$")

    def scan(term, bound: bool):
        if isinstance(term, list):
            inside = bound or (bool(term) and term[0] in ("Implication", "Equivalence"))
            for x in term:
                scan(x, inside)
        elif variable(term) and not bound:
            free.add(term)

    def canon(term):
        if isinstance(term, list):
            return [canon(x) for x in term]
        if variable(term) and term not in free:
            return names.setdefault(term, f"${len(names) + 1}")
        return term

    scan(record["term"], False)
    strength, confidence = record["truth"]
    return (L.render(canon(record["term"])), float(strength), float(confidence))


def _lints(sentence: dict, rec: dict, catalog: dict, earlier: list) -> list:
    """The validator's lints for ONE sentence of a block: its own instances (a reference may name an ``earlier``
    one), its own statements and, when its text is at hand, its spans, verbatim values and content."""
    own = [i for i in sentence["instances"] if isinstance(i, dict)]
    text = sentence.get("text")
    out = V.lints(own, catalog, rec["unmapped"], text, context=earlier)
    out += V.statement_lints(rec["statements"], rec["records"])
    if text is not None:
        out += V.span_lints(own, text) + V.verbatim_lints(own, catalog, text)
        out += V.content_lints(own, catalog, rec["unmapped"], text)
        out += V.part_lints(rec["records"], own, catalog, rec["unmapped"], text)
    return out


def block_records(sentences: list[dict], catalog: dict | None = None, reference_time=None, lint: bool = True) -> list[dict]:
    """Per sentence of a block (``[{"k", "text", "instances" (qualified), "unmapped", "issues"}]`` in order) its
    record: ``{"k", "available_from", "text", "status", "statements", "declarations", "records", "types",
    "functions", "supersedes", "revisions", "unmapped", "issues", "findings"}`` — the statements prefix 1..k states that no earlier
    record holds (the module doc: RECORDS), with the emitter's records of those statements, the declarations and the
    types of the symbols the sentence adds and its skolem functions: what ``tmpl.lower_pettachainer.lower`` takes, so a
    sentence's record lowers on its own for another consumer (``lower({"records": rec["records"], "types": rec["types"],
    "functions": rec["functions"], "heads": rec.get("heads")}, target)``); ``supersedes``, the earlier statements that no longer stand as written
    (REVISIONS), and ``revisions``, the links by which the sentence itself revises an earlier claim (A REVISION THE TEXT
    ITSELF MAKES); for a sentence parsed in the improvise mode ``left_out``, what the emitter could not write and the
    record does not state (THE PARSER'S MODE; a list, empty when nothing went); the sentence's ``unmapped`` spans and
    ``issues`` as reported, and with ``lint`` the validator's lints of the sentence among the findings (WHAT WAS NOT
    READ).
    A sentence that breaks prefix causality or that the emitter refuses is ``malformed`` and left out of the later
    prefixes. A sentence may bring ``templates``, the templates its reply declared itself (the improvise mode): they
    are read as ``tmpl.imagine`` reads them, named ``s<k>.<id>`` in the block, and stay in the catalog the later
    prefixes are read with; one that cannot be read is a ``template`` finding, and its instances are left out. The
    record then holds ``imagined`` and, for a head the reply coined, ``heads`` with its type declaration. The record
    of a sentence parsed in the improvise mode also holds ``marks`` and ``notes_without_statement`` (THE PARSER'S
    MODE), to hand to a lowering with the records (``"marks": rec.get("marks")``)."""
    from . import query as Q                             # noqa: PLC0415 (query imports nothing of this module)
    catalog = catalog or CAT.load()
    out = []
    accepted: list = []                                  # the instances of the sentences emitted so far
    earlier_ids: set = set()
    issued: dict = {}                                    # label -> {"content", "name": the emitter's, "k"}: every statement a record holds
    stands: dict = {}                                    # content -> its label, for what the text so far still states
    taken_by: dict = {}                                  # a superseded label -> the link that took its statement back
    prev_declarations: list[str] = []
    prev_types: dict = {}
    prev_functions: list = []
    noted: list = []                                     # the parser's notes of the accepted sentences, ids as the block names them
    declared: list = []                                  # … and the templates their replies declared (tmpl.marks)
    unstated_before: set = set()                         # instances already reported as in no statement
    dropped_before: set = set()                          # (instance, holder): truth values already reported as in no statement
    cat = catalog                                        # what a prefix is read with: + the templates the accepted sentences declared
    for s in sentences:
        k = s["k"]
        rec = {"k": k, "available_from": k, "text": s.get("text"), "status": "ok", "statements": [],
               "declarations": [], "records": [], "types": {}, "functions": [], "supersedes": [], "revisions": [],
               "unmapped": [u for u in (s.get("unmapped") or []) if isinstance(u, dict)],
               "issues": list(s.get("issues") or []), "findings": []}
        for key in ("mode", "improvised"):               # how the sentence was parsed, when the caller says (``walk``)
            if key in s:
                rec[key] = s[key]
        partial = s.get("mode") == "improvise"           # goes on without a piece it cannot write (tmpl.partial)
        mine: list = []                                  # this sentence's notes, under the block's ids
        if partial:
            rec["left_out"] = []
            mine = [{**n, "id": _block_id(n["id"], k)} for n in MK.notes_of(None, s.get("improvised"))]
            rec["marks"], rec["notes_without_statement"] = {}, list(mine)   # (while it states nothing)
        own, imagined = {}, []                           # the templates this sentence's reply declared itself
        if s.get("templates"):
            read, problems, imagined = IM.catalog_for({"templates": s["templates"]}, catalog)
            rec["findings"] += [{"kind": "template", "detail": p} for p in problems]   # not read: its instances are left out
            readable = [d for d in s["templates"] if isinstance(d, dict) and d.get("id") in {t["id"] for t in imagined}]
            names = own_templates(readable, k)
            own = {names[tid]: {**read[tid], "id": names[tid]} for tid in names}
            s = {**s, "instances": qualify_templates(s["instances"], k, readable)}
            rec["imagined"] = [{**t, "id": names[t["id"]]} for t in IM.public(imagined)]
        catalog_k = {**cat, **own} if own else cat       # (`here`, further down, is the labels of this record)
        problems = prefix_problems(s["instances"], k, earlier_ids, catalog_k)
        dangling = bool(problems) and all(" refers to @" in p for p in problems)      # prefix_problems' wording for a reference
        if problems and not (partial and dangling and Q.question_of(s["instances"], catalog_k) is None):   # … which is such a piece
            rec["status"] = "malformed"
            rec["findings"] += [{"kind": "prefix", "detail": p} for p in problems]
            out.append(rec)
            continue
        if Q.question_of(s["instances"], catalog_k) is not None:   # it asks: a query, and nothing joins the prefix
            if imagined:                                 # whatever a question holds, its answer must match: said, not refused
                rec["findings"].append({"kind": "template", "detail": "a TEXT that asks declares templates of its own ("
                                        + ", ".join(t["id"] for t in imagined) + "): whatever its question holds, the answer must match"})
            try:
                asked = Q.ask(s["instances"], catalog_k, accepted, reference_time, well_formed_only=not partial)
            except E.EmitError as exc:
                rec["status"] = "malformed"
                details = exc.args[0] if exc.args and isinstance(exc.args[0], list) else [str(exc)]
                rec["findings"] += [{"kind": "instance", "detail": d} for d in details]
                out.append(rec)
                continue
            rec["kind"] = "question"
            rec["question"] = {**asked, **NOTATION.question(asked)}
            rec["findings"] += list(asked["findings"])
            if lint:
                rec["findings"] += _lints(s, rec, catalog_k, accepted)
            out.append(rec)
            continue
        prefix = accepted + list(s["instances"])
        left: list = []
        try:
            item = {"id": "block", "instances": prefix, "unmapped": rec["unmapped"]}
            if reference_time is not None:
                item["reference_time"] = reference_time
            if partial:                                  # only this sentence's own instances may be left out
                em, left, prefix = P.emit(item, catalog_k, {i.get("id") for i in s["instances"] if isinstance(i, dict)},
                                          P.unread_templates(s.get("templates"), imagined))
            else:
                em = E.emit(item, catalog_k)
        except E.EmitError as exc:
            rec["status"] = "malformed"
            details = exc.args[0] if exc.args and isinstance(exc.args[0], list) else [str(exc)]
            rec["findings"] += [{"kind": "instance", "detail": d} for d in details]
            out.append(rec)
            continue
        kept = prefix[len(accepted):]                    # the sentence's instances the statements are made of
        if left:
            rec["left_out"] = left
            rec["findings"] += [{"kind": "left-out", "detail": P.describe(x)} for x in left]
        stated = {_content(r) for r in em["records"]}
        gone = [(label, content) for content, label in stands.items() if content not in stated]
        here: dict = {}                                  # the emitter's name -> the label of its new statement in this record
        back: list = []                                  # the labels of earlier statements that are stated again here
        for r in em["records"]:
            content = _content(r)
            if content in stands:                        # an earlier record holds it, under whatever label
                continue
            label = r["name"]
            if label in issued and issued[label]["content"] != content:
                label = f"{label}{REISSUED}{k}"          # the label names another statement of this block
            elif label in issued:                        # the statement an earlier record held and a later one superseded
                back.append(label)
            here[r["name"]] = label
            issued[label] = {"content": content, "name": r["name"], "k": k, "inst": r["inst"]}
            rec["records"].append({**r, "name": label})
        for label, content in gone:
            del stands[content]
            rec["supersedes"].append({"label": label, "k": issued[label]["k"], "by": here.get(issued[label]["name"])})
        for r in rec["records"]:
            stands[issued[r["name"]]["content"]] = r["name"]
        rec["statements"] = [NOTATION.statement(r) for r in rec["records"]]
        if partial:                                      # that mode writes a statement as it comes: said of every one
            rec["findings"] += V.wellformed_findings(rec["records"])   # that is not well formed (the validator's finding)
        # the links by which this sentence revises an earlier claim (the module doc), and what each took with it
        own_ids = {i.get("id") for i in kept if isinstance(i, dict)}
        enclosed = {v["inst"]: set(v["holds"]) for v in em.get("revisions") or []}
        for v in V.revision_entries(em.get("revisions"), prefix, catalog_k, rec["records"], own_ids):
            took = [g for g in rec["supersedes"] if "revision" not in g and issued[g["label"]]["inst"] in enclosed[v["id"]]]
            for g in took:
                g["revision"] = v["id"]
                taken_by[g["label"]] = v["id"]
            entry = {**v, "withdrawn": [g["label"] for g in took]}
            restored = [label for label in back if taken_by.get(label) in (v.get("undoes") or [])]
            if restored:                                 # what a link it undid had taken back, stated again in this record
                entry["restored"] = restored
                for label in restored:
                    del taken_by[label]
            rec["revisions"].append(entry)
        for g in rec["supersedes"]:                      # … or by an EARLIER sentence's link, whose own taking back a link
            if "revision" not in g:                      # of this sentence has put in place again (it undid what had undone it)
                again = next((i for i, held in enclosed.items() if issued[g["label"]]["inst"] in held), None)
                if again is not None:
                    g["revision"] = again
                    taken_by[g["label"]] = again
        if partial:                                      # the mode's marks, on this record's statements (tmpl.marks)
            marks, loose = MK.of_statements(em["records"], em.get("holds"), prefix, noted + mine,
                                            declared + (rec.get("imagined") or []))
            own_ids = {i.get("id") for i in kept if isinstance(i, dict)}
            for r in em["records"]:                      # … and on an earlier statement this sentence is written into
                mark = marks.get(r["name"])
                if mark and (r["name"] in here or any(n["id"] in own_ids for n in mark.get("improvised") or [])):
                    rec["marks"][stands[_content(r)]] = mark
            rec["left_out"], rec["notes_without_statement"] = MK.on_left_out(rec["left_out"], [n for n in loose if n in mine])
            noted += mine
            declared += rec.get("imagined") or []
        if gone:
            rec["findings"].append({"kind": "revision-needed",
                                    "detail": f"{len(gone)} statement(s) of earlier sentences no longer stand as "
                                              f"written once sentence {k} is read ({', '.join(l for l, _ in gone[:6])}"
                                              f"{', …' if len(gone) > 6 else ''}): listed under `supersedes`; their "
                                              f"records keep what they said"})
        had = set(prev_declarations)
        rec["declarations"] = [d for d in em["declarations"] if d not in had]
        rec["types"] = {sym: kinds for sym, kinds in em["types"].items() if prev_types.get(sym) != kinds}
        rec["functions"] = [f for f in em["functions"] if f not in prev_functions]
        if imagined:
            coined = IM.head_entries(imagined, IM.known_heads())
            if coined:                                   # a head the reply coined is typed from its own template (C9)
                rec["heads"] = coined
                rec["declarations"] = rec["declarations"] + IM.head_declarations(imagined, IM.known_heads())
            rec["findings"] += IM.notes(imagined)        # advisory: a slot that no shape renders
        rec["findings"] += V.revision_lints(em.get("revisions"), kept)   # a link that took nothing back, and why
        if lint:
            reported = rec["unmapped"] + [{"span": span, "left_out": True} for x in left for span in x["spans"]]
            rec["findings"] += _lints({**s, "instances": kept}, {**rec, "unmapped": reported}, catalog_k, accepted)
            rec["findings"] += V.unstated_lints([i for i in em.get("unstated") or [] if i not in unstated_before], prefix)
            rec["findings"] += V.link_lints(em.get("records"), kept)   # read on the whole prefix: the link names an earlier thing
            unstated_before |= set(em.get("unstated") or [])
            dropped = [d for d in em.get("dropped_truth") or [] if (d["inst"], d["holder"]) not in dropped_before]
            rec["findings"] += V.truth_lints(dropped, prefix)
            dropped_before |= {(d["inst"], d["holder"]) for d in dropped}
        out.append(rec)
        accepted = prefix
        cat = catalog_k
        earlier_ids |= {i.get("id") for i in kept if isinstance(i, dict)}
        prev_declarations = em["declarations"]
        prev_types, prev_functions = em["types"], em["functions"]
    return out


def standing(records: list[dict], upto: int | None = None) -> list[dict]:
    """What a consumer holds once it has applied the block's records up to sentence ``upto`` (all of them when ``None``)
    — each record's statements added, each statement it supersedes withdrawn: the emitter's records of exactly what the
    text so far states, in the order they became available (a lowering writes them: ``tmpl.lower_pettachainer``)."""
    held: dict = {}
    for rec in records:
        if upto is not None and rec["k"] > upto:
            break
        for gone in rec.get("supersedes") or []:
            held.pop(gone["label"], None)
        for r in rec["records"]:
            held[r["name"]] = r
    return list(held.values())


def context_section(prior: list[dict]) -> str:
    """The CONTEXT of the next sentence: each earlier sentence (``{"k", "text", "instances"}``, qualified) with its
    instance records, the earliest first; empty for the first sentence of a block."""
    if not prior:
        return ""
    lines = [CONTEXT_HEADER]
    for s in prior:
        lines.append(f"[s{s['k']}] {s['text']}")
        lines += [json.dumps({k: v for k, v in inst.items() if k != "span"} if isinstance(inst, dict) else inst,
                             ensure_ascii=False) for inst in s["instances"]]
    return "\n".join(lines)


def context_of(example_context: list) -> list[dict]:
    """A catalog case's ``context`` (``[{"text", "instances"}]``, local ids as the parser wrote them) as the qualified
    earlier sentences of a block."""
    return [{"k": i, "text": c["text"], "instances": qualify(c.get("instances") or [], i)}
            for i, c in enumerate(example_context or [], start=1)]


def sentence_record(context: list, text: str, instances: list, catalog: dict | None = None, unmapped=None,
                    reference_time=None) -> dict:
    """The record of a sentence read after a context (``context_of``): its share of the prefix's emission. The
    context's own records must come out clean; a problem there is the case's, reported as a malformed record. No
    lints: a context is written by hand without spans, and the suite lints a reply through the validator itself."""
    k = len(context) + 1
    recs = block_records(list(context) + [{"k": k, "text": text, "instances": qualify(instances, k),
                                           "unmapped": unmapped or []}], catalog, reference_time, lint=False)
    bad = [r for r in recs[:-1] if r["status"] != "ok"]
    if bad:
        return {**recs[-1], "status": "malformed",
                "findings": [{"kind": "context", "detail": f"the context's sentence s{r['k']} is {r['status']}: "
                              + "; ".join(f["detail"] for f in r["findings"])[:300]} for r in bad]}
    return recs[-1]


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# blocks from a selection and from a parsed file
# --------------------------------------------------------------------------


def blocks_of(rows: list[dict]) -> list[list[dict]]:
    """The selection rows grouped into blocks — one per (dataset, doc), in ``sent`` order — in first-seen order."""
    order, groups = [], {}
    for r in rows:
        key = (r.get("dataset"), r.get("doc") if r.get("doc") is not None else r["id"])
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(r)
    return [sorted(groups[key], key=lambda r: (r.get("sent") or 0)) for key in order]


def _good(rec: dict | None) -> bool:
    return bool(rec) and not rec.get("error") and isinstance(rec.get("response"), dict)


def mode_of(rec: dict) -> str:
    """The mode a stored reply was made in; a reply stored before the parser had modes is a default parse."""
    return rec.get("mode") or "default"


def walk(block: list[dict], replies: dict, mode: str | None = None) -> tuple[list[dict], dict | None]:
    """The block's sentences that have a stored successful reply made under the right context — and, when ``mode``
    is given, in that mode —, in order, up to the first that has none: ``([{"k", "text", "instances", "unmapped",
    "issues", "row", "mode"}], the next row to parse or None)``; a sentence parsed in the improvise mode also holds
    ``improvised``, the parser's notes, and ``templates``, the templates its reply declared itself (as written; its
    instances name them by the block's id, ``s<k>.<id>``)."""
    prior: list[dict] = []
    for k, row in enumerate(block, start=1):
        context = context_section(prior)
        rec = replies.get(row["id"])
        if not (_good(rec) and (rec.get("item") or {}).get("context_sha256") == (_sha(context) if context else None)
                and mode in (None, mode_of(rec))):
            return prior, row
        resp = rec["response"]
        declared = (resp.get("templates") or []) if mode_of(rec) != "default" else []   # the default mode reads none
        prior.append({"k": k, "text": row["text"],
                      "instances": qualify_templates(qualify(resp.get("instances") or [], k), k, declared),
                      "unmapped": resp.get("unmapped") or [], "issues": resp.get("issues") or [], "row": row,
                      "mode": mode_of(rec), **({"improvised": rec.get("improvised") or []} if mode_of(rec) != "default" else {}),
                      **({"templates": declared} if declared else {})})
    return prior, None


def read_replies(path: str) -> dict:
    """The last successful reply per sentence id in a parsed file (a later reply of the same sentence wins)."""
    out: dict = {}
    if not os.path.exists(path):
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                r = json.loads(line)
                if _good(r.get("reply")):
                    out[r["id"]] = r["reply"]
    return out


# --------------------------------------------------------------------------
# the runner
# --------------------------------------------------------------------------


def parse(args) -> int:
    """Walk every block of the selection in order: sentence k is parsed only after sentence k−1 has a stored reply,
    with the earlier sentences as its context; a stored reply is reused only when it was made under the same
    context. Blocks run in parallel (``--workers``), the sentences of one block never do. Exit 3 when the account
    cannot pay (the rest is left for a resume)."""
    sp = S.load_parse_script(args.parse_script)
    mode = getattr(args, "mode", None) or "default"
    if mode not in getattr(sp, "MODES", ("default",)):
        print(f"error: the parse script has no {mode} mode", file=sys.stderr)
        return 2
    with open(args.sample, encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    blocks = blocks_of(rows)
    stale = None if args.dry_run else S.stale_prompt(args.prompt)
    if stale:
        print(f"error: {stale}", file=sys.stderr)
        return 2
    with open(args.prompt, encoding="utf-8") as fh:
        body_sha = S.prompt_body_sha(fh.read())
    manifest_id = MF.current_id()
    replies = read_replies(args.out)
    pending = sum(len(b) - len(walk(b, replies, mode)[0]) for b in blocks)
    print(f"planned up to {pending} calls ({len(rows)} sentences in {len(blocks)} blocks) · manifest {manifest_id}"
          + (f" · mode {mode}" if mode != "default" else ""))
    if args.dry_run or not pending:
        return 0
    fatal = getattr(sp, "FatalProviderError", ())
    if not getattr(args, "no_prime", False) and hasattr(sp, "prime"):   # the catalog alone first, as the other runners do
        try:
            pu = sp.prime(args)
            if pu is not None:
                print(f"primed (start): catalog alone, in={pu.get('input')} cached={pu.get('cached')}", flush=True)
        except Exception as exc:
            print(f"prime failed ({exc})", flush=True)
    st = {"stop": None, "done": 0, "failed": 0}
    lock = threading.Lock()
    with open(args.out, "a", encoding="utf-8") as out:
        def run_block(block):
            while not st["stop"]:
                prior, row = walk(block, replies, mode)
                if row is None:
                    return
                k = len(prior) + 1
                context = context_section([{"k": p["k"], "text": p["text"], "instances": p["instances"]} for p in prior])
                try:
                    rec = sp.parse_sentence(row["text"], args, row["id"], context=context or None)
                except fatal as exc:                    # the account cannot pay: stop the run
                    st["stop"] = str(exc).splitlines()[0][:200]
                    rec = {"item": {"id": row["id"], "text": row["text"]}, "response": None,
                           "error": f"request failed: {exc}"}
                except sp.ProviderError as exc:
                    rec = {"item": {"id": row["id"], "text": row["text"]}, "response": None,
                           "error": f"request failed: {exc}"}
                if _good(rec) and mode_of(rec) != mode:  # never stored as a reply of the mode asked for (nor asked again and again)
                    rec = {"item": rec.get("item"), "response": None,
                           "error": f"the parse script answered in the {mode_of(rec)} mode, not in the {mode} mode"}
                rec["prompt_body_sha256"] = body_sha
                rec["manifest_id"] = manifest_id
                rec["block"] = {"doc": row.get("doc"), "k": k, "available_from": k}
                with lock:
                    out.write(json.dumps({**row, "reply": rec}, ensure_ascii=False) + "\n")
                    out.flush()
                    st["done"] += 1
                    ok = _good(rec)
                    st["failed"] += not ok
                    if ok:
                        replies[row["id"]] = rec
                    print(f"[{st['done']}] {row.get('doc')} s{k} {'ok   ' if ok else 'error'} · {row['text'][:80]}", flush=True)
                if not _good(rec):
                    return                              # the later sentences need this one's record: next run
        workers = max(1, getattr(args, "workers", 1) or 1)
        if workers == 1:
            for b in blocks:
                run_block(b)
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(run_block, blocks))
    print(f"done: {st['done'] - st['failed']} replies stored, {st['failed']} failed")
    if st["stop"]:
        print(f"STOPPED: {st['stop']} — the rest is left for a resume")
        return 3
    return 0


def records(args, catalog: dict) -> int:
    with open(args.sample, encoding="utf-8") as fh:
        rows = [json.loads(l) for l in fh if l.strip()]
    replies = read_replies(args.parsed)
    for block in blocks_of(rows):
        if args.doc and str(block[0].get("doc")) != args.doc:
            continue
        prior, _ = walk(block, replies)
        for rec in block_records(prior, catalog):
            in_mode = f" [{rec['mode']}]" if rec.get("mode", "default") != "default" else ""
            print(f"== {block[0].get('doc')} s{rec['k']} (available from s{rec['available_from']}) {rec['status']}{in_mode} · {rec['text']}")
            for line in rec["statements"]:
                print("   ", line)
            for n in rec.get("improvised") or []:
                print(f"    IMPROVISED {n.get('id')} ({n.get('t')}): {n.get('note')}")
            for t in rec.get("imagined") or []:
                print(f"    TEMPLATE {t['id']} ({t['kind']}): {'; '.join(t['renders'])}")
            for x in rec.get("left_out") or []:
                print("    LEFT OUT", P.describe(x)[len("left out "):])
            for line in (rec.get("question") or {}).get("queries") or []:
                print("    ASKS", line)
            for gone in rec["supersedes"]:
                print(f"    SUPERSEDES {gone['label']} (s{gone['k']})" + (f" by {gone['by']}" if gone["by"] else "")
                      + (f" — taken back by {gone['revision']}" if gone.get("revision") else ""))
            for v in rec.get("revisions") or []:
                print(f"    REVISION {v['id']}: {v['kind']} ({v['certainty']}) {', '.join('@' + x for x in v['target'])}"
                      + (" — taken back" if v["applied"] else
                         f" — NOTHING {'LEFT TO TAKE' if v.get('already') else 'TAKEN'} BACK: {v.get('reason')}")
                      + (f" — STATED AGAIN: {', '.join(v['restored'])}" if v.get("restored") else ""))
            for u in rec["unmapped"]:
                print("    UNMAPPED", u.get("code"), json.dumps(u.get("span"), ensure_ascii=False))
            for f in rec["findings"]:
                print("    FINDING", f["kind"], f["detail"][:200])
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m tmpl.blocks", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("parse", help="parse the selection's blocks sentence by sentence")
    p.add_argument("--sample", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=1, help="blocks in parallel (the sentences of a block never are)")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-prime", action="store_true")
    p.add_argument("--parse-script", default=S.PARSE_SCRIPT, help="semantic-parse.py, or a stand-in (tests)")
    script = S.load_parse_script(S.PARSE_SCRIPT)
    script.add_provider_args(p)
    script.add_mode_arg(p)
    r = sub.add_parser("records", help="print the per-sentence records of the parsed blocks")
    r.add_argument("--sample", required=True)
    r.add_argument("--parsed", required=True)
    r.add_argument("--doc", default=None)
    args = ap.parse_args(argv)
    if args.cmd == "parse":
        return parse(args)
    return records(args, CAT.load())


if __name__ == "__main__":
    sys.exit(main())
