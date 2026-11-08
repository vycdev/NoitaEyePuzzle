"""Frozen M1-6 R conditional owner gate or one finite Eye legality call."""
from m6e1202_research import *

def verify_freeze():
 f=read(R/'FREEZE1202.json');fp=read(G/'pinned/FREEZE_COMMIT1202.json');assert fp['freeze']==pin(R/'FREEZE1202.json')
 subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',fp['commit'],'origin/main']).returncode==0
 for p in[f['binary'],*f['engine_sources'],*f['decoder_code'],*f.get('protocol_code',[]),*f['selector_tables'],f['Eye_route']['parent_native']]:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
 return f,fp

def gate(f):
 clock('stage3_gate_start');cfg=f['model'];gf=f['gate'];cap=f['cap_seconds'];engine=f['engine'];pp=[plant(seed,6,f'gate_{i}',gf['languages'][i],gf['books'][i])for i,seed in enumerate(gf['plant_seeds'])];specs=[];meta=[]
 for i,p in enumerate(pp):
  ct=read(ROOT/p['packet']['path'])['ct']
  for isnull in(False,True):
   data=null(ct,gf['null_seeds'][i])if isnull else ct;tag=f'gate_{i}'+('_null'if isnull else'');specs.append((dict(config=cfg,ct=data,engine=engine),cap,tag));meta.append(dict(plant=i,isnull=isnull,answer=p['answer'],tag=tag))
 write(R/'GATE_INPUT_SEAL1202.json',dict(packets=pp,all_before_decode=True,freeze=pin(R/'GATE_FREEZE1202.json')));oo=[];workers=worker_allowance('gate_wave')
 for j in range(0,8,workers):
  oo.extend(batch(specs[j:j+workers]));write(R/f'GATE_PARTIAL_SEAL_{j}1202.json',dict(outputs=oo,answers_not_opened=True));checkpoint(f'stage3 gate sealed output wave{j}, answers unopened')
 write(R/'GATE_OUTPUT_SEAL1202.json',dict(outputs=oo,all8sealed_before_answers=True));grades=[]
 for o,m,(spec,cap,tag)in zip(oo,meta,specs):grades.append(null_grade(o,cfg,spec['ct'],tag)if m['isnull']else grade(o,read(ROOT/m['answer']['path']),tag))
 pg=grades[::2];ng=grades[1::2];n=sum(x['gate_success']for x in pg);passed=n>=3 and all(x['success']for x in ng)
 write(R/'OWNER_GATE1202.json',dict(status='PASS'if passed else'FAIL',rung='R',host=6,engine=engine,cap_seconds=cap,plants=pg,nulls=ng,plant_successes=n,null_readable_count=sum(x['readable']for x in ng),null_UNSAT_count=sum(x['status']=='UNSAT'for x in ng),all8sealed_before_answers=True,gate_authorizes_one_Eye_R=passed));checkpoint('stage3 fresh sealed owner gate result');return passed

def draft(f):
 # Queue artifact is deliberately unsubmitted. A stand-in invocation verifies
 # the exact foreground format, input isolation and physical replay.
 cfg=f['model'];k,sig=draw(1202101700,cfg);pt=[[0,1,2],[0,1,3]];ct=encode(cfg,k,sig,pt)
 o=call(dict(config=cfg,ct=ct,supplied=k,tau=k['tau'],sigma=sig,engine=f['engine']),30,'request_standin');check(o,cfg,ct);assert o['status']=='SAT'
 request=dict(status='DRAFT_NOT_SUBMITTED',decoder=pin(R/'DECODER_FREEZE1202.json'),gate=pin(R/'GATE_FREEZE1202.json'),first='Run fresh sealed2EN2FI owner gate with4interleaved matched nulls before revealing answers.',then='Only PASS authorizes exactly one M1-6 R Eye call with structural parent nulls at same cap.',executor='Foreground own-child libproc supervisor; 6GiB/child, one library thread, workers1while longjob running else2. Recheck before each wave.',standin=dict(status='PASS',input=o['output'],cells=6,exact_reencryption=True),submit=False)
 write(R/'REQUEST_DRAFT_1202.json',request)
 (ROOT/'notes/REQUEST_DRAFT_1202.md').write_text('M16EYE1202 draft, not submitted.\n\nRun the frozen M1-6 R owner gate first: fresh2EN+2FI plants and4 interleaved matched nulls, all outputs sealed before answers. Only PASS authorizes one Eye R call at the same frozen cap; use the committed DECODER_FREEZE1202 and GATE_FREEZE1202 pins and own-child supervisor. The stand-in receives only config/ciphertext/supplied test key and replays exactly.\n')

