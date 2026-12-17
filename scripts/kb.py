#!/usr/bin/env python3
"""talks-to-knowledge: knowledge base tooling for talk transcripts (standard library only).

Works on a workspace folder (default: ./demo next to scripts/, or --root, or the KB_ROOT environment variable):
  corpus.json           the corpus, its speakers and sessions (written by a source adapter)
  sources/talks/        one material file per session: `[HH:MM:SS] text` lines, optional `**SLIDE @ HH:MM:SS**` blocks
  summaries/            one detailed summary per session (written by an agent from templates/session-summary.md)
  kb/registry/          deterministic harvest of sessions, speakers, links and source hashes
  kb/extracted/         CANONICAL knowledge items, one JSON file per session (written by extraction agents)
  kb/kb.sqlite          GENERATED search index (delete freely; `kb.py build` recreates it)

Layers and rules: AGENTS.md and schema/SCHEMA.md at the repository root.

Commands:
  next                        what to do next: sessions without a summary, extract, or with a failed/stale extract
  registry                    harvest sessions/speakers/resources and source hashes from corpus.json (no model)
  validate [KEY|FILE ...|--all] [--no-state]   check extracts: schema, quotes exist in sources, timestamps, numbers
  build                       rebuild kb.sqlite from registry + extracts + raw sources
  search QUERY [--type T] [--maturity M] [--evidence E] [--area A] [--scope auto|items|sources|resources|all] [--session S] [-n N] [--json]
  get ID                      one item (full, with evidence) or one session card
  related ID                  linked items and items sharing concepts in other sessions
  source KEY [--ts HH:MM:SS] [--window SEC]   raw transcript/slides around a time
  status                      extraction progress per session
  concepts / links / retrieval / probe / areas / export notebooklm   Pass 2 and Layer 3 helpers (see docs/method.md)
"""
import argparse
import bisect
import difflib
import datetime as dt
import hashlib
import json
import math
import re
import sqlite3
import sys
from pathlib import Path

import os


def _workspace():
    """Workspace root: --root argument, else KB_ROOT, else ./demo next to scripts/."""
    for i, a in enumerate(sys.argv):
        if a == "--root" and i + 1 < len(sys.argv):
            root = sys.argv[i + 1]
            del sys.argv[i:i + 2]
            return Path(root).resolve()
        if a.startswith("--root="):
            del sys.argv[i]
            return Path(a.split("=", 1)[1]).resolve()
    if os.environ.get("KB_ROOT"):
        return Path(os.environ["KB_ROOT"]).resolve()
    return Path(__file__).resolve().parent.parent / "demo"


ROOT = _workspace()
KB = ROOT / "kb"
REG = KB / "registry"
EXT = KB / "extracted"
VOCAB = KB / "vocab"
DB = KB / "kb.sqlite"
STATE = KB / "state.json"
CORPUS_FILE = ROOT / "corpus.json"
SCHEMA_VERSION = 1


def corpus():
    d = load_json(CORPUS_FILE)
    if not d:
        sys.exit(f"{CORPUS_FILE} missing: run a source adapter first (see docs/adapters.md), or pass --root")
    return d


def corpus_meta():
    return (load_json(CORPUS_FILE) or {}).get("corpus", {})


CONFERENCE = None  # set from corpus.json in main()

ITEM_TYPES = {"concept", "pattern", "practice", "problem", "solution", "experiment", "result",
              "claim", "limitation", "trade_off", "anti_pattern", "prediction", "tool", "resource",
              "open_question", "example"}
PROVENANCE = {"said", "demonstrated", "slide", "abstract"}
ATTRIBUTION = {"speaker", "inferred", "audience", "mc", "other"}
CONFIDENCE = {"high", "medium", "low"}
STANCE = {"recommended", "cautioned", "neutral", "rejected"}
EVIDENCE_KINDS = {"speech", "slide", "abstract"}
MATURITY = {"idea", "experiment", "prototype", "production", "not_stated", "not_applicable"}
EVIDENCE_TYPE = {"opinion", "anecdote", "production_experience", "measured_experiment", "demo", "cited_research",
                 "vendor_claim",
                 "not_stated", "not_applicable"}
MODEL_SPECIFICITY = {"model_agnostic", "model_family_specific", "version_specific", "not_stated", "not_applicable"}
METRIC_TYPE = {"measured", "target", "estimate", "illustrative", "claimed"}
FRAMING = {"speaker", "generalised"}
URL_SOURCE = {"slide", "speech", "abstract", "speaker_profile", "not_captured"}
LINK_RELS = {"addresses", "alternative_to", "builds_on", "contradicts", "agrees_with",
             "uses", "example_of", "part_of", "measures", "refines"}
KEBAB = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TS_RE = re.compile(r"^\d{2}:\d{2}:\d{2}$")
TS_TOLERANCE = 150  # seconds between evidence ts and where the quote is found

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# ---------------------------------------------------------------- helpers

def load_json(p, default=None):
    p = Path(p)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def save_json(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def sha256(p):
    p = ROOT / p if not Path(p).is_absolute() else Path(p)
    if not p.exists():
        return None
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16]


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def norm(s):
    s = s.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return s.strip()


def to_sec(ts):
    h, m, s = (int(x) for x in ts.split(":"))
    return h * 3600 + m * 60 + s


def slugify(s, n=60):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s[:n].rstrip("-")


def now_iso():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


# ---------------------------------------------------------------- corpus / material parsing

def corpus_sessions():
    return {s["key"]: s for s in corpus()["sessions"]}


def speakers_by_id():
    return {s["id"]: s for s in corpus().get("speakers", [])}


def abstract_of(key):
    return (corpus_sessions().get(key) or {}).get("abstract") or ""


SLIDE_RE = re.compile(r"^\*\*SLIDE @ (\d{2}:\d{2}:\d{2})\*\*")
CAP_RE = re.compile(r"^\[(\d{2}:\d{2}:\d{2})\] ?(.*)$")
_bp = (load_json(ROOT / "corpus.json") or {}).get("corpus", {}).get("boilerplate_regex") if (ROOT / "corpus.json").exists() else None
BOILERPLATE = re.compile(_bp or r"(?!x)x", re.I)  # slide text to ignore (sponsor slides etc.); matches nothing by default

_talk_cache = {}


def parse_talk(path):
    """Return header fields, abstract text and timeline events [(sec, ts, kind, text)]."""
    path = Path(path)
    if path in _talk_cache:
        return _talk_cache[path]
    text = path.read_text(encoding="utf-8")
    head, _, timeline = text.partition("## Timeline")
    info = {"path": rel(path), "key": path.stem}
    events = []
    slide_ts, slide_lines = None, []

    def flush():
        if slide_ts and slide_lines:
            body = "\n".join(slide_lines).strip()
            if body:
                events.append((to_sec(slide_ts), slide_ts, "slide", body))

    in_slide = in_fence = False
    tl_lines = timeline.splitlines()

    def ends_slide(i):
        # A '---' ends the slide only if the next non-blank line is a caption,
        # a new slide or the end of the timeline; otherwise it is a markdown
        # rule inside the slide description.
        for nxt in tl_lines[i + 1:]:
            if nxt.strip():
                return bool(CAP_RE.match(nxt) or SLIDE_RE.match(nxt))
        return True

    for idx, line in enumerate(tl_lines):
        sm = SLIDE_RE.match(line)
        if sm:
            flush()
            slide_ts, slide_lines, in_slide, in_fence = sm[1], [], True, False
            continue
        if in_slide:
            if line.strip().startswith("```"):
                in_fence = not in_fence
            if line.strip() == "---" and not in_fence and ends_slide(idx):
                flush()
                in_slide, slide_ts, slide_lines = False, None, []
            else:
                slide_lines.append(line)
            continue
        cm = CAP_RE.match(line)
        if cm:
            events.append((to_sec(cm[1]), cm[1], "speech", cm[2]))
    flush()
    events.sort(key=lambda e: e[0])
    info["events"] = events
    _talk_cache[path] = info
    return info


class QuoteIndex:
    """Normalised concatenation of a talk's events for verbatim quote lookup."""

    def __init__(self, events):
        parts, self.offsets, self.secs, self.kinds = [], [], [], []
        pos = 0
        for sec, _ts, kind, txt in events:
            n = norm(txt)
            if not n:
                continue
            self.offsets.append(pos)
            self.secs.append(sec)
            self.kinds.append(kind)
            parts.append(n)
            pos += len(n) + 1
        self.text = " ".join(parts)

    def find(self, quote):
        """Yield (sec, kind) for each occurrence of the quote (supports '...' gaps)."""
        pieces = [norm(p) for p in re.split(r"\.\.\.|…", quote)]
        pieces = [p for p in pieces if p]
        if not pieces:
            return []
        hits, start = [], 0
        while True:
            i = self.text.find(pieces[0], start)
            if i < 0:
                break
            ok, cur = True, i + len(pieces[0])
            for p in pieces[1:]:
                j = self.text.find(p, cur)
                if j < 0 or j - cur > 600:
                    ok = False
                    break
                cur = j + len(p)
            if ok:
                k = bisect.bisect_right(self.offsets, i) - 1
                hits.append((self.secs[k], self.kinds[k]))
            start = i + 1
        return hits


# ---------------------------------------------------------------- Phase 2: registry

URL_RE = re.compile(r"https?://[^\s)\]>\"'`*|<]+", re.I)
TLDS = r"com\.au|com|org|io|ai|dev|net|sh|co|app|build|xyz|au|tech|so|gg|me|wtf|link|page|run|cloud|info|systems|tools|works|studio|labs|example"
BARE_RE = re.compile(r"(?<![\w@/.\-])((?:[a-z0-9][a-z0-9\-]*\.)+(?:" + TLDS + r")(?:/[^\s)\]>\"'`*|<,;]*)?)(?![\w\-])", re.I)
FILE_EXT = re.compile(r"\.(py|js|ts|md|json|yaml|yml|txt|sh|toml)$", re.I)
TIME_LABEL = ((load_json(ROOT / "corpus.json") or {}).get("corpus", {}).get("time_label") or "") \
    if (ROOT / "corpus.json").exists() else ""
OWN_DOMAINS = [d.lower() for d in ((load_json(ROOT / "corpus.json") or {}).get("corpus", {}).get("own_domains") or [])] \
    if (ROOT / "corpus.json").exists() else []


def url_key(u):
    u = re.sub(r"^https?://", "", u.strip(), flags=re.I)
    u = re.sub(r"^www\.", "", u, flags=re.I)
    return u.rstrip("/.,;:!?)").lower()


