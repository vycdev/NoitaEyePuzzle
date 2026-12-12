"""Fresh paired local draws for the literal-transfer diagnostic."""
import hashlib
import json
import math
import time
from test_screen import Check, LANG, OUT, c, forks, layers, holm
from literal import coupled,verify


def tail(a,b):
    n = a+b
    h = min(a,b)
    count = sum(math.comb(n,i) for i in range(h+1))
    v = 1
    total = 1
    for i in range(1,h+1):
        v = v*(n-i+1)//i
        total += v
    assert total==count
    return min(1.,2*count/(1<<n))


def run(lang):
    check = Check(lang)
    tag = lang+'-20261203552-W552-pair-'
    texts,par = c.parameters(lang)
    cross = [[0,0],[0,0]]
    kept = 0
    h = hashlib.sha256()
    for i in range(10000):
        words,banks = c.design(c.rng(tag+'source',i),texts[14:],'scaled',par)
        r = c.rng(tag+'independent',i)
        a = [c.emit(r,w,b) for w,b in zip(words,banks)]
        b = coupled(c.rng(tag+'coupled',i),words,banks)
        assert verify(b,words,banks)==(forks(b)==36)
        u,v = b''.join(a),b''.join(b)
        h.update(u+v)
        if len(set(u))!=83 or len(set(v))!=83 or forks(b)!=36:
            continue
        def call(wires):
            return check.score(list(map(c.bins,wires)),list(map(layers,wires)),
                               c.features(wires)[0])['call']
        cross[call(a)][call(b)] += 1
        kept += 1
        if kept==4096:
            info = dict(attempts=i+1,cross=cross,tail=tail(cross[0][1],cross[1][0]),
                        sha256=h.hexdigest(),max_error=check.err)
            print(lang,info,flush=True)
            return info
    raise RuntimeError('pair cap')


def main():
    before = time.perf_counter()
    out = {lang:run(lang) for lang in LANG}
    out['holm'] = holm({k:v['tail'] for k,v in out.items()})
    out['seconds'] = time.perf_counter()-before
    (OUT/'paired.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
