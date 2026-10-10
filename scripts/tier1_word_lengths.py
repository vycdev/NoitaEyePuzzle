"""Tier1 centre-as-word-separator screen; fixed word-length distributions."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import math
import random
import re
from tier1_music import streams


def score(messages, relabel, models):
    best = None
    for framing in ['rows', 'messages']:
        lengths = []
        for name, m in messages.items():
            pieces = streams({name: m}, relabel)['physical_rows']
            frames = pieces if framing == 'rows' else [''.join(pieces)]
            lengths.extend(min(len(token), 25) for s in frames
                           for token in s.split('0') if token)
        counts = Counter(lengths)
        for language, model in models.items():
            n = len(lengths)
            divergence = sum((c/n)*math.log((c/n)/model[k])
                             for k, c in counts.items())
            if best is None or -divergence > best['score']:
                best = dict(score=-divergence, language=language, framing=framing,
                            token_count=n, mean_capped_length=sum(lengths)/n,
                            capped_length_histogram=dict(sorted(counts.items())))
    return best


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=2026101004); args = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    message_file = root / 'data/derived/messages.json'
    messages = json.loads(message_file.read_text(encoding='utf8'))['messages']
    models, inputs = {}, {}
    for language, filename in [('English', 'kalevala_english_pg5186.txt'),
                               ('Finnish', 'kalevala_finnish_pg7000.txt')]:
        p = root / 'data/reference_texts' / filename
        words = re.findall(r'[^\W\d_]+', p.read_text(encoding='utf8'), flags=re.UNICODE)
        counts = Counter(min(len(w), 25) for w in words)
        models[language] = {k: (counts[k]+1)/(len(words)+25) for k in range(1, 26)}
        inputs[str(p.relative_to(root))] = dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                                              words=len(words))
    actual = score(messages, list(range(83)), models)
    rng = random.Random(args.seed); null = []
    for _ in range(args.nulls):
        relabel = list(range(83)); rng.shuffle(relabel)
        null.append(score(messages, relabel, models)['score'])
    exceed = sum(n >= actual['score'] for n in null); p = (exceed+1)/(len(null)+1)
    result = dict(idea='A04', tier=1, result='SIGNAL' if p <= .01 else 'NOTHING',
                  actual=actual, nulls=len(null), exceedances=exceed, p_add_one=p,
                  null_mean=sum(null)/len(null), seed=args.seed, settings=4,
                  input_sha256=hashlib.sha256(message_file.read_bytes()).hexdigest(),
                  corpora=inputs,
                  limits=['Centre0 only; no optimized delimiter assignment.',
                          'Four settings: row/message framing and two language corpora.',
                          'First16 canonical labels suppressed, all-nine inputs exposed.',
                          'Empty runs ignored, frame-end tokens retained, length>=25 pooled.',
                          'Lengths only, no word/letter/meaning recovery or language identification.'],
                  regenerate='python scripts/tier1_word_lengths.py --nulls 199 --seed 2026101004')
    pth = root / 'results/tier1_word_lengths_20261010/RESULT.json'
    pth.parent.mkdir(parents=True, exist_ok=True)
    with pth.open('x', encoding='utf8') as f:
        json.dump(result, f, indent=2); f.write('\n')
    print(json.dumps({k: result[k] for k in ['idea', 'result', 'exceedances','p_add_one']}))


if __name__ == '__main__':
    main()
