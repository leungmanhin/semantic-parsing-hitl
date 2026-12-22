# fusenf/runs

Outputs of the mining runs, one folder per run. Everything here is regenerable from the parsed records in
`datasets/sample/` with `python -m fusenf.mine …` (run from the repo root) — but for a run's manual evaluation,
`role_filler.review.json`, which is written by hand.

| file | written by | what |
|---|---|---|
| `graphs.jsonl`, `lifted.jsonl`, `presence.jsonl` | `lift` | each sentence as a graph of atoms; the atoms lifted to typed variables under the key dials; family-level presence of single atoms (not versioned: large) |
| `summary.md` | `lift` | the lift run's counts |
| `patterns.lexicalized.jsonl`, `patterns.shape.jsonl` | `patterns` | §5.1's candidate records, one JSON object a line (not versioned: large) |
| `paraphrase.md`, `paraphrase.report.json` | `paraphrase` | §5.4's summary and its numbers (the pairs, the engine rounds and the candidates are in `paraphrase/`, not versioned: large) |
| `role_filler.md`, `role_filler.report.json` | `role_filler` | §5.2's summary and its numbers: the role correspondences, their tests, the evaluation with them in place of §5.4's general rewrites (the working files are in `role_filler/`, not versioned: large) |
| `role_filler.review.json` | by hand, after `role_filler` | the manual evaluation of the rules §5.2 admitted: for the rules of a direction a verdict, keep or remove, with its reason (below) |
| `mutual_information.md`, `mutual_information.report.json` | `mutual_information` | §5.3's summary and its numbers: which two parts of a pattern of §5.1, and which two single atoms of a sentence, stand together more often than chance puts them together, each score with the labels of its cheap causes and with the score within datasets beside it; the exclusion candidates; the residual probe on the held-out families in its two readings and the packs it admits, one of plain asserted atoms with the two rules that would define it, printed and not loaded (the records are in `mutual_information/`, not versioned: large) |
| `patterns.md` | `patterns` | §5.1's summary: the parameters, the counts per view and size with what each column means, the held-out checks and the two tests, the tables to read |
| `autoencoder.md`, `autoencoder.report.json` | `autoencoder` | §5.5's summary and its numbers: the autoencoder baseline — the features in classes of the same families, the fit of each model, the pairs of classes the encoder weights tie with their labels and their stability over seeds, twins and datasets, the groups with their readings and what the other steps' records say of them, the alternations, and what only this step proposes (the records and the weights are in `autoencoder/`, not versioned: large) |

A candidate record is described in `fusenf/mine/candidates.py` and, for §5.1, in `fusenf/mine/freq_pattern.py`; §5.3's two records, a pattern with its cuts and a pair of single atoms, in `fusenf/mine/mutual_information.py`. §5.5 writes four kinds of records, described in `fusenf/mine/autoencoder.py`: a class of features (`classes.<view>.jsonl`), a recorded pair of classes (`ties.<view>.jsonl`), a group as a candidate record (`groups.<view>.jsonl`) and an alternation of two features that differ in one place (`alternations.<view>.jsonl`).

THE MANUAL EVALUATION OF A RUN. `role_filler` admits a rule by its own tests, on the sentences the rule was proposed from.
Whether the rule is also right in every sentence it applies to is a reading by a person, and it comes after the mining.
It is recorded in `<run>/role_filler.review.json`:

    {"date": "2026-12-18", "read": "how the rules were read", "judged": "what counted as right",
     "verdicts": [{"correspondence": "…", "direction": "…", "rules": ["p52_…"], "verdict": "keep", "remark": "…",
                   "conclusions": 23, "wrong": 0},
                  {"correspondence": "…", "direction": "…", "rules": ["p52_…", "p52_…"], "verdict": "remove",
                   "reason": "…", "comes_back_with": "…", "conclusions": 13, "wrong": 2,
                   "examples": [{"sentence": "…", "concludes": "(…)", "then": "(…)"}]}]}

A verdict has `rules` — the names of all the rules of one admitted direction — and `verdict`, and a `remove` has its
`reason`. The rest may be left out: `remark` is said of a keep, `comes_back_with` and `examples` of a remove; `wrong`
goes with `conclusions`, and an example with its `sentence` and what the rule `concludes` there (`then`: what follows
from that through another rule). `correspondence` and `direction` say in the page's own words which direction is meant:
the rules bind the verdict, and where the words are given and are not those of the direction that the rules are, the
verdict binds nothing — a rule's name is not read by eye, and one pasted under the wrong words would remove another rule
than the one that was read. Every text is one line and is printed as the page prints its own text; the date is a day.

The page's section "Manual evaluation" lists every admitted direction in these words with the names of its rules, which
is what a verdict is written with, and beside each the verdict of the review, or that nobody has reviewed it; then what
is to be removed, with its reason and its examples; then the verdicts that bind nothing. Without the file the section
says that there is none. `python -m fusenf.mine role_filler --run <run> --step evaluate` writes the page anew and asks
the engine nothing; a file that is not of this form is refused, and the step then writes nothing. A rule's name is made
from its text, so a verdict stays with a rule for as long as the run admits it unchanged. The review is no step of the
method: no status, no rule that is handed on and no score changes with it.

THE ENGINE OF A STORED RUN. `first/paraphrase.md` and `first/paraphrase.report.json` (§5.4) were computed on 2026-11-12
on the engine line this repository ran before it moved to upstream PeTTaChainer master — the report says so in its
first lines. The code now asks its engine rounds on upstream master (a background names its engine, and a round stored
under the old form is refused), so the two files are a record of that run, not what the code produces today. `second/`
holds the same step over the same parsed records on upstream master, run on 2026-12-15 and 16: it admits the same
rewrites and the same directions change on the evaluation share.
