"""Look for G abstentions in legal but deliberately selected K openings."""
from draws import *
import time,math
from collections import defaultdict,Counter
from fractions import Fraction
from functools import lru_cache

start=time.process_time()
books,counts,replay=sources()
tables=running.tables_for(counts)
@lru_cache(None)
def products(triple,lang,power):
    n,f,c=replay[lang]
    vals=[]
    for h in range(29):
        q=bytes([h])+triple
        if max(q)>=n:vals.append((1,10**(9*power)))
        else:vals.append(((1+f[q])**power,(n+c[q[:3]])**power))
    return vals

def top(u,v,lang):
    best=0
    den=1
    heads=[]
    for h,((a,b),(c,d)) in enumerate(zip(products(u,lang,8),products(v,lang,1))):
        x,y=a*c,b*d
        delta=x*den-y*best
        if delta>0:best,den,heads=x,y,[]
        if delta>=0:heads.append(h)
    return heads

def evaluate(text,u,v,cache):
    for pair in running.PAIRS:
        w=emit(text,(*pair,text[0][0]))
        if samples.full(w):break
    else:return 'unsupported',None
    packet_shape(w)
    best=-math.inf
    winners=[]
    sets={}
    for lang in ['EN','FI']:
        size=running.PALETTES[lang]
        fixed=[running.term(q,size,tables[lang]) for b in text for q in zip(b[1:],b[2:],b[3:],b[4:])]
        scores=[math.fsum(fixed+[running.term((h,*b[1:4]),size,tables[lang]) for b in text])/1000 for h in range(29)]
        peak=max(scores)
        heads=[h for h,z in enumerate(scores) if z==peak]
        sets[lang]=[heads,top(u[1:],v[1:],lang)]
        if peak>best:best,winners=peak,[]
        if peak>=best:winners.extend(heads)
    h=text[0][0]
    winners=sorted(set(winners))
    kind='abstain' if len(winners)>1 else 'exact' if winners==[h] else 'wrong'
    if kind not in cache:
        out=running.solve(w,tables)
        audit.verify(w,out,replay)
        assert out['best']==best and out['winners']==[[*pair,r] for r in winners]
        cache[kind]=[list(u),list(v),pair,winners,sets]
    return kind,sets

def run(lang,band):
    windows=defaultdict(list)
    for r in band:
        t=books[lang][r]
        for s in range(len(t)-135):windows[t[s:s+4]].append((r,s))
    pool={}
    for u,items in sorted(windows.items()):
        selected=[]
        for r,s in items:
            if not selected or r!=selected[-1][0] or s>=selected[-1][1]+136:
                selected.append((r,s))
                if len(selected)==9:break
        if len(selected)>=8:pool[u]=selected
    def make(items):
        return [list(books[lang][r][s:s+n]) for (r,s),n in zip(items,LENGTHS)]
    cache={}
    counts=Counter()
    for u,positions in pool.items():
        if len(positions)<9:continue
        kind,sets=evaluate(make(positions),u,u,cache)
        counts[kind]+=1
        if sets:counts['disagree']+=any(a!=b for a,b in sets.values())
    if not counts['abstain']:
        for u,positions in pool.items():
            first=positions[:8]
            for v in sorted(windows):
                if v==u or u[0]!=v[0]:continue
                if counts['pairs']>=100000:break
                counts['pairs']+=1
                if not any(len(top(u[1:],v[1:],m))>1 for m in ['EN','FI']):continue
                candidates=[(r,s) for r,s in windows[v] if all(r!=q or abs(s-k)>=136 for q,k in first)]
                if not candidates:continue
                kind,sets=evaluate(make(first+[candidates[0]]),u,v,cache)
                counts['pair_'+kind]+=1
                if sets:counts['disagree']+=any(a!=b for a,b in sets.values())
                if kind=='abstain':break
            if counts['pair_abstain'] or counts['pairs']>=100000:break
    print(lang,band.start,counts,cache.get('abstain'),flush=True)
    return dict(counts=counts,examples=cache)

report=[run(l,band) for l in ['EN','FI'] for band in DEVELOPMENT]
write(OUT/'openings.json',dict(records=report,cpu=time.process_time()-start))
