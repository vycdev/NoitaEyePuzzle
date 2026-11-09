"""Repeated frozen zero-bit entrance-law rounds; no Eye access on import."""
from sh1223_transport_root import *
from sh1223_stage1 import spans
from sh1223_geometry import iid_packet,union_geometry
from sh1223_sources import source_packet
from sh1223_stat import geometry,eligible
import numpy as np
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def feats(ct):
 a=np.asarray([r[:49]for r in ct]);hit=a[AA,TT]==a[BB,TT];bins=np.searchsorted([4,8,16,24,36,48],DD);side=np.asarray([NAMS[a].startswith('east')==NAMS[b].startswith('east')for a,b in zip(AA,BB)]);sub=np.asarray([0 if b<3 else 1 if a>=3 else 2 for a,b in zip(AA,BB)])
 return [int(hit.sum()),*[int(hit[bins==j].sum())for j in range(6)],int(hit[side].sum()),int(hit[~side].sum()),*[int(hit[sub==j].sum())for j in range(3)],sum(pattern(ct[a][u:u+n])==pattern(ct[b][v:v+n])for a,u,b,v,n in spans())]
def mask(ct):return [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
def metrics(ct):
 counts=collections.Counter(sum(ct,[]));return dict(labels=len(counts),no_doubles=all(a!=b for row in ct for a,b in zip(row,row[1:])),forks=all(next((t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y),min(L[a],L[b]))==f for (a,b),f in F.items()),mask=mask(ct),isomorphs=feats(ct)[-1],nonliteral=any(ct[a][u:u+n]!=ct[b][v:v+n]for a,u,b,v,n in spans()),max_count=max(counts.values()),chi83=83/1027*sum(x*x for x in counts.values())-1027)
def unary(d):
 hist={0:[]};outputs=[]
 for t in range(49):
  if t in [0,28,36]:hist={0:next(iter(hist.values()))}
  em={};nxt={}
  for s,h in hist.items():
   for a in range(27):em.setdefault(emit(d,0,0,t,s,a),h+[a]);nxt.setdefault(advance(d['index'],s,a),h+[a])
  outputs.append(em);hist=nxt
  if t and (both:=outputs[t-1].keys()&outputs[t].keys()):
   g=min(both);pt=[outputs[t-1][g],outputs[t][g]];ct=encode(d,0,list(range(83)),pt);assert ct[0][-1]==ct[1][-1]
   p=G/'answers'/('unary_'+d['name']+'.json');write(p,dict(plaintext=pt,ciphertext=ct,key=0));return dict(status='WITNESS',clock=t-1,other_clock=t,artifact=pin(p))
 return dict(status='NO_WITNESS_FIXED_KEY')
def witness(d,cap=60):
 tick=time.monotonic();cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));adj={x:set()for x in roots}
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 rng=random.Random(1223250000+d['transport_round']*100+d['index']);key,sigma=draw(1223255000+d['transport_round']*100+d['index'],d);v={}
 for x in roots:v[x]=rng.choice([a for a in range(27)if all(v.get(y)!=a for y in adj[x])])
 def evaluate():
  pt=[[v[x]for x in row]for row in cc];ct=encode(d,key,sigma,pt);bad=[];freq=collections.Counter(sum(ct,[]));high=[]
  for b,row in enumerate(ct):
   for t,g in enumerate(row):
    if t and g==row[t-1]:bad.extend([cc[b][t],cc[b][t-1]])
    if freq[g]>13:high.append(cc[b][t])
  chi=83/1027*sum(x*x for x in freq.values())-1027;score=20*len(bad)+max(0,chi-180)+20*(83-len(freq))+5*sum(max(0,n-35)for n in freq.values())
  return score,bad,high,pt,ct,chi
 cur=evaluate();steps=0;best=cur[0]
 while time.monotonic()-tick<cap:
  if cur[0]<1e-9:
   m=metrics(cur[4]);assert m['labels']==83 and m['no_doubles'] and m['forks'] and m['mask'] and m['isomorphs']==18 and m['nonliteral'] and m['chi83']<=180+1e-9 and m['max_count']<=35;assert replay(d,key,sigma,cur[3])==cur[4]
   p=G/'answers'/('witness_'+d['name']+'.json');write(p,dict(host=d,key=key,sigma=sigma,plaintext=cur[3],ciphertext=cur[4]));return dict(status='WITNESS',seconds=time.monotonic()-tick,steps=steps,metrics=m,artifact=pin(p))
  x=rng.choice(cur[1]or cur[2]or roots);old=v[x];v[x]=rng.choice([a for a in range(27)if a!=old and all(v[y]!=a for y in adj[x])]);nxt=evaluate();temp=.5+5*(1-steps%800/800)
  if nxt[0]<=cur[0]or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
  else:v[x]=old
  steps+=1;best=min(best,cur[0])
 return dict(status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,steps=steps,best=best,remaining=cur[0])
