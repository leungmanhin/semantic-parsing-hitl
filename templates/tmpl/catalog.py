"""Catalog loader: one template per file under ``templates/catalog/``.

A template file is the whole specification of one template (see ``catalog/transfer.yaml``
for the layout).  This module loads every ``*.yaml`` in the directory, checks the structural
invariants the emitter and the suite runner rely on, and returns ``{id: template}``.

Structural invariants checked here (content is reviewed by people, not checked here):

* ``id`` matches the file name; ``family`` and ``shape`` present;
* every slot has a ``type`` from the known set, and every ``filler`` / ``lemma`` / ``refs``
  slot has a substrate ``class``;
* every ``emits`` entry has an ``atom`` whose placeholders name a slot of the template (or
  ``@id`` when the template mints a symbol); ``if_filled`` / ``each`` name a slot; ``when``
  mentions only slots, their values and ``true`` / ``false``, or tests a slot against a list of
  the template's ``lexicon`` (``relation in symmetric``); ``project`` is a boolean;
  ``within`` names a refs slot (the shape is rendered inside that slot's bundle); a refs
  placeholder may carry ``|own`` or ``|attachments`` (the referenced predication's own atoms,
  or its attachments' — the two halves of a rule restricted to the clause's events) or ``|whole``
  (both, as the antecedent of a rule whose consequent is another clause); such a slot (``as_variable: true``) may
  carry ``through_denial: true`` (the clauses that a denial named there denies are its variable clauses) and, with it,
  ``denied_tenses`` (the tenses in which a denied clause with an open tense is written once more) and ``denial_when`` (a
  condition on the instance's own slots under which the slot must name a denial); the placeholder of a refs
  slot with ``alternatives: true`` (each instance it lists is an alternative, a bundle of its own)
  may carry ``|apart`` (one term per alternative, spliced into the shape) or, under ``each`` over
  that slot, ``|shared`` (what alternatives that are one predication share);
* a refs slot that binds nothing may be marked ``withdraws: true`` (what it holds and no shape renders is taken
  back: ``tmpl.emit``, Taking back) — then also ``consumes_when``, a condition on the instance's own slots in the
  grammar of ``when``: the slot holds what it names only while it is true (otherwise it only names it); and
  ``restores_when``, another such condition: while it is true and no shape writes the slot, an instance it takes
  back that had itself taken claims back no longer does — they stand as before. A list slot of ids (``class``) of
  the same template may be marked ``in_place_of: <that slot>``: its instances stand in the place of what the slot
  took back, and go with the instance when it is taken back in turn;
* ``one_of`` (exactly one filled), ``any_of`` (at least one filled) and ``at_most_one`` groups list two or more
  slots each; ``truth`` gives ``strength`` / ``confidence``
  clause lists (numbers, or ``{slot, values}`` / ``{from, slot, values}``); a shape's ``stv`` is a
  pair of numbers; ``presupposed`` lists slots of the template; ``made_of`` names a list slot with ``ids`` of a
  referent template (the referent is nothing but the instances that slot names: ``tmpl.emit``, ``is_rigid``);
* examples carry a ``category`` and either ``instances`` or an ``expected`` abstain target; every
  shown instance carries a ``span`` that is verbatim in the example's text (the prompt demonstrates
  the field through them); a held-out instance may carry one, checked the same way.
"""
from __future__ import annotations

import glob
import os
import re

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG_DIR = os.path.abspath(os.path.join(HERE, os.pardir, "catalog"))

