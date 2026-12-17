# Summary instructions (Layer 2, one session)

You write a **detailed, self-contained Markdown summary** of ONE session. Run from the repository root; the workspace is `demo/` unless your task names another.

## Inputs

1. The session's entry in `<workspace>/corpus.json` (key, title, speakers with roles and organisations, source, licence, attribution).
2. The material file `<workspace>/sources/talks/<key>.md`: `[HH:MM:SS] text` transcript lines, `> SPEAKER: Name` turn markers, and `**SLIDE @ HH:MM:SS**` slide descriptions where the material has slides.
3. The template `templates/session-summary.md`. Follow its structure and front matter.

## Rules

- **Fairly detailed and self-contained.** Preserve the speakers' terminology, numbers, named tools, laws, organisations and examples. Don't compress a substantive talk into generic bullets. A reader who never heard the talk must be able to follow every idea.
- **Separate what was said, what was demonstrated and your own reading.** Plain text is what speakers said or showed. Mark `[Demo]`, `[Claim]` and `[Interpretation]` as the template's legend says. Keep interpretation rare and short.
- **Never invent.** If the transcript has gaps or garbles, say so under "Material gaps". Never fill a gap from the abstract or your own knowledge and present it as what was said. Quote the abstract only as "abstract".
- **Names.** Machine transcripts mishear names. Correct an obvious mishearing only when `corpus.json`, a slide or the speaker's own introduction confirms the correct form, and note the correction under "Material gaps".
- **Panels.** Say who said what. Speaker labels can be wrong; when content contradicts a label (someone introducing themselves under another person's label), follow the content and note it. Fill "Points of disagreement".
- **Q&A.** Capture audience questions and answers where the transcript contains them.
- **Credit the source.** Fill the `attribution`, `licence` and `source` front matter and the "Source and licence" / "Changes" lines under the title from the session's `corpus.json` entry, verbatim. They travel with the file when someone copies it out of the repository, which is what the source licence requires.
- **Don't filter.** Small, odd or one-off ideas belong in the summary. The point of the collection is to find what the reader doesn't know yet.
- **Context budget.** Work from the one material file. Sessions are independent, so several can be summarised in parallel by separate agents.

## Output

Write `<workspace>/summaries/<key>.md` (the path `corpus.json` gives as `summary_file`). Then run `python scripts/kb.py registry` so the summary is registered. Report back in two lines: word count of the summary and any material problems.
