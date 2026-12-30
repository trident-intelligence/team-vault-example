"""Create an independent local vault, without contacting a remote."""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import starter

def run(where,*cmd):
    subprocess.run(cmd,cwd=where,check=True)

def create(dest, use_git=True):
    path=Path(dest).expanduser()
    if path.is_symlink() or path.exists():
        raise ValueError('Destination exists. Inspect it and resume with manage.py onboard if appropriate.')
    path=path.resolve()
    if not path.parent.is_dir() or path.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError('Choose a new folder outside the example with an existing parent.')
    if any((p/'.git').exists() for p in path.parents):
        raise ValueError('Do not nest the vault inside another repository.')
    if any(k in os.environ for k in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_COMMON_DIR')):
        raise ValueError('Run outside an inherited Git operation.')
    if use_git and not shutil.which('git'):
        raise ValueError('Git unavailable. Use --local-only to create a folder without version control.')
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        root=Path(temp)/'vault'
        starter.create(root)
        if use_git:
            run(root,'git','init','-q','-b','main')
        run(root,sys.executable,'manage.py','onboard')
        run(root,sys.executable,'vault.py','check')
        if use_git:
            run(root,'git','add','--','.gitignore','AGENTS.md','CLAUDE.md','README.md','SETUP.md',
                'LICENSE','GOVERNANCE.md','coverage_log.py','INITIAL-SCAN.md','routine.py','briefing.py','AUTOMATIONS.md','manage.py','vault.py','home.md','evidence','roles','guides','work','templates')
            # A local-only identity for the generated baseline, never a user setting.
            run(root,'git','-c','user.name=Vault Setup','-c','user.email=setup@example.invalid',
                'commit','-qm','Initialise clean vault')
        run(root,sys.executable,'manage.py','status')
        path.mkdir()
        try:
            for part in root.iterdir():
                part.rename(path/part.name)
        except Exception:
            print('Setup interrupted. Inspect the new folder before retrying.',file=sys.stderr)
            raise
    print('Created',path,'without a remote')
    return path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination')
    parser.add_argument('--local-only',action='store_true')
    args=parser.parse_args()
    try:
        create(args.destination,not args.local_only)
    except (ValueError,OSError,subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc))

if __name__=='__main__':
    main()
