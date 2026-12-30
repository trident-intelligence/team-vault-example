import sweep
"""Render the initial sample into a standalone training copy."""
import html,json,posixpath,re
from vault import ROOT, get, check, plan, AREAS
def render(path,body):
    out=[]
    meta = dict(line.split(': ',1) for line in body.split('---\n')[1].splitlines() if ': ' in line) if body.startswith('---') else {}
    def link(m):
        dest=posixpath.normpath(posixpath.join(posixpath.dirname(path),m[2]))
        return f'<a href="#{dest}">{m[1]}</a>'
    for line in body.split('---\n')[-1].splitlines():
        if not line: continue
        tag='h1' if line.startswith('# ') else 'h2' if line.startswith('## ') else 'p'
        line=html.escape(line.lstrip('# ')).replace('**','')
        line=re.sub(r'\[(.*?)\]\((.*?)\)',link,line)
        out.append(f'<{tag}>{line}</{tag}>')
    if meta:
        details = ' · '.join(html.escape(meta[k]) for k in ('owner','status','updated'))
        out.insert(1,'<div class="meta">'+details+' · Review by '+html.escape(meta['review'])+'</div>')
    return ''.join(out)
check()
paths=['home.md']+[p.relative_to(ROOT).as_posix() for area in (*AREAS,'evidence') for p in sorted((ROOT/area).glob('*.md'))]
pages={p:render(p,get(p)) for p in paths}
item=sweep.compose(json.loads(get('examples/inbox/mail.json'))[0],'mail')
after={p:render(p,v) for p,v in plan(item).items()}
def embed(data):
    return json.dumps(data).replace('</','<\\/')
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Team Vault Example</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5ee;color:#193930;font:16px/1.55 system-ui}header{background:#153b34;color:white;padding:18px 5%;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}b{font-size:19px}small,h2,.label{font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase}header small{color:#b6e9cf}main{display:grid;grid-template-columns:220px minmax(0,1fr);gap:5%;max-width:1200px;padding:36px 5%;margin:auto}nav a{display:block;text-decoration:none;padding:7px 10px;border-radius:5px}a{color:#006658;text-underline-offset:3px}a:hover{color:#984115}nav a.active{background:#d8e7de;color:#133d31;font-weight:650}input,button{font:inherit;border-radius:6px;padding:10px 14px;border:1px solid #b5c6bd;background:#fff;color:inherit}input{width:100%;margin:12px 0}button{cursor:pointer;font-weight:650;font-size:14px}button:first-of-type{background:#145448;color:white;border-color:#145448}button:hover{box-shadow:0 0 0 2px #ca9d57}article{background:white;border:1px solid #d8ded7;border-radius:12px;padding:clamp(20px,4vw,48px)}h1{font:normal clamp(33px,4vw,48px)/1.1 Georgia;margin:12px 0 24px;letter-spacing:-1px}h2{margin:28px 0 8px;border-top:1px solid #ddd;padding-top:18px}p{max-width:67ch;margin:12px 0}.label{color:#47665f}aside{background:#f9e7c8;border-radius:12px;padding:22px 26px;margin-bottom:20px}aside p{margin:6px 0 14px}footer{font-size:13px;color:#536762;margin:16px 0}#links{max-height:70vh;overflow:auto;font-size:14px}summary{cursor:pointer;font-weight:600}details{margin:10px 0}button{margin:4px 6px 4px 0}
@media(max-width:720px){main{display:block;padding:18px 4%}nav{margin-bottom:16px}#links{max-height:130px}header{padding:13px 4%}input{margin:6px 0}}
.meta{font-size:14px;border-left:3px solid #399681;padding:6px 12px;background:#f2f6f2}
aside details{background:#fff9ed;border-radius:8px;padding:10px 14px}
aside details h1{font-size:21px;margin:8px 0}
aside details p,aside li{font-size:15px}
aside a{color:#17463a}
body{overflow-wrap:anywhere}
@media(max-width:720px){#links{max-height:94px}aside{padding:16px}nav a{padding:5px 8px}}
</style>
<header><b>Team Vault Example</b><small>Sample records &nbsp; • &nbsp; 30 Dec 2026</small></header>
<main><nav><label class=label for=q>Find a record</label><input type=search id=q placeholder="Try ‘weekend’"><div id=links></div></nav>
<section><aside id=step aria-live=polite></aside><article id=record></article><footer>Simulated review · This tab uses a fixed snapshot. Refresh to reset. Open README.md in the repository to run the actual sweep.</footer></section></main>
<script>
const original=__PAGES__,changes=__AFTER__,note=__NOTE__,el=id=>document.getElementById(id);
let stage=0,docs={...original};
function go(path){el('q').value='';location.hash=path;draw();scrollTo(0,0)}
function list(){
 const q=el('q').value.toLowerCase(), box=el('links');box.replaceChildren();
 for(const [path,body] of Object.entries(docs)){
 let tmp=document.createElement('div');tmp.innerHTML=body;
 if(!tmp.textContent.toLowerCase().includes(q))continue;
 const a=document.createElement('a');a.href='#'+path;a.textContent=tmp.querySelector('h1').textContent;
 if(a.hash===location.hash||(!location.hash&&path==='home.md'))a.className='active';
 box.append(a)}
 if(!box.children.length)box.textContent='No matching records.'
}
function advance(n){stage=n;docs=n===3?{...original,...changes}:{...original};go(n?'work/session.md':'home.md')}
function draw(){
 const key=location.hash.slice(1),p=Object.hasOwn(docs,key)?key:'home.md';
 el('record').innerHTML='<span class=label>Example · '+p+'</span>'+docs[p];list();
 el('step').innerHTML=[
 '<small>01 / Find the decision</small><p>Can the coordinator send training invitations today? Find the decision and its source.</p><button onclick="advance(1)">Open the work record →</button>',
 '<small>02 / Check the evidence</small><p>The current record says to wait. The example sweep checks two local feeds for new decisions. Nothing changes until you approve an update.</p><button onclick="advance(2)">Run sample sweep →</button>',
 '<small>03 / Review the sweep</small><p>Two proposals from five sample items. Only the training update is selected.</p><details><summary>What happened to the other four?</summary><ul><li>Checklist review · separate proposal, still pending.</li><li>Weekend cover · request only. Ask for a decision.</li><li>Onboarding feedback · already recorded.</li><li>Private item · excluded.</li></ul></details><p><b>New evidence</b><br>'+note+'</p><details open><summary>Proposed project record</summary>'+changes['work/session.md']+'</details><details><summary>Source note and revised index</summary>'+changes['evidence/confirmation.md']+changes['evidence/index.md']+'</details><button onclick="advance(3)">Approve training update</button><button onclick="advance(4)">Decline update</button>',
 '<small>04 / Decision updated</small><p>The coordinator can now send invitations. We still have no evidence that anyone has sent them. The checklist proposal remains pending.</p><button onclick="advance(0)">Reset example</button>',
 '<small>04 / Update declined</small><p>The shared record stays unchanged. The date is still provisional in the vault. Try the other outcome or reset the example.</p><button onclick="advance(2)">Review again</button><button onclick="advance(0)">Reset example</button>'
 ][stage]
 if(stage===2){ /* The preview is not yet published. */
   for(const link of el('step').querySelectorAll('a[href="#evidence/confirmation.md"]'))link.replaceWith(link.textContent)
 }
}
el('q').oninput=list;window.onhashchange=()=>{draw();scrollTo(0,0)};draw();
</script></html>"""
(ROOT/'START.html').write_text(page.replace('__PAGES__',embed(pages)).replace('__AFTER__',embed(after)).replace('__NOTE__',embed(html.escape(item['note']))),encoding='utf-8')
