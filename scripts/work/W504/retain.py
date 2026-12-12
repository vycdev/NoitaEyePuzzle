"""Find the longest common subsequence preserving five repeated positions."""
from gaps import *
from math import prod

PAN = [3,4,5,6]


def slots(x,loc):
    excluded = {x[j] for j in loc}
    return tuple(tuple(j for j in range(a+1,b) if x[j] not in excluded)
                 for a,b in zip((-1,)+loc,loc+(len(x),)))


def assign(row,loc,opts,profile):
    # Matching of singleton slots to distinct glyphs, ordered inside each gap afterwards.
    want = [g for g,v in enumerate(profile) for _ in range(v)]
    owner = {}
    def place(slot,seen):
        for j in opts[want[slot]]:
            y = row[j]
            if y in seen:
                continue
            seen.add(y)
            if y not in owner or place(owner[y][0],seen):
                owner[y]=(slot,j)
                return True
        return False
    if all(place(s,set()) for s in range(len(want))):
        return sorted(list(loc)+[j for s,j in owner.values()])


def best(row,loc,opts,profile,limit):
    if any(v>len(g) for v,g in zip(profile,opts)):
        return None
    if loc[-1]-loc[0]+1+profile[0]+profile[-1]>limit:
        return None
    if not assign(row,loc,opts,profile):
        return None
    # Minimize footprint by tightening each outer endpoint independently
    # for each possible left edge. Interior choices do not affect span.
    answer = None
    for start in (opts[0] if profile[0] else (loc[0],)):
        for end in (opts[-1] if profile[-1] else (loc[-1],)):
            if end-start+1>limit:
                break
            shrunk = (tuple(j for j in opts[0] if j>=start),)+opts[1:-1]+(
                tuple(j for j in opts[-1] if j<=end),)
            path = assign(row,loc,shrunk,profile)
            if path:
                limit=path[-1]-path[0]
                answer=path
                break
    return answer


def main():
    start = time.perf_counter()
    rows,_,masks = inputs()
    key = bytes(json.loads((OUT/'gaps.json').read_text())['four'][0][1])
    options = {}
    for i in PAN:
        options[i]=[]
        for a,b in free_intervals(len(rows[i]),masks[1][i]):
            x=rows[i][a:b]
            for part in embeddings(x,key):
                loc = tuple(a+j for j in part)
                gaps = tuple(tuple(a+j for j in g) for g in slots(x,part))
                options[i].append((loc,gaps))
        options[i].sort(key=lambda o:o[0][-1]-o[0][0])
    caps = {}
    for i in PAN:
        caps[i]={tuple(len({rows[i][j] for j in g}) for g in gaps) for loc,gaps in options[i]}
    limits = set(caps[6])
    for i in [4,3,5]:
        limits={tuple(map(min,left,right)) for left in limits for right in caps[i]}
    profiles=set()
    for cap in limits:
        profiles.update(product(*(range(v+1) for v in cap)))
    upper = 10+max(map(sum,profiles))
    print(len(profiles),upper,flush=True)
    results = {}
    for prof in sorted(profiles,key=lambda p:(-sum(p),p)):
        length = 10+sum(prof)
        if length<18 and results:
            break
        threshold = results.get(length,{}).get('maxspan',1000)-1
        if threshold<53:
            continue
        paths={}
        for i in [6,4,3,5]:
            bound=threshold
            for loc,gaps in options[i]:
                if loc[-1]-loc[0]+1>bound:
                    break
                path=best(rows[i],loc,gaps,prof,bound)
                if path:
                    paths[PANELS[i]]=path
                    bound=path[-1]-path[0]
            if PANELS[i] not in paths:
                break
        if len(paths)==4:
            words=[bytes(rows[i][j] for j in paths[PANELS[i]]) for i in PAN]
            assert all(len(x)==length and length-len(set(x))==5 and bij(x,words[0]) for x in words)
            assert all(masks[1][i].isdisjoint(range(p[0],p[-1]+1))
                       for i in PAN for p in [paths[PANELS[i]]])
            results[length]=dict(maxspan=max(p[-1]-p[0]+1 for p in paths.values()),
                                 paths=paths,profile=prof)
    # Independent unrestricted slot bound. Count even the disallowed roles.
    def widths(i):
        return [tuple(b-a-1 for a,b in zip((lo-1,)+loc,loc+(hi,))) for loc,_ in options[i]
                for lo,hi in free_intervals(len(rows[i]),masks[1][i]) if lo<=loc[0]<hi]
    broad=max(10+sum(map(min,*quad)) for quad in product(*(widths(i) for i in PAN)))
    data=dict(embeddings=[len(options[i]) for i in PAN],profiles=len(profiles),
              unrestricted_upper=broad,distinct_upper=upper,results=results,
              seconds=time.perf_counter()-start)
    print(data)
    (OUT/'retain.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__':
    main()
