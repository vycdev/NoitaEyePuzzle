from join import *
from refine import audit
from capacity import pack
from functools import lru_cache

def mixed(call):
    count=0
    for pair in product(['A','AB','AAA','ABC','ABBA','ABBAC','AAAAAA'],repeat=2):
        words=extra(pair)
        for y in product(range(3),repeat=4):
            expected=set()
            for a,b,v in direct_layout(words,y):
                idx,d=domain(words,y,a,b,v)
                if all(pack(words[i],[d[x] for j,x in zip(idx,y) if j==i]) for i in set(idx)):
                    expected.add((a,b,v))
            found=set()
            st=call(words,y,lambda a,b,v:found.add((a,b,v)) or 0)
            assert st[0]==0 and st[2]==len(expected) and found==expected
            count+=1
    return count

def drive(name,call):
    start=perf_counter()
    count=mixed(call)
    ref=json.loads((OUT/'join.json').read_text())
    y=eyes()[1][4]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plants(call,lang,[extra(w) for w in vv])
        for d in (0,1):
            key=lang+str(d)
            for h,w in enumerate(vv,1):
                if not ref['rows'][key][h-1][0]:continue
                hits=[]
                def note(a,b,v):
                    hits.append((a,b,v))
                    return int(len(hits)>=1)
                r=call(extra(w[::-1] if d else w),y,note)
                rows[key+'-'+str(h)]=[r,hits]
                print(key,h,r,flush=True)
    save(name,dict(elapsed=perf_counter()-start,tiny=count,plants=24,rows=rows))

if __name__=='__main__':
    import join as base
    base.jlib=CDLL(str(TMP/'strong.dylib'))
    drive('strong',join)
