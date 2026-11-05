import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
from fcl1041_physical import enc,dec,grade
from fcl1041_nulls import null
from collections import Counter

COPIES=[(0,28,1,31,34),(0,28,2,34,34),(1,31,2,34,34),(0,64,1,67,34),(0,64,2,70,34),(1,67,2,70,34),(3,28,4,31,34),(3,28,5,34,34),(3,28,6,37,34),(3,28,7,40,34),(4,31,5,34,34),(4,31,6,37,34),(4,31,7,40,34),(5,34,6,37,34),(5,34,7,40,34),(6,37,7,40,34),(5,78,8,39,34),(3,65,8,73,34)]
source=load_pure(ROOT/'scripts/cl1031_sources.py',{'target_lcp','lcp','plant_text'},dict(GEN=G,LENGTHS=LENGTHS,SHAPE=SHAPE,COPIES=COPIES,random=random,itertools=itertools,collections=__import__('collections')))

def make_plant(name,book,seed):
 text,origin=source['plant_text'](book,30,seed);rng=random.Random(seed+100);w=[rng.randrange(30)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=enc(text,w,q);assert encrypt(text,w,q)==ct
 p=default(ct,[t[:n]for t,n in zip(text,SHAPE)]);write(G/f'{name}_packet.json',p);write(G/f'answers/{name}.json',dict(text=text,w=w,q=q,source=origin))
 return dict(name=name,kind='positive',seed=seed,book=book,packet=pin(G/f'{name}_packet.json'),answer=pin(G/f'answers/{name}.json'))

def solve(c):
 p=read(c['packet']['path']);rows,r=call(c['name'],p,'portfolio',4,c['seed'],True);hits=[h for h in rows if 'w'in h]
 for h in hits:
  assert len(h['w'])==4 and all(0<=x<30 for x in h['w'])and sorted(h['q'])==list(range(83))
  assert dec(p['ct'],h['w'],h['q'])==h['text']and enc(h['text'],h['w'],h['q'])==p['ct']and all(t[:len(k)]==k for t,k in zip(h['text'],p['cr']))
 rec=dict(**c,call=r);print(c['name'],r['summary']['status'],r['summary'].get('seconds'),len(hits),flush=True);return rec

def seal_and_grade(kind,rows):
 write(R/f'{kind}_OUTPUT_SEAL1041.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_answer_reveal=True,outputs=[r['call']['output']for r in rows]))
 grades=[]
 for c in rows:
  p=read(c['packet']['path']);out=[json.loads(l)for l in Path(c['call']['output']['path']).read_text().splitlines()];hits=[x for x in out if 'w'in x]
  if c['kind']=='positive':
   assert sha(c['answer']['path'])==c['answer']['sha256'];ans=read(c['answer']['path']);g=grade(p,hits[0]if hits else None,ans)
   g['true_keyword_id']=sum(v*30**(3-j)for j,v in enumerate(ans['w']))
   rootrec=next((x for x in out if x.get('root_record')),{});g['allocation']=rootrec.get('portfolio_roots',[]);g['true_root_retained']=g['true_keyword_id']in [x['id']for x in g['allocation']]
  else:g=dict(owner_pass=not hits,emissions=len(hits),status=c['call']['summary']['status'],rule='zero complete text emission; stronger than no readable text; cap remainsUNKNOWNfor exclusion')
  grades.append(dict(name=c['name'],kind=c['kind'],grade=g,call=c['call']))
 return grades

def pilot():
 clock('stage3_pilot_start');books=read(R/'RESERVATIONS1041.json')['pilot_books']
 write(R/'PILOT_PROTOCOL1041.json',dict(status='EXPOSED_FIXED_BEFORE_PLANTS',books=books,seeds=[1041300000,1041300001],cap=300,shape=SHAPE,domain=810000,model=pin(G/'models/A30_order5.bin'),binary=pin(G/'portfolio'),source_law=pin(ROOT/'scripts/cl1031_sources.py'),rule='Both2plants exact within300s each; no retuning; failure stops gate with anatomy',owner_gate_credit=False))
 calls=[make_plant('pilot_positive'+str(i),b['book'],1041300000+i)for i,b in enumerate(books)];write(R/'PILOT_INPUT_SEAL1041.json',dict(before_solving=True,calls=calls));rows=[solve(c)for c in calls];grades=seal_and_grade('PILOT',rows);good=sum(g['grade']['exact']for g in grades)
 write(R/'PILOT1041.json',dict(status='PASS'if good==2 else'PILOT_FAIL',exact=good,total=2,grades=grades,retuning=False,anatomy='All roots, true-root retention, allocation, best decoded depth/logP and caps retained in sealed outputs; scores are not recoveries'))
 if good!=2:
  write(R/'GATE_PROTOCOL1041.json',dict(status='NOT_ADMITTED_PILOT_FAIL',pilot=pin(R/'PILOT1041.json'),protocol_frozen=False,gate_plants_generated=0,gate_calls=0,reason='Both exposed plants must recover exactly within300s; no gate freeze or new plants after pilot failure'))
  write(R/'GATE1041.json',dict(status='UNRUN_PILOT_FAIL',positive_calls=0,negative_calls=0,positive_passes=0,exact=0,negative_passes=0,gate_credit=False,reason='Pilot prerequisite failed; unrun cases are not a measured0/4gate'))
 res=read(R/'RESERVATIONS1041.json');res['used_ids']=[b['book']for b in books];res.update(pilot_plants_generated=2,gate_plants_generated=0,plants_generated=2);write(R/'RESERVATIONS1041.json',res);clock('stage3_pilot_complete',exact=good)

def freeze():
 clock('stage3_gate_freeze');assert read(R/'PILOT1041.json')['status']=='PASS'
 # Read only safe source metadata from updated clone heads; no gate answers.
 from fcl1041_stage0 import audit
 ids,hashes,summary=audit('pregate');old=read(R/'RESERVATIONS1041.json');books=old['gate_books'];chosen={b['book']for b in books};inv=read(summary['inventory']['path'])
 mentions=[r for r in inv['files']if chosen&set(r['book_ids'])and '/finnish_cl_1041_'not in r['path']]
 # Reflected source-audit manifests do not turn reservations into planted use.
 suspicious=[r for r in mentions if not re.search('FRESH|RESERV|PINS|FREEZE|PROTOCOL|SELECTION',Path(r['path']).name,re.I)]
 write(R/'GATE_FRESHNESS1041.json',dict(status='PASS'if not suspicious else'BLOCKED_EXTERNAL_SOURCE_USE',audit=summary,external_mentions=mentions,suspicious=suspicious,gate_plants_generated=0))
 assert not suspicious,('FRESH_GATE_BOOK_COLLISION',suspicious)
 wrong=random.Random(1041410000).sample(range(1480),4)
 write(R/'GATE_PROTOCOL1041.json',dict(status='FROZEN_BEFORE_GATE_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),books=books,seeds=[1041400000+i for i in range(4)],null_seeds=[1041420000+i for i in range(4)],wrong_menu_indices=wrong,cap_native_seconds=300,workers=1,keyword_domain=810000,framing=LENGTHS,shape=SHAPE,alphabet=ALPH,binary=pin(G/'portfolio'),model=pin(G/'models/A30_order5.bin'),source=pin(ROOT/'scripts/fcl1041_portfolio.cpp'),build=pin(R/'BUILD1041.json'),source_law=pin(ROOT/'scripts/cl1031_sources.py'),grader=pin(ROOT/'scripts/fcl1041_physical.py'),null_wrapper=pin(ROOT/'scripts/cl1031_nulls.py'),positive_rule='>=3of4fresh plants >=98%correct, all residuals certified by two legal complete CL keys yielding identical ciphertext, all9bodies exact independent re-encryption; exact recovery reported separately; trivial equivalence requires exact',negative_rule='All8matched negatives (1wrong frozen Finnish opening+1certified structural null perplant) emit zero complete texts; no-output caps not exclusions',order='generate only after protocol pushed; all4positives then8negatives; all12outputs sealed before any gateanswerread; no tuning or rerun',procedural_separation='same executor, evaluator answers separate ignored directory; not OS/human blinding',eye_release='Only if gatePASS and stage2Eye survivors with exact paired p<.01; separate survivor-only pushed freeze; otherwise EYE_RUN_EMPTY',one_gate_only=True))
 clock('stage3_gate_frozen')

def prepare():
 clock('stage3_gate_generate');f=read(R/'GATE_PROTOCOL1041.json');assert sha(G/'portfolio')==f['binary']['sha256'];entries=read(G/'menu_A30.json')['entries'];calls=[]
 for i,b in enumerate(f['books']):
  c=make_plant('gate_positive'+str(i),b['book'],f['seeds'][i]);calls.append(c);p=read(c['packet']['path']);ct,cert=null(p['ct'],f['null_seeds'][i]);name='gate_null'+str(i);write(G/f'{name}_packet.json',default(ct,p['cr']));write(G/f'{name}_certificate.json',cert);calls.append(dict(name=name,kind='null',seed=1041440000+i,packet=pin(G/f'{name}_packet.json'),certificate=pin(G/f'{name}_certificate.json')))
  name='gate_wrong'+str(i);j=f['wrong_menu_indices'][i];cr=[[ALPH.index(c)for c in s]for s in entries[j]['prefixes']];assert cr!=p['cr'];write(G/f'{name}_packet.json',default(p['ct'],cr));calls.append(dict(name=name,kind='wrong',seed=1041430000+i,menu_index=j,packet=pin(G/f'{name}_packet.json')))
 calls.sort(key=lambda c:c['kind']!='positive');write(R/'GATE_INPUT_SEAL1041.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_solving=True,protocol=pin(R/'GATE_PROTOCOL1041.json'),calls=calls));clock('stage3_gate_inputs_sealed',calls=12)
 r=read(R/'RESERVATIONS1041.json');r.update(gate_plants_generated=4,plants_generated=6,used_ids=[b['book']for b in r['pilot_books']+r['gate_books']]);write(R/'RESERVATIONS1041.json',r)

def gate():
 clock('stage3_gate_start');f=read(R/'GATE_PROTOCOL1041.json');assert sha(G/'portfolio')==f['binary']['sha256']and sha(G/'models/A30_order5.bin')==f['model']['sha256'];calls=read(R/'GATE_INPUT_SEAL1041.json')['calls'];rows=[]
 for c in calls:
  clock('stage3_gate_call',name=c['name']);assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+330<180*60;rows.append(solve(c))
 grades=seal_and_grade('GATE',rows);pos=sum(x['grade']['owner_pass']for x in grades if x['kind']=='positive');neg=sum(x['grade']['owner_pass']for x in grades if x['kind']!='positive');exact=sum(x['grade'].get('exact',False)for x in grades if x['kind']=='positive')
 write(R/'GATE1041.json',dict(status='GATE_PASS'if pos>=3 and neg==8 else'GATE_FAIL',positive_passes=pos,exact=exact,negative_passes=neg,negative_total=8,grades=grades,owner_gate=True,no_tuning=True))
 r=read(R/'RESERVATIONS1041.json');r['used_ids']=[b['book']for b in r['pilot_books']+r['gate_books']];write(R/'RESERVATIONS1041.json',r);clock('stage3_gate_complete',owner_passes=pos,exact=exact,negative_passes=neg)

def eye_freeze():
 clock('stage4_admission');c=read(R/'CENSUS1041.json');gate_result=read(R/'GATE1041.json')
 if gate_result['status']!='GATE_PASS' or not c['eye_alive'] or not c['signal']:
  write(R/'EYE_RUN1041.json',dict(status='EYE_RUN_EMPTY',fitted_calls=0,key_outputs=0,readable_text=False,gate=gate_result['status'],Eye_survivors=c['eye_alive'],signal=c['signal'],reason='Both a passing Finnish owner gate and statistically qualified Eye survivors are required; no fitted call admitted'))
  clock('stage4_complete',fitted_calls=0);return
 survivors=[json.loads(x)for x in(R/'CENSUS_ENTRIES1041.jsonl').read_text().splitlines()];queue=[x for x in survivors if x['kind']=='Eye'and x['surviving_keyword_count']]
 write(R/'EYE_PROTOCOL1041.json',dict(status='FROZEN_SURVIVOR_ONLY',queue=queue,settings=pin(R/'GATE_PROTOCOL1041.json'),cap=300,full_keyword_domain=810000,seed_rule='1041500000+entry',order='ascending original entry index, first physically valid emission only',stop='Any complete text pauses further Eye calls, independently re-encrypts and recordsALERTfor readable output; no automatic queue expansion',stage_machine_deadline=180,once=True))
 clock('stage4_survivor_protocol_frozen',entries=len(queue))

def eye_run():
 clock('stage4_survivor_start');f=read(R/'EYE_PROTOCOL1041.json');rows=[]
 for c in f['queue']:
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+330>=180*60:
   write(R/'REQUEST_DRAFT_1041_EYE.json',dict(status='UNSUBMITTED_TIME_LIMIT',completed=[x['entry']for x in rows],remaining=[x for x in f['queue']if x['entry']not in [r['entry']for r in rows]],settings=f));break
  j=c['entry'];p=parse(G/f'inputs/census_Eye_{j}.in');out,rec=call(f'Eye_survivor{j}',dict(p,cap=300,limit=1),'portfolio',4,1041500000+j,True);hits=[x for x in out if 'w'in x]
  for h in hits:assert dec(p['ct'],h['w'],h['q'])==h['text']and enc(h['text'],h['w'],h['q'])==p['ct']
  rows.append(dict(entry=j,call=rec,hits=len(hits)))
  if hits:
   write(R/'ALERT1041.json',dict(status='COMPLETE_LEGAL_TEXT_REQUIRES_READABILITY_REVIEW',entry=j,output=rec['output'],physically_reencrypted=True));break
 write(R/'EYE_RUN1041.json',dict(status='EMISSION_REQUIRES_ALERT_REVIEW'if any(x['hits']for x in rows)else'EYE_RUN_EMPTY',fitted_calls=len(rows),key_outputs=sum(x['hits']for x in rows),rows=rows));clock('stage4_complete',fitted_calls=len(rows))

if __name__=='__main__':{'pilot':pilot,'freeze':freeze,'prepare':prepare,'gate':gate,'eye_freeze':eye_freeze,'eye_run':eye_run}[sys.argv[1]]()
