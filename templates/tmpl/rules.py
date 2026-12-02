"""The catalog's background rules: a consumer-neutral source (rules.yaml) and its lowering.

A rule is an inference the parse leaves out on purpose: premises and a conclusion as atom patterns
over the substrate's heads, optional arithmetic steps, a reliability (strength, confidence) and a
semantics. ``load`` validates the source, ``lower`` renders one rule for a consumer, ``render``
writes the consumer's file:

    python -m tmpl.rules                 # validate rules.yaml, write the generated rule files

A rule over a SEALED CLAUSE (a complement bound as one term, ``$c``) declares ``expand``:
``{tenses: [none, past, future], event: "$o", matrix: "$m"}``. Its patterns use ``{tense}`` for
the matrix event's tense atom (a premise dropped for ``none``) and ``{tensed}`` for the bound
clause with that tense carried onto the clause's event (``$c``, or ``(And $c (Past $o))``); the
clause's event comes from the computation ``clause-event`` over the term. One source rule
stands for one lowered rule per tense (``id``, ``id_past``, ``id_future``); ``check`` validates
the variants. A rule may name a consumer capability it ``requires`` (``sealed-term-projection``:
concluding a term one of its premises binds; ``clause-event``: that, and the clause-event
computation, which names the event inside the bound term; ``evidence-tracking``: knowing which
statements a proof rests on, so that a conclusion two proofs reach from the same statements is
counted once); lowering for a target that lacks the capability lists the rule as pending instead
of writing it.

A rule over a STATED FACT that a clause may put in the past or the future declares ``tensed``: the premise that is
such a fact. A state is stated flat in the present and under its tense otherwise — the rope was 3 metres long:
``(Past (Measure sk_rope_1 long 3 metre))`` — so the rule as written never meets it. With ``tensed`` it also stands
for two variants, ``id_past`` and ``id_future``: that premise and the conclusion under ``(Past …)`` / under
``(Future …)``, every other premise as written; a conclusion that denies keeps its denial outside, as the catalog
writes a denied state — ``(Not (Past (More …)))``. With ONE such fact the variants are as reliable as the rule: its
other premises hold whenever the fact does (a lexicon fact, an identity link, a computation). A rule over TWO OR
MORE such facts lists them (``tensed: [fact, fact]``) and states ``tensed_truth``: its variants read all of them
under the one tense, and they are a DEFAULT, not a consequence — two things said in the past need not have held
together (the mixer was in the booth; the booth was in the main hall) — so they carry the reliability the source
gives them there, the catalog's weakest claim kind, which a band query tells from a stated fact and a direct
statement overrides. No variant mixes a fact under a tense with a flat one. A variant states its facts under the
tense FIRST, its other premises after them in their order, whatever the order of the rule as written. The reason is
measured, not derived: on upstream master b6aacc68, over one knowledge base with past measures, comparisons and a
superlative, six questions about past comparisons took 209 s with the lexicon premise or the identity link first
(``(ScaleOpposite $a $b)`` before ``(Past (More $a $x $y))``, ``(Coref $m $a)`` before ``(Past (Member $m $k))``) and
under 5 s with the stated fact first — the same answers, the same values. The rules as written showed a milder form
of the same cost (seventeen questions over present facts: 13.3 s there with that premise or link first in five
rules, 0.7 s with the stated fact first; 7.8 s and 4.8 s on our line), so ``rules.yaml`` states the fact first in
those five as well (``pole_more``, ``pole_moreby``, ``pole_samedegree``, ``coref_member``, ``coref_locatedin``).
A rule may say ``tensed_order: as_written`` to keep its own order in its variants: the link rules for a measure and
the rules for a unit the text leaves out state the LINK first. There the fact is a goal with a free mention, which
the chainer searches at length, while the link fails at once in a text that has none — measured on both engines on
2026-11-18, interleaved and three times over (the fourth rule round's notes).

Lowering for our engine line (target ``pettachainer``): ``(: id (Implication <premises> <conclusion>)
(CTV (STV s c) (STV 0.0 0.0)))``. The explicit conditional is the chainer's documented form for a
conditional relationship; its negative branch, with no confidence, states the deductive semantics (nothing follows from
a failed premise). A bare ``(STV s c)`` would make the chainer estimate that branch from base rates
over stored facts, which collapses the confidence of any conclusion drawn from a premise below
strength 1.0. Arithmetic steps lower to the chainer's ``(Compute op (args) -> result)`` premise; a
boolean guard (``!=``, ``>``, ``<`` with ``result: true``) is a premise that holds only when the test does.

EQUIVALENCES. A rule with ``semantics: equivalence`` states that its one premise and its
conclusion hold together (a symmetric relation read from either side: ``(Coref $a $b)`` and
``(Coref $b $a)``). It lowers to the chainer's Equivalence link, ``(: id (Equivalence P Q)
(STV s c))``, which the chainer uses in both directions at the strength 2s/(1+s) with the
rule's confidence, and whose denied side denies the other; it never lowers to two implications
(the chainer would count a conclusion twice). The two sides must bind the same variables, hold
no skolem function term (a term against a bare variable makes the search explode) and need no
computation.

CLOSURES. A ``closures`` list names a family of RECURSIVE rules by the relation they build (``{id, meaning, head,
depth}``: kinship's ``Kin``), and each of its rules says ``closure: {name, role}``: ``input`` (feeds the closure:
kinship's lifts), ``base`` (concludes the head from no head), ``converse`` (reads one head atom, concludes it the other
way round) or ``compose`` (reads two head atoms, concludes a third). The source states the closure as it is meant —
recursive, unbounded. How it is lowered is the target's: for our engine line (``pettachainer``) ``unroll`` makes it
ACYCLIC, since that line's backward chaining loses deep proofs and its forward chaining revises an atom again and again
around a cycle — the head gains a DEPTH slot first (0 for a base conclusion, d + 1 for a composition of a depth-d atom
with a depth-0 one, below the closure's ``depth``), each converse rule is FOLDED into every base and compose rule (a
variant concluding the other way round) instead of reading the head, and a rule outside the closure that reads the head
reads it at any depth. The unrolled closure is the CLOSURE STAGE: written to its own file,
``generated/closure_rules.metta``, forward-chained once over a text's statements before a question is asked
(``tmpl.reason``), never beside the query-stage rules of ``seeded_rules.metta`` (a closure rule beside its own
conclusions would count them twice). Both are workarounds for our engine line, to re-test after the switch to upstream
PeTTaChainer (whose own gaps with recursive rules are measured in the engine checkout's repros of 2026-11-09).

UPSTREAM MASTER (target ``pettachainer-master``; measured on its commit b6aacc68). The same rules in that engine's
spelling, in a file of their own (``generated/seeded_rules.pettachainer-master.metta``), to be loaded beside statements
lowered for the same target (``tmpl.lower_pettachainer``). Three things differ. (1) The NEGATIVE BRANCH of a deductive
rule is written ``(STV 0.0 0.001)``: on that engine a branch at confidence 0 costs a conclusion drawn over an uncertain
premise most of its confidence (a role carried over a coreference link of (0.99 0.9) comes out at confidence 0.56;
with 0.001 it is 0.9, our line's value, and chains keep our line's numbers), while a branch at (STV 0.0 1.0) would
state that the conclusion is false without the premise. (2) An EQUIVALENCE is ``(BiImplication P Q)`` with ``(CTV
(STV s' c) (STV 0.0 1.0))``, s' = 2s/(1+s) as on our line: that engine has no Equivalence link (it refuses one as a
fact with free variables), and a two-way conditional whose denied side denies the other is what the link means. (3)
Some rules are NOT WRITTEN and listed in the file's header instead: a rule that ``requires`` a capability the engine
lacks. The lexicon facts are the same.
THE RULES OVER A SEALED CLAUSE that only conclude the bound term (``sealed-term-projection``: what looks so is taken
to be so, a continued state, a counterfactual's antecedent, what one must do one may) ARE written there, and need a
declaration to be usable: a rule whose conclusion is the variable a premise binds matches every goal, so beside a
few hundred rules it uses a question's step budget up before anything is derived. That engine's SPECIALIZING
PREDICATES (its ``set-specializing-predicate``) ground such a rule by the stored facts of the binding premise's head
when it is loaded; ``specializing`` lists those heads — the head of the premise that binds what the rule concludes
bare or denied — and the file's header names them. A consumer declares them BEFORE loading, in a logic-config file of
its own (the engine's ``pln.metta`` followed by one ``!(set-specializing-predicate Head)`` line a head, passed as
``PeTTaChainer(logic_config=path)``): declared through a call instead they are lost in a query that runs with a
timeout, whose fresh process replays the config file and the Python-level settings only (``tmpl.answers.chainer``
does all of it). ``Obligated`` is not among them: its rule concludes ``(Permitted $p)``, a head of its own, and an
obligation may itself be derived, which a rule ground by the STORED facts would miss. The two rules that carry a
tense onto the clause's event (``clause-event``) stay unwritten: that engine has no way to name the event inside the
bound term.
A ROLE IS NEVER DECLARED. A declaration is per predicate on that engine — EVERY rule premise on a specializing head
is read from the stored statements alone —, so with ``Theme`` declared no rule would use a Theme that another rule
derives: measured, two rules of a text no longer chained through an object ("Every glazier sells vases. Whoever
sells vases owns a kiln." answered nothing about a glazier), and a link no longer carried a Theme that a rule
derives. The continued-state rule binds its clause through that role, ``(Theme $m $c)``; for that engine it reads
the role's CLAUSE HEAD instead, ``(ThemeClause $m $c)`` (``target_premises``) — the head that is declared —, and the
lowering states every clause filler of the role under that head as well, beside its statement
(``tmpl.lower_pettachainer``: ``(: clause__<label> (ThemeClause e <clause>) …)``); the file's header lists the pair
(``clause_heads``). Measured on 33cca343 with the nine heads declared: the continued state, the appearance default, the
counterfactual's antecedent and the two-step norm answer as on our line, two rules of a text chain through a Theme, and
no other answer of the engine tests moves.
A tenth head is A CLOSURE'S HEAD (``Kin``): a rule of the query stage that reads the closure's relation back as a
state concludes a class atom whose class is that relation, ``(Member (sk_kin $n $x $y) $n)`` — on that engine the
class is the predicate, so this conclusion has no head of its own either, and with such a rule loaded unspecialized
an open kind-of question (which breeds are dogs: ``(Inheritance $b dog)`` beside another atom) exhausts the engine's
stack. In the query stage a closure's atoms are stored facts — what the closure stage derived —, so the rule is
ground by them, and a knowledge base with no kinship in it holds no instance of it at all; the kinship answers keep
their values. IN THE CLOSURE STAGE ITSELF THAT HEAD IS NOT DECLARED: that engine grounds every premise on a
specializing head by the stored facts, and the stage derives the closure's atoms, so its composing rules would have
no instance (measured: the kinship questions unanswered). ``tmpl.answers.run_job`` builds the closure stage's
engine without the heads that stage's own rules conclude.
A CLOSURE is UNROLLED for that engine as for our line (``unroll``), in a file of its own
(``generated/closure_rules.pettachainer-master.metta``), forward-chained once over a text's statements before a
question is asked (``tmpl.reason``): as the source states it — recursive — that engine answers none of the kinship
questions, backward or forward. The forward run needs a large step budget there since its commit 24236178
(``tmpl.reason.SATURATION_STEPS``).
THREE LINK RULES are among the unwritten ones, for want of ``evidence-tracking``: the SECOND argument place of a part,
of a place and of a measured gap (``coref_whole``, ``coref_place``, ``coref_moreby_second``). A link is read in both
directions (``coref_sym``), so once the rules for both places of one relation are written, the middle term of a chain
is resolved from either of its two facts: two proofs of one conclusion from the same statements. That engine
conditions on the stored statements but revises the two derivations as independent, so the chain rule's own
reliability is counted twice — "The mixer was in the booth. The booth was in the main hall." (the second booth a
mention linked to the first) read (0.891 0.831) with both rules and reads (0.891 0.715) with one, our line's value
with both; a chain of parts and a part with its whole's place the same; a chain of measured gaps read one of its unit
forms at (0.891 0.671), in the present at (0.99 0.45) instead of (0.99 0.9). The rules for the FIRST place stay
written there (``coref_part``, ``coref_locatedin``, ``coref_moreby_first``), so on that engine what is said of a
mention as a whole or as a place ("his hand", "the mixer is in it") does not reach the antecedent yet; a measured gap
TO a mention reaches it through the scale's opposite pole, where the lexicon lists one. The comparison, equative, rank
and order rules were measured in both places and keep their values there (2026-11-19, the fourth rule round's notes).
BEFORE LOADING, a consumer on that engine declares the PREDICATES positive-only (the engine's
``set_positive_only_predicate``): ``tmpl.lower_pettachainer.predicates`` once for the knowledge base, and each text's
class symbols (the ``predicates`` of its lowering) before that text's statements. Otherwise a question that nothing
derives is answered with a prior of low confidence — (0.92 0.001) for a role nobody has — instead of with nothing, and a
rule is read backwards as weak evidence. With them declared, the probes of ``tests/test_rules_engine_master.py`` give
our line's values.

FACTS. ``rules.yaml`` may also hold a ``facts`` list: background LEXICON atoms with no variables —
the poles of a gradable dimension (``ScaleOpposite short tall``), unit factors to a canonical unit
(``UnitFactor centimetre metre 0.01``), a dimension noun's adjective scale (``DimensionScale
weight heavy``). A facts group names its ``head``, a ``truth``, the templates it ``reads`` and its
``entries`` (one argument list per atom); each entry lowers to a plain statement
``(: <group id>_<symbolic args> (<head> <args>) (STV s c))`` written before the rules, so a consumer
loads the lexicon with the rules. Facts are never parser output.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.abspath(os.path.join(HERE, os.pardir))
sys.path.insert(0, TEMPLATES)

from tmpl import typecheck as T  # noqa: E402
from tmpl import catalog as CAT  # noqa: E402

RULES = os.path.join(TEMPLATES, "rules.yaml")
SUBSTRATE = os.path.join(TEMPLATES, "atom-type-substrates.json")
CATALOG_DIR = os.path.join(TEMPLATES, "catalog")
GENERATED = os.path.join(TEMPLATES, "generated", "seeded_rules.metta")
GENERATED_CLOSURE = os.path.join(TEMPLATES, "generated", "closure_rules.metta")
GENERATED_MASTER = os.path.join(TEMPLATES, "generated", "seeded_rules.pettachainer-master.metta")
GENERATED_MASTER_CLOSURE = os.path.join(TEMPLATES, "generated", "closure_rules.pettachainer-master.metta")

SEMANTICS = ("deductive", "equivalence")
CLOSURE_ROLES = ("input", "base", "converse", "compose")
CLOSURE_KEYS = ("id", "meaning", "head", "depth", "notes")
OPS = ("+", "-", "*", "/", "clause-event", "!=", ">", "<")   # arithmetic, the event of a sealed clause, and boolean guards (result: true)
TENSES = {"none": None, "past": "Past", "future": "Future"}
CAPABILITIES = ("sealed-term-projection", "clause-event", "evidence-tracking")
MASTER = "pettachainer-master"                   # upstream PeTTaChainer master (the module doc)
TARGETS = ("pettachainer", MASTER)
#: what each consumer can run; grows with the consumer. Upstream master concludes a bound term once the binding
#: premise's head is declared specializing (``specializing``).
TARGET_CAPABILITIES = {"pettachainer": {"sealed-term-projection", "clause-event", "evidence-tracking"},
                       MASTER: {"sealed-term-projection"}}
SPECIALIZING_LINE = ";; specializing-predicates:"       # the line of upstream master's file that lists them (tmpl.lower_pettachainer.specializing)
CLASSES_LINE = ";; rule-classes:"                       # and the classes its rules state or ask of something (tmpl.lower_pettachainer.predicates)
CLAUSE_HEADS_LINE = ";; clause-heads:"                  # and the roles whose CLAUSE filler is also stated under a head of its own (tmpl.lower_pettachainer.clause_heads)
CLAUSE_SUFFIX = "Clause"                                # a role's clause head: Theme → ThemeClause
CLASS_HEADS = ("Member", "GroupOf")                     # the heads whose second argument is a class
NEGATIVE_BRANCH = {"pettachainer": "(STV 0.0 0.0)", MASTER: "(STV 0.0 0.001)"}     # a deductive rule's failed-premise branch
_VAR = re.compile(r"\$[A-Za-z_][A-Za-z0-9_]*")
TENSED_NOTE = " — 3 variants: as stated, and with the fact and the conclusion in the past, in the future"
TENSED_DEFAULT_NOTE = (" — 3 variants: as stated, and — as a default at ({s} {c}) — with its facts and the conclusion "
                       "all in the past, all in the future")


class RulesError(Exception):
    pass


_SKOLEM = re.compile(r"sk_[a-z][a-z0-9_]*")     # a skolem function term in a conclusion: a new individual that depends on the bound ones


def _heads(expr, out: set) -> set:
    if isinstance(expr, list) and expr:
        if isinstance(expr[0], str):
            out.add(expr[0])
        for x in expr[1:]:
            _heads(x, out)
    return out


def tensed_facts(rule: dict) -> list[str]:
    """The premises a rule declares as facts a clause may put under a tense: none, the one, or the several."""
    fact = rule.get("tensed")
    return [] if fact is None else [fact] if isinstance(fact, str) else list(fact)


def _under(head: str, atom: str) -> str:
    """``atom`` under a tense. A denial stays outside, as the catalog writes a denied state: (Not (Past (More …)))."""
    inner = re.fullmatch(r"\(Not (\(.+\))\)", atom.strip())
    return f"(Not ({head} {inner.group(1)}))" if inner else f"({head} {atom})"


def tensed_note(rule: dict) -> str:
    """What the generated files say of a rule's tensed variants."""
    if not rule.get("tensed"):
        return ""
    truth = rule.get("tensed_truth")
    return TENSED_NOTE if truth is None else TENSED_DEFAULT_NOTE.format(s=truth["strength"], c=truth["confidence"])


