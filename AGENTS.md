# Instructions for agents

This repository turns talk transcripts into a three-layer knowledge base. You are probably here to do one of three things. Find yours, then read only what it points to.

| You want to... | Read |
|---|---|
| **Use** an existing knowledge base (answer a question, find patterns, cite speakers) | "Using a knowledge base" below |
| **Build** one from new transcripts with the default workflow | "Building a knowledge base" below, then `prompts/` |
| **Adapt** the workflow to a different kind of source or need | "Adapting the workflow" below |

Everything runs with the Python 3 standard library. A **workspace** is one folder holding one corpus (`demo/` is the example). Pass it with `--root <folder>` or set `KB_ROOT`; the default is `demo/`.

## The three layers (the rule everything else follows)

1. **Source material** (`corpus.json`, `sources/talks/`): transcripts, slide descriptions, session metadata. Never edited by agents.
2. **Knowledge** (`summaries/`, `kb/extracted/`, `kb/vocab/`): what speakers said or showed. No interpretation, except clearly labelled `[Interpretation]` notes in summaries and the labelled `assessment` block on items.
3. **Application and synthesis** (`kb/synthesis/`, `kb/applications/`, `kb/notebooklm/`): your inference. Every statement cites Layer 2 item ids.

**Each layer may only draw on the layer below.** Nothing flows downwards: an insight or recommendation never becomes a knowledge item.

## Using a knowledge base

```
python scripts/kb.py search "your question in plain words"       # items + top raw-source matches
python scripts/kb.py search "..." --type practice                 # filter by item type (see schema/SCHEMA.md)
python scripts/kb.py search "..." --scope sources                 # raw transcripts and summaries
python scripts/kb.py get "<item id>"                              # one item with evidence quotes and cite_as
python scripts/kb.py get <session key or prefix>                  # session card
python scripts/kb.py related "<item id>"                          # linked items + other talks sharing concepts
python scripts/kb.py source <session key> --ts HH:MM:SS           # the transcript around a moment
python scripts/kb.py search "..." --json                          # machine-readable
```

Search is SQLite FTS5 with stemming. Plain words are OR-ed and ranked; use quotes for phrases and `AND`/`NEAR` for precision. If results are thin, rephrase in the speakers' likely vocabulary or search `--scope sources`.

Rules when you use it:

1. **Cite.** Use the `cite_as` line from `get`/`search` plus the item id. Quote the evidence when a conclusion depends on it.
2. **Say which layer you're speaking from.** "The speaker said" (Layer 2) vs "this suggests" (your inference). Respect `attribution` (`inferred` = speaker uncertain), `evidence_type` (`vendor_claim`, `opinion`...), `maturity`, `confidence` and `metric_type`.
3. **Don't settle conflicts.** Items may carry `numbers[].conflict`; sessions may have `coverage_notes`.
4. **Write only to Layer 3.** Use the `_TEMPLATE.md` in each `kb/synthesis/` and `kb/applications/` folder; state date, model, question and the item ids you relied on.
5. **Look beyond the obvious.** Check `related` and other item types (`limitation`, `trade_off`, `open_question`, `anti_pattern`) so counter-evidence surfaces, not only support.

## Building a knowledge base

Run `python scripts/kb.py --root <workspace> next` at any point: it lists what to do next, in order.

