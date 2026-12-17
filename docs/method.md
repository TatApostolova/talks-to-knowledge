# The method, step by step

This is the full pipeline with the reasons behind each step. For the commands only, see [AGENTS.md](../AGENTS.md).

## 0. Decide what the knowledge base is for

Two uses shaped this design, and they pull in different directions:

- **Learning**: a person wants to understand what a set of talks taught, including the things they didn't know to look for. This favours complete coverage, readable summaries and learning briefs.
- **Retrieval by agents**: an agent working on a problem wants patterns, evidence and alternatives it can cite. This favours atomic items, consistent labels and checkable quotes.

The pipeline serves both. If you only need one, see "Adapting the workflow" in AGENTS.md.

## 1. Collect and ingest (Layer 1)

An adapter writes `corpus.json` (corpus, speakers, sessions, source, licence, attribution) and one material file per session in a fixed format: `[HH:MM:SS] text` transcript lines, optional `> SPEAKER: Name` turn markers and `**SLIDE @ HH:MM:SS**` slide descriptions. See [adapters.md](adapters.md).

Rules:

- **Mirror the raw sources locally** and never edit them. Store conversions next to them, not over them.
- **Record the licence and attribution per session** at ingest time. Everything downstream inherits it, and `kb.py` prints it with every citation.
- **Check coverage at the edges.** In live settings, speech before and after a scheduled slot is easily lost. Note gaps rather than papering over them.

## 2. Summarise every session (Layer 2)

One agent per session, from the material file only (`prompts/summarise.md`, `templates/session-summary.md`).

- **Detailed and self-contained**, in the speaker's own terms. A summary that compresses a talk into generic bullets loses exactly what makes the talk worth having.
- **Provenance in the text**: plain = said or shown, `[Demo]`, `[Claim]`, `[Interpretation]`.
- **A "Material gaps" section** in every summary: garbles, missing spans, doubtful names.

Summaries are for humans and serve as a map for extraction. They are never evidence for an item.

## 3. Extract knowledge items (Layer 2)

One agent per session, from the summary (as a map) and the material (as evidence), following `prompts/extract.md` and `schema/SCHEMA.md`.

An item is one idea: a concept, pattern, practice, problem, solution, experiment, result, claim, limitation, trade-off, anti-pattern, prediction, tool, resource, open question or example. Each has:

- a self-contained `statement`, written so a reader who never saw the talk understands it;
- labels for **how we know it was said** (`provenance`, `attribution`, `confidence`) and **how the speaker knows it** (`evidence_type`, `maturity`), kept as separate fields;
- `framing: generalised` whenever the extractor stated it more generally than the speaker;
- every number with its `metric_type` (`measured`, `claimed`, `estimate`, `target`, `illustrative`);
- at least one **verbatim quote with a timestamp**.

**The transferability test** drives granularity: if part of an idea could help someone working on a different problem, it becomes its own item, titled as the general principle, tagged with general concepts, and linked to the specific design it came from.

`kb.py validate` checks every file: required fields and allowed values, that each quote exists in the cited material within ±150 seconds of its timestamp, that numbers' digits appear in the material, that links point at real items, and how many of the summary's tools and result numbers made it into items (`tool_recall`, `number_recall`). Extraction agents run it themselves and fix every error before handing back.

## 4. Build the index

`kb.py build` writes `kb/kb.sqlite`: sessions, speakers, items, links, concepts, and full-text indexes over items and over the raw material (summaries by section, transcripts in one-minute windows, slides individually). The database is generated; delete it whenever you like.

## 5. Pass 2: normalise and connect (optional)

Worth doing from about ten sessions:

- **Concept vocabulary** (`kb/vocab/concepts.json`): map the open-vocabulary concept tags from extraction onto canonical concepts with aliases. `build` uses it for search expansion and for `related`. Raw tags in the extracts stay untouched.
- **Cross-talk links** (`kb/links/cross_session.json`): `kb.py links` proposes pairs of items from different sessions that share rare concepts; a reviewing agent keeps the real `agrees_with`, `contradicts`, `alternative_to`, `builds_on` and `refines` links. These are the reviewer's interpretation and are stored apart from the extracts.
- **Retrieval test** (`kb/tests/retrieval.json`): questions written from the summaries alone, each with the session that should answer it. `kb.py retrieval` reports how often that session appears in the top five items. Aim for 90% or more.
- **Application areas** (optional, `kb.py areas`): tag items with areas of practice by rules plus hand overrides, stored in the labelled `assessment` block.

## 6. Layer 3: synthesis, on demand

- **Themes** (`kb/vocab/themes.json`): groups of canonical concepts. **Custom collections** (`kb/vocab/collections.json`) add hand-picked sessions or items.
- **Learning briefs** (`prompts/synthesise.md`): what to remember, key ideas with examples, disagreements, results, traps, things to try, open questions, how far to trust it. Every claim cites item ids.
- **NotebookLM collections** (`kb.py export notebooklm <id>`): a guide, the brief, full summaries, every evidence item and the full transcripts, split to fit the tool's source limits.

Generate these when someone asks for a theme, not for every theme up front.

## 7. Keep it current

When better material arrives (a full recording after live captions, a corrected transcript), re-run the adapter and `kb.py registry`. Registry compares file hashes and marks affected extracts `stale`; `kb.py next` lists them for re-summarising and re-extraction. Re-run Pass 2 and exports that include them.