def expand(rule: dict) -> list[dict]:
    """The concrete rules a source rule stands for: itself; one per matrix tense when it declares ``expand`` over a
    sealed clause; itself and its past and future variants when it declares ``tensed`` premises (the module doc)."""
    facts = tensed_facts(rule)
    if facts:
        base = {k: v for k, v in rule.items() if k not in ("tensed", "tensed_truth", "tensed_order")}
        out = [base]
        for tense in ("past", "future"):
            head = TENSES[tense]
            kept = rule.get("tensed_order") == "as_written"         # else the facts under the tense first (the module doc)
            variant = {**base, "id": f"{rule['id']}_{tense}",
                       "premises": [f"({head} {p})" if p in facts else p for p in rule["premises"]] if kept
                                   else [f"({head} {p})" for p in rule["premises"] if p in facts]
                                        + [p for p in rule["premises"] if p not in facts],
                       "conclusion": _under(head, rule["conclusion"])}
            if rule.get("tensed_truth") is not None:      # several facts under one tense: a default (the module doc)
                variant["truth"] = rule["tensed_truth"]
            out.append(variant)
        return out
    spec = rule.get("expand")
    if not spec:
        return [rule]
    out = []
    for tense in spec["tenses"]:
        head = TENSES[tense]
        tensed = "$c" if head is None else f"(And $c ({head} {spec['event']}))"
        fill = {"{tensed}": tensed, "{tense}": "" if head is None else f"({head} {spec['matrix']})"}

        def sub(text: str) -> str:
            for k, v in fill.items():
                text = text.replace(k, v)
            return text
        variant = {k: v for k, v in rule.items() if k != "expand"}
        variant["id"] = rule["id"] + ("" if head is None else f"_{tense}")
        variant["premises"] = [p for p in (sub(p) for p in rule["premises"]) if p.strip()]
        variant["conclusion"] = sub(rule["conclusion"])
        out.append(variant)
    return out


