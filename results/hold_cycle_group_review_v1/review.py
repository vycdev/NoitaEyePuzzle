import json,hashlib,math,itertools,time
from functools import lru_cache
from pathlib import Path
SOURCE=Path('results/hold_cycle_group_design_v1/group_bound_controls.py')
RESULT=Path('results/hold_cycle_group_design_v1/result.json')
EXPECTED='c63cc8cf1d724e2d0903070a092c07d31620fbbaa594516f8ade4090fb097773'

def residues(times,L):return {x:{t%L for t in ts} for x,ts in times.items()}
def ov(a,b,L):
    if L<=1:return 0
    return max(len(a & {(v+d)%L for v in b}) for d in range(1,L))
def cm(I,M):
    if not I:return 0
    den=I+2*M
    return (I*I+den-1)//den

def cycle_floor(times,H,U,L):
    m=L-len(H)
    if m<0 or m>len(U):return None
    S=residues(times,L);s={x:len(S[x]) for x in times}
    hs=sum(s[x] for x in H)
    hh=sum(ov(S[x],S[y],L) for i,x in enumerate(H) for y in H[i+1:])
    cross=sorted((sum(ov(S[h],S[y],L) for h in H) for y in U),reverse=True)
    upairs=sorted((ov(S[x],S[y],L) for i,x in enumerate(U) for y in U[i+1:]),reverse=True)
    small=sorted(s[x] for x in U)
    old=max(max([s[x] for x in H]+[0]),cm(hs,hh),small[m-1] if m else 0)
    new=max(old,cm(hs+sum(small[:m]),hh+sum(cross[:m])+sum(upairs[:m*(m-1)//2])))
    return new

def group_floor(times,U,L,r):
    m=r*L
    if m>len(U):return None
    S=residues(times,L);s={x:len(S[x]) for x in U}
    I=sum(sorted(s.values())[:m])
    K=r*(L*(L-1)//2)
    pairs=sorted((ov(S[x],S[y],L) for i,x in enumerate(U) for y in U[i+1:]),reverse=True)
    if K>len(pairs):return None
    return max(max(sorted(s.values())[:m],default=0),cm(I,sum(pairs[:K])))

def grouped_dp(times,k,rlimit):
    labels=sorted(times);n=len(labels);H=sorted(labels,key=lambda x:(-len(times[x]),x))[:min(k,n)];U=[x for x in labels if x not in H];K=len(H);full=(1<<K)-1
    @lru_cache(None)
    def go(used,mask):
        if used==n:return 0 if mask==full else n+1
        best=n+1;avail=full^mask;sub=avail
        while True:
            hh=sub.bit_count()
            if hh:
                chosen=[H[i] for i in range(K) if sub>>i&1]
                for L in range(max(1,hh),n-used+1):
                    c=cycle_floor(times,chosen,U,L)
                    if c is not None:best=min(best,c+go(used+L,mask|sub))
            else:
                for L in range(1,n-used+1):
                    one=cycle_floor(times,[],U,L)
                    maxr=min((n-used)//L,len(U)//L)
                    if rlimit is not None:maxr=min(maxr,rlimit)
                    for r in range(1,maxr+1):
                        gf=group_floor(times,U,L,r)
                        if gf is not None:best=min(best,max(gf,r*one)+go(used+r*L,mask))
            if sub==0:break
            sub=(sub-1)&avail
        return best
    return go(0,0)

def exact_cycle(times,sel):
    L=len(sel);best=L
    for tail in itertools.permutations(range(1,L)):
        addr=(0,*tail);used={(t-a)%L for x,a in zip(sel,addr) for t in times[x]}
        best=min(best,len(used))
    return best

def exact_partition(times):
    labels=sorted(times);n=len(labels);cost={}
    for m in range(1,1<<n):
        block=[labels[i] for i in range(n) if m>>i&1];cost[m]=exact_cycle(times,block)
    dp=[0]+[n+1]*((1<<n)-1)
    for m in range(1,1<<n):
        bit=m&-m;sub=m
        while sub:
            if sub&bit:dp[m]=min(dp[m],cost[sub]+dp[m^sub])
            sub=(sub-1)&m
    return dp[-1]

def exact_group(times,U,L,r):
    best=math.inf;m=L*r
    for chosen in itertools.combinations(U,m):
      def rec(rest,blocks):
       nonlocal best
       if not rest:
        best=min(best,sum(exact_cycle(times,b) for b in blocks));return
       first=rest[0]
       for tail in itertools.combinations(rest[1:],L-1):
        block=(first,*tail);bset=set(block);rec(tuple(x for x in rest if x not in bset),blocks+(block,))
      rec(tuple(chosen),())
    return best

def main():
 t=time.monotonic();sh=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
 if sh!=EXPECTED:raise ValueError('source hash mismatch')
 d=json.loads(RESULT.read_text(encoding='utf-8-sig'));rows=d['cases'];out=[]
 for row in rows:
  times={int(x):set(v) for x,v in row['times'].items()}
  r1=grouped_dp(times,2,1);r2=grouped_dp(times,2,2);ra=grouped_dp(times,2,None);ex=exact_partition(times)
  if (r1,r2,ra,ex)!=(row['baseline_r1'],row['grouped_r2'],row['all_group_counts'],row['exact']):raise AssertionError(('case mismatch',row['case'],r1,r2,ra,ex))
  out.append({'case':row['case'],'r1':r1,'r2':r2,'all':ra,'exact':ex})
  if not r1<=r2<=ra<=ex:raise AssertionError('unsound')
 local={0:{0,1,2},1:{0,1,2},2:{0,1,2},3:{0},4:{0},5:{0}};U=sorted(local)
 one=group_floor(local,U,3,1);two=group_floor(local,U,3,2);exact=exact_group(local,U,3,2)
 if (one,two,exact)!=(1,4,6):raise AssertionError(('local witness mismatch',one,two,exact))
 if any(not (x['r1']==x['r2']==x['all']) for x in out):raise AssertionError('expected current-DP dominance not observed')
 return {'status':'PASS_SOURCE_AND_SYNTHETIC_AUDIT','source_sha256':sh,'control_result_sha256':hashlib.sha256(RESULT.read_bytes()).hexdigest(),'cases':out,'current_dp_global_dominance':{'all_24_r1_r2_all_equal':True,'reason':'Every r=1 empty-designated transition remains available. For r>1, group floor is a lower bound on that group and cost is max(groupfloor,r*floor1)>=r*floor1, so replacing r singleton cycles cannot lower cost; designated cycles are unchanged.'},'local_group_example':{'L':3,'r':2,'one_group_floor':one,'independent_sum':2*one,'group_floor':two,'exact_group_minimum':exact},'followup_design_assessment':'The one-length-group plus subset DP proposal in FOLLOWUP_DESIGN.md is mathematically sound as a lower-bound construction: enumerate allocations of H among r cycles; group moment pools distinct fillers and upper-bounds co-resident filler pairs by K=floor(m/L)*C(L,2)+C(m mod L,2). Outer DP processes each length once and permits filler reuse across lengths, a relaxation. It is not implemented or calibrated by these controls.','scope':'Synthetic only; no actual input/result or completed actual run read. Controls were inspected only after STARTED.' ,'elapsed_seconds':time.monotonic()-t}
if __name__=='__main__':
 r=main();Path(__file__).parent.joinpath('review.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':r['status'],'cases':len(r['cases']),'local':r['local_group_example'],'elapsed':r['elapsed_seconds']}))
