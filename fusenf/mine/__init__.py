"""fusenf.mine — the five mining methods on the catalog-era parses (fusenf/README.md; the §5 decisions of the
Next-Steps walkthrough). The package reads the parsed records of ``datasets/sample/*.parsed.jsonl`` through the
emitter in ``templates/tmpl`` and never writes outside ``fusenf/runs``.

Modules: ``atoms`` (a parsed sentence as a graph of atoms with scopes, types and provenance), ``lift`` (symbols →
typed variables under the key dials), ``tables`` (family-level presence), ``candidates`` (the shared candidate
record), ``chainer`` (the engine runner); §5.1: ``patterns`` (the binding-aware miner: connected patterns with
shared typed variables, counted by family, in the lexicalized and the shape view), ``generalize`` (typed
anti-unification and its renaming / broken-link tests), ``freq_pattern`` (the two together: candidate records and the
summary of a run); §5.2: ``role_filler`` (role correspondences, from the pairs §5.4 aligned); §5.3:
``mutual_information`` (which units stand together in one sentence more often than chance, the cheap causes labelled,
and the packs a residual probe admits on held-out families); §5.4: ``align`` (the individuals of two sentences paired),
``paraphrase`` (what the pairs' differences say, as rewrites); §5.5: ``autoencoder`` (the autoencoder baseline: classes of
units tied by the encoder weights of a shallow autoencoder, grouped, read by the generalizer and looked up in the other
steps' records).
Run from the repo root: ``python -m fusenf.mine …``."""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, os.pardir, os.pardir))
TEMPLATES = os.path.join(REPO, "templates")
RUNS = os.path.join(REPO, "fusenf", "runs")
if TEMPLATES not in sys.path:
    sys.path.insert(0, TEMPLATES)
