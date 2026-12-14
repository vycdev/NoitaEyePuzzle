"""Repeatability at a word or internal-gap level for a clipped matched core."""
from span import *
from bisect import bisect_right


@lru_cache(maxsize=500)
def keys(layout,kind):
    # For each pair of successive vowels within a word identify one choice
    # (position of the consonant cut, or whether the vowel pair is split).
    result={}
    for i in range(len(layout.v)-1):
        j=layout.word[i]
        if layout.word[i+1]!=j:
            continue
        a,b=layout.bounds[j:j+2]
        p,q=layout.v[i][0],layout.v[i+1][0]
        if kind=='word':
            key=('w',layout.text[a:b],p-a)
        elif q>p+1:
            key=('c',layout.text[p+1:q])
        else:
            l,r=p,q+1
            while l>a and layout.text[l-1] in V:
                l-=1
            while r<b and layout.text[r] in V:
                r+=1
            key=('v',layout.text[l:r],p-l)
        result[i]=key
    return result


@lru_cache(maxsize=250)
def offsets(layout):
    return [v[0] for v in layout.v]


def tag(kind):
    def constraints(layout,l,r):
        table=keys(layout,kind)
        v=offsets(layout)
        first=bisect_right(v,l-1)
        last=bisect_right(v,r-1)-1
        chosen={}
        for i in range(first-1,last+1):
            if i not in table:
                continue
            cut=l if i==first-1 else r if i==last else None
            value=cut-v[i]-1 if cut is not None else -1
            if chosen.setdefault(table[i],value)!=value:
                return None
        return tuple(chosen.items())
    return constraints


def reconstruct(layout,kind,sol,y):
    # Extend deterministically to every occurrence in the entire runo.
    values={}
    for p in sol:
        for key,val in p[4]:
            assert values.setdefault(key,val)==val
    edges=set(layout.edges)
    for i,key in keys(layout,kind).items():
        v=values.get(key,0)
        if v!=-1:
            edges.add(layout.v[i][0]+1+v)
    cuts=sorted(edges)
    words=[layout.text[l:r] for l,r in zip(cuts,cuts[1:])]
    assert all(len(re.findall('['+V+']+',w))==1 for w in words)
    assert ''.join(words)==layout.text
    # Verify repetition independently with the per-letter boundary labels.
    audit={}
    for i,key in char_keys(layout,kind).items():
        assert audit.setdefault(key,i in edges)==(i in edges)
    flags=[(t,k%2) for t,g in groupby(words) for k,_ in enumerate(g)]
    h=cuts.index(sol[0][0])
    actual=flags[h:h+len(y)]
    assert [w for w,_ in actual]==[p[2] for p in sol]
    if pair_prefix(actual,0,y)[0]!=len(y):
        return
    return dict(first_letter=sol[0][0],lengths=[len(w) for w,_ in actual],
                first_flag=actual[0][1],values=sorted(values.items()))


@lru_cache(maxsize=500)
def char_keys(layout,kind):
    # Independent marking at each inter-letter boundary, using regex runs.
    result={}
    for a,b in zip(layout.bounds,layout.bounds[1:]):
        w=layout.text[a:b]
        if kind=='word':
            for j in range(1,len(w)):
                result[a+j]=('W',w,j)
        else:
            for g in re.finditer('['+V+']+|[^'+V+']+',w):
                if g[0][0] in V:
                    for j in range(1,len(g[0])):
                        result[a+g.start()+j]=('V',g[0],j)
                elif g.start()>0 and g.end()<len(w):
                    for j in range(len(g[0])+1):
                        result[a+g.start()+j]=('C',g[0],j)
    return result