def eye(f,fp,legality):
 clock('stage3_eye_before',legality=legality);assert not (G/'inputs/Eye_cached.json').exists()
 if not legality:assert read(R/'OWNER_GATE1202.json')['status']=='PASS'
 else:assert read(R/'PILOT1202.json')['NULL_RESOLVES1202']
 # This is the first Eye byte access in step1202. FREEZE1202 already pushed.
 raw=Path(f['Eye_route']['packet_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ep=G/'inputs/Eye_cached.json';ep.write_bytes(raw);x=read(ep);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
 write(R/'EYE_ACCESS1202.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=fp['commit'],freeze_pushed_before_access=True,packet=pin(ep),kind='LEGALITY'if legality else'GATED_R_DECODE'))
 cap=f['cap_seconds'];cfg=f['model'];packets=[('Eye',ct)]+[(f'null{i}',make_parent(ct,f['Eye_route']['parent_seeds'][i],f'eye{i}'))for i in range(2)];rows=[];workers=worker_allowance('eye_wave');oo=[]
 for j in range(0,len(packets),workers):
  wave=packets[j:j+workers];outputs=batch([(dict(config=cfg,ct=data,engine=f['engine']),cap,'eye_'+label)for label,data in wave]);oo.extend(outputs)
  write(R/f'EYE_OUTPUT_SEAL_{j}1202.json',dict(outputs=outputs,sealed_before_readability=True))
  for(label,data),o in zip(wave,outputs):
   check(o,cfg,data);q,s=selected_output(o,cfg,data,'eye_'+label);row=dict(label=label,**summary(o),cap_seconds=cap,selection=s,readable=False)
   if q['status']=='SAT':
    from m6e1202_readability import score
    row['A27v3']=score(q['plaintext']);row['readable']=row['A27v3']['accepted_v3'];row['legal_key_reencrypts_all1027']=True;row['selected_text']={n:''.join(ABC[a]for a in rr)for n,rr in zip(NAMES,q['plaintext'])};row['returned_key']=result_key(q)|dict(reusable_tau=q['tau']);row['returned_sigma']=q['sigma']
   rows.append(row)
  write(R/'EYE_LEGALITY1202.json',dict(kind='LEGALITY'if legality else'GATED_R_DECODE',rows=rows,one_Eye_call=True,readable_Eye=any(x['label']=='Eye'and x['readable']for x in rows)));checkpoint('stage3 one frozen Eye call and equal-cap structural null outcomes')
 e=rows[0]['status'];ns=[x['status']for x in rows[1:]];verdict='EXCLUDED_ON_FROZEN_HOST'if e=='UNSAT'and all(x=='UNSAT'for x in ns)else'UNKNOWN'if e=='CAPPED'else'LEGAL_KEY_RETURNED'if e=='SAT'else'UNSAT_NULL_COMPARISON_INCOMPLETE'
 write(R/'EYE_LEGALITY1202.json',dict(kind='LEGALITY'if legality else'GATED_R_DECODE',rows=rows,one_Eye_call=True,verdict=verdict,readable_Eye=any(x['label']=='Eye'and x['readable']for x in rows),scope='Only this framed M1-6 host and frozen exact solver/model; capped calls UNKNOWN.'))

def main():
 clock('stage3_start');workers=worker_allowance('stage3');p=read(R/'PILOT1202.json');f=read(R/'DECODER_FREEZE1202.json');f['protocol_code']=[pin(ROOT/p)for p in('scripts/m6e1202_research.py','scripts/m6e1202_stage3.py','scripts/rg1199_run.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/sd1151_common.py')];write(R/'DECODER_FREEZE1202.json',f);write(R/'GATE_FREEZE1202.json',f);cap=f['cap_seconds'];stage3_left=(START+dt.timedelta(hours=3.5)-dt.datetime.now(dt.timezone.utc)).total_seconds()
 gate_need=math.ceil(8/workers)*cap;eye_need=math.ceil(3/workers)*cap;gate_fits=gate_need+eye_need+180<min(stage3_left,remaining()-1200)
 branch='GATE'if p['POWERED1202']and gate_fits else'DRAFT_THEN_LEGALITY'if p['POWERED1202']and p['NULL_RESOLVES1202']else'DRAFT_ONLY'if p['POWERED1202']else'LEGALITY'if p['NULL_RESOLVES1202']else'NO_EYE'
 if branch in('LEGALITY','DRAFT_THEN_LEGALITY')and eye_need+180>min(stage3_left,remaining()-1200):branch='TIME_LIMIT_NO_EYE'
 f=f|dict(branch=branch,POWERED1202=p['POWERED1202'],NULL_RESOLVES1202=p['NULL_RESOLVES1202'],gate_fits=gate_fits,gate_worst_seconds=gate_need,eye_worst_seconds=eye_need,stage3_seconds_left=stage3_left,Eye_bytes_read=False,FREEZE1202_before_Eye_bytes=True)
 write(R/'FREEZE1202.json',f);checkpoint('FREEZE1202 branch cap solver selector and nulls before any Eye bytes');write(G/'pinned/FREEZE_COMMIT1202.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'FREEZE1202.json')))
 f,fp=verify_freeze()
 if p['POWERED1202']and not gate_fits:draft(f)
 if branch=='GATE':
  if gate(f):eye(f,fp,False)
 elif branch in('LEGALITY','DRAFT_THEN_LEGALITY'):eye(f,fp,True)
 else:write(R/'EYE_LEGALITY1202.json',dict(kind='NOT_RUN',status=branch,Eye_bytes_read=False,reason='Neither fresh R plants powered nor structural null resolved within cap.'if branch=='NO_EYE'else'Worst-case frozen gate/Eye calls do not fit measured time limit.',gate_status='NOT_RUN',no_model_exclusion=True))
 clock('stage3_complete',branch=branch);checkpoint('stage3 frozen admission branch complete')
if __name__=='__main__':main()
