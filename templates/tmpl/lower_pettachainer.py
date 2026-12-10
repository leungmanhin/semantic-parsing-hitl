"""LOWERING FOR PETTACHAINER: the emitter's records → that engine's syntax.

The emitter (``tmpl.emit``) decides WHAT a parse states. Each statement is a RECORD — its label, its term (a tree
of heads, symbols, ``$`` variables, numbers and string literals), its truth value as numbers, and the template and
the instance that produced it — and the symbols' types are DATA (symbol → classes; a skolem function's stem, arity
and classes). This module decides HOW they are written for PeTTaChainer (the term syntax itself, shared with the
other lowerings, and the emitter's own notation are ``tmpl.lower``). One target, NAMED IN EVERY CALL: a call without
one is refused — it used to write the text of the engine line this repository ran before, which is retired (its
target name, ``pettachainer``, is refused too), and that text is now the notation's:

    pettachainer-master   upstream PeTTaChainer master, a parse's statements only, written as the notation writes
                          them — a statement ``(: <label> <term> (STV <strength> <confidence>))``, a symbol's type
                          ``(: <symbol> <Type>)``, a skolem function's ``(: <stem> (-> Atom … <Type>))``, terms as
                          MeTTa s-expressions — but for what follows. That engine takes a class as ONE
                          SYMBOL: it refuses a narrowed class under ``Member`` or ``Inheritance`` and a unary
                          ``(Member a)`` anywhere. So every ground narrowed class ``(Narrow N R)`` is written as one
                          class symbol (``class_symbol``: ``(Narrow report (Mod progress))`` → ``report__mod_progress``)
                          wherever it stands, and what the term said is kept beside the statements as DEFINITIONS, each
                          a statement of its own at the definitional truth value:

                              (: kind__<symbol> (Inheritance <symbol> N) (STV 1.0 0.99))      a kind of its noun
                              (: by_<k>__<symbol> (NarrowBy <symbol> <restriction>) (STV 1.0 0.99))   one per restriction

                          The restriction is the emitter's own term — ``(Mod progress)``, ``(Possession sk_town_1)``,
                          ``(Relation wife sk_berry_1)`` — except an adjective's unary ``(Member yellow)``, written
                          ``(Is yellow)``. A class is a kind of its noun by the catalog's own reading of a narrowed
                          class (a harbour pilot is a pilot), which the emitter states of each individual; upstream
                          reads ``Inheritance`` as that rule, so the noun's membership also follows from the narrowed
                          one. A narrowed class with a rule's variable inside it has no one symbol: it is left as
                          written and listed under ``kept`` (upstream refuses it under ``Member``). A QUERY is lowered
                          the same way; a narrowed class with a variable inside a query is asked through the
                          definitions instead (``query``). Two atoms of one role on one event or state, one
                          with a stated filler and one with a variable — "who is Yusra married to": ``(Bearer $s
                          sk_yusra_1) (Bearer $s $who)`` — are two atoms; that engine lets both conjuncts of a
                          query bind to one stored atom and answers Yusra herself first, so the query says that the
                          two differ: ``(Compute != (sk_yusra_1 $who) -> true)``. A RULE THE TEXT STATES — an
                          ``Implication`` record: a generic, a conditional, a per-member rule — is written with an
                          explicit conditional truth value, ``(CTV (STV s c) (STV 0.0 0.001))``, as the background
                          rules are (``tmpl.rules``): given the emitter's plain ``(STV s c)`` that engine estimates
                          the rule's negative branch itself, and a question that asks the rule's conclusion
                          TOGETHER WITH a stored fact then gets no answer ("Badgers sleep." with a badger stated:
                          the sleeping asked beside the badger's class), where the conditional form answers at the
                          rule's value; asked alone the conclusion reads the same in both. A ROLE WHOSE FILLER
                          IS A CLAUSE — the Theme of a continuation, "The mill remained closed": ``(Theme sk_remain_1
                          (Past (Member sk_mill_1 closed)))`` — is stated a second time under the role's CLAUSE HEAD,
                          ``(: clause__<label> (ThemeClause sk_remain_1 (Past (Member sk_mill_1 closed))) (STV s c))``,
                          directly after its statement and at its truth value (``clause_heads``: the roles and their
                          heads, from the rules file). The rule that derives the clause reads that head there: that
                          engine runs such a rule only once the head binding the clause is declared specializing, and
                          a declared head is read from the stored statements alone by EVERY rule — declared, the role
                          itself would stop two rules of a text from chaining through an object (``tmpl.rules``). The
                          ``clause__`` statement goes with its statement: a consumer that withdraws a superseded
                          statement withdraws it too. THE ASKED WORD OF A SEALED QUESTION — in the
                          notation a variable that the term binds, ``(Theme sk_ask_1 (Question $who P))`` — is written
                          as a SYMBOL, ``asked__who``, there and where the answer goes inside P (``_asked``): that
                          engine binds a variable in a rule only — it refuses one in a stored fact, and one inside a
                          rule would be the rule's own. The symbol belongs to its text as a witness does: a consumer
                          that keeps two texts' witnesses apart names it too, under the variable's name
                          (``symbols={"$who": …}``). A QUERY keeps the variable, which finds the stored symbol.
                          NOT lowered here: the background
                          rules (``tmpl.rules`` writes them for this target) and a band in a question — a later step
                          of the same kind, never a branch inside the emitter: the representation stays the
                          emitter's, the spelling is the target's.

A CONSUMER'S OWN NAMES. The emitter's symbols belong to one text (``sk_brackenford_1``): whether two texts' Brackenfords
are one individual is the consumer's decision, never a matter of spelling here. A consumer that has made it — one symbol
for a name across its texts, a suffix that keeps two texts' witnesses apart — passes its names as ``symbols`` (symbol →
symbol). They are applied to the records BEFORE anything is written, so a class narrowed by a renamed individual is
named after the consumer's symbol: with ``{"sk_brackenford_1": "brackenford"}``, ``(Narrow report (Mod
sk_brackenford_1))`` is the class ``report__mod_brackenford``, the same in every text, and its definition reads
``(NarrowBy report__mod_brackenford (Mod brackenford))``. Renaming the symbols in the lowered TEXT instead cannot reach
inside a class symbol. A string literal and a number are no symbols and are never renamed.

WHAT UPSTREAM MASTER IS TOLD BEFORE IT LOADS A STATEMENT. That engine answers a question that nothing derives with a
prior of low confidence, and reads a rule backwards as weak evidence (a kind-of definition included: a cat as a farm
cat), unless the predicate asked for was declared positive-only (its ``set_positive_only_predicate``) BEFORE the
statements about it were loaded — declared afterwards it changes nothing. Two lists: ``predicates(target)``, once for
a knowledge base — every head of the substrate that states something of its arguments, and the classes the background
rules themselves state (a kinship word's gender, the relations the kinship rules build) —, and the ``predicates`` of
each lowered text — its class symbols, which are predicates on that engine (``(Member x report)`` is ``(report x)``) —,
before that text's statements — and, for a parse made in the improvise mode, the HEADS ITS OWN TEMPLATES COINED
(``heads`` of the emitter's result as the validator returns it, ``lower(result, target)``: such a head states something
of its arguments like any other, and no list of the knowledge base can name it). With both declared, a question nothing derives gets no answer, and what the background
rules derive keeps the values the rules state (``tmpl.rules``, the same target). A third list, ``specializing(target)``:
the heads that engine must be told are SPECIALIZING, in a logic-config file, before anything is loaded — without it
the rules over a sealed clause use a question's step budget up (``tmpl.rules``; ``tmpl.answers.chainer`` builds an
engine with all three).

    lower(emitted, target, symbols=None)   -> {"statements": [...], "declarations": [...], "definitions": [each once,
                                   in order of first use], "classes": {symbol → the class term as written}, "kept":
                                   [...], "predicates": [the text's class symbols, and the heads it coined]}
    statement(record, target, symbols=None)   -> one statement's text
    class_symbol(term)          -> the one symbol of a ground narrowed class
    predicates(target)          -> the predicates a consumer declares positive-only for a knowledge base; a lowered
                                   text's own are ``lower(...)["predicates"]``
    specializing(target)        -> the heads a consumer declares specializing, from the rules file
    declarations(types, functions, target)
    query(pattern, target, symbols=None)   -> one query's text, ``(: $prf <pattern> $tv)``: the proof and the truth
                                   value left open (a question asks for both)
    question(asked, target, symbols=None)  -> a question (``tmpl.query.ask``) → {"queries": [one per reading],
                                   "definitions": [the statements its readings need beside the knowledge base]}
"""
from __future__ import annotations

