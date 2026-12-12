"""Recompute by projected role subsets, independent sets and sign-to-tag checks."""
from verify_anywhere import *
from functools import lru_cache

def distance(groups,seq,sig):
    n=len(groups)
    links=[0]*n
    for i,group in enumerate(groups):
        for j in range(i):
            positions=group+groups[j]
            if matrix([seq[x] for x in positions])==matrix([sig[x] for x in positions]):
                links[i]|=1<<j
    @lru_cache(None)
    def clique(pool):
        if not pool:return 0
        j=pool.bit_length()-1
        return max(clique(pool-(1<<j)),1+clique(pool & links[j]))
    return n-clique((1<<n)-1)

def run():
    t0=time.monotonic()
    report=json.loads((out/'components.json').read_text())
    b=rebuild()
    p=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows'][2]
    (start,end)=p['coordinates'][0]
    sig=b[p['bodies'][0]][start:end]
    local=Counter()
    hist=Counter()
    panels={k:Counter() for k in b}
    for row in book():
        seq=[x for u,v in row for x in ([u,'#'+v] if v else [u])]
        cuts={j for j,x in enumerate(seq) if x[0]!='#'}|{len(seq)}
        for e in cuts:
            if e-28 in cuts:
                local['window']+=1
                t=seq[e-28:e]
                tags=[i for i,x in enumerate(t) if x.startswith('#')]
                stems=[i for i in range(28) if i not in tags]
                if not set(sig[i] for i in tags).intersection(sig[i] for i in stems):
                    local['consistent']+=1
                    if verify([('#' if i in tags else 'S')+str(x) for i,x in enumerate(sig)],sig):
                        local['role']+=1
                        for kind,idx in [('suffix_exact',tags),('stem_exact',stems),('both',range(28))]:
                            local[kind]+=matrix([sig[i] for i in idx])==matrix([t[i] for i in idx])
                        words=[[i,i+1] if i+1 in tags else [i] for i in stems]
                        a=distance(words,t,sig)
                        z=distance([[i] for i in range(28)],t,sig)
                        hist[f'{a},{z}']+=1
            for k,wire in b.items():
                if e-len(wire) not in cuts:continue
                t=seq[e-len(wire):e]
                c=panels[k]
                c['windows']+=1
                if '#N' not in t:c['absent']+=1
                else:
                    v=wire[t.index('#N')]
                    if any((x==v)!=(y=='#N') for x,y in zip(wire,t)):continue
                    c['N_exact']+=1
                if all(all((x==wire[t.index(s)])==(y==s) for x,y in zip(wire,t))
                       for s in set(t) if s.startswith('#')):c['all_exact']+=1
    assert +local==+Counter(report['local']['counts']), (local,report['local'])
    assert hist==Counter(report['local']['word_token_distance'])
    assert all(c==Counter(report['whole'][k]) for k,c in panels.items())
    data=dict(seconds=time.monotonic()-t0,checked=sum(c['windows'] for c in panels.values())+local['window'])
    print(data)
    (out/'verify_components.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':run()
