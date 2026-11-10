"""Extra search-only validation; does not change the frozen pilot."""
from af1282_solver import *
def run():
    clock('stage1_search_extension_before');rng=random.Random(1282010000000)
    for i in range(1530):
        p=(7,11,13)[i%3];positive=i%4==0;phi=rng.sample(range(p),p)
        for j in range(rng.randrange(2,5)):
            xs=rng.sample(range(p),rng.randrange(max(4,p-3),p+1))
            if positive:a=rng.randrange(1,p);b=rng.randrange(p)
            else:rng.sample(range(p),len(xs))
    baseline=read(R/'STAGE1.json')['planted83'];rows=[]
    for i in range(20):
        phi=rng.sample(range(83),83);inv=[phi.index(x) for x in range(83)];maps=[]
        for j in range(26):
            a=rng.randrange(1,83);b=rng.randrange(83);xs=rng.sample(range(83),rng.randrange(6,29));maps.append([(x,inv[(a*phi[x]+b)%83]) for x in xs])
        # Consume precisely the matched-null draws in the original stage.
        for m in maps:rng.sample(range(83),len(m))
        assert sum(map(len,maps))==baseline[i]['arrows']
        if baseline[i]['unknown_naming_search']=='SAT':rows.append(dict(case=i,status='SAT',source='original5s search'));continue
        z=solve(maps,cap=40);assert z['status']!='UNSAT','FALSE_UNSAT_ON_AFFINE_PLANT'
        if z['status']=='SAT':verify(maps,z['phi'])
        rows.append(dict(case=i,status=z['status'],seconds=z['seconds'],nodes=z.get('nodes'),phi=z.get('phi')))
        dump('SEARCH_EXTENSION',dict(rows=rows,complete=i==19,extra_cap_seconds=40,selection='Previously capped original correctness plants; same cases, not fresh statistical evidence; no supplied naming passed to search. Pilot unchanged.'))
        clock('stage1_search_extension_case',case=i,status=z['status'])
    dump('SEARCH_EXTENSION',dict(rows=rows,complete=True,sat=sum(r['status']=='SAT' for r in rows),extra_cap_seconds=40,selection='Previously capped original correctness plants; same cases, not fresh statistical evidence; no supplied naming passed to search. Pilot unchanged.'))
    clock('stage1_search_extension_complete',sat=sum(r['status']=='SAT' for r in rows))
if __name__=='__main__':run()
