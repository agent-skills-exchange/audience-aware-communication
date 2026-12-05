"""Synthetic offline identity cases; no real directory or provider access."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('exact_directory', ROOT/'skills/people-aware-comms/scripts/exact_directory.py')
DIRECTORY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(DIRECTORY)


class DirectoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def record(self, name='one.md', text='PERSON: Example Person\nEMAIL: person@example.com\n'):
        (self.root/name).write_text(text)

    def lookup(self, email='person@example.com'):
        return DIRECTORY.lookup(self.root, email)

    def test_hit_casefold_and_unchanged(self):
        self.record()
        before = (self.root/'one.md').read_bytes()
        self.assertEqual(self.lookup('PERSON@EXAMPLE.COM')['status'], 'HIT')
        self.assertEqual((self.root/'one.md').read_bytes(), before)

    def test_miss_not_substring(self):
        self.record()
        self.assertEqual(self.lookup('otherperson@example.com')['status'], 'MISS')

    def test_alias_exact(self):
        self.record(text='PERSON: Example\nRELATED_EMAILS: first@example.com; person@example.com\n')
        self.assertEqual(self.lookup()['status'], 'HIT')

    def test_identity_key_label(self):
        self.record(text='PERSON: Example\nIDENTITY_KEYS: exact email person@example.com\n')
        self.assertEqual(self.lookup()['status'], 'HIT')

    def test_duplicate_same_name_is_ambiguous(self):
        self.record()
        self.record('two.md')
        self.assertEqual(self.lookup()['status'], 'AMBIGUOUS')

    def test_malformed_unrelated_record_fails(self):
        self.record()
        self.record('bad.md', 'PERSON: Other\nEMAIL: not an address\n')
        with self.assertRaises(ValueError):
            self.lookup()

    def test_duplicate_person_fails(self):
        self.record(text='PERSON: One\nPERSON: Two\n')
        with self.assertRaises(ValueError):
            self.lookup()

    def test_no_name_fallback_or_expansion(self):
        self.record(text='PERSON: person@example.com\n')
        self.assertEqual(self.lookup()['status'], 'MISS')
        (self.root/'other-room').mkdir()
        (self.root/'other-room/record.md').write_text('PERSON: Example\nEMAIL: person@example.com\n')
        self.assertEqual(self.lookup()['status'], 'MISS')

    def test_symlink_record_rejected(self):
        self.record()
        (self.root/'link.md').symlink_to(self.root/'one.md')
        with self.assertRaises(OSError):
            self.lookup()

    def test_symlink_root_rejected(self):
        (self.root/'link').symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(OSError):
            DIRECTORY.lookup(self.root/'link', 'person@example.com')

    def test_symlink_root_trailing_slash_rejected(self):
        (self.root/'link').symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(OSError):
            DIRECTORY.lookup(str(self.root/'link')+'/', 'person@example.com')

    def test_fifo_rejected_without_blocking(self):
        os.mkfifo(self.root/'pipe.md')
        with self.assertRaises(ValueError):
            self.lookup()

    def test_non_utf8_fails(self):
        (self.root/'bad.md').write_bytes(b'\xff')
        with self.assertRaises(UnicodeError):
            self.lookup()

    def test_missing_directory_is_error_not_miss(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = DIRECTORY.main(['--directory', str(self.root/'missing'), '--email', 'person@example.com'])
        self.assertEqual(result, 2)
        self.assertEqual(json.loads(output.getvalue())['status'], 'ERROR')

    def test_invalid_query_fails(self):
        with self.assertRaises(ValueError):
            self.lookup('person@example.com OR other@example.com')

    def test_cli_status_exit_codes(self):
        self.record()
        for email, expected in [('person@example.com', 0), ('other@example.com', 1)]:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(DIRECTORY.main(['--directory', str(self.root), '--email', email]), expected)
        self.record('two.md')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(DIRECTORY.main(['--directory', str(self.root), '--email', 'person@example.com']), 3)
