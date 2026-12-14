"""Recount decisions, replay both positive keys and recheck fixed moves in W572."""
from collections import Counter
from time import process_time as cpu
import trial,project
from inputs import save,out
from solve import timed,change
from screen640 import data

def replay(p,m,key):
    s=key['sites']
    d=key['deck']
    assert s[26]==0 and sorted(d)==sorted(m)==list(range(83))
    assert len(set(s))==27 and all(0<=x<83 and m[x]!=82 and (x-1)%83 not in s for x in s)
    inv=[m.index(x) for x in range(83)]
    for row,wire in zip(p['crib'],p['glyphs'],strict=True):
        pos=[d.index(g) for g in range(83)]
        for t,g in zip(row,wire,strict=True):
            assert pos[g]==s[t]
            pos=[(x-1)%83 for x in pos]
            if t==26: pos=[inv[x] for x in pos]

def native(p,m):
    model=project.Transport(project.project(p),range(8,17))
    try:
        for i,x in enumerate(m): model.s.add_clause([model.move[i][x]])
        while True:
            status,key=model.query()
            if status is not None: break
        if status:
            deck,sites,move=key
            assert list(move)==m
            replay(p,m,dict(sites=sites,deck=deck))
        return status
    finally:
        model.close()

def main():
    start=cpu()
    single=trial.read(out/'single.json')['rows']
    assert len(single)==12
    cases=[]
    totals=Counter()
    for i,(p,r) in enumerate(data(),1):
        assert r['offers'][r['rank']-1]==r['generator']
        assert r['pair']==trial.read(trial.R/'scores.json')['rows'][str(i)]['pair']
        cases.append((str(i),p,r['offers'],r['rank']))
        text=p['crib']
        universe={(i,j,u) for i in range(9) for j in range(30,36) if text[i][j]!=26
                  for u in set(sum(text,[]))-{26,text[i][j]}}
        totals['edits']+=len(universe)
        hits=set()
        row=single[i-1]
        assert row['pair']==i and len(row['runs'])==len(r['offers'])
        for j,(m,run) in enumerate(zip(r['offers'],row['runs']),1):
            totals['decisions']+=len(universe)
            assert run['rank']==j and max(run['cpu'])<12
            for e,k,l in run['hits']:
                assert j==r['rank'] and tuple(e) in universe-hits
                hits.add(tuple(e))
                for w in (k,l):
                    replay(change(p,e),m,w)
                    totals['replays']+=1
        assert row['counts']==dict(empty=len(universe-hits),true=len(hits))
        totals.update(row['counts'])
        if i==7:
            q=change(p,(5,33,1))
            q['glyphs']=[row[:] for row in p['glyphs']]
            assert q['glyphs'][5][33]==61
            q['glyphs'][5][33]=27
            cases.extend([('prepared',q,r['offers'],1),('error',change(q,(0,33,16)),r['offers'],2)])
    assert totals==Counter(edits=11155,decisions=30819,replays=152,true=76,empty=11079)
    rows=[]
    for i,p,moves,rank in cases:
        results=[]
        for j,m in enumerate(moves,1):
            try:
                status,t=timed(native,p,m)
                assert status==(j==rank)
                results.append([status,t])
            except TimeoutError:
                results.append(['UNKNOWN',12])
        rows.append([i,results])
        print(i,results,cpu()-start,flush=True)
        save('audit.json',dict(cpu=cpu()-start,totals=totals,rows=rows))
if __name__=='__main__': main()
