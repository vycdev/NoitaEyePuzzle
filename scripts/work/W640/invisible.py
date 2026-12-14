"""Mechanisms for single edits on original observations."""
from collections import Counter,defaultdict
from time import process_time as cpu
from unittest.mock import patch
import trial,transport,maps,rivals
from inputs import out,save
from screen640 import data
from solve import change,complete,menu,replay,timed
from multiple import cells,digest,facts,grids
from reverse640 import dist

def switches(p,m):
    candidates=menu(p,27,30)
    event=dict(move=m,witness_sites=list(range(27)))
    rows=list(facts(p,m))
    allhits={}
    count=0
    for s in maps.maps(p,event):
        count+=1
        used=Counter(d[s[t]] for c,t,d,g in rows)
        orig={g:d[s[t]] for c,t,d,g in rows}
        w=complete(83,27,m,dict(enumerate(s)),orig)
        replay(p,m,w)
        for c,t,d,g in rows:
            x=d[s[t]]
            if c not in candidates or used[x]!=1: continue
            for u in candidates[c]:
                y=d[s[u]]
                if used[y]: continue
                q=change(p,(*c,u))
                deck=w['deck'][:]
                deck[x],deck[y]=deck[y],deck[x]
                replay(q,m,dict(deck=deck,sites=s))
                allhits.setdefault((*c,u),[x,y,s])
    return count,allhits

def deleted(p,m):
    # Enumerate assignments to all visible tokens, even a singleton removed here.
    text=p['crib']
    tab=transport.tables(text,m)
    names=set(sum(text,[]))
    ban=m.index(82)
    graph=defaultdict(list)
    for i,r in enumerate(p['glyphs']):
        for j,g in enumerate(r):
            t=text[i][j]
            perm=tab[i][j]
            graph[t].append(((i,j),27+g,perm))
            graph[27+g].append(((i,j),t,bytes(perm.index(x) for x in range(83))))
    hits=set()
    common=set()
    for c,opts in menu(p,27,30).items():
        i,j=c
        def search(fixed,occupied,taken,todo):
            while todo:
                u,y=todo.pop()
                if u in fixed:
                    if fixed[u]!=y: return
                    continue
                if u<27:
                    if y==ban or any((y+r)%83 in occupied for r in (-1,0,1)): return
                    occupied.add(y)
                else:
                    if y in taken: return
                    taken.add(y)
                fixed[u]=y
                for pos,v,f in graph[u]:
                    if pos!=c: todo.append((v,f[y]))
            if transport.capacity(occupied,ban)<27: return
            rest=names-fixed.keys()
            if rest:
                token=max(rest,key=lambda t:len(graph[t]))
                for x in range(1,83):
                    search(fixed.copy(),occupied.copy(),taken.copy(),[(token,x)])
                return
            glyph=27+p['glyphs'][i][j]
            def works(t):
                x=tab[i][j][fixed[t]]
                return fixed[glyph]==x if glyph in fixed else x not in taken
            clean=works(text[i][j])
            for t in opts:
                if works(t):
                    hits.add((*c,t))
                    if clean: common.add((*c,t))
        search({},set(),set(),[(26,0)])
    return hits,common

def decoding(p,accepted):
    cs=cells(p)
    base=bytes(p['crib'][i][j] for i,j in cs)
    near=[w for w in accepted if dist(base,w)<=2]
    index=defaultdict(int)
    for w in accepted:
        for i in range(len(cs)):
            index[i,w[:i]+w[i+1:]]+=1
    counts=Counter()
    choices=menu(p,27,30)
    for j,c in enumerate(cs):
        for u in choices[c]:
            obs=base[:j]+bytes([u])+base[j+1:]
            answer=[index[z,obs[:z]+obs[z+1:]]-int(obs in accepted) for z in range(len(cs))]
            direct=Counter()
            for w in near:
                if dist(w,obs)==1: direct[next(k for k,t in enumerate(w) if t!=obs[k])]+=1
            assert answer==[direct[z] for z in range(len(cs))]
            assert answer[j]>0
            counts[sum(answer),len(direct),obs in accepted]+=1
    return [[*k,v] for k,v in sorted(counts.items())]

def main():
    start=cpu()
    single=trial.read(out/'single.json')['rows']
    multi=trial.read(out/'multiple.json')['rows']
    rows=[]
    for i,(p,r) in enumerate(data(),1):
        m=r['generator']
        (n,shared),t=timed(switches,p,m)
        (hits,common),u=timed(deleted,p,m)
        expected={tuple(e) for e,*_ in single[i-1]['runs'][r['rank']-1]['hits']}
        assert hits==expected and common==shared.keys()
        freq=Counter(sum(p['glyphs'],[]))
        old=set(t for row in p['crib'] for t in row[:30])
        info=[]
        for a,b,v in sorted(hits):
            info.append([[a,b,v],freq[p['glyphs'][a][b]],p['crib'][a][b] in old,v in old,shared.get((a,b,v))])
        accepted=set()
        for j,move in enumerate(r['offers']):
            (w,_),_=timed(grids,p,move)
            assert digest(w)==multi[i-1]['runs'][j]['digest']
            accepted.update(w)
        stats=decoding(p,accepted)
        rows.append(dict(pair=i,times=[t,u],clean_banks=n,hits=info,decoding=stats))
        print(i,n,len(common),len(hits),u,cpu()-start,flush=True)
    assert cpu()-start<300
    save('invisible.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