def independent(layout,kind,y,s,k,count):
    rows=layout.domains(s,k)
    where=defaultdict(list)
    for i,c in enumerate(y):
        where[c].append(i)
    possible={}
    for c,idx in where.items():
        raw=set.intersection(*(set(rows[i]) for i in idx))
        if not raw:
            return False
        possible[c]=raw
    table=char_keys(layout,kind)
    choices={}
    for c,idx in where.items():
        options=[]
        for w in sorted(possible[c]):
            rules={}
            ok=True
            for i in idx:
                l,r=rows[i][w]
                for j in range(l,r+1):
                    if j in table and rules.setdefault(table[j],j==l or j==r)!=(j==l or j==r):
                        ok=False
            if not ok:
                continue
            options.append((w,0,rules))
            if all(i==0 or w in rows[i-1] for i in idx):
                options.append((w,1,rules))
        if not options:
            return False
        choices[c]=options

    def compatible(u,v,i):
        return rows[i][u[0]][1]==rows[i+1][v[0]][0] and v[1]==int(u[0]==v[0] and u[1]==0)

    def visit(d):
        count.visit()
        if not d:
            return True
        c=min(d,key=lambda a:len(d[a]))
        for opt in d[c]:
            new={}
            for b in d:
                if b==c:
                    continue
                good=[]
                for q in d[b]:
                    if q[:2]==opt[:2]:
                        continue
                    if any(opt[2].get(k,v)!=v for k,v in q[2].items()):
                        continue
                    if any((i and y[i-1]==b and not compatible(q,opt,i-1)) or
                           (i+1<len(y) and y[i+1]==b and not compatible(opt,q,i)) for i in where[c]):
                        continue
                    good.append(q)
                if not good:
                    break
                new[b]=good
            else:
                if visit(new):
                    return True
        return False
    return visit(choices)


def controls():
    checked=0
    for w in ('KALA','AITA','TAIT','OTTO','TUTU','AEAA','KAAK','KATU','AATA'):
        layout=Layout([w,w])
        for kind in ('word','gap'):
            expected=defaultdict(set)
            for mask in range(64):
                ends=sorted([0,4,8]+[j for i,j in enumerate((1,2,3,5,6,7)) if mask>>i&1])
                toks=[layout.text[l:r] for l,r in zip(ends,ends[1:])]
                if not all(len(re.findall('['+V+']+',t))==1 for t in toks):
                    continue
                widths=tuple(sum(c in V for c in t) for t in toks)
                if [j for j in ends if j<4]!=[j-4 for j in ends if j>=4 and j<8]:
                    expected[widths]
                    continue
                # These four-letter fixtures have no repeated consonant
                # gap or multi-vowel string within a single word.
                for flag in (0,1):
                    a=[(toks[0],flag)]
                    for t in toks[1:]:
                        a.append((t,int(a[-1]==(t,0))))
                    expected[widths].add(tuple(code(a)))
            for widths,patterns in expected.items():
                for y in sorted(patterns|{tuple(range(len(widths)))}):
                    ok=y in patterns
                    assert bool(search(layout,y,0,widths,Limit(),tag(kind)))==ok
                    assert independent(layout,kind,y,0,widths,Limit())==ok
                    checked+=1
    return checked


def main():
    before=time.monotonic()
    mode=int(sys.argv[1])
    small=controls()
    sections=[[w for w,_ in r] for r in book()]
    layouts=[Layout(w) for w in sections]
    engine=anywhere.Engine(sections,mode)
    wire=read_eyes()
    counters={kind:Limit() for kind in ('word','gap')}
    hits={}
    relaxed=Counter()
    for _,idx,i in anywhere.trials(wire,43):
        y=wire[idx][i:i+43]
        for r,s,w in engine.query(y):
            layout=layouts[r]
            k=list(map(int,w))
            for kind,counter in counters.items():
                if kind in hits:
                    continue
                if mode:
                    if independent(layout,kind,y,s,k,counter):
                        hits[kind]=[idx,i,r,s,w]
                else:
                    sol=search(layout,y,s,k,counter,tag(kind))
                    if sol:
                        relaxed[kind]+=1
                        rec=reconstruct(layout,kind,sol,y)
                        if rec:
                            hits[kind]=[idx,i,r,s,w,rec]
                            print('witness',kind,idx,i,r,s,flush=True)
            assert sum(c.nodes for c in counters.values())<=50000000
        if engine.tests%100==0:
            print(engine.tests,engine.paths,flush=True)
        if len(hits)==2:
            break
    stats=engine.finish()
    stats.update(hits=hits,relaxed=relaxed,controls=small,seconds=time.monotonic()-before,
                 margin={k:v.nodes for k,v in counters.items()})
    print(stats['tests'],stats['seconds'],stats['margin'])
    (OUT/('repeat_review.json' if mode else 'repeat.json')).write_text(json.dumps(stats,indent=1)+'\n')

if __name__=='__main__':
    main()
