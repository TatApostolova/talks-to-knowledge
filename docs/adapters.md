# Source adapters

An adapter turns whatever you have (transcript files, caption files, an API, a podcast feed) into a **workspace** that `kb.py` and the agents understand. It is the only part you need to write for a new source.

## What an adapter must produce

```
<workspace>/
  corpus.json
  sources/talks/<session key>.md     one per session
```

### `corpus.json`

```json
{
  "schema_version": 1,
  "corpus": {
    "id": "short-kebab-id",
    "name": "Human-readable corpus name",
    "time_label": "elapsed",
    "material_note": "One sentence on what the material is and its known limits.",
    "boilerplate_regex": null,
    "own_domains": ["publisher.example"]
  },
  "speakers": [
    {"id": "s-jane-doe", "name": "Jane Doe", "role": "Librarian", "organisation": "City Library", "links": {}}
  ],
  "sessions": [
    {
      "key": "2023-09-13_01_short-slug",
      "title": "Exact session title",
      "type": "talk | panel | fireside | workshop",
      "track": null,
      "date": "2023-09-13",
      "start": "00:00:00",
      "end": "00:45:09",
      "speaker_ids": ["s-jane-doe"],
      "abstract": "",
      "material_file": "sources/talks/2023-09-13_01_short-slug.md",
      "material_source": "publisher transcript (machine-generated)",
      "summary_file": "summaries/2023-09-13_01_short-slug.md",
      "source_url": "https://...",
      "licence": "CC BY 4.0",
      "licence_url": "https://creativecommons.org/licenses/by/4.0/",
      "attribution": "Publisher, *Title* (date), URL"
    }
  ]
}
```

- `key`: stable, filename-safe, sortable. Every item id starts with it, so don't change keys once extraction has started.
- `time_label`: how to read timestamps: `elapsed` (time since the recording started) or a time zone such as `AEDT` for wall-clock captions.
- `boilerplate_regex`: slide text to ignore when harvesting links (sponsor slides and the like).
- `own_domains`: the organiser's or publisher's own sites; their links are classed as noise.
- `abstract`: optional. A session **without** a material file can still be extracted from its abstract, labelled `provenance: abstract` (what was promised, not delivered).
- Extra fields are allowed and ignored by `kb.py` (the demo adapter adds `moderator_id`, `listed_not_speaking`, `speaker_note`).

### Material files

```
# Session title

- any header lines you like: source, licence, how it was converted

## Timeline

> SPEAKER: Jane Doe
[00:01:10] Transcript text, one line per caption or paragraph.
[00:01:42] More text.

**SLIDE @ 00:02:05**
A description of the slide, as Markdown.
---
[00:02:07] Speech continues.
```

- Everything before `## Timeline` is free text for humans.
- `[HH:MM:SS] text`: one transcript line. Timestamps must be `HH:MM:SS`.
- `> SPEAKER: Name`: optional turn marker. `kb.py` ignores it; agents use it for attribution.
- `**SLIDE @ HH:MM:SS**` up to a line `---`: optional slide description.
- Keep the transcript text **exactly** as the source has it, including errors. Evidence quotes are matched against it.

## The example adapter

`scripts/adapters/markdown_transcript.py` reads Markdown transcripts where turns look like `**Name** [12:34] text`, continuation paragraphs like `[12:34] text`, plus a JSON manifest with titles, speakers, licences and citations (`demo/raw/sources.json`). Run it as in `demo/README.md`.

## Writing a new one

Common sources and what to watch for:

| Source | Notes |
|---|---|
| WebVTT / SRT caption files | Many short cues; merge cues into lines of a sentence or two so quotes don't span dozens of lines. Keep the first cue's start time |
| Live caption feeds | Mirror every poll to disk as it arrives; a rolling window loses text. Expect no speaker labels |
| Podcast transcripts on a web page | Save the page's own text; record the episode URL and the licence statement you found |
| Speech-to-text you run yourself | Record the model and settings in `material_source`; diarisation labels go in `> SPEAKER:` lines |
| Slide decks | Describe each slide as Markdown under `**SLIDE @ time**` at the moment it was shown, or at `00:00:00` in order if you only have the deck |

Check two or three converted files by eye before summarising anything, and re-run `kb.py registry` after every adapter run.
