"""Separately frozen owner gates and authorized actual puzzle legality calls."""
from m108_1216_engine import *
from m108_1216_sources import source_packet
def gate(d,pilot):
 from m108_1216_null import matched
 clock('stage4_gate_freeze:'+d['name']);slow=max(x['seconds'] for x in pilot['plants']);cap=8*slow
 dump('GATE_FREEZE1216_'+d['name'],dict(utc=utc(),host=d['name'],rung='R',cap_seconds=cap,slower_pilot=slow,cap_rule='Exactly8times slower successful pilot; equal caps all8cases',seeds=[1216500000+d['index']*100+j for j in range(4)],plants=['EN','EN','FI','FI'],nulls=4,rule='>=3/4plants>=1007/1027, residuals jointly certified by two independent complete legal reencryptions, recovered key exact every body, all4nulls completeUNSAT',solver=pin(ROOT/'scripts/m108_1216_solver.py'),model=pin(ROOT/'scripts/m108_1216_models.py'),pilot=pin(R/'PILOT1216.json')))
 checkpoint('stage4 fresh four plus four gate freeze '+d['name'])
 entries=[];answers={}
 for j,l in enumerate(('EN','EN','FI','FI')):
  seed=1216500000+d['index']*100+j;books=[x['book'] for x in read(R/'SOURCES1216.json')['books'] if x['language']==l and x['role']=='gate'];book=books[j%2];p,prov=source_packet(l,seed,book=book);k,s=draw(seed+9000000,d);ct=encode(d,k,s,p);tag=f'gate_{d["name"]}_{j}';ap=G/f'answers/{tag}.json';write(ap,dict(host=d,key=k,sigma=s,plaintext=p,ciphertext=ct,provenance=prov,book=book));answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),cap))
  n=matched(ct,seed+10000);assert n['status']=='PASS';write(G/f'answers/{tag}_null_certificate.json',n['certificate']);entries.append((tag+'_null',dict(host=d,ct=n['ciphertext']),cap))
 dump('GATE_INPUT_SEAL1216_'+d['name'],dict(utc=utc(),answers=answers,input_hashes={tag:hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest() for tag,spec,c in entries}))
 outs=wave(entries,'gate_'+d['name']);dump('GATE_OUTPUT_SEAL1216_'+d['name'],dict(utc=utc(),outputs={t:pin(G/f'outputs/{t}.json') for t in outs},all_outputs_sealed_before_answers=True))
 grades=[];nulls=[]
 for tag,spec,c in entries:
  if tag.endswith('_null'):nulls.append(dict(tag=tag,status=outs[tag]['status'],seconds=outs[tag]['seconds']))
  else:grades.append(dict(tag=tag,**grade(outs[tag],d,read(ROOT/answers[tag]['path']),cap)))
 passed=sum(g['success'] for g in grades)>=3 and all(n['status']=='UNSAT' for n in nulls);rec=dict(name=d['name'],cap_seconds=cap,plants=grades,nulls=nulls,status='PASS' if passed else 'FAIL',successes=sum(g['success'] for g in grades));dump('GATE1216_'+d['name'],rec);checkpoint('stage4 sealed gate verdict '+d['name']);return rec