def classify_url(k):
    if re.search(r"(^|\.)example\.com|\.example(/|$)|^localhost", k):
        return "placeholder"
    if k.startswith("google.com/search"):
        return "noise"
    if "dqw4w9wgxcq" in k:
        return "joke"
    host = k.split("/")[0]
    if any(d and (host == d or host.endswith("." + d)) for d in OWN_DOMAINS):
        return "conference"  # the organiser's or publisher's own sites (corpus.json own_domains)
    if re.match(r"(github\.com|gitlab\.com|codeberg\.org|bitbucket\.org)/[^/]+/[^/]+", k):
        return "repo"
    if re.match(r"huggingface\.co/(?!blog)[^/]+/[^/]+", k):
        return "model_or_dataset"
    if re.match(r"(github\.com|gitlab\.com|huggingface\.co)/[^/]+$", k):
        return "code_org"
    if re.search(r"doi\.org|arxiv\.org|acm\.org|ieee|openreview|ssrn|semanticscholar|aclanthology", k):
        return "paper"
    if re.search(r"linkedin\.com|(^|\.)x\.com|twitter\.com|bsky|mastodon|threads\.net", k):
        return "social"
    if "/" in k:
        return "article_or_page"
    return "site"


def harvest_text_urls(text):
    found = []
    for m in URL_RE.finditer(text):
        found.append(m.group(0))
    stripped = URL_RE.sub(" ", text)
    for m in BARE_RE.finditer(stripped):
        u = m.group(1)
        host = u.split("/")[0]
        if FILE_EXT.search(host) or any(len(lbl) > 25 for lbl in host.split(".")):
            continue
        found.append(u)
    return found


def cmd_registry(args):
    c = corpus()
    spk = speakers_by_id()
    summaries_text = " ".join(p.read_text(encoding="utf-8").lower()
                              for p in (ROOT / "summaries").rglob("*.md"))

    def who(sid):
        x = spk.get(sid, {"name": sid})
        extra = ", ".join(v for v in (x.get("role"), x.get("organisation")) if v)
        return f"{x['name']} ({extra})" if extra else x["name"]

    # --- sessions
    sessions = []
    for s in sorted(c["sessions"], key=lambda s: (s.get("date") or "", s.get("start") or "", s["key"])):
        summary = s.get("summary_file") if s.get("summary_file") and (ROOT / s["summary_file"]).exists() else None
        material = s.get("material_file") if s.get("material_file") and (ROOT / s["material_file"]).exists() else None
        desc = (s.get("abstract") or "").strip()
        sessions.append({
            "key": s["key"], "conference": CONFERENCE,
            "title": s["title"], "type": s.get("type"), "track": s.get("track"),
            "date": s.get("date"), "start": s.get("start"), "end": s.get("end"),
            "speaker_ids": s.get("speaker_ids", []),
            "speakers": [who(x) for x in s.get("speaker_ids", [])],
            "related_keys": s.get("related_keys", []),
            "material_source": s.get("material_source"),
            "has_abstract": len(desc) >= 40,
            "summary_file": summary, "summary_sha": sha256(summary) if summary else None,
            "material_file": material, "material_sha": sha256(material) if material else None,
            "source_url": s.get("source_url"), "licence": s.get("licence"), "licence_url": s.get("licence_url"),
            "attribution": s.get("attribution"),
        })
    save_json(REG / "sessions.json", {"conference": CONFERENCE, "generated_at": now_iso(),
                                      "count": len(sessions), "sessions": sessions})

    # --- speakers
    sp_out = []
    for sid, s in sorted(spk.items(), key=lambda kv: kv[1]["name"].lower()):
        sp_out.append({
            "id": sid, "name": s["name"], "role": s.get("role"), "organisation": s.get("organisation"),
            "bio": s.get("bio"), "links": {k: v for k, v in (s.get("links") or {}).items() if v},
            "sessions": [x["key"] for x in sessions if sid in x["speaker_ids"]],
        })
    save_json(REG / "speakers.json", {"conference": CONFERENCE, "generated_at": now_iso(),
                                      "count": len(sp_out), "speakers": sp_out})

    # --- resources (links)
    res = {}

    def add(url, session, origin, ts=None, context=None, speaker=None):
        k = url_key(url)
        if len(k) < 4 or "." not in k.split("/")[0]:
            return
        rid = (k, session, origin)
        if rid in res:
            res[rid]["occurrences"] += 1
            return
        res[rid] = {"url": k, "kind": classify_url(k), "session": session, "origin": origin,
                    "first_ts": ts, "occurrences": 1, "speaker_id": speaker, "context": (context or "")[:200],
                    "in_summary": k in summaries_text}

    for s in sessions:
        if s["material_file"]:
            t = parse_talk(ROOT / s["material_file"])
            for sec, ts, kind, txt in t["events"]:
                if kind == "slide" and BOILERPLATE.search(txt):
                    continue
                for u in harvest_text_urls(txt):
                    add(u, s["key"], kind, ts, txt.replace("\n", " "))
        desc = abstract_of(s["key"])
        for u in harvest_text_urls(desc):
            add(u, s["key"], "abstract", context=desc)
    for sp in sp_out:
        for net, u in sp["links"].items():
            for sk in sp["sessions"] or [None]:
                add(u, sk, "speaker_profile", speaker=sp["id"], context=f"{sp['name']} ({net})")
    res_list = sorted(res.values(), key=lambda r: (r["session"] or "", r["first_ts"] or "", r["url"]))
    kinds = {}
    for r in res_list:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    save_json(REG / "resources.json", {"conference": CONFERENCE, "generated_at": now_iso(),
                                       "count": len(res_list), "by_kind": kinds,
                                       "note": "Harvested by regex from transcripts, slide descriptions, abstracts and speaker profiles. Not fetched. Kinds placeholder/noise/joke/conference are noise. Machine transcripts and AI slide descriptions can misread URLs.",
                                       "resources": res_list})

    # --- extraction state (initialise; never downgrades existing status)
    state = load_json(STATE, {"schema_version": SCHEMA_VERSION, "sessions": {}})
    for s in sessions:
        e = state["sessions"].setdefault(s["key"], {"status": "pending"})
        e["mode"] = "transcript" if s["material_file"] else "abstract_only"
        e["summary_sha"], e["material_sha"] = s["summary_sha"], s["material_sha"]
        x = EXT / f"{s['key']}.json"
        if x.exists():
            used = {u["path"]: u.get("sha256") for u in load_json(x).get("sources", [])}
            stale = any(used.get(p) not in (None, h) for p, h in
                        ((s["summary_file"], s["summary_sha"]), (s["material_file"], s["material_sha"])) if p)
            e["stale"] = stale
    save_json(STATE, state)

    print(f"sessions: {len(sessions)} ({sum(1 for s in sessions if s['summary_file'])} with a summary)")
    print(f"speakers: {len(sp_out)}")
    print(f"resources: {len(res_list)} by kind {kinds}")
    missing = sorted({r['url'] for r in res_list if r['origin'] in ('slide', 'speech') and not r['in_summary']
                      and r['kind'] not in ('placeholder', 'noise', 'joke', 'conference')})
    if any(s["summary_file"] for s in sessions):
        print(f"talk URLs not in any summary: {len(missing)}")
        for m in missing:
            print("   ", m)


def cmd_next(args):
    """What to do next, in pipeline order: summarise, then extract, then fix failed or stale extracts."""
    regs = registry_sessions()
    state = load_json(STATE, {"sessions": {}})["sessions"]
    todo = []
    for k, s in regs.items():
        st = state.get(k, {})
        if not s["summary_file"]:
            todo.append(("summarise", k, s.get("material_file") or "(abstract only)",
                         (corpus_sessions().get(k) or {}).get("summary_file") or f"summaries/{k}.md"))
        elif not (EXT / f"{k}.json").exists():
            todo.append(("extract", k, s["summary_file"], f"kb/extracted/{k}.json"))
        elif st.get("status") == "failed":
            todo.append(("fix-extract", k, f"kb/extracted/{k}.json", "python scripts/kb.py validate " + k))
        elif st.get("stale"):
            todo.append(("re-extract", k, s["summary_file"], f"kb/extracted/{k}.json"))
    if not todo:
        print("nothing to do: every session has a summary and a validated, current extract")
        return
    for step, k, src, target in todo[:args.n]:
        print(f"{step:12} {k}\n             from {src}\n             to   {target}")
    if len(todo) > args.n:
        print(f"... {len(todo) - args.n} more")


# ---------------------------------------------------------------- validation

def registry_sessions():
    d = load_json(REG / "sessions.json")
    if not d:
        sys.exit(f"{REG / 'sessions.json'} missing: run `python scripts/kb.py registry` first")
    return {s["key"]: s for s in d["sessions"]}


