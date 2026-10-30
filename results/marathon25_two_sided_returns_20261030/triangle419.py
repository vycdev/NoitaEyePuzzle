"""Unchanged step380 independent geometric distinct-label support counter."""
import collections, itertools
def triangle_audit(q):
    """One unordered body triple; positional witnesses independent of map composition."""
    S,H=q['S'],q['H'];pair=collections.defaultdict(list)
    for code,h in enumerate(H):
        assert h['i']<h['j']
        f=dict(h['arrows'])
        for t in range(h['start'],h['end']):assert f[S[h['i']][t]]==S[h['j']][t+h['offset']]
        pair[h['i'],h['j']].append((code,h,f))
    triangles=[];bad=0;best=0
    for a,b,c in itertools.combinations(range(len(S)),3):
        for (i,ab,f),(j,ac,h),(k,bc,g) in itertools.product(pair[a,b],pair[a,c],pair[b,c]):
            d,e=ab['offset'],ac['offset']
            if d+bc['offset']!=e:continue
            lo=max(ab['start'],ac['start'],bc['start']-d)
            hi=min(ab['end'],ac['end'],bc['end']-d)
            if lo>=hi:continue
            labels=sorted(set(S[a][lo:hi]));wrong=[]
            for x in labels:
                if h[x]!=g[f[x]]:wrong.append([x,h[x],g[f[x]]])
            # A separate position scan supplies the same finite arrows.
            direct={S[a][t]:(S[b][t+d],S[c][t+e]) for t in range(lo,hi)}
            assert all((f[x],h[x])==direct[x] for x in labels)
            assert len(labels)==len(set(S[b][lo+d:hi+d]))==len(set(S[c][lo+e:hi+e]))
            bad+=len(wrong)
            if not wrong:best=max(best,len(labels))
            triangles.append(dict(bodies=[a,b,c],codes=[i,j,k],overlap=[lo,hi],aligned_intervals=[[lo,hi],[lo+d,hi+d],[lo+e,hi+e]],support=len(labels),overlap_length=hi-lo,wrong=wrong))
    return dict(best=best,bad=bad,triangles=triangles)

