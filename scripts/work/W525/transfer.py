"""Fresh disjoint-source transfer packets and semantic replay."""
from screen525 import *
import matched
TMP=Path('generated/work_W525')

def halves(lang):
    old=s.verse
    v=old(lang)
    for a,z in [(16,33),(33,50)]:
        try:
            s.verse=lambda lang:v[:16]+v[a:z]
            yield s.Book(lang)
        finally:
            s.verse=old

def generate(lang):
    start=time.perf_counter()
    first,last=halves(lang)
    assert first.letters==last.letters
    letters=first.letters
    vowels='AEIOU'+('YÄÖ' if lang=='FI' else '')
    check={}
    worst=tries=0
    with (TMP/(lang+'.bin')).open('wb') as f:
        f.write(bytes([int(c in vowels) for c in letters]+[0]*(28-len(letters))))
        for i in range(7168):
            b=first if i<5120 else last
            r=rng(lang+'transfer',i)
            info,seq=b.draw(r)
            tries=max(tries,info['attempt'])
            key,packets=s.encode(b,r,seq)
            types=[28]*83
            for j,x in enumerate(key['order'][7:]):
                types[x]=letters.index(key['letters'][j%len(letters)])
            if i>=5120:
                twin,t=matched.twin(packets[0],set(key['reserved']),rng(lang+'twin',i))
                worst=max(t,worst)
                packets.append(twin)
            for j,p in enumerate(packets):
                if i%128==0:
                    v=[[types[x] for x in row] for row in p]
                    if j<3:
                        assert v==[[28 if c.isdigit() else letters.index(c) for c in row] for row in seq[j]]
                    pairs=[]
                    for _,a in segments(v):
                        for k,x in enumerate(a):
                            if x==28:
                                pairs.append((a[k-1] if k else 29,a[k+1] if k+1<len(a) else 29))
                    check[f'{i}_{j}']=[features(p),sorted(30*x+y for x,y in pairs)]
                f.write(bytes(types))
                f.write(bytes(sum(p,[])))
            if i%1024==0:print(lang,i,time.perf_counter()-start,flush=True)
    (TMP/(lang+'Check.json')).write_text(json.dumps(check))
    return dict(letters=letters,max_tries=tries,max_twin=worst,seconds=time.perf_counter()-start)

if __name__=='__main__':
    (TMP/'mask.txt').write_text(''.join(f'{n} '+''.join('1' if j in a else '0' for j in range(n))+'\n' for n,a in zip(s.L,s.FREE)))
    out={lang:generate(lang) for lang in s.BOOK}
    (OUT/'transfer.json').write_text(json.dumps(out)+'\n')
