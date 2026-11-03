"""Frozen serial puzzle recovery gates, parent nulls and single Eye censuses."""
from m69c_989_common import *
from m69c_989_engine import Engine,ranges,key,MENU,JAVA
import m69c_989_reference as V
import m69c_989_source as S
from m69c_989_nulls import null904
from m69c_989_nullcert import certificate

def verify_freeze():
 fr=read(R/'FREEZE989.json');push=read(R/'PUSHED_FREEZE989.json');assert subprocess.check_output(['git','show',push['commit']+':results/m69c_989_20261103/FREEZE989.json'])==(R/'FREEZE989.json').read_bytes()
 for p,h in fr['code_hashes'].items():assert sha(ROOT/p)==h,('FROZEN_CODE_MISMATCH',p)
 for n,h in fr['binaries'].items():assert sha(G/n)==h,('FROZEN_BINARY_MISMATCH',n)
 for p,h in read(R/'PINS989.json')['pins'].items():assert sha(ROOT/p)==h,('REUSED_PIN_MISMATCH',p)
 assert sha(R/'SOURCES989.json')==fr['sources_sha256'];assert sha(G/'NSM989.txt')==fr['menu_sha256'];assert sha(G/'JAVA_NEGATIVE989.json')==fr['negative_java_sha256']
 for row in read(R/'SOURCES989.json')['rows']:
  if 'normalized_sha256'in row:assert sha(G/'books'/f'A27_{row["book"]}.txt')==row['normalized_sha256']
 return fr

def blank(q,inp):return dict(rows=[],hits=[],complete=False,seconds=0,ranges=inp['ranges'],input_sha256=digest(inp['ciphertext']),proposal=q['j']+1)
def sweep_budget(reserve=1200):return max(0,min(14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-reserve,12000-used()-reserve))

