"""Audit slice supply and the incidence map from cores to votes."""
from screen import *


def links(x):
    return {(i,j) for i,j in combinations(range(len(x)),2) if x[i]==x[j]}


def audit(offsets):
    answer = {}
    for p,(x,g) in enumerate(zip(E,G)):
        inc = defaultdict(list)
        for (i,j),d in g.items():
            for h,v in zip(offsets,(1,-2,1)):
                inc[i+h,j+h].append((h,d,v))
        if not inc:
            continue
        slices = {i:x[i:i+9] for ij in inc for i in ij}
        depth = Counter(9-len(set(a)) for a in slices.values())
        stats = Counter()
        mult = Counter()
        events = []
        flow = Counter()
        for (a,b),hits in inc.items():
            u,v = slices[a],slices[b]
            l,r = links(u),links(v)
            D = min(9-len(set(u)),9-len(set(v)))
            if D>=3:
                stats['both rich']+=1
                stats['distance '+str(len(l^r))]+=1
            if l==r:
                stats['equal '+str(D)] += 1
                if len(l)>=3 or D>=2:
                    events.append([a,b,D,sorted(l),hits])
            n = sum(vote for h,d,vote in hits if d<=3)
            f = sum(vote for h,d,vote in hits if d>3)
            t = n*far-f*near
            flow['both strata' if len({d>3 for h,d,vote in hits})==2
                 else 'near' if hits[0][1]<=3 else 'far']+=1
            mult[''.join(str(h) for h,d,vote in hits)] += 1
            flow['positive' if n>0 and t>0 else 'cancel' if not n and not f
                 else 'other'] += 1
            # Reconstruct the changed windows for one isolated core by reverse shifts.
            z = {}
            for h in offsets:
                i,j = a-h,b-h
                if i>=24 and j+12<=len(x) and b-a>=12 and R[p][j]!=R[p][i] and all(
                        k not in A[p] for s in (i,j) for k in range(s,s+12)):
                    z[p,i,j] = 1<<offsets.index(h)
            assert score(z)==[n,f,t]
        answer[PANELS[p]]=dict(depth=depth,stats=stats,events=events,
                               multiplicity=mult,flow=flow,cores=len(inc))
    return answer


if __name__=='__main__':
    start = time.monotonic()
    out = {}
    for mid in (1,2):
        offs = (0,mid,3)
        assert replay(E,offs)==matrix(E,offs)
        a = audit(offs)
        out[mid] = a
        print(mid)
        for k in ('depth','stats','multiplicity','flow'):
            print(k,sum((r[k] for r in a.values()),Counter()))
        for p,r in a.items():
            print(p,r['cores'],r['events'][:3])
    out['seconds']=time.monotonic()-start
    (OUT/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
