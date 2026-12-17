# Knowledge item schema (version 1)

This is the contract for **Layer 2** knowledge items, `<workspace>/kb/extracted/<session key>.json` (layers: 1 source material, 2 knowledge, 3 application and synthesis; see `AGENTS.md`). Items cite Layer 1 only; nothing from Layer 3 enters an item except the labelled `assessment` block. `python scripts/kb.py validate` enforces it.
A machine-readable copy is in `item.schema.json` (for non-Python tools). If this file and the validator disagree, the validator wins; fix this file.

## Principles

0. **Stated, not guessed.** Every field in an extract comes from the material. When the talk doesn't say, use `not_stated` (or leave optional fields out). Judgements such as where an idea applies or how hard it is go in `assessment` in a later pass, or in `kb/applications/`, never in extraction.

1. **Extracted, not inferred.** Items record what the speaker said, showed or demonstrated. The extractor's own reading goes in `kb/synthesis/`, recommendations in `kb/applications/`, never here.
2. **Every item has evidence** pointing at the primary source (the transcript or slide in `sources/talks/`), with a verbatim quote that the validator finds in that file near the given timestamp. The summary is a guide for finding things, never evidence.
3. **Self-contained.** A reader who never saw the talk must understand `statement` (and `details`) on their own. Use the speaker's terminology.
4. **Don't resolve conflicts.** If speech and slide give different numbers, record both in `numbers` with `conflict`.
5. **Abstracts are not talk content.** For sessions with material, abstract text is never evidence. For sessions without material (unrecorded workshops etc.) items may cite the abstract with `provenance: abstract`; they describe what was *promised*, not delivered.
6. **Keep it broad.** Don't filter by perceived relevance. Small, unusual or one-off ideas are worth an item.

## File

```json
{
  "schema_version": 1,
  "conference": "<corpus id from corpus.json>",
  "session": "<session key, same as filename>",
  "extracted_at": "<ISO timestamp>",
  "extracted_by": "<model id, or 'human'>",
  "sources": [{"path": "<workspace-relative path>", "sha256": "<first 16 hex of sha256, as in kb/registry/sessions.json>"}],
  "coverage_notes": "Gaps, inferred attribution, abstract content not delivered, slice issues.",
  "source_attribution": {
    "citation": "<attribution from corpus.json, verbatim>",
    "source_url": "<source_url from corpus.json>",
    "licence": "<licence from corpus.json>",
    "licence_url": "<licence_url from corpus.json>",
    "changes": "Knowledge items extracted from the transcript by <model id> on <date>: statements paraphrase, evidence quotes are verbatim. Not endorsed by the speakers or the publisher."
  },
  "items": [ ... ]
}
```

`source_attribution` carries the source's credit inside the file, so it survives when someone copies the file out of the repository (licences such as CC BY require the creator, a link, the licence and a note of changes). Copy the first four fields from the session's `corpus.json` entry exactly; `validate` checks them. Required whenever the session has a licence or attribution.

`sources` lists the summary and material files used, with the hashes from `kb/registry/sessions.json` (`summary_sha`, `material_sha`). When those files change (e.g. a better transcript arrives), `kb.py registry` marks the extract `stale`.

## Item

