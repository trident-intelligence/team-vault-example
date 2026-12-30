"""Offline tools for a Markdown team vault. Python 3.10+."""
from pathlib import Path
from datetime import date
from urllib.parse import urlsplit
import argparse, difflib, hashlib, json, os, re, tempfile

ROOT = Path(__file__).resolve().parent
AREAS = ('roles','work','guides')
FLOW = 'evidence/index.md'

def require(condition, message):
    if not condition:
        raise ValueError(message)

def get(path):
    return (ROOT/path).read_text(encoding='utf-8')

def field(text,key):
    match = re.search(r'^'+key+r': (.+)$',text,re.M)
    require(match, 'Missing metadata: '+key)
    return match[1]

def check(asof=None, changes=None):
    pages = {p.relative_to(ROOT).as_posix():get(p)
             for area in (*AREAS,'evidence') for p in (ROOT/area).glob('*.md')}
    pages['home.md'] = get('home.md')
    pages.update(changes or {})
    for name,body in pages.items():
        for link in re.findall(r'\]\(([^)]+)\)',body):
            if link.startswith('https://'):
                url=urlsplit(link)
                require(name.startswith('evidence/') and url.hostname and not url.username
                        and not url.password and '@' not in url.netloc and not url.query
                        and not url.fragment and not re.search(r'[\s\\?#]',link),
                        'Only use stable HTTPS evidence links without credentials, query or fragment')
                continue
            dest = (ROOT/name).parent.joinpath(link).resolve()
            require(dest.is_relative_to(ROOT) and dest.relative_to(ROOT).as_posix() in pages,
                    f'{name} has an unresolved or external link: {link}')
        if '/' not in name or name.endswith('/index.md'):
            continue
        area,filename=name.split('/')
        require(']('+filename+')' in pages[area+'/index.md'], 'Missing index entry: '+name)
        if area in AREAS:
            require(field(body,'status') in ('active','waiting','closed','archived'),'Invalid status: '+name)
            require(body.count('## Current state\n')==body.count('## History\n')==1,'Invalid sections: '+name)
            for key in ('title','owner','status','type'):
                field(body,key)
            require(field(body,'type')==area and '## Current state\n' in body and
                    '## History\n' in body and '../evidence/' in body, 'Invalid page: '+name)
            reviewed=date.fromisoformat(field(body,'updated'))
            due=date.fromisoformat(field(body,'review'))
            require(due>=reviewed, 'Invalid review date: '+name)
            if asof and due<=asof and field(body,'status') not in ('closed','archived'):
                print('Review due',due,name,field(body,'owner'))
    return len(pages)

def plan(item):
    require(not re.search(r'(?i)\b(confidential|restricted|private only|do not share)\b', ' '.join(map(str,item.values()))),
            'Possible sensitive material. Remove or withhold it and review the audience.')
    target=item['target']
    require(re.fullmatch(r'(work|roles|guides)/[a-z0-9-]+\.md',target)
            and re.fullmatch('[a-z0-9-]+',item['source']), 'Invalid record path')
    src='evidence/'+item['source']+'.md'
    for p in (target,src,FLOW):
        require((ROOT/p).resolve()==ROOT/p,'Symlinks are unsupported')
    require(not (ROOT/src).exists(),'Source already recorded')
    day=item['date']
    require(not target.endswith('/index.md'),'Choose a record')
    old=get(target) if (ROOT/target).exists() else None
    require(date.fromisoformat(item.get('expected_updated',day))<=date.fromisoformat(day)
            <=date.fromisoformat(item['review']),'Check dates')
    require(item['status'] in ('active','waiting','closed','archived'),'Invalid status')
    for k in ('title','note','state','history'):
        require(item[k].strip() and len(item[k].splitlines())==1,'Use one line for '+k)
    require(re.fullmatch(r"[A-Za-z0-9 ,.'()&–-]+",item['title']), 'Use a plain title')
    if 'record_title' in item:
        require(old is None,'Record exists. Use the update template.')
        area,filename=target.split('/')
        idx=area+'/index.md'
        require((ROOT/idx).resolve()==ROOT/idx,'Linked index')
        title=item['record_title']
        owner=item['owner']
        for value in (title,owner):
            require(value.strip() and len(value.splitlines())==1 and not any(ch in value for ch in '[]'),'Invalid title or owner')
        ref=f"[{item['title']}](../{src})"
        body=(f"---\ntitle: {json.dumps(title,ensure_ascii=False)}\ntype: {area}\n"
              f"owner: {json.dumps(owner,ensure_ascii=False)}\nstatus: {item['status']}\n"
              f"created: {day}\nupdated: {day}\nreview: {item['review']}\n---\n# {title}\n\n"
              f"## Current state\n\n{item['state']} Source: {ref}.\n\n"
              f"## History\n\n- {day} · {item['history']} {ref}.\n")
        changes={target:body,idx:get(idx).rstrip()+f"\n- [{title}]({filename})\n",
                 src:f"# {item['title']}\n\n{day}\n\n{item['note']}\n",
                 FLOW:get(FLOW).rstrip()+f"\n- [{item['title']}]({item['source']}.md)\n"}
        check(changes=changes)
        return changes
    require(old is not None and field(old,'updated')==item['expected_updated'],'Page changed or missing. Reconcile first.')
    header,tail=old.split('## Current state\n')
    history=tail.split('## History\n')[1]
    if 'owner' in item:
        owner=item['owner']
        require(owner.strip() and len(owner.splitlines())==1 and not any(c in owner for c in '[]'),'Invalid owner')
        header=re.sub('^owner: .*$',lambda m:'owner: '+json.dumps(owner,ensure_ascii=False),header,flags=re.M)
    for k,v in [('updated',day),('review',item['review']),('status',item['status'])]:
        header=re.sub('^'+k+': .*$',k+': '+v,header,flags=re.M)
    ref=f"[{item['title']}](../{src})"
    new=(header+f"## Current state\n\n{item['state']} Source: {ref}.\n\n"
         +f"## History\n\n- {day} · {item['history']} {ref}.\n"+history.lstrip())
    changes={target:new,src:f"# {item['title']}\n\n{day}\n\n{item['note']}\n",
             FLOW:get(FLOW)+f"- [{item['title']}]({item['source']}.md)\n"}
    check(changes=changes)
    return changes

