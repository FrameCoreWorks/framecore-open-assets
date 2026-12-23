#!/usr/bin/env python3
"""Maintainer check: one real search and one real download per active provider. Uses the network; not part of CI.

    python3 tools/live_check.py --host claude_code --model <actual-model> [--provider met --provider loc]

It asks each provider for its registry `smoke_query`, takes the lightest file of the first result, verifies it and
throws the files away. Review-gated results are tested with --technical-only. Expect refusals from cloud addresses.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PLUGIN = Path(__file__).resolve().parents[1] / 'plugins/framecore-open-assets'


def run(*args):
    done = subprocess.run([sys.executable, str(PLUGIN / 'scripts/runtime.py'), *map(str, args)], capture_output=True, text=True)
    return done.returncode, json.loads(done.stdout)


def check(name, row, args, root):
    category, base = row['smoke_category'], ['--state', root / 'state']
    who = ['--host', args.host, '--model', args.model]
    results = root / (name + '.json')
    code, out = run(*base, 'search', *who, '--provider', name, '--category', category, '--query', row['smoke_query'],
                    '--limit', 2, '--out', results)
    if code:
        return 'FAIL', f"search: {out['error']}: {out['message']}"
    items = out['payload']['items']
    if not items:
        return 'FAIL', 'search: no result for ' + row['smoke_query']
    variants = items[0]['variants']
    if not variants:
        return 'FAIL', 'search: first result offers no file'
    lightest = min(range(len(variants)), key=lambda n: int(variants[n].get('bytes') or 0) or n)
    technical = ['--technical-only'] if items[0]['rights_status'].startswith('review') else []
    code, out = run(*base, 'verify', *who, '--results', results, '--variant', lightest, *technical, '--out', root / (name + '.bin'))
    if code:
        return 'FAIL', f"verify: {out['error']}: {out['message']}"
    return 'PASS', f"{items[0]['title'][:50]} | {out['verification']['kind']} | {out['bytes']} bytes"


def main():
    registry = json.loads((PLUGIN / 'providers.json').read_text())
    active = {n: r for n, r in registry.items() if r['policy'] == 'documented'}
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--host', required=True); parser.add_argument('--model', required=True)
    parser.add_argument('--provider', action='append', choices=list(active))
    args = parser.parse_args()
    names = args.provider or list(active)
    with tempfile.TemporaryDirectory() as temp, ThreadPoolExecutor(6) as pool:
        rows = dict(zip(names, pool.map(lambda n: check(n, active[n], args, Path(temp)), names)))
    for name, (state, detail) in rows.items():
        print(f'{state}  {name:13} {detail}')
    failed = sum(state == 'FAIL' for state, _ in rows.values())
    print(f'{len(rows) - failed} of {len(rows)} providers delivered a verified file')
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
