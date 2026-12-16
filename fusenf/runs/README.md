# fusenf/runs

Outputs of the mining runs, one folder per run. Everything here is regenerable from the parsed records in
`datasets/sample/` with `python -m fusenf.mine …` (run from the repo root).

| file | written by | what |
|---|---|---|
| `graphs.jsonl`, `lifted.jsonl`, `presence.jsonl` | `lift` | each sentence as a graph of atoms; the atoms lifted to typed variables under the key dials; family-level presence of single atoms (not versioned: large) |
| `summary.md` | `lift` | the lift run's counts |
| `patterns.lexicalized.jsonl`, `patterns.shape.jsonl` | `patterns` | §5.1's candidate records, one JSON object a line (not versioned: large) |
| `patterns.md` | `patterns` | §5.1's summary: the parameters, the counts per view and size with what each column means, the held-out checks and the two tests, the tables to read |

A candidate record is described in `fusenf/mine/candidates.py` and, for §5.1, in `fusenf/mine/freq_pattern.py`.

THE ENGINE OF A STORED RUN. `first/paraphrase.md` and `first/paraphrase.report.json` (§5.4) were computed on 2026-11-12
on the engine line this repository ran before it moved to upstream PeTTaChainer master — the report says so in its
first lines. The code now asks its engine rounds on upstream master (a background names its engine, and a round stored
under the old form is refused), so the two files are a record of that run, not what the code produces today. `second/`
holds the same step over the same parsed records on upstream master, run on 2026-12-15 and 16: it admits the same
rewrites and the same directions change on the evaluation share.
