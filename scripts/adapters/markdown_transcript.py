#!/usr/bin/env python3
"""Example source adapter: Markdown transcripts with speaker labels -> the standard material format.

Every adapter has the same job (see docs/adapters.md):
  1. write one material file per session to <workspace>/sources/talks/<key>.md in the standard format, and
  2. write <workspace>/corpus.json, which lists the corpus, its speakers and its sessions.

This one reads a manifest (a JSON list, one entry per transcript) like demo/raw/sources.json and transcripts
in the style of the Engelberg Center corpus:

  **Speaker Name** [12:34] text of the turn ...
  [12:34] continuation paragraph ...
  [45:09] Name: inline turn ... Other Name: another inline turn ...

Standard library only. Usage:
  python scripts/adapters/markdown_transcript.py --manifest demo/raw/sources.json --workspace demo \
      --corpus-id genai-creativity-cycle-2023 --corpus-name "Generative AI & the Creativity Cycle Symposium (2023)"
"""
import argparse
import json
import re
from pathlib import Path

TURN_RE = re.compile(r"^\*\*(?P<name>[^*]+)\*\*\s*\[(?P<ts>\d{1,2}(?::\d{2}){1,2})\]\s*(?P<text>.*)$")
LINE_RE = re.compile(r"^\[(?P<ts>\d{1,2}(?::\d{2}){1,2})\]\s*(?P<text>.*)$")


def hms(ts):
    """'2:10' or '1:02:10' -> '00:02:10' / '01:02:10' (elapsed time)."""
    parts = [int(p) for p in ts.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0)
    h, m, s = parts
    return f"{h:02d}:{m:02d}:{s:02d}"


def slugify(s, n=50):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:n].rstrip("-")


def split_person(label):
    """'Name (Organisation)' -> (name, organisation)."""
    m = re.match(r"^\s*(.+?)\s*\((.+)\)\s*$", label)
    return (m.group(1), m.group(2)) if m else (label.strip(), "")


def convert(text):
    """Return (timeline lines, stats). Lines before the first timestamped line are the source's own header."""
    out, last_ts, started, unstamped = [], "00:00:00", False, 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = TURN_RE.match(line)
        if m:
            started = True
            last_ts = hms(m["ts"])
            out.append(f"> SPEAKER: {m['name'].strip()}")
            if m["text"].strip():
                out.append(f"[{last_ts}] {m['text'].strip()}")
            continue
        m = LINE_RE.match(line)
        if m:
            started = True
            last_ts = hms(m["ts"])
            if m["text"].strip():
                out.append(f"[{last_ts}] {m['text'].strip()}")
            continue
        if started:  # text without its own timestamp: keep it, under the last one seen
            unstamped += 1
            out.append(f"[{last_ts}] {line}")
    return out, {"lines": len([x for x in out if x.startswith("[")]), "unstamped": unstamped}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--corpus-id", required=True)
    ap.add_argument("--corpus-name", required=True)
    ap.add_argument("--own-domain", action="append", default=[], help="publisher or organiser domain (its links count as noise); repeatable")
    args = ap.parse_args()

    manifest = Path(args.manifest)
    ws = Path(args.workspace)
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    (ws / "sources" / "talks").mkdir(parents=True, exist_ok=True)

    speakers, sessions = {}, []

    def speaker_id(name, org=""):
        sid = "s-" + slugify(name, 40)
        role = ""
        if org.lower() in ("artist", "independent"):  # the episode notes give a role, not an organisation
            role, org = org, ""
        cur = speakers.setdefault(sid, {"id": sid, "name": name, "role": role, "organisation": org, "links": {}})
        if org and not cur["organisation"]:
            cur["organisation"] = org
        return sid

    for n, e in enumerate(entries, 1):
        src = manifest.parent / e["filename"]
        num = Path(e["filename"]).stem.split("-", 1)[0]
        short = Path(e["filename"]).stem.split("-", 1)[-1]
        key = f"{e.get('recorded_date', 'undated')}_{num}_{slugify(short)}"

        orgs = dict(split_person(x) for x in e.get("panelists_listed", []))
        mod_name, mod_org = split_person(e["moderator"]) if e.get("moderator") else ("", "")
        if mod_name:
            orgs[mod_name] = mod_org
        spoken = [x.strip() for x in (e.get("speakers") or "").split(",") if x.strip()]
        ids = [speaker_id(nm, orgs.get(nm, "")) for nm in spoken]
        listed_only = [split_person(x)[0] for x in e.get("panelists_listed", []) if split_person(x)[0] not in spoken]

        lines, stats = convert(src.read_text(encoding="utf-8"))
        material = ws / "sources" / "talks" / f"{key}.md"
        head = [
            f"# {e['title']}", "",
            f"- session key: `{key}`",
            f"- speakers: {', '.join(spoken)}" + (f" (moderator: {mod_name})" if mod_name else ""),
            f"- recorded: {e.get('recorded_date', 'not stated')}",
            f"- source: {e.get('source_url', '')}",
            f"- licence: {e.get('license', 'not stated')} ({e.get('license_url', '')})",
            f"- attribution: {e.get('original_citation', '')}",
            f"- converted from: {manifest.parent.name}/{e['filename']} by scripts/adapters/markdown_transcript.py "
            "(text unchanged; timestamps rewritten as HH:MM:SS elapsed time; speaker labels moved to `> SPEAKER:` lines)",
            "- transcript: machine-generated by the publisher; may contain transcription errors. "
            "Inline labels like 'Name:' inside a line are the publisher's and mark a change of speaker.",
            "",
            "Format: `[HH:MM:SS] text` is a transcript line (time elapsed since the start of the recording); "
            "`> SPEAKER: Name` marks where a labelled speaker turn starts. Paragraphs inside one turn often repeat "
            "the turn's start time.",
            "", "## Timeline", "",
        ]
        material.write_text("\n".join(head + lines) + "\n", encoding="utf-8", newline="\n")
        last = [x for x in lines if x.startswith("[")][-1][1:9]

        sessions.append({
            "key": key,
            "title": e["title"],
            "type": "panel",
            "track": None,
            "date": e.get("recorded_date"),
            "start": "00:00:00",
            "end": last,
            "speaker_ids": ids,
            "moderator_id": speaker_id(mod_name, mod_org) if mod_name else None,
            "listed_not_speaking": listed_only,
            "speaker_note": e.get("speaker_note"),
            "abstract": "",
            "material_file": f"sources/talks/{key}.md",
            "material_source": "publisher transcript (machine-generated)",
            "summary_file": f"summaries/{key}.md",
            "source_url": e.get("source_url"),
            "licence": e.get("license"),
            "licence_url": e.get("license_url"),
            "attribution": e.get("original_citation"),
        })
        print(f"{key}: {stats['lines']} lines ({stats['unstamped']} without their own timestamp), ends {last}")

    corpus = {
        "schema_version": 1,
        "corpus": {
            "id": args.corpus_id,
            "name": args.corpus_name,
            "time_label": "elapsed",
            "material_note": "Publisher's machine-generated transcripts with speaker labels; no slides. "
                             "Timestamps are elapsed time from the start of each recording.",
            "boilerplate_regex": None,
            "own_domains": args.own_domain,
        },
        "speakers": sorted(speakers.values(), key=lambda s: s["name"].lower()),
        "sessions": sessions,
    }
    (ws / "corpus.json").write_text(json.dumps(corpus, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"corpus.json: {len(sessions)} sessions, {len(speakers)} speakers")


if __name__ == "__main__":
    main()
