"""Post-parse validation: a parser reply -> emitted statements, declarations and findings.

One implementation for two callers: ``semantic-parse.py`` validates every reply it receives,
the suite scorer validates every stored record.  Report only: nothing here changes the reply.

Checks, in order:

* contract — the reply is a JSON object whose ``instances`` is a list of objects and whose
  ``unmapped`` / ``issues``, when present, are lists; a null slot value (the contract says omit,
  never null) is counted and stripped before emission;
* templates of the reply's own, with ``imagine`` (the improvise mode; ``tmpl.imagine``): each declaration under
  ``templates`` is checked and joins the catalog for this reply; a declaration that cannot be read is not read and
  is reported (finding ``template``), and so is a declaration in a reply that asks. Everything below then reads an
  instance of such a template as it reads any other. Without ``imagine`` the key is not read;
* THE IMPROVISE MODE NEVER WITHHOLDS WHAT IT COULD WRITE: with ``imagine`` the emission goes through
  ``tmpl.partial`` — an instance or an entry the emitter cannot write is LEFT OUT, that piece alone where the claim
  still follows without it, else the whole claim, and the rest is stated: ``left_out`` holds what went, with one
  ``left-out`` finding each. Only a question, and a problem of no single piece, still stop such a record;
* instances — the emitter's own checks: unknown template, missing or duplicate id, missing
  required slot, bad enum value, unknown slot, dangling reference, a filler pointing at an
  instance that mints no symbol, a scope cycle.  Any of these stops the record here
  (status ``malformed``) — and so does, without ``imagine``, a statement that would not be well formed
  (``tmpl.wellformed``: an empty bundle, a slot a shape needs left out): the finding names the statement and the
  instance that would have stated it. With ``imagine`` such a statement is written as it comes, with a
  ``not-well-formed`` finding beside it — whether or not C9 runs, and where C9 does not look (it reports most of
  them as ``type`` too; not one inside a narrowed class's description, which it leaves unchecked);
* graph lints on well-formed instances: a witness no other instance mentions, or a name no
  instance mentions while nothing is reported unmapped (``dangling-referent``: a witness is
  introduced only by a covered clause, a name may stand alone beside an unmapped span; when the
  text is known and the instances' spans cover every word of it — a bare noun phrase as the text,
  "Yusra, a locksmith" — nothing was dropped and the lone referent is exempt), a
  predication with filler slots none of which is filled (``bare-predication``) unless it is the
  content, directly or through another scope, of a scope whose refs slot declares
  ``bare_content`` (an imperative's addressee is implicit), a refs slot marked ``participant: true`` is
  filled (a quality of an action: the clause is the participant), or an oblique with an object
  attaches to it (a prepositional passive with no by-phrase: the leak was dealt with), an optional
  scope with an empty ``refs`` list (``empty-scope``), a reference in a lemma slot that names no asked word of a
  question (``lemma-reference``: a lemma slot holds a word; the emitter renders the referent's symbol there, as it
  always has), a rule stated OUTSIDE the scope of what it restates (``rule-outside-scope``: a refs slot that makes
  a rule without consuming its content — ``bind`` with ``consumes: false``, a distribution's ``over`` — names an
  instance that a consuming scope also names, so the per-member rule stands at the top level about content the
  text states only under that scope: a command over a group whose rule says each member IS handled; a question's
  ``options`` make no rule and are not checked), a later mention with ``certain`` links to several different antecedents
  (``mention-several-antecedents``: "them" for a cable and a stand — a link is an identity, and the link rules
  would give each antecedent the other's facts; links marked ``part`` are no identities and are not counted), a
  unit understood for a figure that no measure of the text states (``unit-not-in-text``: the link beside a measure
  whose unit the text leaves out may only point at a unit the text gives), a comparison whose understood standard is
  its own subject (``standard-is-subject``: the link beside a comparison with no stated standard is an identity, and
  nothing exceeds itself on a scale), a thing a rule binds (``standard-bound-by-rule``: the link stands at the top
  level, where a rule's variable is nothing) or a word (``standard-is-a-word``: the link names a thing or an event of
  the text by its id; a kind is not linked), a particle whose ``over`` names something else than one negation
  (``particle-over-no-denial``: ``over`` is for still not / not yet, a statement about the denial; a particle on a
  clause names it in ``event``) or that stands elsewhere than that denial (``particle-apart-from-denial``: what
  somebody said, a possibility lists the two together), an evaluation whose ``over`` names no clause it could judge
  (``evaluation-over-no-clause``: a predication, or the negation, modal, norm, hedge or appearance verb over one —
  never a rule, whose variables no stored statement may hold, and nothing of a question, where it would be asked),
  names a clause under a scope instead of that scope (``evaluation-under-a-scope``: the adverb judges the clause as
  stated, and is never denied or supposed with it) or stands elsewhere than its clause
  (``evaluation-apart-from-clause``: outside what somebody said it would state a judgment of a fact the text does not
  state), an instance the emitter rendered in no
  statement (``instance-not-stated``: the scope, the rule or the head that holds it does not render it — the place
  of a clause whose rule shape leaves the clause's attachments out; the parser wrote it and the program dropped it),
  a truth value the emitter wrote into no statement (the emitter's ``dropped_truth``: an instance with a strength of
  its own — a rule over "no …", a frequency, a hedge, a weak norm — inside a holder whose statement has another truth
  value, so that only its term is written: ``denial-not-stated``, a failure, when that strength is a denial, below
  ``DENIAL_BELOW``, and the emitter could not write it into the term — a RULE's denial it writes as ``(Implication A
  (Not B))``, so what fails is a hedge ("Ottoline said that Lamine is unlikely to whistle" states that she said he
  whistles) or a class statement with "no"; ``strength-not-stated``, advisory, for any other strength — every,
  should, often — and for how strong a written denial is), a link by which the text revises an earlier claim
  (``catalog/revision.yaml``) that took nothing back: at less than ``certain`` by design (``revision-open``,
  advisory: both claims stand), because an earlier link had taken the claim back already and nothing is left to
  take (``revision-already-taken``, advisory: what the two sentences state stands side by side), or because
  something else holds the claim it names — the content of a report, a clause of a rule, an earlier correction
  (``revision-not-applied``: the link then states nothing either);
* statement lints on what was emitted: a variable in a statement that is no rule (``free-variable``: a
  referent tied to a rule's range from outside the rule; the statement is not a fact);
* span lints, when the caller supplies the TEXT: an instance without ``span`` (``span-missing``), a
  span that is not a string or a list of strings (``span-malformed``), a span that is not a verbatim
  substring of the text (``span-not-verbatim``); spans are provenance and never affect emission;
* verbatim lints, when the caller supplies the TEXT: a value of a slot the catalog marks ``verbatim`` (a tag after
  a name, kept as written) that is not a verbatim substring of the text (``value-not-verbatim``); report only;
* content lints, when the caller supplies the TEXT — SILENT DROPS, content the reply neither parsed nor reported: a
  content word of the text that no instance span and no unmapped span reaches and no instance holds as a slot value
  (``content-unaccounted``, advisory: ``ADVISORY_LINTS``), an unmapped span with the code G10 (a quotation's wording,
  its content parsed) whose content words no instance but a name and no other unmapped span reaches
  (``quotation-content-missing``); a content word is any word but the closed list ``FUNCTION_WORDS``, a number
  included; report only;
* part lints, when the caller supplies the TEXT: a statement for which the instructions turn the entailment test
  round — one over a class or under a condition (a class statement, a rule, a conditional:
  ``rule-part-unmapped``), a denial (a negation, a prohibition, an "unlikely": ``denial-part-unmapped``) — that is
  kept while a part of its own clause is reported unmapped; when that part narrows the statement, the statement
  says more than the sentence; both advisory; report only;
* C9 — every emitted statement types against the substrate with the emitter's declarations
  (needs the ``petta`` package, otherwise ``typecheck`` is ``skipped``).

``inspect`` does everything but C9 (no engine needed); ``typecheck_records`` runs C9 over many
records in one engine session; ``validate`` does both for one reply. A QUESTION (a reply with an instance of the
``question`` family) is checked the same way and flagged ``question``: its records are its literal content, which
``tmpl.query`` turns into a query — no fact of a knowledge base, so C9 does not type them.
"""
from __future__ import annotations

