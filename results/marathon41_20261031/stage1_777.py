print('777_STAGE1_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common777 import *
ARMS=['R_6_3_W2','K0_W2','K0_W1'];BLOCK=[0,0,0,1,2,3,4,4,4]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def group(i,j):return'E1/W1'if(i,j)==(0,1)else'E4/E5'if(i,j)==(6,8)else'other_same_branch'if BLOCK[i]==BLOCK[j]else'cross_branch'
def late(r):return r['bins'][3]>=28 and r['bins'][2]<=24
def raw_summary(v):
 cuts=[]
 for r in v:
  b=r['bins'];a=b[3]>=34;c=late(r);d=c and 45<=r['S2']<=95;e=d and b[0]<=6;f=e and b[1]>=8;g=f and max(r['component_sizes'],default=0)<=5
  cuts.append([a,c,d,e,f,g])
 z=dict(n=len(v),medians=[statistics.median(r['bins'][b]for r in v)for b in range(5)],cuts=[sum(x[k]for x in cuts)for k in range(6)],cut_intervals=[ev(x[k]for x in cuts)for k in range(6)],CM=sum(r['CM']for r in v),CM_LATE4=sum(r['CM']and late(r)for r in v),S2=desc([r['S2']for r in v]))
 for name,cond in [('LATE4',lambda r:late(r)),('plus_S2',lambda r:late(r)and 45<=r['S2']<=95),('plus_bin1',lambda r:late(r)and 45<=r['S2']<=95 and r['bins'][0]<=6),('plus_bin2',lambda r:late(r)and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8)]:
  c=collections.Counter()
  for r in v:
   if not cond(r):continue
   gates=R.gates(r)['gates'];gates['largest_le5']=max(r['component_sizes'],default=0)<=5;c[next((k for k,val in gates.items()if not val),'PASS')]+=1
  z['first_failure_'+name]=dict(c)
 return z
def site_counts(sites):
 out={};allkeys=[('all',None)]+[(g,None)for g in ['E1/W1','E4/E5','other_same_branch','cross_branch']]+[('without_two_pairs',None)]
 for gr,_ in allkeys:
  vv=[x for x in sites if gr=='all'or(gr=='without_two_pairs'and group(*x[:2])not in['E1/W1','E4/E5'])or group(*x[:2])==gr]
  out[gr]={}
  for lag in list(range(17,33))+['17-24','25-32','17-32']:
   aa=[x for x in vv if (x[3]==lag if isinstance(lag,int)else int(lag.split('-')[0])<=x[3]<=int(lag.split('-')[1]))];events=set();by=collections.defaultdict(list)
   for i,j,t,g in aa:
    gi=min(k for k in range(9)if k==i or S.FORK.get(tuple(sorted((i,k))),-1)>t);gj=min(k for k in range(9)if k==j or S.FORK.get(tuple(sorted((j,k))),-1)>t)
    events.add((t,min(gi,gj),max(gi,gj)));by[t].append((i,j))
   rank=0
   for t,edges in by.items():
    u=R.UF(9);vs=set()
    for i,j in edges:u.union(i,j);vs.update([i,j])
    rank+=len(vs)-len({u.root(i)for i in vs})
   out[gr][str(lag)]=dict(raw=len(aa),event=len(events),rank=rank)
 return out
def kernel_add(q,agg):
 pt,ct=q['pt'],q['S'];supply=collections.Counter()
 for i,j,f in S.TREE:
  d=0
  for t in range(f,min(L[i],L[j],f+33)):
   g=t-f
   if 9<=g<=32:
    b=3 if g<=16 else 4;e=pt[i][t]==pt[j][t];ret=ct[i][t]==ct[j][t];db='1-4'if d<=4 else'5-12'if d<=12 else'13+'
    for key in [(str(b),db,'tied'if e else'unequal'),(str(b),'d='+str(d),'tied'if e else'unequal'),('g='+str(g),'d='+str(d),'tied'if e else'unequal')]:agg[key][0]+=1;agg[key][1]+=ret
    supply[b,'tie'if e else'unequal']+=1
   d+=pt[i][t]!=pt[j][t]
 return supply
def kernel_summary(agg,n):
 result={'/'.join(k):dict(n=v[0],returns=v[1],rate=v[1]/v[0],exact95=interval(v[1],v[0]))for k,v in sorted(agg.items())if v[0]}
 ar={}
 for b,target in [(3,17),(4,34)]:
  bins=[(k,v)for k,v in agg.items()if k[0]==str(b)and k[1]in['1-4','5-12','13+']];ties=sum(v[0]for k,v in bins if k[2]=='tied');unequal=sum(v[0]for k,v in bins if k[2]=='unequal');urk=sum(v[1]for k,v in bins if k[2]=='unequal');trk=sum(v[1]for k,v in bins if k[2]=='tied')
  need=(target*n-urk)/ties if ties else None
  ar[str(b)]=dict(target=target,tied_supply_per_block=ties/n,unequal_supply_per_block=unequal/n,unequal_returns_per_block=urk/n,tied_returns_per_block=trk/n,measured_tied_rate=trk/ties if ties else None,required_mean_tied_rate_with_unequal_held=need,required_tied_rate_with_chance_unequal=(target*n-unequal/83)/ties if ties else None,at_d={})
  for db in ['1-4','5-12','13+']:
   v=agg.get((str(b),db,'tied'),[0,0]);ar[str(b)]['at_d'][db]=dict(n=v[0],returns=v[1],required_rate_if_only_this_bucket_changes=(target*n-urk-(trk-v[1]))/v[0]if v[0]else None)
 return dict(tables=result,arithmetic=ar,scope='d counts differences on [fork,tested_clock), including fork; tied/unequal is at tested clock. Exact intervals are descriptive, histories within a block correlated.')
def run():
 clock('stage1_before');assert read(D/'STAGE0_CHECKPOINT.json')['passed'];native();rs=list(rows(SAVED/'rows.jsonl'));by=collections.defaultdict(list)
 for r in rs:by[r['id']].append(r)
 cells={a:raw_summary(v)for a,v in sorted(by.items())}
 expected={'R_6_3_W2':([4,11,18,21,16],[58,315,313,250,220,88],65,4),'K0_W2':([14,13,16,20,18],[92,395,365,8,7,2],3,0),'K0_W1':([11,8,11,15,18],[13,114,108,19,12,2],13,0),'K0_F1':([6,6,8,12,17],[5,41,39,14,10,1],13,0),'TWIN41_W2':([4,11,18,19,14],[7,66,65,50,42,10],49,2)}
 checks=[]
 for a,(mb,cc,cm,cml)in expected.items():
  actual=[cells[a][k]for k in ['medians','cuts','CM','CM_LATE4']];e=[mb,cc,cm,cml];checks.append(dict(cell=a,expected=e,actual=actual,confirmed=actual==e))
 nullchecks=[dict(cell=a,LATE4=c['cuts'][1],within_claim_1_to5=1<=c['cuts'][1]<=5)for a,c in cells.items()if a.endswith('_NULL')]
 save('SAVED_CENSUS.json',dict(role='DESCRIPTIVE',cells=cells,owner_checks=checks,null_checks=nullchecks,all_owner_counts_confirmed=all(x['confirmed']for x in checks)and all(x['within_claim_1_to5']for x in nullchecks),new_cipher_draws=0))
 receipt=read(ROOT/'results/eye_return_ties_20261030/SITES.json');eye=[];mapnodes={p for a,b in S.MAP for p in[a,b]}
 for i,j,t in receipt['all_sites']:
  g=t-S.FORK[i,j]
  if 17<=g<=32:eye.append((i,j,t,g))
 assert len(eye)==34
 ec=site_counts(eye);save('EYE_LATE_ANATOMY.json',dict(role='DESCRIPTIVE',counts=ec,sites=[dict(i=i,j=j,pair=NAMES[i]+'/'+NAMES[j],clock=t,lag=g,group=group(i,j),map_sides=int(OFF[i]+t in mapnodes)+int(OFF[j]+t in mapnodes))for i,j,t,g in eye],raw_Eye_read=False))
 agg={a:collections.defaultdict(lambda:[0,0])for a in ARMS};an={a:[]for a in ARMS};gaps={a:[]for a in ARMS};sup={a:collections.Counter()for a in ARMS};seen=collections.Counter();ids=[];full=[]
 for q in rows(SAVED/'packets.jsonl'):
  a=q['id']
  if a not in ARMS or seen[a]>=256:continue
  seen[a]+=1;ss=[]
  for i,j,f in S.TREE:
   for g in range(17,33):
    t=f+g
    if t<min(L[i],L[j])and q['S'][i][t]==q['S'][j][t]:ss.append((i,j,t,g))
  an[a].append(site_counts(ss));sup[a].update(kernel_add(q,agg[a]));gaps[a].append([sum(body[t]==body[t+g]for body in q['S']for t in range(len(body)-g))for g in range(17,33)])
  r=next(r for r in by[a]if r['trial']==q['trial']);z=augment(r,q['S']);full.append(z);ids.append(dict(trial=q['trial'],id=a,packet_object_hash=digest(q),source_hash=q['source_hash']))
  if sum(seen.values())%128==0:clock('stage1_saved_progress',counts=dict(seen))
  if all(seen[a]==256 for a in ARMS):break
 assert dict(seen)=={a:256 for a in ARMS}
 mids={a:{gr:{lag:{metric:dict(Eye=target[metric],midrank=(sum(x[gr][lag][metric]<target[metric]for x in an[a])+.5*sum(x[gr][lag][metric]==target[metric]for x in an[a]))/256,distribution=desc([x[gr][lag][metric]for x in an[a]]))for metric in ['raw','event','rank']}for lag,target in ll.items()}for gr,ll in ec.items()}for a in ARMS}
 save('EYE_SUBBIN_MIDRANKS.json',dict(role='DESCRIPTIVE',blocks=256,cells=mids,source_order='first256 saved trials,128EN128FI',objects=ids))
 save('TIE_KERNEL_TABLES.json',dict(role='DESCRIPTIVE',blocks_per_cell=256,cells={a:kernel_summary(agg[a],256)for a in ARMS},finite_conditioning='saved766 source/key priors; no new machine drawn; no population test'))
 er=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json');available=sorted(map(int,er['pooled']));save('GAP_SPECTRUM.json',dict(role='DESCRIPTIVE',Eye_status='UNAVAILABLE_17_TO32',genuine_external_blocker='Authorized committed EYE_GAPS receipt stores only gaps2..12. Full within-body17..32 cannot be regenerated without forbidden raw Eye access; no inference from cross-message sites substitutes.',available_Eye_gaps=available,Omega_status='NOT_COMPUTABLE_FROM_AUTHORIZED_RECEIPTS',synthetic={a:dict(n=256,each_gap={str(g):desc([x[g-17]for x in gaps[a]])for g in range(17,33)},total=desc([sum(x)for x in gaps[a]]))for a in ARMS}))
 save('SAVED_MERGED_256.json',dict(role='DESCRIPTIVE',cells={a:dict(n=256,S2=desc([r['S2']for r in full if r['id']==a]),J=desc([r['J']for r in full if r['id']==a]),M=desc([r['M']for r in full if r['id']==a]),endpoints={f:ev(r[f]for r in full if r['id']==a)for f in ['MF','CMm','CMm5','LATE4','LCM','RUN5']})for a in ARMS}))
 checkpoint('stage1',passed=True,counts_confirmed=all(x['confirmed']for x in checks),saved_rows=len(rs),kernel_blocks=dict(seen),Eye_bin4=34,Eye_gap17to32='UNAVAILABLE')
if __name__=='__main__':run()
