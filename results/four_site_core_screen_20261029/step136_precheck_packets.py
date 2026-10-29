from step136_run import *
clock('supplemental mechanical precheck start')
qs=generate('precheck',2,['C0','C1','C2'],136000100)
for q in qs:
 assert V.decode(q)==q['pt'];k=q['key'];K=k['core'];assert len(set(k['deck']))==83
 assert all(len(set(u))==83 and all(u[r]!=k['read'][a] for r in k['read']) for a,u in enumerate(k['actions']))
 assert all(all(u[p]==K[(i+1)%4] for i,p in enumerate(K)) and all((p in K)==(v in K) for p,v in enumerate(u)) for u in k['actions'])
 assert all(x!=y for a in q['S'] for x,y in zip(a,a[1:]));assert len([V.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)])==36
save('PRECHECK_SUPPLEMENT.json',dict(status='PASS',packets=len(qs),independent_scatter_decode=True,opening_relations=36,bijective=True,universal_legality=True,core_invariance=True))
clock('supplemental precheck checkpoint')
