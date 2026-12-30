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

    def test_queue_ownership_and_evidence(self):
        self.start()
        one=self.draft()
        two=dict(one,source='guide',target='guides/other.md',record_title='Guide')
        self.propose(dict(one,note='[Minutes](https://example.org/review)'))
        old=self.propose(two)
        self.assertIn('2 pending',self.py('vault.py','list'))
        self.py('vault.py','review',ok=False)
        self.py('vault.py','apply',self.py('vault.py','review','decision').split()[-1])
        self.py('vault.py','apply',old,ok=False)
        self.py('vault.py','apply',self.py('vault.py','review','guide').split()[-1])
        del one['record_title']
        one.update(source='transfer',owner='Engineer',expected_updated=one['date'],status='archived')
        self.py('vault.py','apply',self.propose(one))
        self.assertIn('owner: "Engineer"',(self.root/one['target']).read_text())
        self.assertNotIn('rollout',self.py('vault.py','check','2027-03-01'))
        self.py('briefing.py','--full')
        self.assertNotIn('Rollout',(self.root/'.local/report.html').read_text())

    def test_withhold(self):
        self.start()
        for text in ('CONFIDENTIAL-TEST','[Original](http://example.org)','[Original](https://example.org/?key=test)'):
            self.propose(dict(self.draft(),note=text),ok=False)
        self.assertIn('0 pending',self.py('vault.py','list'))

    def test_routine_recovers(self):
        self.start()
        root=self.root/'.local/inbox'
        first=root/'a.MD'
        body='VAULT-DRAFT\n'+json.dumps(self.draft())
        first.write_text(body)
        (root/'copy.md').write_text(body)
        bad=root/'other.md'
        bad.write_text('VAULT-DRAFT\n{')
        self.assertIn('PARTIAL',self.py('routine.py',ok=False))
        self.assertIn('1 pending',self.py('vault.py','list'))
        self.assertEqual(self.cmd('git','status','--porcelain'),'')
        bad.write_text('Needs interpretation')
        self.assertIn('OK',self.py('routine.py'))
        self.assertIn('duplicate',(self.root/'.local/scan.json').read_text())
        token=self.py('vault.py','review','decision').split()[-1]
        first.write_text('New information')
        self.py('vault.py','apply',token,ok=False)
        self.py('vault.py','decline','decision')
        self.py('routine.py')
        self.assertIn('0 pending',self.py('vault.py','list'))
        self.assertIn('a.MD',self.py('manage.py','inbox'))

    def test_short_brief_and_full_report(self):
        self.start()
        for i in range(4):
            data=dict(self.draft(),target=f'work/file-{i}.md',source=f'id-{i}',
                      owner='Engineer' if i else 'Other',record_title=f'Topic {i}')
            self.py('vault.py','apply',self.propose(data))
        (self.root/'me.md').write_text('Owners: Engineer\nTopics: file-1, file-3\nLimit: 1\n')
        self.py('briefing.py')
        out=(self.root/'.local/briefing.html').read_text()
        self.assertIn('Showing 1 of 2',out)
        self.assertNotIn('Other ·',out)
        self.py('briefing.py','--full')
        self.assertIn('Showing 4 of 4',(self.root/'.local/report.html').read_text())

    def test_legacy_route(self):
        self.cmd('git','init','-q',where=self.base)
        self.py('starter.py',str(self.root),where=HERE,ok=False)
        self.assertFalse(self.root.exists())

    def test_verified_refresh(self):
        self.start()
        remote=self.base/'private.git'
        self.cmd('git','init','--bare','-b','main',str(remote))
        self.cmd('git','remote','add','origin',str(remote))
        self.cmd('git','push','-u','origin','main')
        self.py('routine.py','--refresh','wrong',ok=False)
        self.assertIn('FAILED',(self.root/'.local/run.json').read_text())
        self.py('routine.py','--refresh',str(remote))
        (self.root/'home.md').write_text('unsent change')
        self.py('routine.py','--refresh',str(remote),ok=False)
        self.assertEqual((self.root/'home.md').read_text(),'unsent change')

    def test_disappearing_source(self):
        self.start()
        note=self.root/'.local/inbox/decision.md'
        note.write_text('VAULT-DRAFT\n'+json.dumps(self.draft()))
        self.py('routine.py')
        note.unlink()
        self.assertIn('FAILED',self.py('routine.py',ok=False))
        self.py('vault.py','review','decision',ok=False)
        self.assertIn('FAILED',(self.root/'.local/briefing.html').read_text())
        self.py('vault.py','decline','decision')
        self.py('routine.py')

    def test_initial_scan_coverage(self):
        self.start()
        self.assertTrue((self.root/'INITIAL-SCAN.md').exists())
        tool='coverage_log.py'
        a,b,c='2026-12-01T00:00Z','2026-12-15T00:00Z','2026-12-30T00:00Z'
        self.py(tool,'start',a,b,'mail','chat','documents')
        self.py(tool,'mark','mail','complete','18')
        self.py(tool,'mark','chat','partial','7')
        self.py(tool,'mark','documents','blocked','0')
        self.assertEqual(self.py(tool,'status').count('checkpoint none'),2)
        self.py(tool,'start',b,c,'chat',ok=False)
        self.py(tool,'mark','chat','complete','6',ok=False)
        self.py(tool,'mark','chat','complete','11')
        self.py(tool,'start',a,c,'mail',ok=False)
        self.py(tool,'start',b,c,'mail','chat')
        self.assertEqual(self.py(tool,'status').count('checkpoint 2026-12-15'),2)
        self.assertEqual(self.cmd('git','status','--porcelain'),'')

    def test_initial_scan_handover(self):
        self.start()
        item=self.draft()
        item.update(note='Email on 15 December confirms January. Teams requests a date. [Plan](https://example.org/plan) still shows December.',
                    state='January agreed. Exact date and access remain open.')
        code=self.propose(item)
        self.assertFalse((self.root/item['target']).exists())
        self.py('vault.py','apply',code)
        self.assertIn('January agreed.',(self.root/item['target']).read_text())
        self.assertIn('Teams requests',(self.root/'evidence/decision.md').read_text())
        self.assertIn('7 pages',self.py('vault.py','check'))
