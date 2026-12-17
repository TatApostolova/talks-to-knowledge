# Lessons learned

From building a knowledge base for AI Engineer Sydney 2026 (103 sessions, attended remotely by an AI agent through Conffab AgentPass: live captions, slide descriptions, session archives) with an AI agent on a personal subscription, then generalising it. No conference material is included in this repository.

## About sources

- **Live captions and recordings are different materials.** Live captions have no speaker labels, mishear names and numbers, and can lose speech outside the scheduled slot. A recording-based transcript, if one appears later, is better; design for swapping material in (hashes, `stale` flags) rather than waiting.
- **Mirror everything immediately.** A rolling caption window or a web page can change or vanish. Keep raw copies, never edit them, and store conversions separately.
- **Schedules lie.** Talks start late and overrun. Cut recordings by schedule only as a first pass, and let summarisers check the neighbouring slice when a talk is cut at either end.
- **Record licences at ingest.** Looking up who owns what afterwards is slow. Store the licence and attribution with every session and print them with every citation.

## About summaries and items

- **Never filter by relevance.** The user explicitly wanted the things they didn't know to look for. Odd, one-off ideas proved some of the most interesting items.
- **Keep "said", "shown" and "inferred" apart from the start.** Separating them afterwards is nearly impossible. Provenance labels in summaries and separate layers on disk make it routine.
- **The summary is a map, not evidence.** Extraction agents that quote summaries produce confident items nobody said. Quoting the transcript, checked by code, removes that failure.
- **Write items to transfer.** A design choice described inside one speaker's niche project is useful to someone in another field only if the item leads with the general principle and is tagged with general concepts, not just the project's own vocabulary.
- **Let agents decide unclear labels.** Asking a person about every edge case stalls the pipeline and the answers are rarely decisive. A "best-judgement defaults" section plus one line of reasoning in `details` works better.
- **Separate "how we know it was said" from "how the speaker knows it".** `provenance` and `evidence_type` answer different questions; mixing them hides vendor claims and opinions behind confident wording.

## About running it

- **Parallel agents, one session each.** Sessions are independent, so summaries and extracts parallelise well. Give each agent one file to write and let them validate with `--no-state`; run one full `validate --all` at the end.
- **Fix and retry without asking.** Scripts meet new formats constantly. Letting the agent diagnose, fix, record the fix and carry on kept runs moving.
- **Use the strongest model for extraction.** Quote accuracy, atomicity and labelling are where weaker models cost the most rework.
- **Briefs and collections on demand.** Generating every possible theme up front wastes effort; generate the ones someone asks for.

## Running it on a subscription

Agent work is metered. On a Pro-level subscription with a rolling 5-hour usage window:

- summarising about 21 talks of 18 minutes used roughly half of one window;
- extraction with the strongest model took several windows for the full conference;
- the tool itself (`kb.py`) uses no model and no network.

What helped:

- **One batch per window**, scheduled after the window resets, rather than two batches competing for one window.
- **State on disk.** Every step reads and writes files (`kb/state.json`, `kb.py next`), so an interrupted run resumes where it stopped and delaying a batch loses nothing.
- **Capture is not agent work.** A plain script that polls and saves captions costs nothing; keep agents for summarising and extracting.
