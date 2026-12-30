"""Offline tools for a Markdown team vault. Python 3.10+."""
from pathlib import Path
from datetime import date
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
            dest = (ROOT/name).parent.joinpath(link).resolve()
            require(dest.is_relative_to(ROOT) and dest.relative_to(ROOT).as_posix() in pages,
                    f'{name} has an unresolved or external link: {link}')
        if '/' not in name or name.endswith('/index.md'):
            continue
        area,filename=name.split('/')
        require(']('+filename+')' in pages[area+'/index.md'], 'Missing index entry: '+name)
        if area in AREAS:
            require(field(body,'status') in ('active','waiting','closed'),'Invalid status: '+name)
            require(body.count('## Current state\n')==body.count('## History\n')==1,'Invalid sections: '+name)
            for key in ('title','owner','status','type'):
                field(body,key)
            require(field(body,'type')==area and '## Current state\n' in body and
                    '## History\n' in body and '../evidence/' in body, 'Invalid page: '+name)
            reviewed=date.fromisoformat(field(body,'updated'))
            due=date.fromisoformat(field(body,'review'))
            require(due>=reviewed, 'Invalid review date: '+name)
            if asof and due<=asof:
                print('Review due',due,name,field(body,'owner'))
    return len(pages)

def plan(item):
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
    require(item['status'] in ('active','waiting','closed'),'Invalid status')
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

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['check','propose','apply','review','decline'])
    parser.add_argument('argument',nargs='?')
    args=parser.parse_args()
    if args.action=='check':
        print(check(date.fromisoformat(args.argument) if args.argument else date.today()),'pages checked')
        return
    folder=ROOT/'.local'
    require(not folder.is_symlink(),'Refusing linked proposal folder')
    pending=folder/'pending.json'
    if args.action=='propose':
        require(args.argument, 'Provide the path to your local draft JSON')
        item=json.loads(get(args.argument))
        _,diff,token=preview(item)
        folder.mkdir(exist_ok=True)
        with pending.open('x',encoding='utf-8') as f:
            json.dump({'item':item,'token':token},f,indent=2)
        print(diff,'\nReview the diff. To accept, run: python vault.py apply',token)
    else:
        proposal=json.loads(get(pending))
        if args.action=='decline':
            pending.unlink()
            print('Discarded local draft')
            return
        changes,diff,token=preview(proposal['item'])
        if args.action=='review':
            require(token==proposal['token'],'Changed since proposal. Decline and reconcile.')
            print(diff,'To accept, run python vault.py apply',token)
            return
        require(args.argument==token==proposal['token'],'Approval missing or diff changed. Review again.')
        install(changes)
        pending.unlink()
        print('Applied locally. Review the changed files before committing.')
if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,KeyError,TypeError,IndexError) as exc:
        raise SystemExit(str(exc))
