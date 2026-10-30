"""Shared-provenance public-source and key factory, with in-memory inputs.

This follows the frozen 525 source/key factory. It is not independent source
validation and does not locate or open books, historical evaluators, or input
packets. A caller must pass manifest-authorized books and a sealed input batch.
"""
import random, sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'language_prior_rung_c_n7_exhaustive_20261030'))
from source_bounds import old,openings

def regenerate(tag,language,p,books):
    r=random.Random(tag)
    ids=sorted(int(k) for k,v in books.items() if v['language']==language)
    if not ids:raise ValueError('no authorized books for language')
    book_id=r.choice(ids);book=books[str(book_id)]['tokens'];key=old.make_key(p,r);op=openings(p)
    def window(n):
        start=r.randrange(len(book)-n+1);return book[start:start+n]
    for attempt in range(10000):
        base=window(max(p['lengths']));text=[base[:n] for n in p['lengths']]
        for t,group,children in p['forks']:
            vals=r.sample(range(3),len(children))
            for child,v in zip(children,vals):
                for b in child:text[b][t]=v
        for b in range(9):
            for t in range(op[b]+1,len(text[b])):
                if r.random()<.12:
                    v=r.randrange(2);text[b][t]=v+(v>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']);motif=window(m)
        for b,off in zip((1,2),p['motif_offsets']):
            start=r.randint(op[b]+1,len(text[b])-m-off)
            for q in (start,start+off):text[b][q:q+m]=motif
        for t,group,children in p['forks']:
            child=r.randrange(len(children));v=window(1)
            for b in children[child]:text[b][t+1:t+2]=v
        if old.tree(text)==p['prefix']:
            ct=old.encode(key,text)
            if old.decode(key,ct)!=text:raise AssertionError('factory physical round trip')
            return {'key':key,'plaintext':text,'ciphertext':ct,'book':book_id,'attempts':attempt+1}
    raise RuntimeError('factory source rejection cap')
