# talks-to-knowledge

Turn recorded talks, panels and podcasts into a **knowledge base you can search, cite and learn from**, using an AI agent (Claude Code or similar) and a small, dependency-free Python tool.

You give it transcripts. You get back:

- a **detailed summary** of every session, which keeps what was said separate from what was shown and from the summariser's own reading;
- thousands of **knowledge items**, one idea each (a pattern, a result, a trade-off, a prediction...), each with a **verbatim quote and timestamp** that a validator checks against the transcript;
- a **local search index** (SQLite full-text search) with a command-line tool for people and agents;
- **learning briefs** and **NotebookLM collections** for themes you choose.

The method was first used at **AI Engineer Sydney 2026** (7–9 December 2026; 103 sessions, about 5,600 knowledge items), where an AI agent attended remotely on the author's behalf through **Conffab AgentPass**, a service that gives agents the conference's live captions, slide descriptions and session archives. It was then generalised. None of that conference's material is included here: its talks belong to their speakers and organisers, and this repository is not affiliated with or endorsed by them or by Conffab. What you get instead is the method, the tool and a complete **demo** built from seven openly licensed panel discussions.

## Why it works this way

**Three layers, and each one cites only the layer below.**

| Layer | What | Where (in a workspace) |
|---|---|---|
| 1 · Source material | Transcripts, slide descriptions, session metadata. Never edited. | `corpus.json`, `sources/talks/` |
| 2 · Knowledge | Summaries and knowledge items: what speakers said or showed, no interpretation. | `summaries/`, `kb/extracted/`, `kb/vocab/` |
| 3 · Application and synthesis | Briefs, cross-talk insights, experiments, recommendations. Interpretation; every claim cites Layer 2 item ids. | `kb/synthesis/`, `kb/applications/`, `kb/notebooklm/` |

Keeping the layers apart means you can always tell **what a speaker said** from **what an AI concluded**, and check either against the transcript.

Other choices that matter:

- **Never filter by relevance.** Every session is summarised and extracted. The odd, one-off ideas are often the reason to have a knowledge base at all.
- **Quotes are checked by code, not trusted.** `kb.py validate` rejects an item whose quote isn't in the transcript near the given timestamp. This catches invented or paraphrased "quotes".
- **The summary is a map, not evidence.** Extraction uses the summary to find what matters, then quotes the transcript.
- **Every item is written to stand alone and transfer.** If an idea could help someone working on a different problem, it gets its own item, stated as a general principle first and the speaker's case second.

## The pipeline

```
transcripts ──adapter──▶ corpus.json + sources/talks/        (Layer 1, script)
                 │
                 ├─ agent ─▶ summaries/<key>.md               (Layer 2, prompts/summarise.md)
                 ├─ agent ─▶ kb/extracted/<key>.json          (Layer 2, prompts/extract.md + schema/SCHEMA.md)
                 │            └─ kb.py validate               (quotes, timestamps, numbers, labels)
                 ├─ kb.py build ─▶ kb/kb.sqlite               (search index)
                 ├─ agent ─▶ kb/vocab/, kb/links/             (Pass 2: shared concepts, cross-talk links)
                 └─ agent ─▶ kb/synthesis/, kb/notebooklm/    (Layer 3, prompts/synthesise.md, kb.py export)
```

Details: [docs/method.md](docs/method.md). Quality checks: [docs/quality-checks.md](docs/quality-checks.md). Lessons learned: [docs/lessons.md](docs/lessons.md). Using your own sources: [docs/adapters.md](docs/adapters.md).

## Try the demo

The demo workspace is `demo/`: seven panels from the *Generative AI & the Creativity Cycle Symposium* (Creative Commons and the Engelberg Center on Innovation Law & Policy at NYU Law, 13 September 2023), about 54,000 words of machine-generated transcript. See [demo/README.md](demo/README.md).

Needs Python 3.9+ with SQLite FTS5 (standard in python.org builds). No packages, no network, no API keys for the tool itself.

```
python scripts/kb.py build
python scripts/kb.py search "who should be paid when AI is trained on artists' work"
python scripts/kb.py search "metadata labelling cultural heritage" --type practice
python scripts/kb.py get <item id from a search result>
python scripts/kb.py related <item id>
python scripts/kb.py source 2023-09-13_03 --ts 00:05:08
```

Every result carries a `cite_as` line with speaker, session, date, timestamp and source licence.

## Use it on your own talks

1. Write or adapt a source adapter that produces `corpus.json` and `sources/talks/<key>.md` in a new workspace folder ([docs/adapters.md](docs/adapters.md)).
2. Point your agent at [AGENTS.md](AGENTS.md). It explains the workflow, the decision points and how to adapt the schema to your domain.
3. Run `python scripts/kb.py --root <workspace> next` to see what to do next, and work through it.

Costs and time: summarising and extracting one 45-minute session takes an agent roughly 10–20 minutes and a substantial share of a subscription's usage window. See [docs/lessons.md](docs/lessons.md) for what this looked like on a real conference.

## Licences

| Part | Licence |
|---|---|
| Code (`scripts/`) | MIT, see [LICENSE](LICENSE) |
| Documentation, schema, prompts, templates (`README.md`, `AGENTS.md`, `docs/`, `schema/`, `prompts/`, `templates/`) | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Demo source transcripts (`demo/raw/`, and their converted copies in `demo/sources/`) | CC BY 4.0, © their publisher, Engelberg Center Live! (Engelberg Center on Innovation Law & Policy at NYU Law). Attribution per file in [demo/raw/README.md](demo/raw/README.md) |
| Demo outputs (`demo/summaries/`, `demo/kb/`) | CC BY 4.0. They are adaptations (summaries and extracts) of the transcripts above, made by an AI model, and keep their attribution |

[NOTICE](NOTICE) summarises the third-party material and its credit. Every demo summary and extract file also carries its own source, licence and change note, so the credit travels with any file copied out of the repository.

The demo outputs report what the panellists said, with quotes and timestamps, as accurately as a machine transcript allows. They are not endorsed by the speakers, the Engelberg Center or Creative Commons. Check quotes against the original audio before relying on exact wording.