def validate_extract(path, regs):
    """Return (errors, warnings, info) for one extract file."""
    errors, warnings, info = [], [], {}
    try:
        d = load_json(path)
    except json.JSONDecodeError as ex:
        return [f"invalid JSON: {ex}"], [], info
    key = Path(path).stem
    s = regs.get(key)
    if not s:
        return [f"unknown session key {key}"], [], info
    if d.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    for f, want in (("conference", CONFERENCE), ("session", key)):
        if d.get(f) != want:
            errors.append(f"{f} must be {want!r}")
    for f in ("extracted_at", "extracted_by"):
        if not d.get(f):
            errors.append(f"missing {f}")
    # the source's credit travels with the file (licences such as CC BY require it when the file is shared)
    if s.get("attribution") or s.get("licence"):
        sa = d.get("source_attribution")
        if not isinstance(sa, dict):
            errors.append("missing source_attribution (copy citation, source_url, licence, licence_url from corpus.json; add changes)")
        else:
            for f, want in (("citation", s.get("attribution")), ("source_url", s.get("source_url")),
                            ("licence", s.get("licence")), ("licence_url", s.get("licence_url"))):
                if want and sa.get(f) != want:
                    errors.append(f"source_attribution.{f} must equal the session's corpus.json value {want!r}")
            if not (sa.get("changes") or "").strip():
                errors.append("source_attribution.changes must say how this file differs from the source")
    streamed = bool(s["material_file"])
    items = d.get("items")
    if not isinstance(items, list) or not items:
        return errors + ["items must be a non-empty list"], warnings, info

    talks = {}

    def qindex(src):
        if src not in talks:
            p = ROOT / src
            if p.exists():
                ev = parse_talk(p)["events"]
                # full timeline, plus speech-only so a quote may run across an interleaved slide block
                talks[src] = (QuoteIndex(ev), QuoteIndex([e for e in ev if e[2] == "speech"]))
            else:
                talks[src] = None
        return talks[src]

    abstract_norm = norm(abstract_of(key))
    ids = set()
    for n, it in enumerate(items):
        where = f"item[{n}] {it.get('id', '?')}"
        iid = it.get("id", "")
        if not iid.startswith(key + "#") or not KEBAB.match(iid.split("#", 1)[-1]):
            errors.append(f"{where}: id must be '<session key>#<kebab-slug>'")
        if iid in ids:
            errors.append(f"{where}: duplicate id")
        ids.add(iid)
        if it.get("type") not in ITEM_TYPES:
            errors.append(f"{where}: type must be one of {sorted(ITEM_TYPES)}")
        sec_types = it.get("secondary_types") or []
        if not isinstance(sec_types, list) or any(x not in ITEM_TYPES for x in sec_types):
            errors.append(f"{where}: secondary_types must be a list of types from {sorted(ITEM_TYPES)}")
        elif it.get("type") in sec_types:
            warnings.append(f"{where}: secondary_types repeats the primary type")
        for f in ("title", "statement"):
            if not (it.get(f) or "").strip():
                errors.append(f"{where}: missing {f}")
        if len(it.get("title", "")) > 140:
            warnings.append(f"{where}: title longer than 140 chars")
        for f, allowed in (("provenance", PROVENANCE), ("attribution", ATTRIBUTION), ("confidence", CONFIDENCE)):
            if it.get(f) not in allowed:
                errors.append(f"{where}: {f} must be one of {sorted(allowed)}")
        for f, allowed in (("maturity", MATURITY), ("evidence_type", EVIDENCE_TYPE),
                           ("model_specificity", MODEL_SPECIFICITY)):
            if it.get(f) not in allowed:
                errors.append(f"{where}: {f} must be one of {sorted(allowed)} (use not_stated if the talk doesn't say)")
        if it.get("framing") not in FRAMING:
            errors.append(f"{where}: framing must be 'speaker' (as the speaker put it) or 'generalised' (extractor's broader framing)")
        if it.get("model_specificity") in ("model_family_specific", "version_specific") and not it.get("models"):
            errors.append(f"{where}: model_specificity {it.get('model_specificity')} needs a 'models' list")
        for f in ("models", "prerequisites", "caveats"):
            v = it.get(f)
            if v is not None and (not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v)):
                errors.append(f"{where}: {f} must be a list of non-empty strings")
        if len(s["speaker_ids"]) > 1 and it.get("attribution") in ("speaker", "inferred") and not it.get("speaker"):
            warnings.append(f"{where}: session has {len(s['speaker_ids'])} speakers; add 'speaker' (who said it)")
        for f in ("benefit", "context", "speaker"):
            if it.get(f) is not None and not isinstance(it.get(f), str):
                errors.append(f"{where}: {f} must be a string")
        if it.get("url") is not None or it.get("url_source") is not None:
            if it.get("url_source") not in URL_SOURCE:
                errors.append(f"{where}: url_source must be one of {sorted(URL_SOURCE)}")
            elif it.get("url_source") != "not_captured" and not it.get("url"):
                errors.append(f"{where}: url missing")
            elif it.get("url_source") == "not_captured" and it.get("url"):
                errors.append(f"{where}: omit url when url_source is not_captured")
        elif it.get("type") == "resource":
            warnings.append(f"{where}: resource without url/url_source (use url_source 'not_captured' if none)")
        asm = it.get("assessment")
        if asm is not None:
            if not isinstance(asm, dict) or not asm.get("assessed_by") or not asm.get("assessed_at"):
                errors.append(f"{where}: assessment (inferred fields) needs assessed_by and assessed_at")
            elif "applicability" in asm:
                known = set(area_ids())
                unknown = [a for a in asm["applicability"] or [] if a not in known]
                if unknown:
                    errors.append(f"{where}: unknown application area(s) {unknown} (see kb/vocab/application_areas.json)")
        if it.get("stance") is not None and it.get("stance") not in STANCE:
            errors.append(f"{where}: stance must be one of {sorted(STANCE)} or omitted")
        for f in ("concepts", "tags"):
            for c in it.get(f, []) or []:
                if not KEBAB.match(c):
                    errors.append(f"{where}: {f} entry {c!r} must be kebab-case")
        if streamed and it.get("provenance") == "abstract":
            errors.append(f"{where}: provenance 'abstract' not allowed for a session with material (abstract is not talk content)")
        ev = it.get("evidence") or []
        if not ev:
            errors.append(f"{where}: at least one evidence entry required")
        for e in ev:
            kind, quote, src = e.get("kind"), (e.get("quote") or "").strip(), e.get("source") or ""
            if kind not in EVIDENCE_KINDS:
                errors.append(f"{where}: evidence kind must be one of {sorted(EVIDENCE_KINDS)}")
                continue
            if len(norm(quote).split()) < 3:
                errors.append(f"{where}: evidence quote too short (min 3 words): {quote!r}")
                continue
            if len(quote) > 320:
                warnings.append(f"{where}: evidence quote longer than 320 chars")
            if kind == "abstract":
                if streamed:
                    errors.append(f"{where}: abstract evidence not allowed for a session with material")
                elif norm(quote) not in abstract_norm:
                    errors.append(f"{where}: quote not found in the session abstract (corpus.json): {quote[:80]!r}")
                continue
            if not src.startswith("sources/talks/"):
                errors.append(f"{where}: speech/slide evidence source must be a sources/talks/ file")
                continue
            qi = qindex(src)
            if qi is None:
                errors.append(f"{where}: source file not found: {src}")
                continue
            ts = e.get("ts") or ""
            if not TS_RE.match(ts):
                errors.append(f"{where}: ts must be HH:MM:SS for speech/slide evidence")
                continue
            hits = qi[0].find(quote) or qi[1].find(quote)
            if not hits:
                errors.append(f"{where}: quote not found verbatim in {Path(src).name}: {quote[:80]!r}")
                continue
            near = [h for h in hits if abs(h[0] - to_sec(ts)) <= TS_TOLERANCE]
            if not near:
                errors.append(f"{where}: quote found but not within {TS_TOLERANCE}s of ts {ts} "
                              f"(found at {', '.join(sorted({str(dt.timedelta(seconds=h[0])) for h in hits}))})")
                continue
            if not any(h[1] == kind for h in near):
                warnings.append(f"{where}: evidence kind {kind!r} but quote found in {near[0][1]!r}")
        # numbers: digits should appear in some evidence quote or in the material
        for num in it.get("numbers", []) or []:
            if not num.get("value") or not num.get("measures"):
                errors.append(f"{where}: numbers entries need 'value' and 'measures'")
                continue
            if num.get("metric_type") not in METRIC_TYPE:
                errors.append(f"{where}: numbers metric_type must be one of {sorted(METRIC_TYPE)}")
            digits = re.findall(r"\d+(?:\.\d+)?", num["value"].replace(",", ""))
            hay = " ".join((x.get("quote") or "") for x in ev).replace(",", "")
            if streamed and s["material_file"]:
                hay += (ROOT / s["material_file"]).read_text(encoding="utf-8").replace(",", "")
            for extra in {x.get("source") for x in ev if x.get("source")}:
                ep = ROOT / extra
                if ep.is_file() and extra != s.get("material_file"):
                    hay += " " + ep.read_text(encoding="utf-8").replace(",", "")
            for dgt in digits:
                if dgt not in hay:
                    warnings.append(f"{where}: number {num['value']!r} digits {dgt} not found in material (spoken form? check)")
        for ln in it.get("links", []) or []:
            if ln.get("rel") not in LINK_RELS:
                errors.append(f"{where}: link rel must be one of {sorted(LINK_RELS)}")
            if not ln.get("to"):
                errors.append(f"{where}: link without 'to'")
    for n, it in enumerate(items):
        for ln in it.get("links", []) or []:
            to = ln.get("to", "")
            if to.startswith(key + "#") and to not in ids:
                errors.append(f"item[{n}] {it.get('id')}: link target {to} does not exist in this file")

    # coverage vs summary: tools table names should appear somewhere in the items
    if s["summary_file"] and (ROOT / s["summary_file"]).exists():
        stext = (ROOT / s["summary_file"]).read_text(encoding="utf-8")
        m = re.search(r"## Tools[^\n]*\n(.*?)(\n## |\Z)", stext, re.S)
        names = []
        if m:
            for row in m.group(1).splitlines():
                if row.startswith("|") and not re.match(r"^\|\s*(Name|-+)", row):
                    cell = row.split("|")[1].strip()
                    if cell:
                        names.append(cell)
        blob = norm(json.dumps(items, ensure_ascii=False))
        words = set(blob.split())

        def covered(nm):
            for part in re.split(r"[/,()]| or ", nm):
                ws = [w for w in norm(part).split() if len(w) > 2] or norm(part).split()
                if ws and all(w in words for w in ws):
                    return True
            return False
        hit = [nm for nm in names if covered(nm)]
        info["tool_recall"] = f"{len(hit)}/{len(names)}"
        info["tools_missing"] = [nm for nm in names if nm not in hit]
        # numbers in the summary's results section should appear in items
        m = re.search(r"## Evaluation[^\n]*\n(.*?)(\n## |\Z)", stext, re.S)
        if m:
            def nums(txt):
                return {x for x in re.findall(r"\d+(?:\.\d+)?", txt.replace(",", "")) if x not in {"1", "2", "0"}}
            want = nums(m.group(1))
            have = nums(" ".join(" ".join([x.get("title", ""), x.get("statement", ""), x.get("details", "") or "",
                                           " ".join(f"{n.get('value', '')} {n.get('conflict') or ''}" for n in x.get("numbers", []) or [])])
                                 for x in items))
            for x in list(have):  # 250000000 also counts as 250M / 250000 (K) in the summary
                while x.isdigit() and len(x) > 3 and x.endswith("000"):
                    x = x[:-3]
                    have.add(x)
            info["number_recall"] = f"{len(want & have)}/{len(want)}"
            info["numbers_missing"] = sorted(want - have, key=lambda x: float(x))
    info["items"] = len(items)
    types = {}
    for it in items:
        types[it.get("type")] = types.get(it.get("type"), 0) + 1
    info["types"] = types
    return errors, warnings, info


