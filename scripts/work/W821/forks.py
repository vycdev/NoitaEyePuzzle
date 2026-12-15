"""Batch 47 return lengths for paired edited and unedited practice text."""
from collections import Counter
from statistics import median
from itertools import product
from time import process_time
from core import L, IDS, RULES, rng, keyed, prepare, encode, base, save, clock


def forks():
    out = {}
    for lang in ('EN27', 'FI30'):
        source = base.book(lang)
        cells = [L.Cell(i-(4 if lang=='EN27' else 0)) for i in IDS]
        menu = [(c,rule,keyed(c,word)) for word,c,rule in product(L.KEYS,cells,RULES)]
        assert all(c.lang==lang for c in cells)
        for length in range(1,5):
            r = rng('fork',lang,length)
            hist = {k:Counter() for k in ('saved','clear')+RULES}
            breaks = Counter()
            for i in range(2000):
                c,rule,pi = menu[i%len(menu)]
                s = r.randrange(len(source)-64+1)
                js = L.text_letters(c,source[s:s+64])
                changed = js.copy()
                for pos in range(20,20+length):
                    changed[pos] = (js[pos]+r.randrange(1,c.A))%c.A
                head = [base.C0[0],66,5][:c.frame]
                for kind,actual in [('saved',rule),('clear','ZV' if rule[1]=='V' else 'Z+')]:
                    a,b = [encode(c,head,c.A,pi,actual,x)[20+c.frame:] for x in (js,changed)]
                    assert a[0]!=b[0]
                    j = next((p for p in range(1,41) if a[p:p+4]==b[p:p+4]),40)
                    hist[kind][j] += 1
                    if kind=='saved':
                        hist[rule][j] += 1
                    if j<40 and a[j+4:]!=b[j+4:]:
                        breaks[kind] += 1
                    if kind=='clear':
                        # After the changed run the preceding letter is once again shared.
                        t = next((p for p in range(length,44) if a[p]==b[p]),44)
                        assert a[t:]==b[t:]
            out[lang+str(length)] = dict(
                again=dict(breaks),
                stats={k:dict(n=sum(h.values()),hist=dict(h),median=median(h.elements()),
                              fast=sum(h[p] for p in range(1,5)),censor=h[40]) for k,h in hist.items()})
    return out


if __name__ == '__main__':
    prepare()
    t = process_time()
    start = clock()
    data = forks()
    save('forks',dict(start=start,end=clock(),cpu=process_time()-t,data=data))
    print({k:[(v['stats'][j]['median'],v['stats'][j]['fast']) for j in ('saved','clear')]
           for k,v in data.items()})