def freeze(round_number):
 clock('stage4_round_freeze:'+str(round_number));assert read(R/'CROSSCHECK1223.json')['status']=='PASS','CLEANROOM_NOT_COMPLETE'
 ds=[]
 for d in designs():
  if d['index']not in [2,6,10,12,13,15]:continue
  d.update(base_host=d['name'],name=d['name']+'__V_FREE_TRANSPORT'+str(round_number),variant='V_FREE',transport_round=round_number,added_bits=0,reset='BOS,28,36 only; state and clock never reset at copy entrances',entrance_law='Public body rotation and deterministic no-double bipartite image transport; current image transported, never replaced by atlas-clock0.',copy_skeleton='S2c d5a68d1cc');ds.append(d)
 dump('ROUND_FREEZE1223_'+str(round_number),dict(utc=utc(),round=round_number,hosts=ds,law=pin(ROOT/'scripts/sh1223_transport.py'),root=pin(ROOT/'scripts/sh1223_transport_root.py'),solver=pin(ROOT/'scripts/sh1223_transport_solver.py'),campaign=pin(ROOT/'scripts/sh1223_transport_campaign.py'),model_scope='Entrance-law extensions of the six1216hosts, fixed original atlas/state rules. No new whole host or unknown mechanical bit. Disclosed design selection on already-known Eye framing; no held-out claim.',counting=read(R/'VARIANT_PROTOCOL1223.json')['counting'],construction='Precompute every16orientation/9body table. Failure to find a full83-slot transport drops the whole variant, not selected keys.',copy_screen='200freshS2c-conditioned iid plants; all18retained pair spans isomorphic and at least one nonliteral per packet,200/200 required.',admission='Same1216first12features, S2c-only13thfeature;200EN+200FI, both targets inside2.5–97.5bands and>=10joint+mask; unaryF and complete physical witness chi83<=180.',root_rule='Only admitted variants:200freshunconditioned source plants known/unknown roots, then namedEye_PFXWORD7 and8ownPARENTS1223,all16orientations.',Eye_access='Named root calls only after this pushed freeze. R Eye needs separate owner gate and actual freeze; no gate bypass for a new entrance-law round.',retention='Eye survivors first; allV_FREE, then1216proposal order;max3.',seeds=dict(copy=1224100000+round_number*10000,admission=1224200000+round_number*10000,root=1224300000+round_number*10000),budgets=dict(physical_seconds=60,pilot_seconds=1800,gate_cap='min(3600,8*slowerpilot)',Eye_seconds=3600),stage4_stop='No launch unless fullcap plus1500scloseout fits; any gate also reserves3600sEye. Every cap UNKNOWN; no frozen cap shortening.'))
 checkpoint('stage4 round'+str(round_number)+' zero-bit continuous entrance-transport freeze')
