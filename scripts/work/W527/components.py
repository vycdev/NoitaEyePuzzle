"""Role constraints, minimum deletions and tag occupancy tests."""
from anywhere import windows
from main import *
from functools import lru_cache

def deficiency(edges):
    @lru_cache(None)
    def cover(es):
        if not es:return 0
        u,v=es[0]
        return 1+min(cover(tuple(e for e in es if x not in e)) for x in {u,v})
    return cover(tuple(sorted(set(edges))))

def language(rows,sig):
    z=Counter()
    hist=Counter()
    for r,w,t in windows(rows,28):
        z['window']+=1
        mask=[x<0 for x in t]
        if len(set(zip(sig,mask)))!=len(set(sig)):continue
        z['consistent']+=1
        if not forecasts([(-v-1 if b else v+1) for v,b in zip(sig,mask)]):continue
        z['role']+=1
        word=[]
        j=-1
        for b in mask:
            j+=not b
            word.append(j)
        conflicts=[(i,j) for i in range(28) for j in range(i+1,28)
                   if (sig[i]==sig[j])!=(t[i]==t[j])]
        assert all(mask[i]==mask[j] for i,j in conflicts)
        z['suffix_exact']+=all(not mask[i] for i,j in conflicts)
        z['stem_exact']+=all(mask[i] for i,j in conflicts)
        z['both']+=not conflicts
        a=deficiency([(word[i],word[j]) for i,j in conflicts])
        b=deficiency(conflicts)
        hist[f'{a},{b}']+=1
    return dict(counts=z,word_token_distance=hist)

def whole(rows,bodies):
    result={}
    for label,b in bodies.items():
        masks={sum(1<<j for j,y in enumerate(b) if y==x) for x in set(b)}
        c=Counter()
        for r,w,t in windows(rows,len(b)):
            tags=defaultdict(int)
            for i,x in enumerate(t):
                if x<0:tags[x]|=1<<i
            c['windows']+=1
            if -12 not in tags:c['absent']+=1
            elif tags[-12] in masks:c['N_exact']+=1
            if all(x in masks for x in tags.values()):c['all_exact']+=1
        result[label]=c
    return result

def run():
    start=time.monotonic()
    ids={}
    rows=[[(ids.setdefault(a,len(ids)+1),b) for a,b in row] for row in source()]
    bodies,A=screen.inputs()
    res=dict(local=language(rows,A[2]['core_signature']),whole=whole(rows,bodies))
    res['seconds']=time.monotonic()-start
    print(res)
    (out/'components.json').write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':run()