import collections
import contextlib
import io
import json
import os
import re
import tempfile

from . import catalog as CAT, emit as E, imagine as IM, marks as MK, partial as P, typecheck as T, wellformed as WF

HARD_TYPE_FINDINGS = ("type", "type-conflict", "parse-error")


def _is_list(x) -> bool:
    return isinstance(x, list)


def inspect(reply, catalog: dict | None = None, reference_time=None, text: str | None = None,
            imagine: bool = False, notes: list | None = None) -> dict:
    """Contract + emission + lints for one reply; never raises on a malformed reply. ``imagine`` (the improvise
    mode): the reply may declare templates of its own, read with the catalog (``tmpl.imagine``) — the result then
    holds ``imagined``, the declarations as read —, and what the emitter cannot write is left out while the rest is
    stated (``tmpl.partial``): ``left_out`` holds what went, ``instances`` the kept ones, and the lints count the
    left-out words as reported. In that mode the result also holds the MARKS (``tmpl.marks``): ``marks``, for each
    statement the parser's notes and the reply's own templates of the instances it is written from, and
    ``notes_without_statement``; a left-out piece holds the notes that went with it. ``notes``: the parser's notes
    when the caller has taken them out of the instances (a record's ``improvised``); a note still on an instance is
    read there. Without ``imagine`` the result is what it always was."""
    if catalog is None:
        catalog = CAT.load()
    res = {"status": "ok", "findings": [], "instances": [], "unmapped": [], "issues": [], "fired": {},
           "null_slots": 0, "statements": None, "declarations": None, "detail": None,
           "records": None, "types": None, "functions": None, "typecheck": "not run", "question": False}
    if not isinstance(reply, dict):
        res["status"] = "not-an-object"
        res["findings"].append({"kind": "contract", "detail": "the reply is not a JSON object"})
        return res
    insts = reply.get("instances")
    if not _is_list(insts):
        res["status"] = "malformed"
        res["findings"].append({"kind": "contract", "detail": "`instances` is missing or not a list"})
        return res
    imagined, noted = [], []
    if imagine:                                           # the reply's own templates join the catalog, for this reply
        res["left_out"] = []
        noted = MK.notes_of(insts, notes)                 # what the parser says it stretched (on the instances, or taken out)
        res["marks"], res["notes_without_statement"] = {}, list(noted)   # … while nothing is stated
        catalog, problems, imagined = IM.catalog_for(reply, catalog)
        res["imagined"] = IM.public(imagined)
        res["findings"].extend({"kind": "template", "detail": p} for p in problems)   # not read: its instances are left out below
        res["findings"].extend(IM.notes(imagined))        # advisory: a slot that no shape renders
    for key in ("unmapped", "issues"):
        v = reply.get(key)
        if v is None:
            continue
        if _is_list(v):
            res[key] = [x for x in v if isinstance(x, dict)]
            if len(res[key]) != len(v):
                res["findings"].append({"kind": "contract", "detail": f"`{key}` holds entries that are not objects"})
        else:
            res["findings"].append({"kind": "contract", "detail": f"`{key}` is not a list"})
    bad = [r for r in insts if not isinstance(r, dict)]
    if bad:
        res["findings"].append({"kind": "contract", "detail": f"{len(bad)} instance(s) are not objects"})
    cleaned = []
    for r in insts:
        if not isinstance(r, dict):
            continue
        c = {k: v for k, v in r.items() if v is not None}
        res["null_slots"] += len(r) - len(c)
        if imagine:                                       # the parser's note on an instance it stretched is no slot
            c.pop("improvised", None)
        cleaned.append(c)
    res["instances"] = cleaned
    res["fired"] = dict(collections.Counter(str(r.get("t")) for r in cleaned))
    res["question"] = any((catalog.get(r.get("t")) or {}).get("family") == "question" for r in cleaned)
    if imagined and res["question"]:                      # whatever a question holds, its answer must match: said, not refused
        res["findings"].append({"kind": "template", "detail": "a TEXT that asks declares templates of its own ("
                                + ", ".join(t["id"] for t in imagined) + "): whatever its question holds, the answer must match"})
    try:
        item = {"id": reply.get("id") or "parse", "instances": cleaned, "unmapped": res["unmapped"],
                "reference_time": reference_time}
        if imagine:                                       # the improvise mode goes on without what it cannot write
            out, res["left_out"], cleaned = P.emit(item, catalog, unread=P.unread_templates(reply.get("templates"), imagined))
            res["instances"] = cleaned                    # what the statements are made of
        else:
            out = E.emit(item, catalog)
    except E.EmitError as exc:
        problems = exc.args[0] if exc.args and isinstance(exc.args[0], list) else [str(exc)]
        res["findings"].extend({"kind": "instance", "detail": p} for p in problems)
        res["status"] = "malformed"
        return res
    res["statements"], res["declarations"], res["detail"] = out["statements"], out["declarations"], out["detail"]
    coined = IM.head_entries(imagined, IM.known_heads()) if imagined else {}
    if coined:                                            # a head the reply coined is typed from its own template (C9)
        res["heads"] = coined
        res["declarations"] = res["declarations"] + IM.head_declarations(imagined, IM.known_heads())
    res["records"], res["types"], res["functions"] = out["records"], out["types"], out["functions"]   # the same, as data
    left_out = res.get("left_out") or []
    if imagine:                                           # the mode's marks, where the statements are (tmpl.marks)
        res["marks"], loose = MK.of_statements(out["records"], out.get("holds"), cleaned, noted, res["imagined"])
        left_out, res["notes_without_statement"] = MK.on_left_out(left_out, loose)
        res["left_out"] = left_out
    res["findings"].extend({"kind": "left-out", "detail": P.describe(left)} for left in left_out)
    reported = res["unmapped"] + [{"span": span, "left_out": True} for left in left_out for span in left["spans"]]
    res["findings"].extend(lints(cleaned, catalog, reported, text))
    res["findings"].extend(unstated_lints(out.get("unstated"), cleaned))
    res["findings"].extend(link_lints(out.get("records"), cleaned))
    res["findings"].extend(truth_lints(out.get("dropped_truth"), cleaned))
    res["revisions"] = revision_entries(out.get("revisions"), cleaned, catalog, out["records"])   # the links, as data
    res["findings"].extend(revision_lints(out.get("revisions"), cleaned))
    res["findings"].extend(statement_lints(res["statements"], res["detail"]))
    if imagine:                                           # that mode writes it as it comes: said of every such statement
        res["findings"].extend(wellformed_findings(out["records"]))
    if text is not None:
        res["findings"].extend(span_lints(cleaned, text))
        res["findings"].extend(verbatim_lints(cleaned, catalog, text))
        res["findings"].extend(content_lints(cleaned, catalog, reported, text))
        res["findings"].extend(part_lints(res["records"], cleaned, catalog, res["unmapped"], text))
    return res


