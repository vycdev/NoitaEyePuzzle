"""How much unchanged wording can be retained with fresh alphabets per word?"""
import json,time
from bisect import bisect_left
from screen import PH,OUT,data,tags,conflict,canon,prepare,NAMES,rng

def versions(w,t):
    x=tags(w,t)
    if t=='I':return {'I':x}
    return {'start':x,'vowel':[(w[0],True)]+x[1:],'other':[(w[0],False)]+x[1:]}

def place(w,t,p):
    return {k:[i+1 for i in range(len(p)-len(w)+1) if conflict(x,p[i:i+len(w)]) is None]
            for k,x in versions(w,t).items()}

def best(ws,hits,n):
    # DP for prefixes bounded by the current exclusive clock.
    dp=[(0,0)]*(n+2)
    for w in ws:
        prev=dp
        dp=prev.copy()
        for i in hits[w]:
            j=i+len(w)
            dp[j]=(max(prev[i][0]+1,dp[j][0]),max(prev[i][1]+len(w),dp[j][1]))
        for i in range(1,n+2):
            dp[i]=tuple(map(max,dp[i-1],dp[i]))
    optimal=[0,0]
    for mask in range(1<<len(ws)):
        a=1
        chars=count=0
        for k,w in enumerate(ws):
            if (mask>>k)&1:
                b=bisect_left(hits[w],a)
                if b==len(hits[w]):break
                a=hits[w][b]+len(w)
                chars+=len(w)
                count+=1
        else:optimal=[max(optimal[0],count),max(optimal[1],chars)]
    assert tuple(optimal)==dp[-1]
    return optimal

def main():
    start=time.perf_counter()
    h,seqs,ends=data()
    words=' '.join(PH).split()+['SALAISUU']
    for k in range(48):
        t='IV'[k%2]
        w=(['NOITA','ONKO','JO'] if t=='I' else words)[(k//2)%(3 if t=='I' else len(words))]
        g=rng('words',k)
        x=g.choice(list(versions(w,t).values()))
        u=g.sample([i for i in range(83) if i!=h],80)
        y=[u[i] for i in canon(x)]
        assert prepare.legal(y,h) and conflict(x,y) is None
        # A two-cell word of distinct letters cannot be damaged legally.
        # Test longer words for a controlled nonadjacent collision.
        if len(x)<3:x=tags('NOITA',t);y=[u[i] for i in canon(x)]
        for i in range(len(y)-2):
            z=y.copy()
            z[-1]=z[i]
            if z!=y and prepare.legal(z,h):break
        else:raise AssertionError
        assert conflict(x,z)
    out={}
    for t in 'VI':
        rows={}
        for name,p in zip(NAMES,seqs):
            d={w:place(w,t,p) for w in words}
            hits={w:sorted(set(sum(q.values(),[]))) for w,q in d.items()}
            rows[name]=dict(counts={w:{k:len(v) for k,v in q.items()} for w,q in d.items()},
                secret={w:hits[w] for w in words if 'SALAISUU' in w},unions={w:len(v) for w,v in hits.items()},
                AB=best(words[:-1],hits,len(p)),BA=best(' '.join(PH[::-1]).split(),hits,len(p)))
        out[t]=rows
        print(t,{w:sum(r['unions'][w] for r in rows.values()) for w in words})
        for o in ('AB','BA'):print(o,[r[o] for r in rows.values()])
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'words.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