1. **Layer 1: ingest.** Run a source adapter (`scripts/adapters/`) to create `corpus.json` and one material file per session. Then `kb.py registry`. Check two or three material files by eye: timestamps, speaker turns, nothing missing at the start or end.
2. **Summaries.** One agent per session, following `prompts/summarise.md` and `templates/session-summary.md`. Sessions are independent, so run them in parallel if you can. Then `kb.py registry` again.
3. **Extraction.** One agent per session, following `prompts/extract.md` and `schema/SCHEMA.md`. Each agent validates its own file (`kb.py validate <key> --no-state` when running in parallel) and fixes every ERROR. Afterwards run `kb.py validate --all` once without `--no-state` so the state file is current.
4. **Index.** `kb.py build`. Then try a few searches you know the answer to.
5. **Pass 2 (optional, worth it from about 10 sessions).** Normalise concept tags into `kb/vocab/concepts.json` (`kb.py concepts --canonical` shows the raw tags), propose cross-talk links with `kb.py links`, review them into `kb/links/cross_session.json`, write known-answer questions into `kb/tests/retrieval.json` and run `kb.py retrieval`. See `docs/method.md`.
6. **Layer 3, on demand.** Group concepts into themes (`kb/vocab/themes.json`) or custom collections (`kb/vocab/collections.json`), write a learning brief with `prompts/synthesise.md`, and export a NotebookLM collection with `kb.py export notebooklm <id>`. Make these when someone asks, not for every theme.

Defaults that save time:

- **Don't stop to ask about labels.** When the schema doesn't cover a case, pick the closest label, explain it in one line in `details`, and move on (`schema/SCHEMA.md`, "Best-judgement defaults").
- **Fix and retry.** If a script fails on new material, diagnose it, fix the script, record the fix, and carry on with everything that still works.
- **Use a strong model for extraction.** Extraction is the step where model quality shows most (quote accuracy, atomicity, labels). Summaries tolerate a cheaper model better.

## Adapting the workflow

Decide these with your user before building. The defaults are what this repository does.

| Decision | Default | Change it when |
|---|---|---|
| **Source format** | Markdown transcript with speaker labels (`scripts/adapters/markdown_transcript.py`) | Write a new adapter: captions files (VTT/SRT), podcast feeds, live caption APIs, slide decks. The output format is fixed; see `docs/adapters.md` |
| **What counts as a session** | One recording = one session | Split long recordings by agenda; merge a talk and its Q&A recorded separately |
| **Summary template** | `templates/session-summary.md` (concepts, methods, results, trade-offs, disagreements, tools, resources, Q&A, gaps) | Add domain sections (e.g. "Legal reasoning and cases cited" for law, "Study design" for research talks); remove ones that never fill |
| **Item types and labels** | 16 types, evidence and maturity labels in `schema/SCHEMA.md` | Keep the core (`type`, `statement`, `evidence`, `provenance`, `attribution`, `confidence`, `framing`). Domain fields are swappable: `model_specificity` and `models` exist because the original corpus was about AI engineering. Replace them with what your field needs (e.g. `jurisdiction` for law). Update `scripts/kb.py` constants and `validate_extract` to match |
| **Evidence rule** | Every item has a verbatim quote found within ±150 s of its timestamp | Widen `TS_TOLERANCE` for transcripts whose paragraphs share one timestamp over long spans |
| **Granularity** | Atomic and transferable: 40–70 items per session | Coarser (10–20 per session) for a quick overview; finer for a corpus you will mine for years |
| **Pass 2** | Concept vocabulary, cross-talk links, retrieval test | Skip for a handful of sessions |
| **Outputs** | Learning briefs and NotebookLM collections on request | Project recommendations (`kb/applications/`), experiments, opportunity notes, decision memos |

Keep these whatever you change: the three layers, verbatim evidence checked by code, never filtering sessions by perceived relevance, and keeping what was said, shown and inferred apart.

## Files

| Path | What |
|---|---|
| `scripts/kb.py` | The tool: `next`, `registry`, `validate`, `build`, `search`, `get`, `related`, `source`, `status`, `concepts`, `links`, `retrieval`, `probe`, `areas`, `export` |
| `scripts/adapters/` | Source adapters (one example) |
| `schema/SCHEMA.md`, `schema/item.schema.json` | The Layer 2 item contract (the validator is authoritative) |
| `prompts/` | Instructions for the summary, extraction and learning-brief agents |
| `templates/session-summary.md` | Summary structure |
| `docs/` | Method, adapters, quality checks, lessons learned |
| `demo/` | A complete workspace: 7 panels, summaries, extracts, index inputs, a brief and an export |
