"""Build a local HTML briefing. No network connections or model calls."""
import argparse
from datetime import datetime
from html import escape
import json
import subprocess
import webbrowser

import manage
import vault as v


def build():
    folder = manage.local()
    v.check()
    now = datetime.now().astimezone()
    today = now.date()
    pending = (folder / "pending.json").is_file()
    count = len(manage.inbox(quiet=True))
    git_info = "Local folder without Git history."
    changes = ""
    if (v.ROOT / ".git").exists():
        manage.safe_git()
        git_info = manage.git("status", "--short", "--branch")
        changes = manage.digest()
    sections = {"Review due": [], "Waiting": [], "Other active work": []}
    for area in v.AREAS:
        for page in sorted((v.ROOT / area).glob("*.md")):
            if page.name == "index.md":
                continue
            text = v.get(page)
            status = v.field(text, "status")
            due = v.date.fromisoformat(v.field(text, "review"))
            if due <= today:
                group = "Review due"
            elif area != "work" or status == "closed":
                continue
            else:
                group = "Waiting" if status == "waiting" else "Other active work"
            title = escape(v.field(text, "title").strip('"'))
            owner = escape(v.field(text, "owner").strip('"'))
            body = text.split("## Current state\n")[1].split("## History\n")[0].strip()
            body = v.re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', body)
            link = escape(page.as_uri(), quote=True)
            sections[group].append((due, f'<article><a href="{link}">{title}</a>'
                 f'<div>{owner} · {escape(status)} · Review {due}</div>'
                 f'<p>{escape(body)}</p></article>'))
    parts = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Vault briefing</title><style>
body{font:17px/1.5 system-ui;color:#14353d;background:#f5f9fa;max-width:760px;margin:4% auto;padding:0 5%}
article,pre{background:white;padding:16px;border-left:3px solid #008a90;margin:12px 0}
div,small{color:#45616a}a{color:#006373;font-weight:650}pre{white-space:pre-wrap;font-size:14px}
p{margin:6px 0}body{overflow-wrap:anywhere}h2{font-size:20px;margin-top:30px}
</style><body><h1>Vault briefing</h1>""",
        f'<div>{now:%d %B %Y · %H:%M %Z} · Local snapshot</div>',
        '<p>Includes local edits. Remote freshness has not been checked.</p>',
        f'<p>Notes awaiting review: {count} · Pending draft: {"yes" if pending else "no"}</p>']
    for title, rows in sections.items():
        parts.append(f'<h2>{title}</h2>')
        parts.extend([html for _,html in sorted(rows)] or ['<p>None recorded.</p>'])
    parts.extend(['<h2>Shared record history since last acknowledgement</h2>',
                  '<pre>'+escape(changes or 'No new commits recorded.')+'</pre>',
                  '<h2>Local Git status</h2><pre>'+escape(git_info)+'</pre></body></html>'])
    out = folder / "briefing.html"
    v.save(out, '\n'.join(parts))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="Open in the default browser")
    args = parser.parse_args()
    try:
        path = build()
        print(path)
        if args.open and not webbrowser.open(path.as_uri()):
            raise SystemExit("Briefing saved. No desktop browser responded.")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