def revision_entries(revisions: list | None, insts: list, catalog: dict, records: list, own=None) -> list[dict]:
    """THE LINKS BY WHICH A TEXT REVISES AN EARLIER CLAIM, as data — from the emitter's ``revisions`` (``tmpl.emit``:
    Taking back) and the instances themselves. Per instance of ``own`` (default: every instance) with a slot that
    takes back: ``{"id", "kind", "certainty", "target", "by", "applied", "stated"}`` and, when nothing was taken
    back, ``"reason"`` — its kind and certainty as the parser gave them, the instances it names, the instances that
    state the claim anew (its ``by``), whether the claim was taken back, and the names of the statements among
    ``records`` (``{"name", "inst"}``: the statements of the item, or of one sentence's record) that stand in the
    claim's place: the instance's own (a denial) and those of the ``by`` instances with their attachments. A link
    that took back a link which had itself taken a claim back, and put nothing in its place, says ``"undoes"``: the
    links whose taking it undid — their claims stand again; the entry of a link so undone says so in its reason.
    A link whose claims an earlier link had all taken back already, with nothing put in their place, says
    ``"already"``: those earlier links — nothing was left for it to take (``tmpl.emit``: a claim taken back twice)."""
    by_id = {r["id"]: r for r in insts if isinstance(r, dict) and "id" in r}
    out = []
    for v in revisions or []:
        r = by_id.get(v["inst"])
        if r is None or (own is not None and v["inst"] not in own):
            continue
        by = [x[1:] for x in r["by"] if E.is_ref(x)] if isinstance(r.get("by"), list) else []
        anew, changed = set(by), True
        carried_by = E.carried(list(by_id.values()), catalog)
        while changed:                                      # a clause is stated with its attachments, and theirs
            changed = False
            for a in by_id.values():
                heads = [a[s][1:] for s, sp in ((catalog.get(a.get("t")) or {}).get("slots") or {}).items()
                         if sp["type"] == "filler" and sp.get("attaches") and E.is_ref(a.get(s))]
                if a["id"] not in anew and (any(h in anew for h in heads) or carried_by.get(a["id"]) in anew):
                    anew.add(a["id"])                # (… and what an attachment carries: a depictive's state)
                    changed = True
        entry = {"id": v["inst"], "kind": r.get("kind"), "certainty": r.get("certainty"), "target": list(v["names"]),
                 "by": by, "applied": bool(v["took"]),
                 "stated": [s["name"] for s in records if s["inst"] == v["inst"] or s["inst"] in anew]}
        if v.get("undone_by"):
            entry["reason"] = f"@{v['undone_by']} took it back: what it had taken back stands again"
        elif v["untaken"]:
            entry["reason"] = "; ".join(f"@{u['id']}: {u['reason']}" for u in v["untaken"])
            if all(u.get("already") for u in v["untaken"]):
                entry["already"] = list(dict.fromkeys(u["already"] for u in v["untaken"]))
        elif not v["took"]:
            entry["reason"] = f"certainty {r.get('certainty')}: a claim is taken back only when the parser is certain"
        if v.get("undoes"):
            entry["undoes"] = list(v["undoes"])
        out.append(entry)
    return out


def revision_lints(revisions: list | None, insts: list) -> list:
    """A link by which the text revises an earlier claim (the emitter's ``revisions``), for the instances of
    ``insts``, that took nothing back: ``revision-not-applied`` when something else holds the claim it names — the
    link then states nothing either —, ``revision-already-taken`` (advisory) when an earlier link had taken every
    claim it names back already and put nothing in its place, while this one states a claim there: nothing is left
    to take —, ``revision-open`` (advisory) when the parser was less than certain, so that both claims stand. A
    link that a later one took back (``undone_by``) has no finding: that link's entry says it."""
    by_id = {r["id"]: r for r in insts if isinstance(r, dict) and "id" in r}
    out = []
    for v in revisions or []:
        r = by_id.get(v["inst"])
        if r is None or v["took"] or v.get("undone_by"):
            continue
        names = ", ".join("@" + x for x in v["names"])
        if v["untaken"] and all(u.get("already") for u in v["untaken"]):
            out.append({"kind": "revision-already-taken", "instance": v["inst"],
                        "detail": f"{r['t']} {v['inst']} names {names} and has nothing left to take back: "
                                  + "; ".join(f"@{u['id']} — {u['reason']}" for u in v["untaken"])
                                  + " — what the sentence states stands beside it"})
        elif v["untaken"]:
            out.append({"kind": "revision-not-applied", "instance": v["inst"],
                        "detail": f"{r['t']} {v['inst']} names {names} and takes nothing back: "
                                  + "; ".join(f"@{u['id']} — {u['reason']}" for u in v["untaken"])})
        else:
            out.append({"kind": "revision-open", "instance": v["inst"],
                        "detail": f"{r['t']} {v['inst']} names {names} at certainty {r.get('certainty')}: nothing is taken "
                                  f"back unless the parser is certain — the earlier claim stands beside what the sentence states"})
    return out


def unstated_lints(unstated: list | None, insts: list) -> list:
    """``instance-not-stated``: an instance of ``insts`` that the emitter rendered in no statement (its result's
    ``unstated``). What holds it — a scope, a rule, the head it attaches to — has a shape that leaves it out, so
    what the parser read there is nowhere in the output and nothing else reports it. A fault of the catalog's
    shapes, not of the reply; reported with the reply so that it cannot pass unseen."""
    by_id = {r.get("id"): r for r in insts if isinstance(r, dict)}
    return [{"kind": "instance-not-stated", "instance": iid,
             "detail": f"{by_id[iid].get('t')} {iid} is in no statement: what holds it (a scope, a rule, its head) does not render it"}
            for iid in unstated or [] if iid in by_id]


#: An instance's own strength below this is a DENIAL (no, none, few, never, seldom, rarely, unlikely): its term,
#: written without that strength, says the opposite of the text. The emitter's line: it writes a rule's denial into
#: the term on the same side of it.
DENIAL_BELOW = E.DENIAL_BELOW


def link_lints(records: list | None, insts: list) -> list:
    """``standard-bound-by-rule``: the link beside a comparison with no stated standard names a thing that stands in no
    other statement — a rule binds it (inside the rule it is a variable), so the link, stated at the top level, would
    be about nothing. (A link that names the rule's range itself holds a variable: ``free-variable``; a word in the
    slot is no reference at all and has its own finding, ``standard-is-a-word``.)"""
    def leaves(term):
        if isinstance(term, list):
            for x in term:
                yield from leaves(x)
        else:
            yield term

    out, recs = [], records or []
    for r in insts:
        if not E.is_ref(r.get("standard_understood")):
            continue
        for rec in recs:
            t = rec.get("term")
            if rec.get("inst") != r["id"] or not (isinstance(t, list) and len(t) == 3 and t[0] == "Coref" and isinstance(t[2], str)) \
                    or t[2].startswith("$"):
                continue
            if not any(t[2] in leaves(o.get("term")) for o in recs if o is not rec):
                out.append({"kind": "standard-bound-by-rule", "instance": r["id"],
                            "detail": f"{r.get('t')} {r['id']}: standard_understood names {r['standard_understood']}, which a rule binds — "
                                      f"outside the rule it is no thing a link can name; leave it out (the standard stays unknown)"})
    return out