import hashlib
import json
import os
import re

from .lower import SUBSTRATE, Str, declarations as _declarations, fmt_num, render

MASTER = "pettachainer-master"
TARGETS = (MASTER,)
RETIRED = ("pettachainer",)          # the engine line this repository ran before: named, so that its caller is told
#: the background rules as generated for upstream master (``tmpl.rules``): its header lists what a consumer declares
MASTER_RULES = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "generated", "seeded_rules.pettachainer-master.metta")
SPECIALIZING_LINE = ";; specializing-predicates:"
CLASSES_LINE = ";; rule-classes:"
CLAUSE_HEADS_LINE = ";; clause-heads:"
#: The substrate kinds whose heads state something of their arguments (``predicates``): not the logical links (And,
#: Implication, Member …), the computations, the term constructors or the transport wrapper.
PREDICATE_KINDS = ("role", "relation", "temporal", "measure", "discourse", "scope", "lexicon", "particle",
                   "surface-record", "state", "derived")
DEFINITION_TRUTH = (1.0, 0.99)       # what a class term means: the substrate's dial for a definitional statement
#: upstream master: the no-information branch of a rule a text states, as tmpl.rules writes the background rules'
MASTER_RULE_BRANCH = "(STV 0.0 0.001)"
_PLAIN = re.compile(r"[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*")
_SYMBOL = re.compile(r"[^\s()\"$;][^\s()\";]*")      # what a consumer may name a symbol: one token, no variable


