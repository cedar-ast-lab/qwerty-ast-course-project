"""Reproduce all experiments using local Python standard-library sources."""
import hashlib
import json
import platform
import subprocess
import sys
import sysconfig
from pathlib import Path
from qwerty import scan


def main():
    out = Path('results')
    out.mkdir(exist_ok=True)
    tests = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v'],
                           capture_output=True, text=True)
    (out/'tests.txt').write_text(tests.stdout + tests.stderr, encoding='utf-8')
    if tests.returncode:
        raise SystemExit(tests.returncode)
    for name in ('before', 'after'):
        result = scan(Path('examples')/(name+'.py'))
        (out/(name+'.json')).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    result = scan('qwerty.py')
    (out/'self.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    root = Path(sysconfig.get_path('stdlib'))
    results = {}
    manifest = {'python': platform.python_version(), 'modules': {}}
    for name in ('ast', 'tokenize', 'pathlib', 'argparse', 'textwrap'):
        path = root/(name+'.py')
        manifest['modules'][name] = {'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                                    'source': 'CPython Lib/'+name+'.py'}
        results[name] = scan(path)
    (out/'stdlib.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({name: item['summary'] for name, item in results.items()}, indent=2))


if __name__ == '__main__':
    main()