def truth_lints(dropped: list | None, insts: list) -> list:
    """What the emitter reports under ``dropped_truth``: an instance of ``insts`` with a truth value of its own (a
    quantifier's, a frequency word's, a hedge's, a weak norm's) inside a holder whose statement does not carry it —
    only the instance's term is written there, at the holder's truth value.
    ``denial-not-stated`` when the strength is a denial (below ``DENIAL_BELOW``) that the emitter did not write into
    the term: the statement says the clause WITHOUT its denial — "Ottoline said that Lamine is unlikely to whistle"
    states that she said he whistles. A failure. (A RULE's denial is written into the term, ``(Implication A (Not
    B))``; the entry then says ``denied``, and what no statement carries is how strong the denial is: nothing when the
    complement, 1 − s, is the template's fall-back — few: the bare rule over Not —, else an advisory finding.)
    ``strength-not-stated`` (advisory) for any other strength — every, should, often, expected: the statement says a
    little more or a little less than the text, never its opposite.
    A gap in how truth values are written, not a fault of the reply; reported with the reply so that it cannot pass
    unseen, and nothing is repaired."""
    by_id = {r.get("id"): r for r in insts if isinstance(r, dict)}
    out = []
    for d in dropped or []:
        r, h = by_id.get(d["inst"]), by_id.get(d["holder"])
        if r is None or h is None:
            continue
        where = f"{h.get('t')} {d['holder']} writes only its term (slot {d['slot']})"
        if d.get("denied"):                              # the denial is in the term; left unsaid: how strong it is
            if abs((1.0 - d["strength"]) - d["fallback"]) > 1e-9:
                out.append({"kind": "strength-not-stated", "instance": d["inst"], "holder": d["holder"], "strength": d["strength"],
                            "detail": f"{r.get('t')} {d['inst']} holds at strength {d['strength']:g} and {h.get('t')} {d['holder']} "
                                      f"writes its term with the denial inside (slot {d['slot']}): no statement carries how strong"})
        elif d["strength"] < DENIAL_BELOW:
            out.append({"kind": "denial-not-stated", "instance": d["inst"], "holder": d["holder"], "strength": d["strength"],
                        "detail": f"{r.get('t')} {d['inst']} holds at strength {d['strength']:g}, a denial, and {where}: "
                                  f"the statement says it without the denial"})
        else:
            out.append({"kind": "strength-not-stated", "instance": d["inst"], "holder": d["holder"], "strength": d["strength"],
                        "detail": f"{r.get('t')} {d['inst']} holds at strength {d['strength']:g} and {where}: "
                                  f"no statement carries that strength"})
    return out


def free_variables(term, bound: bool = False) -> set:
    """The variables of a term that no rule binds: a variable is bound when it sits inside an Implication (or
    an Equivalence), whose two sides share their variables — or is the asked word of a sealed question,
    ``(Question $w P)``, which binds its first place inside P and nothing else."""
    if isinstance(term, str):
        return {term} if term.startswith("$") and not bound else set()
    if not isinstance(term, list) or not term:
        return set()
    if term[0] == "Question" and len(term) == 3 and isinstance(term[1], str) and term[1].startswith("$"):
        return free_variables(term[2], bound) - {term[1]}
    inside = bound or term[0] in ("Implication", "Equivalence")
    out: set = set()
    for x in term:
        out |= free_variables(x, inside)
    return out


def wellformed_findings(records: list | None) -> list:
    """``not-well-formed``: a statement that was written as it comes and is not well formed (``tmpl.wellformed``: an
    empty bundle, a slot a shape needs left out, an instance reference left where a word should be) — the improvise
    mode's; the default mode refuses the reply instead. Said of every such statement, with no engine: C9 reports
    most of them too (``type``), not one inside a narrowed class's description, and none where it does not run."""
    out = []
    for r in records or []:
        wrong = WF.record_problems(r)
        if wrong:
            out.append({"kind": "not-well-formed", "instance": r.get("inst"), "statement": r.get("name"),
                        "detail": f"{r.get('owner')} {r.get('inst')}: the statement {WF.shown(r.get('term'))} is not well formed — "
                                  f"{'; '.join(wrong)}"})
    return out


def statement_lints(statements: list | None, detail: list | None = None) -> list:
    """Lints on the EMITTED statements. ``free-variable``: a statement that is not a rule holds a variable — a
    referent tied to a rule's range from outside the rule ("no woman combing HER hair": the hair's part-of link
    names the range's variable). Such a statement is no fact: an engine reads it as a pattern that matches
    anything, or refuses it."""
    out = []
    for n, st in enumerate(statements or []):
        try:
            name, term = T.split_statement(st)
        except ValueError:
            continue
        free = sorted(free_variables(term))
        if free:
            inst = (detail[n] or {}).get("inst") if detail and n < len(detail) else None
            out.append({"kind": "free-variable", "instance": inst, "statement": name,
                        "detail": f"{', '.join(free)} outside every rule: {T.render(term)[:200]}"})
    return out


def _covers_text(insts: list, text: str) -> bool:
    """Every word of the text lies inside some instance's span: nothing was dropped."""
    words = re.findall(r"[A-Za-z0-9]+", CAT.norm_span(text))
    have: set[str] = set()
    for r in insts:
        sp = r.get("span")
        for p in (sp if isinstance(sp, list) else [sp]) if sp is not None else []:
            if isinstance(p, str):
                have.update(re.findall(r"[A-Za-z0-9]+", CAT.norm_span(p)))
    return bool(words) and all(w in have for w in words)


def _subject_left_out(r: dict, text: str | None) -> bool:
    """A verb clause that stands with no subject and no object (note style: "Waiting.", "Logging off."): its span
    is its verb's words alone and, when the text is at hand, opens a clause there. Such a clause has no participant
    to fill, so it is no bare predication."""
    sp = r.get("span")
    span = sp[0] if isinstance(sp, list) and sp else sp
    if not isinstance(span, str) or not span.strip() or not isinstance(r.get("verb"), str):
        return False
    words = re.findall(r"[A-Za-z']+", span)
    parts = [p for p in r["verb"].split("_") if p]
    if not words or not (len(words) == 1 or all(any(w.lower()[:3] == p[:3] for p in parts) for w in words)):
        return False
    if text is None:
        return True
    at = text.find(span)
    if at < 0:
        return False
    before = text[:at].rstrip()
    return before == "" or before[-1] in ".;:,!?—–-)"


NO_FACT = ("counterfactual", "imperative")              # scopes that state no fact for an evaluation to judge