def _check(target: str | None):
    if target is None:
        raise ValueError(f"name the target: {MASTER!r} — a call without one used to write the text of the engine line this "
                         "repository ran before, now retired; the emitter's own text is tmpl.lower (statement, notation, query)")
    if target in RETIRED:
        raise ValueError(f"no lowering for target {target!r}: that engine line is retired (known: {', '.join(TARGETS)}; "
                         "the emitter's own notation is tmpl.lower)")
    if target not in TARGETS:
        raise ValueError(f"no lowering for target {target!r} (known: {', '.join(TARGETS)})")


def _header(line: str, rules: str) -> list[str]:
    """The names one header line of the generated rules file lists."""
    with open(rules, encoding="utf-8") as fh:
        for ln in fh:
            if ln.startswith(line):
                return ln[len(line):].split()
            if ln.startswith("(: "):
                break
    raise ValueError(f"{rules}: no line {line!r} in its header (regenerate it: python -m tmpl.rules)")


def predicates(target: str | None = None, path: str = SUBSTRATE, rules: str = MASTER_RULES) -> list[str]:
    """The predicates a consumer declares positive-only for a knowledge base before it loads anything: for upstream
    master (``h.set_positive_only_predicate(name)`` for each) every head of the substrate that states something of
    its arguments — the roles, the relations, the time and measure heads, the discourse and scope heads, the lexicon,
    the surface records —, the coreference link, the unit link (``ImpliedUnit``), the two heads of a class's
    definitions (``NarrowBy``, ``Is``), the clause heads (``clause_heads``), and the classes the background rules
    themselves state (read from the header of the generated rules file, ``rules``: a class is a predicate on that
    engine, and these are the ones no text need mention).
    Left out: negation and the other logical links (``Member`` and
    ``Inheritance`` are no predicates on that engine at all: there the class symbol is the predicate — each text's
    class symbols are the ``predicates`` of its lowering), the computations and the term constructors."""
    _check(target)
    with open(path, encoding="utf-8") as fh:
        heads = json.load(fh)["heads"]
    names = {h for h, e in heads.items() if (e.get("kind") in PREDICATE_KINDS and h != "Not") or h in ("Coref", "ImpliedUnit")}
    names |= {"NarrowBy", "Is"}                          # the two heads the definitions of a class are written with
    return sorted(names | set(_header(CLASSES_LINE, rules)) | set(clause_heads(target, rules).values()))


