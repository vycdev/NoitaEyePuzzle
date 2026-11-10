"""Post-seal anatomy, compact report and owned bulk receipts only."""
from wf1261_campaign import *

def summarize_diagnosis():
 d=read(R/'DIAGNOSIS1261.json');summ=[];widths=[]
 for r in d['rows']:
  c=r['accuracy']['counts'];meta=read(str(ROOT/r['output']['path'])+'.soft.json');summ.append(dict(tag=r['tag'],moved_correct=c['moved_top1'],moved_rows=c['moved_rows'],moved_top1=c['moved_top1_accuracy'],certified=r['certified'],seconds=r['seconds'],support_selected=r['support_selected'],support_total=r['support_total'],best_loss=meta.get('best_surrogate_loss'),soft_iterations=meta.get('iterations')))
 for i,lang in enumerate(('EN','FI')):
  p=ROOT/f'generated/wd1259/outputs/width6_plant{i}_{lang}.json.marginals.npy';z=np.load(p);w=[float(83-np.trace(z[j])) for j in range(1,27)];widths.append(dict(language=lang,minimum=min(w),mean=sum(w)/len(w),maximum=max(w),reference=pin(p)))
 support=[r for r in summ if '_supports_' in r['tag']];tables=[r for r in summ if '_tables_' in r['tag']];restarts=[r for r in summ if '_restart' in r['tag']]
 result=dict(utc=utc(),rows=summ,old1259_expected_widths=widths,supplied_support_certified=sum(r['certified']for r in support),supplied_tables_certified=sum(r['certified']for r in tables),restarts_certified=sum(r['certified']for r in restarts),diagnosis='Support finding is binding on both graded s6 inputs: values learned with support supplied and onehot-table conversion both certify. Seed variation is a finite-budget sensitivity diagnostic, not a stationary-optimum proof.',written_before_fix='notes/TCWIDEFIX_20261110.md recorded component diagnosis before FIX_DESIGN1261; implementation overlapped remaining unassisted runs without altering their baseline solver.')
 dump('DIAGNOSIS_SUMMARY1261',result);return result

def failure_anatomy():
 rows=[]
 for path in sorted(R.glob('GRADE_width*.json')):
  name=path.stem[6:];g=read(path);cases=read(R/('INPUTS_'+name+'.json'))['cases'];cm={c['tag']:c for c in cases}
  for gr in g['rows']:
   if gr['type']!='plant':continue
   case=cm[gr['tag']];p=read(ROOT/case['input']['path']);answer=read(ROOT/case['answer']['path']);op=G/'outputs'/(gr['tag']+'.json');prob=np.load(str(op)+'.marginals.npy');rd=read(str(op)+'.round.json');q=queried(p,answer);per=[]
   for meta in rd['letters']:
    j=meta['letter'];actual={r for r,v in enumerate(answer['T'][j])if r!=v};pool=set(meta['pool']);selected=pool&actual;restricted_correct=restricted_rows=0
    for r in q[j]&actual:
     ranked=sorted(actual-{r},key=lambda v:(-float(prob[j,r,v]),v));restricted_correct+=ranked[0]==answer['T'][j][r];restricted_rows+=1
    choices=rd['top_choices'][str(j)];per.append(dict(letter=j,true_support=len(actual),selected_true_support=len(selected),queried_moved_rows=restricted_rows,true_support_value_top1=restricted_correct,query_compatible_in_top8=any(all(z['row'][r]==answer['T'][j][r]for r in q[j])for z in choices)))
   soft=read(str(op)+'.soft.json');rows.append(dict(tag=gr['tag'],support=p['support'],certified=gr['certified'],selected_true_support=sum(x['selected_true_support']for x in per),true_support=sum(x['true_support']for x in per),true_support_value_correct=sum(x['true_support_value_top1']for x in per),queried_moved_rows=sum(x['queried_moved_rows']for x in per),query_compatible_letters=sum(x['query_compatible_in_top8']for x in per),letters=len(per),moved_accuracy=gr['accuracy']['counts']['moved_top1_accuracy'],beam_checks=rd.get('beam_replay_checks',1),width_max_error=soft.get('width_max_error'),row_error=soft['row_error'],column_error=soft['column_error'],per_letter=per))
 dump('ANATOMY_FINAL1261',dict(utc=utc(),post_seal_only=True,rows=rows));return rows

