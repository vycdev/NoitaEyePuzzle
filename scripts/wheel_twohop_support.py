"""Two-edge expansion bound for a hidden cyclic wheel with interval-contained steps."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def write_new(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')


def graph(rows):
    out = {label: set() for _, body in rows for label in body}
    locations = {}
    for name, body in rows:
        for i, (u, v) in enumerate(zip(body, body[1:])):
            if u == v:
                continue
            out[u].add(v)
            locations.setdefault((u, v), {'body': name, 'from_index': i, 'to_index': i + 1})
    return out, locations


def bound(rows):
    out, locations = graph(rows)
    witnesses = {}
    for u in sorted(out):
        via = {}
        for middle in sorted(out[u]):
            for target in sorted(out[middle]):
                via.setdefault(target, middle)
        witnesses[u] = via
    require(bool(witnesses), 'Empty input')
    anchor = min(witnesses, key=lambda u: (-len(witnesses[u]), u))
    count = len(witnesses[anchor])
    certificate = []
    for target, middle in sorted(witnesses[anchor].items()):
        certificate.append({'target': target, 'middle': middle,
                            'first_edge': dict(source=anchor, target=middle, **locations[anchor, middle]),
                            'second_edge': dict(source=middle, target=target, **locations[middle, target])})
    return {'loop_free_edges': len(locations), 'labels': len(out),
            'per_label_twohop_counts': {str(u): len(via) for u, via in witnesses.items()},
            'max_twohop_targets': count, 'anchor': anchor,
            'required_interval_width': (count + 2) // 2 if count else 0,
            'certificate': certificate}


def controls():
    # The two graph edges may come from different bodies; no boundary edge is added.
    rows = [['first', [0, 1]], ['second', [1, 2]], ['third', [8, 9]]]
    result = bound(rows)
    require(result['loop_free_edges'] == 3, 'Body boundaries must not be joined')
    require(result['anchor'] == 0 and result['max_twohop_targets'] == 1, 'Pooled graph composition failed')
    require(result['certificate'][0]['target'] == 2, 'Wrong composed endpoint')
    # Distinct intermediates reaching the same endpoint count only once; loops do not count.
    diamond = [['a', [0, 1, 3]], ['b', [0, 2, 3]], ['loop', [0, 0, 0]]]
    result2 = bound(diamond)
    require(result2['max_twohop_targets'] == 1 and result2['loop_free_edges'] == 4,
            'Duplicate endpoints or self-loops were counted')
    negative = [['a', [0, 1, 3]], ['b', [0, 1, 4]], ['c', [0, 2, 5]], ['d', [0, 2, 0]]]
    result3 = bound(negative)
    require(result3['max_twohop_targets'] == 4 and result3['required_interval_width'] == 3,
            'Width-two negative was not rejected')
    # Direct coordinate checks on every cyclic interval at small moduli.
    cases = []
    for m in range(3, 12):
        for k in range(1, m + 1):
            for offset in range(m):
                steps = {(offset + j) % m for j in range(k)} - {0}
                pairs = [[str(u * m + step), [u, (u + step) % m]]
                         for u in range(m) for step in sorted(steps)]
                if not pairs:
                    continue
                found = bound(pairs)
                literal_sums = {(a + b) % m for a in steps for b in steps}
                require(found['max_twohop_targets'] == len(literal_sums), 'Cayley support mismatch')
                require(len(literal_sums) <= min(m, 2 * k - 1), 'Interval theorem failed')
                cases.append({'modulus': m, 'width': k, 'offset': offset,
                              'twohop': len(literal_sums)})
    return {'status': 'PASS', 'scope': 'Synthetic graph extraction and all small interval Cayley graphs',
            'body_boundary_control': result, 'duplicate_and_loop_control': result2,
            'width_two_negative': result3, 'interval_cases': cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual'])
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--controls', type=Path)
    parser.add_argument('--review', type=Path)
    args = parser.parse_args()
    expected = None
    if args.mode == 'actual':
        require(args.controls is not None and args.review is not None, 'Controls and independent review required')
        match = re.search(r'^SHA256:\s*([0-9a-f]{64})\s*$', BRIEF.read_text(encoding='utf-8'), re.M)
        require(match is not None, 'Missing literal input digest')
        expected = match.group(1)
    args.output.mkdir(parents=True, exist_ok=False)
    source_sha = sha(Path(__file__).read_bytes())
    write_new(args.output / 'STARTED.json', {
        'mode': args.mode, 'started_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': source_sha, 'input_expected_sha256': expected,
        'model': 'One common bijection x to Z83. All nonzero edge differences in one cyclic interval of width k, allowing optional zero or a common nonzero scalar on all steps.',
        'menu': 'Exactly two loop-free directed graph edges; all 83 anchors; k=1..83 and all offsets via bound min(83,2k-1). No plaintext correspondence.',
        'criterion': 'r distinct two-hop endpoints require 2k-1>=r; retain all counts and first sorted maximum-anchor certificate.',
        'synthetic_menu': 'Body boundary, duplicate endpoint/loop, width2 negative, all widths/offsets for moduli3..11.',
        'controls': str(args.controls) if args.controls else None,
        'review': str(args.review) if args.review else None,
    })
    if args.mode == 'controls':
        result = controls()
    else:
        control_raw = args.controls.read_bytes()
        control = json.loads(control_raw)
        review_raw = args.review.read_bytes()
        review = json.loads(review_raw)
        require(control['status'] == 'PASS' and control['source_sha256'] == source_sha, 'Controls are not for this source')
        require(review['status'] == 'PASS' and review['producer_source_sha256'] == source_sha, 'Independent review mismatch')
        raw = INPUT.read_bytes()
        require(sha(raw) == expected, 'Input hash mismatch')
        rows = json.loads(raw)['body_rows']
        require(len(rows) == 8 and len({name for name, _ in rows}) == 8, 'Wrong body count or names')
        require(sum(len(body) for _, body in rows) == 914, 'Wrong event count')
        require(all(type(x) is int and 0 <= x < 83 for _, body in rows for x in body), 'Invalid labels')
        result = {'status': 'PASS', 'scope': 'Reused first eight bodies, markers omitted',
                  'input_sha256': expected, 'control_sha256': sha(control_raw), 'review_sha256': sha(review_raw),
                  **bound(rows),
                  'limits': 'Interval-contained nonzero steps only, with one common static injective coordinate map. This gives no key, plaintext, or arbitrary-step-set exclusion.'}
    result['source_sha256'] = source_sha
    write_new(args.output / 'result.json', result)
    write_new(args.output / 'COMPLETION.json', {
        'status': result['status'], 'source_sha256': source_sha,
        'result_sha256': sha((args.output / 'result.json').read_bytes()),
        'actual_input_access': args.mode == 'actual',
        'finished_utc': datetime.now(timezone.utc).isoformat(),
    })
    print(json.dumps({'status': result['status'], 'mode': args.mode,
                      'max_twohop_targets': result.get('max_twohop_targets'),
                      'required_interval_width': result.get('required_interval_width'),
                      'interval_cases': len(result.get('interval_cases', [])), 'source_sha256': source_sha}))


if __name__ == '__main__':
    main()
