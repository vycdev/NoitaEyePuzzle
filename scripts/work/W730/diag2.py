import sys, json, random
sys.path.insert(0,'C:/Users/Vycto/eyeopus/W730')
from w730lib import *
from f3b import greedy
from run_eyes import null_draws
wires=load_wires(); C0=[r[0] for r in wires]
out={}
# (a) dummy holds that never occur in any body: isolates the bodies' own collisions
dummy=[83+m for m in range(9)]
for s0 in (1,2,3,16):
    P=[r[s0:] for r in wires]
    for retain in (True,False):
        k=f'c{s0} {"retain" if retain else "release"}'
        a=f1_exist(dummy,P,retain); b=f2_decide(dummy,P,retain)
        out['nohold '+k]=dict(F1=a['feasible'],F1_furthest=max(i for i,v in enumerate(a['_best']) if v<10**9),F2=b['status'],F2_span=b['min_span'])
        print('nohold',k,out['nohold '+k],flush=True)
# (b) general interleaving (pauses allowed) on the nulls, c1 and c16, retain and release, <=2000 greedy tries
n1,n2=null_draws()
for s0 in (1,16):
    P=[r[s0:] for r in wires]
    for retain in (True,False):
        k=f'c{s0} {"retain" if retain else "release"}'
        cnt={'N1':0,'N2':0}; tries=[]
        rng=random.Random(7303)
        for nl,hs in (('N1',n1),('N2',n2)):
            for h in hs:
                t=0; ok=False
                while t<2000 and not ok:
                    t+=1; ok,path,_=greedy(h,P,retain,rng,'behind' if t%2 else 'uniform')
                if ok:
                    assert replay_events(h,P,[[m] for m in path],retain)[0]
                    cnt[nl]+=1; tries.append(t)
        out['F3null '+k]=dict(found=cnt,of=199,median_tries=sorted(tries)[len(tries)//2] if tries else None)
        print('F3null',k,out['F3null '+k],flush=True)
json.dump(out,open('diag2.json','w'),indent=1)