def reproduce_inputs():
 clock('final_input_seed_replay',True);rows=[]
 for cp in sorted(R.glob('INPUTS_*.json')):
  cases=read(cp)['cases'];plants={};packets=[]
  for c in cases:
   if c['type']!='plant':continue
   p,a=plant(c['language'],c['seed'],c['support'],600,role='cohort'if cp.stem.startswith('INPUTS_cohort')else'pilot');ip=G/'replay'/(c['tag']+'.json');ap=G/'replay'/(c['tag']+'.answer.json');write(ip,p);write(ap,a);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];plants[c['input']['path']]=p;packets.append(p);rows.append(dict(tag=c['tag'],input_and_answer_seed_replay=True))
  for c in cases:
   if c['type']=='shuffle':
    ref=plants[c['reference']['path']];text=[r[:]for r in ref['crib']];rng=random.Random(c['seed'])
    for row in text:rng.shuffle(row)
    p=dict(ref,crib=text,copies=[])
   elif c['type']=='null':
    p,cert=model.matched_null(packets[0 if c['tag'].endswith('null0')else 2],c['seed']);assert cert==read(ROOT/c['certificate']['path'])
   else:continue
   ip=G/'replay'/(c['tag']+'.json');write(ip,p);assert pin(ip)['sha256']==c['input']['sha256'];rows.append(dict(tag=c['tag'],input_seed_replay=True))
 for i in range(10):
  src=G/'inputs'/f'roundtrip{i}.json'
  if not src.exists():continue
  p,a=plant('EN'if i<5 else'FI',1261000001000+i,[4,5,6,8,12][i%5],30,supplied=True);ip=G/'replay'/f'roundtrip{i}.json';write(ip,p);assert pin(ip)['sha256']==pin(src)['sha256'];rows.append(dict(tag='roundtrip'+str(i),input_seed_replay=True))
 for width in (6,8):
  src=G/'inputs'/f'fitted_s{width}.json'
  if not src.exists():continue
  n=12;a=3;seed=1261000003000+width;rng=random.Random(seed);key=model.wide_key(seed,width,n,a);text=[[rng.randrange(a)for _ in range(114)]for _ in range(9)];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=600,support=width,copies=[],fold_words=True,method='width_project');ip=G/'replay'/f'fitted_s{width}.json';write(ip,p);assert pin(ip)['sha256']==pin(src)['sha256'];rows.append(dict(tag='fitted_s'+str(width),input_seed_replay=True))
 dump('INPUT_REPLAY1261',dict(utc=utc(),status='PASS',rows=rows,scope='Exact deterministic regeneration; answers hashed against sealed input manifests, not regraded.'))

def audit_and_manifest():
 clock('final_owned_audit',True);pins=read(R/'PINS1261.json')['pins']+read(R/'BASELINE_PINS1261.json')['baseline']
 for x in pins:assert pin(ROOT/x['local']['path'])==x['local'];assert sha(subprocess.check_output(['git','show',x['commit']+':'+x['original']]))==x['sha256']
 frozen=(R/'FREEZE1261.json').exists()
 if frozen:ensure_freeze()
 certificates=characters=0
 for path in sorted(G.joinpath('outputs').glob('*.json')):
  if path.name.endswith(('.soft.json','.round.json','.progress.json','.late_uncredited.json')):continue
  out=read(path)
  if 'keys'not in out:continue
  ip=G/'inputs'/path.name
  if not ip.exists():continue
  p=read(ip)
  for key in out['keys']:model.verify(p,key);certificates+=1;characters+=sum(map(len,key['plaintext']))
 children=[json.loads(s)for s in (R/'CHILDREN1261.jsonl').read_text().splitlines()];live=set()
 for e in children:
  if e['event']=='launch':live.add(e['pid'])
  elif e['event']=='reap':live.remove(e['pid'])
 assert not live,'OWN_CHILD_NOT_REAPED'
 dump('REPLAY1261',dict(utc=utc(),status='PASS',pinned_files=len(pins),frozen_solver_unchanged=frozen,independent_certificates=certificates,characters=characters,unreaped_own_children=0,scope='Exact legal move, physical encoder, pull encoder and decoder; only owned output keys and explicitly allowed graded1259 diagnostic inputs.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore'];dump('BULK_MANIFEST1261',dict(utc=utc(),files=files,bytes=sum(x['bytes']for x in files),dependencies=['Python3.12','numpy','scipy','python-sat','standard macOS libproc'],commands=['python -B scripts/wf1261_setup.py (historical reservation, do not rerun after own reservations)','python -B scripts/wf1261_restore.py','python -B scripts/wf1261_diagnose.py','python -B scripts/wf1261_campaign.py freeze','python -B scripts/wf1261_controls.py','python -B scripts/wf1261_campaign.py','python -B scripts/wf1261_finish.py'],seeds='Explicit in FREEZE1261 and input JSONs;1259 diagnostic inputs retained read-only.',scope='Own generated storage only; no other-lane or private inventories.'))

if __name__=='__main__':
 summarize_diagnosis()
 failure_anatomy()
 reproduce_inputs()
 audit_and_manifest()