def run_round(round_number):
 clock('stage4_round:'+str(round_number));freeze=read(R/('ROUND_FREEZE1223_'+str(round_number)+'.json'));rows=[];screen=[]
 for d in freeze['hosts']:
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<1590:
   rows.append(dict(name=d['name'],admitted=False,status='UNRUN_TIME_LIMIT',reason='Full60sphysical witness plus stage overhead cannot fit before25mincloseout.'));continue
  clock('transport_construction:'+d['name']);disk('transport_construction:'+d['name']);rec=dict(name=d['name'],index=d['index'],round=round_number)
  try:
   for k in range(16):
    for b in range(9):body_atlases(d['index'],k,b,round_number)
   rec['construction']='ALL16_KEYS_DEFINED'
  except ValueError as error:
   rec.update(construction='NO_PERFECT_TRANSPORT',reason=str(error),admitted=False);rows.append(rec);dump('ROUND_PROGRESS1223_'+str(round_number),dict(rows=rows));continue
  bulk=[]
  for j in range(200):
   pt=iid_packet(freeze['seeds']['copy']+j);k,s=draw(freeze['seeds']['copy']+1000+d['index']*1000+j,d);ct=encode(d,k,s,pt);ok=feats(ct)[-1]==18;nl=any(ct[a][u:u+n]!=ct[b][v:v+n]for a,u,b,v,n in spans());bulk.append([ok,nl])
  pp=G/'outputs'/('copy_'+d['name']+'.json');write(pp,bulk);rec['copy_screen']=dict(n=200,isomorphic=sum(x[0]for x in bulk),nonliteral=sum(x[1]for x in bulk),joint=sum(all(x)for x in bulk),artifact=pin(pp))
  if not all(all(x)for x in bulk):rec.update(admitted=False,reason='COPY_SCREEN_FAIL');rows.append(rec);continue
  languages={}
  for li,lang in enumerate(['EN','FI']):
   panel=[x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='panel'];vv=[];mm=[]
   for j in range(200):
    seed=freeze['seeds']['admission']+d['index']*10000+li*1000+j;pt,prov=source_packet(lang,seed,book=panel[j%len(panel)]);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt);vv.append(feats(ct));mm.append(mask(ct))
   a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');target_ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);joint=int(np.sum(inside&mm))if target_ok else 0;p=G/'outputs'/('admission_'+d['name']+'_'+lang+'.json');write(p,dict(features=vv,masks=mm));languages[lang]=dict(joint=joint,bands=list(map(list,zip(lo.tolist(),hi.tolist()))),target_misses=[j for j in range(13)if not lo[j]<=TARGET[j]<=hi[j]],artifact=pin(p))
  rec['languages']=languages;rec['unary']=unary(d);rec['physical']=witness(d);rec['admitted']=all(x['joint']>=10 for x in languages.values())and rec['unary']['status']=='WITNESS'and rec['physical']['status']=='WITNESS';rows.append(rec);dump('ROUND_PROGRESS1223_'+str(round_number),dict(rows=rows));print('TRANSPORT_ADMISSION',d['name'],rec['admitted'],[(k,v['joint'])for k,v in languages.items()],flush=True)
  if not rec['admitted']:continue
  controls=[]
  for j in range(200):
   rng=random.Random(freeze['seeds']['root']+d['index']*1000+j);pt=[[rng.randrange(27)for _ in range(n)]for n in L];k,s=draw(freeze['seeds']['root']+9000000+d['index']*1000+j,d);ct=encode(d,k,s,pt);known,_=keyroot(d,k,ct);unknown=root(d,ct);assert known['status']=='SURVIVES'and unknown['status']=='SURVIVES';controls.append(dict(case=j,key=k,known=known['status'],unknown=unknown['status']))
  pp=G/'outputs'/('root_controls_'+d['name']+'.json');write(pp,controls)
  old=read(ROOT/'results/pfxsplit_1209_20261108/SEAL_Eye_PFXWORD7.json')['input'];assert pin(ROOT/old['path'])==old;packets=[('Eye',read(ROOT/old['path'])['ct'])]+[(f'parent{j}',read(G/'inputs'/f'parent{j}.json')['ct'])for j in range(8)];rr=[]
  for name,ct in packets:
   disk('root:'+d['name']+':'+name);r=root(d,ct,True);path=G/'outputs'/('root_'+d['name']+'_'+name+'.json');write(path,r);rr.append(dict(packet=name,status=r['status'],seconds=r['seconds'],keys_tested=r['keys_tested'],death_certificate=pin(path)if r['status']=='REJECTS'else None,artifact=pin(path)))
  eye=rr[0]['status'];parents=collections.Counter(x['status']for x in rr[1:]);contrast=(eye=='SURVIVES'and parents['REJECTS']>=6)or(eye=='REJECTS'and parents['SURVIVES']>=6);screen.append(dict(name=d['name'],Eye=eye,parent_counts=dict(parents),EYE_CONTRAST1223=contrast,packets=rr,root_controls=pin(pp)))
  print('TRANSPORT_ROOT',d['name'],eye,dict(parents),contrast,flush=True)
 ranked=sorted(screen,key=lambda x:(x['Eye']!='SURVIVES',NAMES.index(x['name'].split('__')[0])));retained=[x['name']for x in ranked[:3]]if any(x['Eye']=='SURVIVES'for x in screen)else []
 result=dict(utc=utc(),round=round_number,rows=rows,admitted=[x['name']for x in rows if x.get('admitted')],roots=screen,retained=retained,EYE_CONTRAST1223=any(x['EYE_CONTRAST1223']for x in screen));dump('ROUND1223_'+str(round_number),result);checkpoint('stage4 round'+str(round_number)+' admission root and contrast verdicts');return result
if __name__=='__main__':freeze(int(sys.argv[2]))if sys.argv[1]=='freeze'else run_round(int(sys.argv[2]))
