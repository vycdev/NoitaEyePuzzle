"""A22 cheap screen: two matched bracket types; centre is a no-op."""
import argparse
import hashlib
from itertools import permutations
import json
from pathlib import Path
import random
from tier1_music import streams
from tier1_voxel import upper_ranks


def parse(sequence):
    stack = []
    for i, char in enumerate(sequence):
        if char in '([':
            stack.append(char)
        elif not stack or stack.pop() != {')': '(', ']': '['}[char]:
            return False, i/len(sequence)
    return not stack, 1.0


def score(messages, labels):
    best = {'complete_frame_fraction': -1.0, 'mean_valid_prefix_fraction': -1.0}
    settings = {}
    for frame, pieces in streams(messages, labels).items():
        for reverse in (False, True):
            for symbols in permutations('()[]'):
                # Exchanging the names of the bracket types changes nothing.
                if symbols.index('(') > symbols.index('['):
                    continue
                table = str.maketrans(dict(zip('01234', ('',)+symbols)))
                active = [s.translate(table)[::-1] if reverse else s.translate(table)
                          for s in pieces]
                active = [s for s in active if s]
                outcomes = [parse(s) for s in active]
                values = {'complete_frame_fraction': sum(x[0] for x in outcomes)/len(outcomes),
                          'mean_valid_prefix_fraction': sum(x[1] for x in outcomes)/len(outcomes)}
                for metric, value in values.items():
                    if value > best[metric]:
                        best[metric] = value
                        settings[metric] = {'frame': frame, 'reverse': reverse,
                                            'direction_symbols_1234': ''.join(symbols),
                                            'nonempty_frames': len(active),
                                            'complete_frames': sum(x[0] for x in outcomes)}
    return best, settings


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=202610100022)
    args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    source = root/'data/derived/messages.json'
    messages = json.loads(source.read_text(encoding='utf8'))['messages']
    actual, selected = score(messages, list(range(83)))
    rows = [actual]; rng = random.Random(args.seed)
    for _ in range(args.nulls):
        labels = list(range(83)); rng.shuffle(labels)
        row, _ = score(messages, labels); rows.append(row)
    ranks = {metric: upper_ranks(rows, metric) for metric in actual}
    minima = [min(column[i] for column in ranks.values()) for i in range(len(rows))]
    exceedances = sum(rank <= minima[0] for rank in minima[1:])
    p = (exceedances+1)/len(rows)
    owned = root/'results/tier1_brackets_20261010'; owned.mkdir(parents=True, exist_ok=True)
    gen = owned/'generated'; gen.mkdir(exist_ok=True)
    bulk = gen/'metric_rows.json'; bulk.write_text(json.dumps(rows)+'\n', encoding='utf8')
    paths = [source, root/'scripts/tier1_music.py', root/'scripts/tier1_voxel.py',
             root/'data/research-map.json', root/'notes/IDEAS.md']
    result = {'idea': 'A22', 'tier': 1, 'status': 'SIGNAL' if p <= .01 else 'NOTHING',
              'hypothesis': 'Eyes are literal balanced nested instructions with two bracket types.',
              'expected': 'Complete balanced frames or long valid prefixes exceed matched controls.',
              'duplicate_check': 'No bracket/Dyck/stack-language/balanced-parentheses node in the named map; A22 untested in ledger.',
              'menu': '12 bracket assignments (type-name swaps deduplicated) x2directions x2frames; two metric maxima pooled by symmetric minimum-rank calibration.',
              'framing': 'Canonical body digits or physical row fragments; header16 deleted, centre0 ignored, each frame begins/ends with empty stack.',
              'observed': actual, 'selected_settings': selected,
              'individual_add_one_menu_tails': {metric: ranks[metric][0]/len(rows) for metric in actual},
              'null': {'trials': args.nulls, 'seed': args.seed, 'policy': 'Common uniform permutation of all83labels; same transforms and entire48-setting menu.',
                       'exceedances': exceedances, 'combined_add_one_tail': p},
              'inputs': [{'path': str(path.relative_to(root)), 'size_bytes': path.stat().st_size,
                          'sha256': hashlib.sha256(path.read_bytes()).hexdigest()} for path in paths],
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'generated': {'path': str(bulk.relative_to(root)), 'size_bytes': bulk.stat().st_size,
                            'sha256': hashlib.sha256(bulk.read_bytes()).hexdigest()},
              'regeneration': f'python scripts/tier1_brackets.py --nulls {args.nulls} --seed {args.seed}',
              'limitations': ['Allnine exposed; no fresh validation.', 'Empty-frame/centre-only output is not counted as valid text.',
                              'Only literal Dyck grammar from an empty stack; other stack initialization, resets, opcodes or framing untested.']}
    (owned/'RESULT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    print(json.dumps({'idea': 'A22', 'status': result['status'], 'observed': actual, 'p': p}))


if __name__ == '__main__':
    main()