def specializing(target: str | None = None, rules: str = MASTER_RULES) -> list[str]:
    """The heads a consumer on upstream master declares SPECIALIZING before it loads anything — in a logic-config file
    of its own, the engine's ``pln.metta`` followed by one ``!(set-specializing-predicate Head)`` line a head, passed
    as ``PeTTaChainer(logic_config=path)`` (the module doc; ``tmpl.answers.chainer``). Read from the header of the
    generated rules file."""
    _check(target)
    return _header(SPECIALIZING_LINE, rules)


def clause_heads(target: str | None = None, rules: str = MASTER_RULES) -> dict:
    """Role → the head under which upstream master is ALSO told a clause filler of that role (the module doc:
    ``{"Theme": "ThemeClause"}``), read from the header of the generated rules file."""
    _check(target)
    return dict(item.split("=", 1) for item in _header(CLAUSE_HEADS_LINE, rules))


def _clause_filler(term, heads: dict) -> bool:
    """Whether the term is an atom of one of the roles of ``heads`` whose filler is a CLAUSE: a term under a
    statement's head (And, Past, Member, LocatedIn, …) — not a symbol, and not a term that names an individual
    (``(sk_tail sk_dog_1)``)."""
    return (isinstance(term, list) and len(term) == 3 and term[0] in heads and isinstance(term[2], list)
            and bool(term[2]) and isinstance(term[2][0], str) and term[2][0][:1].isupper())


# ------------------------------------------------------------------ a consumer's own names for the symbols

def _resolved(term, symbols: dict):
    """The term under the consumer's names: each symbol leaf the mapping holds is replaced, a skolem function's stem
    included; a string literal and a number are no symbols."""
    if isinstance(term, list):
        return [_resolved(x, symbols) for x in term]
    if isinstance(term, str) and not isinstance(term, Str):
        return symbols.get(term, term)
    return term


def _check_symbols(symbols: dict | None) -> dict:
    for old, new in (symbols or {}).items():
        if not (isinstance(new, str) and not isinstance(new, Str) and _SYMBOL.fullmatch(new)):
            raise ValueError(f"symbols: {old!r} → {new!r} is no symbol (one token, no variable, no quotes or brackets)")
    return symbols or {}


def _named(emitted: dict, symbols: dict | None) -> dict:
    """An emitter result under the consumer's names for its symbols: the records' terms, the typed symbols (two
    symbols given one name share their classes) and the skolem functions' stems."""
    symbols = _check_symbols(symbols)
    if not symbols:
        return emitted
    types: dict = {}
    for sym, classes in emitted["types"].items():
        have = types.setdefault(symbols.get(sym, sym), [])
        have.extend(c for c in classes if c not in have)
    return {**emitted,
            "records": [{**r, "term": _resolved(r["term"], symbols)} for r in emitted["records"]],
            "types": types,
            "functions": [{**f, "stem": symbols.get(f["stem"], f["stem"])} for f in emitted["functions"]]}


# ------------------------------------------------------------------ upstream master: a class is one symbol

def _symbols(term):
    """The symbol leaves of a term (heads included), string literals and numbers left out."""
    if isinstance(term, list):
        for x in term:
            yield from _symbols(x)
    elif isinstance(term, str) and not isinstance(term, Str):
        yield term


def restrictions(restriction) -> list:
    """The restrictions of a narrowed class ``(Narrow N R)`` — R itself, or the parts of ``(And R1 R2 …)`` — in their
    canonical order: sorted by their text. The emitter writes them so already; under a consumer's own names
    (``symbols``) the order is taken again, since ``brackenford`` does not sort where ``sk_brackenford_1`` did."""
    parts = list(restriction[1:]) if isinstance(restriction, list) and restriction and restriction[0] == "And" else [restriction]
    return sorted(parts, key=render)


def _hash(term) -> str:
    return hashlib.md5(render(term).encode("utf-8")).hexdigest()[:8]


