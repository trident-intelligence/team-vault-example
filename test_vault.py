import sweep
import unittest, shutil, tempfile
from pathlib import Path
from unittest.mock import patch
import vault, json

class Example(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)
        for d in (*vault.AREAS,'evidence'):
            shutil.copytree(vault.ROOT/d,root/d)
        shutil.copy(vault.ROOT/'home.md',root)
        self.item=sweep.compose(json.loads(vault.get('examples/inbox/mail.json'))[0],'mail')
        mock=patch.object(vault,'ROOT',root)
        mock.start()
        self.addCleanup(mock.stop)
    def test_pages(self):
        self.assertGreaterEqual(vault.check(),21)
    def test_preview(self):
        if (vault.ROOT/'evidence/confirmation.md').exists():
            self.skipTest('Demo already applied')
        changes,_,token=vault.preview(self.item)
        self.assertEqual(len(changes),3)
        self.assertFalse((vault.ROOT/'evidence/confirmation.md').exists())
        p='work/handover.md'
        vault.save(p,vault.get(p)+'\nExtra context\n')
        self.assertNotEqual(token,vault.preview(self.item)[2])
        for path,data in changes.items():
            vault.save(path,data)
        self.assertIn('2026-12-15',vault.get(p))
        with self.assertRaises(ValueError):
            vault.plan(self.item)
    def test_path(self):
        with self.assertRaises(ValueError):
            vault.plan(dict(self.item,target='../other.md'))
    def test_stale(self):
        with self.assertRaises(ValueError):
            vault.plan(dict(self.item,expected_updated='2025-01-01'))
    def test_broken_link(self):
        with self.assertRaises(ValueError):
            vault.check(changes={'home.md':'[missing](bad.md)'})
