"""Build a local HTML briefing. No network connections or model calls."""
import argparse
from datetime import datetime
from html import escape
import json
import subprocess
import webbrowser

import manage
import vault as v


def settings():
    path=v.ROOT/'me.md'
    v.require(not path.is_symlink(),'Linked profile')
    profile=v.get(path) if path.exists() else ''
    def field(key,default):
        match=v.re.search('^'+key+r':[ \t]*(.*)$',profile,v.re.M)
        return match[1].strip() if match else default
    def values(key):
        return {s.strip().casefold() for s in field(key,'*').split(',') if s.strip()}
    return values('Owners'),values('Topics'),min(20,max(1,int(field('Limit','5'))))

def build(full=False):
    folder = manage.local()
    v.check()
    now = datetime.now().astimezone()
    today = now.date()
    owners,topics,limit=settings()
    pending=len(v.queue())
    run=folder/'run.json'
    v.require(not run.is_symlink(),'Linked report')
    result=json.loads(v.get(run)) if run.exists() else {}
    message='Last local cycle • '+result.get('status','no scan yet')+' '+result.get('started','')
    if result:
        message+=' • Refresh '+result['refresh']
        if result['status']!='OK':
            message+=' • Check .local/run.json and .local/scan.json before relying on these results.'
    try:
        count=len(manage.inbox(quiet=True))
    except (ValueError,OSError):
        count='unavailable — check inbox'
    changed=set()
    git_info = "Local folder without Git history."
    changes = ""
    if (v.ROOT / ".git").exists():
        manage.safe_git()
        git_info = manage.git("status", "--short", "--branch")
        changes = manage.digest()
        if (folder/'last-read').exists():
            changed=set(changes.splitlines())
    sections = {"Review due": [], "Waiting": [], "Other active work": []}
    for area in v.AREAS:
        for page in sorted((v.ROOT / area).glob("*.md")):
            if page.name == "index.md":
                continue
            text = v.get(page)
            status = v.field(text, "status")
            due = v.date.fromisoformat(v.field(text, "review"))
            if status in ('closed','archived'):
                continue
            owner_text=v.field(text,"owner").strip('"').casefold()
            if not full:
                if '*' not in owners and owner_text not in owners:
                    continue
                if '*' not in topics and page.stem.casefold() not in topics:
                    continue
            if due <= today:
                group = "Review due"
            elif area != "work":
                continue
            else:
                group = "Waiting" if status == "waiting" else "Other active work"
            title = escape(v.field(text, "title").strip('"'))
            owner = escape(v.field(text, "owner").strip('"'))
            body = text.split("## Current state\n")[1].split("## History\n")[0].strip()
            body = v.re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', body)
            link = escape(page.as_uri(), quote=True)
            badge='Updated · ' if page.relative_to(v.ROOT).as_posix() in changed else ''
            sections[group].append((not bool(badge),due, f'<article><a href="{link}">{badge}{title}</a>'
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
</style><body><h1>Your briefing</h1>""",
        f'<div>{now:%d %B %Y · %H:%M %Z} · Local snapshot</div>',
        '<p>Includes local edits. Remote freshness has not been checked.</p>',
        '<p>'+escape(message)+'</p>',
        f'<p>Notes awaiting review: {count} · Pending draft: {"yes" if pending else "no"} · {pending} queued</p>']
    total=sum(map(len,sections.values()))
    left=total if full else limit
    parts.append(f'<p>Showing {min(left,total)} of {total} matching open records. '
                 'Review dates come first, then waiting work.</p>')
    if not total:
        parts.append('<p>Check your filters or give your assistant a recent decision to record.</p>')
    for title, rows in sections.items():
        visible=sorted(rows)[:left]
        if visible:
            parts.append(f'<h2>{title}</h2>')
            parts.extend(html for _,_,html in visible)
            left-=len(visible)
    if full:
        parts.extend(['<h2>Record history since last acknowledgement</h2>',
                      '<pre>'+escape(changes or 'No new commits recorded.')+'</pre>',
                      '<h2>Local Git status</h2><pre>'+escape(git_info)+'</pre>'])
    else:
        parts.append('<p>Ask for the full report or a change digest for more detail.</p>')
        if 'ahead ' in git_info or len(git_info.splitlines())>1:
            parts.append('<p>Review unpublished commits or local edits before sharing.</p>')
        elif git_info.startswith('Local folder'):
            parts.append('<p>Local folder without Git history.</p>')
        elif '...' not in git_info:
            parts.append('<p>No upstream configured. Check sharing before relying on this copy.</p>')
    parts.append('</body></html>')
    out = folder / ("report.html" if full else "briefing.html")
    v.save(out, '\n'.join(parts))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--open", action="store_true", help="Open in the default browser")
    parser.add_argument('--full',action='store_true',help='All open records and local Git details')
    args = parser.parse_args()
    try:
        path = build(args.full)
        print(path)
        if args.open and not webbrowser.open(path.as_uri()):
            raise SystemExit("Briefing saved. No desktop browser responded.")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
