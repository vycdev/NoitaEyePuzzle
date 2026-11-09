"""Frozen true/paired-decoy power pilot, sealed before exact-answer grading."""
from cw1237_common import *
from cw1237_adapter import spec,audit
from cw1237_sources import natural_packet,segment_shuffle
from cw1237_transport import draw,encode
from cw1237_verify import verify
from cw1237_runtime import call,grade

def freeze():
 setup();clock('stage1_freeze');pushed('RESERVATIONS1237');audit()
 from cw1237_sources import precheck
 precheck()
 f=dict(utc=utc(),host=read(R/'PINS1237.json')['host'],sources=pin(R/'SOURCES1237.json'),reservations=pin(R/'RESERVATIONS1237.json'),sanity=dict(seed=612370000000,language='EN',cap=300,false='One changed letter at body3cell11, allother108C12cellsunchanged. Must give no qualifying output; capsUNKNOWN.',success='TrueSATexact1027cellsandindependentlegalreencryption;false0qualifiers.'),stage2=dict(seeds=list(range(612370000010,612370000014)),languages=['EN','FI','EN','FI'],rungs=[300,900],cap_rung_rule='First300s. If1or2/4exact andtruecaps, retry cappedtrueentriesandtheirpaireddecoys at900s, carryingdecidedresults. POWERED>=3/4exact1027cells and0decoyqualifiers. Certified>=98%equivalentsreportedseparately,neverpower. 50minstagebudget.',qualifier='AnySATwithindependentlegal1027cellreencryption,openingcheck and unchangedA27v3acceptance or>=98%certifiedequivalence to the plant.',workers=1,max_stage_seconds=3000),source_law='1236segmentedwholepackets, firstC12replacedbyfivewholeverbatimnaturalSPstringsjoinedonthepublictree;naturalboundaryprovenanceforall9bodies. New reserved sources only; no frozen menu strings or answers supplied to solver.',sealing='Alloutputsforarungsealedbeforeanswergrading;proceduralseparation,noOSblindingclaim.',code=[pin(p)for p in sorted((ROOT/'scripts').glob('cw1237_*.py'))],independent=pin(ROOT/'scripts/cw1237_verify.py'),A27_v3_SHA=RULE)
 dump('PILOT_FREEZE1237',f);checkpoint('stage1 unchangedscientific AST and pilotfreeze beforeplants')

def build(which):
 setup();pushed('PILOT_FREEZE1237');f=read(R/'PILOT_FREEZE1237.json');cfg=f['host'];entries=[]
 seeds=[f['sanity']['seed']]if which=='sanity'else f['stage2']['seeds'];langs=['EN']if which=='sanity'else f['stage2']['languages']
 for i,(seed,lang)in enumerate(zip(seeds,langs)):
  pt,prov=natural_packet(lang,612371000000+(0 if which=='sanity'else 1000)+i);opening=[''.join(ABC[a]for a in row[:12])for row in pt];key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);answer=dict(plaintext=pt,key=key,sigma=sig,provenance=prov,language=lang,seed=seed);verify(dict(status='SAT',**answer),ct)
  write(G/f'answers/{which}_{i}.json',answer)
  if which=='sanity':
   false=opening.copy();s=list(false[3]);s[11]=ABC[(ABC.index(s[11])+1)%27];false[3]=''.join(s);decoy=false
  else:decoy,_=segment_shuffle(opening,612372000000+i)
  for kind,ss in [('true',opening),('decoy',decoy)]:entries.append(dict(id=f'{which}_{kind}_{i}',kind=kind,plant=i,language=lang,ct=ct,opening=ss))
 write(G/f'inputs/{which}_entries.json',entries);dump(which.upper()+'_INPUT_SEAL1237',dict(utc=utc(),inputs=pin(G/f'inputs/{which}_entries.json'),answers=[pin(G/f'answers/{which}_{i}.json')for i in range(len(seeds))],solver_input='CiphertextandC12only;noanswer,key,sourcecorpus,naturalsourceprovenance.',grade_before_output_seal=False))
 return entries

