"""A42: literal atomic-number element-symbol codebooks, no chemical key fitting."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import time
import unicodedata

SYMBOLS = ('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn '
           'Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba '
           'La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi').split()
ALPHABET = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'


def weights(path):
    text = unicodedata.normalize('NFC', path.read_text(encoding='utf8')).upper()
    text = ' '.join(''.join(c if c in ALPHABET else ' ' for c in text).split())
    singles, pairs = Counter(text), Counter(zip(text, text[1:]))
    p = {c: (singles[c]+1)/(len(text)+len(ALPHABET)) for c in ALPHABET}
    denominator = len(text)-1+len(ALPHABET)**2
    w = {(a,b): math.log((pairs[a,b]+1)/denominator/p[a]/p[b]) for a in ALPHABET for b in ALPHABET}
    return w, dict(normalized_characters=len(text), normalized_sha256=hashlib.sha256(text.encode('utf8')).hexdigest())


def books():
    output = []
    for origin in ['zero_based_1_to_83', 'zero_space_1_to_82']:
        base = SYMBOLS if origin == 'zero_based_1_to_83' else [' ']+SYMBOLS[:82]
        for representation in ['symbol', 'first_letter', 'last_letter']:
            units = [s if representation == 'symbol' else s[0] if representation == 'first_letter' else s[-1] for s in base]
            output.append(dict(origin=origin, representation=representation, units=[s.upper() for s in units]))
    return output


def score(book, relabel, single_counts, edge_counts, w, reverse):
    units = [book['units'][v] for v in relabel]
    numerator = denominator = 0
    for v, n in single_counts.items():
        unit = units[v]
        numerator += n*sum(w[a,b] for a,b in zip(unit,unit[1:]))
        denominator += n*(len(unit)-1)
    for (a,b), n in edge_counts.items():
        if reverse:
            a,b = b,a
        numerator += n*w[units[a][-1],units[b][0]]
        denominator += n
    return numerator/denominator


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--nulls', type=int, default=199)
    ap.add_argument('--seed', type=int, default=202610100042)
    args = ap.parse_args()
    start = time.monotonic()
    assert len(SYMBOLS) == len(set(SYMBOLS)) == 83 and SYMBOLS[82] == 'Bi'
    root = Path(__file__).resolve().parents[1]
    inputs = ['data/derived/messages.json', 'data/reference_texts/kalevala_english_pg5186.txt', 'data/reference_texts/kalevala_finnish_pg7000.txt']
    packets = json.loads((root/inputs[0]).read_text(encoding='utf8'))['messages']
    bodies = [m['values'][16:] for m in packets.values()]
    singles = Counter(v for body in bodies for v in body)
    edges = Counter(pair for body in bodies for pair in zip(body,body[1:]))
    models, corpus_meta = {}, {}
    for language, path in zip(['English','Finnish'],inputs[1:]):
        models[language], corpus_meta[language] = weights(root/path)
    candidates = books()
    def maximum(relabel):
        winner = None
        for j, book in enumerate(candidates):
            for reverse in [False,True]:
                for language,w in models.items():
                    value = score(book,relabel,singles,edges,w,reverse)
                    if winner is None or value > winner['score']:
                        winner = dict(score=value, book_index=j, reverse=reverse, corpus=language)
        return winner
    actual = maximum(list(range(83)))
    # Compare the count-based scorer with literal concatenation on a tiny fixture.
    fixture = [0,12,26,82,0]
    for book in candidates:
        for reverse in [False,True]:
            sequence = fixture[::-1] if reverse else fixture
            text = ''.join(book['units'][v] for v in sequence)
            literal = sum(models['English'][a,b] for a,b in zip(text,text[1:]))/(len(text)-1)
            fast = score(book,list(range(83)),Counter(fixture),Counter(zip(fixture,fixture[1:])),models['English'],reverse)
            assert abs(literal-fast) < 1e-12
    rng = random.Random(args.seed)
    nulls = []
    for _ in range(args.nulls):
        p = list(range(83)); rng.shuffle(p)
        nulls.append(maximum(p)['score'])
    exceed = sum(v >= actual['score'] for v in nulls)
    p = (1+exceed)/(1+len(nulls))
    winner_book = candidates[actual['book_index']]
    preview = [''.join(winner_book['units'][v] for v in (body[::-1] if actual['reverse'] else body))[:140] for body in bodies[:3]]
    output = root/'results/tier1_elements_20261010'; output.mkdir(parents=True,exist_ok=True)
    generated = output/'generated'; generated.mkdir(exist_ok=True)
    bulk = generated/'NULL.json'; bulk.write_text(json.dumps(nulls,indent=2)+'\n',encoding='utf8',newline='\n')
    source = dict(url='https://iupac.org/wp-content/uploads/2022/07/IUPAC_Periodic_Table-04May22_CRA.pdf',
                  publisher='IUPAC', table_date='2022-05-04', accessed='2026-10-10',
                  scope='Atomic numbers/symbols1..83 transcribed; no atomic weights used. The table is a reference, not a Noita asset or a developer instruction.',
                  transcribed_symbols=SYMBOLS, transcription_sha256=hashlib.sha256(' '.join(SYMBOLS).encode('ascii')).hexdigest())
    result = dict(idea='A42',tier=1,date='2026-10-10',status='SIGNAL' if p <= .01 else 'NOTHING',
                  hypothesis='Alchemical themes suggest direct atomic-number element symbols.',
                  expected='Source-fixed symbol/first/last-letter concatenations give unusually strong language structure.',
                  duplicate_check='No periodic-table/atomic-number/bismuth/chemical-element codebook screen found in named IDEA/map; S04/S06 use game list and reaction records.',
                  source=source, framing='Canonical bodies, first16 labels omitted, no cross-message edges.',
                  menu='2 literal origins x3 representations x2 stream directions x2 corpus models=24 cases; no rotations, arbitrary element orders or fitted substitution.',
                  observed=actual|dict(book={k:v for k,v in winner_book.items() if k != 'units'}, preview=preview),
                  retained_labels=sum(singles.values()),corpus_meta=corpus_meta,
                  statistic='Mean smoothed corpus joint-bigram log-lift against corpus unigram product; includes within-symbol and between-symbol edges.',
                  null=dict(trials=args.nulls,seed=args.seed,exceedances=exceed,add_one_p=p,mean=sum(nulls)/len(nulls),maximum=max(nulls),
                            policy='One common uniform label0..82 permutation across all nine bodies; same entire24-case maximum every trial.'),
                  implementation_checks='12 count-based/literal concatenation comparisons passed, including reverse readings;83 unique source symbols.',
                  limits=['Selecting83 as the cutoff is an exploratory interpretation, not an authored selector or a claim that all83 elements are stable.',
                          'No chemical formula, reaction sequence, element-name text or alchemical-symbol ordering is tested.',
                          'Both source corpora and all nine messages are exposed; no holdout or independent review.'],
                  elapsed_seconds=time.monotonic()-start,
                  generated=dict(path=str(bulk.relative_to(root)),bytes=bulk.stat().st_size,sha256=hashlib.sha256(bulk.read_bytes()).hexdigest()),
                  regenerate=f'python scripts/tier1_elements.py --nulls {args.nulls} --seed {args.seed}')
    (output/'RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8',newline='\n')
    manifest = dict(idea='A42',owned_paths=['scripts/tier1_elements.py','results/tier1_elements_20261010/**'],
                    inputs=[dict(path=path,bytes=(root/path).stat().st_size,sha256=hashlib.sha256((root/path).read_bytes()).hexdigest()) for path in inputs],
                    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source=source,
                    dependencies='Python3 standard library only',generated=result['generated'],regenerate=result['regenerate'])
    (output/'INPUTS.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8',newline='\n')
    print(json.dumps(dict(idea='A42',status=result['status'],winner=actual,p=p,seconds=result['elapsed_seconds'])))


if __name__ == '__main__':
    main()
