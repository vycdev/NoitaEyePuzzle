"""Post-push frozen Eye route, then fresh synthetic ciphertext-only tail."""
from pm1196_run import *
def interval(o):
 if o.get('first_death_cell')is not None:return [o['first_death_cell']]*2
 if o['status']=='SAT':return [1028,1028]
 if o['status']=='UNSAT'and not o.get('first_death_bracket'):return [o.get('solved_horizon',0)+1,1027]
 return o.get('first_death_bracket',[o.get('solved_horizon',0)+1,None])

def tail(f):
 clock('absorbing_tail_start');cutoff=DEADLINE-dt.timedelta(minutes=25);rows=[];wave=0
 while dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=1810)<cutoff:
  clock('tail_wave_before',wave=wave)
  pp=[plant(1196700000+2*wave+i,f['host'],f'tail_{wave}_{i}','EN'if i==0 else'FI')for i in range(2)]
  specs=[dict(config=config(f['host']),ct=read(ROOT/p['packet']['path'])['ct'],engine=f['decode_engine'])for p in pp]
  write(R/f'TAIL_INPUT_SEAL_{wave}1196.json',dict(packets=pp,cap_each=1800,all_before_decode=True,gate_credit=False))
  oo=batch([(s,1800,f'tail_{wave}_{i}')for i,s in enumerate(specs)])
  write(R/f'TAIL_OUTPUT_SEAL_{wave}1196.json',dict(outputs=oo,both_sealed_before_reveal=True))
  for i,(o,p)in enumerate(zip(oo,pp)):
   a=read(ROOT/p['answer']['path']);g=grade(o,a);rows.append(dict(wave=wave,language=p['language'],seed=p['seed'],result=g,output=o.get('output'),cap_each=1800))
  write(R/'ABSORBING_TAIL1196.json',dict(rows=rows,gate_credit=False,additional_Eye_authorization=False))
  if all(any(x['language']==lang and x['result']['status']=='SAT'for x in rows)for lang in('EN','FI')):
   write(R/'REQUEST_DRAFT_1196.json',dict(status='REQUEST_DRAFT_ONLY_NOT_SUBMITTED',request='Run a new frozen bilingual M1 R owner gate and, only if passed, one Eye decode.',host=f['host'],engine=f['decode_engine'],suggested_cap=1800,prior_Eye_route=f['route'],prior_Eye_verdict=read(R/'EYE1196.json'),same_model_proved_UNSAT_requires_model_change=any(q.get('label')=='Eye'and q.get('status')=='UNSAT'for q in read(R/'EYE1196.json').get('rows',[])),worst_case_gate_seconds=7200,worst_case_gate_plus_5_Eye_comparison_seconds=12600,needs_additional_setup_and_closeout_time=True,evidence=rows,scope='Fresh tail plants are exposed diagnostics; no retroactive gate credit and no extra Eye run authorized.'))
  wave+=1;clock('tail_wave_complete',wave=wave);checkpoint(f'absorbing tail wave{wave} sealed fresh EN FI R calls')
 write(R/'ABSORBING_TAIL1196.json',dict(rows=rows,gate_credit=False,additional_Eye_authorization=False,stop_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cutoff_utc=cutoff.isoformat(),next_full_pair_fits=False,unused_until_cutoff_seconds=max(0,(cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds())))
 return rows

def main():
 clock('stage5_start');f=read(R/'FREEZE1196.json');fpin=read(G/'pinned/FREEZE_COMMIT1196.json');assert pin(R/'FREEZE1196.json')==fpin['freeze']
 assert not subprocess.check_output(['git','status','--porcelain','--',str(R/'FREEZE1196.json')],text=True).strip()
 subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',fpin['commit'],'origin/main']).returncode==0
 for p in f['code']+f['binaries']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
 rows=[]
 if f['route']=='SKIP_CENSUS_UNPOWERED49':
  write(R/'EYE1196.json',dict(status='NOT_RUN_UNPOWERED49',Eye_bytes_read=False,reason='Both120s iid probes must certify49 before census (new2034). No R gate passed.'))
 else:
  # First Eye byte access in this task; the pushed freeze is an ancestor of origin/main.
  src=Path(f['packet_source']);raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()==f['packet_expected_sha256'];local=G/'inputs/Eye_cached.json';assert not local.exists();local.write_bytes(raw);x=read(local);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
  write(R/'EYE_ACCESS1196.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=fpin['commit'],freeze_pushed_before_access=True,source=str(src),local=pin(local),one_cached_import=True))
  count=4 if f['route']=='ONE_GATED_R_DECODE'else 8
  parents=[]
  for i in range(count):
   ip=G/f'inputs/parent_build_{i}.json';op=G/f'outputs/parent_built_{i}.json';write(ip,dict(parent=ct,seed=f['parent_seeds'][i]));m=child(['scripts/pm1196_null.py',ip,op],60,f'parent_build_{i}');assert m['reason']=='EXIT'
   q=read(op);assert q['status']=='PASS',('PARENT_CONSTRUCTION_FAILED',i,q)
   parents.append((f'null{i}',q['ciphertext']));write(R/f'PARENT_CERT_{i}1196.json',dict(input=pin(ip),output=pin(op),certificate=q['certificate'],seed_replayed=q['seed_replayed']))
  cap=f['recovery_cap']if f['route']=='ONE_GATED_R_DECODE'else f['census_cap'];engine=f['decode_engine']if f['route']=='ONE_GATED_R_DECODE'else'FRONT'
  packets=parents+[('Eye',ct)];write(R/'EYE_INPUT_SEAL1196.json',dict(route=f['route'],order=[k for k,v in packets],engine=engine,host=f['host'],cap_each=cap,all_inputs_before_solves=True,Eye=pin(local),parents=[pin(G/f'outputs/parent_built_{i}.json')for i in range(count)]))
  for j in range(0,len(packets),2):
   pair=packets[j:j+2];oo=batch([(dict(config=config(f['host']),ct=data,engine=engine),cap,'eye_'+label)for label,data in pair])
   write(R/f'EYE_OUTPUT_SEAL_{j}1196.json',dict(outputs=oo,sealed_before_readability=True))
   for (label,data),o in zip(pair,oo):
    check(o,config(f['host']),data);row=dict(label=label,status=o['status'],seconds=o.get('seconds'),certified_prefix=o.get('solved_horizon',0),first_death=o.get('first_death_cell'),interval=interval(o),output=o.get('output'))
    if f['route']=='ONE_GATED_R_DECODE'and o['status']=='SAT':
     from pm1196_readability import score
     s=score(o['plaintext']);rng=random.Random(1196550000+len(rows));decoy=[r.copy()for r in o['plaintext']]
     for r in decoy:rng.shuffle(r)
     row.update(readable=s['accepted_v3'],readability=s,unigram_decoy=score(decoy))
     if label=='Eye':write(R/'EYE_RETURNED_TEXT1196.json',dict(status='SAT',messages={n:''.join(ABC[a]for a in rr)for n,rr in zip(NAMES,o['plaintext'])},key=pin(G/'outputs/eye_Eye.json'),exact_nine_body_reencryption=True,readability=s))
    rows.append(row)
   write(R/'EYE1196.json',dict(route=f['route'],rows=rows))
  eye=next(x for x in rows if x['label']=='Eye');controls=rows[:-1];ei=eye['interval'];comparisons={k:0 for k in('less','equal','greater','unresolved')}
  for q in controls:
   v=q['interval'];label='less'if v[1]is not None and v[1]<ei[0]else'greater'if ei[1]is not None and v[0]>ei[1]else'equal'if v[0]==v[1]==ei[0]==ei[1]else'unresolved';comparisons[label]+=1
  exact=all(q['interval'][0]==q['interval'][1]for q in rows)
  write(R/'EYE1196.json',dict(route=f['route'],rows=rows,exact_rank=1+comparisons['less']if exact else None,rank_interval=[1+comparisons['less'],1+len(controls)-comparisons['greater']],pairwise_comparisons= comparisons,rank_status='EXACT'if exact else'UNKNOWN_CENSORED',readable_Eye=eye.get('readable',False),unknown_is_not_family_exclusion=True))
 clock('stage5_Eye_route_complete');checkpoint('stage 5 frozen Eye route and matched controls')
 tail(f)
 clock('stage5_complete');checkpoint('stage 5 absorbing tail complete before closeout reserve')
if __name__=='__main__':main()