| Field | Required | Values / meaning |
|---|---|---|
| `id` | yes | `<session key>#<kebab-slug>`, unique, stable across re-extractions where the idea is the same |
| `type` | yes | the primary type (see types below): what the item mainly is |
| `secondary_types` | no | other types that also apply, e.g. a `pattern` that is also a `result`; type filters match either |
| `title` | yes | ≤ 140 chars, specific ("Sandwich defence with random-string delimiters", not "Security") |
| `statement` | yes | 1–4 sentences, neutral, self-contained: what the speaker said or showed |
| `details` | no | How it works, implementation steps, parameters, context needed to apply it |
| `concepts` | no | kebab-case concept tags, open vocabulary (normalised later in `kb/vocab/concepts.json`) |
| `tags` | no | kebab-case broader labels (domain, industry, lifecycle stage) |
| `stance` | no | `recommended`, `cautioned`, `neutral`, `rejected`: the speaker's position, not ours |
| `framing` | yes | `speaker`: title and statement say what the speaker said, in their framing. `generalised`: the extractor broadened it (named a practice the speaker didn't name, stated a principle more generally, or assembled it from several remarks). Evidence still shows exactly what was said |
| `provenance` | yes | `said` (speech), `demonstrated` (shown working live), `slide` (slide only), `abstract` (not-streamed sessions only) |
| `attribution` | yes | `speaker`, `inferred` (multi-speaker without diarisation), `audience`, `mc`, `other` |
| `confidence` | yes | `high` (clear speech/slide), `medium` (garbled, partial, or slide-description only), `low` (inferred, conflicting) |
| `numbers` | no | `[{"value": "≥80%", "measures": "...", "metric_type": "target", "baseline": "...", "conflict": "slide says 7/10"}]`. `metric_type` (required): `measured`, `target`, `estimate`, `illustrative`, `claimed` |
| `maturity` | yes | `idea`, `experiment`, `prototype`, `production`, `not_stated`, `not_applicable`: how established the approach is, **as the speaker describes it** |
| `evidence_type` | yes | `opinion`, `anecdote`, `production_experience`, `measured_experiment`, `demo`, `cited_research`, `vendor_claim`, `not_stated`, `not_applicable` (definitions below): how the *speaker* knows it (different from `provenance`, which is how *we* know it was said) |
| `model_specificity` | yes | `model_agnostic`, `model_family_specific`, `version_specific`, `not_stated`, `not_applicable` |
| `models` | if family/version specific | Models named, e.g. `["Claude Haiku 3"]` |
| `prerequisites` | no | What is needed to apply it (capabilities, technologies, data, organisation), only as stated |
| `caveats` | no | Short conditions under which it may not work, as stated. Substantial ones also become linked `limitation` items |
| `benefit` | no | One line: what it helps with, only as stated |
| `url`, `url_source` | resources | The link and where it came from: `slide`, `speech`, `abstract`, `speaker_profile`, or `not_captured`. A URL from the program abstract is allowed here as metadata (it locates the resource; it is not a claim about what was said) |
| `speaker` | multi-speaker sessions | Who said it, when the session has more than one speaker (panels, fireside chats, two-speaker talks). Pair with `attribution: inferred` when captions can't confirm it |
| `context` | no | Where the speaker used it: organisation, domain, scale ("a public library's digitisation programme, 2 million records") |
| `assessment` | no, normally absent | **Inferred fields only** (e.g. `applicability`), added in a later labelled pass: `{"applicability": [...], "applicability_method": "rules"|"override", "assessed_by": "<model>", "assessed_at": "<date>"}`. `applicability` holds 0–4 ids from `kb/vocab/application_areas.json` (empty = no practical application area); set only by `kb.py areas` (rules + hand overrides in `kb/vocab/application_overrides.json`). Never filled during extraction |
| `evidence` | yes | ≥ 1 entry, see below |
| `links` | no | `[{"rel": "...", "to": "<item id>", "note": "..."}]` |

### Types

An item has one primary `type` and optionally `secondary_types`. Two rules keep this clean:
- **"Demonstrated" is not a type.** Whether something was shown working is `provenance: demonstrated`. A pattern shown live is `type: pattern`, `provenance: demonstrated`.
- **Use `secondary_types` for one idea with several faces; split into linked items when the parts carry different evidence.** "Rewriter layer" that also produced measured results stays one item only if the same quotes support both. If the result has its own numbers and quotes, make a separate `result` item and link it (`measures` or `example_of`).

| Type | Use for |
|---|---|
| `concept` | A named idea or framing ("instruction hierarchy") |
| `pattern` | A reusable design or architecture ("rewriter layer with least information") |
| `practice` | A process or habit ("turn every working attack into an eval") |
| `problem` | A problem the talk addresses or encountered |
| `solution` | How a specific problem was solved (link with `addresses`) |
| `experiment` | A study, test or comparison that was run (method, setup) |
| `result` | An outcome or measurement, usually with `numbers` (link `measures` to the experiment) |
| `claim` | An assertion presented without demonstration or data |
| `limitation` | A caveat, constraint or failure mode of a specific approach ("evals only catch attacks you thought of") |
| `trade_off` | A choice where each option has costs, with what is gained and lost on each side; helps architectural decisions ("built-in model defences protect you but encode the lab's trust model") |
| `anti_pattern` | An approach that failed, backfired or that the speaker says to avoid, and why ("only evaluating attacks that worked in the past") |
| `prediction` | A forecast about the future of the field |
| `tool` | A product, library, model or service, and how it was used in the talk (use `resource` for things offered as learning or reference material) |
| `resource` | Something to read, use or learn from: repo, paper, article, game, course, dataset, site or person referenced. Give the URL if shown (else note it wasn't captured) |
| `open_question` | An unresolved problem or research opportunity the speaker flagged |
| `example` | A case study, demo or concrete story |

### Evidence

```json
{"source": "sources/talks/<key>.md", "ts": "12:33:16", "kind": "speech", "quote": "verbatim text"}
```

- `kind`: `speech` (caption lines), `slide` (slide description), `abstract`.
- `quote`: **verbatim** from the source, including mis-transcriptions (put corrections in `statement`). 3+ words, ≤ 320 chars. It may span consecutive caption lines; use `...` to skip words.
- `ts`: the transcript-line or slide timestamp (HH:MM:SS, as written in the material file) where the quote starts; the validator allows ±150 s.
- `source` may be another session's material file when a talk ran into it (e.g. a recording cut by schedule).
- For `abstract` evidence omit `ts`; `source` is `corpus.json`.

### Links

`addresses` (solution → problem), `alternative_to`, `builds_on`, `contradicts`, `agrees_with`, `uses` (pattern → tool), `example_of`, `part_of`, `measures` (result → experiment), `refines`.
Within a session, link freely. Cross-session links are added in normalisation (Pass 2), not during per-session extraction.

## Choosing evidence_type and metric_type

`evidence_type` answers: *how does the speaker know this?*

| Value | Use when |
|---|---|
| `production_experience` | The speaker (or their team) runs or ran it for real users/workloads and reports what happened |
| `measured_experiment` | A test, eval, A/B or benchmark the speaker ran, with a method |
| `demo` | Shown working, live or as a recording of a real run. Code or architecture on a slide is **not** a demo |
| `anecdote` | A specific story or incident, not systematically measured |
| `vendor_claim` | A vendor describing or promoting its own product, features, specs, prices or benchmarks |
| `cited_research` | The speaker cites a paper or someone else's study |
| `opinion` | The speaker's view, recommendation or framework without evidence offered |
| `not_stated` | Slide-only content with no indication of where it comes from |

`metric_type`: `measured` (reported outcome), `target` (a threshold or goal they set), `estimate` (their approximation), `illustrative` (an example value, code constant or hypothetical), `claimed` (asserted without method, including vendor specs and prices, and slide-only figures of unknown origin).

## Quoting practicalities

- Matching ignores case, punctuation and markdown (`**`, backticks, `~~`), so copy the words; markup doesn't matter.
- A speech quote may run across a slide block that interrupts the captions; give the timestamp of its first caption line.
- Numbered or bulleted slide lists: list markers like "1." can break a match across items; join items with `...`.
- A framework the speaker presents from a named source on the slide (e.g. Goldratt) is `cited_research`; unattributed slide-only content is `not_stated`.
- Slide-only elements of the speaker's own system inherit the parent's evidence_type when they are clearly part of that system (e.g. a step in the pipeline they run in production); otherwise `not_stated`.
- `model_specificity`: results measured on a model that wasn't named are `not_stated` (the result may depend on that model); reserve `model_agnostic` for ideas that don't depend on any particular model.
- Minimum 3 words (symbols don't count). For short slide labels, quote a run of adjacent bullets or the label plus its line.
- `resource` with no captured link: `url_source: not_captured` and omit `url`. A resource with two links (e.g. LinkedIn and blog): put the main one in `url`, name the other in `statement`.
- Never expand a product or tool name from outside knowledge; use the name as shown or said.

### Edge cases (settled while building the first knowledge base with this schema)

- **Vendor talking about itself:** its products, features, prices, benchmarks and published customer cases are `vendor_claim`. Its own internal engineering or rollout experience (commits, incidents, adoption inside the company) is `production_experience` with `metric_type: claimed` unless a method is given. A maintainer talking about their own open-source project, or a non-profit talking about itself, is treated the same way.
- **Public sources relayed by the speaker** (news, regulator statements, public company examples, government statistics, "economists studied…"): `cited_research`; their figures are `measured` if the source measured them, else `claimed`.
- **Second-hand practice** (something another person told the speaker, an interview): `anecdote`, with the source named in `details`.
- **Remark relayed from another talk in the same corpus:** `not_stated`, with the talk named in `details`.
- **Fictional or hypothetical scenario** used to illustrate: `opinion`, numbers `illustrative`, caveat "Fictional scenario". If the scenario shows what the vendor's product delivers, `vendor_claim`.
- **Screenshots of a real run** (an agent session, a recorded demo): `demo`. A diagram or code on a slide is still not a demo.
- **Recommendations whose basis isn't described** (closing "starting moves"): `opinion`, `maturity: not_stated`.
- **Before/after on a single query** in a production system: `measured_experiment`; figures across all production traffic: `production_experience`.
- **Standards, laws and specifications** as tools (a licence, a statute, a protocol spec): `evidence_type` and `model_specificity` `not_applicable`.
- **Speaker interacting with the audience** (a poll): `attribution: speaker`; the audience's answer goes in `details`.
- **Explaining code or a document shown on a slide** beyond what was said: `framing: generalised`, and say so in `details`.
- **Self-reported figures:** a vendor's benchmark of its own product with a described method is `vendor_claim`, `metric_type: measured`. A non-vendor organisation's internal figures from a named measurement source (scorecard, dashboard) are `production_experience`, `measured`, with the source named in `measures`. Figures with neither a method nor a named source stay `claimed`.
- **A vendor's own study that isn't about its own product** (research on a general question): `measured_experiment` with `metric_type: measured` when a method is described; explain in `details`.
- **Data a speaker relays from a partner:** `cited_research` with `metric_type: measured`, the partner named in `details`.
- **Moderator or MC remarks with substance:** an item with `speaker` set to the moderator and `attribution: mc`; say in `details` when the moderator paraphrases a panellist. Remarks with no substance are not items.
- **Either of two speakers:** when the transcript can't tell which of two people said something, list both names in `speaker`, `attribution: inferred`, `confidence: low`.

### Best-judgement defaults

Precision is not the goal: "do the best you can; this is not exact science." **Agents: when a case isn't covered, pick the closest sensible label, explain it in one line in `details`, and move on.** Don't stop to ask. Existing extracts are not re-run just for consistency with a later rule.

- **metric_type, in one rule:** `measured` when the speaker names how or where the figure was measured (a method, a benchmark, a dashboard, "in a sampled set of X"); otherwise `claimed`. Config values and counts of the speaker's own artefacts are `claimed`. Figures in an example the speaker made up are `illustrative`.
- **Surveys and reports quoted with no method shown:** `cited_research`, `metric_type: claimed`.
- **Slide-only material from the speaker's own work** they didn't talk through: use the evidence_type the spoken material supports, else `not_stated`, with `confidence: medium`.
- **Maturity:** a pilot with real users, a released 0.x tool or a "private beta" = `prototype`. Something in daily use by real customers or staff = `production`. Policy positions, legal readings and opinions = `not_applicable`.
- **Audience poll results:** `anecdote`, with the question and answer in `details`. **An unsourced historical analogy:** `opinion`. **A speaker quoting an AI model's suggestion:** `anecdote`, naming the model in `details`.
- **An item with mixed sources** (moderator or audience and speaker in one item): set `attribution` for the main claim and say in `details` who said which quote.
- **Organiser or sponsor content:** not items unless it carries substance, then `attribution: mc`.

## Panels and multi-speaker segments

Every item from a panel, fireside chat or multi-speaker talk has `speaker`. Use "Name (role, organisation)" as given in `corpus.json` or on stage. For a joint answer, list names separated by `; `. `attribution: speaker` when the transcript labels the speaker or the moderator names them; `inferred` otherwise (`confidence: medium`, or `low` when two people are plausible).

- Speaker labels in machine transcripts can be wrong or missing (a turn may hold several people, marked inline as "Name:"). When the label and the content disagree (a person introducing themselves by another name), follow the content and say so in `details`.
- Moderator questions with no substance are not items. Audience questions with substance: `attribution: audience`.
- When a corpus files one panel under several sessions, each panellist's answers go in their own session's extract, quoting from whichever material file holds the panel. Say so in `coverage_notes`.

## Standalone retrieval

An item must make sense when retrieved alone, without its file or summary. Speaker, role, organisation, session title, date and source licence are **not** copied into each item (the session key links them, so a corrected `corpus.json` entry fixes every item). Instead `kb.py` attaches them on every retrieval: `get` and `search --json` return a `source_info` block and a ready-made `cite_as` line, and the NotebookLM exports print the attribution next to each item. For multi-speaker sessions the item's own `speaker` field says who.

## Granularity rules

1. **Atomicity and transferability test.** *If an idea is independently applicable outside the original use case, it must be independently retrievable.* Ask of every item: could someone working on a different problem use this? If yes:
   - give it its own item, even if it was one step inside a larger design (e.g. one step of a larger design), linked with `uses` / `part_of`;
   - write the `title` and the first sentence of `statement` as the **general principle**, then the speaker's specific case ("Give each model only the conversation it needs ... In her system, the rewriter saw only the latest exchange");
   - tag it with **general concepts and domains** as well as the specific ones (`context-engineering`, `agent-architecture`, not only `prompt-injection`), so a search in another field's vocabulary finds it.
   Test: an agent researching a general question must find the item without knowing the specific story it came from.
2. **Name the general lesson behind a story, and mark it.** Set `framing: generalised` whenever the title or statement goes beyond the speaker's own framing. Generalise only by restating; never add claims, benefits or domains the speaker didn't give (cross-domain applicability belongs in Pass 2's `assessment`). If an anecdote shows a reusable practice (a missed deprecation notice + evals rescuing it = model lifecycle management), record the story as an `example` and the practice as its own item, linked with `example_of`. Say in `details` when the practice is assembled from what was said rather than named by the speaker.
3. **Keep every number.** Each figure in the talk's results gets a `numbers` entry with `metric_type`; category breakdowns get one entry per category. `validate` reports `number_recall` against the summary's results section.
4. **Every named resource is its own item**, with its purpose and `url`/`url_source`.

## Size guidance

Roughly 40–60 items per 20-minute talk, 70+ for a 45-minute panel. Product-tour talks: one `tool` item per product that gets a description; products only named can share an item. Cover every section of the summary that holds substance; check the tools table and the results table are represented (`validate` reports `tool_recall` and `number_recall`).
