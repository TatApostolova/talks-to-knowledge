# Guide: Consent, credit and pay for creators (Generative AI & the Creativity Cycle Symposium (2023))

Generated 2026-12-18 by `kb.py export notebooklm creators-consent-credit-pay`. **Read this first.** It tells you (the notebook's AI, or a person) what each source contains and where to look for what.

**Collection:** How creators could consent to, be credited for and be paid for AI use of their work; labour and power behind it.  
**Scope:** 115 knowledge items from 7 talks; theme concepts: consent, opt-out, creator-compensation, creator-livelihoods, creator-control, attribution, creative-labour, power-imbalance, universal-basic-income, contracts, terms-of-service.

## Sources in this notebook

| File | What it contains | Use it for |
|---|---|---|
| `00-guide.md` | This guide: file map, label meanings, caveats, talk index | Finding where something is |
| `01-theme-brief.md` | Learning brief (Layer 3, interpretation): one-minute summary, key ideas with examples, disagreements, results worth remembering, 'try this' suggestions; speaker claims cite item IDs `[item-id]` | Start here, and for audio overviews; treat as interpretation, verify in 03/04 |
| `02-talk-summaries-part-1.md` | Full summaries of 7 talks (TL;DR, sections, tools, numbers, material gaps), most items first; headed `# TALK:` | Understanding one talk end to end |
| `03-evidence-items.md` | Every knowledge item: ID, type, labels, statement, numbers (with conflicts), verbatim quotes with timestamps; grouped by talk | Exact claims, numbers and quotes to cite |
| `04-transcripts-part-1.md` | Full transcripts of 7 talks; headed `# TRANSCRIPT:` | Checking what was actually said, context around a quote |

## How to find things

- **A talk:** search its title or session key. The key appears in every file under `# TALK:` / `# TRANSCRIPT:` headings and on every item.
- **An item:** item IDs look like `<session key>#<slug>`. The brief cites them in brackets; find the full item in `03-evidence-items.md`.
- **A quote in context:** evidence lines give the source file and timestamp; open the talk in the transcript part listed in the index below and look for `[HH:MM:SS]` near that time (±2 minutes).
- **Numbers:** in `03` each number has a `metric_type`; `CONFLICT` marks where speech and slide disagreed; neither value is settled.

## What the labels mean

- **provenance:** `said` (speech), `slide` (slide only), `demonstrated` (shown working live), `abstract` (session without material: describes what was promised, not delivered).
- **attribution:** `speaker`; `inferred` (several speakers, captions don't say who; treat as uncertain); `mc`; `audience`; `other`.
- **evidence_type:** how the speaker knows: `measured_experiment`, `production_experience`, `demo`, `cited_research`, `anecdote`, `opinion`, `vendor_claim` (about the speaker's own product), `not_stated`.
- **metric_type:** `measured`, `claimed`, `estimate`, `target`, `illustrative`.
- **framing:** `speaker` = as the speaker put it; `generalised` = the extractor stated the principle more generally (the quotes show the original).

## Caveats

- Material: Publisher's machine-generated transcripts with speaker labels; no slides. Timestamps are elapsed time from the start of each recording. Machine transcripts mis-hear names and numbers.
- The brief and cross-talk links are interpretation; items and transcripts are the record.

## Sources and licences

Summaries, items and quotes in this notebook are adaptations of the sources below (statements paraphrase, quotes are verbatim). They are not endorsed by the speakers or publishers. Keep these attributions when you share anything made from this notebook.

- `2023-09-13_01_digital-transformation`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Can AI propel cultural heritage institutions through their digital transformation?* (Sept. 25, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-can-ai-propel-cultural-heritage-institutions-through-their-digital-transformation-A_nY0X_C Licence: CC BY 4.0 International ()
- `2023-09-13_02_culture-as-public-good`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Can AI help everyone enjoy culture as a global public good?* (Sept. 26, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-can-ai-help-everyone-enjoy-culture-as-a-global-public-good-LAWN38h6 Licence: CC BY 4.0 International ()
- `2023-09-13_03_fair-remuneration`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Fair remuneration of creators — Can AI be an answer?* (Sept. 27, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-fair-remuneration-of-creators-can-ai-be-an-answer-e0jNr8dU Licence: CC BY 4.0 International ()
- `2023-09-13_04_copyright-and-open-data`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Copyright and open sharing of heritage collections and data: bounty or bane for creativity in the age of AI?* (Sept. 28, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-copyright-and-open-sharing-of-heritage-collections-and-data-bounty-or-bane-for-creativity-in-the-age-of-ai-IX7F5DpJ Licence: CC BY 4.0 International ()
- `2023-09-13_05_creativity-and-collaboration`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Creativity, machines, and the heritage commons — What collaboration opportunities are there?* (Oct. 2, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-creativity-machines-and-the-heritage-commons-what-collaboration-opportunities-are-there-91LsyNOe Licence: CC BY 4.0 International ()
- `2023-09-13_06_users-as-creators`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Users are creators — Is AI blurring the lines of creativity in the copyright framework?* (Oct. 3, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-users-are-creators-is-ai-blurring-the-lines-of-creativity-in-the-copyright-framework-Q7dsC1ws Licence: CC BY 4.0 International ()
- `2023-09-13_07_diversity-and-cultural-identity`: Engelberg Center Live!, *GenAI & the Creativity Cycle: Diversity, inclusivity, sustainability, and cultural identity — What role for AI?* (Sept. 29, 2023), https://eclive.engelberg.center/episodes/genai-the-creativity-cycle-diversity-inclusivity-sustainability-and-cultural-identity-what-role-for-ai-A6B1brCt Licence: CC BY 4.0 International ()

## For agents with file access

The knowledge base this was exported from has a command-line tool (see AGENTS.md in its repository): `python scripts/kb.py search "..."`, `get <item-id>`, `related <item-id>`, `source <session-key> --ts HH:MM:SS`.

## Talk index (most items first)

| Talk | Speakers | When | Items | Summary file | Transcript file |
|---|---|---|---|---|---|
| GenAI & the Creativity Cycle: Fair remuneration of creators — Can AI be an answer? `2023-09-13_03_fair-remuneration` | Ami Bhatt (McKinsey & Co); Justin Haan (Morrison Foerster); Wade Wallerstein (Grey Area); karen darricades (CC Canada); Carla Gannis (NYU) | 2023-09-13 | 33 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
| GenAI & the Creativity Cycle: Users are creators — Is AI blurring the lines of creativity in the copyright framework? `2023-09-13_06_users-as-creators` | Scott Sholder (CDAS); Kayvan Ghaffari (MakersPlace); Jennie Rose Halperin (Library Futures); Heather Timm (Artist) | 2023-09-13 | 25 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
| GenAI & the Creativity Cycle: Copyright and open sharing of heritage collections and data: bounty or bane for creativity in the age of AI? `2023-09-13_04_copyright-and-open-data` | Marta Belcher (Filecoin Foundation); Aviya Skowron (EleutherAI); Dave Hansen (Authors Alliance); Rebekah Tweed (All Tech Is Human); Eryk Salvaggio (Siegel Family Endowment) | 2023-09-13 | 19 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
| GenAI & the Creativity Cycle: Creativity, machines, and the heritage commons — What collaboration opportunities are there? `2023-09-13_05_creativity-and-collaboration` | Nitcha Tothong (elekhlekha artist collective); Sasha Stiles (Artist); Max Sills (Midjourney); Sarvesh Mahajan (Crowell & Moring) | 2023-09-13 | 16 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
| GenAI & the Creativity Cycle: Can AI help everyone enjoy culture as a global public good? `2023-09-13_02_culture-as-public-good` | Brigitte Vézina (Creative Commons); Yacine Jernite (Hugging Face); Stacey Lantagne (Western New England University); Nicholas Garcia (Public Knowledge) | 2023-09-13 | 14 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
| GenAI & the Creativity Cycle: Diversity, inclusivity, sustainability, and cultural identity — What role for AI? `2023-09-13_07_diversity-and-cultural-identity` | Matthew Allen (BRIC Arts); Allison Sherrick (METRO); Kengchakaj (elekhlekha artist collective); Jocelyn Miyara (Creative Commons) | 2023-09-13 | 5 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
| GenAI & the Creativity Cycle: Can AI propel cultural heritage institutions through their digital transformation? `2023-09-13_01_digital-transformation` | Mike Kemezis (Connecticut Humanities); Garvita Kapur (The New York Public Library); Abbey Potter (Library of Congress); Amanda Figueroa (Curationist) | 2023-09-13 | 3 | 02-talk-summaries-part-1.md | 04-transcripts-part-1.md |
