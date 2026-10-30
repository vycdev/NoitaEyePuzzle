import json,collections,run730 as R
def third(ss):
 nodes=[]
 for i,s in enumerate(ss):
  per=[]
  for t in range(len(s)):
   members=tuple(j for j,z in enumerate(ss) if len(z)>t and z[:t+1]==s[:t+1]);per.append((t,members))
  nodes.append(per)
 raw=[0]*11;rem=[0]*11; uniq=[set() for _ in range(11)];op=[0]*11;du=[set() for _ in range(11)]
 for b,s in enumerate(ss):
  for i,x in enumerate(s):
   for j in range(i+2,min(len(s),i+13)):
    k=j-i-2;pair=(nodes[b][i],nodes[b][j]);du[k].add(pair)
    if len(nodes[b][j][1])==1:op[k]+=1
    if x==s[j]:
     raw[k]+=1;uniq[k].add(pair)
     if len(nodes[b][j][1])==1:rem[k]+=1
 return raw,([*rem],[len(x) for x in uniq],op,[len(x) for x in du])
# Nine full-size bodies; disjoint private labels in each reference, so every
# within-body equality count is zero. Periodic plants have no adjacent doubles.
lens=[98,102,117,101,136,123,118,119,113]
def make(period): return [[((i%period if period else i%83)+7*b)%83 for i in range(L)] for b,L in enumerate(lens)]
def row(ss):
 a,b=R.check(ss); assert (a,b)==third(ss)
 return {'raw':a,'removed':b[0],'dedup':b[1],'removed_opp':b[2],'dedup_opp':b[3]}
def place(target,refs):
 vec=target['raw']; return {'target':vec,'winning_gaps':[g for g in R.G if vec[g-2]==max(vec)],'max':max(vec),'max_rank':R.rank([max(x['raw']) for x in refs],max(vec)),'gap_ranks':[R.rank([x['raw'][i] for x in refs],v) for i,v in enumerate(vec)]}
def independent(t,refs):
 x=t['raw'];mx=max(x);n=len(refs)
 return {'target':x,'winning_gaps':[i+2 for i in range(11) if x[i]==mx],'max':mx,'max_rank':(1+sum(all(v<=max(y['raw']) for v in x) for y in refs))/(n+1),'gap_ranks':[(1+sum(y['raw'][i]>=x[i] for y in refs))/(n+1) for i in range(11)]}
base=row(make(0));refs=[base]*4;out={}
for period in [4,9]:
 x=row(make(period));actual=place(x,refs);assert actual==independent(x,refs);report=R.summarize(refs,x['raw']);assert report['max']['upper_rank']==actual['max_rank'] and [report['gaps'][str(g)]['upper_rank'] for g in R.G]==actual['gap_ranks'];assert actual['winning_gaps']==[period];assert actual['max']==1027-9*period;assert actual['max_rank']==.2 and actual['gap_ranks'][period-2]==.2
 allocations={}
 for name,n in [('644_original_or_null',4096),('703_original',1024),('703_null',256)]:
  full=[base]*n;rep=R.summarize(full,x['raw']);re=independent(x,full);assert rep['max']['upper_rank']==re['max_rank']==1/(n+1);assert rep['gaps'][str(period)]['upper_rank']==1/(n+1);allocations[name]={'n':n,'rank':rep['max']['upper_rank']}
 actual['allocation_rebuild']=allocations
 out[str(period)]=actual
z=place(base,refs);report=R.summarize(refs,base['raw']);assert report['max']['upper_rank']==z['max_rank'];assert z==independent(base,refs) and z['max_rank']==1 and all(v==1 for v in z['gap_ranks']) and z['winning_gaps']==list(R.G)
# Faulty cross-body joining, endpoint arithmetic, and aggregation order:
assert sum(x==y for a in make(4) for b in make(4) for x,y in zip(a,b)) != sum(out['4']['target'])
assert sum(L-4+1 for L in lens)!=991
v=[[10,0],[0,10]]; assert max(map(sum,zip(*v)))!=sum(map(max,v))
# Duplicated opening example: explicit equalities and distinct-node weight.
s=[[0,1,0,1,0],[0,1,0,1,2],[3,4]];raw,adj=R.check(s)
assert raw[0]==5 and adj[0][0]==1 and adj[1][0]==3
R.dump('PLANTED_INSTRUMENTS.json',{'four':out['4'],'nine':out['9'],'identical_reference':z,'nine_full_lengths':lens,'third_counter':'pass','independent_rank_rebuild':'pass','deliberate_faults':['cross-body comparison','off-by-one opportunities','max before aggregation','repeated-opening multiplicity'],'note':'periodic synthetic controls exercise the pipeline only; no claim about natural gap excess'})
