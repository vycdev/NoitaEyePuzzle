"""Fresh later-half law, common-count law and legal controls for graph networks."""
from transfer import *
def generate(lang):
    start=time.perf_counter()
    first,b=halves(lang)
    panels=matched.bins(b)
    acceptance=[sum(m.values())/b.starts for w,d,m in panels]
    with (TMP/(lang+'Net.bin')).open('wb') as f:
        for mode in ('net','common'):
            for i in range(2048):
                r=rng(lang+mode,i)
                if mode=='net':
                    _,seq=b.draw(r)
                else:
                    a,_,seq=matched.draw(b,panels,r)
                    rand=[]
                    for w,v in zip(seq[0],b.windows('R',a)):
                        x=list(v)
                        pool=[c for c in w if c.isdigit()]
                        for j,c in zip(r.sample(range(len(v)),len(pool)),pool):x[j]=c
                        rand.append(''.join(x))
                    seq.append(rand)
                    for triple in zip(*seq):
                        assert len({sum(c.isdigit() for c in y) for y in triple})==1
                key,packets=s.encode(b,r,seq)
                twin,_=matched.twin(packets[0],set(key['reserved']),rng(lang+mode+'T',i))
                packets.append(twin)
                if mode=='net':packets.append(shuffle(packets[0],rng(lang+'netN',i)))
                types=[28]*83
                for j,x in enumerate(key['order'][7:]):
                    types[x]=b.letters.index(key['letters'][j%len(b.letters)])
                for p in packets:
                    f.write(bytes(types))
                    f.write(bytes(sum(p,[])))
    return dict(overlap=acceptance,seconds=time.perf_counter()-start)
if __name__=='__main__':
    out={lang:generate(lang) for lang in s.BOOK}
    (OUT/'netdata.json').write_text(json.dumps(out)+'\n')
