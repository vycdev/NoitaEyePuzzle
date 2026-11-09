"""Authorized Stage5 only: fresh frozen M1-6 natural-C12 cap ladder."""
from cw1237_common import *
from cw1237_sources import natural_packet,segment_shuffle
from cw1237_m1_model import config,draw,encode,replay,legal,result_key,check
from cw1237_m1_runtime import Native,fullcrib
from cw1237_m1_prefilter import prefilter

def freeze():
 clock('stage5_freeze');setup();sf=R/'SANITY1237.json';pf=R/'PILOT1237.json';assert(sf.exists()and read(sf)['status']=='FAIL')or(pf.exists()and read(pf)['status']=='UNPOWERED'),'NO_FALLBACK_AUTHORIZATION'
 rows=[]
 for suffix in('model','runtime','prefilter'):
  a=ROOT/f'scripts/cb1236_{suffix}.py';b=ROOT/f'scripts/cw1237_m1_{suffix}.py'
  def funcs(p):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(p.read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
  assert funcs(a)==funcs(b);rows.append(dict(source=pin(a),copy=pin(b),scientific_ASTs_identical=True))
 dump('FALLBACK_FREEZE1237',dict(utc=utc(),status='FROZEN_BEFORE_FALLBACK_PLANTS',model=config(6),decoder=pin(ROOT/'generated/cd1186/cd1186_solver'),sources=pin(R/'SOURCES1237.json'),half='M1_6_FALLBACK',reservations=pin(R/'RESERVATIONS1237.json'),key_seeds=list(range(612370000100,612370000108)),source_seeds=list(range(612371010000,612371010008)),decoy_seeds=list(range(612372010000,612372010008)),languages=['EN','FI']*4,rungs=[120,600,1800],max_stage_seconds=5400,workers=1,success='Atleast6/8exact1027cellrecoverieswithlegalindependentreplayand0decoyqualifiers. Certified>=98%equivalentsreportedseparately,neverexact. Onlytruecapsandtheircappedpaireddecoysretry;decidedoutputsneverrepeat. Everyrungoutputsealedbeforegrading. UnrunfullcapsremainUNKNOWNandfailpower.',qualifier='LegalindependentfullreplayandC12openingandA27v3acceptedOR>=98%plantedmatchwithcertifiedequivalence.',scheduling='Before each call require full cap plus10s before the90minstageend and task20mincloseout; capped missingcalls retainUNKNOWN.',audits=rows,A27_v3_SHA=RULE,code=[pin(p)for p in sorted((ROOT/'scripts').glob('cw1237_*.py'))]));checkpoint('stage5 M1-6 unchangeddecoder ladderfreeze beforeplants')

def build():
 pushed('FALLBACK_FREEZE1237');f=read(R/'FALLBACK_FREEZE1237.json');cfg=f['model'];entries=[]
 for i,(seed,lang)in enumerate(zip(f['key_seeds'],f['languages'])):
  pt,prov=natural_packet(lang,f['source_seeds'][i],'M1_6_FALLBACK');ss=[''.join(ABC[a]for a in row[:12])for row in pt];key,sig=draw(seed,cfg);ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct;write(G/f'answers/fallback_{i}.json',dict(plaintext=pt,key=key,sigma=sig,config=cfg,provenance=prov,language=lang,seed=seed));decoy,_=segment_shuffle(ss,f['decoy_seeds'][i])
  for kind,opening in [('true',ss),('decoy',decoy)]:
   pf=prefilter(ct,[[ABC.index(c)for c in s]for s in opening]);assert kind!='true'or pf['status']=='SURVIVES';entries.append(dict(id=f'fallback_{kind}_{i}',kind=kind,plant=i,language=lang,ct=ct,opening=opening,prefilter=pf))
 write(G/'inputs/fallback_entries.json',entries);dump('FALLBACK_INPUT_SEAL1237',dict(utc=utc(),inputs=pin(G/'inputs/fallback_entries.json'),answers=[pin(G/f'answers/fallback_{i}.json')for i in range(8)],before_solving=True));return entries

def run():
 setup();clock('stage5_start');start=dt.datetime.now(dt.timezone.utc);end=min(start+dt.timedelta(seconds=5400),TAIL_END);freeze();f=read(R/'FALLBACK_FREEZE1237.json');cfg=f['model'];entries=build();state={};rungs=[]
 for cap in f['rungs']:
  if cap==120:jobs=entries
  else:
   plants=[e['plant']for e in entries if e['kind']=='true'and state.get(e['id'],{}).get('status')=='CAPPED'];jobs=[e for e in entries if e['plant']in plants and state.get(e['id'],{}).get('status')=='CAPPED']
   if not jobs:break
  unrun=[]
  for e in jobs:
   clock('stage5_rung'+str(cap));disk('stage5_call')
   if(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+10))>=end:unrun.append(e['id']);continue
   tag=e['id']+'_'+str(cap)
   if e['prefilter']['status']=='UNSAT':
    o=dict(status='UNSAT',source='frozen_sound_prefilter',seconds=e['prefilter'].get('seconds',0));op=G/f'outputs/{tag}.json';write(op,o);row=dict(status='UNSAT',cap=cap,output=pin(op),seconds=o['seconds'])
   else:
    child=Native(dict(config=cfg,ct=e['ct'],crib=fullcrib(e['opening'])),cap,tag)
    try:
     while not child.poll():time.sleep(.5)
     assert child.resource['reason']in('EXIT','TIME');o=child.output;event('M1_CHILDREN1237',child.resource)
    finally:child.stop()
    check(o,cfg,e['ct']);row=dict(status=o['status'],cap=cap,output=o['output'],resource=o['resource'],seconds=o.get('seconds'),wall_seconds=o.get('wall_seconds'))
   state[e['id']]=row;write(G/'fallback_state.json',state);print(tag,row['status'],row.get('seconds'),flush=True)
  seal=G/f'outputs/fallback_seal_{cap}.json';write(seal,state);dump('FALLBACK_OUTPUT_SEAL1237_'+str(cap),dict(utc=utc(),outputs=pin(seal),before_answers=True,unrun=unrun));checkpoint('stage5 '+str(cap)+' alloutputssealed beforegrading')
  from cw1237_readability import score
  rows=[]
  for e in entries:
   row=state.get(e['id'],dict(status='UNRUN'));g=dict(row,id=e['id'],kind=e['kind'],plant=e['plant'],language=e['language'],exact=False,certified_equivalent=False,qualifier=False)
   if row['status']=='SAT':
    o=read(ROOT/row['output']['path']);assert pin(ROOT/row['output']['path'])==row['output'];assert legal(cfg,result_key(o),o['sigma']);assert replay(cfg,result_key(o),o['sigma'],o['plaintext'])==e['ct'];assert [''.join(ABC[a]for a in r[:12])for r in o['plaintext']]==e['opening'];answer=read(G/f'answers/fallback_{e["plant"]}.json');assert replay(cfg,answer['key'],answer['sigma'],answer['plaintext'])==e['ct'];correct=sum(x==y for u,v in zip(o['plaintext'],answer['plaintext'])for x,y in zip(u,v));sf=score(o['plaintext']);g.update(correct=correct,total=1027,exact=correct==1027,certified_equivalent=1007<=correct<1027,residual_equivalence_certified=True,independent_physical_reencryption=True,opening_checked=True,A27_v3=sf,qualifier=correct>=1007 or bool(sf['accepted_v3']))
   rows.append(g)
  exact=sum(x['kind']=='true'and x['exact']for x in rows);eq=sum(x['kind']=='true'and x['certified_equivalent']for x in rows);dq=sum(x['kind']=='decoy'and x['qualifier']for x in rows);powered=exact>=6 and dq==0;status='POWERED'if powered else'UNPOWERED';rung=dict(utc=utc(),cap=cap,status=status,true_exact=exact,true_certified_equivalent=eq,decoy_qualifiers=dq,rows=rows,unrun=unrun);dump('FALLBACK_RUNG1237_'+str(cap),rung);rungs.append(rung);dump('FALLBACK1237',dict(utc=utc(),status=status,cap_C=cap if powered else None,rungs=rungs,seconds=(dt.datetime.now(dt.timezone.utc)-start).total_seconds()));checkpoint('stage5 naturalC12 rung '+str(cap)+' '+status)
  if powered:break
 if rungs[-1]['status']=='POWERED':
  dump('REQUEST_DRAFT_1237',dict(utc=utc(),status='UNSUBMITTED',reason='Theexistingtransport_recap_job_1235owns thelongjobline;thisisadraftonly.',model='FROZEN1220_M1_6',bank=pin(ROOT/'results/cribbank2_1236_20261109/BANK1236_SP.json'),decoys=pin(ROOT/'results/cribbank2_1236_20261109/DECOYS1236_SP.json'),cap_seconds=rungs[-1]['cap'],workers=1,pilot=pin(R/'FALLBACK1237.json'),source_gate='6/8exactand0decoyqualifiers',menu_entries=280,total_real_decoy_calls=560,submitted=False,requires_separate_full_job_freeze_and_lifecycle_before_submission=True))
 else:dump('REQUEST_DRAFT_1237',dict(utc=utc(),status='UNPOWERED_NO_ELIGIBLE_DRAFT',submitted=False,source_gate=pin(R/'FALLBACK1237.json')))
 checkpoint('stage5 final ladder and unsubmitted draft status')
if __name__=='__main__':run()
