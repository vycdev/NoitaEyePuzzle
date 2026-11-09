"""Literal reduced puzzle oracle and full supplied-key/state/fault controls."""
from ac1217_engine import *
from ac1217_sources import source_packet
SKELETON=read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels'];SK=SKELETON['S2']
def ties_hold(pt,ties):return all(len({pt[b][t]for b,t in cl if b<len(pt)and t<len(pt[b])})<=1 for cl in ties)
def literal(d,ct,keys,allowed,ties):
 out=set();cells=[(b,t)for b,r in enumerate(ct)for t in range(len(r))]
 for k in keys:
  for aa in itertools.product(allowed,repeat=len(cells)):
   pt=[[0]*len(r)for r in ct]
   for(b,t),a in zip(cells,aa):pt[b][t]=a
   if not ties_hold(pt,ties):continue
   sites=encode(d,k,list(range(83)),pt);forward={};inverse={};ok=True
   for rr,gg in zip(sites,ct):
    for x,g in zip(rr,gg):
     if(x in forward and forward[x]!=g)or(g in inverse and inverse[g]!=x):ok=False;break
     forward[x]=g;inverse[g]=x
    if not ok:break
   if ok:out.add(str(k)+'|'+''.join(str(a)+','for a in aa))
 return out

def controls(d):
 clock('controls:'+d['name']);disk('controls:'+d['name']);entries=[];expected={};receipts=[]
 for j in range(12):
  rng=random.Random(1217330000+1000*d['index']+j);pt=[[rng.randrange(2)for _ in range(3)]for _ in range(2)];k=rng.randrange(3);sigma=rng.sample(range(83),83);ct=encode(d,k,sigma,pt)
  if j%3==2:ct[1][2]=(ct[1][2]+1)%83
  ties=[[[0,0],[1,0]]]if j%2 else[];keys=list(range(3));tag=f'ctrl_{d["name"]}_tiny{j}';expected[tag]=literal(d,ct,keys,[0,1],ties);entries.append((tag,dict(host=d,ct=ct,keys=keys,alphabet=[0,1],ties=ties,enumerate=True),30))
 oo=wave(entries,'reduced_'+d['name'])
 for tag,o in oo.items():
  got=set(o.get('projected_solutions',[]));assert o['status']=='UNSAT'and got==expected[tag],('REDUCED_MISMATCH',tag,o,expected[tag]);receipts.append(dict(tag=tag,status='PASS',projected_solutions=len(got),seconds=o['seconds']))
 b=next(x['book']for x in read(R/'SOURCES1217.json')['books']if x['language']=='EN'and x['role']=='calibration');pt,pr=source_packet('EN',1217340000+d['index'],book=b);key,sigma=draw(1217341000+d['index'],d);ct=encode(d,key,sigma,pt);assert replay(d,key,sigma,pt)==ct
 base=dict(host=d,ct=ct,keys=[key],sigma=sigma,ties=SK);pref='ctrl_'+d['name'];entries=[(pref+'_supplied',base,30),(pref+'_wrongcopy',base|dict(ties=SKELETON['WRONG_SHIFT_COPY']),30)]
 assert not ties_hold(pt,SKELETON['WRONG_SHIFT_COPY']),'FAULT_NOT_PROVED'
 crib=[[-1]*n for n in L];crib[0][0]=(pt[0][0]+1)%27;entries.append((pref+'_wrongletter',base|dict(crib=crib),30))
 mutant=[list(r)for r in ct];mutant[0][0]=sigma[atlas(d['index'],key,0)[82]];entries.append((pref+'_ciphermutant',base|dict(ct=mutant),30));mutant_state=1 if d['law']=='CARRY'else next(s for s in range(d['states'])if context(d,s)!=context(d,0));entries.append((pref+'_statemutant',base|dict(root_state=mutant_state),30))
 contrasts=[]
 for j in range(4):
  lang='EN'if j<2 else'FI';bbanks=[x['book']for x in read(R/'SOURCES1217.json')['books']if x['language']==lang and x['role']=='contrast'];audit=read(R/'SOURCE_LANGUAGE_AUDIT1217.json')if(R/'SOURCE_LANGUAGE_AUDIT1217.json').exists()else{};bbanks=[b for b in bbanks if b not in audit.get('invalid_for_future_FI',[])];bb=bbanks[j%len(bbanks)];pp,prov=source_packet(lang,1217350000+d['index']*100+j,book=bb);kk,ss=draw(1217355000+d['index']*100+j,d);cc=encode(d,kk,ss,pp);assert ties_hold(pp,SK)and replay(d,kk,ss,pp)==cc
  ap=G/f'answers/contrast_{d["name"]}_{j}.json';ip=G/f'inputs/contrast_{d["name"]}_{j}.json';write(ap,dict(host=d,key=kk,sigma=ss,plaintext=pp,ciphertext=cc,provenance=prov,language=lang));write(ip,dict(host=d,ct=cc,ties=SK));contrasts.append(dict(answer=pin(ap),packet=pin(ip)));entries.append((pref+f'_contrast{j}',dict(host=d,ct=cc,keys=[kk],sigma=ss,ties=SK),30))
 out=wave(entries,'full_controls_'+d['name']);passed=True;full=[]
 for tag,o in out.items():
  ispos=tag.endswith('_supplied')or'_contrast'in tag;required='SAT'if ispos else'UNSAT'
  if ispos:
   spec=read(G/f'inputs/{tag}.json');verify(o,d,spec['ct'],SK)
   expectedpt=pt if tag.endswith('_supplied')else read(ROOT/contrasts[int(tag[-1])]['answer']['path'])['plaintext'];passed&=o['status']=='SAT'and o['plaintext']==expectedpt
  else:passed&=o['status']=='UNSAT'
  full.append(dict(tag=tag,status=o['status'],required=required,seconds=o['seconds'],correct=1027 if ispos and o['status']=='SAT'and o['plaintext']==expectedpt else None))
 result=dict(name=d['name'],status='PASS'if passed else'FAILED_CONTROL',reduced=receipts,full=full,contrasts=contrasts,supplied_cells=1027,wrongcopy_proved=True,wrongletter_proved=True,ciphertext_mutant='At BOS atlas slot82 lies outside all81 stencil slots; impossible even with any memory context under supplied naming/key.',state_mutant='Reset memory is changed from0 to the first state with a different emitted context, with full key fixed. BOS source inverse has a different stencil context, so no legal letter can emit the same glyph.',engine=pin(ROOT/'scripts/ac1217_solver.cpp'),binary=pin(G/'solver'))
 dump('CONTROLS1217_'+d['name'],result);return result
if __name__=='__main__':
 ds=read(R/'HYBRIDS1217.json')['hosts'];wanted=read(R/'ROOT1217.json')['retained']
 clock('stage3_start');dump('STAGE3_START1217',dict(utc=utc(),not_after=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=50)).isoformat()))
 for d in ds:
  if d['name']in wanted:
   rr=controls(d);print(d['name'],rr['status'],flush=True)
 checkpoint('stage3 S2 atlas port reduced full-key fault mutant and legal-contrast controls')
