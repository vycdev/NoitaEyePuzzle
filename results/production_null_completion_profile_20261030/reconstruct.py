"""Standalone empty reconstruction; no original generated files required."""
import argparse
import json
import time
from common import ROOT, empty, load, manifest, dump, sequential_environment, utc, verify_sources

sequential_environment()
import development
import pipeline


def reconstruct(tag, development_only=False):
    verify_sources()
    base = empty(tag)
    started = time.monotonic()
    dump(base/'clock_start.json', dict(utc=utc(), elapsed_seconds=0, own_cap_seconds=14400, delivery_reserve_seconds=1200))
    results = {}
    records = [('development', load(ROOT/'DEVELOPMENT.json'))] if development_only else [
        ('main', load(ROOT/'MAIN.json')), ('pilot', load(ROOT/'PILOT.json')),
        ('development', load(ROOT/'DEVELOPMENT.json'))]
    for name, record in records:
        assert time.monotonic()-started < 13200, 'standalone four-hour cap with delivery reserve'
        dump(base/('clock_before_'+name+'.json'), dict(utc=utc(), elapsed_seconds=time.monotonic()-started))
        dest = base/name
        dest.mkdir()
        if name == 'development':
            development.run(dest)
        else:
            pipeline.run_study(dest, record['trials_per_cell'], name == 'pilot')
        actual, expected = manifest(dest), record['products']
        bad = sorted(k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k))
        results[name] = dict(files=len(actual), differences=bad, utc=utc())
        dump(base/'checkpoint.json', results)
        assert not bad, (name, bad)
    result = dict(comparisons=results, files=sum(r['files'] for r in results.values()),
                  seconds=time.monotonic()-started, differences=0, frozen_sources_rechecked=True)
    dump(base/'REBUILD.json', result)
    print(json.dumps(result, sort_keys=True))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('--development-only', action='store_true')
    args = parser.parse_args()
    reconstruct(args.tag, args.development_only)