def lints(insts: list, catalog: dict, unmapped: list, text: str | None = None, context: list | None = None) -> list:
    """Structural lints on well-formed instances (the emitter has accepted them). ``context``: the instances of the
    earlier sentences of the text (the sentence-by-sentence mode) — what a reference of ``insts`` may name; they are
    looked up, never linted here."""
    mentioned: set[str] = set()
    for r in insts:
        for sname, spec in (catalog[r["t"]].get("slots") or {}).items():
            v = r.get(sname)
            if spec["type"] not in ("refs", "list", "id") and E.is_ref(v):   # a lemma or a number slot names the asked word of a
                mentioned.add(v[1:])                                         # question (how many quilts: the group's count)
            elif spec["type"] in ("refs", "list") and isinstance(v, list):   # a list may name instances (a name before a noun)
                mentioned.update(x[1:] for x in v if E.is_ref(x))
    by_id = {r["id"]: r for r in list(context or []) + list(insts) if isinstance(r, dict) and "id" in r}

    def asked(iid: str) -> bool:
        t = catalog.get((by_id.get(iid) or {}).get("t")) or {}
        return bool((t.get("mints") or {}).get("asked"))

    def attached(r: dict) -> bool:                  # an instance that names a predication itself (when: the asked time of an
        return any(spec["type"] == "filler" and E.is_ref(r.get(sname))       # event; why: the asked reason of one)
                   for sname, spec in (catalog[r["t"]].get("slots") or {}).items())

    def content_of(iid: str, seen: set) -> set:
        """The ids an instance scopes over, through its refs slots, transitively."""
        r = by_id.get(iid)
        if r is None or iid in seen:
            return set()
        seen.add(iid)
        found = set()
        for sname, spec in (catalog[r["t"]].get("slots") or {}).items():
            if spec["type"] == "refs":
                for x in r.get(sname) or []:
                    if E.is_ref(x):
                        found.add(x[1:])
                        found |= content_of(x[1:], seen)
        return found

    bare_ok: set[str] = set()                   # predications an imperative-like scope licenses to fill no participant
    for r in insts:
        for sname, spec in (catalog[r["t"]].get("slots") or {}).items():
            if spec["type"] == "refs" and spec.get("bare_content"):
                for x in r.get(sname) or []:
                    if E.is_ref(x):
                        bare_ok.add(x[1:])
                        bare_ok |= content_of(x[1:], set())
    for r in insts:                             # a prepositional verb's object rides on an oblique (the leak was dealt with)
        if r.get("t") == "oblique" and E.is_ref(r.get("event")) and (r.get("object") not in (None, "") or r.get("complement")):
            bare_ok.add(r["event"][1:])
    covered = text is not None and _covers_text(insts, text)   # a bare-phrase text ("Yusra, a locksmith") is its referent alone
    out = []
    for r in insts:
        t = catalog[r["t"]]
        slots = t.get("slots") or {}
        for sname, spec in slots.items():
            v = r.get(sname)
            if spec["type"] == "lemma" and E.is_ref(v) and v[1:] in by_id and not asked(v[1:]):
                out.append({"kind": "lemma-reference", "instance": r["id"],
                            "detail": f"{r['t']} {r['id']}: {sname} holds {v}, a reference — a lemma slot holds a word; only the "
                                      f"asked word of a question fills it as a reference"})
        if t.get("family") == "referent" and r["id"] not in mentioned and not covered and not (asked(r["id"]) and attached(r)):
            mints = t.get("mints") or {}
            is_name = mints.get("stem") == "name" or mints.get("symbol") == "name"   # a name may stand inside an unmapped span
            if not is_name:
                out.append({"kind": "dangling-referent", "instance": r["id"],
                            "detail": f"{r['t']} {r['id']} is mentioned by no other instance: a witness is introduced only by a clause a template covers"})
            elif not unmapped:
                out.append({"kind": "dangling-referent", "instance": r["id"],
                            "detail": f"{r['t']} {r['id']} is mentioned by no other instance and nothing is reported unmapped"})
        if t.get("family") == "predication" and r["id"] not in bare_ok and not _subject_left_out(r, text):
            fillers = [s for s, spec in slots.items()
                       if (spec["type"] == "filler" and spec.get("participant", True))
                       or (spec["type"] == "refs" and spec.get("participant"))]     # a clause that stands as the participant (a quality of an action)
            if fillers and not any(r.get(s) not in (None, "", []) for s in fillers):
                out.append({"kind": "bare-predication", "instance": r["id"],
                            "detail": f"{r['t']} {r['id']} fills none of its participant slots ({', '.join(fillers)})"})
        for sname, spec in slots.items():
            if spec["type"] == "refs" and r.get(sname) == []:
                out.append({"kind": "empty-scope", "instance": r["id"],
                            "detail": f"{r['t']} {r['id']}: {sname} is an empty list (a scope over nothing)"})
    consumed_by: dict[str, dict] = {}           # content -> the scope whose consuming refs slot names it
    for r in by_id.values():
        for sname, spec in ((catalog.get(r.get("t")) or {}).get("slots") or {}).items():
            if E.consumes(spec, r, (catalog.get(r.get("t")) or {}).get("lexicon")):
                for x in r.get(sname) or []:
                    if E.is_ref(x):
                        consumed_by.setdefault(x[1:], r)
    for r in insts:
        for sname, spec in (catalog[r["t"]].get("slots") or {}).items():
            if spec["type"] == "refs" and spec.get("consumes", True) is False and spec.get("bind"):   # the slot that makes a rule
                for x in r.get(sname) or []:
                    s = consumed_by.get(x[1:]) if E.is_ref(x) else None
                    if s is not None and s is not r and consumed_by.get(r["id"]) is not s:   # not when that scope holds the rule too
                        out.append({"kind": "rule-outside-scope", "instance": r["id"],
                                    "detail": f"{r['t']} {r['id']}: {sname} names {x}, which the {s['t']} {s['id']} holds in its "
                                              f"scope — the rule is stated outside that scope; name the scope instead (a denial, a modal, "
                                              f"a command) or list the rule in it (a belief, a report, a rule's consequence)"})
    links: dict[str, list] = {}                 # a later mention -> its antecedents under a certain link
    for r in insts:
        if r.get("t") == "coref" and r.get("certainty") == "certain" and not r.get("part") \
                and E.is_ref(r.get("mention")) and E.is_ref(r.get("antecedent")):       # a part link is no identity
            ants = links.setdefault(r["mention"][1:], [])
            if r["antecedent"] not in ants:
                ants.append(r["antecedent"])
    for m, ants in links.items():
        if len(ants) > 1:
            out.append({"kind": "mention-several-antecedents", "instance": m,
                        "detail": f"{(by_id.get(m) or {}).get('t', 'instance')} {m} has certain links to {len(ants)} different "
                                  f"antecedents ({', '.join(ants)}): a link is an identity, so each would receive the other's facts"})
    stated = {str(x.get("unit")) for x in by_id.values() if x.get("t") == "measure" and x.get("unit") not in (None, "", "unspecified")}
    for r in insts:                             # a unit understood for a figure: one a measure of the text states
        if r.get("t") == "measure" and r.get("unit_understood") not in (None, "") and str(r["unit_understood"]) not in stated:
            out.append({"kind": "unit-not-in-text", "instance": r["id"],
                        "detail": f"measure {r['id']}: unit_understood is {r['unit_understood']}, a unit no measure of the text states "
                                  f"({', '.join(sorted(stated)) or 'none stated'}) — the link may only point at a unit the text gives"})
    for r in insts:                             # a standard understood for a comparison: another thing than its subject
        if r.get("standard_understood") not in (None, "") and r.get("standard_understood") == r.get("subject"):
            out.append({"kind": "standard-is-subject", "instance": r["id"],
                        "detail": f"{r.get('t')} {r['id']}: standard_understood is the comparison's own subject ({r['subject']}) — the link "
                                  f"is an identity, and nothing exceeds itself on a scale; leave it out (the standard stays unknown)"})
        elif r.get("standard_understood") not in (None, "") and not E.is_ref(r.get("standard_understood")):
            out.append({"kind": "standard-is-a-word", "instance": r["id"],
                        "detail": f"{r.get('t')} {r['id']}: standard_understood holds the word {r['standard_understood']!r} — it names a thing "
                                  f"or an event of the text by its id, and a kind is not linked; leave it out (the standard stays unknown)"})
    def listed_in(iid: str) -> set:             # the instances that HOLD an instance in a list: (the holder, its slot)
        ref = "@" + iid                         # (a slot that only names what it lists — `consumes: false` — holds nothing)
        return {(x["id"], sname) for x in by_id.values()
                for sname, spec in ((catalog.get(x.get("t")) or {}).get("slots") or {}).items()
                if spec["type"] == "refs" and isinstance(x.get(sname), list) and ref in x[sname]
                and E.consumes(spec, x, (catalog.get(x.get("t")) or {}).get("lexicon"))}

    for r in insts:                             # a particle over a denial: `over` names the one negation, and the
        if r.get("t") != "particle" or not isinstance(r.get("over"), list) or not r["over"]:   # two stand together
            continue
        over = [by_id.get(x[1:]) if E.is_ref(x) else None for x in r["over"]]
        if len(over) != 1 or (over[0] or {}).get("t") != "negation":
            out.append({"kind": "particle-over-no-denial", "instance": r["id"],
                        "detail": f"particle {r['id']}: over holds {', '.join(map(str, r['over']))} — it names the ONE negation instance "
                                  f"the particle is over (still has not come, has not come yet); a particle on a clause names "
                                  f"that clause in `event`"})
        elif listed_in(r["id"]) != listed_in(over[0]["id"]):
            out.append({"kind": "particle-apart-from-denial", "instance": r["id"],
                        "detail": f"particle {r['id']}: it is over the denial @{over[0]['id']} and stands elsewhere — whatever lists "
                                  f"that negation (what somebody said, a possibility) lists the particle with it"})

    def family(x) -> str:
        return (catalog.get((x or {}).get("t")) or {}).get("family") or ""

    asking = any(family(x) == "question" for x in insts)
    for r in insts:                             # a judgment of a fact: `over` names clauses as stated, and it stands with them
        if r.get("t") != "evaluation" or not isinstance(r.get("over"), list) or not r["over"]:
            continue
        over = [by_id.get(x[1:]) if E.is_ref(x) else None for x in r["over"]]
        holders = {h for x in over if x for h, _ in listed_in(x["id"])}
        if asking or any(family(by_id.get(h)) == "rule" for h in holders) \
                or any(family(x) != "predication" and (family(x) != "scope" or (x or {}).get("t") in NO_FACT) for x in over):
            out.append({"kind": "evaluation-over-no-clause", "instance": r["id"],
                        "detail": f"evaluation {r['id']}: over holds {', '.join(map(str, r['over']))} — it names the clause the adverb "
                                  f"judges: a predication, or the negation, modal, norm, hedge or appearance verb over one; a "
                                  f"generalization, a conditional and a question have no judgment: report the adverb"})
            continue
        under = sorted(h for h in holders if family(by_id.get(h)) == "scope")
        if under:
            out.append({"kind": "evaluation-under-a-scope", "instance": r["id"],
                        "detail": f"evaluation {r['id']}: it names a clause that stands under @{', @'.join(under)} — the adverb judges "
                                  f"the clause as stated: name that negation, modal, norm, hedge or appearance verb instead "
                                  f"(sadly, the hut is not dry: the negation instance)"})
        elif any(listed_in(r["id"]) != listed_in(x["id"]) for x in over):
            out.append({"kind": "evaluation-apart-from-clause", "instance": r["id"],
                        "detail": f"evaluation {r['id']}: it stands elsewhere than the clause it judges — whatever lists that clause "
                                  f"(what somebody said or thinks) lists the judgment beside it, and nothing else lists it"})
    return out