def class_symbol(term) -> str:
    """The one symbol that stands for a ground narrowed class ``(Narrow N R)`` on upstream master: the class's noun,
    then each restriction as its head and its word, joined by double underscores::

        (Narrow report (Mod progress))                  ->  report__mod_progress
        (Narrow bike (Member yellow))                   ->  bike__member_yellow
        (Narrow report (And (Mod hive) (Mod progress))) ->  report__mod_hive__mod_progress
        (Narrow wife (Relation wife sk_berry_1))        ->  sk_wife__relation_<hash>

    The restrictions come in a CANONICAL order: sorted by their text — an adjective's ``(Member …)`` before a noun's
    ``(Mod …)``, each alphabetical — whatever order the words had in the sentence and whatever the individuals in
    them are called, so one class has one symbol. A restriction that is more than a head and one plain symbol is named by
    its head and a hash of its text: the definitions beside the statements say what it is. A class that names an
    individual of its text (``(Mod sk_pc3_1)``) belongs to that text: its symbol starts with ``sk_``, as every symbol
    the emitter mints for a text does, so that whatever keeps the symbols of two texts apart keeps the two classes
    apart; under a consumer's own name for that individual (``symbols``) the class is named after it instead. The
    same term always gets the same symbol, and no lemma is spelled with a double underscore, so a class never collides
    with a word."""
    noun, parts = term[1], []
    parts.append(noun if isinstance(noun, str) and _PLAIN.fullmatch(noun) else "class_" + _hash(noun))
    for r in restrictions(term[2]):
        head = r[0].lower() if isinstance(r, list) and r and isinstance(r[0], str) and r[0].isalnum() else "by"
        if isinstance(r, list) and len(r) == 2 and isinstance(r[1], str) and not isinstance(r[1], Str) and _PLAIN.fullmatch(r[1]):
            parts.append(f"{head}_{r[1]}")
        else:
            parts.append(f"{head}_{_hash(r)}")
    name = "__".join(parts)
    return "sk_" + name if any(x.startswith("sk_") for x in _symbols(term)) else name


class _Classes:
    """The narrowed classes met while lowering for upstream master: the ground ones under their one symbol."""

    def __init__(self):
        self.terms: dict[str, list] = {}       # symbol -> the class term as the emitter wrote it
        self.lowered: dict[str, list] = {}     # symbol -> the same term, the classes inside it already symbols
        self.kept: list[str] = []              # narrowed classes left as written: a rule's variable inside

    def term(self, term):
        """The term with every ground narrowed class replaced by its symbol, the innermost first."""
        if not isinstance(term, list):
            return term
        low = [self.term(x) for x in term]
        if not (low and low[0] == "Narrow" and len(low) == 3):
            return low
        if any(x.startswith("$") for x in _symbols(low)):
            text = render(term)
            if text not in self.kept:
                self.kept.append(text)
            return low
        sym = class_symbol(low)
        self.terms.setdefault(sym, term)
        self.lowered.setdefault(sym, low)
        return sym


def _unary_member(term):
    """An adjective's restriction ``(Member a)`` as ``(Is a)``: upstream reads every ``Member`` as two-place."""
    if not isinstance(term, list):
        return term
    if len(term) == 2 and term[0] == "Member":
        return ["Is", _unary_member(term[1])]
    return [_unary_member(x) for x in term]


def _definitions(classes: _Classes) -> list[dict]:
    """What the interned classes' terms said, as statement records (the module doc)."""
    out = []
    for sym, low in classes.lowered.items():
        if isinstance(low[1], str) and not isinstance(low[1], Str):
            out.append({"name": f"kind__{sym}", "term": ["Inheritance", sym, low[1]], "truth": list(DEFINITION_TRUTH),
                        "owner": "lowering", "inst": None})
        for k, r in enumerate(restrictions(low[2]), 1):
            out.append({"name": f"by_{k}__{sym}", "term": ["NarrowBy", sym, _unary_member(r)],
                        "truth": list(DEFINITION_TRUTH), "owner": "lowering", "inst": None})
    return out