def sanity():
 setup();clock('stage1_sanity_start');entries=build('sanity');end=dt.datetime.now(dt.timezone.utc)+dt.timedelta(minutes=25);rows={}
 for e in entries:rows[e['id']]=call(spec(e['ct'],e['opening']),300,e['id'],end)
 seal=G/'outputs/sanity_seal.json';write(seal,rows);dump('SANITY_OUTPUT_SEAL1237',dict(utc=utc(),outputs=pin(seal),before_answers=True));checkpoint('stage1 sanitybothoutputssealed beforegrading')
 ans=read(G/'answers/sanity_0.json');grades=[dict(id=e['id'],kind=e['kind'],**grade(rows[e['id']],e,ans))for e in entries];ok=grades[0]['exact']and not grades[1]['qualifier'];dump('SANITY1237',dict(utc=utc(),status='PASS'if ok else'FAIL',rows=grades));checkpoint('stage1 sanity '+('PASS'if ok else'FAIL'));return ok

def pilot():
 setup();clock('stage2_start');assert read(R/'SANITY1237.json')['status']=='PASS';f=read(R/'PILOT_FREEZE1237.json');start=dt.datetime.now(dt.timezone.utc);end=start+dt.timedelta(seconds=3000);entries=build('pilot');state={};rungs=[]
 for cap in(300,900):
  if cap==300:jobs=entries
  else:
   previous=rungs[-1];exact=previous['true_exact'];capped=[e['plant']for e in entries if e['kind']=='true'and state[e['id']]['status']=='CAPPED']
   if not(1<=exact<=2 and capped):break
   jobs=[e for e in entries if e['plant']in capped and state[e['id']]['status']=='CAPPED']
  unrun=[]
  for e in jobs:
   clock('stage2_rung'+str(cap))
   if(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+20))>=end:unrun.append(e['id']);continue
   state[e['id']]=call(spec(e['ct'],e['opening']),cap,e['id']+'_'+str(cap),end)
  seal=G/f'outputs/pilot_seal_{cap}.json';write(seal,state);dump('PILOT_OUTPUT_SEAL1237_'+str(cap),dict(utc=utc(),outputs=pin(seal),before_answers=True,unrun=unrun));checkpoint('stage2 '+str(cap)+' alloutputssealed beforegrading')
  grades=[]
  for e in entries:
   if e['id']not in state:grades.append(dict(id=e['id'],kind=e['kind'],plant=e['plant'],status='UNRUN',exact=False,certified_equivalent=False,qualifier=False));continue
   ans=read(G/f'answers/pilot_{e["plant"]}.json');grades.append(dict(id=e['id'],kind=e['kind'],plant=e['plant'],language=e['language'],**grade(state[e['id']],e,ans)))
  exact=sum(x['kind']=='true'and x['exact']for x in grades);eq=sum(x['kind']=='true'and x['certified_equivalent']for x in grades);dq=sum(x['kind']=='decoy'and x['qualifier']for x in grades);powered=exact>=3 and dq==0 and not unrun
  rung=dict(utc=utc(),cap=cap,true_exact=exact,true_certified_equivalent=eq,decoy_qualifiers=dq,status='POWERED'if powered else'UNPOWERED',rows=grades,unrun=unrun);dump('PILOT_RUNG1237_'+str(cap),rung);rungs.append(rung)
  dump('PILOT1237',dict(utc=utc(),status=rung['status'],cap_C=cap if powered else None,rungs=rungs,seconds=(dt.datetime.now(dt.timezone.utc)-start).total_seconds()));checkpoint('stage2 pilotrung '+str(cap)+' '+rung['status'])
  if powered:break
 return rungs[-1]['status']=='POWERED'
if __name__=='__main__':{'freeze':freeze,'sanity':sanity,'pilot':pilot}[sys.argv[1]]()