SLOT_TYPES = {"id", "lemma", "filler", "refs", "enum", "bool", "string", "number", "int", "list"}
CLASSED = {"lemma", "filler", "refs"}
CATEGORIES = {"positive", "contrast", "scoped", "optional", "abstain"}
SLOT_KEYS = {"type", "class", "role", "required", "default", "values", "doc", "consumes", "bind", "skolemize", "attaches", "carries", "bare_content", "participant", "as_variable", "through_denial", "denied_tenses", "denial_when", "state_variable", "narrowed_by", "stands_alone", "ids", "restriction", "restriction_head", "only_when", "emit_as", "asked_apart", "verbatim", "alternatives", "withdraws", "consumes_when", "restores_when", "in_place_of", "as_state", "staged_by", "when_empty"}
#: The trigger fields render_prompt renders: text under any other key would never reach the parser.
TRIGGER_KEYS = {"construction", "verbs", "verbs_note", "surface_forms", "boundary"}
#: A template's sections. The prompt renders title, trigger, slots, one_of, any_of and the shown
#: examples; the emitter and the checks read the rest; notes are the maintainers'.
TEMPLATE_KEYS = {"id", "title", "family", "shape", "status", "trigger", "slots", "one_of", "any_of", "at_most_one", "mints", "emits",
                 "examples", "depends_on", "composes_with", "notes", "truth", "presupposed", "made_of", "lexicon",
                 "narrowing", "period", "distributed"}   # the last three: emitter configuration (superlative, time, measure)

_PLACEHOLDER = re.compile(r"\{([a-z_0-9]+)(?:\|(own|attachments|whole|shared|apart|narrowed|narrowing|mod|opt|asked))?\}")   # {slot}, or {slot|own} / {slot|attachments} / {slot|whole} for a refs slot, {slot|shared} / {slot|apart} for one of alternatives, {slot|narrowed} / {slot|narrowing} under a narrowing, {slot|mod} for a class its nouns narrow


class CatalogError(Exception):
    pass


class _StrictLoader(yaml.SafeLoader):
    """A safe loader that refuses a key repeated in one mapping: YAML would keep the last value
    silently (a second `declare` swallowing the first), which no other check can see."""


def _no_duplicate_keys(loader, node, deep=False):
    seen = set()
    for key_node, _value in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise CatalogError(f"{key_node.start_mark.name}: line {key_node.start_mark.line + 1}: the key {key!r} is repeated in one mapping")
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


_StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _no_duplicate_keys)


def load_yaml(fh):
    """``yaml.safe_load`` that refuses a repeated key."""
    return yaml.load(fh, Loader=_StrictLoader)


def placeholders(atom: str) -> set[str]:
    return {m.group(1) for m in _PLACEHOLDER.finditer(atom)}


