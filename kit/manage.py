"""Personal setup, checks, change summaries and local note tracking."""
import argparse, hashlib, json, os, subprocess
from pathlib import Path
import vault as v

def git(*args):
    return subprocess.check_output(['git',*args],cwd=v.ROOT,text=True).strip()

def local():
    root=v.ROOT/'.local'
    for folder in (root,root/'inbox'):
        v.require(not folder.is_symlink(),'Linked local folder')
        folder.mkdir(exist_ok=True,mode=0o700)
    return root

def safe_git():
    v.require(Path(git('rev-parse','--show-toplevel')).resolve()==v.ROOT,'Wrong Git root')
    v.require(not git('ls-files','--','me.md','.local'),'Private files tracked')
    for f in ('me.md','.local/inbox/note.md'):
        v.require(git('check-ignore','--',f)==f,'Missing local exclusions')

def onboard():
    if (v.ROOT/'.git').exists():
        safe_git()
    local()
    profile=v.ROOT/'me.md'
    v.require(not profile.is_symlink(),'Linked profile')
    if not profile.exists():
        with profile.open('x',encoding='utf-8') as f:
            f.write(v.get('templates/profile.md'))
    print('Local profile ready')

def inbox(name=None,fingerprint=None,quiet=False):
    root=local()
    state=root/'processed.json'
    v.require(not state.is_symlink(),'Linked checkpoint')
    seen=json.loads(v.get(state)) if state.exists() else {}
    pending={}
    for p in sorted((root/'inbox').iterdir()):
        if p.suffix.lower()!='.md':
            continue
        v.require(not p.is_symlink() and p.is_file(),'Unexpected inbox entry')
        code=hashlib.sha256(p.read_bytes()).hexdigest()
        if code not in seen.values() and code not in pending.values():
            pending[p.name]=code
    if name is None:
        if not quiet:
            print(json.dumps(pending,indent=2))
        return pending
    v.require(name in pending and pending[name]==fingerprint,'Note changed or already processed')
    seen[name]=fingerprint
    v.save(state,json.dumps(seen,indent=2))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['onboard','status','digest','seen','inbox','processed'])
    p.add_argument('args',nargs='*')
    a=p.parse_args()
    if a.action=='onboard':
        onboard()
    elif a.action=='status':
        print(v.check(v.date.today()),'pages checked')
        print('Personal profile present:',(v.ROOT/'me.md').is_file())
        print('Pending changes:',len(v.queue()))
        if (v.ROOT/'.git').exists():
            safe_git()
            print(git('status','--short','--branch'))
            print('Remote names:',git('remote') or 'none')
            if git('status','--porcelain'):
                print('Review uncommitted changes before sharing.')
            if not git('for-each-ref','--format=%(upstream:short)','refs/heads/'+git('branch','--show-current')):
                print('No upstream. Local commits may be unshared.')
            elif git('rev-list','--count','@{u}..HEAD')!='0':
                print('Unpublished commits. Check the destination before pushing.')
        else:
            print('Local folder only')
    elif a.action in ('inbox','processed'):
        v.require(len(a.args)==(2 if a.action=='processed' else 0),'Check note name and fingerprint')
        inbox(*a.args)
    else:
        safe_git()
        marker=local()/'last-read'
        if a.action=='seen':
            v.save(marker,git('rev-parse','HEAD'))
        else:
            print(digest())

def digest():
    marker=local()/'last-read'
    prior=v.get(marker).strip() if marker.exists() else ''
    if prior:
        v.require(v.re.fullmatch('[0-9a-f]{40,64}',prior),'Invalid marker')
    return (git('log','--oneline','--name-only',prior+'..HEAD' if prior else 'HEAD','--',
              'work','roles','guides','evidence') or 'No committed record changes')
if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))
