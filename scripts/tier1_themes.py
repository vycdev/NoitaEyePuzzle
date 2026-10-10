"""Tier 1 S07: literal Horus-fraction and eye/i/I ASCII themes against relabels.

Exploratory screen only; no protocol freeze, cipher exclusion or recovery run.
python scripts/tier1_themes.py --nulls 199 --seed 2026101007
"""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_themes_20261010'
INPUTS = ['data/derived/messages.json', 'data/reference_texts/kalevala_english_pg5186.txt',
          'data/reference_texts/kalevala_finnish_pg7000.txt']


def receipt(path):
    data = path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def model(path):
    allowed = ' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'
    text = unicodedata.normalize('NFC', path.read_text('utf-8')).upper()
    text = ''.join(c if c in allowed else ' ' for c in text)
    text = ' '.join(text.split())
    counts = Counter(zip(text, text[1:]))
    total = sum(counts.values()) + len(allowed) ** 2
    scores = {(a, b): math.log((counts[a, b] + 1) / total) for a in allowed for b in allowed}
    floor = math.log(1 / total)
    return scores, floor


def candidates():
    # Horus numerators over64: six parts but only four directional eyes plus
    # centre0. Every injective selection of four powers is an exploratory twist;
    # no claim that this is an authored Noita mapping.
    books = []
    for weights in itertools.permutations([1, 2, 4, 8, 16, 32], 4):
        digits = (0,) + weights
        for offset in (0, 32):
            book = [chr(digits[v // 25] + digits[v // 5 % 5] + digits[v % 5] + offset).upper()
                    for v in range(83)]
            books.append({'theme': 'horus', 'weights': digits, 'ascii_offset': offset, 'book': book})
    for offset in (0, 32, ord('I'), ord('i')):
        books.append({'theme': 'eye_I_i', 'ascii_offset': offset,
                      'book': [chr(v + offset).upper() for v in range(83)]})
    return books


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--nulls', type=int, default=199)
    parser.add_argument('--seed', type=int, default=2026101007)
    args = parser.parse_args()
    start = time.monotonic()
    models = [model(ROOT / n) for n in INPUTS[1:]]
    packet = json.loads((ROOT / INPUTS[0]).read_text('utf-8'))
    messages = [m['values'][1:] for m in packet['messages'].values()]
    edges = Counter((a, b) for body in messages for a, b in zip(body, body[1:]))
    weighted = [(a, b, count) for (a, b), count in edges.items()]
    denominator = sum(edges.values())
    books = candidates()
    # Same candidate menu in observed and every null; retains all equality,
    # copied headers, marker-omitted lengths and no-adjacent-repeat structure.
    def best(permutation):
        winner = None
        for index, candidate in enumerate(books):
            book = candidate['book']
            transformed = [book[x] for x in permutation]
            for language, (scores, floor) in enumerate(models):
                value = sum(count * scores.get((transformed[a], transformed[b]), floor)
                            for a, b, count in weighted) / denominator
                if winner is None or value > winner[0]:
                    winner = (value, index, language)
        return winner
    observed = best(list(range(83)))
    rng = random.Random(args.seed)
    null = []
    for trial in range(args.nulls):
        p = list(range(83))
        rng.shuffle(p)
        null.append(best(p)[0])
        if (trial + 1) % 20 == 0:
            print(f'null {trial+1}/{args.nulls}', flush=True)
    exceed = sum(x >= observed[0] for x in null)
    p = (exceed + 1) / (len(null) + 1)
    chosen = books[observed[1]]
    actual_book = chosen['book']
    samples = [''.join(actual_book[v] for v in body) for body in messages]
    base = [chr(v + 32).upper() for v in range(83)]
    base_score = max(sum(count * scores.get((base[a], base[b]), floor) for a,b,count in weighted) / denominator
                     for scores, floor in models)
    status = 'SIGNAL' if p <= 0.01 and observed[0] > base_score else 'NOTHING'
    result = {'screen': 'S07', 'result': status, 'candidate_count': len(books), 'language_models': 2,
              'nulls': args.nulls, 'seed': args.seed, 'exceedances': exceed, 'p_add_one': p,
              'best_score': observed[0], 'base5_ascii32_score': base_score,
              'best_mapping': {k:v for k,v in chosen.items() if k != 'book'},
              'best_language': ['English Kalevala', 'Finnish Kalevala'][observed[2]],
              'seconds': time.monotonic() - start, 'edge_occurrences': denominator,
              'distinct_edges': len(edges), 'samples': [s[:90] for s in samples],
              'limits': ['A finite literal themed mapping menu, not all puns or fraction encoders.',
                         'Kalevala bigram ranking is a crude language heuristic; corpus choice is exploratory.',
                         'Six Horus fractions have no established map to the five Noita orientations.',
                         'Similarities in Kolmisilma face-part counts remain unverified lore, not a cipher rule.',
                         'All nine messages reused; no holdout, recovery, review or family exclusion.'],
              'inputs': {n:receipt(ROOT/n) for n in INPUTS},
              'regenerate': f'python scripts/tier1_themes.py --nulls {args.nulls} --seed {args.seed}'}
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / 'RESULT.json').open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        f.write('\n')
    print(json.dumps({k:result[k] for k in ['screen','result','best_score','base5_ascii32_score','exceedances','nulls','p_add_one','seconds']}),flush=True)


if __name__ == '__main__':
    main()
