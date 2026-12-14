"""Generate independent inputs from CSV, jump-ahead states, and a word tokenizer."""
from inputs import ROOT,TMP,OUT,save,sha,SEED
import csv
import json
import random
import subprocess
import time
import unicodedata
import os


def build(file):
    TMP.mkdir(exist_ok=True,parents=True)
    env = dict(os.environ, TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'clang'))
    source = ROOT/'scripts/work/W714'/f'{file}.cpp'
    exe = TMP/file
    subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-O3',source,'-o',exe],
                   env=env,check=True)
    return exe


def prepare():
    info = json.loads((OUT/'inputs.json').read_text())
    for lang,name in [('EN','english_pg5186'),('FI','finnish_pg7000')]:
        chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang=='FI' else '')+' '
        path = ROOT/'data/reference_texts'/f'kalevala_{name}.txt'
        text = unicodedata.normalize('NFC',path.read_text().upper())
        words = ''.join(c if c in chars else ' ' for c in text).split()
        norm = ' '.join(words)
        assert info[lang]['normalized_sha']==sha(norm.encode())
        (TMP/lang).write_bytes(bytes(chars.index(c) for c in norm))
    data = {}
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for r in csv.DictReader(f):
            v = data.setdefault(r['message'],[])
            a,b,c = map(int,r['digits_base5'])
            assert int(r['index'])==len(v)
            v.append((5*a+b)*5+c)
    ids = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    assert [data[i][1:3] for i in ids]==[[66,5]]*9
    for i,j,n in [(0,2,24),(6,8,20)]:
        assert data[ids[i]][1:n+1]==data[ids[i+1]][1:n+1]==data[ids[j]][1:n+1]
    (TMP/'wire').write_bytes(bytes(data['east1'][:67]+data['east4'][:67]))
    p,s,g = 2147483647,234899046,16807
    states = [s*pow(g,i,p)%p for i in range(1,246)]
    deal = json.loads((ROOT/'results/work/W671/deck.json').read_text())
    draws = [round(i*x/p) for i,x in zip(range(82,0,-1),states)]
    inclusive = [(i+1)*x//p for i,x in zip(range(82,0,-1),states)]
    alt = list(range(83))
    for k,j in enumerate(inclusive):
        i = 82-k
        alt[j],alt[i] = alt[i],alt[j]
    assert deal['i']=='82 down to 1' and deal['match']
    assert draws==deal['j'] and states[:82]==deal['raw_draws']
    assert inclusive==deal['random_inclusive_j'] and alt[-9:]==deal['inclusive_tail']
    assert [k+1 for k,(u,v) in enumerate(zip(draws,inclusive)) if u!=v]==deal['differing_draw_numbers']
    assert [data[k][0] for k in ids]==deal['c0_by_id']
    rng = random.Random(SEED)
    decks = bytearray()
    with (TMP/'audit.in').open('wb') as f:
        for rep in range(200):
            order = list(range(74))
            if rep:
                rng.shuffle(order)
            for tag,n in [('D9',9),('D',82),('D1',83)]:
                x = list(range(83))
                for k in range(min(n,82)):
                    i,j = 82-k,draws[k]
                    x[j],x[i] = x[i],x[j]
                assert x[-9:]==deal['c0_by_id']
                free = [x[i] for i in order if x[i] not in (5,66)]
                y = iter(free)
                b = [v if i>=74 or v in (5,66) else next(y) for i,v in enumerate(x)]
                for mode in 'gs':
                    rows = []
                    for h in (n,n+81):
                        q = list(range(83))
                        for i in range(82,1,-1):
                            j = 1+round((i-1)*states[h+82-i]/p)
                            q[i],q[j] = q[j],q[i]
                        rows += q if mode=='g' else sorted(range(83),key=q.__getitem__)
                    for frame in (1,3):
                        d = b[:]
                        if frame==3:
                            d[d.index(5)] = d[0]
                            d[0] = 5
                        decks.extend(d)
                        if rep==0:
                            assert sha(bytes(d+rows))==info['decks_moves'][f'{tag}-{mode}-{frame}']
                        f.write(bytes(d+rows))
    assert sha(decks)==json.loads((OUT/'restricted.json').read_text())['deck_sequence']
    return {f:[(TMP/f).stat().st_size,sha((TMP/f).read_bytes())] for f in ('EN','FI','wire','audit.in')}


if __name__=='__main__':
    exe = build('audit')
    start = time.perf_counter()
    files = prepare()
    r = subprocess.check_output([exe],cwd=TMP,text=True)
    print(r)
    save('audit',dict(files=files,summary=r.splitlines(),seconds=time.perf_counter()-start))
