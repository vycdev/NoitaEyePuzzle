"""Oracle agreement and replay of prior resolved synthetic practice minima."""
from tk1231_closure import *
defs('scripts/tk1229_oracle.py',{'brute_legal'},globals())
def main():
    pushed('RESERVATIONS1231');
    if (R/'REPLAY1231.json').exists():write(G/'outputs/initial_completion_replay1231.json',read(R/'REPLAY1231.json'))
    clock('stage1_oracle',True);rows=[]
    for i in range(30):
        rng=random.Random(4123200000+i);n=3;ws=[dict(i=0,start=0,j=1,other_start=0,length=3),dict(i=0,start=1,j=1,other_start=1,length=2)]
        if i%3==0:ws.append(dict(i=1,start=0,j=0,other_start=1,length=2))
        obs=[[(rng.randrange(n),rng.randrange(n)) for _ in range(w['length'])] for w in ws];pool=sorted({(w['j'],w['other_start']+t) for w in ws for t in range(w['length'])})
        answer=next(k for k in range(len(pool)+1) if any(brute_legal(obs,v,ws,n) for v in itertools.combinations(pool,k)))
        r=solve(obs,pool,15,windows=ws,n=n);assert r['status']=='OPTIMAL' and r['k_min']==answer,(i,answer,r)
        rows.append(dict(i=i,minimum=answer,seconds=r['seconds']))
    dump('ORACLE1231',dict(status='PASS',cases=len(rows),rows=rows))
    clock('stage1_historical_synthetics',True);rows=[]
    old=read(ROOT/'results/tknear_1229_20261109/PILOT1229.json')
    for row in old['rows']:
        p=ROOT/row['input']['path'];assert pin(p)==row['input'];obs=read(p)['obs'];r=solve(obs,POOLS[row['pool']],80,known=row['planted_V'])
        if row['status']=='OPTIMAL':assert r['k_min']==row['minimum'],(row,r)
        tag=f"prior_{row['pool']}_{row['language']}_{row['count']}_{row['i']}";write(G/f'outputs/{tag}.json',r)
        rows.append(dict(tag=tag,old_status=row['status'],old_min=row['minimum'],minimum=r['k_min'],lower=r['lower'],upper=r['upper'],seconds=r['seconds'],resolved=r['status']=='OPTIMAL'))
        print(tag,r['status'],r['k_min'],round(r['seconds'],4),flush=True)
    unresolved=[r for r in rows if r['old_status']!='OPTIMAL']
    dump('REPLAY1231',dict(status='PASS',resolved_prior=sum(r['old_status']=='OPTIMAL' for r in rows),prior_unresolved=len(unresolved),newly_resolved=sum(r['resolved'] for r in unresolved),rows=rows,case_cap=80))
    with (ROOT/'notes/TKNEAR2_20261109.md').open('a') as f:f.write('\nStage1:30/30independent small oracle cases agree; all resolved1229pilot minima replay. See ORACLE1231/REPLAY1231 for each case time and the six prior unresolved cases.\n')
    checkpoint('stage1 exact chart completion and synthetic replay')
if __name__=='__main__':main()