def _asked(term, names: dict | None = None):
    """A statement's term with the asked word of every sealed question written as a symbol (the module doc):
    ``(Question $who P)`` → ``(Question asked__who P')``, P' with ``asked__who`` where P has ``$who``. A variable that
    no question binds — a rule's — is left as it is."""
    if isinstance(term, list):
        if len(term) == 3 and term[0] == "Question" and isinstance(term[1], str) and not isinstance(term[1], Str) \
                and term[1].startswith("$"):
            names = {**(names or {}), term[1]: "asked__" + term[1][1:]}
        return [_asked(x, names) for x in term]
    if names and isinstance(term, str) and not isinstance(term, Str):
        return names.get(term, term)
    return term


def _text(name: str, term, truth) -> str:
    s, c = truth
    tv = f"(STV {fmt_num(s)} {fmt_num(c)})"
    if isinstance(term, list) and term[:1] == ["Implication"]:
        tv = f"(CTV {tv} {MASTER_RULE_BRANCH})"            # a rule the text states: the explicit conditional (the module doc)
    return f"(: {name} {render(term)} {tv})"


def statement(record: dict, target: str | None = None, symbols: dict | None = None) -> str:
    """One statement record ``{"name", "term", "truth": [strength, confidence], …}`` in the target's syntax (the
    narrowed classes as symbols; their definitions come with ``lower``), under the consumer's names for its symbols
    when given."""
    _check(target)
    term = _Classes().term(_asked(_resolved(record["term"], _check_symbols(symbols))))
    return _text(record["name"], term, record["truth"])


def declarations(types: dict, functions: list, target: str | None = None) -> list[str]:
    """The type declarations of a parse's symbols (``types``: symbol → classes, in the order given) and of its
    skolem functions (``functions``: ``{"stem", "arity", "classes"}``), in the target's syntax: the notation's."""
    _check(target)
    return _declarations(types, functions)


def lower(emitted: dict, target: str | None = None, symbols: dict | None = None) -> dict:
    """An emitter result (``records``, ``types``, ``functions``) in the target's syntax, under the consumer's names
    for its symbols when ``symbols`` is given (applied first: the module doc). Beside the statements and the
    declarations the result holds ``definitions`` — the side facts of the narrowed classes, each once, to be loaded
    with the statements (a class that several texts use states the same definition in each) — ``classes`` (symbol →
    the class term as written), ``kept`` (the narrowed classes left as written) and ``predicates`` (the text's class
    symbols and — when ``emitted`` says them under ``heads``, as the validator's result and a sentence's record do
    for a parse made in the improvise mode — the heads its own templates coined, to be declared positive-only before
    its statements are loaded: the module doc); and a role statement whose filler is a clause is followed by its
    ``clause__`` statement (the module doc). When ``emitted`` says ``marks`` (``tmpl.marks``: an improvise parse's
    notes and own templates by statement, as the validator's result and a sentence's record hold them) the result
    hands them on under ``marks`` for the statements it writes, by their names — a ``clause__`` statement has those
    of its role statement; the side facts of a narrowed class (``definitions``) have none: they define a class symbol
    that a marked statement uses."""
    _check(target)
    own_heads = set(emitted.get("heads") or ())           # the heads a reply's own templates coined (tmpl.imagine)
    marked = emitted.get("marks")                         # that mode's marks by statement, when the caller hands them on
    emitted = _named(emitted, symbols)
    classes = _Classes()
    heads = clause_heads(target)
    statements, marks = [], {}
    for r in emitted["records"]:
        term = classes.term(_asked(r["term"]))
        statements.append(_text(r["name"], term, r["truth"]))
        if marked and r["name"] in marked:
            marks[r["name"]] = marked[r["name"]]
        if _clause_filler(term, heads):                     # the role's clause, under its clause head as well
            statements.append(_text(f"clause__{r['name']}", [heads[term[0]], term[1], term[2]], r["truth"]))
            if marked and r["name"] in marked:
                marks[f"clause__{r['name']}"] = marked[r["name"]]
    types = dict(emitted["types"])
    for sym in classes.terms:
        types.setdefault(sym, ["Class"])
    return {**({"marks": marks} if marked is not None else {}),
            "statements": statements,
            "definitions": [_text(d["name"], d["term"], d["truth"]) for d in _definitions(classes)],
            "declarations": declarations(types, emitted["functions"], target),
            "classes": {sym: render(term) for sym, term in classes.terms.items()},
            "kept": list(classes.kept),
            "predicates": sorted({sym for sym, kinds in types.items() if "Class" in kinds} | own_heads)}