def check(rules: list[dict], heads: set | None = None, templates: set | None = None) -> list[str]:
    """Structural problems of the source; an empty list means it is sound. A rule with
    ``expand`` is checked through its variants."""
    problems, seen = [], set()
    for i, src in enumerate(rules):
        spec = src.get("expand")
        if spec is not None:
            where = f"rules[{i}] ({src.get('id', '?')})"
            ok = (isinstance(spec, dict) and set(spec) == {"tenses", "event", "matrix"}
                  and isinstance(spec["tenses"], list) and spec["tenses"] and all(t in TENSES for t in spec["tenses"])
                  and all(isinstance(spec[k], str) and spec[k].startswith("$") for k in ("event", "matrix")))
            if not ok:
                problems.append(f"{where}: expand must be {{tenses: [none | past | future …], event: $var, matrix: $var}}")
                continue
        req = src.get("requires")
        if req is not None and req not in CAPABILITIES:
            problems.append(f"rules[{i}] ({src.get('id', '?')}): requires unknown capability {req!r}")
            variants = expand(src)
        else:
            variants = [src]
        fact = src.get("tensed")
        if fact is not None or "tensed_truth" in src:
            where = f"rules[{i}] ({src.get('id', '?')})"
            if spec is not None or src.get("closure"):
                problems.append(f"{where}: a rule with a tensed premise neither expands over a sealed clause nor belongs to a closure")
                continue
            several = isinstance(fact, list)
            facts = fact if several else [fact]
            prem = src.get("premises")
            if not (all(isinstance(f, str) for f in facts) and len(set(facts)) == len(facts) and isinstance(prem, list)
                    and all(prem.count(f) == 1 for f in facts) and isinstance(src.get("conclusion"), str)
                    and (not several or len(facts) >= 2)):
                problems.append(f"{where}: tensed must be one of the rule's premises as written there, or a list of two or more of them")
                continue
            truth = src.get("tensed_truth")
            if several and not (isinstance(truth, dict) and set(truth) == {"strength", "confidence"}
                                and all(isinstance(truth[k], (int, float)) and 0 <= truth[k] <= 1 for k in truth)):
                problems.append(f"{where}: a rule over several tensed facts states tensed_truth {{strength, confidence}} in [0, 1] — "
                                f"its variants are a default, not a consequence")
                continue
            if not several and "tensed_truth" in src:
                problems.append(f"{where}: tensed_truth belongs to a rule over several tensed facts; the variants of a rule over one keep its truth")
                continue
            if src.get("tensed_order", "as_written") != "as_written":
                problems.append(f"{where}: tensed_order is as_written (the variants keep the rule's premise order) or absent (the tensed facts first)")
                continue
            variants = expand(src)                       # the rule as written, and its past and future variants
        for r in variants:
            problems += _check_one(r, i, heads, templates, seen, expanded=spec is not None)
    return problems


