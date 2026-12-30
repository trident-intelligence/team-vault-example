"""Run a local review cycle once or at an interval. No publishing or model calls."""
import argparse, hashlib, json, os, subprocess, sys, time
from datetime import datetime
import briefing
import manage as m
import vault as v

def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')

def refresh(expected):
    m.safe_git()
    v.require(not m.git('status','--porcelain'),'Uncommitted edits')
    v.require(m.git('remote','get-url','origin')==expected and
              m.git('rev-parse','--abbrev-ref','@{u}')=='origin/main' and
              m.git('branch','--show-current')=='main','Check the approved upstream')
    v.require(m.git('rev-list','--count','@{u}..HEAD')=='0','Unpublished changes')
    subprocess.run(['git','pull','--ff-only','origin','main'],cwd=v.ROOT,check=True,
                   env=dict(os.environ,GIT_TERMINAL_PROMPT='0'),timeout=60)

def scan():
    root=m.local()
    state=root/'scan.json'
    v.require(not state.is_symlink(),'Linked scan history')
    previous=json.loads(v.get(state)) if state.exists() else {}
    report={'started':now(),'source':'local inbox','results':{},'errors':[],
            'last_complete':previous.get('last_complete')}
    seen={}
    try:
        processed=root/'processed.json'
        v.require(not processed.is_symlink(),'Linked checkpoint')
        done=json.loads(v.get(processed)) if processed.exists() else {}
        for path in sorted((root/'inbox').iterdir()):
            if path.suffix.lower()!='.md':
                continue
            name=path.name
            try:
                v.require(not path.is_symlink() and path.is_file(),'Invalid note')
                raw=path.read_bytes()
                code=hashlib.sha256(raw).hexdigest()
                text=raw.decode('utf-8-sig')
                origin={'name':name,'hash':code}
                if code in done.values():
                    result='processed'
                elif code in seen:
                    result='duplicate of '+seen[code]
                elif any(d.get('origin') and d['origin']['name']==name and d['origin']!=origin for d in v.queue().values()):
                    raise ValueError('Review obsolete draft first')
                elif text.startswith('VAULT-DRAFT\n'):
                    item=json.loads(text.split('\n',1)[1])
                    key=item['source']
                    v.require(v.re.fullmatch('[a-z0-9-]+',key),'Bad ID')
                    draft=v.queue().get(key)
                    if draft:
                        v.require(draft.get('origin')==origin,'Reconcile changed draft')
                        result='queued '+key
                    elif (v.ROOT/'evidence'/(key+'.md')).exists():
                        result='verify existing evidence '+key
                    else:
                        v.enqueue(item,origin)
                        result='queued '+key
                else:
                    result='needs interpretation'
                seen[code]=name
                report['results'][name]={'hash':code,'result':result}
            except (ValueError,TypeError,AttributeError,KeyError,OSError,IndexError):
                report['errors'].append(name)
    except (OSError,ValueError,AttributeError):
        report['errors'].append('inbox or checkpoint unavailable')
    for draft in v.queue().values():
        origin=draft.get('origin')
        if origin:
            name=origin['name']
            current=report['results'].get(name,{})
            if current.get('hash')!=origin['hash'] and name not in report['errors']:
                report['errors'].append(name)
    if not report['errors']:
        report['last_complete']=report['started']
    report['status']=('PARTIAL' if report['results'] else 'FAILED') if report['errors'] else 'OK'
    report['pending']=len(v.queue())
    v.save(state,json.dumps(report,indent=2))
    return report

def cycle(args):
    root=m.local()
    summary={'started':now(),'refresh':'not requested','status':'OK'}
    v.save(root/'run.json',json.dumps(dict(summary,status='RUNNING')))
    try:
        if args.refresh:
            summary['refresh']='failed'
            refresh(args.refresh)
            summary['refresh']='fast-forward check completed'
        result=scan()
        summary.update(status=result['status'],notes=len(result['results']),
                       failures=len(result['errors']),pending=result['pending'])
        print(result['status'],len(result['results']),'notes,',result['pending'],'drafts')
        v.save(root/'run.json',json.dumps(summary,indent=2))
        if (v.ROOT/'.git').exists():
            m.safe_git()
        out=briefing.build()
        if args.open and not briefing.webbrowser.open(out.as_uri()):
            raise ValueError('No browser responded')
        print(out,flush=True)
    except Exception:
        summary['status']='FAILED'
        raise
    finally:
        v.save(root/'run.json',json.dumps(summary,indent=2))
    return summary['status']=='OK'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--open',action='store_true')
    p.add_argument('--refresh',metavar='APPROVED_ORIGIN')
    p.add_argument('--every',type=int,metavar='SECONDS',help='Repeat while this process runs')
    args=p.parse_args()
    if args.every is not None and args.every<1:
        p.error('Use a positive interval')
    while True:
        lock=m.local()/'running.lock'
        try:
            with lock.open('x') as f:
                f.write(str(os.getpid()))
        except FileExistsError:
            raise SystemExit('Another cycle may be running. Verify the PID before clearing a stale lock.')
        try:
            try:
                ok=cycle(args)
            except (OSError,ValueError,subprocess.SubprocessError,TypeError,KeyError) as exc:
                print('Cycle failed. Check .local/run.json and retry.',type(exc).__name__,file=sys.stderr)
                ok=False
        finally:
            lock.unlink()
        if args.every is None:
            return 0 if ok else 1
        time.sleep(args.every)

if __name__=='__main__':
    sys.exit(main())
