"""End-to-end checks against isolated copies of the sample."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import sweep
import vault as v

class Sweep(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        for area in (*v.AREAS,'evidence','examples'):
            shutil.copytree(v.ROOT/area,self.root/area)
        shutil.copy(v.ROOT/'home.md',self.root)
        patcher=patch.object(v,'ROOT',self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        output=redirect_stdout(StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__,None,None,None)

    def review(self,key='confirmation'):
        sweep.review(key)
        return sweep.read()['queue'][key]['reviewed']

    def test_classify_and_repeat(self):
        before=v.get('work/handover.md')
        self.assertTrue(sweep.scan())
        first=sweep.read()
        self.assertEqual({k:e['status'] for k,e in first['queue'].items()},
            {'confirmation':'proposed','checklist':'proposed','booking':'already recorded',
             'cover-request':'needs clarification'})
        self.assertNotIn('"personal"',v.get(sweep.STATE))
        self.assertTrue(sweep.scan())
        self.assertEqual(first['queue'],sweep.read()['queue'])
        self.assertEqual(before,v.get('work/handover.md'))

    def test_only_approved_and_repeat(self):
        sweep.scan()
        before=v.get('work/induction.md')
        sweep.review('confirmation','apply',self.review())
        self.assertEqual(v.get('work/induction.md'),before)
        self.assertIn('2026-12-15',v.get('work/handover.md'))
        self.assertEqual(v.check(),22)
        self.assertTrue(sweep.scan())
        self.assertEqual(sweep.read()['queue']['confirmation']['status'],'applied')
        with self.assertRaises(ValueError):
            sweep.review('confirmation','apply','invalid')

    def test_decline(self):
        sweep.scan()
        sweep.review('confirmation','decline')
        sweep.scan()
        self.assertEqual(sweep.read()['queue']['confirmation']['status'],'declined')
        self.assertEqual(v.check(),21)

    def test_no_approval_of_question(self):
        sweep.scan()
        with self.assertRaises(ValueError):
            sweep.review('cover-request','apply','invalid')

    def test_stale_index(self):
        sweep.scan()
        code=self.review('checklist')
        sweep.review('confirmation','apply',self.review())
        with self.assertRaises(ValueError):
            sweep.review('checklist','apply',code)
        sweep.review('checklist','apply',self.review('checklist'))
        self.assertEqual(v.check(),23)
        self.assertIn('All ten starters',v.get('work/induction.md'))

    def test_changed_record(self):
        sweep.scan()
        code=self.review()
        v.save('work/handover.md',v.get('work/handover.md')+'\nOther change\n')
        with self.assertRaises(ValueError):
            sweep.review('confirmation','apply',code)

    def test_changed_feed(self):
        sweep.scan()
        code=self.review()
        f='examples/inbox/mail.json'
        v.save(f,v.get(f).replace('January','February'))
        self.assertFalse(sweep.scan())
        with self.assertRaises(ValueError):
            sweep.review('confirmation','apply',code)

    def test_retry_failed_feed(self):
        f='examples/inbox/mail.json'
        saved=v.get(f)
        v.save(f,'invalid')
        self.assertFalse(sweep.scan())
        state=sweep.read()
        self.assertEqual(state['runs'][-1]['status'],'PARTIAL')
        self.assertNotIn('confirmation',state['seen'])
        self.assertIn('checklist',state['queue'])
        v.save(f,saved)
        self.assertTrue(sweep.scan())
        self.assertIn('confirmation',sweep.read()['queue'])

    def test_profile(self):
        sweep.read()
        v.save('.local/settings.json',json.dumps({'projects':['handover'],'feeds':['mail']}))
        sweep.scan()
        self.assertEqual(list(sweep.read()['queue']),['confirmation'])

    def test_rollback(self):
        sweep.scan()
        code=self.review()
        before=v.get('work/handover.md')
        original=v.save
        def fail_once(path,body):
            if path==v.FLOW:
                raise OSError('Simulated interrupted write')
            original(path,body)
        with patch.object(v,'save',fail_once), self.assertRaises(OSError):
            sweep.review('confirmation','apply',code)
        self.assertEqual(before,v.get('work/handover.md'))
        self.assertEqual(v.check(),21)
        self.assertFalse((self.root/'evidence/confirmation.md').exists())