def _check_one(r: dict, i: int, heads, templates, seen: set, expanded: bool = False) -> list[str]:
    problems = []
    if True:
        where = f"rules[{i}] ({r.get('id', '?')})"
        rid = r.get("id")
        if not isinstance(rid, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", rid):
            problems.append(f"{where}: id must be lowercase snake_case")
        elif rid in seen:
            problems.append(f"{where}: duplicate id")
        seen.add(rid)
        if not r.get("meaning"):
            problems.append(f"{where}: no meaning")
        prem = r.get("premises")
        if not isinstance(prem, list) or not prem or not all(isinstance(p, str) for p in prem):
            problems.append(f"{where}: premises must be a non-empty list of atoms")
            prem = []
        concl = r.get("conclusion")
        if not isinstance(concl, str):
            problems.append(f"{where}: conclusion must be an atom")
            concl = None
        parsed = []
        for atom in prem + ([concl] if concl else []):
            try:
                parsed.append(T.parse(atom))
            except ValueError as exc:
                problems.append(f"{where}: {atom!r} does not parse: {exc}")
        if heads is not None:
            for atom in parsed:
                for h in _heads(atom, set()):
                    if h not in heads and not _SKOLEM.fullmatch(h):      # (sk_sym $s): a dependent individual, the emitter's convention
                        problems.append(f"{where}: unknown head {h!r} (not in the substrate)")
        bound = set(v for p in prem for v in _VAR.findall(p))
        for j, c in enumerate(r.get("computations") or []):
            cw = f"{where}: computations[{j}]"
            if not isinstance(c, dict) or set(c) != {"result", "op", "args"}:
                problems.append(f"{cw}: needs result, op, args")
                continue
            if c["op"] not in OPS:
                problems.append(f"{cw}: op must be one of {', '.join(OPS)}")
            if not isinstance(c["args"], list) or not c["args"]:
                problems.append(f"{cw}: args must be a non-empty list")
            else:
                for a in c["args"]:
                    if isinstance(a, str) and a.startswith("$") and a not in bound:
                        problems.append(f"{cw}: argument {a} is bound by no premise")
            if c["result"] is True or c["result"] == "true":        # a guard: the premise holds only when the test is true
                if c["op"] not in ("!=", ">", "<"):
                    problems.append(f"{cw}: a true result needs a boolean op (!=, >, <)")
            elif not (isinstance(c["result"], str) and c["result"].startswith("$")):
                problems.append(f"{cw}: result must be a variable, or true for a guard")
            elif c["result"] in bound:
                problems.append(f"{cw}: result {c['result']} is already bound")
            else:
                bound.add(c["result"])
        if concl:
            for v in _VAR.findall(concl):
                if v not in bound:
                    problems.append(f"{where}: conclusion variable {v} is bound by no premise or computation")
        truth = r.get("truth")
        if not (isinstance(truth, dict) and set(truth) == {"strength", "confidence"}
                and all(isinstance(truth[k], (int, float)) and 0 <= truth[k] <= 1 for k in truth)):
            problems.append(f"{where}: truth must be {{strength, confidence}} in [0, 1]")
        if r.get("semantics") not in SEMANTICS:
            problems.append(f"{where}: semantics must be one of {', '.join(SEMANTICS)}")
        elif r.get("semantics") == "equivalence":
            if len(prem) != 1:
                problems.append(f"{where}: an equivalence has exactly one premise, its other side")
            if r.get("computations"):
                problems.append(f"{where}: an equivalence takes no computations")
            if r.get("expand") or r.get("requires"):
                problems.append(f"{where}: an equivalence neither expands nor requires a capability")
            if concl and prem and set(_VAR.findall(prem[0])) != set(_VAR.findall(concl)):
                problems.append(f"{where}: an equivalence binds the same variables on both sides")
            for atom in parsed:
                if any(_SKOLEM.fullmatch(h) for h in _heads(atom, set())):
                    problems.append(f"{where}: an equivalence holds no skolem function term")
        if templates is not None:
            for t in r.get("reads") or []:
                if t not in templates:
                    problems.append(f"{where}: reads unknown template {t!r}")
        for key in r:
            if key not in ("id", "meaning", "premises", "computations", "conclusion", "truth", "semantics", "reads", "notes", "expand", "requires", "closure", "tensed", "tensed_truth", "tensed_order"):
                problems.append(f"{where}: unknown key {key!r}")
        cl = r.get("closure")
        if cl is not None:
            if not (isinstance(cl, dict) and set(cl) == {"name", "role"} and cl.get("role") in CLOSURE_ROLES):
                problems.append(f"{where}: closure must be {{name, role}} with role one of {', '.join(CLOSURE_ROLES)}")
            elif r.get("semantics") == "equivalence" or r.get("expand") or r.get("requires"):
                problems.append(f"{where}: a closure rule is a plain deductive implication (no expand, no requires)")
        if not expanded:
            for atom in prem + ([concl] if concl else []):
                if "{" in atom:
                    problems.append(f"{where}: {atom!r} holds a placeholder but the rule declares no expand")
    return problems


def substrate_heads(path: str = SUBSTRATE) -> set:
    with open(path, encoding="utf-8") as fh:
        return set(json.load(fh)["heads"])


def catalog_ids(directory: str = CATALOG_DIR) -> set:
    return {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(directory, "*.yaml")) if not os.path.basename(p).startswith("_")}


def substrate_arities(path: str = SUBSTRATE) -> dict:
    """Head → the arities the substrate declares (a list)."""
    with open(path, encoding="utf-8") as fh:
        heads = json.load(fh)["heads"]
    return {name: T.arities_of(entry) for name, entry in heads.items()}


_SYMBOL = re.compile(r"[a-z][a-z0-9_]*")
FACT_KEYS = ("id", "meaning", "head", "truth", "reads", "entries", "notes")


def fact_id(group: dict, entry: list) -> str:
    """The statement name of one entry: the group id and the entry's symbolic arguments."""
    return group["id"] + "".join(f"_{a}" for a in entry if isinstance(a, str))