def gate_one(fr,qi):
 q=fr['proposals'][qi];j=q['j'];clock('gate_before',id=q['id']);e=Engine(q['mode']);t=time.monotonic();names=[];certs=[]
 for i,bid in enumerate(fr['books']):
  name=f'gate_{qi:02d}_{i}';assert not(G/'inputs'/f'{name}.json').exists(),'NO_GATE_RETRY'
  src=S.packet('A27',bid,989200000+100*qi+i);idx=random.Random(989210000+100*qi+i).randrange(*q['domain']);seed=key(q,idx);ct=V.codec(j,seed,src['plaintext']);f=V.facts(ct,src);assert f['shifted_copies']==18 and f['opening_forks']==36;assert V.provenance(src)==1027;assert e.codec(j,idx,src['plaintext'])==ct and e.tables(j,idx)==V.tables(j,seed)
  rr=[q['domain']]if q['mode']else ranges(q,idx,q['W'],random.Random(989220000+100*qi+i).randrange(q['W']))
  write(G/'answers'/f'{name}.json',dict(seed=idx,effective_seed=seed,source=src,table_sha256=digest(e.tables(j,idx))));write(G/'inputs'/f'{name}.json',dict(proposal=j,proposal_id=q['id'],mode=q['mode'],ciphertext=ct,ranges=rr,facts=f));names.append(name)
  for k in range(2):
   ns=989230000+100*qi+2*i+k;nul,cert=null904(ct,ns,src['pairs']);assert nul is not None,('NULL_BUILD_BLOCKED',q['id'],i,k,cert);ind=certificate(ct,nul,cert['permutation'],extra_pairs=src['pairs']);assert ind['label']=='NULL_CERTIFIED';nn=f'{name}_null{k}';write(G/'inputs'/f'{nn}.json',dict(proposal=j,proposal_id=q['id'],mode=q['mode'],ciphertext=nul,ranges=rr));names.append(nn);certs.append(dict(name=nn,plant=name,seed=ns,production=cert,independent=ind,pairs=src['pairs']))
 write(R/f'GATE_NULL_CERTIFICATES_{qi:02d}.json',dict(rows=certs,before_solving=True))
 for n in names:
  inp=read(G/'inputs'/f'{n}.json');remaining=min(fr['gate_cap_seconds']-(time.monotonic()-t),sweep_budget())
  if remaining>0:e.run(j,inp['ciphertext'],inp['ranges'],G/'outputs'/f'{n}.json',seconds=remaining)
  else:write(G/'outputs'/f'{n}.json',blank(q,inp))
 seal=R/f'GATE_SEAL_{qi:02d}.json';write(seal,dict(rows=[dict(name=n,sha256=sha(G/'outputs'/f'{n}.json'))for n in names],before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 grades=[];nullok=True;wrong=False
 for n in names:
  inp=read(G/'inputs'/f'{n}.json');out=read(G/'outputs'/f'{n}.json')
  if 'null'in n:nullok &= out['complete']and not out['hits'];continue
  ans=read(G/'answers'/f'{n}.json');checks=[]
  for idx in out['hits']:
   seed=key(q,idx);pt=V.codec(j,seed,inp['ciphertext'],True);assert pt is not None and V.codec(j,seed,pt)==inp['ciphertext'];checks.append(dict(index=idx,correct=sum(x==y for x,y in zip(flatten(pt),flatten(ans['source']['plaintext']))),reencrypts_exactly=True));wrong|=idx!=ans['seed']
  ok=out['complete'] and out['hits']==[ans['seed']]and checks[0]['correct']==1027
  grades.append(dict(name=n,seed=ans['seed'],effective_seed=ans['effective_seed'],hits=out['hits'],exact_unique=ok,correct=1027 if ok else max([c['correct']for c in checks],default=0),candidate_checks=checks,facts=inp['facts']))
 passed=sum(g['exact_unique']for g in grades)>=3 and nullok and not wrong
 result=dict(id=q['id'],q=qi,proposal=j,label='GATED'if passed else'UNGATED',exact_unique=sum(g['exact_unique']for g in grades),nulls_empty=nullok,wrong_seed_survived=wrong,grades=grades,seconds=time.monotonic()-t,seal_sha256=sha(seal),W=q['W']);gatepath=R/'GATE_RESULTS989.json';rows=read(gatepath)['rows']if gatepath.exists()else[];rows.append(result);write(gatepath,dict(rows=rows));charge('gate_'+q['id'],time.monotonic()-t);clock('gate_checkpoint',id=q['id'],label=result['label'],exact=result['exact_unique']);return result

def gates(role):
 fr=verify_freeze();clock('stage3_before'if role=='sweep'else'stage5_before')
 for qi,q in enumerate(fr['proposals']):
  if q['role']!=role:continue
  # Late pre-gates cannot displace the parent sweep or closeout budget.
  forecast=12*q['W']*q['ns_per_entry']*1e-9+45
  if role=='pre_gate_only'and sweep_budget()<min(900,forecast)*1.2:
   write(R/f'PREGATE_DEFERRED_{qi:02d}.json',dict(id=q['id'],reason='Measured awake/machine time limit with1200second closeout reserve',remaining_seconds=sweep_budget(),forecast_seconds=forecast));continue
  if role=='sweep':assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<fr['gate_deadline_awake_seconds'],'Stage3 1h40 cutoff'
  gate_one(fr,qi)
 clock('stage3_checkpoint'if role=='sweep'else'stage5_checkpoint')

def read_eye(fr):
 assert not(R/'EYE_READ_STARTED989.json').exists(),'ONE_EYE_ADAPTER_READ';write(R/'EYE_READ_STARTED989.json',dict(freeze_commit=read(R/'PUSHED_FREEZE989.json')['commit'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==fr['raw_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names];validate_framing(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));assert set(flatten(ct))==set(range(83));write(G/'EYE_INPUT.json',dict(ciphertext=ct));assert sha(G/'EYE_INPUT.json')==fr['eye_packet_sha256'];write(R/'EYE_INPUT_RECEIPT989.json',dict(raw_sha256=fr['raw_sha256'],framed_sha256=sha(G/'EYE_INPUT.json'),raw_reads=1,opening_forks=36,labels=83,characters=1027,adapter='Exact frozen986/933 dropsc0'))
 return ct

def eyes():
 fr=verify_freeze();clock('stage4_before');gates={r['q']:r for r in read(R/'GATE_RESULTS989.json')['rows']};ct=None;results=[]
 for qi,q in enumerate(fr['proposals']):
  if q['role']!='sweep' or gates.get(qi,{}).get('label')!='GATED':continue
  if ct is None:ct=read_eye(fr)
  clock('eye_before',id=q['id']);e=Engine(q['mode']);t=time.monotonic();initial=used();nulls=[];certs=[]
  def budget():return max(0,min(14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-1200,12000-initial-(time.monotonic()-t)-1200))
  for i in range(4):
   ns=989900000+4*qi+i;nul,cert=null904(ct,ns);assert nul is not None;ind=certificate(ct,nul,cert['permutation']);assert ind['label']=='NULL_CERTIFIED';rr=[q['domain']]if q['mode']else ranges(q,random.Random(ns).randrange(*q['domain']),q['W'],0);n=f'eye_{qi:02d}_null{i}';write(G/'inputs'/f'{n}.json',dict(proposal=q['j'],proposal_id=q['id'],mode=q['mode'],ciphertext=nul,ranges=rr));nulls.append(n);certs.append(dict(name=n,seed=ns,production=cert,independent=ind))
  write(R/f'EYE_NULL_CERTIFICATES_{qi:02d}.json',dict(rows=certs,before_sweep=True))
  outs=[]
  for n in nulls:
   inp=read(G/'inputs'/f'{n}.json');out=e.run(q['j'],inp['ciphertext'],inp['ranges'],G/'outputs'/f'{n}.json',seconds=max(.001,min(900,budget())));outs.append(out)
  write(R/f'EYE_NULL_SEAL_{qi:02d}.json',dict(rows=[dict(name=n,sha256=sha(G/'outputs'/f'{n}.json'))for n in nulls],before_parent=True))
  z=None
  if any(o['hits']for o in outs):label='EYE_LOOSE'
  elif not all(o['complete']for o in outs):label='EYE_PARTIAL'
  elif (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>=12000 or budget()<=0:label='EYE_PARTIAL'
  else:
   n=f'eye_{qi:02d}';started=R/f'EYE_SWEEP_STARTED_{qi:02d}.json';assert not started.exists(),'ONE_PARENT_SWEEP';write(started,dict(id=q['id'],domain=q['domain'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),menu_sha256=fr['menu_sha256']if q['mode']else None));inp=dict(proposal=q['j'],proposal_id=q['id'],mode=q['mode'],ciphertext=ct,ranges=[q['domain']]);write(G/'inputs'/f'{n}.json',inp);z=e.run(q['j'],ct,[q['domain']],G/'outputs'/f'{n}.json',seconds=budget());write(R/f'EYE_SEAL_{qi:02d}.json',dict(rows=[dict(name=n,sha256=sha(G/'outputs'/f'{n}.json'))],before_decode=True));label='EYE_PARTIAL'if not z['complete']else'EYE_EMPTY'if not z['hits']else'EYE_CANDIDATE'if len(z['hits'])==1 else'EYE_LOOSE'
   for idx in z['hits']:
    seed=key(q,idx);pt=V.codec(q['j'],seed,ct,True);assert pt is not None and V.codec(q['j'],seed,pt)==ct;text=[''.join(ABC[a]for a in row)for row in pt];row=dict(id=q['id'],index=idx,effective_seed=seed,text=text,reencrypts_exactly=True,convention=fr['models'],freeze_commit=read(R/'PUSHED_FREEZE989.json')['commit']);write(R/f'EYE_SURVIVOR_{qi:02d}_{idx}.json',row);print('EYE SURVIVOR '+canon(row),flush=True)
  result=dict(id=q['id'],q=qi,label=label,domain=q['domain'],mode=q['mode'],menu_sha256=fr['menu_sha256']if q['mode']else None,hits=z['hits']if z else[],nulls_empty=all(o['complete']and not o['hits']for o in outs),covered_ranges=[[r['begin'],r['end']]for r in z['rows']]if z else[],covered_entries=sum(r['seed_count']for r in z['rows'])if z else 0,seconds=z['seconds']if z else 0,null_seconds=sum(o['seconds']for o in outs));results.append(result);write(R/'EYE_RESULTS989.json',dict(rows=results));charge('eye_'+q['id'],time.monotonic()-t);clock('eye_checkpoint',id=q['id'],label=label,covered=result['covered_entries'])
 clock('stage4_checkpoint')

if __name__=='__main__':{'gates':lambda:gates('sweep'),'eyes':eyes,'pregates':lambda:gates('pre_gate_only')}[sys.argv[1]]()
