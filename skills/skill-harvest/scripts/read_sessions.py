"""Digest every Claude Code session on this machine into one short Markdown file each.

Per session: title, folder, dates, what the HUMAN asked (real text, system
reminders and command wrappers stripped), skills loaded, top tools.
Raw .jsonl files are never modified.

Usage:
  python read_sessions.py OUT_DIR [--days 30] [--max-chars 600] [--root PATH] [--recent-only]
--recent-only keeps just the messages and skills from the last --days days, not
the whole history of a session that is still open (use it for incremental runs).
Writes OUT_DIR/<title>__<id8>.md and OUT_DIR/_index.csv (newest first).
"""
import csv, json, os, re, sys, time, collections
from pathlib import Path

NOISE = re.compile(r"<(system-reminder|command-message|command-name|command-args|local-command-stdout|local-command-caveat)[\s\S]*?</\1>", re.I)


def arg(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def human_text(msg):
    c = msg.get("content")
    if isinstance(c, str):
        return c
    return "\n".join(b.get("text", "") for b in c or [] if isinstance(b, dict) and b.get("type") == "text")


def session_files(root, cutoff):
    # Sessions live at <root>/<project>/<id>.jsonl. Going deeper only walks
    # thousands of tool-result and subagent folders and takes minutes.
    for project in os.scandir(root):
        if project.is_dir():
            for f in os.scandir(project.path):
                if f.name.endswith(".jsonl") and os.stat(f.path).st_mtime >= cutoff:
                    yield Path(f.path)


def digest(path, max_chars, since=""):
    title, cwd, first, last = None, "", "", ""
    asks, skills, tools = [], collections.Counter(), collections.Counter()
    with open(path, "rb") as fh:
        for raw in fh:
            # Tool results are most of the bytes and hold nothing we keep.
            if b'"human"' not in raw and b'"assistant"' not in raw and b'"custom-title"' not in raw:
                continue
            try:
                d = json.loads(raw.decode("utf-8", "replace"))
            except ValueError:
                continue
            kind = d.get("type")
            if kind == "custom-title":
                title = d.get("customTitle") or title
            ts = d.get("timestamp") or ""
            if ts:
                first = first or ts
                last = ts
            cwd = d.get("cwd") or cwd
            if ts and ts < since:
                continue
            # Real human turns only: tool results also arrive as role=user.
            if kind == "user" and (d.get("origin") or {}).get("kind") == "human" and not d.get("isSidechain"):
                text = NOISE.sub("", human_text(d.get("message", {}))).strip()
                if text:
                    asks.append(ts[:16] + " " + text[:max_chars].replace("\n", " "))
            if kind == "assistant":
                for b in d.get("message", {}).get("content", []) or []:
                    if isinstance(b, dict) and b.get("type") == "tool_use":
                        tools[b.get("name", "")] += 1
                        if b.get("name") == "Skill":
                            skills[(b.get("input") or {}).get("skill", "?")] += 1
    return dict(title=title or "(untitled)", cwd=cwd, first=first, last=last, asks=asks, skills=skills, tools=tools)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    days, max_chars = arg("--days", 30), arg("--max-chars", 600)
    root = Path(arg("--root", str(Path.home() / ".claude" / "projects")))
    cutoff = time.time() - days * 86400
    since = time.strftime("%Y-%m-%dT%H:%M", time.gmtime(cutoff)) if "--recent-only" in sys.argv else ""
    rows = []
    for f in session_files(root, cutoff):
        r = digest(f, max_chars, since)
        if not r["asks"]:
            continue  # scheduled/automatic runs with no human turn
        safe = re.sub(r"[^\w\- ]", "", r["title"])[:50].strip().replace(" ", "_") or "session"
        md = out / f"{safe}__{f.stem[:8]}.md"
        with open(md, "w", encoding="utf-8") as w:
            w.write(f"# {r['title']}\n\nid: {f.stem}\nfolder: {r['cwd']}\nfrom {r['first'][:16]} to {r['last'][:16]}\n")
            w.write("skills loaded: " + (", ".join(f"{k}({v})" for k, v in r["skills"].most_common()) or "NONE") + "\n")
            w.write("top tools: " + ", ".join(f"{k}({v})" for k, v in r["tools"].most_common(12)) + "\n\n")
            w.write(f"## What the human asked ({len(r['asks'])} messages)\n\n")
            w.writelines(f"- {a}\n" for a in r["asks"])
        rows.append([r["title"], f.stem, r["cwd"], r["first"][:16], r["last"][:16], len(r["asks"]),
                     ";".join(r["skills"]), md.name, md.stat().st_size])
    rows.sort(key=lambda x: x[4], reverse=True)
    with open(out / "_index.csv", "w", newline="", encoding="utf-8") as w:
        cw = csv.writer(w)
        cw.writerow(["title", "id", "folder", "first", "last", "human_msgs", "skills", "file", "bytes"])
        cw.writerows(rows)
    print(f"{len(rows)} sessions with human messages -> {out} ({sum(r[8] for r in rows)//1024} KB of digests)")


if __name__ == "__main__":
    main()
