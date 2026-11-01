"""Separate exhaustive interval, overlap-connectivity, and union-find validator."""
import itertools,json

def cuts(bodies):
    out=[]
    for j,b in enumerate(bodies):
        vals=[0]
        for a in bodies[:j]:
            vals.append(next((k for k in range(min(len(a),len(b))) if a[k]!=b[k]),min(len(a),len(b))))
        out.append(max(vals))
    return out

def exhaustive(bodies,threshold):
    out=[];cc=cuts(bodies);length,rich,num,den=threshold
    for i,j in itertools.combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j]
        for d in range(1-len(a),len(b)):
            lo,hi=max(cc[i],cc[j]-d),min(len(a),len(b)-d)
            for s in range(lo,hi):
                f={};v={};lit=0
                for e in range(s+1,hi+1):
                    x,y=a[e-1],b[e-1+d]
                    if (x in f and f[x]!=y) or (y in v and v[y]!=x):break
                    f[x]=y;v[y]=x;lit+=x==y
                    if e-s<length or e-s-len(f)<rich or den*lit>num*(e-s):continue
                    if s>lo:
                        x,y=a[s-1],b[s-1+d]
                        if (x not in f or f[x]==y) and (y not in v or v[y]==x):continue
                    if e<hi:
                        x,y=a[e],b[e+d]
                        if (x not in f or f[x]==y) and (y not in v or v[y]==x):continue
                    out.append(dict(i=i,j=j,d=d,s=s,e=e,map=sorted([x,y] for x,y in f.items()),richness=e-s-len(f),literal=lit))
    return sorted(out,key=lambda w:tuple(w[k] for k in ('i','j','d','s','e')))

def graph(bodies,raw):
    remaining=set(range(len(raw)));unions=[]
    while remaining:
        z=remaining.pop();group={z};todo=[z]
        while todo:
            q=raw[todo.pop()]
            for v in list(remaining):
                w=raw[v]
                if all(q[k]==w[k] for k in ('i','j','d')) and max(q['s'],w['s'])<min(q['e'],w['e']):
                    group.add(v);todo.append(v);remaining.remove(v)
        w=raw[z];unions.append([w['i'],w['j'],w['d'],min(raw[v]['s'] for v in group),max(raw[v]['e'] for v in group)])
    edge_set=set();parent={}
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for i,j,d,s,e in unions:
        for p in range(s,e):
            assert 0<=p<len(bodies[i]) and 0<=p+d<len(bodies[j])
            x,y=(i,p),(j,p+d);edge_set.add((x,y))
            parent.setdefault(x,x);parent.setdefault(y,y);parent[root(y)]=root(x)
    groups={}
    for x in sorted(parent):groups.setdefault(root(x),[]).append(list(x))
    return dict(lengths=[len(a) for a in bodies],cuts=cuts(bodies),unions=sorted(unions),edges=[[list(x),list(y)] for x,y in sorted(edge_set)],components=sorted(groups.values()))

def two_body_closures(windows):
    # Exact for a graph whose connected BODY components have at most two bodies.
    adj={}
    for w in windows:adj.setdefault(w['i'],set()).add(w['j']);adj.setdefault(w['j'],set()).add(w['i'])
    assert all(len(v)<=1 for v in adj.values())
    return sum(a['i']==b['i'] and a['j']==b['j'] and a['d']==b['d'] and max(a['s'],b['s'])<min(a['e'],b['e']) for a,b in itertools.combinations(windows,2))

def validate_observation(bodies,threshold,row):
    raw=exhaustive(bodies,threshold);g=graph(bodies,raw)
    assert raw==row['raw'],('raw',raw,row['raw'])
    assert g==row['G'],'full G mismatch'
    assert row['raw_count']==len(raw) and row['merged_count']==len(g['unions'])
    assert row['raw_closure']==dict(value=two_body_closures(raw),status='EXACT')
    merged=[dict(zip(('i','j','d','s','e'),x)) for x in g['unions']]
    assert row['merged_closure']==dict(value=two_body_closures(merged),status='EXACT')
    return True

def parse_render(text):
    prefix='Synthetic segmentation receipt\n```json\n';suffix='\n```\n'
    assert text.startswith(prefix) and text.endswith(suffix)
    return json.loads(text[len(prefix):-len(suffix)])

def pattern(bodies):
    names={};out=[]
    for a in bodies:
        v=[]
        for x in a:
            if x not in names:names[x]=len(names)
            v.append(names[x])
        out.append(v)
    return out

def validate_pair(payload,require_native=False):
    sides=payload['sides'];threshold=tuple(payload['threshold'])
    for side in sides:validate_observation(side['bodies'],threshold,side['observation'])
    gs=[s['observation']['G'] for s in sides]
    same=gs[0]==gs[1]
    diff=any(sides[0]['observation'][k]!=sides[1]['observation'][k] for k in ('raw_count','raw_closure'))
    changed=pattern(sides[0]['bodies'])!=pattern(sides[1]['bodies'])
    legal=all(all(0<=x<=82 for x in b) and len(b)<=136 and all(x!=y for x,y in zip(b,b[1:])) for s in sides for b in s['bodies'])
    expected=same and diff and changed and legal
    if require_native:assert threshold==(24,3,1,4)
    assert payload['decision']['same_full_G']==same
    assert payload['decision']['raw_difference']==diff
    assert payload['decision']['accepted']==expected
    assert payload['decision']['independent_information_claim'] is False
    return expected
