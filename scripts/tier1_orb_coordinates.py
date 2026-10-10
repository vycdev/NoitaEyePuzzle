"""Source-fixed numeric pair from orb_plan, as consecutive base83/101/125 fields."""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import random
import re
from tier1_game_codebooks import DEFAULT_WAK, WAK_SHA, wak_index


def main():
    root = Path(__file__).resolve().parents[1]
    archive = Path(DEFAULT_WAK).read_bytes()
    assert hashlib.sha256(archive).hexdigest() == WAK_SHA
    member = 'data/scripts/biomes/orbrooms/orb_plan.txt'
    offset, size = wak_index(archive)[member]
    source = archive[offset:offset+size]
    pairs = re.findall(r'^\s*(\d{4,6})\s*,\s*(\d{4,6})\s*$',
                       source.decode('utf-8-sig'), flags=re.M)
    assert pairs == [('10479', '16048')]
    pair = tuple(map(int, pairs[0])); patterns = {}
    for base, swap, endian in product([83, 101, 125], [False, True], ['big','little']):
        fields = []
        for value in (pair[::-1] if swap else pair):
            digits = [value // base**2, (value // base) % base, value % base]
            if endian == 'little': digits.reverse()
            fields.extend(digits)
        if max(fields) < 83:
            patterns[f'base{base}/swap{swap}/{endian}'] = tuple(fields)
    message_file = root / 'data/derived/messages.json'
    messages = json.loads(message_file.read_text(encoding='utf8'))['messages']

    def score(relabel):
        grams = Counter(tuple(relabel[x] for x in m['values'][j:j+6])
                        for m in messages.values() for j in range(16,len(m['values'])-5))
        hits = {name: grams[v] for name,v in patterns.items()}
        return max(hits.values()), hits

    actual, hits = score(list(range(83)))
    rng = random.Random(2026101039); null = []
    for _ in range(199):
        relabel = list(range(83)); rng.shuffle(relabel)
        null.append(score(relabel)[0])
    exceed = sum(n >= actual for n in null); p=(exceed+1)/200
    result = dict(tier=1,idea='A39',result='SIGNAL' if actual>0 and p<=.01 else 'NOTHING',
                  pair=pair,actual_max=actual,exceedances=exceed,nulls=199,p_add_one=p,
                  null_mean=sum(null)/199,nominal_menu=12,
                  in_alphabet_patterns={k:list(v) for k,v in patterns.items()},
                  hits=hits,seed=2026101039,
                  inputs=dict(wak_sha256=WAK_SHA,asset=member,
                              asset_sha256=hashlib.sha256(source).hexdigest(),
                              message_sha256=hashlib.sha256(message_file.read_bytes()).hexdigest()),
                  limits=['The source pair is unexplained, not verified world coordinates.',
                          'Only adjacent unsigned three-label fields, not arbitrary instruction encoders.',
                          'Source .txt pair absent from S06 XML/Lua tuple extraction; new target source.',
                          'All-nine exposed; first16 labels excluded; no marker/header evidence.'],
                  regenerate='python scripts/tier1_orb_coordinates.py')
    out=root/'results/tier1_orb_coordinates_20261010/RESULT.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('x',encoding='utf8') as f:
        json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ['idea','result','actual_max','exceedances','p_add_one']}))


if __name__ == '__main__':
    main()