def actual(d,stage):
 from m108_1216_root import load_packets
 clock('stage'+str(stage)+'_freeze:'+d['name']);cap=3600 if stage==4 else 1800
 prior=[p.name for p in R.glob('SEAL_Eye_'+d['name']+'*.json')];assert not prior,(d['name'],'ONE_EYE_CALL_ONLY',prior)
 contrast_pins=read(R/('CONTROLS1216_'+d['name']+'.json'))['contrasts'] if stage==4 else []
 # Pin existing seals without reading payloads; public actual payload import is
 # only after this concrete call freeze is committed and pushed.
 old=ROOT/'results/pfxsplit_1209_20261108';sealnames=['Eye_PFXWORD7']+[f'Eye_PFXWORD7_parent{j}' for j in range(4 if stage==4 else 2)]
 dump(('FREEZE1216_' if stage==4 else 'TAIL_FREEZE1216_')+d['name'],dict(utc=utc(),host=d['name'],stage=stage,rung='R' if stage==4 else 'exact legality, no plaintext/language objective',cap_seconds=cap,equal_caps=True,one_Eye_call=True,seals=[pin(old/f'SEAL_{n}.json') for n in sealnames],contrasts=contrast_pins,solver=pin(ROOT/'scripts/m108_1216_solver.py'),root=pin(ROOT/'scripts/m108_1216_root.py'),model=pin(ROOT/'scripts/m108_1216_models.py'),authorization='Owner taskStage5 exact legality' if stage==5 else 'Fresh owner gatePASS',prior_exposure='All9root screened as disclosed design selection; not held-out Eye evidence'))
 checkpoint('stage'+str(stage)+' frozen exact Eye and comparison calls '+d['name'])
 packets=load_packets(sealnames);entries=[('Eye_'+d['name'],dict(host=d,ct=packets[0][1]),cap)]
 for j in range(4 if stage==4 else 2):entries.append((f'Eye_{d["name"]}_parent{j}',dict(host=d,ct=packets[j+1][1]),cap))
 for j,c in enumerate(contrast_pins):
  a=read(ROOT/c['artifact']['path']);entries.append((f'Eye_{d["name"]}_contrast{j}',dict(host=d,ct=a['ciphertext']),cap))
 outs=wave(entries,('eye' if stage==4 else 'tail')+'_'+d['name']);rows=[]
 for tag,spec,c in entries:
  o=outs[tag];r=dict(tag=tag,status=o['status'],seconds=o['seconds'],cap_seconds=c,stage=stage)
  if o['status']=='SAT':
   assert independent(d,o['key'],o['sigma'],o['plaintext'])==spec['ct'];r.update(independent_reencryption=True,legal_complete_key=True,plaintext=[''.join(ABC[a] for a in row) for row in o['plaintext']]);print('SAT_TEXT',tag,flush=True)
   for text in r['plaintext']:print(text,flush=True)
  rows.append(r)
 dump(('EYE1216_' if stage==4 else 'TAIL1216_')+d['name'],dict(utc=utc(),name=d['name'],rows=rows,scope='CompleteUNSAT excludes only this frozen finite host/framing; CAPPED/UNRUN isUNKNOWN. Necessary root survival is not a legal source witness.'))
 checkpoint('stage'+str(stage)+' exact Eye and comparison receipts '+d['name']);return rows
def main():
 clock('stage4_start');ds=read(R/'HOSTS1216.json')['hosts'];pil=read(R/'PILOT1216.json');gates=[];actuals=[]
 for p in pil['rows']:
  if not p['POWERED']:continue
  d=next(d for d in ds if d['name']==p['name']);g=gate(d,p);gates.append(g)
  if g['status']=='PASS':actuals.extend(actual(d,4))
 dump('STAGE4_1216',dict(utc=utc(),gates=gates,actual_calls=actuals,POWERED=pil['POWERED']));checkpoint('stage4 gate and authorized recovery stage complete')
 clock('stage5_start');root=read(R/'ROOT1216.json');admitted=read(R/'ADMISSION1216.json')['admitted'];tail=[]
 for name in admitted:
  if (R/f'SEAL_Eye_{name}.json').exists():continue
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<1800+1500:break
  d=next(d for d in ds if d['name']==name);tail.extend(actual(d,5))
 done={x['tag'][4:] for x in actuals+tail if '_parent' not in x['tag'] and '_contrast' not in x['tag'] and x['status']!='UNRUN_TIME_LIMIT'}
 unrun=[n for n in admitted if n not in done]
 dump('STAGE5_1216',dict(utc=utc(),rows=tail,admitted_hosts_without_Eye_call=unrun,eligible_unretained_root_screen='All admitted and eligible hosts already root-screened inStage2; no repeat exposure needed',time_limit_seconds=14400,absorbing_tail_end='Queue exhausted' if not unrun else 'Cannot launch full1800s call and reserve25min closeout under four-hour cap'))
 dump('REQUEST_DRAFT_1216',dict(utc=utc(),submitted=False,long_job=False,reason='No long job authorized; any unresolved exact legality caps remainUNKNOWN',hosts_needing_more=[r['tag'] for r in actuals+tail if r['status']=='CAPPED']))
 checkpoint('stage5 absorbing legality tail and unsubmitted request draft')
if __name__=='__main__':main()