def span_lints(insts: list, text: str) -> list:
    """Every instance carries a span that is verbatim in the text (needs the text; report only)."""
    out = []
    for r in insts:
        if "span" not in r:
            out.append({"kind": "span-missing", "instance": r.get("id"),
                        "detail": f"{r.get('t')} {r.get('id')} has no span"})
            continue
        sp = r["span"]
        parts = sp if isinstance(sp, list) else [sp]
        if not parts or not all(isinstance(p, str) and p.strip() for p in parts):
            out.append({"kind": "span-malformed", "instance": r.get("id"),
                        "detail": f"{r.get('t')} {r.get('id')}: span must be a non-empty string or a list of them, got {sp!r}"})
            continue
        bad = [p for p in parts if not CAT.span_in_text(p, text)]
        if bad:
            out.append({"kind": "span-not-verbatim", "instance": r.get("id"),
                        "detail": f"{r.get('t')} {r.get('id')}: span {bad[0]!r} is not verbatim in the text"})
    return out


def verbatim_lints(insts: list, catalog: dict, text: str) -> list:
    """A slot the catalog marks ``verbatim`` holds words of the text as written (a tag after a name): each value is a
    verbatim substring of the text (needs the text; report only)."""
    out = []
    for r in insts:
        for sname, spec in ((catalog.get(r.get("t")) or {}).get("slots") or {}).items():
            if not spec.get("verbatim") or r.get(sname) is None:
                continue
            v = r[sname]
            for item in v if isinstance(v, list) else [v]:
                if not (isinstance(item, str) and CAT.span_in_text(item, text)):
                    out.append({"kind": "value-not-verbatim", "instance": r.get("id"),
                                "detail": f"{r.get('t')} {r.get('id')}: {sname} {item!r} is not written in the text"})
    return out


#: The kinds of the content lints: a word, or a quotation's content, that the reply neither parsed nor reported.
CONTENT_LINTS = ("content-unaccounted", "quotation-content-missing")
#: The ADVISORY kinds: reported like any lint, never a failure — the suite does not fail a record on one and the
#: coverage instrument changes no outcome for one. content-unaccounted is advisory: a word a catalog convention leaves
#: out of every span (a verb with no event of its own: took place, occurred) trips it in a faithful parse.
#: slot-not-rendered (the improvise mode, ``tmpl.imagine``) is advisory too: a slot of a reply's own template that no
#: shape renders — the word as written, usually — holds a value that is in no statement.
#: strength-not-stated is advisory: a strength the emitter wrote into no statement that is no denial (``truth_lints``).
#: rule-part-unmapped and denial-part-unmapped are advisory: whether the unmapped part narrows the statement (a
#: restriction, a condition) or not (a degree word, an added example) is a reader's judgment (``part_lints``).
#: left-out is the improvise mode's (``inspect(imagine=True)``, ``tmpl.partial``): a piece the emitter could not
#: write, left out and reported while the rest is stated — information, never a failure. (In that mode NO finding
#: is a verdict: ``semantic-parse.py`` reports them all and fails on none.)
#: revision-open and revision-already-taken are advisory: a link that took nothing back by design — the parser was
#: not certain, or an earlier link had taken the claim back already (``revision_lints``).
ADVISORY_LINTS = ("content-unaccounted", "slot-not-rendered", "strength-not-stated", "rule-part-unmapped", "denial-part-unmapped",
                  "left-out", "revision-open", "revision-already-taken")

#: FUNCTION WORDS, for the content lints. A WORD is a run of letters and digits, joined by an inner apostrophe, hyphen,
#: period, comma, colon, slash or ampersand (AtStake's, 18-year-old, U.S, 10,557, 2:05, AT&T): punctuation and
#: quotation marks are no words, so a mark beside a word is never part of it. A word is a CONTENT word unless it is a
#: FUNCTION word, one of this closed list once a clitic ('s, 're, 'm, 'll, 've, 'd) is read off it (it's, there's and
#: I'm are function words, Odile's is a content word): the articles and demonstratives, the personal, possessive,
#: reflexive and relative pronouns, existential there, the forms of be, have and do, the prepositions and the
#: infinitive's to, and the coordinators and, or (both, either): words a span may leave out while the instances still
#: carry what the text says. Every other word is a content word, a NUMBER (a word that starts with a digit) included;
#: so are a negation (not, never, no, nor, a word ending in n't), a modal, a quantifier and a connective (but, if,
#: because, before, when): the list leaves them out on purpose, since dropping one changes what the text says.
#: A content word that an instance HOLDS AS A SLOT VALUE is carried, so content-unaccounted does not flag it: the word
#: as written, lower-cased, equals a word of the value of one of the instance's slots — every field but t (the
#: template's name), id (the instance's label) and span (provenance: the text itself) —, a string or each string of a
#: list, a reference (@x1) aside; the value's words are found with the same word pattern, so an underscore separates
#: them (crack_cocaine: crack, cocaine). An exact match, no stemming: said is not say, and salts is not salt.
FUNCTION_WORDS = frozenset("""
a an the this that these those
i me my mine myself we us our ours ourselves you your yours yourself yourselves he him his himself she her hers
herself it its itself they them their theirs themselves who whom whose which there
be am is are was were been being have has had having do does did
to of in on at by for with from into onto upon about over under through across against between among around along
behind beside below above beyond near toward towards via within throughout amid
and or both either
""".split())
_WORD = re.compile(r"[^\W_]+(?:[-'.,:/&][^\W_]+)*")
_CLITIC = re.compile(r"'(?:s|re|m|ll|ve|d)$")


def is_content_word(word: str) -> bool:
    """A word that is no function word (``FUNCTION_WORDS``); a number and a negation always are."""
    w = word.lower().replace("\u2019", "'")
    return w[:1].isdigit() or w.endswith("n't") or _CLITIC.sub("", w) not in FUNCTION_WORDS


