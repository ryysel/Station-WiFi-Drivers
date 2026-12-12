"""Validate the source series without modifying any checkout. Python 3.9+, git."""
import argparse
import json
from pathlib import Path
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('trees', type=Path, help='Directory containing the six upstream Git repositories')
args = parser.parse_args()


def run(cwd, *cmd):
    return sp.check_output(['git', *cmd], cwd=cwd)


def check(name, base, extra=False):
    tree = args.trees / name
    series = [ROOT / 'patches' / (name + '.patch')]
    if extra:
        series.append(ROOT / 'patches/w1-mango-5.15.patch')
    with tempfile.TemporaryDirectory() as tmp:
        paths = {line[6:].decode('ascii') for patch in series
                 for line in patch.read_bytes().splitlines() if line.startswith(b'--- a/')}
        if not paths:
            raise ValueError(f'No input files in {name}')
        for path in paths:
            if Path(path).is_absolute() or '..' in Path(path).parts:
                raise ValueError(path)
            target = Path(tmp) / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(run(tree, 'show', base + ':' + path))
            mode = run(tree, 'ls-tree', base, path).split()[0]
            target.chmod(int(mode, 8) & 0o777)
        for patch in series:
            run(tmp, 'apply', '--whitespace=error', str(patch))
        print('OK', '+'.join(p.name for p in series), len(paths), 'files')


for line in (ROOT / 'refs.tsv').read_text().splitlines():
    name, repo, commit = line.split()
    check(name, commit)
    if name == 'w1':
        check(name, commit, extra=True)
profiles = json.loads((ROOT / 'profiles.json').read_text())
if len({p['ko'] for p in profiles}) != len(profiles):
    raise ValueError('Duplicate stock module in catalog')
print('Unique stock modules:', len(profiles))