def cmd_validate(args):
    regs = registry_sessions()
    if args.all or not args.keys:
        files = sorted(EXT.glob("*.json"))
    else:
        files = [Path(k) if Path(k).suffix == ".json" and Path(k).exists() else EXT / f"{Path(k).stem}.json"
                 for k in args.keys]
    state = load_json(STATE, {"schema_version": SCHEMA_VERSION, "sessions": {}})
    bad = 0
    for f in files:
        if not f.exists():
            print(f"MISSING {f.name}")
            bad += 1
            continue
        errors, warnings, info = validate_extract(f, regs)
        status = "validated" if not errors else "failed"
        bad += bool(errors)
        e = state["sessions"].setdefault(f.stem, {}) if (not args.no_state and f.parent.resolve() == EXT.resolve()) else {}
        e.update(status=status, validated_at=now_iso(), errors=len(errors), warnings=len(warnings),
                 items=info.get("items"), tool_recall=info.get("tool_recall"), number_recall=info.get("number_recall"))
        print(f"{'OK  ' if not errors else 'FAIL'} {f.stem}  items={info.get('items')} "
              f"tool_recall={info.get('tool_recall')} number_recall={info.get('number_recall')} "
              f"errors={len(errors)} warnings={len(warnings)}")
        for x in errors:
            print("   ERROR", x)
        if args.verbose or errors:
            for x in warnings:
                print("   warn ", x)
            if info.get("tools_missing"):
                print("   tools in summary but not in items:", "; ".join(info["tools_missing"]))
            if info.get("numbers_missing"):
                print("   numbers in summary results but not in items:", ", ".join(info["numbers_missing"]))
    if not args.no_state:
        save_json(STATE, state)
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- vocabulary (Pass 2)

def alias_map():
    """raw concept tag -> canonical concept id, from kb/vocab/concepts.json (ids map to themselves)."""
    voc = load_json(VOCAB / "concepts.json", {"concepts": []})
    m = {}
    for c in voc.get("concepts", []):
        m[c["id"]] = c["id"]
        for a in c.get("aliases", []):
            m.setdefault(a.lower().replace(" ", "-"), c["id"])
    return m


def cmd_concepts(args):
    """List concept tags with item/session counts (after alias mapping when --canonical)."""
    amap = alias_map() if args.canonical else {}
    items, sess, example = {}, {}, {}
    for f in sorted(EXT.glob("*.json")):
        d = load_json(f)
        for it in d.get("items", []):
            for c in it.get("concepts", []) or []:
                c = amap.get(c, c)
                items[c] = items.get(c, 0) + 1
                sess.setdefault(c, set()).add(d["session"])
                example.setdefault(c, it.get("title", ""))
    rows = sorted(items, key=lambda c: (-len(sess[c]), -items[c], c))
    rows = [c for c in rows if len(sess[c]) >= args.min_sessions]
    if args.json:
        print(json.dumps([{"concept": c, "items": items[c], "sessions": len(sess[c]), "example": example[c]} for c in rows],
                         ensure_ascii=False, indent=0))
        return
    for c in rows:
        print(f"{c}\t{items[c]}\t{len(sess[c])}\t{example[c][:90]}")
    print(f"# {len(rows)} concepts (min sessions {args.min_sessions}); {len(items)} distinct in total", file=sys.stderr)


# ---------------------------------------------------------------- application areas (Pass 2 assessment)

AREAS_FILE = VOCAB / "application_areas.json"
AREA_OVERRIDES = VOCAB / "application_overrides.json"
AREAS_BY = os.environ.get("KB_MODEL", "not-recorded")  # set KB_MODEL to the model id that wrote the rules/overrides
AREAS_METHOD = "rules (kb/vocab/application_areas.json) + hand overrides (kb/vocab/application_overrides.json)"


_AREA_IDS = None


def area_ids():
    global _AREA_IDS
    if _AREA_IDS is None:
        _AREA_IDS = [a["id"] for a in load_json(AREAS_FILE, {"areas": []})["areas"]]
    return _AREA_IDS


def area_scores(it, areas, amap):
    """Signal strength per area: canonical concept 3, tag 2, keyword in title/statement 1."""
    cs = {amap.get(c, c) for c in it.get("concepts", []) or []}
    ts = set(it.get("tags", []) or [])
    text = (it.get("title", "") + " " + it.get("statement", "")).lower()
    out = {}
    for a in areas:
        s = 3 * len(cs & set(a["concepts"])) + 2 * len(ts & set(a["tags"]))
        s += sum(1 for k in a["keywords"] if k in text)
        if s:
            out[a["id"]] = s
    return out


def pick_areas(scores):
    """Up to 4 areas with score >= 3 and >= a third of the best; else the single best if it scores 2."""
    ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))
    if not ranked:
        return []
    top = ranked[0][1]
    picked = [a for a, s in ranked[:4] if s >= 3 and s >= 0.34 * top]
    if not picked and top >= 2:
        picked = [ranked[0][0]]
    return picked


def cmd_areas(args):
    """Tag every item with application areas in assessment.applicability (inferred, labelled)."""
    areas = load_json(AREAS_FILE)["areas"]
    ids = {a["id"] for a in areas}
    overrides = load_json(AREA_OVERRIDES, {}).get("items", {})
    bad = {k: v for k, v in overrides.items() if any(x not in ids for x in v)}
    if bad:
        sys.exit(f"unknown area ids in overrides: {bad}")
    amap = alias_map()
    today = dt.date.today().isoformat()
    counts, sizes, unplaced, changed_files = {}, {}, [], 0
    seen = set()
    for f in sorted(EXT.glob("*.json")):
        rawb = f.read_bytes()
        eol = "\r\n" if b"\r\n" in rawb[:200] else "\n"
        raw = rawb.decode("utf-8").replace("\r\n", "\n")
        d = json.loads(raw)
        m = re.search(r'\n( +)"', raw)
        indent = len(m.group(1)) if m else 2
        dirty = False
        for it in d.get("items", []):
            seen.add(it["id"])
            if it["id"] in overrides:
                picked, how = overrides[it["id"]], "override"
            else:
                picked, how = pick_areas(area_scores(it, areas, amap)), "rules"
            if not picked and it["id"] not in overrides:
                unplaced.append(it["id"])
            for a in picked:
                counts[a] = counts.get(a, 0) + 1
            sizes[len(picked)] = sizes.get(len(picked), 0) + 1
            asm = dict(it.get("assessment") or {})
            old = (asm.get("applicability"), asm.get("applicability_method"))
            asm.update({"applicability": picked, "applicability_method": how})
            if old != (picked, how) or "assessed_by" not in asm:
                asm.setdefault("assessed_by", AREAS_BY)
                asm["assessed_at"] = today
                it["assessment"] = asm
                dirty = True
        if dirty:
            changed_files += 1
            if not args.dry_run:
                with open(f, "w", encoding="utf-8", newline=eol) as fh:
                    fh.write(json.dumps(d, ensure_ascii=False, indent=indent) + "\n")
    stale = sorted(set(overrides) - seen)
    for a in sorted(counts, key=lambda a: -counts[a]):
        print(f"{a}\t{counts[a]}")
    print(f"# items by number of areas: {dict(sorted(sizes.items()))}; unplaced by rules and not overridden: {len(unplaced)}; "
          f"overrides: {len(overrides)} ({len(stale)} stale); files {'to change' if args.dry_run else 'changed'}: {changed_files}",
          file=sys.stderr)
    if args.unplaced:
        for i in unplaced:
            print(i)


# ---------------------------------------------------------------- build

SCHEMA_SQL = """
CREATE TABLE sessions(key TEXT PRIMARY KEY, conference TEXT, title TEXT, type TEXT, track TEXT,
  date TEXT, start TEXT, "end" TEXT, speakers TEXT, material_source TEXT,
  summary_file TEXT, material_file TEXT, related_keys TEXT, extraction_status TEXT,
  source_url TEXT, licence TEXT, attribution TEXT);
CREATE TABLE speakers(id TEXT PRIMARY KEY, name TEXT, role TEXT, organisation TEXT, bio TEXT, links TEXT);
CREATE TABLE session_speakers(session TEXT, speaker_id TEXT);
CREATE TABLE resources(url TEXT, kind TEXT, session TEXT, origin TEXT, first_ts TEXT, occurrences INT,
  speaker_id TEXT, context TEXT, in_summary INT);
CREATE TABLE items(id TEXT PRIMARY KEY, conference TEXT, session TEXT, type TEXT, secondary_types TEXT, title TEXT, statement TEXT,
  details TEXT, stance TEXT, provenance TEXT, attribution TEXT, confidence TEXT, concepts TEXT, tags TEXT,
  numbers TEXT, evidence TEXT, valid INT, maturity TEXT, evidence_type TEXT, model_specificity TEXT, models TEXT,
  prerequisites TEXT, caveats TEXT, benefit TEXT, context TEXT, assessment TEXT, speaker TEXT, framing TEXT);
CREATE TABLE links(src TEXT, rel TEXT, dst TEXT, note TEXT, origin TEXT);
CREATE TABLE item_concepts(item TEXT, concept TEXT);
CREATE TABLE concepts(id TEXT PRIMARY KEY, name TEXT, definition TEXT);
CREATE TABLE aliases(alias TEXT, concept TEXT);
CREATE VIRTUAL TABLE items_fts USING fts5(id UNINDEXED, title, statement, details, concepts, tags, speakers, extra,
  tokenize='porter unicode61');
CREATE VIRTUAL TABLE chunks_fts USING fts5(session UNINDEXED, kind UNINDEXED, ts UNINDEXED, section UNINDEXED,
  text, tokenize='porter unicode61');
CREATE VIRTUAL TABLE resources_fts USING fts5(url, kind UNINDEXED, session UNINDEXED, context, tokenize='porter unicode61');
"""