def _flat(s: str) -> str:
    """A text or a span as the content lints read it: with the verbatim tolerance (``catalog.norm_span``: whitespace
    collapsed, curly quotes straightened), and a backtick read as an apostrophe (``…'' quotation marks)."""
    return CAT.norm_span(s).replace("`", "'")


def _parts(span) -> list:
    """A span's strings: the span itself, or the parts of a discontinuous span (a list)."""
    return [p for p in (span if isinstance(span, list) else [span]) if isinstance(p, str) and p.strip()]


def _locate(span, flat: str) -> tuple[list, set]:
    """Where a span stands in the flat text: each part's occurrences that start and end at a word's edge (a short span —
    "it", "a" — never stands inside a longer word), else all of its occurrences. A part found nowhere (not verbatim)
    gives its words instead: they account for the same words wherever these occur in the text."""
    ranges, loose = [], set()
    for p in _parts(span):
        q = _flat(p)
        hits, at = [], flat.find(q)
        while at >= 0:
            hits.append((at, at + len(q)))
            at = flat.find(q, at + 1)
        edges = [(a, b) for a, b in hits if not (a > 0 and flat[a - 1].isalnum() and q[0].isalnum())
                 and not (b < len(flat) and flat[b].isalnum() and q[-1].isalnum())]
        ranges.extend(edges or hits)
        if not hits:
            loose.update(w.lower() for w in _WORD.findall(q))
    return ranges, loose


def content_lints(insts: list, catalog: dict, unmapped: list, text: str) -> list:
    """SILENT DROPS: content the reply neither parsed nor reported (needs the text; report only). The instances' spans
    and the unmapped spans together account for every content word of the text (the catalog's *Spans*); a span reaches
    a word when it covers any of it.

    * ``content-unaccounted`` — content words (see ``FUNCTION_WORDS``) that no instance span and no unmapped span of
      any code reaches and no instance holds as a slot value. One finding per text, the words in text order. Advisory
      (``ADVISORY_LINTS``).
    * ``quotation-content-missing`` — an unmapped span with the code G10, the wording of a quotation whose content is
      parsed, whose content words no other unmapped span reaches and no instance span but a name's (the catalog gives a
      name its instance even inside an unmapped span; a quotation that is nothing but a name is its instance). The
      wording was reported and the content dropped: the first lint cannot see it, since the G10 span covers the words.

    Neither runs when an instance has no usable span (``span-missing``, ``span-malformed``): what the reply covers is
    then unknown."""
    if any(not _parts(r.get("span")) for r in insts):
        return []
    flat = _flat(text)
    words = [(m.start(), m.end(), m.group()) for m in _WORD.finditer(flat) if is_content_word(m.group())]
    spans = []                                      # (ranges, loose words, what holds the span: name / instance / G10 / unmapped)
    for r in insts:
        t = catalog.get(r.get("t")) or {}
        mints = t.get("mints") or {}
        name = t.get("family") == "referent" and (mints.get("stem") == "name" or mints.get("symbol") == "name")
        spans.append((*_locate(r["span"], flat), "name" if name else "instance"))
    for u in unmapped:
        spans.append((*_locate(u.get("span"), flat), "G10" if u.get("code") == "G10" else "unmapped"))

    def reached(w, by) -> bool:
        return any(any(a < w[1] and w[0] < b for a, b in ranges) or w[2].lower() in loose
                   for ranges, loose, holder in spans if holder in by)

    held = {v.lower() for r in insts for k, value in r.items() if k not in ("t", "id", "span")
            for s in (value if isinstance(value, list) else [value]) if isinstance(s, str) and not E.is_ref(s)
            for v in _WORD.findall(_flat(s))}                                 # the words of the slot values
    out = []
    missing = [w[2] for w in words if not reached(w, ("name", "instance", "G10", "unmapped")) and w[2].lower() not in held]
    if missing:
        out.append({"kind": "content-unaccounted",
                    "detail": f"{', '.join(repr(w) for w in missing)}: outside every span, neither parsed nor reported"})
    for u in unmapped:
        if u.get("code") != "G10":
            continue
        for p in _parts(u.get("span")):
            quoted = [[w for w in words if w[0] < b and a < w[1]] for a, b in _locate(p, flat)[0]]
            quoted = [ws for ws in quoted if not all(reached(w, ("name",)) for w in ws)]   # a mark alone, a quoted name
            if quoted and not any(reached(w, ("instance", "unmapped")) for ws in quoted for w in ws):
                out.append({"kind": "quotation-content-missing",
                            "detail": f"its content neither parsed nor reported: no instance but a name and no other "
                                      f"unmapped span reaches the words of the G10 span {p!r}"})
    return out


#: Gap codes for what narrows no claim when it is left out: a pronunciation or a tag after a name, a connective with
#: nothing before it, a quotation's wording, the layout of a note, notation kept as written.
NEVER_NARROWS = ("G03", "G05", "G10", "G13", "G14")


def _listed(inst: dict) -> list:
    """The ids of the instances that an instance names in its slots."""
    out = []

    def walk(v):
        if E.is_ref(v):
            out.append(v[1:])
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
    for key, v in inst.items():
        if key not in ("id", "t", "span"):
            walk(v)
    return out


def _strength(record: dict):
    truth = record.get("truth")
    return truth[0] if isinstance(truth, (list, tuple)) and truth and isinstance(truth[0], (int, float)) else None


def _holds(term, head: str) -> bool:
    return isinstance(term, list) and bool(term) and (term[0] == head or any(_holds(x, head) for x in term))


def _of_family(by_id: dict, catalog: dict, family: str):
    """Whether an instance is of a template of ``family``, or names one in its slots (a hedge over a rule, a fact that
    holds a denial): the catalog says what a template states."""
    def own(iid) -> bool:
        return (catalog.get((by_id.get(iid) or {}).get("t")) or {}).get("family") == family
    return lambda iid: own(iid) or any(own(x) for x in _listed(by_id[iid]))


def rule_statements(records: list | None, insts: list, catalog: dict) -> dict:
    """The instances that state something over a CLASS, or under a condition, at the top level of the parse — each
    with the record that makes it one:

    * what is said of a class: a record that is an ``Inheritance`` or a ``ClassProperty``;
    * a rule or a conditional: an ``Implication`` that comes from a template of the catalog's ``rule`` family — the
      record's own instance is one, or names one (a hedge over a rule, a fact that holds one).

    Two implications are none. The rule over the parts of ONE group (a distribution: ``(PartOf $x <the group>)`` opens
    its premise) is about a particular thing. And an implication that a referent's or a predication's template emits
    beside its statement (a careful weaver is careful; the members of a narrowed class) is the emitter's, not the
    text's."""
    by_id = {i["id"]: i for i in insts if isinstance(i.get("id"), str)}
    of_a_rule = _of_family(by_id, catalog, "rule")
    out = {}
    for r in records or []:
        term, iid = r.get("term"), r.get("inst")
        if not isinstance(term, list) or not term or iid not in by_id:
            continue
        if term[0] == "Implication" and len(term) > 2:
            first = term[1][1] if isinstance(term[1], list) and term[1][:1] == ["And"] and len(term[1]) > 1 else term[1]
            if isinstance(first, list) and first[:1] == ["PartOf"] or not of_a_rule(iid):
                continue
        elif term[0] not in ("Inheritance", "ClassProperty"):
            continue
        out.setdefault(iid, r)
    return out


