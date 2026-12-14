"""Check the capacity bound by order statistics, then count joint histograms."""
from counts import capacities,domains,local,histograms,has_matching
from common import OUT,book,panels,BOOKS,decks,digest,write,time,json
from collections import Counter

def independent_hist(text,size):
    # Fresh explicit windows, no rolling state.
    return Counter(bytes(word.count(j) for j in range(size)) for word in
                   (text[i:i+64] for i in range(len(text)-63)))

def sorted_bound(hist,caps):
    peaks=sorted((max(caps[b:b+82]) for b in range(0,len(caps),82)),reverse=True)
    under={h:k for h,k in hist.items() if max(h)<=peaks[0]}
    kept={h:k for h,k in under.items() if all(r<=s for r,s in zip(sorted(h,reverse=True),peaks))}
    return kept,dict(under_max=sum(under.values()),kept=sum(kept.values()),distinct=len(kept))

def verify_matching(letters,fits):
    # Hall's condition. It suffices to check sets of demand categories
    # closed upwards in both coordinates, since the slot sets are nested.
    requested=Counter(x for x in letters if x!=(0,0))
    flags=list(requested)
    seen=set()
    for i in range(1,1<<len(flags)):
        selected=[(a,b) for j,(a,b) in enumerate(flags) if (i>>j)&1]
        closure=frozenset((r,s) for r,s in flags if any(r>=a and s>=b for a,b in selected))
        if closure in seen: continue
        seen.add(closure)
        union=set()
        for pair in closure: union.update(fits[pair])
        if sum(requested[z] for z in closure)>len(union): return False
    return True

def join(a,b,rows,l,r):
    raw=sum(a.values())*sum(b.values())
    assert raw<=2000000
    fits={(i,j):{t//82 for t,(x,y) in enumerate(zip(l,r)) if x>=i and y>=j}
          for i in range(len(rows)) for j in range(len(rows[0]))}
    assert all(sum(1<<u for u in group)==rows[i][j] for (i,j),group in fits.items())
    # Group right histograms by support thresholds and reject unsupported
    # shared counts before trying an initial-slot matching.
    ids=list(b)
    supports={}
    for i in range(len(rows)):
        for c in range(len(ids[0]) if ids else 0):
            supports[i,c]=sum(1<<k for k,y in enumerate(ids) if rows[i][y[c]])
    legal=matched=0
    left_flags=Counter()
    for h,m in a.items():
        mask=(1<<len(b))-1
        for c,x in enumerate(h): mask&=supports[x,c]
        for j,y in enumerate(ids):
            demands=list(zip(h,y))
            direct=all(fits[t] for t in demands)
            assert bool(mask>>j&1)==direct
            left_flags[sum(not fits[t] for t in demands)]+=m*b[y]
            if direct:
                legal+=m*b[y]
                options=tuple(sorted(rows[i][j] for i,j in demands if i or j))
                ok=has_matching(options)
                assert ok==verify_matching(demands,fits)
                matched+=int(ok)*m*b[y]
    return dict(raw=raw,nonempty=legal,matched=matched,unsupported_letters=left_flags)

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'counts.json').read_text())
    hist={}
    for lang in BOOKS:
        text,_=book(lang)
        size=len(BOOKS[lang][1])+1
        hist[lang]=independent_hist(text,size)
        assert hist[lang]==histograms(text,size)
    ws,_=panels()
    report={}
    for name,d in decks().items():
        for f,both in ws.items():
            tag=f'{name}-c{f}'
            prev=-1 if f==1 else 5
            l,r=[capacities(d,w,prev) for w in both]
            assert digest(l+r)==prior['eye'][tag]['capacity_sha']
            rows=domains(l,r)
            for lang,data in hist.items():
                a,c=sorted_bound(data,l)
                b,e=sorted_bound(data,r)
                assert dict(left=c,right=e)==prior['eye'][tag]['local'][lang]
                assert local(data,[x[0] for x in rows])==(a,c)
                assert local(data,rows[0])==(b,e)
                out=join(a,b,rows,l,r)
                print(lang,tag,out,flush=True)
                report[lang+'-'+tag]=out
    write('counts_join.json',dict(eye=report,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