def _through_definitions(term, taken: set, conjuncts: list):
    """A narrowed class with a variable inside (``(Narrow report (Mod $m))``) cannot be one symbol: in a query it
    becomes a class variable, asked through the definitions — a kind of the noun, narrowed by each restriction."""
    if not isinstance(term, list):
        return term
    low = [_through_definitions(x, taken, conjuncts) for x in term]
    if not (low and low[0] == "Narrow" and len(low) == 3):
        return low
    k = 1
    while f"$class_{k}" in taken:
        k += 1
    var = f"$class_{k}"
    taken.add(var)
    conjuncts.append(["Inheritance", var, low[1]])
    conjuncts.extend(["NarrowBy", var, _unary_member(r)] for r in restrictions(low[2]))
    return var


def _roles(path: str = SUBSTRATE) -> set:
    with open(path, encoding="utf-8") as fh:
        return {h for h, e in json.load(fh)["heads"].items() if e.get("kind") == "role"}


def _someone_else(pattern, roles: set) -> list:
    """The guards a conjunction needs on upstream master: for two atoms of one role on one event or state that differ
    in their filler alone, one a stated symbol and one a variable, ``(Compute != (<symbol> <variable>) -> true)``."""
    if not (isinstance(pattern, list) and pattern and pattern[0] == "And"):
        return []
    atoms = [c for c in pattern[1:] if isinstance(c, list) and len(c) == 3 and c[0] in roles
             and all(isinstance(x, str) for x in c[1:])]
    out = []
    for i, a in enumerate(atoms):
        for b in atoms[i + 1:]:
            if a[0] != b[0] or a[1] != b[1] or a[2] == b[2]:
                continue
            x, y = a[2], b[2]
            if x.startswith("$") == y.startswith("$") or isinstance(x, Str) or isinstance(y, Str):
                continue                                   # two stated fillers need no guard; two variables get none
            guard = ["Compute", "!=", [y, x] if x.startswith("$") else [x, y], "->", "true"]
            if guard not in out and guard not in pattern[1:]:   # said once, and not again where the question says it itself
                out.append(guard)
    return out


def query(pattern, target: str | None = None, symbols: dict | None = None) -> str:
    """A query pattern (a term with ``$`` variables) in the target's syntax: the proof and the truth value open. A
    ground narrowed class is its symbol, and one with a variable inside is asked through the
    definitions: ``(Member $x (Narrow report (Mod $m)))`` → ``(And (Member $x $class_1) (Inheritance $class_1 report)
    (NarrowBy $class_1 (Mod $m)))``; and two atoms of one role on one state, one filler stated and one asked, are
    said to differ (the module doc). ``symbols``: the consumer's names, as in ``lower``."""
    _check(target)
    low = _Classes().term(_resolved(pattern, _check_symbols(symbols)))
    conjuncts: list = []
    low = _through_definitions(low, set(_symbols(low)), conjuncts)
    conjuncts += _someone_else(low, _roles())
    if conjuncts:
        low = (low if isinstance(low, list) and low and low[0] == "And" else ["And", low]) + conjuncts
    return f"(: $prf {render(low)} $tv)"


def question(asked: dict, target: str | None = None, symbols: dict | None = None) -> dict:
    """A question's readings (``tmpl.query.ask``) in the target's syntax: one query per reading, and the definitions
    the readings need beside the knowledge base (each once). ``symbols``: the consumer's names, as in ``lower``."""
    _check(target)
    queries = [query(rd["pattern"], target, symbols) for rd in asked["readings"]]
    defs, seen = [], set()
    for rd in asked["readings"]:
        for d in rd["definitions"]:
            text = statement(d, target, symbols)
            if text not in seen:
                seen.add(text)
                defs.append(text)
    return {"queries": queries, "definitions": defs}