def denial_statements(records: list | None, insts: list, catalog: dict) -> dict:
    """The instances that DENY a clause at the top level of the parse — each with the record that makes it one: a
    ``Not`` term, or a statement at a strength below ``DENIAL_BELOW`` (unlikely), of an instance of a template of the
    catalog's ``scope`` family (a negation, a prohibition, a hedge) or of one that names such an instance (a fact
    that holds a denial).

    A rule statement is none: ``rule_statements`` holds it, its denial with it. Nor is what a template of another
    family writes with ``Not`` or at a low strength: a former miller (a referent's class, not a clause), a
    coreference at a low certainty (a link between two referents)."""
    by_id = {i["id"]: i for i in insts if isinstance(i.get("id"), str)}
    rules = rule_statements(records, insts, catalog)
    of_a_scope = _of_family(by_id, catalog, "scope")
    out = {}
    for r in records or []:
        term, iid = r.get("term"), r.get("inst")
        if not isinstance(term, list) or not term or iid not in by_id or iid in rules:
            continue
        strength = _strength(r)
        if (term[0] == "Not" or strength is not None and strength < DENIAL_BELOW) and of_a_scope(iid):
            out.setdefault(iid, r)
    return out


def part_lints(records: list | None, insts: list, catalog: dict, unmapped: list, text: str) -> list:
    """A PART REPORTED ALONE where the instructions turn the entailment test round (the catalog's *Unmapped spans*;
    advisory; needs the text; report only). For a statement over a class or under a condition, and for a denial,
    leaving out a part that narrows the statement — a restriction, a condition, an exception; under a denial a place,
    a time, a manner too — makes it say MORE than the sentence, so the whole clause is to be reported, never the part
    alone. These list the shape; whether the part narrows is a reader's judgment (beside "herons are very common" the
    reported "very" narrows nothing), which is why both kinds are advisory.

    * ``rule-part-unmapped`` — an instance of ``rule_statements`` that is kept while a part of its clause is unmapped;
    * ``denial-part-unmapped`` — the same for an instance of ``denial_statements``.

    The clause: the stretch of the text from the first to the last word that the instance's span and the spans of the
    instances it lists reach (through a scope it lists, to what that scope holds). A part of it: an unmapped span that
    overlaps the stretch — and, where ANY narrowing part makes the claim stronger (a denial; a rule at a strength
    below ``DENIAL_BELOW`` — no, few, rarely — or with a denial inside), also one directly beside the stretch,
    nothing but a space between (a trailing "with tongs"). Not a part: a span whose gap code names what narrows no
    claim (``NEVER_NARROWS``), and one inside the phrase of a particular thing (a name, a definite or a possessed
    thing: "the March bulletin"), which the instructions have reported by itself.

    One finding per instance, naming the first such span."""
    rules, denials = rule_statements(records, insts, catalog), denial_statements(records, insts, catalog)
    if not rules and not denials:
        return []
    flat = _flat(text)
    by_id = {i["id"]: i for i in insts if isinstance(i.get("id"), str)}

    def reach(inst: dict) -> list:
        return _locate(inst["span"], flat)[0] if _parts(inst.get("span")) else []

    def clause(inst: dict) -> list:
        spans, seen, todo = reach(inst), {inst["id"]}, [inst]
        while todo:
            for ref in _listed(todo.pop()):
                other = by_id.get(ref)
                if other is None or ref in seen:
                    continue
                seen.add(ref)
                spans = spans + reach(other)
                if (catalog.get(other.get("t")) or {}).get("family") == "scope":
                    todo.append(other)
        return spans
    particular = []                                    # where the phrases of particular things stand
    for inst in insts:
        mints = (catalog.get(inst.get("t")) or {}).get("mints") or {}
        if inst.get("definite") is True or inst.get("possessor") or mints.get("stem") == "name" or mints.get("symbol") == "name":
            particular.extend(reach(inst))
    parts = []                                         # the unmapped spans that may narrow a claim, and where each stands
    for u in unmapped:
        if not isinstance(u, dict) or not _parts(u.get("span")) or u.get("code") in NEVER_NARROWS:
            continue
        at = [(a, b) for a, b in _locate(u["span"], flat)[0] if not any(a0 <= a and b <= b0 for a0, b0 in particular)]
        if at:
            parts.append((u, at))
    out = []
    for inst in insts if parts else []:
        iid = inst.get("id")
        record = rules.get(iid) or denials.get(iid)
        spans = clause(inst) if record is not None else []
        if not spans:
            continue
        lo, hi = min(a for a, _ in spans), max(b for _, b in spans)
        is_rule, strength = iid in rules, _strength(record)
        low = strength is not None and strength < DENIAL_BELOW
        turned = not is_rule or low or _holds(record["term"], "Not")      # any part that narrows makes the claim stronger
        for u, at in parts:
            if any(a < hi and b > lo for a, b in at) or turned and any(
                    b <= lo and not flat[b:lo].strip() or a >= hi and not flat[hi:a].strip() for a, b in at):
                span = u["span"] if isinstance(u["span"], str) else " … ".join(_parts(u["span"]))
                what = f"{inst.get('t')} {iid}" + (", a denial," if not is_rule else
                                                   f", stated at a strength below {DENIAL_BELOW} (no, few, rarely)," if low else
                                                   ", which holds a denial," if turned else "")
                narrows = "what is denied" if not is_rule else "the claim" if turned else "its class or its condition"
                out.append({"kind": "rule-part-unmapped" if is_rule else "denial-part-unmapped", "instance": iid,
                            "detail": f"{what} is kept while «{span}» ({u.get('code')}), a part of its clause, is reported unmapped: if that "
                                      f"part narrows {narrows}, the statement says more than the text and the whole clause is to be reported"})
                break
    return out


def typecheck_records(records: list[dict]):
    """C9 over ``[{"statements": [...], "declarations": [...]}, ...]`` in one engine session.
    Returns ``{index: [findings]}`` (only records with hard findings appear), or ``None`` when
    the ``petta`` package is not importable."""
    try:
        import petta  # noqa: F401
    except Exception:
        return None
    todo = [{"id": str(i), "statements": r["statements"], "declarations": r["declarations"],
             **({"heads": r["heads"]} if r.get("heads") else {})}       # the heads of a reply's own templates
            for i, r in enumerate(records) if r.get("statements")]
    if not todo:
        return {}
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
        for r in todo:
            fh.write(json.dumps(r) + "\n")
        path = fh.name
    report = path + ".report.json"
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            T.main([path, "--no-infer", "--report", report])
        with open(report, encoding="utf-8") as fh:
            rep = json.load(fh)
    finally:
        for p in (path, report):
            if os.path.exists(p):
                os.unlink(p)
    by: dict[int, list] = collections.defaultdict(list)
    for f in rep["findings"]:
        if f["kind"] in HARD_TYPE_FINDINGS:
            by[int(f["id"])].append({"kind": "type", "detail": f"{f['kind']}: {f.get('statement') or f.get('error')}",
                                     "statement": f.get("statement"), "expected": f.get("expected"), "got": f.get("got")})
    return by


def validate(reply, catalog: dict | None = None, typecheck: bool = True, reference_time=None,
             text: str | None = None, imagine: bool = False, notes: list | None = None) -> dict:
    """Everything for one reply: contract, emission, lints (span lints when the text is given) and C9. ``imagine``:
    the improvise mode's templates of the reply's own, and with ``notes`` its marks (``inspect``)."""
    res = inspect(reply, catalog, reference_time, text, imagine, notes)
    if res["question"]:
        res["typecheck"] = "skipped (a question: its records are a query's content, not facts)"
    elif typecheck and res["statements"]:
        typed = typecheck_records([res])
        if typed is None:
            res["typecheck"] = "skipped (no petta package)"
        else:
            res["typecheck"] = "ran"
            res["findings"].extend(typed.get(0, []))
    return res


def summary(res: dict) -> str:
    """One line for a terminal: status, statement count, C9, findings."""
    n = len(res["statements"] or [])
    tc = res.get("typecheck", "not run")
    if tc == "ran":
        bad = sum(1 for f in res["findings"] if f["kind"] == "type")
        tc = f"C9 {n - bad}/{n}"
    kinds = collections.Counter(f["kind"] for f in res["findings"])
    found = ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) or "none"
    return f"validation {res['status']} · {n} statements · {tc} · findings: {found}"