def check_facts(facts: list[dict], arities: dict | None = None, templates: set | None = None, seen: set | None = None) -> list[str]:
    """Structural problems of the facts: a known head of the right arity, ground symbolic or
    numeric arguments, unique statement names (also against the rules' ids when ``seen`` is
    shared), a truth value in range, known templates."""
    problems, seen = [], set() if seen is None else seen
    for i, g in enumerate(facts):
        where = f"facts[{i}] ({g.get('id', '?')})"
        gid = g.get("id")
        if not isinstance(gid, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", gid):
            problems.append(f"{where}: id must be lowercase snake_case")
        if not g.get("meaning"):
            problems.append(f"{where}: no meaning")
        head = g.get("head")
        if not isinstance(head, str) or not re.fullmatch(r"[A-Z][A-Za-z0-9]*", head):
            problems.append(f"{where}: head must be an UpperCamelCase head")
            head = None
        elif arities is not None and head not in arities:
            problems.append(f"{where}: unknown head {head!r} (not in the substrate)")
            head = None
        truth = g.get("truth")
        if not (isinstance(truth, dict) and set(truth) == {"strength", "confidence"}
                and all(isinstance(truth[k], (int, float)) and 0 <= truth[k] <= 1 for k in truth)):
            problems.append(f"{where}: truth must be {{strength, confidence}} in [0, 1]")
        if templates is not None:
            for t in g.get("reads") or []:
                if t not in templates:
                    problems.append(f"{where}: reads unknown template {t!r}")
        for key in g:
            if key not in FACT_KEYS:
                problems.append(f"{where}: unknown key {key!r}")
        entries = g.get("entries")
        if not isinstance(entries, list) or not entries:
            problems.append(f"{where}: entries must be a non-empty list of argument lists")
            continue
        rows = set()
        for j, e in enumerate(entries):
            ew = f"{where}: entries[{j}]"
            if not isinstance(e, list) or not e or not all(isinstance(a, (str, int, float)) and not isinstance(a, bool) for a in e):
                problems.append(f"{ew}: must be a list of symbols and numbers")
                continue
            for a in e:
                if isinstance(a, str) and not _SYMBOL.fullmatch(a):
                    problems.append(f"{ew}: {a!r} is not a lowercase symbol (no variables in a fact)")
            if head and arities is not None and len(e) not in arities[head]:
                problems.append(f"{ew}: {head} takes {' or '.join(str(a) for a in arities[head])} arguments, not {len(e)}")
            key = tuple(str(a) for a in e)
            if key in rows:
                problems.append(f"{ew}: duplicate entry")
            rows.add(key)
            if isinstance(gid, str):
                name = fact_id(g, e)
                if name in seen:
                    problems.append(f"{ew}: statement name {name!r} already used")
                seen.add(name)
    return problems


def load_facts(path: str = RULES, strict: bool = True, rules: list[dict] | None = None) -> list[dict]:
    """The facts groups of the source (an empty list when it has none), validated; the rules'
    ids are reserved against the statement names when ``rules`` is given."""
    with open(path, encoding="utf-8") as fh:
        doc = CAT.load_yaml(fh)
    facts = (doc or {}).get("facts") or []
    if not isinstance(facts, list):
        raise RulesError(f"{path}: `facts` must be a list")
    seen = {v["id"] for r in (rules or []) for v in expand(r)}
    problems = check_facts(facts, substrate_arities(), catalog_ids(), seen)
    if problems and strict:
        raise RulesError("\n".join(problems))
    return facts


def lower_fact(group: dict, entry: list, target: str = "pettachainer") -> str:
    """One lexicon entry in the consumer's form: a plain statement (the same for both targets)."""
    if target not in TARGETS:
        raise RulesError(f"no lowering for target {target!r}")
    args = " ".join(a if isinstance(a, str) else _num(a) for a in entry)
    s, c = group["truth"]["strength"], group["truth"]["confidence"]
    return f"(: {fact_id(group, entry)} ({group['head']} {args}) (STV {_num(s)} {_num(c)}))"


def statements_of(facts: list[dict], target: str = "pettachainer") -> list[str]:
    return [lower_fact(g, e, target) for g in facts for e in g["entries"]]


def load(path: str = RULES, strict: bool = True) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        doc = CAT.load_yaml(fh)
    rules = (doc or {}).get("rules")
    if not isinstance(rules, list):
        raise RulesError(f"{path}: no `rules` list")
    problems = check(rules, substrate_heads(), catalog_ids())
    if problems and strict:
        raise RulesError("\n".join(problems))
    return rules


def _num(x) -> str:
    return repr(float(x))


def lower(rule: dict, target: str = "pettachainer") -> str:
    """One rule in the consumer's form."""
    if target not in TARGETS:
        raise RulesError(f"no lowering for target {target!r}")
    s, c = rule["truth"]["strength"], rule["truth"]["confidence"]
    if rule.get("semantics") == "equivalence":
        if target == MASTER:            # no Equivalence link there: the two-way conditional, a denied side denying the other
            return (f"(: {rule['id']} (BiImplication {rule['premises'][0]} {rule['conclusion']}) "
                    f"(CTV (STV {_num(2 * s / (1 + s))} {_num(c)}) (STV 0.0 1.0)))")
        return f"(: {rule['id']} (Equivalence {rule['premises'][0]} {rule['conclusion']}) (STV {_num(s)} {_num(c)}))"
    premises = target_premises(rule, target)
    for comp in rule.get("computations") or []:
        result = "true" if comp["result"] is True else comp["result"]
        premises.append(f"(Compute {comp['op']} ({' '.join(str(a) for a in comp['args'])}) -> {result})")
    premise = premises[0] if len(premises) == 1 else "(And " + " ".join(premises) + ")"
    tv = f"(CTV (STV {_num(s)} {_num(c)}) {NEGATIVE_BRANCH[target]})"   # deductive: nothing follows from a failed premise (the module doc)
    return f"(: {rule['id']} (Implication {premise} {rule['conclusion']}) {tv})"


def concrete(rules: list[dict]) -> list[dict]:
    """Every rule the source stands for, expansions written out."""
    return [v for r in rules for v in expand(r)]


def runnable(rule: dict, target: str = "pettachainer") -> bool:
    """Whether the target can run the rule: it requires no capability the target lacks."""
    req = rule.get("requires")
    return req is None or req in TARGET_CAPABILITIES.get(target, set())


def load_closures(path: str = RULES, rules: list[dict] | None = None, strict: bool = True) -> list[dict]:
    """The closures of the source (an empty list when it has none), checked against its rules: a known head, a depth,
    each member rule's shape fitting its role, and no rule outside a closure concluding its head."""
    with open(path, encoding="utf-8") as fh:
        doc = CAT.load_yaml(fh)
    closures = (doc or {}).get("closures") or []
    problems = check_closures(closures, rules if rules is not None else load(path, strict), substrate_heads())
    if problems and strict:
        raise RulesError("\n".join(problems))
    return closures


def _head_atoms(atoms: list[str], head: str) -> list[int]:
    return [i for i, a in enumerate(atoms) if T.parse(a)[:1] == [head]]


def check_closures(closures: list, rules: list[dict], heads: set | None = None) -> list[str]:
    problems = []
    if not isinstance(closures, list):
        return ["`closures` must be a list"]
    by_id = {}
    for i, c in enumerate(closures):
        where = f"closures[{i}] ({c.get('id', '?') if isinstance(c, dict) else '?'})"
        if not isinstance(c, dict) or set(c) - set(CLOSURE_KEYS) or not all(k in c for k in ("id", "meaning", "head", "depth")):
            problems.append(f"{where}: a closure is {{id, meaning, head, depth}} (notes optional)")
            continue
        if heads is not None and c["head"] not in heads:
            problems.append(f"{where}: unknown head {c['head']!r} (not in the substrate)")
        if not (isinstance(c["depth"], int) and c["depth"] >= 1):
            problems.append(f"{where}: depth must be a positive integer (the unrolled closure's bound)")
        by_id[c["id"]] = c
    for r in rules:
        cl, where = r.get("closure"), f"rule {r.get('id')}"
        if not cl:
            for c in by_id.values():
                if T.parse(r.get("conclusion") or "()")[:1] == [c["head"]]:
                    problems.append(f"{where}: concludes {c['head']}, the head of closure {c['id']}, but is not one of its rules")
            continue
        c = by_id.get(cl.get("name"))
        if c is None:
            problems.append(f"{where}: closure {cl.get('name')!r} is not declared")
            continue
        n = len(_head_atoms(r.get("premises") or [], c["head"]))
        concl = T.parse(r.get("conclusion") or "()")[:1] == [c["head"]]
        role = cl.get("role")
        want = {"input": (0, False), "base": (0, True), "converse": (1, True), "compose": (2, True)}.get(role)
        if want and (n, concl) != want:
            problems.append(f"{where}: a {role} rule reads {want[0]} {c['head']} atom(s) and "
                            f"{'concludes' if want[1] else 'does not conclude'} one (it reads {n})")
        if role == "converse":
            p = T.parse(r["premises"][_head_atoms(r["premises"], c["head"])[0]])
            if not all(isinstance(a, str) and a.startswith("$") for a in p[1:]):
                problems.append(f"{where}: a converse rule's head premise holds variables only")
    return problems


def _vars(tree) -> set:
    if isinstance(tree, list):
        return set().union(*[_vars(x) for x in tree]) if tree else set()
    return {tree} if isinstance(tree, str) and tree.startswith("$") else set()


def _sub(tree, m: dict):
    if isinstance(tree, list):
        return [_sub(x, m) for x in tree]
    return m.get(tree, tree) if isinstance(tree, str) else tree


def _fresh(name: str, taken: set) -> str:
    if name not in taken:
        return name
    for ch in "fghijklmnopqrstuvw":
        if f"${ch}" not in taken:
            return f"${ch}"
    k = 2
    while f"{name}{k}" in taken:
        k += 1
    return f"{name}{k}"


def _fold(producer: dict, converse: dict, head: str) -> dict:
    """The producer rule concluding the other way round: the converse rule's head premise unified with the producer's
    conclusion, its other premises inserted after the producer's first, its conclusion the variant's."""
    p_concl = T.parse(producer["conclusion"])
    taken = set().union(*[_vars(T.parse(a)) for a in producer["premises"] + [producer["conclusion"]]])
    taken |= {c["result"] for c in producer.get("computations") or [] if isinstance(c.get("result"), str)}
    cv_prem = [T.parse(a) for a in converse["premises"]]
    hi = _head_atoms(converse["premises"], head)[0]
    rename = {}
    for v in sorted(set().union(*[_vars(a) for a in cv_prem]) | _vars(T.parse(converse["conclusion"]))):
        if v not in _vars(cv_prem[hi]):
            rename[v] = _fresh(v, taken | set(rename.values()))
    unify = {v: arg for v, arg in zip(cv_prem[hi][1:], p_concl[1:])}
    m = {**rename, **unify}
    others = [T.render(_sub(a, m)) for i, a in enumerate(cv_prem) if i != hi]
    return {**producer, "id": f"{producer['id']}_converse",
            "meaning": f"{producer['meaning']} — read the other way round ({converse['meaning']})",
            "premises": producer["premises"][:1] + others + producer["premises"][1:],
            "conclusion": T.render(_sub(T.parse(converse["conclusion"]), m))}


def _at_depth(atom: str, head: str, depth) -> str:
    t = T.parse(atom)
    return T.render([t[0], str(depth)] + t[1:]) if t[:1] == [head] else atom


def unroll(rules: list[dict], closures: list[dict]) -> list[dict]:
    """The rules for our engine line: each closure made ACYCLIC (see the module notes) and marked ``stage: closure``,
    every other rule unchanged (``stage: query``) except that a premise on a closure's head reads any depth."""
    out = []
    by_name = {c["id"]: c for c in closures}
    for r in rules:
        cl = r.get("closure")
        if not cl:
            heads = [c["head"] for c in closures if _head_atoms(r["premises"], c["head"])]
            if heads:
                taken = set().union(*[_vars(T.parse(a)) for a in r["premises"] + [r["conclusion"]]])
                dv = _fresh("$d", taken)
                prem = r["premises"]
                for h in heads:
                    prem = [_at_depth(a, h, dv) for a in prem]
                r = {**r, "premises": prem}
            out.append({**r, "stage": "query"})
            continue
        c = by_name[cl["name"]]
        head, role = c["head"], cl["role"]
        if role == "converse":
            continue                                     # folded into every producer below
        if role == "input":
            out.append({**r, "stage": "closure"})
            continue
        converses = [x for x in rules if (x.get("closure") or {}) == {"name": c["id"], "role": "converse"}]
        for variant in [r] + [_fold(r, cv, head) for cv in converses]:
            if role == "base":
                out.append({**variant, "conclusion": _at_depth(variant["conclusion"], head, 0), "stage": "closure"})
                continue
            taken = set().union(*[_vars(T.parse(a)) for a in variant["premises"] + [variant["conclusion"]]])
            d = _fresh("$d", taken)
            e = _fresh("$e", taken | {d})
            idx = _head_atoms(variant["premises"], head)
            prem = list(variant["premises"])
            prem[idx[0]] = _at_depth(prem[idx[0]], head, d)
            prem[idx[1]] = _at_depth(prem[idx[1]], head, 0)
            comps = [{"result": e, "op": "+", "args": [d, 1]}, {"result": True, "op": "<", "args": [e, c["depth"]]}]
            out.append({**variant, "premises": prem, "computations": comps + list(variant.get("computations") or []),
                        "conclusion": _at_depth(variant["conclusion"], head, e), "stage": "closure"})
    return out


def stage_of(rule: dict) -> str:
    return rule.get("stage") or "query"


def closure_of(rule: dict, closures: list[dict]) -> str | None:
    """The closure a rule belongs to, or reads the head of; None for any other rule."""
    if rule.get("closure"):
        return rule["closure"]["name"]
    return next((c["id"] for c in closures if _head_atoms(rule["premises"], c["head"])), None)


def substrate_roles(path: str = SUBSTRATE) -> set:
    """The substrate's role heads (Agent, Theme, …)."""
    with open(path, encoding="utf-8") as fh:
        return {h for h, e in json.load(fh)["heads"].items() if e.get("kind") == "role"}


def _concluded_variable(rule: dict):
    """The variable a rule concludes bare or denied — ``$c``, ``(Not $p)`` —, or None."""
    if rule.get("semantics") == "equivalence":
        return None
    concl = T.parse(rule["conclusion"])
    bare = concl[1] if isinstance(concl, list) and len(concl) == 2 and concl[0] == "Not" else concl
    return bare if isinstance(bare, str) and bare.startswith("$") else None


def target_premises(rule: dict, target: str = "pettachainer", roles: set | None = None) -> list[str]:
    """A rule's premises as the target writes them. For upstream master a premise on a ROLE that binds the variable
    the rule concludes bare or denied — ``(Theme $m $c)`` of the continued-state rule — is written under the role's
    CLAUSE HEAD, ``(ThemeClause $m $c)`` (the module doc); every other premise, and every other target, as stated."""
    premises = list(rule["premises"])
    bound = _concluded_variable(rule) if target == MASTER else None
    if bound is None:
        return premises
    roles = substrate_roles() if roles is None else roles
    out = []
    for a in premises:
        p = T.parse(a)
        if isinstance(p, list) and p and p[0] in roles and bound in p[1:]:
            out.append(T.render([p[0] + CLAUSE_SUFFIX] + p[1:]))
        else:
            out.append(a)
    return out


def clause_heads(rules: list[dict], target: str = MASTER) -> dict:
    """Role → its clause head, for every role through which a rule the target runs binds the clause it concludes
    (``target_premises``): the lowering states a CLAUSE filler of such a role under that head as well
    (``tmpl.lower_pettachainer``). In the order the rules state them; empty for a target that needs none."""
    out: dict = {}
    if target != MASTER:
        return out
    roles = substrate_roles()
    for rule in rules:
        if not runnable(rule, target):
            continue
        for v in expand(rule):
            for stated, written in zip(v["premises"], target_premises(v, target, roles)):
                if stated != written:
                    out.setdefault(T.parse(stated)[0], T.parse(written)[0])
    return out


def unwritten(rules: list[dict], closures: list[dict] | None = None, target: str = "pettachainer") -> list[tuple[dict, str]]:
    """The source rules a target's file leaves out, each with the reason: a capability the consumer lacks."""
    return [(r, f"requires {r['requires']}") for r in rules if not runnable(r, target)]


def specializing(rules: list[dict], target: str = MASTER, closures: list[dict] | None = None) -> list[str]:
    """The heads a consumer on upstream master declares SPECIALIZING before it loads anything (the module doc). Two
    kinds of rule have a conclusion with no head of its own there. (1) A rule that concludes a variable bare or denied
    — ``$c``, ``(Not $p)``: the head of every premise that holds that variable as an argument, as the target writes
    the premise (a role under its clause head: ``target_premises`` — a role itself is never declared). (2) A rule outside a
    closure that concludes a class atom whose class is a variable — ``(Member (sk_kin $n $x $y) $n)`` — bound by a
    premise on a closure's head: that head (in the query stage its atoms are stored facts: what the closure stage
    derived). In the order the rules state them, each once; an empty list for a target that needs none."""
    if target != MASTER:
        return []
    out: list[str] = []
    closure_heads = {c["head"] for c in closures or []}
    for r in rules:
        if not runnable(r, target):
            continue
        for v in expand(r):
            concl = T.parse(v["conclusion"])
            bare = concl[1] if isinstance(concl, list) and len(concl) == 2 and concl[0] == "Not" else concl
            premises = [T.parse(a) for a in target_premises(v, target)]
            if isinstance(bare, str) and bare.startswith("$"):
                for p in premises:
                    if isinstance(p, list) and bare in p[1:] and isinstance(p[0], str) and p[0] not in out:
                        out.append(p[0])
                continue
            if r.get("closure"):
                continue                                  # a closure's own rules run in the closure stage
            atoms = concl[1:] if isinstance(concl, list) and concl[:1] == ["And"] else [concl]
            for a in atoms:
                if isinstance(a, list) and len(a) == 3 and a[0] in CLASS_HEADS and isinstance(a[2], str) and a[2].startswith("$"):
                    for p in premises:
                        if isinstance(p, list) and p[:1] and p[0] in closure_heads and a[2] in p[1:] and p[0] not in out:
                            out.append(p[0])
    return out


def rule_classes(rules: list[dict], facts: list[dict], closures: list[dict] | None = None, target: str = MASTER) -> list[str]:
    """The classes the target's rules state or ask of something — on upstream master a class is a predicate, to be
    declared before anything is loaded like every other one (the module doc), and these are the classes no text need
    mention: a class written out in a rule (``(Member $x male)``), and every value a class VARIABLE can take where the
    lexicon gives it — a kinship word's gender (``(KinGender $w $g)`` … ``(Member $x $g)``), the relations a closure
    builds, the words they are read back as. Found by following each variable to the lexicon column that binds it,
    through the heads the rules themselves conclude, to a fixed point. A class variable that a TEXT's statement binds
    (a class carried across a coreference link) adds nothing: the text's own classes are declared with the text."""
    lexicon: dict = {}
    for g in facts:
        for e in g["entries"]:
            for k, a in enumerate(e):
                if isinstance(a, str):
                    lexicon.setdefault((g["head"], k), set()).add(a)
    variants = [v for r in _for_target(rules, closures or [], target) for v in expand(r)]
    derived: dict = {}                                    # (head, argument place) -> the symbols a rule can conclude there
    classes: set = set()

    def values(head, k):
        return lexicon.get((head, k)) or derived.get((head, k))

    changed = True
    while changed:
        changed = False
        for v in variants:
            bound: dict = {}
            premises = [T.parse(a) for a in v["premises"]]
            for p in premises:
                if not (isinstance(p, list) and p and isinstance(p[0], str)):
                    continue
                for k, a in enumerate(p[1:]):
                    if isinstance(a, str) and a.startswith("$") and values(p[0], k) is not None:
                        bound[a] = bound[a] & values(p[0], k) if a in bound else set(values(p[0], k))
            concl = T.parse(v["conclusion"])
            atoms = premises + (concl[1:] if isinstance(concl, list) and concl[:1] == ["And"] else [concl])
            for a in atoms:
                if not (isinstance(a, list) and a and isinstance(a[0], str)):
                    continue
                for k, x in enumerate(a[1:]):
                    if not isinstance(x, str):
                        continue
                    found = bound.get(x) if x.startswith("$") else ({x} if _SYMBOL.fullmatch(x) else None)
                    if not found:
                        continue
                    if a[0] in CLASS_HEADS and k == 1 and not found <= classes:
                        classes |= found
                        changed = True
                    if a is concl or (isinstance(concl, list) and a in concl[1:]):
                        have = derived.setdefault((a[0], k), set())
                        if (a[0], k) not in lexicon and not found <= have:
                            have |= found
                            changed = True
    return sorted(classes)


def _for_target(rules: list[dict], closures: list[dict], target: str) -> list[dict]:
    """The source rules a target runs, staged, the closures unrolled (``unroll``); a rule that requires a capability
    the target lacks is left out (``unwritten``)."""
    return unroll([r for r in rules if runnable(r, target)], closures)


def lowered(rules: list[dict], closures: list[dict] | None = None, target: str = "pettachainer") -> list[dict]:
    """The rules as the target runs them, each ``{"id", "meaning", "reads", "stage", "text"}`` in source order: the
    closures unrolled (``unroll``), a rule pending a capability left out (``unwritten``)."""
    closures = closures if closures is not None else []
    out = []
    for r in _for_target(rules, closures, target):
        for v in expand(r):
            out.append({"id": v["id"], "meaning": v.get("meaning"), "reads": v.get("reads") or [], "stage": stage_of(r),
                        "text": lower(v, target)})
    return out


def render_closure(rules: list[dict], target: str = "pettachainer", closures: list[dict] | None = None) -> str:
    """The closure stage's file: the unrolled closures, forward-chained once over a text's statements with the lexicon
    facts of the seeded rules' file, before a question is asked (``tmpl.reason``)."""
    if closures is None:
        closures = load_closures(rules=rules)
    if target == MASTER:
        lines = list(MASTER_CLOSURE_HEADER)
        for r in lowered(rules, closures, target):
            if r["stage"] == "closure":
                reads = f" (reads: {', '.join(r['reads'])})" if r["reads"] else ""
                lines += [f";; {r['id']}: {r['meaning']}{reads}", r["text"]]
        return "\n".join(lines) + "\n"
    lines = [
        ";; The CLOSURE stage of the catalog's background rules (rules.yaml `closures`), UNROLLED for our engine line —",
        ";; generated by `python -m tmpl.rules`; never edited by hand. The source states each closure as recursive rules;",
        ";; here every closure head carries a depth (0 for a base conclusion, one more per composition, below the closure's",
        ";; bound) and each converse rule is folded into the rules it reads from, so no rule's conclusion feeds its own",
        ";; premises. These rules are FORWARD-CHAINED ONCE over a text's statements, with the lexicon facts of",
        ";; seeded_rules.metta, before a question is asked; what they derive is loaded beside the statements, and the",
        ";; question is asked with seeded_rules.metta alone (a closure rule beside its own conclusions would count them",
        ";; twice). A workaround for our engine line (tmpl.reason), to re-test after the switch to upstream PeTTaChainer.",
        "",
    ]
    for r in lowered(rules, closures, target):
        if r["stage"] != "closure":
            continue
        reads = f" (reads: {', '.join(r['reads'])})" if r["reads"] else ""
        lines.append(f";; {r['id']}: {r['meaning']}{reads}")
        lines.append(r["text"])
    return "\n".join(lines) + "\n"


def render(rules: list[dict], target: str = "pettachainer", facts: list[dict] | None = None,
           closures: list[dict] | None = None) -> str:
    """The consumer's file: the lexicon facts (loaded from the source unless given), then the
    query-stage rules (the closure stage has its own file: ``render_closure``)."""
    if facts is None:
        facts = load_facts(rules=rules)
    if closures is None:
        closures = load_closures(rules=rules)
    if target == MASTER:
        return _render_master(rules, facts, closures)
    lines = [
        ";; The catalog's background rules, lowered for the chainer from rules.yaml — generated by",
        ";; `python -m tmpl.rules`; never edited by hand. Loaded beside the emitted statements by a",
        ";; consumer, never by the parser. Each rule is a deductive implication with an explicit",
        ";; conditional truth value: the positive branch is the rule's reliability, the negative branch",
        ";; (STV 0.0 0.0) carries no confidence, so nothing follows from a failed or denied premise",
        ";; (a branch at (STV 0.0 1.0) would derive the conclusion DENIED, at full confidence). An",
        ";; equivalence (semantics: equivalence) is the chainer's Equivalence link with a plain STV: used in",
        ";; both directions at 2s/(1+s) with the rule's confidence, its denied side denying the other.",
    ]
    pending = [r for r in rules if not runnable(r, target)]
    if pending:
        lines.append(";;")
        lines.append(";; NOT WRITTEN, pending a capability of the chainer (the source states them; a consumer that")
        lines.append(";; can run them lowers them):")
        for r in pending:
            lines.append(f";;   {r['id']} — {r['meaning']} (requires {r['requires']})")
    lines.append("")
    if facts:
        lines.append(";; ===== Lexicon facts: background atoms with no variables, loaded with the rules (never parser output) =====")
        for g in facts:
            reads = f" (reads: {', '.join(g['reads'])})" if g.get("reads") else ""
            lines.append(f";; {g['id']}: {g['meaning']}{reads}")
            for e in g["entries"]:
                lines.append(lower_fact(g, e, target))
        lines.append("")
        lines.append(";; ===== Rules =====")
    for src in unroll([r for r in rules if runnable(r, target)], closures):
        if stage_of(src) != "query":
            continue
        reads = f" (reads: {', '.join(src['reads'])})" if src.get("reads") else ""
        variants = expand(src)
        suffix = f" — {len(variants)} variants, by the matrix event's tense" if src.get("expand") else tensed_note(src)
        lines.append(f";; {src['id']}: {src['meaning']}{reads}{suffix}")
        for r in variants:
            lines.append(lower(r, target))
    return "\n".join(lines) + "\n"


MASTER_HEADER = [
    ";; The catalog's background rules, lowered for UPSTREAM PeTTaChainer master from rules.yaml — generated by",
    ";; `python -m tmpl.rules`; never edited by hand. Loaded beside a text's statements lowered for the same engine",
    ";; (tmpl.lower_pettachainer, target pettachainer-master), never by the parser. Each rule is a deductive",
    ";; implication with an explicit conditional truth value: the positive branch is the rule's reliability; the",
    ";; negative branch is (STV 0.0 0.001) — on this engine a branch at confidence 0 costs a conclusion drawn over an",
    ";; uncertain premise most of its confidence, and a branch at (STV 0.0 1.0) would state the conclusion false",
    ";; without the premise. An equivalence is a BiImplication whose denied side denies the other (this engine has no",
    ";; Equivalence link).",
    ";;",
    ";; BEFORE LOADING ANYTHING, declare the predicates positive-only: set_positive_only_predicate(name) for each name",
    ";; of tmpl.lower_pettachainer.predicates(\"pettachainer-master\") — every head that states something of its",
    ";; arguments (not Member, not the logical links) and the classes these rules themselves state, listed below — and,",
    ";; before each text's statements, for that text's class symbols (the `predicates` of its lowering): declared after",
    ";; the statements they change nothing. Without them this engine",
    ";; answers a question that nothing derives with a prior of low confidence instead of with nothing, and reads a",
    ";; rule backwards as weak evidence.",
    ";;",
    ";; AND DECLARE THE SPECIALIZING PREDICATES listed below, in a logic-config file of your own: this engine's",
    ";; pettachainer/metta/core/logic_configs/pln.metta followed by one !(set-specializing-predicate Head) line a head,",
    ";; passed as PeTTaChainer(logic_config=path). The rules over a sealed clause conclude the term a premise binds",
    ";; (what looks so is taken to be so: (Implication (Look $p) $p)); left unspecialized such a rule matches every",
    ";; goal and uses a question's step budget up. So does the head of a closure (Kin): a rule that reads its",
    ";; relation back as a state concludes a class atom whose class is that relation, and unspecialized it makes an",
    ";; open kind-of question exhaust this engine's stack. Declared through a call instead of the config file, the",
    ";; heads are lost in a query that runs with a timeout. tmpl.answers.chainer builds an engine this way;",
    ";; tmpl.lower_pettachainer.specializing reads the list from this file.",
    ";;",
    ";; A CLAUSE HEAD (listed below as Role=Head). A declaration is per predicate on this engine: EVERY rule premise",
    ";; on a specializing head is read from the STORED statements alone. So a role is never declared — no rule would",
    ";; use a role that another rule derives, and two rules of a text would not chain through an object. The rule that",
    ";; binds the clause it concludes through a role (the continued state: (Theme $m $c)) reads the role's clause head",
    ";; here, (ThemeClause $m $c), and the lowering states every CLAUSE filler of that role under that head as well,",
    ";; directly after its statement and at its truth value: (: clause__<label> (ThemeClause e <clause>) (STV s c)).",
    ";; A statement that is withdrawn takes its clause__ statement with it.",
]
MASTER_CLOSURE_HEADER = [
    ";; The CLOSURE stage of the catalog's background rules (rules.yaml `closures`), UNROLLED for UPSTREAM PeTTaChainer",
    ";; master — generated by `python -m tmpl.rules`; never edited by hand. The source states each closure as recursive",
    ";; rules, which this engine does not answer through, backward or forward; here every closure head carries a depth",
    ";; (0 for a base conclusion, one more per composition, below the closure's bound) and each converse rule is folded",
    ";; into the rules it reads from, so no rule's conclusion feeds its own premises. These rules are FORWARD-CHAINED",
    ";; ONCE over a text's statements, before a question is asked, in an engine of their own: built as the seeded",
    ";; rules' header says, with the lexicon facts of seeded_rules.pettachainer-master.metta, EXCEPT THAT A HEAD THESE",
    ";; RULES THEMSELVES CONCLUDE (Kin) IS NOT DECLARED SPECIALIZING IN IT — this stage derives those atoms, and a rule",
    ";; ground by the stored facts would have no instance. What they derive is loaded beside the statements, and the",
    ";; question is asked with seeded_rules.pettachainer-master.metta alone (a closure rule beside its own conclusions",
    ";; would count them twice). tmpl.reason builds that job, with the step budget the forward run needs on this",
    ";; engine (tmpl.reason.SATURATION_STEPS); tmpl.answers.run_job builds the two engines.",
    "",
]


def _render_master(rules: list[dict], facts: list[dict], closures: list[dict]) -> str:
    """Upstream master's file: the header, what is not written and why, the lexicon facts, the rules."""
    lines = list(MASTER_HEADER)
    lines.append(";;")
    lines.append(f"{SPECIALIZING_LINE} {' '.join(specializing(rules, MASTER, closures))}")
    lines.append(f"{CLASSES_LINE} {' '.join(rule_classes(rules, facts, closures, MASTER))}")
    lines.append(f"{CLAUSE_HEADS_LINE} {' '.join(f'{role}={head}' for role, head in clause_heads(rules, MASTER).items())}")
    left = unwritten(rules, closures, MASTER)
    if left:
        lines.append(";;")
        lines.append(";; NOT WRITTEN for this engine (the source states them; they are lowered for it when it can run them):")
        for r, why in left:
            lines.append(f";;   {r['id']} — {r['meaning']} ({why})")
    lines.append("")
    if facts:
        lines.append(";; ===== Lexicon facts: background atoms with no variables, loaded with the rules (never parser output) =====")
        for g in facts:
            reads = f" (reads: {', '.join(g['reads'])})" if g.get("reads") else ""
            lines.append(f";; {g['id']}: {g['meaning']}{reads}")
            for e in g["entries"]:
                lines.append(lower_fact(g, e, MASTER))
        lines.append("")
        lines.append(";; ===== Rules =====")
    for src in _for_target(rules, closures, MASTER):
        if stage_of(src) != "query":
            continue                                     # the closure stage has its own file (render_closure)
        reads = f" (reads: {', '.join(src['reads'])})" if src.get("reads") else ""
        lines.append(f";; {src['id']}: {src['meaning']}{reads}{tensed_note(src)}")
        for r in expand(src):
            lines.append(lower(r, MASTER))
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="validate rules.yaml and write the chainer's rules file")
    ap.add_argument("--rules", default=RULES)
    ap.add_argument("--out", default=GENERATED)
    ap.add_argument("--check", action="store_true", help="validate and compare with the generated file; write nothing")
    args = ap.parse_args(argv)
    rules = load(args.rules)
    facts = load_facts(args.rules, rules=rules)
    closures = load_closures(args.rules, rules=rules)
    text = render(rules, facts=facts, closures=closures)
    closure = render_closure(rules, closures=closures)
    closure_out = os.path.join(os.path.dirname(args.out), os.path.basename(GENERATED_CLOSURE))
    master = render(rules, MASTER, facts=facts, closures=closures)
    master_out = os.path.join(os.path.dirname(args.out), os.path.basename(GENERATED_MASTER))
    master_closure = render_closure(rules, MASTER, closures=closures)
    master_closure_out = os.path.join(os.path.dirname(args.out), os.path.basename(GENERATED_MASTER_CLOSURE))
    low_master = lowered(rules, closures, MASTER)
    master_note = (f"upstream master: {sum(1 for x in low_master if x['stage'] == 'query')} lowered, "
                   f"{sum(1 for x in low_master if x['stage'] == 'closure')} in the closure stage, "
                   f"{len(unwritten(rules, closures, MASTER))} not written")
    low = lowered(rules, closures)
    n = sum(1 for r in low if r["stage"] == "query")
    nc = sum(1 for r in low if r["stage"] == "closure")
    nf = len(statements_of(facts))
    pending = [r["id"] for r in rules if not runnable(r)]
    note = f", {len(pending)} pending the chainer's {', '.join(sorted({r['requires'] for r in rules if not runnable(r)}))}" if pending else ""
    if args.check:
        current = open(args.out, encoding="utf-8").read() if os.path.exists(args.out) else ""
        current_c = open(closure_out, encoding="utf-8").read() if os.path.exists(closure_out) else ""
        current_m = open(master_out, encoding="utf-8").read() if os.path.exists(master_out) else ""
        current_mc = open(master_closure_out, encoding="utf-8").read() if os.path.exists(master_closure_out) else ""
        fresh = current == text and current_c == closure and current_m == master and current_mc == master_closure
        print(f"{len(rules)} rules ({n} lowered{note}; {nc} in the closure stage; {master_note}) + {nf} lexicon facts valid · "
              f"generated files {'fresh' if fresh else 'STALE'}")
        return 0 if fresh else 1
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    with open(closure_out, "w", encoding="utf-8") as fh:
        fh.write(closure)
    with open(master_out, "w", encoding="utf-8") as fh:
        fh.write(master)
    with open(master_closure_out, "w", encoding="utf-8") as fh:
        fh.write(master_closure)
    print(f"wrote {os.path.relpath(args.out, TEMPLATES)} ({len(rules)} rules, {n} lowered{note}; {nf} lexicon facts), "
          f"{os.path.relpath(closure_out, TEMPLATES)} ({nc} closure rules), "
          f"{os.path.relpath(master_out, TEMPLATES)} and {os.path.relpath(master_closure_out, TEMPLATES)} ({master_note})")
    if args.out == GENERATED:
        from . import manifest as MF
        print(f"manifest {MF.write()['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