def summary_sections(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    out, title, buf = [], "Header", []
    for line in text.splitlines():
        if line.startswith("## "):
            if "".join(buf).strip():
                out.append((title, "\n".join(buf).strip()))
            title, buf = line[3:].strip(), []
        else:
            buf.append(line)
    if "".join(buf).strip():
        out.append((title, "\n".join(buf).strip()))
    return out


def cmd_build(args):
    regs = registry_sessions()
    tmp = DB.with_suffix(".tmp")
    if tmp.exists():
        tmp.unlink()
    con = sqlite3.connect(tmp)
    con.executescript(SCHEMA_SQL)
    state = load_json(STATE, {"sessions": {}})["sessions"]
    sp_names = {}
    for sp in load_json(REG / "speakers.json")["speakers"]:
        con.execute("INSERT INTO speakers VALUES(?,?,?,?,?,?)", (sp["id"], sp["name"], sp.get("role"),
                    sp.get("organisation"), sp.get("bio"), json.dumps(sp.get("links") or {})))
    for s in regs.values():
        con.execute("INSERT INTO sessions VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            s["key"], s["conference"], s["title"], s.get("type"), s.get("track"), s.get("date"), s.get("start"),
            s.get("end"), "; ".join(s["speakers"]), s.get("material_source"), s["summary_file"],
            s["material_file"], json.dumps(s.get("related_keys", [])), state.get(s["key"], {}).get("status"),
            s.get("source_url"), s.get("licence"), s.get("attribution")))
        sp_names[s["key"]] = "; ".join(s["speakers"])
        for sid in s["speaker_ids"]:
            con.execute("INSERT INTO session_speakers VALUES(?,?)", (s["key"], sid))
    for r in load_json(REG / "resources.json")["resources"]:
        con.execute("INSERT INTO resources VALUES(?,?,?,?,?,?,?,?,?)", (r["url"], r["kind"], r["session"], r["origin"],
                    r["first_ts"], r["occurrences"], r["speaker_id"], r["context"], r["in_summary"]))
        if r["kind"] not in ("placeholder", "noise", "joke", "conference"):
            con.execute("INSERT INTO resources_fts VALUES(?,?,?,?)", (r["url"], r["kind"], r["session"], r["context"]))

    # vocab
    voc = load_json(VOCAB / "concepts.json", {"concepts": []})
    for c in voc.get("concepts", []):
        con.execute("INSERT OR REPLACE INTO concepts VALUES(?,?,?)", (c["id"], c.get("name"), c.get("definition")))
        for a in c.get("aliases", []):
            con.execute("INSERT INTO aliases VALUES(?,?)", (a.lower(), c["id"]))

    amap = alias_map()
    cname = {c["id"]: (c.get("name") or "") for c in voc.get("concepts", [])}

    # items
    n_items = n_files = 0
    for f in sorted(EXT.glob("*.json")):
        d = load_json(f)
        valid = 1 if state.get(f.stem, {}).get("status") == "validated" else 0
        n_files += 1
        for it in d.get("items", []):
            n_items += 1
            con.execute("INSERT OR REPLACE INTO items VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                it["id"], d.get("conference"), d.get("session"), it.get("type"),
                json.dumps(it.get("secondary_types", [])), it.get("title"), it.get("statement"),
                it.get("details"), it.get("stance"), it.get("provenance"), it.get("attribution"), it.get("confidence"),
                json.dumps(it.get("concepts", [])), json.dumps(it.get("tags", [])),
                json.dumps(it.get("numbers", []), ensure_ascii=False), json.dumps(it.get("evidence", []), ensure_ascii=False),
                valid, it.get("maturity"), it.get("evidence_type"), it.get("model_specificity"),
                json.dumps(it.get("models", []), ensure_ascii=False), json.dumps(it.get("prerequisites", []), ensure_ascii=False),
                json.dumps(it.get("caveats", []), ensure_ascii=False), it.get("benefit"), it.get("context"),
                json.dumps(it.get("assessment"), ensure_ascii=False) if it.get("assessment") else None, it.get("speaker"), it.get("framing")))
            extra = " ".join([it.get("benefit") or "", it.get("context") or "", it.get("speaker") or "", " ".join(it.get("prerequisites", [])),
                              " ".join(it.get("caveats", [])), " ".join(it.get("models", [])),
                              " ".join(x.get("measures", "") for x in it.get("numbers", []) or [])])
            raw_c = it.get("concepts", []) or []
            can_c = sorted({amap.get(c, c) for c in raw_c})
            con.execute("INSERT INTO items_fts VALUES(?,?,?,?,?,?,?,?)", (
                it["id"], it.get("title"), it.get("statement"), it.get("details") or "",
                " ".join(sorted({c.replace("-", " ") for c in raw_c + can_c} | {cname.get(c, "") for c in can_c} - {""})),
                " ".join(t.replace("-", " ") for t in it.get("tags", [])), sp_names.get(d.get("session"), ""), extra))
            for c in can_c:
                con.execute("INSERT INTO item_concepts VALUES(?,?)", (it["id"], c))
            for ln in it.get("links", []) or []:
                con.execute("INSERT INTO links VALUES(?,?,?,?,?)", (it["id"], ln.get("rel"), ln.get("to"), ln.get("note"), "extract"))

    # cross-session links (Pass 2): kb/links/*.json, {"links": [{"src","rel","dst","note"}]}
    n_links = 0
    for f in sorted((KB / "links").glob("*.json")) if (KB / "links").exists() else []:
        if f.name.startswith("candidates"):
            continue
        for ln in load_json(f).get("links", []):
            con.execute("INSERT INTO links VALUES(?,?,?,?,?)", (ln["src"], ln["rel"], ln["dst"], ln.get("note"), f.stem))
            n_links += 1

    # raw source chunks: summaries by section, transcripts in ~60 s windows, slides individually
    n_chunks = 0
    for s in regs.values():
        if s["summary_file"] and (ROOT / s["summary_file"]).exists():
            for title, body in summary_sections(s["summary_file"]):
                con.execute("INSERT INTO chunks_fts VALUES(?,?,?,?,?)", (s["key"], "summary", None, title, body))
                n_chunks += 1
        if s["material_file"] and (ROOT / s["material_file"]).exists():
            t = parse_talk(ROOT / s["material_file"])
            buf, buf_ts, buf_sec = [], None, None
            prev_slides = []
            for sec, ts, kind, txt in t["events"]:
                if kind == "slide":
                    ns = norm(txt)
                    dup = any(difflib.SequenceMatcher(None, ns, p).quick_ratio() > 0.9 and
                              difflib.SequenceMatcher(None, ns, p).ratio() > 0.85 for p in prev_slides[-6:])
                    if not dup:
                        prev_slides.append(ns)
                    if not dup and not BOILERPLATE.search(txt):
                        con.execute("INSERT INTO chunks_fts VALUES(?,?,?,?,?)", (s["key"], "slide", ts, None, txt))
                        n_chunks += 1
                    continue
                if buf and sec - buf_sec >= 60:
                    con.execute("INSERT INTO chunks_fts VALUES(?,?,?,?,?)", (s["key"], "speech", buf_ts, None, " ".join(buf)))
                    n_chunks += 1
                    buf = []
                if not buf:
                    buf_ts, buf_sec = ts, sec
                buf.append(txt)
            if buf:
                con.execute("INSERT INTO chunks_fts VALUES(?,?,?,?,?)", (s["key"], "speech", buf_ts, None, " ".join(buf)))
                n_chunks += 1
        elif not s["material_file"]:
            desc = abstract_of(s["key"])
            if desc:
                con.execute("INSERT INTO chunks_fts VALUES(?,?,?,?,?)", (s["key"], "abstract", None, "Abstract", desc))
                n_chunks += 1
    con.commit()
    con.close()
    if DB.exists():
        DB.unlink()
    tmp.rename(DB)
    print(f"built {rel(DB)}: sessions={len(regs)} extracts={n_files} items={n_items} source_chunks={n_chunks} pass2_links={n_links}")


# ---------------------------------------------------------------- query commands

def connect():
    if not DB.exists():
        sys.exit("kb/kb.sqlite missing: run `python scripts/kb.py build`")
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def fts_query(con, q):
    """Plain words -> OR of quoted terms plus concept aliases. FTS syntax (quotes, AND/OR/NEAR, *) passes through."""
    if re.search(r'"|\bAND\b|\bOR\b|\bNOT\b|\bNEAR\b|\*', q):
        return q
    words = [w for w in re.findall(r"[\w\-]+", q.lower()) if len(w) > 1]
    terms = set(words)
    phrase = " ".join(words)
    for row in con.execute("SELECT alias, concept FROM aliases"):
        if row["alias"] in phrase or row["concept"].replace("-", " ") in phrase:
            terms.add(row["concept"].replace("-", " "))
            terms.add(row["alias"])
    return " OR ".join(f'"{t.replace("-", " ")}"' for t in sorted(terms)) or '""'


