"""Strict per-span SWAP tail, with frozen synthetic prerequisites first."""
from cg1226_common import *
def tail():
 clock('stage3_tail');label=read(R/'DEATH1226.json')['label']
 if label=='TRANSPORT_CORE':
  # The finite hidden transport branch is an additional fitted-key model and
  # must have a whole fresh pilot+gate budget. No hidden key gets an Eye bypass.
  remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds();dump('H_TRANSPORT1226_DEFERRED',dict(utc=utc(),status='DEFERRED_TIME_LIMIT',remaining=remaining,reason='Stage2queueexhaustedwhole-callgatebudget; hiddenmenu200controls,1800spilot, freshgateand3600sEye cannotfit. NoEye readunderhiddenkeymodel.',menu='1223rounds1..9 times83publicbodyrotations;747choices,log2(747)bits; exactimplementationrequiresnewfrozenprotocol.'));checkpoint('stage3 hidden transport full-budget deferral');return
 from cg1226_strict_controls import designs,all_tables,encode,independent,strict,source_packet,draw,root,keyroot,spans,ABC,L,G,R,OLD
 from cg1226_geometry import iid_packet,union_geometry
 from cg1226_stat import geometry,eligible
 import numpy as np
 remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining<1800:dump('STRICT1226_DEFERRED',dict(utc=utc(),remaining=remaining,status='DEFERRED_TIME_LIMIT',reason='Full300sstrictprecheck+25mincloseoutcannotfit.'));checkpoint('stage3 strict transport time deferral');return
 d=designs()[13];d.update(name='SWAP_REGISTER83__V_FREE_STRICT1226',variant='V_FREE',transport_round=1226,added_bits=0,strict_nonidentity=True)
 dump('STRICT_FREEZE1226',dict(utc=utc(),host=d,model=pin(ROOT/'scripts/cg1226_strict_transport.py'),root=pin(ROOT/'scripts/cg1226_strict_root.py'),solver=pin(ROOT/'scripts/cg1226_strict_solver.py'),seed_base=1226003000000,copy_controls=200,physical_witness_cap=60,precheck_cap_seconds=300,public_constructor_cap_seconds=120,public_construction='Greedybipartitematching; ifitblocksafuturebody, deterministic27-edge-colorfactorizationofan83x83regularbipartitepublicmultigraph; no puzzletext,noCPpublictablefit. All16tablesdefinedandpinnedbeforedependentinputcalls.',admission='200EN+200FI same13featuresandmask1223; target in2.5..97.5marginalsand>=10joint+mask/language, literalphysicalwitness chi83<=180,maxcount<=35,83labels,nodoubles. All18spansmustnonliteral inall200controls.',root='Onlyafteradmission: Eye+8pinnedparents at all16orientations, 200supplied/unknownrootcontrols. Strictper-spannonidentity is afullpacketinputrule; matchednulls preserveit. Dropcandidatebeforepilot/gate ifEye rootrejects.',pilot='Onlyafteradmission/root: twofreshEN/FIplants+matchednull,1800sequalcap,POWEREDboth>=98%+equivalencewith exactreencryption andnullUNSAT.',gate='OnlyifPOWERED: fourfresh2EN2FIplants+fourmatchednulls; min3600,8*slowerpilot; ownergateunchanged; onefrozenEyeRifPASSandfullcapsfit.',source_law='OriginalS2csegmentedsource, no source rejectionconditioning. Strictnonidentity enforcedbypublicencoderforanyletterandstate.'))
 checkpoint('STRICT_FREEZE1226 zero-bit per-span SWAP transport')
 tick=time.monotonic();stop=min(tick+300,tick+(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()-1500)
 def expired(stage,margin=30):
  if time.monotonic()+margin<stop:return False
  dump('STRICT_PRECHECK_TIME1226',dict(utc=utc(),status='INCOMPLETE_TIME_LIMIT',stage=stage,reason='Fullnextprecheckcallplus25mincloseoutmustfit; noadmissionorgatecredit.'))
  checkpoint('strict precheck full-call time limit');return True
 # A bounded owned helper builds all public tables before any plant. It
 # contains no Eye bytes, corpus or key-recovery input.
 built=run([PY,'scripts/cg1226_strict_transport.py'],'strict_public_tables',120)
 if built['code']!=0:
  dump('STRICT1226',dict(utc=utc(),status='PUBLIC_CONSTRUCTION_FAILED_OR_CAPPED',call=built,family_excluded=False));checkpoint('strict public construction prerequisite');return
 for key in range(16):all_tables(key)
 controls=[]
 for j in range(200):
  if expired('positive_control:'+str(j)):return
  pt=iid_packet(1226003000000+j);key,sigma=draw(1226003100000+j,d);ct=encode(d,key,sigma,pt);z=strict(ct);assert z['strict_all']and z['isomorphic']==18;assert independent(d,key,sigma,pt)==ct;assert root(d,ct)['status']=='SURVIVES'and keyroot(d,key,ct)[0]['status']=='SURVIVES';controls.append(z)
 dump('STRICT_CONTROLS1226',dict(status='PASS',plants=200,strict_spans=3600,all_defined_keys=16,physical_reencryption=True))
 names,forks,edges=geometry();cells=eligible(9,forks,edges);target=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);languages={};witness=None
 def features(ct):
  hits=[ct[a][t]==ct[b][t]for a,b,t,delta in cells];bins=[next(i for i,e in enumerate([4,8,16,24,36,48])if delta<=e)for a,b,t,delta in cells];same=[names[a].startswith('east')==names[b].startswith('east')for a,b,t,delta in cells];sub=[0 if b<3 else 1 if a>=3 else 2 for a,b,t,delta in cells]
  return [sum(hits),*[sum(h for h,b in zip(hits,bins)if b==j)for j in range(6)],sum(h for h,s in zip(hits,same)if s),sum(h for h,s in zip(hits,same)if not s),*[sum(h for h,s in zip(hits,sub)if s==j)for j in range(3)],strict(ct)['isomorphic']]
 for li,lang in enumerate(['EN','FI']):
  vv=[];mm=[];books=[x['book']for x in read(R/'SOURCES1226.json')['books']if x['language']==lang]
  for j in range(200):
   if expired('admission:'+lang+':'+str(j),2):return
   clock('strict_admission');seed=1226003200000+li*1000+j;pt,prov=source_packet(lang,seed,book=books[j%2]);key,sigma=draw(seed+100000,d);ct=encode(d,key,sigma,pt);vv.append(features(ct));mm.append([a==b for a,b in zip(ct[0][:49],ct[1][:49])]==[True]*24+[False]*4+[True]*4+[False]*4+[True]*13);freq=collections.Counter(sum(ct,[]));chi=83/1027*sum(x*x for x in freq.values())-1027
   if witness is None and len(freq)==83 and max(freq.values())<=35 and chi<=180 and all(a!=b for row in ct for a,b in zip(row,row[1:])):witness=dict(host=d,key=key,sigma=sigma,plaintext=pt,ciphertext=ct)
  a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=target)&(target<=hi)));joint=int(np.sum(np.all((lo<=a)&(a<=hi),axis=1)&mm))if ok else 0;languages[lang]=dict(joint=joint,target_misses=[i for i in range(13)if not lo[i]<=target[i]<=hi[i]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))));write(G/'outputs'/('strict_admission_'+lang+'.json'),dict(features=vv,masks=mm))
 if witness is None:
  if expired('physical_witness',60):return
  clock('strict_physical_witness');cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));adj={x:set()for x in roots}
  for a,b in neq:adj[a].add(b);adj[b].add(a)
  rng=random.Random(1226003300000);key,sigma=draw(1226003301000,d);v={}
  for x in roots:v[x]=rng.choice([a for a in range(27)if all(v.get(y)!=a for y in adj[x])])
  def evaluate():
   pt=[[v[x]for x in row]for row in cc];ct=encode(d,key,sigma,pt);bad=[];freq=collections.Counter(sum(ct,[]));high=[]
   for b,row in enumerate(ct):
    for t,g in enumerate(row):
     if t and g==row[t-1]:bad.extend([cc[b][t],cc[b][t-1]])
     if freq[g]>13:high.append(cc[b][t])
   chi=83/1027*sum(x*x for x in freq.values())-1027
   return 20*len(bad)+max(0,chi-180)+20*(83-len(freq))+5*sum(max(0,n-35)for n in freq.values()),bad,high,pt,ct
  cur=evaluate();tick=time.monotonic();steps=0
  while time.monotonic()-tick<60:
   if cur[0]<1e-9:
    assert strict(cur[4])['strict_all'];assert independent(d,key,sigma,cur[3])==cur[4];witness=dict(host=d,key=key,sigma=sigma,plaintext=cur[3],ciphertext=cur[4]);write(G/'answers/strict_physical_witness.json',witness);break
   x=rng.choice(cur[1]or cur[2]or roots);old=v[x];v[x]=rng.choice([a for a in range(27)if a!=old and all(v[y]!=a for y in adj[x])]);nxt=evaluate();temp=.5+5*(1-steps%800/800)
   if nxt[0]<=cur[0]or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
   else:v[x]=old
   steps+=1
 admitted=all(x['joint']>=10 for x in languages.values())and witness is not None;dump('STRICT_ADMISSION1226',dict(utc=utc(),admitted=admitted,languages=languages,physical_witness=witness is not None));checkpoint('stage3 strict SWAP admission')
 if not admitted:return
 # This model's CP pilot/root/gate needs whole frozen budgets, never partial calls.
 if expired('root_and_pilot',60):return
 from cg1226_strict_campaign import continue_strict
 continue_strict(d,witness)
if __name__=='__main__':tail()