def norm_span(s: str) -> str:
    """Whitespace collapsed, curly apostrophes and quotes straightened: the tolerance of 'verbatim'."""
    return " ".join(str(s).replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').split())


def span_in_text(span: str, text: str) -> bool:
    """A span is verbatim when, normalized, it is a substring of the normalized text."""
    s = norm_span(span)
    return bool(s) and s in norm_span(text)


def check_when(cond: str, slots: dict, lists: dict | None = None) -> list[str]:
    """A ``when`` condition is clauses joined by ``and`` / ``or``, each ``[not] slot``,
    ``slot == value``, ``slot != value``, or ``slot in name`` / ``slot not in name`` where the
    name is a list of the template's ``lexicon``: the value is one of an enum slot's values,
    ``true`` / ``false`` for a bool slot, and any lowercase word for a lemma or string slot."""
    problems = []
    for part in cond.split(" or "):
        for clause in part.split(" and "):
            clause = clause.strip()
            if clause.startswith("not "):
                clause = clause[4:].strip()
            op = "!=" if "!=" in clause else "==" if "==" in clause else None
            if op is None and (" not in " in clause or " in " in clause):
                name, listname = [x.strip() for x in re.split(r" not in | in ", clause, 1)]
                if name not in slots:
                    problems.append(f"when mentions {name!r}, not a slot")
                elif slots[name].get("type") not in ("lemma", "string", "enum"):
                    problems.append(f"when tests {name} against a list, but it is not a lemma, string or enum slot")
                if listname not in (lists or {}):
                    problems.append(f"when tests against {listname!r}, not a list of the template's lexicon")
                continue
            if op is None:
                if clause not in slots:
                    problems.append(f"when mentions {clause!r}, not a slot")
                continue
            name, value = [x.strip() for x in clause.split(op, 1)]
            spec = slots.get(name)
            if spec is None:
                problems.append(f"when mentions {name!r}, not a slot")
            elif spec["type"] == "enum":
                if value not in [str(v) for v in spec.get("values") or []]:
                    problems.append(f"when compares {name} with {value!r}, not one of its values")
            elif spec["type"] == "bool":
                if value not in ("true", "false"):
                    problems.append(f"when compares {name} with {value!r}, not true / false")
            elif not re.fullmatch(r"[a-z_][a-z0-9_]*", value):
                problems.append(f"when compares {name} with {value!r}, not a word")
    return problems


def check_template(t: dict, path: str) -> list[str]:
    problems = []
    name = os.path.splitext(os.path.basename(path))[0]
    if t.get("id") != name:
        problems.append(f"id {t.get('id')!r} does not match file name {name!r}")
    for key in ("family", "shape", "trigger", "slots", "emits", "examples"):
        if key not in t:
            problems.append(f"missing section {key}")
    for key in t:
        if key not in TEMPLATE_KEYS:
            problems.append(f"unknown section {key!r}")
    for key in t.get("trigger") or {}:
        if key not in TRIGGER_KEYS:
            problems.append(f"trigger: unknown key {key!r} — the prompt renders only {', '.join(sorted(TRIGGER_KEYS))}, "
                            f"so its text would never reach the parser")
    slots = t.get("slots") or {}
    for sname, spec in slots.items():
        if not isinstance(spec, dict) or spec.get("type") not in SLOT_TYPES:
            problems.append(f"slot {sname}: unknown type {spec.get('type') if isinstance(spec, dict) else spec!r}")
            continue
        for key in spec:
            if key not in SLOT_KEYS:
                problems.append(f"slot {sname}: unknown key {key!r} (a comma inside an unquoted doc?)")
        if spec["type"] in CLASSED and not spec.get("class"):
            problems.append(f"slot {sname}: a {spec['type']} slot needs a substrate class")
        if spec["type"] == "enum" and not spec.get("values"):
            problems.append(f"slot {sname}: an enum slot needs values")
        if "emit_as" in spec:                                   # a value written one way and emitted as another symbol
            ea = spec["emit_as"]
            if spec["type"] != "enum" or not isinstance(ea, dict) or not ea \
                    or any(k not in (spec.get("values") or []) or not isinstance(v, str) or not v for k, v in ea.items()):
                problems.append(f"slot {sname}: emit_as maps values of an enum slot to the symbols they are emitted as")
        for key in ("consumes", "bind", "skolemize", "bare_content", "as_variable", "through_denial", "denied_tenses", "denial_when", "alternatives",
                    "withdraws", "consumes_when", "restores_when"):
            if key in spec and spec["type"] != "refs":
                problems.append(f"slot {sname}: {key} applies to refs slots only")
        if "withdraws" in spec and (not isinstance(spec["withdraws"], bool) or spec.get("consumes", True) is False     # what a slot takes back
                                    or any(spec.get(k) for k in ("bind", "skolemize", "as_variable", "state_variable", "alternatives"))):
            problems.append(f"slot {sname}: withdraws is true or false, on a refs slot that binds nothing and lists no alternatives "
                            f"(and carries no consumes: false: withdraws says what the slot does with what it holds)")
        if "consumes_when" in spec:
            if not spec.get("withdraws"):
                problems.append(f"slot {sname}: consumes_when applies to a slot with withdraws: true (while it is false the slot only names its instances)")
            problems += [f"slot {sname}: consumes_when: {m}" for m in check_when(str(spec["consumes_when"]), slots, t.get("lexicon"))]
        if "restores_when" in spec:
            if not spec.get("withdraws"):
                problems.append(f"slot {sname}: restores_when applies to a slot with withdraws: true (what it takes back and writes nothing over "
                                f"takes nothing back itself any more)")
            problems += [f"slot {sname}: restores_when: {m}" for m in check_when(str(spec["restores_when"]), slots, t.get("lexicon"))]
        if "in_place_of" in spec and not (spec["type"] == "list" and spec.get("class") and not spec.get("ids")
                                          and (slots.get(spec["in_place_of"]) or {}).get("withdraws")):
            problems.append(f"slot {sname}: in_place_of applies to a list slot with a class (ids of other instances) and names a slot of "
                            f"the template with withdraws: true")
        if "alternatives" in spec and (not isinstance(spec["alternatives"], bool) or spec.get("consumes", True) is False
                                       or any(spec.get(k) for k in ("bind", "skolemize", "as_variable", "state_variable"))):
            problems.append(f"slot {sname}: alternatives is true or false, on a refs slot that holds its content and binds nothing")
        if spec.get("bind") and (slots.get(spec["bind"]) or {}).get("type") != "filler":
            problems.append(f"slot {sname}: bind must name a filler slot of the template")
        if spec.get("attaches") and spec["type"] != "filler":
            problems.append(f"slot {sname}: attaches applies to filler slots only")
        if "carries" in spec and not (spec["type"] == "filler" and spec["carries"] is True and not spec.get("attaches")
                                      and any(sp.get("attaches") for sp in slots.values())):
            problems.append(f"slot {sname}: carries: true applies to a filler slot of an attachment template, other than the "
                            f"slot that attaches it (the instance named there is rendered wherever the attachment is)")
        if "as_state" in spec and not (spec["type"] == "filler" and spec["as_state"] is True and not spec.get("attaches")):
            problems.append(f"slot {sname}: as_state: true applies to a filler slot that attaches nothing (a flat predication named there is "
                            f"named as the state of its holding)")
        if "when_empty" in spec:
            u = spec["when_empty"]
            if not (spec["type"] == "filler" and not spec.get("required") and isinstance(u, dict) and set(u) == {"stem", "like"}
                    and isinstance(u["stem"], str) and (slots.get(u["like"]) or {}).get("type") == "filler" and u["like"] != sname):
                problems.append(f"slot {sname}: when_empty applies to an optional filler slot and is {{stem, like}}: the stem of the unknown "
                                f"the program puts there when the text leaves the slot empty, and the filler slot whose kind it shares")
        if "staged_by" in spec and not (spec["type"] == "filler" and (slots.get(spec["staged_by"]) or {}).get("type") == "enum"):
            problems.append(f"slot {sname}: staged_by applies to a filler slot and names an enum slot of the template (the tense of the "
                            f"filler's own clause: with another tense than the instance's the filler is written as a stage)")
        if "through_denial" in spec and not (spec["through_denial"] is True and spec.get("as_variable")):
            problems.append(f"slot {sname}: through_denial: true applies to a refs slot with as_variable: true (the clauses that a denial "
                            f"named there denies are the slot's variable clauses in its place)")
        if "denied_tenses" in spec:
            dt = spec["denied_tenses"]
            if not (spec.get("through_denial") and isinstance(dt, list) and dt and all(isinstance(x, str) and x for x in dt)):
                problems.append(f"slot {sname}: denied_tenses lists tenses, on a slot with through_denial: true (a denied clause that "
                                f"leaves its tense open is written once more in each)")
        if "denial_when" in spec:
            if not spec.get("through_denial"):
                problems.append(f"slot {sname}: denial_when applies to a slot with through_denial: true (the condition under which "
                                f"the slot names a denial)")
            problems += [f"slot {sname}: denial_when: {m}" for m in check_when(str(spec["denial_when"]), slots, t.get("lexicon"))]
        if "state_variable" in spec and not (spec["type"] == "refs" and spec["state_variable"] is True):
            problems.append(f"slot {sname}: state_variable: true applies to refs slots only (the on-demand predications it names bind a state rule)")
        if "narrowed_by" in spec:
            nb = spec["narrowed_by"]
            names = [nb] if isinstance(nb, str) else nb if isinstance(nb, list) else []
            if spec["type"] not in ("lemma", "filler") or not names \
                    or any((slots.get(n) or {}).get("type") != "list" and not (slots.get(n) or {}).get("restriction_head") for n in names):
                problems.append(f"slot {sname}: narrowed_by applies to a lemma or a filler slot and names one or more list slots of the template "
                                f"(or a filler slot with restriction_head: a phrase's noun)")
        if "restriction_head" in spec and not (spec["type"] == "filler" and not spec.get("attaches")
                                               and (slots.get(spec["restriction_head"]) or {}).get("type") == "enum"):
            problems.append(f"slot {sname}: restriction_head applies to a filler slot that attaches nothing and names an enum slot of the template "
                            f"(the noun of a phrase that narrows a class, and the slot that holds the phrase's head)")
        if "stands_alone" in spec:
            nb = spec.get("narrowed_by")
            nb = [nb] if isinstance(nb, str) else nb if isinstance(nb, list) else []
            sa = spec["stands_alone"]
            if not isinstance(sa, list) or not sa or any(n not in nb for n in sa):
                problems.append(f"slot {sname}: stands_alone names narrowers of narrowed_by that may be filled while the slot is empty")
        if "only_when" in spec:
            problems += [f"slot {sname}: only_when: {m}" for m in check_when(str(spec["only_when"]), slots, t.get("lexicon"))]
        if "restriction" in spec and (spec["type"] != "list" or spec["restriction"] not in ("Mod", "Member")):
            problems.append(f"slot {sname}: restriction applies to list slots and is Mod (a noun before a noun) or Member (an adjective)")
        if "ids" in spec and (spec["type"] != "list" or not isinstance(spec["ids"], list) or not spec["ids"]
                              or not all(isinstance(x, str) for x in spec["ids"])):
            problems.append(f"slot {sname}: ids applies to list slots and lists the templates whose instances an element may name")
        if "verbatim" in spec and not (spec["verbatim"] is True and (spec["type"] == "string"
                                                                     or (spec["type"] == "list" and spec.get("class") == "String"))):
            problems.append(f"slot {sname}: verbatim: true applies to a string slot or a list of strings (each value is checked against the text)")
        if "participant" in spec and not ((spec["type"] == "filler" and spec["participant"] is False)
                                          or (spec["type"] == "refs" and spec["participant"] is True)):
            problems.append(f"slot {sname}: participant: false applies to filler slots, participant: true to refs slots (a clause standing as the participant)")
    for key in ("one_of", "any_of", "at_most_one"):
        for i, group in enumerate(t.get(key) or []):
            if not isinstance(group, list) or len(group) < 2 or any(g not in slots for g in group):
                problems.append(f"{key}[{i}]: must list two or more slots of the template")
    for s in t.get("presupposed") or []:
        if s not in slots:
            problems.append(f"presupposed: {s!r} is not a slot")
    if "made_of" in t and not (t.get("family") == "referent" and (slots.get(t["made_of"]) or {}).get("type") == "list"
                               and (slots.get(t["made_of"]) or {}).get("ids")):
        problems.append("made_of: names a list slot with ids of a referent template (the referent is nothing but the instances "
                        "that slot names: presupposed when they all are, placed where they are)")
    truth = t.get("truth")
    if truth is not None:
        if isinstance(truth, dict) and "inherit" in truth:
            if set(truth) != {"inherit"} or (slots.get(truth["inherit"]) or {}).get("type") != "refs":
                problems.append("truth: inherit must name a refs slot of the template and stand alone")
        elif not isinstance(truth, dict) or not ({"strength", "confidence"} & set(truth)):
            problems.append("truth: needs strength and/or confidence clause lists")
        else:
            for key in ("strength", "confidence"):
                clauses = truth.get(key, [])
                for c in clauses if isinstance(clauses, list) else [clauses]:
                    if isinstance(c, (int, float)):
                        continue
                    if not isinstance(c, dict) or "slot" not in c or not isinstance(c.get("values"), dict):
                        problems.append(f"truth.{key}: a clause is a number or {{slot, values}} (optionally from)")
                    elif c.get("from"):
                        if (slots.get(c["from"]) or {}).get("type") != "refs":
                            problems.append(f"truth.{key}: from must name a refs slot")
                    elif c["slot"] not in slots:
                        problems.append(f"truth.{key}: {c['slot']!r} is not a slot")
    lexicon = t.get("lexicon") or {}
    if not isinstance(lexicon, dict) or not all(
            re.fullmatch(r"[a-z_]+", str(k)) and isinstance(v, list) and v and all(isinstance(x, str) and re.fullmatch(r"[a-z_]+", x) for x in v)
            for k, v in lexicon.items()):
        problems.append("lexicon: must map names to non-empty lists of lowercase words")
        lexicon = {}
    mints = t.get("mints") or {}
    for i, e in enumerate(t.get("emits") or []):
        atom = e.get("atom") if isinstance(e, dict) else None
        if not atom:
            problems.append(f"emits[{i}]: no atom")
            continue
        if "@id" in atom and not mints:
            problems.append(f"emits[{i}]: uses @id but the template mints nothing")
        for ph in placeholders(atom):
            if ph not in slots:
                problems.append(f"emits[{i}]: placeholder {{{ph}}} is not a slot")
        for key in ("if_filled", "each"):
            if key in e and e[key] not in slots:
                problems.append(f"emits[{i}]: {key} names unknown slot {e[key]}")
        for key in ("if_stative", "unless_stative"):
            if key in e and (slots.get(e[key]) or {}).get("type") != "refs":
                problems.append(f"emits[{i}]: {key} must name a refs slot of the template")
        if "when" in e:
            problems += [f"emits[{i}]: {m}" for m in check_when(e["when"], slots, lexicon)]
        if "project" in e and not isinstance(e["project"], bool):
            problems.append(f"emits[{i}]: project must be true or false")
        if "resolves" in e:                                # a link that is the resolution of a slot holding a word (a measure's unit)
            by = ((e["truth"].get("strength") or [None])[0]) if isinstance(e.get("truth"), dict) else None
            if e["resolves"] not in slots or e.get("project") is not True or e.get("if_filled") not in slots \
                    or not (isinstance(by, dict) and by.get("slot") in slots and isinstance(by.get("values"), dict)):
                problems.append(f"emits[{i}]: resolves names a slot of the template, on a projected shape with if_filled and a "
                                f"truth whose strength a slot gives")
        if "if_minted" in e and (not isinstance(e["if_minted"], bool) or not mints):
            problems.append(f"emits[{i}]: if_minted must be true or false, on a template that mints")
        if "state" in e and (not isinstance(e["state"], bool) or not mints.get("on_demand")):
            problems.append(f"emits[{i}]: state must be true or false, on a template that mints on demand")
        if "states" in e and not isinstance(e["states"], bool):
            problems.append(f"emits[{i}]: states must be true or false")
        if "within" in e and (slots.get(e["within"]) or {}).get("type") != "refs":
            problems.append(f"emits[{i}]: within must name a refs slot of the template")
        if "stv" in e and not (isinstance(e["stv"], list) and len(e["stv"]) == 2 and all(isinstance(x, (int, float)) for x in e["stv"])):
            problems.append(f"emits[{i}]: stv must be [strength, confidence]")
        if "declare" in e and not (isinstance(e["declare"], dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in e["declare"].items())):
            problems.append(f"emits[{i}]: declare must map symbols to classes")
        if "if_narrowed" in e and (e["if_narrowed"] not in (True, False, "defined", "opaque") or not t.get("narrowing")):
            problems.append(f"emits[{i}]: if_narrowed must be true, defined or opaque, on a template with a narrowing")
        if ("|narrowed}" in atom or "|narrowing}" in atom) and not t.get("narrowing"):
            problems.append(f"emits[{i}]: a narrowed placeholder needs the template's narrowing")
        for m in _PLACEHOLDER.finditer(atom):
            if m.group(2) == "mod" and not (slots.get(m.group(1)) or {}).get("narrowed_by"):
                problems.append(f"emits[{i}]: {{{m.group(1)}|mod}} needs the slot's narrowed_by")
            if m.group(2) == "opt" and (slots.get(m.group(1)) or {}).get("required"):
                problems.append(f"emits[{i}]: {{{m.group(1)}|opt}} on a required slot")
            if m.group(2) in ("shared", "apart") and not (slots.get(m.group(1)) or {}).get("alternatives"):
                problems.append(f"emits[{i}]: {{{m.group(1)}|{m.group(2)}}} needs the slot's alternatives: true")
            if m.group(2) == "shared" and e.get("each") != m.group(1):
                problems.append(f"emits[{i}]: {{{m.group(1)}|shared}} is one statement per shared atom: it needs each: {m.group(1)}")
            if m.group(2) == "apart" and e.get("each") == m.group(1):
                problems.append(f"emits[{i}]: {{{m.group(1)}|apart}} is every alternative in one term: not under each: {m.group(1)}")
        for key in ("with_head", "mod_each"):
            if key in e and "{" + str(e[key]) + "|mod}" not in atom:
                problems.append(f"emits[{i}]: {key} must name a slot the atom renders as {{slot|mod}}")
        if "top_level" in e and not isinstance(e["top_level"], bool):
            problems.append(f"emits[{i}]: top_level must be true or false")
    period = t.get("period")
    if period is not None and not (isinstance(period, dict) and all(k in slots and isinstance(v, str) for k, v in period.items())):
        problems.append("period: a map of the template's slots to the heads that name the period they hold")
    narrowing = t.get("narrowing")
    if narrowing is not None:
        if not isinstance(narrowing, dict) or set(narrowing) - {"class", "scale", "subject", "props", "within", "predicated"}:
            problems.append("narrowing: a map of class, scale, subject, props, within and predicated to slot names")
        else:
            for key, sname in narrowing.items():
                if sname not in slots:
                    problems.append(f"narrowing: {key} names unknown slot {sname}")
    for section in ("shown", "held_out"):
        for j, ex in enumerate((t.get("examples") or {}).get(section) or []):
            if ex.get("category") not in CATEGORIES:
                problems.append(f"examples.{section}[{j}]: unknown category {ex.get('category')!r}")
            if ex.get("context") is not None:                # read after earlier sentences: the sentence-by-sentence mode
                if section != "held_out":
                    problems.append(f"examples.{section}[{j}]: a case with a context is held out (the prompt shows no context)")
                if not (isinstance(ex["context"], list) and ex["context"] and all(
                        isinstance(c, dict) and c.get("text") and isinstance(c.get("instances"), list) for c in ex["context"])):
                    problems.append(f"examples.{section}[{j}]: context must be a list of {{text, instances}} (the earlier sentences)")
            if ex.get("category") == "abstain":
                if not isinstance(ex.get("expected"), dict) or not ex["expected"].get("abstain"):
                    problems.append(f"examples.{section}[{j}]: an abstain example needs expected: {{abstain: true, …}}")
            elif not ex.get("instances"):
                problems.append(f"examples.{section}[{j}]: no instances")
            else:
                for r in ex["instances"]:
                    if not isinstance(r, dict):
                        continue
                    sp = r.get("span")
                    if sp is None:
                        if section == "shown":
                            problems.append(f"examples.{section}[{j}]: instance {r.get('id')} has no span (a shown instance demonstrates the field)")
                        continue
                    parts = sp if isinstance(sp, list) else [sp]
                    if not parts or not all(isinstance(p, str) and p.strip() for p in parts):
                        problems.append(f"examples.{section}[{j}]: instance {r.get('id')}: span must be a non-empty string or a list of them")
                    elif not all(span_in_text(p, ex.get("text") or "") for p in parts):
                        problems.append(f"examples.{section}[{j}]: instance {r.get('id')}: span {sp!r} is not verbatim in the text")
    return problems


def _enum_values(slots: dict) -> set[str]:
    out = set()
    for spec in slots.values():
        if isinstance(spec, dict) and spec.get("type") == "enum":
            out.update(str(v) for v in spec.get("values") or [])
    return out


def load(directory: str = CATALOG_DIR, strict: bool = True) -> dict:
    """Load every template file; raise CatalogError listing all problems when strict."""
    catalog: dict = {}
    problems: list[str] = []
    for path in sorted(glob.glob(os.path.join(directory, "*.yaml"))):
        if os.path.basename(path).startswith("_"):
            continue                                   # shared files, not templates
        with open(path, encoding="utf-8") as fh:
            t = load_yaml(fh)
        for p in check_template(t, path):
            problems.append(f"{os.path.basename(path)}: {p}")
        catalog[t.get("id")] = t
    if problems and strict:
        raise CatalogError("\n".join(problems))
    return catalog


def load_general(directory: str = CATALOG_DIR) -> dict:
    """The shared prompt text (``_general.yaml``): intro, output contract, identifiers, lemmas,
    unmapped spans, the global gap codes, the abstain rule."""
    with open(os.path.join(directory, "_general.yaml"), encoding="utf-8") as fh:
        return load_yaml(fh)