def cmd_search(args):
    con = connect()
    q = fts_query(con, args.query)
    out = {"query": args.query, "fts": q, "items": [], "sources": [], "resources": []}
    if args.scope in ("items", "auto", "all"):
        sql = ("SELECT i.id, i.type, i.secondary_types, i.title, i.statement, i.session, i.provenance, i.attribution, i.confidence, "
               "i.maturity, i.evidence_type, i.speaker, i.framing, s.speakers, s.title AS stitle, bm25(items_fts, 0, 4, 2, 1, 3, 2, 1, 1) AS score "
               "FROM items_fts JOIN items i ON i.id = items_fts.id JOIN sessions s ON s.key = i.session "
               "WHERE items_fts MATCH ?")
        params = [q]
        if args.type:
            sql += " AND (i.type = ? OR i.secondary_types LIKE ?)"
            params += [args.type, f'%"{args.type}"%']
        if args.session:
            sql += " AND i.session LIKE ?"
            params.append(args.session + "%")
        if args.maturity:
            sql += " AND i.maturity = ?"
            params.append(args.maturity)
        if args.evidence:
            sql += " AND i.evidence_type = ?"
            params.append(args.evidence)
        if args.area:
            sql += " AND i.assessment LIKE ?"
            params.append(f'%"{args.area}"%')
        sql += " ORDER BY score LIMIT ?"
        params.append(args.n)
        out["items"] = []
        for r in con.execute(sql, params):
            r = dict(r)
            _info, r["cite_as"] = source_info(con, r["session"], r.get("speaker"))
            out["items"].append(r)
    if args.scope in ("sources", "auto", "all") or (args.scope == "items" and not out["items"]):
        sql = ("SELECT c.session, c.kind, c.ts, c.section, snippet(chunks_fts, 4, '[', ']', ' ... ', 24) AS snip, "
               "s.title AS stitle, s.speakers, bm25(chunks_fts) AS score FROM chunks_fts c "
               "JOIN sessions s ON s.key = c.session WHERE chunks_fts MATCH ?")
        params = [q]
        if args.session:
            sql += " AND c.session LIKE ?"
            params.append(args.session + "%")
        limit = args.n if args.scope != "auto" else max(5, args.n // 2)
        sql += " ORDER BY score LIMIT ?"
        params.append(limit * 4)
        kept = []
        for r in con.execute(sql, params):
            r = dict(r)
            sec = to_sec(r["ts"]) if r["ts"] else None
            if any(k["session"] == r["session"] and (
                    (sec is not None and k["ts"] and abs(to_sec(k["ts"]) - sec) <= 180) or
                    (sec is None and k["section"] == r["section"])) for k in kept):
                continue
            kept.append(r)
            if len(kept) >= limit:
                break
        out["sources"] = kept
    if args.scope in ("resources", "all"):
        out["resources"] = [dict(r) for r in con.execute(
            "SELECT url, kind, session, snippet(resources_fts, 3, '[', ']', ' ... ', 12) AS snip "
            "FROM resources_fts WHERE resources_fts MATCH ? ORDER BY bm25(resources_fts) LIMIT ?", (q, args.n))]
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    if out["items"]:
        print(f"## Knowledge items for: {args.query}")
        for r in out["items"]:
            types = "+".join([r["type"]] + json.loads(r["secondary_types"] or "[]"))
            print(f"- [{types}] **{r['title']}**  `{r['id']}`")
            print(f"  {r['statement'][:260]}")
            print(f"  {r['cite_as']}")
            print(f"  ({r['provenance']}/{r['attribution']}/{r['confidence']}; framing {r['framing']}; "
                  f"maturity {r['maturity']}, evidence {r['evidence_type']})")
    if out["sources"]:
        if args.scope == "items":
            print("(no extracted items matched; showing raw source matches)")
        print(f"## Source matches for: {args.query}")
        for r in out["sources"]:
            where = r["ts"] or r["section"] or ""
            snip = re.sub(r"\s+", " ", r["snip"])
            print(f"- {r['session']} [{r['kind']} {where}] {snip}")
    if out["resources"]:
        print(f"## Links for: {args.query}")
        for r in out["resources"]:
            print(f"- {r['url']} ({r['kind']}) {r['session']}: {r['snip']}")
    if not (out["items"] or out["sources"] or out["resources"]):
        print("no matches")


def source_info(con, session, item_speaker=None, ts=None):
    """Attribution attached to every retrieved item (items don't duplicate it)."""
    s = con.execute("SELECT * FROM sessions WHERE key = ?", (session,)).fetchone()
    if not s:
        return {}, session
    sp = [dict(r) for r in con.execute(
        "SELECT p.name, p.role, p.organisation FROM session_speakers ss JOIN speakers p ON p.id = ss.speaker_id "
        "WHERE ss.session = ?", (session,))]
    conf = corpus_meta().get("name") or s["conference"]
    info = {"conference": conf, "session_title": s["title"], "session_key": session, "date": s["date"],
            "time": f"{s['start']}-{s['end']} {TIME_LABEL}".strip(), "track": s["track"], "speakers": sp,
            "item_speaker": item_speaker, "material_source": s["material_source"],
            "summary_file": s["summary_file"], "material_file": s["material_file"],
            "source_url": s["source_url"], "licence": s["licence"], "attribution": s["attribution"]}
    who = item_speaker or "; ".join(f"{x['name']} ({', '.join(v for v in (x['role'], x['organisation']) if v)})" for x in sp) \
        or "unknown speaker"
    cite = f"{who}, \"{s['title']}\", {conf}, {s['date']}" + (f" at {ts}" if ts else "") + f" [{session}]"
    if s["licence"]:
        cite += f" (source: {s['licence']})"
    return info, cite


def session_card(con, key):
    s = con.execute("SELECT * FROM sessions WHERE key = ? OR key LIKE ?", (key, key + "%")).fetchone()
    if not s:
        return None
    lines = [f"# {s['title']}", f"key: {s['key']}", f"speakers: {s['speakers']}",
             f"when: {s['date']} {s['start']}-{s['end']} {TIME_LABEL}".rstrip() + (f", track {s['track']}" if s['track'] else ""),
             f"material: {s['material_file']} ({s['material_source']}); extraction: {s['extraction_status']}",
             f"summary: {s['summary_file']}",
             f"source: {s['source_url']} ({s['licence']})", f"attribution: {s['attribution']}"]
    items = con.execute("SELECT id, type, title FROM items WHERE session = ? ORDER BY type, id", (s["key"],)).fetchall()
    if items:
        lines.append(f"## Items ({len(items)})")
        lines += [f"- [{i['type']}] {i['title']}  `{i['id']}`" for i in items]
    res = con.execute("SELECT url, kind, origin FROM resources WHERE session = ? AND kind NOT IN "
                      "('placeholder','noise','joke','conference') ORDER BY first_ts", (s["key"],)).fetchall()
    if res:
        lines.append("## Links")
        lines += [f"- {r['url']} ({r['kind']}, from {r['origin']})" for r in res]
    return "\n".join(lines)


def cmd_get(args):
    con = connect()
    if "#" not in args.id:
        card = session_card(con, args.id)
        print(card or "not found")
        return
    r = con.execute("SELECT * FROM items WHERE id = ?", (args.id,)).fetchone()
    if not r:
        sys.exit("not found")
    d = dict(r)
    for f in ("concepts", "tags", "numbers", "evidence", "secondary_types", "models", "prerequisites", "caveats"):
        d[f] = json.loads(d[f] or "[]")
    d["assessment"] = json.loads(d["assessment"]) if d["assessment"] else None
    d["links_out"] = [dict(x) for x in con.execute("SELECT rel, dst, note FROM links WHERE src = ?", (args.id,))]
    d["links_in"] = [dict(x) for x in con.execute("SELECT src, rel, note FROM links WHERE dst = ?", (args.id,))]
    first_ts = next((e.get("ts") for e in d["evidence"] if e.get("ts")), None)
    d["source_info"], d["cite_as"] = source_info(con, d["session"], d.get("speaker"), first_ts)
    print(json.dumps(d, ensure_ascii=False, indent=1))


def cmd_related(args):
    con = connect()
    r = con.execute("SELECT id, session, concepts FROM items WHERE id = ?", (args.id,)).fetchone()
    if not r:
        sys.exit("not found")
    print("## Direct links")
    for x in con.execute("SELECT l.rel, l.dst AS other, i.title FROM links l LEFT JOIN items i ON i.id = l.dst WHERE l.src = ? "
                         "UNION ALL SELECT '<-' || l.rel, l.src, i.title FROM links l LEFT JOIN items i ON i.id = l.src "
                         "WHERE l.dst = ?", (args.id, args.id)):
        print(f"- {x['rel']}: {x['title']}  `{x['other']}`")
    concepts = json.loads(r["concepts"])
    if concepts:
        print(f"## Other sessions sharing concepts {concepts}")
        concepts = [x[0] for x in con.execute("SELECT concept FROM item_concepts WHERE item = ?", (args.id,))] or concepts
        n_items = con.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        q = ("SELECT i.id, i.type, i.title, i.session, GROUP_CONCAT(ic.concept) AS shared, "
             "SUM(1.0 / (SELECT COUNT(*) FROM item_concepts x WHERE x.concept = ic.concept)) AS w "
             "FROM item_concepts ic JOIN items i ON i.id = ic.item "
             f"WHERE ic.concept IN ({','.join('?' * len(concepts))}) AND i.session != ? "
             "GROUP BY i.id ORDER BY w DESC LIMIT ?")
        for x in con.execute(q, (*concepts, r["session"], args.n)):
            print(f"- [{x['type']}] {x['title']} (shared: {x['shared']})  `{x['id']}`")


def cmd_source(args):
    regs = registry_sessions()
    matches = [k for k in regs if k == args.key or k.startswith(args.key)]
    if not matches:
        sys.exit("unknown session")
    s = regs[matches[0]]
    if not s["material_file"]:
        print(f"# {s['title']} (no material; abstract only)\n")
        print(abstract_of(s["key"]))
        return
    t = parse_talk(ROOT / s["material_file"])
    print(f"# {s['title']}\nmaterial: {s['material_file']}\nsummary: {s['summary_file']}")
    if not args.ts:
        print(f"\n{len(t['events'])} events. Pass --ts HH:MM:SS to read around a time.")
        return
    c = to_sec(args.ts)
    for sec, ts, kind, txt in t["events"]:
        if abs(sec - c) <= args.window:
            if kind == "slide":
                print(f"\n[SLIDE {ts}]\n{txt}\n")
            else:
                print(f"[{ts}] {txt}")


def cmd_probe(args):
    """Run transferability probes (kb/tests/probes.json) against extracted items only."""
    con = connect()
    probes = load_json(KB / "tests/probes.json")["probes"]
    have = {r[0] for r in con.execute("SELECT DISTINCT session FROM items")}
    run = [p for p in probes if p["expect"] in have]
    hits = 0
    for p in run:
        q = fts_query(con, p["q"])
        rows = con.execute("SELECT i.session, i.title FROM items_fts JOIN items i ON i.id = items_fts.id "
                           "WHERE items_fts MATCH ? ORDER BY bm25(items_fts, 0, 4, 2, 1, 3, 2, 1, 1) LIMIT ?",
                           (q, args.k)).fetchall()
        rank = next((n + 1 for n, r in enumerate(rows) if r[0] == p["expect"]), None)
        hits += rank is not None
        top = next((r[1] for r in rows if r[0] == p["expect"]), "-")
        print(f"{'PASS' if rank else 'MISS'} rank={rank or '-'}  {p['q']!r}  -> {top[:70]}")
    skipped = len(probes) - len(run)
    print(f"{hits}/{len(run)} probes found the expected session in the top {args.k}"
          + (f" ({skipped} skipped: session not extracted yet)" if skipped else ""))


def cmd_links(args):
    """Propose cross-session link candidates (agrees_with / contradicts / alternative_to) for a review pass."""
    con = connect()
    df = {r[0]: r[1] for r in con.execute("SELECT concept, COUNT(*) FROM item_concepts GROUP BY concept")}
    n = con.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    types = tuple(args.types.split(","))
    rows = con.execute(f"SELECT id, session, type, title, statement FROM items WHERE type IN ({','.join('?' * len(types))})",
                       types).fetchall()
    info = {r["id"]: dict(r) for r in rows}
    ic = {}
    for item, c in con.execute("SELECT item, concept FROM item_concepts"):
        if item in info and 1 < df[c] <= args.max_df:
            ic.setdefault(item, set()).add(c)
    by_c = {}
    for item, cs in ic.items():
        for c in cs:
            by_c.setdefault(c, []).append(item)
    scores = {}
    for c, its in by_c.items():
        w = math.log(n / df[c])
        for i in range(len(its)):
            for j in range(i + 1, len(its)):
                a, b = its[i], its[j]
                if info[a]["session"] == info[b]["session"]:
                    continue
                k = (a, b) if a < b else (b, a)
                s = scores.setdefault(k, [0.0, []])
                s[0] += w
                s[1].append(c)
    pairs = sorted(((v[0], k, v[1]) for k, v in scores.items() if len(v[1]) >= args.min_shared), reverse=True)
    seen_sess, out = {}, []
    for sc, (a, b), cs in pairs:
        sp = tuple(sorted((info[a]["session"], info[b]["session"])))
        if seen_sess.get(sp, 0) >= args.per_session_pair:
            continue
        seen_sess[sp] = seen_sess.get(sp, 0) + 1
        out.append({"a": a, "b": b, "score": round(sc, 2), "shared": sorted(cs),
                    "a_type": info[a]["type"], "a_title": info[a]["title"], "a_statement": info[a]["statement"],
                    "b_type": info[b]["type"], "b_title": info[b]["title"], "b_statement": info[b]["statement"]})
        if len(out) >= args.n:
            break
    (KB / "links").mkdir(exist_ok=True)
    save_json(KB / "links" / "candidates.json", {"note": "Generated by `kb.py links`: cross-session pairs ranked by IDF-weighted "
              "shared canonical concepts. Candidates only; reviewed pairs go to kb/links/cross_session.json.", "pairs": out})
    print(f"{len(out)} candidate pairs -> kb/links/candidates.json (from {len(pairs)} pairs with >= {args.min_shared} shared concepts)")


def cmd_retrieval(args):
    """Run kb/tests/retrieval.json: is the expected session among the top-k items?"""
    con = connect()
    qs = load_json(KB / "tests/retrieval.json")["questions"]
    hits = 0
    for p in qs:
        q = fts_query(con, p["q"])
        rows = con.execute("SELECT i.session FROM items_fts JOIN items i ON i.id = items_fts.id "
                           "WHERE items_fts MATCH ? ORDER BY bm25(items_fts, 0, 4, 2, 1, 3, 2, 1, 1) LIMIT ?",
                           (q, args.k)).fetchall()
        rank = next((n + 1 for n, r in enumerate(rows) if r[0] == p["expect"]), None)
        hits += rank is not None
        print(f"{'PASS' if rank else 'MISS'} rank={rank or '-'}  {p['q']!r}" + ("" if rank else f"  (expect {p['expect'][:40]})"))
    print(f"{hits}/{len(qs)} = {100 * hits / len(qs):.0f}% found the expected session in the top {args.k} items (target >= 90%)")


def collection_items(con, theme):
    """Item ids for a theme id from kb/vocab/themes.json, or 'outliers' (all canonical concepts in one session only)."""
    ic, item_cs = {}, {}
    for it, c in con.execute("SELECT item, concept FROM item_concepts"):
        ic.setdefault(c, set()).add(it)
        item_cs.setdefault(it, set()).add(c)
    sess_of = dict(con.execute("SELECT id, session FROM items"))
    if theme == "outliers":
        c_sess = {c: {sess_of[i] for i in its} for c, its in ic.items()}
        ids = {i for i, cs in item_cs.items() if all(len(c_sess[c]) == 1 for c in cs)}
        meta = {"id": "outliers-and-surprises", "name": "Outliers and surprises", "concepts": [],
                "description": "Items whose canonical concepts all occur in only one talk: unusual, niche or one-off ideas."}
    else:
        th = {x["id"]: x for x in load_json(VOCAB / "themes.json")["themes"]}
        cf = VOCAB / "collections.json"
        cols = {x["id"]: x for x in load_json(cf)["collections"]} if cf.exists() else {}
        if theme in th:
            meta = th[theme]
            ids = set().union(*(ic.get(c, set()) for c in meta["concepts"]))
        elif theme in cols:
            # custom collection: concept items in talks with >= min_items_per_session, plus all items of include_sessions
            meta = cols[theme]
            ids = set().union(*(ic.get(c, set()) for c in meta["concepts"]))
            per = {}
            for i in ids:
                per[sess_of[i]] = per.get(sess_of[i], 0) + 1
            ids = {i for i in ids if per[sess_of[i]] >= meta.get("min_items_per_session", 1)}
            inc = set(meta.get("include_sessions", []))
            ids |= {i for i, k in sess_of.items() if k in inc}
            # hand-picked items from talks that are only partly on topic
            picked = set(meta.get("include_items", []))
            missing = sorted(picked - set(sess_of))
            if missing:
                sys.exit(f"collection {theme}: unknown include_items: {', '.join(missing)}")
            ids |= picked
        else:
            sys.exit(f"unknown theme {theme}; one of: outliers, " + ", ".join(list(th) + list(cols)))
    return meta, ids, item_cs, sess_of


def md_item(r, item_cs, primary=None):
    ev = json.loads(r["evidence"] or "[]")
    nums = json.loads(r["numbers"] or "[]")
    lines = [f"#### {r['title']}", f"- **Item ID:** `{r['id']}`",
             f"- **Type:** {'+'.join([r['type']] + json.loads(r['secondary_types'] or '[]'))}"
             f" · provenance {r['provenance']} · attribution {r['attribution']} · confidence {r['confidence']}"
             f" · evidence {r['evidence_type']} · maturity {r['maturity']} · framing {r['framing']}"]
    if r["speaker"]:
        lines.append(f"- **Speaker:** {r['speaker']}")
    lines.append(f"- **Statement:** {r['statement']}")
    if r["details"]:
        lines.append(f"- **Details:** {r['details']}")
    for n in nums:
        s = f"- **Number:** {n.get('value')} = {n.get('measures')} ({n.get('metric_type')})"
        if n.get("baseline"):
            s += f"; baseline: {n['baseline']}"
        if n.get("conflict"):
            s += f"; CONFLICT: {n['conflict']}"
        lines.append(s)
    for e in ev:
        where = f"{e.get('source')} @ {e.get('ts')}" if e.get("ts") else e.get("source")
        lines.append(f"- **Evidence ({e.get('kind')}, {where}):** \"{e.get('quote')}\"")
    lines.append(f"- **Concepts:** {', '.join(sorted(item_cs.get(r['id'], [])))}")
    return "\n".join(lines) + "\n"


def cmd_export(args):
    """Export a NotebookLM collection: guide, theme brief, summaries, evidence, full transcripts (split into parts)."""
    con = connect()
    meta, ids, item_cs, sess_of = collection_items(con, args.theme)
    out = KB / "notebooklm" / meta["id"]
    out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*.md"):
        f.unlink()
    S = {r["key"]: dict(r) for r in con.execute("SELECT * FROM sessions")}
    regs = registry_sessions()
    cname = corpus_meta().get("name") or CONFERENCE
    mnote = corpus_meta().get("material_note") or ""
    count = {}
    for i in ids:
        count[sess_of[i]] = count.get(sess_of[i], 0) + 1
    order = sorted(count, key=lambda k: (-count[k], k))
    # full text (summary + transcript) for every talk, or only core talks when the collection sets full_text_min_items
    ftm = meta.get("full_text_min_items")
    core = set(meta.get("include_sessions", [])) | {k for k in count if ftm is not None and count[k] >= ftm}
    full = [k for k in order if ftm is None or k in core]
    by_time = sorted(full)
    today = dt.date.today().isoformat()
    files = []

    def write(name, text):
        (out / name).write_text(text, encoding="utf-8")
        files.append((name, len(text.split())))

    # 01 brief
    brief = KB / "synthesis" / "themes" / f"{meta['id']}.md"
    has_brief = brief.exists()
    if has_brief:
        write("01-theme-brief.md", brief.read_text(encoding="utf-8"))

    # 02 talks (summaries; abstract for not-streamed)
    sum_index, sp_no, parts = {}, 1, []
    def flush_sum():
        nonlocal sp_no, parts
        if parts:
            write(f"02-talk-summaries-part-{sp_no}.md", f"# Talk summaries, part {sp_no}: {meta['name']}\n\nOne summary per talk that "
                  "contributes items to this collection, most items first. Each summary has a 'Material gaps' section. "
                  f"Material: {mnote}\n" + "\n".join(parts))
            sp_no += 1
            parts = []
    for k in full:
        if parts and sum(len(x.split()) for x in parts) > args.max_words:
            flush_sum()
        sum_index[k] = f"02-talk-summaries-part-{sp_no}.md"
        s = S[k]
        parts.append(f"\n\n---\n\n# TALK: {s['title']}\n- session key: `{k}`\n- speakers: {s['speakers']}\n"
                     f"- when: {s['date']}\n- source: {s['source_url']} ({s['licence']})\n- attribution: {s['attribution']}\n"
                     f"- items in this collection: {count[k]}\n")
        if s["summary_file"] and (ROOT / s["summary_file"]).exists():
            body = (ROOT / s["summary_file"]).read_text(encoding="utf-8")
            body = re.sub(r"^---\n.*?\n---\n", "", body, flags=re.S)
            parts.append(re.sub(r"^(#+) ", r"#\1 ", body, flags=re.M))
        else:
            parts.append("\n(No material: no summary. Abstract, i.e. what was promised:)\n\n" + abstract_of(k))
    flush_sum()

    # 03 evidence
    rows = {r["id"]: r for r in con.execute(f"SELECT * FROM items WHERE id IN ({','.join('?' * len(ids))})", list(ids))}
    ev = [f"# Evidence: knowledge items for {meta['name']}\n\n{len(ids)} items from {len(count)} talks. Each item is one idea, "
          f"with its ID, labels, statement, numbers and verbatim evidence quotes (file and timestamp, {TIME_LABEL or 'as in the material'}). "
          "Grouped by talk, most items first.\n"]
    for k in order:
        s = S[k]
        ev.append(f"\n\n## TALK: {s['title']} ({s['speakers']}, {s['date']}) `{k}`\n")
        if s.get("attribution"):
            ev.append(f"Source: {s['attribution']} Licence: {s['licence']} ({s.get('licence_url') or ''}). "
                      "Statements paraphrase the speakers; quotes are verbatim from the source.\n")
        for r in sorted((rows[i] for i in ids if sess_of[i] == k), key=lambda r: r["id"]):
            ev.append(md_item(r, item_cs))
    write("03-evidence-items.md", "\n".join(ev))

    # 04 transcripts, split by word budget, chronological
    tr_index, part, buf, words = {}, 1, [], 0
    def flush():
        nonlocal part, buf, words
        if buf:
            write(f"04-transcripts-part-{part}.md", f"# Full transcripts, part {part}: {meta['name']}\n\n"
                  "Transcript lines `[HH:MM:SS] text`, speaker turns `> SPEAKER: Name` and slide descriptions "
                  f"`**SLIDE @ HH:MM:SS**` where the material has them, one talk after another. {mnote}\n" + "\n".join(buf))
            part += 1
            buf, words = [], 0
    for k in by_time:
        s = regs[k]
        if not s["material_file"]:
            continue
        body = (ROOT / s["material_file"]).read_text(encoding="utf-8")
        w = len(body.split())
        if buf and words + w > args.max_words:
            flush()
        buf.append(f"\n\n---\n\n# TRANSCRIPT: {s['title']}\n- session key: `{k}`\n\n" + re.sub(r"^(#+) ", r"#\1 ", body, flags=re.M))
        words += w
        tr_index[k] = f"04-transcripts-part-{part}.md"
    flush()

    # 00 guide
    g = [f"# Guide: {meta['name']} ({cname})",
         f"\nGenerated {today} by `kb.py export notebooklm {args.theme}`. **Read this first.** It tells you (the notebook's AI, or a person) "
         "what each source contains and where to look for what.\n",
         f"**Collection:** {meta['description']}  \n**Scope:** {len(ids)} knowledge items from {len(count)} talks"
         + (f"; theme concepts: {', '.join(meta['concepts'])}" if meta["concepts"] else "") + ".\n",
         "## Sources in this notebook\n", "| File | What it contains | Use it for |", "|---|---|---|",
         "| `00-guide.md` | This guide: file map, label meanings, caveats, talk index | Finding where something is |"]
    if has_brief:
        g.append("| `01-theme-brief.md` | Learning brief (Layer 3, interpretation): one-minute summary, key ideas with examples, disagreements, results worth remembering, 'try this' suggestions; speaker claims cite item IDs `[item-id]` | Start here, and for audio overviews; treat as interpretation, verify in 03/04 |")
    for name, w in files:
        if name.startswith("02-"):
            ks = [k for k, f in sum_index.items() if f == name]
            g.append(f"| `{name}` | Full summaries of {len(ks)} talks (TL;DR, sections, tools, numbers, material gaps), most items first; headed `# TALK:` | Understanding one talk end to end |")
    g += ["| `03-evidence-items.md` | Every knowledge item: ID, type, labels, statement, numbers (with conflicts), verbatim quotes with timestamps; grouped by talk | Exact claims, numbers and quotes to cite |"]
    for name, w in files:
        if name.startswith("04-"):
            ks = [k for k, f in tr_index.items() if f == name]
            g.append(f"| `{name}` | Full transcripts of {len(ks)} talks; headed `# TRANSCRIPT:` | Checking what was actually said, context around a quote |")
    g += ["\n## How to find things\n",
          "- **A talk:** search its title or session key. The key appears in every file under `# TALK:` / `# TRANSCRIPT:` headings and on every item.",
          "- **An item:** item IDs look like `<session key>#<slug>`. The brief cites them in brackets; find the full item in `03-evidence-items.md`.",
          "- **A quote in context:** evidence lines give the source file and timestamp; open the talk in the transcript part listed in the index below and look for `[HH:MM:SS]` near that time (±2 minutes).",
          "- **Numbers:** in `03` each number has a `metric_type`; `CONFLICT` marks where speech and slide disagreed; neither value is settled.",
          "\n## What the labels mean\n",
          "- **provenance:** `said` (speech), `slide` (slide only), `demonstrated` (shown working live), `abstract` (session without material: describes what was promised, not delivered).",
          "- **attribution:** `speaker`; `inferred` (several speakers, captions don't say who; treat as uncertain); `mc`; `audience`; `other`.",
          "- **evidence_type:** how the speaker knows: `measured_experiment`, `production_experience`, `demo`, `cited_research`, `anecdote`, `opinion`, `vendor_claim` (about the speaker's own product), `not_stated`.",
          "- **metric_type:** `measured`, `claimed`, `estimate`, `target`, `illustrative`.",
          "- **framing:** `speaker` = as the speaker put it; `generalised` = the extractor stated the principle more generally (the quotes show the original).",
          "\n## Caveats\n",
          f"- Material: {mnote} Machine transcripts mis-hear names and numbers.",
          "- The brief and cross-talk links are interpretation; items and transcripts are the record.",
          "\n## Sources and licences\n",
          "Summaries, items and quotes in this notebook are adaptations of the sources below (statements paraphrase, quotes are verbatim). "
          "They are not endorsed by the speakers or publishers. Keep these attributions when you share anything made from this notebook.\n",
          *[f"- `{k}`: {S[k]['attribution']} Licence: {S[k]['licence']} ({S[k].get('licence_url') or ''})" for k in sorted(count) if S[k].get("attribution")],
          "\n## For agents with file access\n",
          "The knowledge base this was exported from has a command-line tool (see AGENTS.md in its repository): `python scripts/kb.py search \"...\"`, `get <item-id>`, `related <item-id>`, `source <session-key> --ts HH:MM:SS`.",
          "\n## Talk index (most items first)\n"
          + ("" if ftm is None else f"\nCore talks (full summary and transcript included): {len(full)}. Talks marked 'evidence items only' contribute a few selected items to `03-evidence-items.md`; their full text is in the knowledge base, not in this notebook.\n"), "| Talk | Speakers | When | Items | Summary file | Transcript file |", "|---|---|---|---|---|---|"]
    for k in order:
        s = S[k]
        if k not in sum_index:
            g.append(f"| {s['title']} `{k}` | {s['speakers']} | {s['date']} | {count[k]} | (evidence items only) | (evidence items only) |")
            continue
        g.append(f"| {s['title']} `{k}` | {s['speakers']} | {s['date']} | {count[k]} | {sum_index[k]} | {tr_index.get(k, '(no material: abstract only)')} |")
    write("00-guide.md", "\n".join(g) + "\n")
    tot = sum(w for _, w in files)
    print(f"exported {rel(out)}: {len(files)} files, ~{tot:,} words" + ("" if has_brief else " (no theme brief yet)"))
    for name, w in sorted(files):
        print(f"  {name}: ~{w:,} words")


def cmd_status(args):
    st = load_json(STATE, {"sessions": {}})["sessions"]
    counts = {}
    for k, v in st.items():
        key = (v.get("mode", "?"), v.get("status", "pending"))
        counts[key] = counts.get(key, 0) + 1
    for (mode, status), n in sorted(counts.items()):
        print(f"{mode:14} {status:10} {n}")
    stale = [k for k, v in st.items() if v.get("stale")]
    if stale:
        print("stale (sources changed since extraction):", *stale, sep="\n  ")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("registry").set_defaults(fn=cmd_registry)
    p = sub.add_parser("validate")
    p.add_argument("keys", nargs="*")
    p.add_argument("--all", action="store_true")
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--no-state", action="store_true", help="don't record results in kb/state.json (parallel runs)")
    p.set_defaults(fn=cmd_validate)
    sub.add_parser("build").set_defaults(fn=cmd_build)
    p = sub.add_parser("search")
    p.add_argument("query")
    p.add_argument("--type", choices=sorted(ITEM_TYPES))
    p.add_argument("--scope", choices=["auto", "items", "sources", "resources", "all"], default="auto",
                   help="auto = items + top raw-source matches (default)")
    p.add_argument("--session")
    p.add_argument("--maturity", choices=sorted(MATURITY))
    p.add_argument("--evidence", choices=sorted(EVIDENCE_TYPE), help="filter by evidence_type")
    p.add_argument("--area", choices=area_ids() or None, help="filter by inferred application area (kb/vocab/application_areas.json)")
    p.add_argument("-n", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_search)
    p = sub.add_parser("get")
    p.add_argument("id")
    p.set_defaults(fn=cmd_get)
    p = sub.add_parser("related")
    p.add_argument("id")
    p.add_argument("-n", type=int, default=15)
    p.set_defaults(fn=cmd_related)
    p = sub.add_parser("source")
    p.add_argument("key")
    p.add_argument("--ts")
    p.add_argument("--window", type=int, default=90)
    p.set_defaults(fn=cmd_source)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    p = sub.add_parser("concepts", help="concept tags with counts (Pass 2 vocabulary work)")
    p.add_argument("--min-sessions", type=int, default=1)
    p.add_argument("--canonical", action="store_true", help="apply kb/vocab/concepts.json aliases first")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_concepts)
    p = sub.add_parser("links", help="propose cross-session link candidates for review")
    p.add_argument("-n", type=int, default=200)
    p.add_argument("--min-shared", type=int, default=2)
    p.add_argument("--max-df", type=int, default=60, help="ignore concepts on more than this many items")
    p.add_argument("--per-session-pair", type=int, default=2)
    p.add_argument("--types", default="claim,result,prediction,practice,pattern,anti_pattern,trade_off,limitation,solution")
    p.set_defaults(fn=cmd_links)
    p = sub.add_parser("retrieval", help="run kb/tests/retrieval.json")
    p.add_argument("-k", type=int, default=5)
    p.set_defaults(fn=cmd_retrieval)
    p = sub.add_parser("export", help="export a NotebookLM collection")
    p.add_argument("target", choices=["notebooklm"])
    p.add_argument("theme", help="theme id from kb/vocab/themes.json, collection id from kb/vocab/collections.json, or 'outliers'")
    p.add_argument("--max-words", type=int, default=150000, help="word budget per transcript part")
    p.set_defaults(fn=cmd_export)
    p = sub.add_parser("areas", help="tag items with application areas (assessment.applicability)")
    p.add_argument("--dry-run", action="store_true", help="report counts without writing extracts")
    p.add_argument("--unplaced", action="store_true", help="list items neither rules nor overrides place")
    p.set_defaults(fn=cmd_areas)
    p = sub.add_parser("probe")
    p.add_argument("-k", type=int, default=5)
    p.set_defaults(fn=cmd_probe)
    p = sub.add_parser("next", help="what to do next (summarise, extract, fix)")
    p.add_argument("-n", type=int, default=10)
    p.set_defaults(fn=cmd_next)
    args = ap.parse_args()
    global CONFERENCE
    if args.cmd != "next" or CORPUS_FILE.exists():
        CONFERENCE = corpus_meta().get("id") or "corpus"
    args.fn(args)


if __name__ == "__main__":
    main()