def preview(item):
    changes=plan(item)
    diff=''
    for path,new in changes.items():
        old=get(path) if (ROOT/path).exists() else ''
        diff+=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),
                                           'before/'+path,'after/'+path,n=100000))
    return changes,diff,hashlib.sha256(diff.encode()).hexdigest()[:12]

def save(path,data):
    dest=ROOT/path
    with tempfile.NamedTemporaryFile('w',dir=dest.parent,encoding='utf-8',delete=False) as f:
        f.write(data)
    os.replace(f.name,dest)

def install(changes):
    originals={path:get(path) if (ROOT/path).exists() else None for path in changes}
    written=[]
    try:
        for path,data in changes.items():
            save(path,data)
            written.append(path)
        check()
    except Exception:
        for path in reversed(written):
            if originals[path] is None:
                (ROOT/path).unlink()
            else:
                save(path, originals[path])
        raise

def queue():
    folder=ROOT/'.local'/'proposals'
    require(not folder.parent.is_symlink() and not folder.is_symlink(),'Linked queue')
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    result={}
    for path in sorted(folder.glob('*.json')):
        require(not path.is_symlink(),'Linked draft')
        result[path.stem]=json.loads(get(path))
    return result

def enqueue(item,origin=None):
    _,diff,token=preview(item)
    key=item['source']
    require(key not in queue(),'Already queued. Review or decline this source first.')
    path=ROOT/'.local'/'proposals'/(key+'.json')
    data={'item':item,'origin':origin,'token':token if not origin else None}
    with path.open('x',encoding='utf-8') as f:
        json.dump(data,f,indent=2)
    return diff,token

def show(item,diff,token):
    target=ROOT/item['target']
    if target.exists():
        old=get(target)
        before=old.split('## Current state\n')[1].split('## History\n')[0].strip()
        print('Replacing:',before)
        print('Check every omission, outstanding commitment and source. Confirm the audience.')
        if 'owner' in item:
            print('Owner:',field(old,'owner'),'->',item['owner'])
    print('Proposed:',item['state'],'\nReason:',item['history'])
    print(diff,'\nReview the full change. To accept, run: python vault.py apply',token)

def acknowledge(origin):
    path=ROOT/'.local'/'processed.json'
    require(not path.is_symlink(),'Linked checkpoint')
    done=json.loads(get(path)) if path.exists() else {}
    done['version-'+origin['hash']]=origin['hash']
    save(path,json.dumps(done,indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['check','propose','apply','review','decline','list'])
    parser.add_argument('argument',nargs='?')
    args=parser.parse_args()
    action,arg=args.action,args.argument
    if action=='check':
        print(check(date.fromisoformat(arg) if arg else date.today()),'pages checked')
        return
    drafts=queue()
    if action=='list':
        for key,data in drafts.items():
            print(key,data['item']['target'],data['item']['title'])
        print(len(drafts),'pending')
        return
    if action=='propose':
        require(arg,'Provide the path to your local draft JSON')
        item=json.loads(get(arg))
        show(item,*enqueue(item))
        return
    if action=='apply':
        matches=[k for k,d in drafts.items() if arg and d['token']==arg]
        require(len(matches)==1,'Review first. Missing or stale approval.')
        key=matches[0]
    else:
        key=arg or (next(iter(drafts)) if len(drafts)==1 else None)
    require(key in drafts,'Choose a source ID from python vault.py list')
    path=ROOT/'.local'/'proposals'/(key+'.json')
    proposal=drafts[key]
    if action=='decline':
        if proposal.get('origin'):
            acknowledge(proposal['origin'])
        path.unlink()
        print('Discarded local draft')
        return
    origin=proposal.get('origin')
    if origin:
        note=ROOT/'.local'/'inbox'/origin['name']
        require(not note.parent.is_symlink() and not note.is_symlink() and note.is_file()
                and hashlib.sha256(note.read_bytes()).hexdigest()==origin['hash'],
                'Source changed. Decline and rescan.')
    item=proposal['item']
    changes,diff,token=preview(item)
    if action=='review':
        proposal['token']=token
        save(path,json.dumps(proposal,indent=2))
        show(item,diff,token)
        return
    require(arg==token,'Diff changed. Review again and reconcile any competing updates.')
    install(changes)
    if origin:
        acknowledge(origin)
    path.unlink()
    print('Applied locally. Inspect the changed files before sharing.')

if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,KeyError,TypeError,IndexError,AttributeError) as exc:
        raise SystemExit(str(exc))
