# Logical templates — the catalog

Parsing as recognition: a blind parser fills pre-defined templates; code renders the atoms.
The legacy parser line (`prompt.txt`, `seeded_rules.metta`, the regression harness) lives at the git tag `legacy-line`; nothing here depends on it.

| path | what |
|---|---|
| `catalog/<id>.yaml` | one template per file: trigger, slots, mints, emits, notes, examples (`shown` / `held_out`) |
| `catalog/_general.yaml` | the shared prompt text: intro, output contract, identifiers, lemmas, abstain rule, gap codes, issue codes |
| `atom-type-substrates.json` | the typed substrate, hand-maintained; rendered to `generated/ATOM-TYPE-SUBSTRATES.md` (review) and `generated/atom-types.metta` (PeTTa declarations) |
| `generated/PROMPT_CATALOG.txt` | the parser's instruction set, rendered from the catalog; never edited by hand |
| `generated/MANIFEST.json` | the catalog's VERSION MANIFEST: the hashes of the templates, the prompt (and its body), the substrate and its declarations, the rules and their lowered form, and the emitter code (`tmpl/validate.py` and the package modules it imports — the runners and tools are outside it), under one twelve-digit id; rewritten by `render_prompt`, `gen_substrate` and `rules`; its id is stamped into each record a `collect` stores (`manifest_id`) and into each `score` summary, which counts the records whose version differs (stale) or predates the stamp (unstamped) |
| `tmpl/manifest.py` | computes, writes and checks the manifest (`python -m tmpl.manifest [--check]`) |
| `tmpl/coverage.py` | the §7.4 coverage instrument: `sample` draws a stratified sample of natural text from `datasets/prepared/` into `datasets/sample/`, `parse` sends it one sentence per call (resumable, the manifest id stamped), `report` validates every reply and writes `datasets/sample/COVERAGE.md` — the parse rate per source, the gap-code and unmapped-span histograms, the fired templates, the validator's lints (a silent drop: a sentence otherwise covered whose quotation's content is missing, `quotation-content-missing`, is partial; a covered sentence with `content-unaccounted`, advisory, stays covered; both counted apart); the sample is watched by the suite's leak check, never a regression sentence |
| `tmpl/catalog.py` | loader and structural checks |
| `tmpl/emit.py` | generic emitter: instances → statement RECORDS (label, term tree, truth as numbers, template, instance) + the symbols' types as data, and the same as text, in the emitter's own notation (`tmpl/lower.py`), under `statements` / `declarations` / `detail`; a statement the text already stated at the same truth value is written once, under the first name (two names for one statement reach a reasoner as two pieces of evidence) |
| `tmpl/lower.py` | what the LOWERINGS share — a term as text: `Str` (a string literal among a term's leaves), `render(term)` (the term as a MeTTa s-expression), `fmt_num`, `leaves(term)` (the term as an s-expression reader sees its text: for consumers that work on token trees) — and where the typed substrate is (`SUBSTRATE`) —, and THE NOTATION: the emitter's records as text with nothing of a consumer in it (`statement(record)`: `(: label term (STV s c))`; `declarations(types, functions)`: `(: symbol Type)`, `(: stem (-> Atom … Type))`; `notation(emitted)`; `query(pattern)`: `(: $prf pattern $tv)`; `question(asked)`), which the emitter's callers, the stored suite records, the type check and the tests read, and which no consumer loads as it stands. A lowering writes the emitter's records for ONE kind of consumer and is a module of its own: `tmpl/lower_pettachainer.py`, `tmpl/lower_clerk.py` |
| `tmpl/lower_pettachainer.py` | the LOWERING FOR PETTACHAINER: records → that engine's syntax (the term syntax and the emitter's notation are `tmpl/lower.py`). One target, named in every call: `pettachainer-master` (upstream PeTTaChainer master, a parse's statements). A call without a target is refused — it used to write the text of the engine line this repository ran before, which is retired (its target name, `pettachainer`, is refused too), and that text is now the notation's. That engine takes a class as one symbol, so each narrowed class `(Narrow report (Mod progress))` is written as one class symbol (`report__mod_progress`) and what its term said comes beside the statements as `definitions` — `(Inheritance report__mod_progress report)` (a kind of its noun) and `(NarrowBy report__mod_progress (Mod progress))` (one per restriction) — to be loaded with them: `lower(emitted, "pettachainer-master")`, where `emitted` holds the `records`, `types` and `functions` that `tmpl.validate.inspect` returns. A consumer's own names for a parse's symbols (one symbol for a name across its texts, a per-text suffix) go in as `symbols={"sk_brackenford_1": "brackenford"}` and are applied before the classes are named, so a class narrowed by that individual is `report__mod_brackenford` in every text; a class's restrictions come in one canonical order (an adjective before a noun, each alphabetical). A rule the TEXT states (an `Implication` record: a generic, a conditional, a default) is written there with an explicit conditional truth value, `(CTV (STV s c) (STV 0.0 0.001))`, as the background rules are: given the emitter's plain `(STV s c)` that engine answers nothing when a question joins the rule's conclusion with a stored fact. A role whose filler is a CLAUSE (the Theme of "The mill remained closed") is stated a second time there under the role's clause head, directly after its statement — `(: clause__<label> (ThemeClause sk_remain_1 (Past (Member sk_mill_1 closed))) (STV 1.0 0.99))` —, for the one rule that derives the clause: a declared head is read from the stored statements alone by every rule of that engine, so the role itself is never declared (two rules of a text would no longer chain through an object), and a consumer that withdraws a superseded statement withdraws its `clause__` statement with it. A query is lowered the same way, and two atoms of one role on one state — one filler stated, one asked: "who is Yusra married to" — are said to differ there (that engine lets both bind to one stored atom). The background rules for that target are `generated/seeded_rules.pettachainer-master.metta` (`tmpl/rules.py`); `predicates("pettachainer-master")` lists what the consumer declares positive-only before loading — the heads that state something, and the classes the rules themselves state — and `specializing("pettachainer-master")` the heads it declares specializing. Another spelling for that engine is a new target here, and another kind of consumer a lowering module of its own (`tmpl/lower_clerk.py`): never a branch in the emitter |
| `tmpl/lower_clerk.py` | the CLAIM FORMS: a parse's records → the claim proposals of a consumer of another kind — an intake whose "Clerk" keys, prices and records claims by who said them. `proposals(item, catalog, speaker=…, utterance_time=…, text=…, bindings=…)` → that consumer's records — ONE term a claim, the words of the text it came from (`parsed_region`, from the instances' spans) and one number, how firmly the text asserts it (a flat statement 0.93, a denial the positive term below one half, a hedge in between; how much — every, most, no — goes into the term; our confidence is not carried) — and beside them `detail`, `folded`, `kept`, `not_carried`: every record of the parse is in exactly one place. An event with its roles, its time and its place is one claim, `(exists ($e) (and (laugh $e) (agent $e marisol-1) …))`, a state a predicate, a rule a `forall`; a claim is written whole or kept whole, and a text's other claims go out without it. A form that notation does not teach is written with a predicate of ours and marked (`own_heads`); a word of that notation's own (a degree, a habit, equal; a coined `OnlyIf`) never stands as one — its admission refuses a whole submission for one such term, so that claim is kept with the reason and the others go out; an alternative (our `Or`) is that notation's own `or`, inside the one claim of what the alternatives are about |
| `tmpl/blocks.py` | the SENTENCE-BY-SENTENCE MODE (prefix causality): a text's sentences parsed in order, each call given the earlier sentences and their instances (qualified ids `s<k>.<id>`) as CONTEXT (a reference is read only where a slot can hold one: a name that starts with `@` stays a name); one symbol table per block (each prefix emitted as one item), each sentence's record = what its prefix states that no earlier record holds (a statement is what it states — a rule's variables under any names — at its truth value), `available_from` its index; when a sentence changes or drops an earlier statement the earlier record keeps what it said and the sentence's record lists it under `supersedes` (`{label, k, by}`), the statement that takes its place comes under a label of its own (`<label>__r<k>`: a label names one statement of its block) and a `revision-needed` finding counts them — `standing(records, k)` is what a consumer that withdraws holds, exactly the text so far; a sentence that itself denies, replaces or takes back an earlier claim says so in a `revision` instance, and its record holds the link under `revisions` (kind, certainty, the earlier instances, what stands in the claim's place) — the claim's statements come under `supersedes` only while the parser is certain; each record carries its sentence's `unmapped` spans and `issues` and, unless `lint=False`, the validator's lints of the sentence among its findings; a QUESTION sentence's record its query (no statement; its instances never join the prefix); `python -m tmpl.blocks parse --sample … --out …` walks the blocks (resumable; blocks in parallel, never the sentences of one), `records` prints the per-sentence records |
| `tmpl/query.py` | the QUESTION FORM (literal parsing): a question's instances — the `wh` template's asked words in the slots they ask about, one `question` instance — → its QUERY: the asked words as answer variables (`$who`), the events, indefinites and unresolved names as variables bound by their own atoms, a context's referent named by its symbol through the question's coref; one reading per option of a choice question and per outcome of a lexicon test on an asked word; a comparison class's definition carried beside the pattern |
| `tmpl/reason.py` | the reasoning setup (two workarounds for the engine, upstream PeTTaChainer master): the RESOLVED VIEW (certain coref links merged into one symbol per person, for reasoning only; the records unchanged), the rules split by stage (lexicon facts, the closure stage, the query stage), a question's engine job (saturate the closure, then ask) — the view's statements and the queries in that engine's spelling, what the engine is told before it loads them, and the forward budget its closure stage needs (`SATURATION_STEPS`) —, `python -m tmpl.reason jobs` / `report` for blocks that end with a question |
| `tmpl/answers.py` | the engine's proofs for a query → the asked variables' bindings → answers grouped by referent (names through the coreference links, classes, what is said of a time), every proof kept; pure Python, so `python -m tmpl.answers run JOB OUT` asks the queries inside the engine's environment; `chainer(predicates, specializing)` builds an engine as a consumer on upstream master does (below), and a job that names its `predicates` is loaded in that engine's order |
| `tmpl/render_prompt.py` | catalog → instruction set |
| `tmpl/typecheck.py` | C9: statements type-checked against the substrate with PeTTa |
| `tmpl/wellformed.py` | WHAT A STATEMENT MUST BE, with no engine: the type check's structural half — no empty term or bundle (`(And)`), no head with nothing under it, no head with a number of arguments it does not declare (outside the positions typed `Atom`), no leaf that is not one of the notation's (an instance reference, a slot's placeholder, `None`). THE DEFAULT MODE's emitter holds every statement to it as it adds it and refuses the reply with the stating instance named; THE IMPROVISE MODE writes such a statement as it comes (`emit(..., well_formed_only=False)`, asked by `tmpl/partial.py`) and the validator puts a `not-well-formed` finding beside it, with the type check's `type` finding where that check reaches it. Tests: `python tests/test_wellformed.py` |
| `tmpl/validate.py` | post-parse validator: contract, emitter checks, graph lints, C9 |
| `tmpl/marks.py` | THE IMPROVISE MODE'S MARKS ON THE STATEMENTS: for each statement the parser's notes (an instance it stretched) and the reply's own templates of the instances it is written from — its own and those written inside it (the emitter's `holds`: a negation has no symbol, so no statement names the one inside it). Fields beside the statements, for a consumer's own checks: nothing is stated differently for a mark. The default mode has none |
| `tmpl/partial.py` | THE IMPROVISE MODE'S EMISSION: it goes on without what the emitter cannot write and reports it (`left_out`) — the smallest piece where the claim still follows without it, else the whole claim; an instance of no template with everything it names — so that what is stated never says more than the whole reply would have said. The default mode does not use it |
| `tmpl/tally.py` | THE TALLY of a set of parse records: what the catalog could not carry, counted — the templates the parser declared of its own (the improvise mode), by SHAPE (its kind and the catalog heads it writes with: twelve names for one construction are one line), the catalog templates it says it stretched, the words reported unmapped by gap code, the pieces left out, the remarks on the instructions by the place they name. `python -m tmpl.tally RECORDS… [--json] [--names] [--top N]` (run records as the parse command writes them, `.json` or `.jsonl`). NOTHING OF A TEXT IS PRINTED — every key is a word of the catalog — so a team with private texts can pass the result on; `--names` adds the parser's own names (its templates' ids and titles, the heads it coined), which may echo the texts |
| `tmpl/suite.py` | suite runner: `check` · `collect` · `score` |
| `PROPOSING.md` | the BRIEF for a proposed catalog change, to hand to whoever works one out — a person or an agent — with the target sentences: what is given, the limits, the work in order, and the hand-back (a patch, the targets file, the check's report, a report in a fixed shape). It covers the half that needs no model call; the parses under the changed prompt and the decision are the maintainer's |
| `CONVENTIONS.md` | what decides whether a representation belongs in the catalog: what a parse is, what a statement may say, how the constructions are written, what a template is, examples and cases, the prompt's cost; its `case:` blocks are checked against the emitter by `tests/test_propose.py` |
| `tmpl/propose.py` | the FREE CHECK of a proposed change — this tree against a base, no model call: what a proposal may change, the generated files fresh, `suite check`, EVERY STORED RUN RECORD scored and every example emitted under both trees (a difference outside the templates the proposal touches fails; inside them it is listed, to be accounted for), C9, the lowerings, each target sentence's intended reading and verdict, the tests. It writes `CHECK.md` and `check.json`, the same bytes on a second run, so a received proposal is checked by running it again; `show --reading <file>` prints what one hand-written reading gives, after its context, before the whole check is run; `regenerate` runs the generators in the order a change needs; `accept` is the maintainer's first step with a proposal that was handed back — its patch is refused when it reaches beyond a proposal's data files (template files, the shared prompt text, the substrate, generated files), else its sources are applied to a fresh clone of the base, the generated files are made there, the check is run again and the two reports are compared; `tmpl/_propose_rows.py` is its worker, run inside each tree |
| `tmpl/gen_substrate.py` | substrate source → review document + declarations |
| `tmpl/refresh_illustrations.py` | rewrites every example's `emitted:` / `declarations:` block from the emitter (after any emitter or template change) |
| `suite/raw/<template>/` · `suite/out/` | stored run records · scores, summary, `REPORT.md` |
| `../semantic-parse.py` | one sentence → instances via an LLM, validated |
| `rules.yaml` | the catalog's background rules in a consumer-neutral form: premises, conclusion, arithmetic steps, reliability, semantics (a change's named result holds afterwards; a coref link carries a mention's roles to its antecedent; a reciprocal state reaches the parts of the group that bears it; dates from the reference time or from the time of an event an offset is anchored on, …) |
| `tmpl/rules.py` | validates `rules.yaml` (heads in the substrate — a skolem function term such as `(sk_sym $s)` in a conclusion mints a dependent individual —, variables bound, truth in range) and lowers it for a consumer; a rule over a sealed clause expands per matrix tense, a rule over a stated fact that a clause may put in the past or the future names it as `tensed` and also stands for its past and future variants (`id_past`, `id_future`: the fact and the conclusion under `(Past …)` / `(Future …)`, as reliable as the rule); a rule over TWO such facts lists both and states `tensed_truth` — its variants read both under the one tense as a DEFAULT at (0.9, 0.7), since two past statements need not have held together: a stated fact overrides it and a band query tells it from one, and no variant mixes a past fact with a flat one; a variant writes its facts under the tense FIRST and its other premises after them (measured on upstream master: six past comparison questions in under 5 s that way, in 209 s with the lexicon premise or the identity link first; the five rules that read such a fact beside a link or a lexicon fact are written in that order as well, for a milder form of the same cost) —, and a rule that `requires` a capability the consumer lacks (concluding a term a premise binds; naming the event inside such a term; evidence tracking — counting once a conclusion that two proofs reach from the same statements) is listed as pending in the generated file instead of written; its `facts` section holds the background lexicon (the poles of a dimension, unit factors to a canonical unit, dimension scales) as ground statements written before the rules; a rule with `semantics: equivalence` (a symmetric relation read from either side) lowers to a two-way conditional (a `BiImplication`), used in both directions, a denied side denying the other; a `closures` entry names a family of RECURSIVE rules by the relation they build (kinship: `Kin`), stated as meant (base, converse, compose), and the lowering UNROLLS it — a depth slot (0 stated, one more per composition, below the closure's `depth`), each converse folded into the rules it reads from — into the acyclic CLOSURE STAGE, `generated/closure_rules.pettachainer-master.metta`, forward-chained once before a question (`tmpl/reason.py`; a workaround, to re-test when the engine answers through recursive rules); the one target is `pettachainer-master` (upstream PeTTaChainer master): a rule's negative branch is `(STV 0.0 0.001)`, the rules that conclude a sealed clause's term are written, the file's header names the heads a consumer must declare SPECIALIZING for them (`specializing`: the head of the premise that binds what such a rule concludes) and the classes the rules themselves state (`rule_classes`), and lists the rules that are not written for that engine: the two that carry a tense onto a sealed clause's event, and three link rules; `stated(rule)` is a rule in the emitter's notation, as the source states it — what the type check reads |
| `generated/seeded_rules.pettachainer-master.metta` | the rules for upstream PeTTaChainer master (233 lexicon facts, 191 rules), to be loaded beside statements lowered for the same target (`tmpl.lower_pettachainer`) into an engine that was told two things first: the predicates declared positive-only (`tmpl.lower_pettachainer.predicates("pettachainer-master")`) and the specializing heads in a logic-config file (`tmpl.lower_pettachainer.specializing("pettachainer-master")`; `tmpl.answers.chainer` does both); never edited by hand; `tests/test_rules_engine_master.py` checks it on that engine (the values of a role carried across a coreference link, a chain of places, a computation, a continued state, what looks so; no answer for what nothing derives; a query with a timeout), and `tests/test_rules_engine.py` is the battery over it |
| `generated/closure_rules.pettachainer-master.metta` | the CLOSURE STAGE for upstream master: the kinship closure unrolled (13 rules), forward-chained once over a text's statements before a question is asked, in an engine of its own (`tmpl.reason`, `tmpl.answers.run_job`); never edited by hand; `tests/test_query_engine.py` asks its kinship questions through it on that engine |

## Recipes

    P=python            # an environment with pyyaml (and petta for the type checker)
    cd templates
    $P -m tmpl.gen_substrate                                 # after editing atom-type-substrates.json
    $P -m tmpl.render_prompt                                 # after ANY catalog edit → generated/PROMPT_CATALOG.txt
    $P -m tmpl.refresh_illustrations                         # after an emitter change: the examples' illustration blocks
    $P -m tmpl.rules                                         # after editing rules.yaml → generated/seeded_rules.pettachainer-master.metta and closure_rules.pettachainer-master.metta (--check: validate only)
    $P -m tmpl.suite check                                   # catalog-wide checks, no LLM call
    $P -m tmpl.propose regenerate                            # all of the generators above, in the order a change needs
    $P -m tmpl.propose check --base <commit> --out <dir>     # a proposed change against its base, no LLM call (PROPOSING.md)
    $P -m tmpl.propose accept --handback <dir> --work <dir>  # a proposal handed back: its patch on a fresh clone, the check again
    $P -m tmpl.suite collect --template <id> --runs 3 \
        --provider google --model gemini-4-argon --effort low    # one call per held-out case and run
    $P -m tmpl.suite score --template <id>                   # or --all → suite/out/REPORT.md
    $P ../suite.py <check|collect|score> …                   # the same runner from any directory
    $P ../semantic-parse.py "<sentence>" --atoms             # one parse, validated, atoms shown
    $P ../semantic-parse.py "<sentence>" --statements-only   # only the statements, one per line: the chainer's input
    $P ../semantic-parse.py "<sentence>" --reference-time today   # the anchor `now` gets the date's calendar fields
    $P ../semantic-parse.py "<sentence>" --mode improvise --atoms # full coverage asked for: the nearest template instead of `unmapped`
    for t in tests/test_*.py; do $P $t; done                 # the four engine test files among them run where $P has upstream PeTTaChainer master installed (about an hour more), and are skipped elsewhere
    for t in test_lower_pettachainer_engine test_rules_engine_master test_query_engine test_rules_engine; do   # on upstream PeTTaChainer master, with its own python
        (cd <upstream PeTTaChainer checkout> && .venv/bin/python $PWD/tests/$t.py); done

### Catalog (one template per file) and the generic emitter

- `catalog/<id>.yaml` is a whole template: trigger (construction, boundary), slots with their
  substrate class (`attaches: true` on a filler makes the instance an attachment rendered wherever its head is, never listed in a scope's `over`;
  `alternatives: true` on a refs slot makes each instance it lists an ALTERNATIVE, a bundle of its own — `{slot|apart}` renders one term each, spliced into the shape, and where the alternatives are one predication but for one participant their event is one symbol and `{slot|shared}`, under `each`, states what they share — and lets the slot list the attachments of ONE head in place of clauses, as the alternative template's `options` (`(Or {options|apart})`);
  `withdraws: true` on a refs slot names what its instance TAKES BACK, a claim the text made before (a predication, a scope, a rule, or one attachment of a head): what the slot holds is stated nowhere else, and what no shape of the instance renders is withdrawn — no statement is written from it, and the emission names it under `withdrawn`, never under `unstated`; with `consumes_when: <condition on the instance's slots>` the slot holds what it names only while the condition is true and otherwise only points at it; a claim that something else holds is not taken (the emission's `revisions` says what was taken and what was not, and why), as the revision template's `target` (`consumes_when: "certainty == certain"`, and `(Not {target})` for a denial);
  such a slot may name an instance that takes back in its turn: `restores_when: <condition on the instance's slots>` — while it is true and no shape writes the slot — UNDOES that instance's taking, so that what it had taken stands as it stood, and a list slot marked `in_place_of: <the slot>` names what its instance put in the place of what it took, which goes with the instance when it is taken back; taking back all that an instance had put in place undoes it likewise (the revision template: `restores_when: "kind == withdraws"` on `target`, `in_place_of: target` on `by`); a shape over an instance that takes back and writes no statement of its own is not written — the instance takes nothing and says why;
  `bare_content: true` on a refs slot lets the clause under it fill no participant, as under an imperative;
  `as_state: true` on a filler slot lets it name a flat (on-demand) predication as the STATE of its holding, as a filler of class Event does — the comparative's two sides (had been in Aldmoor longer than Teodor: two place predications, their states compared); a filler slot without it refuses a clause that mints no symbol;
  `staged_by: <enum slot>` on a filler slot writes the filler as `(Stage filler tense)` when that slot holds another tense than the instance's own `tense` — the comparative's standard as it was then (taller than Marisol was: `(More tall x (Stage y past))`); a referent only, an event or a state carries its own tense;
  `made_of: <list slot>` on a referent template says the referent is nothing but the instances that slot names, each by its id (the conjoined template's `members`: coordinated names that act as one) — it is presupposed exactly when they all are, they are placed where it is mentioned, and a rule that binds it binds its indefinite members with it;
  `when_empty: {stem: <word>, like: <filler slot>}` on an optional filler slot gives the slot, where the text leaves it empty, an unknown of the instance's own — a symbol minted from the stem, of the kind of what the other slot holds (the comparative's `standard`: `sk_standard_1` in "the bracket is sturdier");
  `through_denial: true` on a refs slot with `as_variable: true` lets the slot name a NEGATION: the clauses it denies are the slot's variable clauses, written under the `Not` (a denied condition — if … not, unless, a denied relative clause on a class); with it, `denied_tenses: [past, future]` writes the rule once more for each listed tense while a denied clause leaves its tense open (the records `<id>_implication_2`, `_3`: a stated denial carries a tense, and a rule with none is not met by it), and `denial_when: <condition on the instance's slots>` REQUIRES a negation in the slot while the condition is true — an instance that names the clause itself is refused (the conditional's `denial_when: "word == unless"`: the unless-clause named bare would read as the opposite rule);
  `participant: false` on an optional filler keeps it out of the bare-predication lint, as class-property's restriction, and `participant: true` on a refs slot lets a filled clause count as the participant, as adjective-complement's quality of an action),
  `mints` (`stem` / `literal` / `symbol: <slot>` with `constant` / `variable`; `also` for extra classes; `on_demand: true` mints the symbol only when another instance names this one as its event, and a shape with `if_minted: true` renders only then — the state of an anchored copular, locative, degree, comparative, class-statement, part-whole or measure clause), `emits` shapes
  (`if_filled`, `each`, `when` — slot tests, or `slot in name` / `slot not in name` against a list of the template's `lexicon:` section, a fact about the words applied by the emitter and never judged by the parser —, `project` — and on a projected `if_filled` shape `resolves: <slot>`: the link the shape writes is the RESOLUTION of the word that slot holds, so a question leaves the link out of its pattern and is asked with the resolved word in the slot, its reading carrying the link's certainty (the measure's understood unit, `tmpl/query.py`) —, `within: <refs slot>` for a shape rendered inside that slot's bundle under its
  skolem substitution; `states: true` on a rule shape renders it as the rule over the condition's STATE — the on-demand predications in an `as_variable` / `state_variable: true` refs slot become `(Holds $s …)` binders and those in the skolemized consequent state functions `(sk_cold $s)`, a within shape with `states: true` (`each` for one per condition) placing the consequence During it; `state: true` marks the Holds shape that stands for an on-demand predication inside such a rule —
  skolem substitution — a rule's consequent gaining `(Time (sk_swim $t) $t)`), `one_of` / `any_of` slot groups, notes,
  `examples.shown` / `examples.held_out`. A sentence another template abstains on is claimed in the SAME
  section (shown or held-out), or `check` reports a leak.
  `python -c "from tmpl import catalog; catalog.load()"` checks the structural invariants.
- `tmpl/emit.py` renders instances through the shapes (nothing template-specific in code) into records, and a lowering
  writes them in one consumer's syntax: `tmpl/lower_pettachainer.py` for the engine (`tmpl/lower.py` holds the term
  syntax the lowerings share);
  `from tmpl import emit; emit.emit(item)` → statements + declarations. Tests: `python tests/test_emit.py`.
- `tmpl/lower_clerk.py` writes a parse for a consumer that is no engine: an intake that keys and prices CLAIMS by who said
  them. `from tmpl import lower_clerk; lower_clerk.proposals(item, speaker="narrator",
  utterance_time="2026-12-02T09:00:00+08:00", text=…)` → that consumer's claim records and an account of every record of
  the parse: in a claim, inside a claim's term (`folded`), kept for lack of a form with the reason (`kept`), or not
  carried by design (`not_carried`). The module doc lists the forms. A parse made in the improvise mode goes in as the
  reply is, `lower_clerk.proposals(reply_with_its_text, speaker=…, utterance_time=…, mode="improvise")`: the templates it
  declares are read, what the emitter cannot write is left out (`left_out`), and a head this module has no form for goes
  out under its own name, marked as ours (`own_heads`) — in the default mode such a head is kept with its claim, as ever.
  In that mode each claim's `detail` also says `improvised` and `own_templates`: the parser's notes and the reply's own
  templates of the instances the claim's records are written from (`tmpl/marks.py`; pass the run record's notes as
  `notes=record["improvised"]`); an entry of the other buckets says the same of its record when there is any.
  Whether that consumer's own checker admits the claims
  is measured with its code, outside this repository. Tests: `python tests/test_lower_clerk.py`.
- A consumer on PeTTaChainer (upstream master) loads a parse in this order; the order matters,
  since a predicate declared after the statements about it changes nothing there:

      h = answers.chainer(                                          # once for the knowledge base, before anything is loaded:
          lower_pettachainer.predicates("pettachainer-master"),     # what the engine is told (below)
          lower_pettachainer.specializing("pettachainer-master"))
      for st in rules:                                              # the "(: …" lines of generated/seeded_rules.pettachainer-master.metta
          h.add_atom(st)
      res = validate.inspect(reply, catalog, text=text)             # one parsed text (for an improvise parse:
                                                                    # imagine=True, notes=record["improvised"])
      low = lower_pettachainer.lower(                               # names: its own symbols for the parse's, or None
          {"records": res["records"], "types": res["types"], "functions": res["functions"], "heads": res.get("heads"),
           "marks": res.get("marks")},                              # an improvise parse's marks: back under low["marks"]
          "pettachainer-master", symbols=names)
      for name in low["predicates"]:                                # the text's class symbols (and the heads an improvise
                                                                    # parse coined: `heads`), BEFORE its statements
          h.set_positive_only_predicate(name)
      for st in low["statements"] + low["definitions"]:
          h.add_atom(st)

  `answers.chainer` tells the engine two things. (1) Every name of `lower_pettachainer.predicates` is declared positive-only
  (`h.set_positive_only_predicate(name)`): the heads that state something of their arguments and the classes the
  background rules themselves state (a kinship word's gender, the relations the kinship rules build). (2) The heads
  of `lower_pettachainer.specializing` — ThemeClause, Counterfactual, the seven appearance heads and Kin — are declared SPECIALIZING, in a
  logic-config file: that engine's own `pettachainer/metta/core/logic_configs/pln.metta` followed by one
  `!(set-specializing-predicate Head)` line a head, passed as `PeTTaChainer(logic_config=path)`. The rules over a
  sealed clause conclude the term a premise binds (what looks so is taken to be so: `(Implication (Look $p) $p)`);
  unspecialized such a rule matches every goal, and beside the other rules a question's step budget is used up
  before anything is derived; and a rule that reads a kinship relation back as a state concludes a class atom whose
  class is that relation, which unspecialized makes an open kind-of question exhaust the engine's stack. A consumer
  that builds its engine itself writes the same file: declared through a call
  (`!(set-specializing-predicate Look)`) the heads are lost in every query that runs with a timeout — the engine's
  default —, whose fresh process loads the config file and replays the Python-level settings only.

  In the sentence-by-sentence mode the same holds per sentence: each record of `blocks.block_records` carries its
  `records`, `types` and `functions`, so it is lowered, its `predicates` declared and its statements loaded as the
  sentence becomes available. A definition that two texts share (`kind__report__mod_progress`) keeps its name: loaded
  again under the same name it is a restatement, under another name that engine counts it as new evidence.

      prior, _ = blocks.walk(block, blocks.read_replies(parsed))    # one text's parsed sentences, in order
      for rec in blocks.block_records(prior, catalog, reference_time="2026-03-14"):   # the text's date, when known
          if rec["status"] != "ok" or rec.get("kind") == "question":
              continue                                              # malformed: rec["findings"] say why; a question: rec["question"]
          low = lower_pettachainer.lower(
              {"records": rec["records"], "types": rec["types"], "functions": rec["functions"], "heads": rec.get("heads"),
               "marks": rec.get("marks")},
              "pettachainer-master", symbols=names)
          for name in low["predicates"]:
              h.set_positive_only_predicate(name)
          for st in low["statements"] + low["definitions"]:
              h.add_atom(st)                                        # rec["supersedes"] names what no longer stands (below)

  What a record tells beside its statements:
  - `unmapped` — what the parser could not carry, as it reported it: `{span, code}`, the code one of the gap codes
    G00–G14 (`catalog/_general.yaml`, `gap_codes`); `issues` — its reports on the instructions themselves. Both are
    the parser's own words. `findings` hold what the validator found for the sentence, by `kind`: among them
    `content-unaccounted`, the content words that no span reaches — neither parsed nor reported, a silent drop —,
    advisory like every kind in `validate.ADVISORY_LINTS`: listed, never a failure. Two kinds mark a parse whose
    statements can say MORE than the text once they are loaded: `mention-several-antecedents` (one pronoun — "them" —
    linked as identical to two things, so the link rules give each the other's facts; the catalog's form is one link
    per thing marked `part`, emitted as `(PartOf thing pronoun)`) and `rule-outside-scope` (a
    per-member rule stated outside the command, belief, denial or other scope that holds what it restates: it says
    each member IS handled where the text only asks for it, reports it or denies it; under a scope that commits to
    its content — a factive verb, "manage to" — only the rule's place is wrong). An advisory pair,
    `rule-part-unmapped` and `denial-part-unmapped`, marks a statement for which the instructions turn the
    entailment test round — one over a class or under a condition (a class statement, a rule, a conditional), or a
    denial (a negation, a prohibition, an "unlikely") — that is kept while a part of its own clause is among the
    `unmapped` spans: when that part narrows the statement the statement says more than the text, and when it does
    not (a degree word, an added example) the parse is faithful — the reader of the finding decides. Not listed: a
    rule over the members of one group, "former" on a noun, a span inside the phrase of a particular thing, a gap
    code for what states nothing. One kind marks a statement that
    says the OPPOSITE of its text: `denial-not-stated` (an "unlikely" or a class statement with "no" held by a report,
    a belief or a condition is written there as its term alone, without the strength that denies it; a RULE over
    "no …", "few …", "never" is written there with the denial in the term, `(Implication A (Not B))`). The record keeps its status and its
    statements as parsed — nothing is repaired, and whether to load them is the consumer's choice. `lint=False`
    leaves the lints out.
  - `supersedes` — reading this sentence changed what an earlier one stated: "Bring an anvil." states the anvil inside
    the command, and once "It is rusty." refers to it, that it is an anvil is stated outside and the command is
    restated without it. Each entry is `{label, k, by}`: the earlier statement's label, the sentence whose record holds
    it, and the label in this record of the statement that takes its place (`None` when none does: a claim that a
    later sentence negates now stands inside the negation). The earlier record is never rewritten, and a label names
    one statement of its block: the statement that takes a label's place is `<label>__r<k>`. A consumer that withdraws
    the superseded statements holds exactly what the text so far states (`blocks.standing(records, k)`); one that
    cannot keeps the earlier form beside the later one. A `revision-needed` finding counts the entries. An entry
    that a link of the sentence caused (next item) also holds `revision`, the id of that link.
  - `revisions` — the sentence itself denies, replaces or takes back an earlier claim ("That is false.", "No, he lent
    it.", "Forget that."): one entry per `revision` instance, `{id, kind, certainty, target, by, applied, withdrawn,
    stated}` — the link's id in the block, its kind (`denies` / `replaces` / `withdraws`), how sure the parser is that
    THIS claim is the one revised, the earlier instances it names, the sentence's own instances that state the claim
    anew, whether the claim was taken back, the labels of the earlier statements that went with it (they are under
    `supersedes`), and the labels of this record's statements that stand in its place (the denial `(Not …)`; what the
    `by` instances state). The parser is `certain`: the claim is taken back, and `standing` no longer holds it. It
    is not (`likely`, `unsure`, `unlikely`): NOTHING is taken back — both claims stand, the entry says so (`applied:
    false`, `reason`) and the record carries a `revision-open` finding; what to do with an open link is the consumer's
    choice. A link that names a claim the text never made itself — the content of a report, a clause of a rule — takes
    nothing back either and states nothing (`revision-not-applied`). A link whose claim an earlier link had taken
    back ALREADY, with nothing put in its place ("That is untrue." … "In fact he replaced it."), has nothing left to
    take: its entry says `applied: false`, the `reason` and `already` (the earlier links), the finding is
    `revision-already-taken`, advisory, and the denial and the new clause stand side by side. After a CORRECTION
    that does not hold — its own version would stand beside the later one —, so a link that names the claim a
    correction replaced stays `revision-not-applied`: what the correction stated is what a later one names. A
    sentence that takes back a sentence which had itself revised — a denial, a withdrawal, a correction — and puts
    nothing in its place ("That is false." … "Forget that.") UNDOES that revision, whether it names the earlier
    link or the clause a correction stated: the entry lists the links so undone (`undoes`), what they had stated
    comes under `supersedes`, and the statements they had taken back are stated AGAIN in this record under the
    labels they had (`restored`), so `standing` holds the first claim once more. A denial that names a link which
    wrote no statement of its own (a withdrawal, a correction) takes nothing back: the clause is what a denial names.
  - `reference_time` — the date the text speaks from (`YYYY-MM-DD`, or with `THH:MM`), also an argument of
    `validate.inspect`. With it the anchor of every deictic time carries its calendar fields — "yesterday" is
    `(BeforeBy sk_time_1 sk_now_1 1 day)`, and `(Year sk_now_1 2026) (Month sk_now_1 march) (Day sk_now_1 14)
    (Weekday sk_now_1 saturday)` come with the first sentence that refers to the anchor —, so the date rules resolve
    the offset; without it the anchor is bare and the offsets only order the times.
  - Labels and symbols belong to ONE text: a consumer that loads several texts into one knowledge base keeps their
    labels apart (rename `record["name"]` before lowering) as it does their symbols (`symbols=`).
  - The parser's instructions are a version (`generated/MANIFEST.json`, its id stamped into every stored reply): a
    stored reply can be emitted again under a later catalog (the validator says when it no longer fits it); only a
    new parse follows new instructions.
  A QUESTION is lowered with `lower_pettachainer.question(asked, "pettachainer-master", symbols=names)` (`asked`: the record's
  `question`), its queries asked beside the knowledge base. THE KINSHIP RULES are a stage of their own:
  `generated/closure_rules.pettachainer-master.metta` is forward-chained once over the text's statements, in an
  engine of its own built the same way but WITHOUT Kin among its specializing heads (that stage derives the Kin atoms
  itself; a head is specializing only where its atoms are stored), and what it derives is loaded beside the statements before the question is
  asked — `reason.question_job(statements, queries)` builds that job from statement and query texts in the emitter's
  notation and `answers.run_job(job)` runs it. On that engine's commit 33cca343 the forward run needs 50,000 steps and
  about 35 s for a three-sentence story (2,000 steps and 1.2 s on b6aacc68), the composed relations come at about
  half the confidence one proof gives, and a story that needs the default compositions is not answered yet.
  Not written for that engine: the two rules that carry a tense onto a sealed clause's event (what one managed to
  do, one did — at the managing's tense), three link rules for a second argument place — the whole of a part, the
  place a thing is in, the second term of a measured gap: with the rules for both places written that engine counts
  a chain through a linked mention twice — (the rules file's header lists them) and a truth-value band in a question.
  Tests on that engine: `tests/test_lower_pettachainer_engine.py`, `tests/test_rules_engine_master.py`,
  `tests/test_query_engine.py` and the battery, `tests/test_rules_engine.py` (run with its own python; skipped
  elsewhere). In the battery and the question test each test's facts and patterns are
  written once, in the emitter's notation. What upstream master does not do yet is kept in the test that shows it:
  in the battery inside `with self.gap("why"):` — what the rules mean the engine to answer, written as an ordinary assertion and EXPECTED to fail on upstream
  master, failing its test once it passes, so that a gap that closes is noticed — and in the question test
  as a case's `master` entry. A run on that engine lists the gaps it met.
- `python -m tmpl.render_prompt` renders the parser's instruction set from the catalog (shared text in
  `catalog/_general.yaml`, only `shown` examples, each with its emitted rendering) → `generated/PROMPT_CATALOG.txt`.
  Tests: `python tests/test_render_prompt.py`.

### Parsing and validation

- `../semantic-parse.py "<sentence>"` sends one sentence with the generated catalog prompt to an LLM
  (`--provider google|openai`, `--model`, `--effort`, `--out run.json`, `--dry-run`; keys from the
  environment, e.g. `GEMINI_API_KEY`). No temperature is sent unless `--temperature` is given (Gemini 4
  Argon ignores sampling parameters; Gemini 3 is meant to run at its default). Every reply is validated
  after the call: the summary and any findings go to stderr, the result into the run record,
  `--atoms` prints the emitted statements too, `--statements-only` prints nothing else (one statement
  per line, the chainer's `add_atom` input; the declarations are for the type check only), `--no-validate`
  skips it, exit status 3 on findings. The suite runner uses the same script for blind parses.
- MODES (`--mode`, on `../semantic-parse.py` and on `python -m tmpl.blocks parse`). The DEFAULT mode reads what the
  catalog covers and reports the rest under `unmapped`: it is the reference for regression and what shows where
  the catalog falls short. `--mode improvise` is for a consumer that wants every part of a text represented: an
  instruction sent with each item (`modes/improvise.txt`; the catalog prompt, and so its cache, is the same)
  tells the parser to carry what it would report as unmapped with the nearest template, in the same instance and
  statement format, and — where no template is near enough — with a TEMPLATE OF ITS OWN, declared in the reply
  under `templates` (`tmpl/imagine.py`: a name, a kind — attachment, scope, link or predication —, its slots and
  the statements one instance stands for; the declaration is checked and joins the catalog for that reply alone,
  so the emitter, every check and every lint read its instances as they read any other; a statement may then use
  a head the substrate lacks, typed from the template's slots for C9 and known to no rule), never to write a
  clause without a part
  its claim depends on (a condition, an exception, an amount), never to write an alternative as both (A or B is
  carried as an alternative, or its words are reported and the rest is written), to keep a clause the text asserts a
  statement of its own (a template of the reply's own never holds it, a denied one included: a link of the reply's
  names its event), to read a text that asks as the default mode does, and to note on each instance what it stretched. One call a sentence. The run record and
  each sentence's record (`blocks.block_records`) say `"mode"`; the notes are moved out of the instances into
  `improvised` (`[{"id", "t", "note"}]`) before anything reads the reply, so no statement carries a mark and the
  rules are the same in both modes. THE MARKS ARE FIELDS BESIDE THE STATEMENTS (`tmpl/marks.py`): `marks`, in the
  validation result and in the sentence's record, says for each statement by its name the notes and the own templates
  of the instances it is written from — its own instance, and what is written inside it (a negation inside a
  condition has no statement and no symbol of its own: only the emitter knows where it went, its `holds`); the engine
  lowering hands them on under `marks` when it is given them, the claim lowering says them in each claim's `detail`;
  a note whose instance is in no statement is listed under `notes_without_statement`, never dropped. What to do with
  a marked statement is the consumer's: nothing is stated, priced or failed differently for a mark. The validation's `imagined`
  lists the reply's own templates (id, kind, title, slots, shapes, the heads they coin) — each one a note on
  what the catalog lacks. `tmpl.blocks` (a text read sentence by sentence) reads them sentence by sentence: in a
  block a template of sentence k's reply has the id `s<k>.<id>` (two sentences may each declare one of the same
  name, and no record of an earlier sentence changes), the sentence's instances name it so in the next sentence's
  CONTEXT, and the sentence's record lists it under `imagined`.
  THAT MODE NEVER WITHHOLDS WHAT IT COULD WRITE, AND ITS CHECKS REPORT. (1) A piece the emitter cannot write — a
  phrase hung on something that has no symbol, an instance that does not fill its template's slots, an instance of a
  template nobody declared in a form that can be read — is LEFT OUT and the rest is stated (`tmpl/partial.py`):
  `left_out` in the validation result and in the sentence's record says what went and why, with one `left-out`
  finding each. What goes is decided mechanically, by the rule the prompt gives for unmapped words (entailment):
  THE SMALLEST PIECE — an entry of a noun's word list, or an attachment or a link that only adds a circumstance —
  where the claim it sits in still follows without it (at the top level, in the body of a rule, under a verb of
  appearance or a hedge that is not a negative one; an entry also inside the phrase of a particular thing); THE
  WHOLE CLAIM everywhere else (under a negation, in a condition or the class a rule ranges over, under a no or a
  few, in what someone says, wants or may do, under "only") and when the piece is a participant, a predication, a
  scope, an instance of the reply's own template (what it adds to its claim is not known) or says how far the claim
  holds; an instance of NO template goes with everything it names and whatever refers to that, a named thing
  excepted. A scope's content never stands without its scope and nothing that is kept is written in another scope:
  WHAT IS STATED SAYS NO MORE THAN THE WHOLE REPLY WOULD HAVE SAID. (2) A declaration that cannot be read costs the
  reply nothing but its own instances (a `template` finding says why), and a reply declares as many templates as it
  needs. (3) Every lint and the type check run as in the default mode and are DATA — `findings`: kind, instance,
  detail — for whoever wants to act on them: in this mode none is a verdict, and the command's exit status is 0
  whenever the reply could be read. (4) Both lowerings take such a parse (`tmpl/lower_pettachainer.py`: the heads
  its own templates coined are among the predicates to declare; `tmpl/lower_clerk.py`, `mode="improvise"`: the
  reply's templates are read, and a head with no claim form goes out under its own name, marked). STILL NOTHING
  for: a reply that is no JSON object; a question the emitter cannot write (whatever a question holds, its answer
  must match, so a question is never cut); a scope cycle; and, sentence by sentence, a piece that would take or
  move an earlier sentence's instance. What a consumer accepts with it: a stretched template may state what the
  default mode would have left unstated, two parses of one sentence agree less often, and a statement may use a
  head no rule knows. The suite and the coverage runs measure the default mode only, which stays strict. Tests:
  `python tests/test_mode.py`, `python tests/test_imagine.py`, `python tests/test_blocks_imagine.py`,
  `python tests/test_partial.py`, `python tests/test_marks.py`.
- Request layout and caching (Google): the catalog goes as the first user turn, a fixed model
  acknowledgement follows, then the item (`--layout turns`, the default; `--layout system` is the old
  system-instruction layout). Gemini's implicit cache discounts a request only when an EARLIER request's
  whole prompt is a prefix of it, so the suite runner first sends the catalog alone (a prime), after which
  every item request is served with the catalog cached (~93% of the input), and primes again whenever a
  reply shows no cached tokens (`--no-prime` turns this off; `--prime` does it for a single-sentence run).
  Each reply's `usage.cached` and the suite report's usage line show what the cache served.
- `tmpl/validate.py` is the one post-parse validator, shared by the script and the suite scorer: the
  reply's contract (object, lists, null slots counted and stripped), the emitter's instance checks
  (unknown template, ids, required slots, enum values, dangling references, a filler pointing at a
  scope, a scope cycle), graph lints (a witness nothing mentions, a name nothing mentions while nothing
  is unmapped — unless the text is known and the instances' spans cover all of it: a bare-phrase
  text is its referent alone —, bare predication, empty optional scope, a per-member rule stated outside the
  scope that holds what it restates (`rule-outside-scope`: a command over a group whose distribution names the
  action instead of the command; a rule the same scope holds, listed in a belief's content, is inside it), a later
  mention with `certain` links to several different antecedents (`mention-several-antecedents`; links marked `part`
  are not identities), a unit understood for a figure that no measure of the text states (`unit-not-in-text`), an
  instance the emitter rendered in no statement (`instance-not-stated`: a shape of the catalog leaves it out), a
  truth value the emitter wrote into no statement — an instance with a strength of its own inside a holder whose
  statement has another truth value, so only its term is written (`denial-not-stated`, a failure, when the strength
  is a denial, below 0.5, that the emitter could not write into the term: a rule's denial it writes as
  `(Implication A (Not B))`, a hedge's ("unlikely") or a class statement's it cannot; `strength-not-stated`,
  advisory, for any other strength — every, should, often — and for how strong a written denial is)), span
  lints when the text is known (an instance
  without `span`, a malformed span, a span that is not a verbatim substring of the text), verbatim lints when
  the text is known (a value of a slot the catalog marks `verbatim` — a tag after a name — that is not written
  in the text), content lints when the text is known — silent drops: a content word (any word but a closed list
  of function words, a number included) that no instance span and no unmapped span reaches and no instance holds as
  a slot value (`content-unaccounted`, advisory: listed, never a failure), a quotation reported by its wording (G10)
  whose content no instance but a name and no other unmapped span reaches (`quotation-content-missing`) — and C9 on the
  emitted statements (skipped without `petta`). Report only; it
  never changes a reply. `from tmpl import validate; validate.validate(reply)`. Tests:
  `python tests/test_validate.py`.

### Suite runner (`tmpl/suite.py`)

- `check`: every example emits; abstain targets exist (else listed as PENDING, the worklist of
  templates to write) and, when they exist, claim the sentence in their own examples without firing
  the abstaining template; a sentence that is a firing example of two templates with different
  expected atoms is an OVERLAP; no held-out sentence is a shown sentence anywhere; gap codes exist;
  no example sentence comes from the legacy prompt (tag `legacy-line`), the goldens or a corpus — the last line
  of the output says what the sentences were held against, since most of those sources are untracked and a clone
  holds fewer of them.
- `collect` stores one run record per call under `suite/raw/<template>/<key>.r<n>.json` and is
  resumable (stored replies are skipped; `--force` re-requests). `--section shown` parses the prompt's
  own examples (a smoke test, not a regression); `--only <words>`, `--category abstain` (repeatable),
  `--failed` (only the cases the last score flagged, e.g. abstain cases whose target now exists), `--limit N`,
  `--delay s`, `--dry-run`. The parser sees only a hash as the item id.
- `score` renders every reply through the validator and compares the atoms with the expected instances'
  atoms label-independently (witness symbols up to a bijection, bundles unordered), classifies each
  (case, run) by category, type-checks every emitted parse (C9, when `petta` is importable), and writes
  `suite/out/<template>.scores.jsonl`, `summary.json`, `REPORT.md` (selection, fill, stability, usage,
  the parser's `issues`, graph lints — any lint fails the record but an advisory one (`content-unaccounted`), listed
  on its own line — the per-run view of every abstain
  case, mismatches with leaf-level diffs). Records collected under another instruction set are counted
  as stale. Tests: `python tests/test_suite.py`.

### Atom-type substrate and type checker (C9)

- Source: `atom-type-substrates.json` (hand-maintained). Render: `python -m tmpl.gen_substrate` →
  `generated/ATOM-TYPE-SUBSTRATES.md` (review) + `generated/atom-types.metta` (PeTTa declarations). Never edit
  the generated files.
- Check statements: `python -m tmpl.typecheck <statements.jsonl|.metta> [--no-infer] [--report out.json]`
  (needs the `petta` package). A record may carry `declarations` (the emitter's `(: sym Type)` lines);
  without them types are inferred from usage, which only surfaces type errors as `type-conflict` /
  `type-warning`. Tests: `python tests/test_typecheck.py`.

## Rules of the road

- A truth value expresses what the SENTENCE commits to, never what is true in the world. The strength
  is the quantity the text states (every / all 1.0, most 0.9, many 0.7, few 0.1, no / none 0.0, a
  bare generic 0.9, an individual fact 1.0); the confidence is the kind of claim (an individual
  fact 0.99, a definitional or taxonomic claim 0.99, an empirical generalization 0.9 under an explicit
  quantifier word and 0.7 when bare, since a bare generic states no proportion). Both are set by the
  emitter from the slots. A scope atom (negation, modal) carries the truth value of the one statement
  it scopes over; the operator asserts nothing of its own. A norm (must, may, must not, need not) is the
  exception: it asserts the deontic status itself over the sealed act, 1.0 at 0.99, a weak should 0.7. A hedge
  (probably, likely, certainly, a raising adjective) is the other: it adds no atom and sets the clause's own truth
  value from the word (0.9 at 0.7 for a weak hedge or an impersonal report — is said / believed / thought to be, it is believed that —, 0.1 for unlikely, 1.0 at 0.9 for a strong one or known to be). The parser's only judgments are readings of the text
  (a class or a group, taxonomic or empirical, which template fires); it never estimates a proportion
  or a likelihood. "Every mosquito carries malaria" is strength 1.0 although false. Contradictory
  inputs are recorded as stated, each with its provenance; weighing them is the reasoner's job.
- Every instance carries a `span`: the words of the text it is built from, verbatim (a list when they
  are not contiguous). A span is provenance for every fact, never meaning: the emitter ignores it. The
  shown examples always demonstrate it (the catalog loader refuses a shown instance without a verbatim
  span); the validator lints presence and verbatim-ness whenever it knows the text; the suite scores
  the emitted atoms AND fails a record whose spans are missing, malformed or not verbatim (strict since
  the first collect under the span prompt came back 100 % verbatim; the span counts are on the
  report's span line). The rule per kind of instance is the *Spans* section of `catalog/_general.yaml`.
- Surface words are provenance, not atoms: a quantifier word (`every`, `most`), a frequency word (`often`,
  `daily`) or any other wording the emitter abstracts into a truth value or a head stays in the INSTANCE
  record, and every emitted statement links back to its instance (`detail[].inst`), so the wording is
  recoverable without a second source for the same quantity inside the knowledge base. The legacy
  `QuantifierPhrase` companion is retired for that reason.
- Freeze before collect: never regenerate the instruction set while a collect is in flight (the scorer
  flags records collected under another instruction set as stale).
- Example sentences never reuse a sentence from the legacy prompt, the goldens or any corpus, and a held-out
  sentence never appears in the prompt (both enforced by `tmpl.suite check`).
- Suite output never enters `fusenf/raw` or `fusenf/parses`.
- A catalog change, whoever makes it, is first read through `python -m tmpl.propose check` against the commit it was
  written on: what it does to the stored run records and to the other templates' examples is known before a collect
  is paid for (`PROPOSING.md`; the conventions a change is held to are `CONVENTIONS.md`).
