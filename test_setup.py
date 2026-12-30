"""Fresh personal setup and two-user Git acceptance tests. No network."""
from pathlib import Path
import json, subprocess, sys, tempfile, unittest

HERE=Path(__file__).resolve().parent

class Setup(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.root=self.base/'Team Vault'
    def cmd(self,*args,where=None,ok=True):
        r=subprocess.run(args,cwd=where or self.root,capture_output=True,text=True)
        self.assertEqual(r.returncode==0,ok,r.stdout+r.stderr)
        return r.stdout.strip()
    def py(self,*args,**kw):
        return self.cmd(sys.executable,*args,**kw)
    def start(self,*args,ok=True):
        return self.py('setup_vault.py',str(self.root),*args,where=HERE,ok=ok)
    def draft(self):
        return dict(target='work/rollout.md',record_title='Rollout',owner='Delivery lead',
                    date='2026-12-15',source='decision',title='Project review',
                    note='The team agreed to wait for access.',state='Access outstanding.',
                    history='Testing deferred.',status='waiting',review='2027-01-05')
    def propose(self,draft,ok=True):
        (self.root/'.local/draft.json').write_text(json.dumps(draft))
        out=self.py('vault.py','propose','.local/draft.json',ok=ok)
        return out.split()[-1] if ok else out
    def test_clean_personal(self):
        self.start()
        self.assertFalse(self.cmd('git','remote'))
        self.assertEqual(self.cmd('git','rev-list','--count','HEAD'),'1')
        self.assertIn('5 pages checked',self.py('manage.py','status'))
        self.assertEqual(self.cmd('git','status','--porcelain'),'')
        for name in ('START.html','examples','sweep.py','work/handover.md','test_setup.py'):
            self.assertFalse((self.root/name).exists())
    def test_repeat_preserves_preferences(self):
        self.start()
        profile=self.root/'me.md'
        profile.write_text('Custom settings')
        self.start(ok=False)
        self.py('manage.py','onboard')
        self.assertEqual(profile.read_text(),'Custom settings')
    def test_no_nested_vault(self):
        self.cmd('git','init','-q',where=self.base)
        self.start(ok=False)
        self.assertFalse(self.root.exists())
    def test_no_git_folder(self):
        self.start('--local-only')
        self.assertIn('Local folder only',self.py('manage.py','status'))
    def test_notes_change(self):
        self.start()
        f=self.root/'.local/inbox/new.md'
        f.write_text('first')
        code=json.loads(self.py('manage.py','inbox'))['new.md']
        f.write_text('second')
        self.py('manage.py','processed',f.name,code,ok=False)
        code=json.loads(self.py('manage.py','inbox'))['new.md']
        self.py('manage.py','processed',f.name,code)
        self.assertEqual(json.loads(self.py('manage.py','inbox')),{})
    def test_create_and_update(self):
        self.start()
        data=self.draft()
        code=self.propose(data)
        self.assertFalse((self.root/data['target']).exists())
        self.py('vault.py','apply','wrong',ok=False)
        self.py('vault.py','apply',code)
        self.assertIn('7 pages',self.py('vault.py','check'))
        self.propose(dict(data,source='duplicate'),ok=False)
        for k in ('record_title','owner'):
            del data[k]
        data.update(source='follow-up',date='2026-12-30',expected_updated='2026-12-15',
                    note='Client confirms access.',state='Access confirmed.',history='Access granted.',status='active')
        self.py('vault.py','apply',self.propose(data))
        self.assertIn('8 pages',self.py('vault.py','check'))
        self.assertIn('Testing deferred.',(self.root/data['target']).read_text())
    def test_shared_handover(self):
        self.start()
        remote=self.base/'private.git'
        other=self.base/'other'
        self.cmd('git','init','--bare','-b','main',str(remote))
        self.cmd('git','remote','add','origin',str(remote))
        self.cmd('git','push','-u','origin','main')
        self.cmd('git','clone',str(remote),str(other))
        self.assertFalse((other/'.local').exists())
        self.assertFalse((other/'me.md').exists())
        self.py('manage.py','onboard',where=other)
        self.py('manage.py','seen',where=other)
        self.py('vault.py','apply',self.propose(self.draft()))
        self.cmd('git','add','work','evidence')
        self.cmd('git','-c','user.name=Test','-c','user.email=test@example.invalid','commit','-qm','Record rollout')
        self.cmd('git','push')
        self.cmd('git','pull','--ff-only',where=other)
        self.assertIn('work/rollout.md',self.py('manage.py','digest',where=other))
        self.assertIn('7 pages',self.py('manage.py','status',where=other))
        self.assertEqual(self.cmd('git','status','--porcelain',where=other),'')
        self.assertFalse((other/'.local/draft.json').exists())
    def test_stale_index(self):
        self.start()
        code=self.propose(self.draft())
        (self.root/'work/index.md').write_text('# Updated work index')
        self.py('vault.py','apply',code,ok=False)
        self.assertFalse((self.root/'work/rollout.md').exists())

    def test_briefing_local_and_private(self):
        self.start()
        (self.root/'.local/inbox/new.md').write_text('Unpublished source text')
        data=self.draft()
        data['state']='Waiting for review <example>.'
        code=self.propose(data)
        self.py('briefing.py')
        report=self.root/'.local/briefing.html'
        text=report.read_text(encoding='utf-8')
        self.assertIn('Pending draft: yes',text)
        self.assertIn('Notes awaiting review: 1',text)
        self.assertNotIn('Unpublished source text',text)
        self.assertNotIn('Rollout',text)
        self.assertEqual(self.cmd('git','status','--porcelain'),'')
        self.py('vault.py','apply',code)
        self.py('briefing.py')
        text=report.read_text(encoding='utf-8')
        self.assertIn('Rollout',text)
        self.assertIn('&lt;example&gt;',text)
        self.assertIn('Pending draft: no',text)
        self.assertFalse((self.root/'.local/last-read').exists())

    def test_briefing_offline(self):
        self.start('--local-only')
        self.py('briefing.py')
        text=(self.root/'.local/briefing.html').read_text(encoding='utf-8')
        self.assertIn('Local folder without Git history',text)
