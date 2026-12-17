# Extraction instructions (Layer 2, one session)

You extract **Layer 2 knowledge items** for ONE session into a JSON file. Run from the repository root; the workspace is `demo/` unless your task names another. Read this whole file before starting.

## Inputs

1. `schema/SCHEMA.md`: the contract. Read it fully; every rule applies.
2. One existing extract in `<workspace>/kb/extracted/`, if there is one: match its depth, style and granularity (it is a different talk; don't copy its content).
3. The session's entry in `<workspace>/kb/registry/sessions.json` (key, speakers, `summary_sha`, `material_sha`, and `attribution`, `source_url`, `licence`, `licence_url` for `source_attribution`).
4. The session **summary** `<workspace>/summaries/<key>.md`: use it as a map of what matters, never as evidence.
5. The session **material** `<workspace>/sources/talks/<key>.md`: the timestamped transcript (`[HH:MM:SS] text`), speaker turns (`> SPEAKER: Name`) and slide descriptions (`**SLIDE @ HH:MM:SS**`) where present. This is where every evidence quote comes from. If the summary's `material:` line names another material file, use that too and cite it as the evidence `source`.

## Procedure

1. Read the summary end to end, then the material. Note the gap remarks in the summary's front matter and "Material gaps" section.
2. Go through the summary section by section and list every distinct idea: concepts, patterns, practices, problems and their solutions, experiments, results, claims, limitations, trade-offs, anti-patterns, predictions, tools, resources, open questions, examples. Include Q&A content.
3. Apply the **atomicity and transferability test** to each: if part of an idea is applicable outside the original use case, make that part its own item, lead with the general principle, add general concept tags, and link it to the specific design.
4. For each item, find 1–3 **verbatim** quotes in the material (copy exactly, including caption mistakes; correct names only in `statement`). Use the caption or slide timestamp where the quote starts. For a quote spanning caption lines, join the lines with single spaces or use `...` to skip words.
5. Fill every required field. Use `not_stated` / `not_applicable` instead of guessing. Set `framing: generalised` whenever your title or statement goes beyond how the speaker put it.
6. Record every number from the talk in `numbers` with `metric_type`; one entry per category in breakdowns. Record conflicting values in `conflict`; don't pick one.
7. Multi-speaker sessions (panels, fireside chats, two speakers): set `speaker` on each item; use `attribution: inferred` and `confidence: medium` or `low` when the captions don't make the speaker certain. Audience questions: `attribution: audience`.
8. Write `coverage_notes`: gaps, inferred attribution, abstract promises not delivered, unresolved name spellings.
9. Write the file (path given in your task), then run the validator (command in your task). Fix every ERROR and re-run until it passes. Then read the warnings and the `tool_recall` / `number_recall` lists: add items for anything substantive that is missing (ignore sponsor/boilerplate and abstract-only numbers).

## Hard rules

- **Never invent.** Every item must be supported by its quotes. No content from the abstract (except resource `url` with `url_source: abstract`). No outside knowledge.
- **Layer 2 only.** No recommendations, no applicability judgements, no "this could be used for…" beyond what the speaker said. Leave `assessment` out.
- **Summary is not evidence.** Quotes come from `sources/talks/` files only.
- **Self-contained items.** Each statement must make sense alone, for a reader who never saw the talk.
- **Don't drop the unusual.** Small, odd or one-off ideas get items too.
- Expect 40–60 items for a 20-minute talk, 70+ for a 45-minute panel. Read SCHEMA.md's sections on evidence_type/metric_type, quoting practicalities and panels before you start.

## File header

```json
{
  "schema_version": 1,
  "conference": "<corpus id from corpus.json>",
  "session": "<key>",
  "extracted_at": "<ISO timestamp with offset>",
  "extracted_by": "<your model id>",
  "sources": [
    {"path": "<summary_file>", "sha256": "<summary_sha>"},
    {"path": "<material_file>", "sha256": "<material_sha>"}
  ],
  "coverage_notes": "...",
  "source_attribution": {
    "citation": "<attribution from corpus.json, verbatim>",
    "source_url": "<source_url>",
    "licence": "<licence>",
    "licence_url": "<licence_url>",
    "changes": "Knowledge items extracted from the transcript by <your model id> on <date>: statements paraphrase, evidence quotes are verbatim. Not endorsed by the speakers or the publisher."
  },
  "items": [ ... ]
}
```

Add any other material file you quoted from to `sources` (its sha can be `null`).

Validate with `python scripts/kb.py validate <key>` (add `--root <workspace>` for another workspace; add `--no-state` when several agents validate in parallel).

## Report back (short)

Items count by type; validator result line (errors, warnings, tool_recall, number_recall); anything you could not resolve. For a rule that is unclear, follow SCHEMA.md's 'Best-judgement defaults': pick the closest sensible label, explain it in `details`, and mention it in one line. Precision isn't the goal, so don't stop to ask.
