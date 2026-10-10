"""A49: literal numeric combinations of four corresponding east/west streams."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import time

from tier1_themes import model

OPS = {
    'east_minus_west_mod83': lambda a, b: (a-b) % 83,
    'west_minus_east_mod83': lambda a, b: (b-a) % 83,
    'sum_mod83': lambda a, b: (a+b) % 83,
    'absolute_difference': lambda a, b: abs(a-b),
    'xor_literal': lambda a, b: a ^ b,
}
ALLOWED = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'


def transformed(pairs, permutation, op, offset):
    return [chr(op(permutation[a], permutation[b])+offset).upper() for a, b in pairs]


def evaluate(pairs, permutation, models):
    winner = None
    for op_name, op in OPS.items():
        for offset in (32, 65):
            tokens = [transformed(sequence, permutation, op, offset) for sequence in pairs]
            # Tokens that uppercase to multiple characters still represent one
            # literal label slot and receive the invalid floor, never expansion.
            for reverse in (False, True):
                edges = Counter(pair for sequence in tokens
                                for pair in zip(sequence[1:], sequence)
                                ) if reverse else Counter(pair for sequence in tokens
                                                        for pair in zip(sequence, sequence[1:]))
                denominator = sum(edges.values())
                for language, (scores, floor) in models.items():
                    value = sum(n*scores.get(edge, floor) for edge, n in edges.items())/denominator
                    if winner is None or value > winner['score']:
                        winner = dict(score=value, operation=op_name, ascii_offset=offset,
                                      reverse=reverse, corpus=language)
    return winner


def receipt(path):
    data = path.read_bytes()
    return dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=202610100049)
    args = ap.parse_args()
    start = time.monotonic()
    root = Path(__file__).resolve().parents[1]
    inputs = ['data/derived/messages.json',
              'data/reference_texts/kalevala_english_pg5186.txt',
              'data/reference_texts/kalevala_finnish_pg7000.txt',
              'scripts/tier1_themes.py', 'notes/IDEAS.md', 'data/research-map.json']
    packets = json.loads((root/inputs[0]).read_text(encoding='utf8'))['messages']
    assert receipt(root/inputs[0])['sha256'] == 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    pairs, coverage = [], []
    for n in range(1, 5):
        east, west = packets[f'east{n}']['values'][16:], packets[f'west{n}']['values'][16:]
        paired = list(zip(east, west))
        pairs.append(paired)
        coverage.append(dict(pair=f'E{n}/W{n}', aligned_labels=len(paired),
                             equal_labels=sum(a == b for a, b in paired),
                             east_unpaired_UNKNOWN=len(east)-len(paired),
                             west_unpaired_UNKNOWN=len(west)-len(paired)))
    models = {language: model(root/path) for language, path in
              zip(['English', 'Finnish'], inputs[1:3])}
    fixture_pairs = [(2, 1), (1, 2), (82, 0)]
    assert transformed(fixture_pairs, list(range(83)), OPS['east_minus_west_mod83'], 32) == ['!', 'R', 'R']
    assert transformed([(82, 63)], list(range(83)), OPS['xor_literal'], 32) == ['\u008d']
    # A literal two-pair reversal swaps the bigram endpoints, with no reversal
    # of characters inside a token and no edge crossing a message boundary.
    assert list(zip(['A', 'B'][1:], ['A', 'B'])) == [('B', 'A')]
    actual = evaluate(pairs, list(range(83)), models)
    rng = random.Random(args.seed)
    nulls = []
    for _ in range(args.nulls):
        p = list(range(83))
        rng.shuffle(p)
        nulls.append(evaluate(pairs, p, models)['score'])
    exceed = sum(value >= actual['score'] for value in nulls)
    pvalue = (exceed+1)/(args.nulls+1)
    selected = [transformed(sequence, list(range(83)), OPS[actual['operation']], actual['ascii_offset'])
                for sequence in pairs]
    if actual['reverse']:
        selected = [sequence[::-1] for sequence in selected]
    counts = Counter(c for sequence in selected for c in sequence)
    output = root/'results/tier1_paired_numeric_20261010'
    output.mkdir(parents=True, exist_ok=True)
    generated = output/'generated'
    generated.mkdir(exist_ok=True)
    bulk = generated/'NULL.json'
    bulk.write_text(json.dumps(nulls, indent=2)+'\n', encoding='utf8', newline='\n')
    result = dict(screen='A49', tier=1, date='2026-10-10',
                  status='SIGNAL' if pvalue <= .01 else 'NOTHING',
                  hypothesis='Four matching east/west streams are complementary numeric parts of text.',
                  expected='A fixed literal combination produces language across pairs beyond relabeling.',
                  duplicate_check='A28 raster overlays do not test numeric text; named ledger/map has no identical fixed paired ASCII menu.',
                  framing='Pair E1/W1 through E4/W4 by index after16 labels; shorter body fixes the overlap; retain equal slots. E5 has no W5.',
                  menu='5 operations x2 ASCII origins x2 stream directions x2 fixed corpus models=40 cases.',
                  operations=list(OPS), observed=actual, coverage=coverage,
                  aligned_labels=sum(len(sequence) for sequence in pairs),
                  bigram_edges=sum(len(sequence)-1 for sequence in pairs),
                  valid_alphabet_tokens=sum(n for c, n in counts.items() if c in ALLOWED),
                  invalid_tokens=sum(n for c, n in counts.items() if c not in ALLOWED),
                  previews=[''.join(sequence[:100]) for sequence in selected],
                  statistic='Unchanged S07 mean smoothed corpus joint-bigram log probability, with invalid pairs receiving the same fixed corpus floor.',
                  null=dict(trials=args.nulls, seed=args.seed, exceedances=exceed,
                            add_one_p=pvalue, minimum=min(nulls), maximum=max(nulls), mean=sum(nulls)/len(nulls),
                            policy='One common random0..82 bijection for all nine original messages before the exact same complete40-case menu; pair equality/shared starts/lengths/adjacent inequality preserved.'),
                  limits=['Pairing and operators are creative interpretations, not source-authored instructions.',
                          'Range0..82 after modular operations is imposed, not evidence of an encoder.',
                          'Unpaired tails are explicitly UNKNOWN metadata; no alignment/phase tuning or reconstruction.',
                          'No plaintext-difference, reused-pad or general pair-cipher exclusion follows.',
                          'Fixed bigram corpora are coarse heuristics; all nine inputs exposed; no holdout/review/freeze/key fit.'],
                  sanity_checks='Literal directed-difference, high-XOR and reversed-edge fixtures passed.',
                  elapsed_seconds=time.monotonic()-start,
                  generated=dict(path=str(bulk.relative_to(root)), **receipt(bulk)),
                  regenerate=f'python scripts/tier1_paired_numeric.py --nulls {args.nulls} --seed {args.seed}')
    (output/'RESULT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8', newline='\n')
    manifest = dict(screen='A49', owned_paths=['scripts/tier1_paired_numeric.py', 'results/tier1_paired_numeric_20261010/**'],
                    inputs=[dict(path=path, **receipt(root/path)) for path in inputs],
                    script_sha256=receipt(Path(__file__))['sha256'], dependencies='Python3 standard library; guarded project S07 model definitions.',
                    generated=result['generated'], regenerate=result['regenerate'])
    (output/'INPUTS.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf8', newline='\n')
    print(json.dumps({k:result[k] for k in ['screen', 'status', 'observed', 'null', 'elapsed_seconds']}))


if __name__ == '__main__':
    main()
