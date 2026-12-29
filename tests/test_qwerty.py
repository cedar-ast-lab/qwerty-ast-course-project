import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from qwerty import analyze_text, scan


class AnalyzerTests(unittest.TestCase):
    def rules(self, text, **kwargs):
        return [f.rule for f in analyze_text(text, **kwargs).findings]

    def test_bare_except(self):
        self.assertEqual(self.rules('try: pass\nexcept: pass'), ['Q001'])

    def test_specific_except(self):
        self.assertEqual(self.rules('try: pass\nexcept ValueError: pass'), [])

    def test_defaults(self):
        self.assertEqual(self.rules('def f(a=[], *, b={}): pass'), ['Q002', 'Q002'])

    def test_immutable(self):
        self.assertEqual(self.rules('def f(a=None,b=()): pass'), [])

    def test_async(self):
        self.assertEqual(self.rules('async def f(a=[]): pass'), ['Q002'])

    def test_threshold_boundary(self):
        self.assertEqual(self.rules('def f():\n pass', max_lines=2), [])
        self.assertEqual(self.rules('def f():\n pass', max_lines=1), ['Q003'])

    def test_boolean_complexity(self):
        v = analyze_text('def f(a,b,c):\n if a and b or c: return 1')
        self.assertEqual(v.functions[0]['complexity'], 4)

    def test_nested_scope(self):
        v = analyze_text('def outer():\n def inner(x):\n  if x: return 1\n return inner')
        self.assertEqual([f['complexity'] for f in v.functions], [1, 2])

    def test_comprehension(self):
        v = analyze_text('def f(xs):\n return [x for x in xs if x]')
        self.assertEqual(v.functions[0]['complexity'], 3)

    def test_match(self):
        v = analyze_text('def f(x):\n match x:\n  case 1: pass\n  case _: pass')
        self.assertEqual(v.functions[0]['complexity'], 2)

    def test_complexity_boundary(self):
        self.assertEqual(self.rules('def f(x):\n if x: pass', max_complexity=2), [])
        self.assertEqual(self.rules('def f(x):\n if x: pass', max_complexity=1), ['Q004'])

    def test_comments_strings(self):
        self.assertEqual(self.rules('# except:\ns="def f(x=[]):"'), [])

    def test_errors_and_exclusions(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p/'bad.py').write_text('def :', encoding='utf-8')
            (p/'ok.py').write_text('x=1', encoding='utf-8')
            (p/'.venv').mkdir()
            (p/'.venv'/'skip.py').write_text('def :', encoding='utf-8')
            result = scan(p)
            self.assertEqual(result['summary'], {'files': 1, 'functions': 0, 'findings': 0, 'errors': 1})

    def test_encoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'latin.py'
            p.write_bytes(b'# coding: latin-1\ns="\xe9"\n')
            self.assertEqual(scan(p)['summary']['files'], 1)

    def test_never_executes(self):
        self.assertEqual(self.rules('raise RuntimeError("must not execute")'), [])

    def test_cli_exit_codes(self):
        for name, code in [('before.py', 1), ('after.py', 0)]:
            proc = subprocess.run([sys.executable, 'qwerty.py', 'examples/'+name,
                                   '--fail-on-findings'], capture_output=True, text=True)
            self.assertEqual(proc.returncode, code)
            json.loads(proc.stdout)

    def test_missing_input(self):
        with self.assertRaises(ValueError):
            scan('does-not-exist-1234')


if __name__ == '__main__':
    unittest.main()
