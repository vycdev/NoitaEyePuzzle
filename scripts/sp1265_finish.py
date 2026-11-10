"""Post-seal anatomy, compact report and owned bulk receipts only."""
from sp1265_campaign import *

def summarize_diagnosis():
 d=read(R/'DIAGNOSIS1265.json');summ=[];widths=[]
 for r in d['rows']:
  c=r['accuracy']['counts'];meta=read(str(ROOT/r['output']['path'])+'.soft.json');summ.append(dict(tag=r['tag'],moved_correct=c['moved_top1'],moved_rows=c['moved_rows'],moved_top1=c['moved_top1_accuracy'],certified=r['certified'],seconds=r['seconds'],support_selected=r['support_selected'],support_total=r['support_total'],best_loss=meta.get('best_surrogate_loss'),soft_iterations=meta.get('iterations')))
 for i,lang in enumerate(('EN','FI')):
  p=ROOT/f'generated/wd1259/outputs/width6_plant{i}_{lang}.json.marginals.npy';z=np.load(p);w=[float(83-np.trace(z[j])) for j in range(1,27)];widths.append(dict(language=lang,minimum=min(w),mean=sum(w)/len(w),maximum=max(w),reference=pin(p)))
 support=[r for r in summ if '_supports_' in r['tag']];tables=[r for r in summ if '_tables_' in r['tag']];restarts=[r for r in summ if '_restart' in r['tag']]
 result=dict(utc=utc(),rows=summ,old1259_expected_widths=widths,supplied_support_certified=sum(r['certified']for r in support),supplied_tables_certified=sum(r['certified']for r in tables),restarts_certified=sum(r['certified']for r in restarts),diagnosis='Support finding is binding on both graded s6 inputs: values learned with support supplied and onehot-table conversion both certify. Seed variation is a finite-budget sensitivity diagnostic, not a stationary-optimum proof.',written_before_fix='notes/TCSUPPORT_20261110.md recorded component diagnosis before FIX_DESIGN1265; implementation overlapped remaining unassisted runs without altering their baseline solver.')
 dump('DIAGNOSIS_SUMMARY1265',result);return result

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
 dump('ANATOMY_FINAL1265',dict(utc=utc(),post_seal_only=True,rows=rows));return rows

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
  p,a=plant('EN'if i<5 else'FI',1265000001000+i,[4,5,6,8,12][i%5],30,supplied=True);ip=G/'replay'/f'roundtrip{i}.json';write(ip,p);assert pin(ip)['sha256']==pin(src)['sha256'];rows.append(dict(tag='roundtrip'+str(i),input_seed_replay=True))
 for width in (6,8):
  src=G/'inputs'/f'fitted_s{width}.json'
  if not src.exists():continue
  n=12;a=3;seed=1265000003000+width;rng=random.Random(seed);key=model.wide_key(seed,width,n,a);text=[[rng.randrange(a)for _ in range(114)]for _ in range(9)];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=600,support=width,copies=[],fold_words=True,method='width_project');ip=G/'replay'/f'fitted_s{width}.json';write(ip,p);assert pin(ip)['sha256']==pin(src)['sha256'];rows.append(dict(tag='fitted_s'+str(width),input_seed_replay=True))
 dump('INPUT_REPLAY1265',dict(utc=utc(),status='PASS',rows=rows,scope='Exact deterministic regeneration; answers hashed against sealed input manifests, not regraded.'))

def audit_and_manifest():
 clock('final_owned_audit',True);pins=read(R/'PINS1265.json')['pins']+read(R/'BASELINE_PINS1265.json')['baseline']
 for x in pins:assert pin(ROOT/x['local']['path'])==x['local'];assert sha(subprocess.check_output(['git','show',x['commit']+':'+x['original']]))==x['sha256']
 frozen=(R/'FREEZE1265.json').exists()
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
 children=[json.loads(s)for s in (R/'CHILDREN1265.jsonl').read_text().splitlines()];live=set()
 for e in children:
  if e['event']=='launch':live.add(e['pid'])
  elif e['event']=='reap':live.remove(e['pid'])
 assert not live,'OWN_CHILD_NOT_REAPED'
 dump('REPLAY1265',dict(utc=utc(),status='PASS',pinned_files=len(pins),frozen_solver_unchanged=frozen,independent_certificates=certificates,characters=characters,unreaped_own_children=0,scope='Exact legal move, physical encoder, pull encoder and decoder; only owned output keys and explicitly allowed graded1259 diagnostic inputs.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore'];dump('BULK_MANIFEST1265',dict(utc=utc(),files=files,bytes=sum(x['bytes']for x in files),dependencies=['Python3.12','numpy','scipy','python-sat','standard macOS libproc'],commands=['python -B scripts/sp1265_setup.py (historical reservation, do not rerun after own reservations)','python -B scripts/sp1265_restore.py','python -B scripts/sp1265_diagnose.py','python -B scripts/sp1265_campaign.py freeze','python -B scripts/sp1265_controls.py','python -B scripts/sp1265_campaign.py','python -B scripts/sp1265_finish.py'],seeds='Explicit in FREEZE1265 and input JSONs;1259 diagnostic inputs retained read-only.',scope='Own generated storage only; no other-lane or private inventories.'))

def write_report(final=True):
 ladder=read(R/'LADDER1265.json');highest=ladder['highest_passing'];cohort=read(R/'COHORT1265.json')if (R/'COHORT1265.json').exists()else None;diag=read(R/'DIAGNOSIS_SUMMARY1265.json');controls=read(R/'CONTROLS1265.json');assert controls['status']=='PASS'
 stage='Completed'if final else'In progress';elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();lines=[];times=[]
 for row in ladder['rows']:
  width=row['support'];g=read(R/f'GRADE_width{width}.json');pa=g['aggregate']['plant'];co=g['aggregate']['shuffle'];lines.append(f"|{width}|{pa['moved_top1']}/{pa['moved_rows']} ({100*pa['moved_top1_accuracy']:.2f}%)|{co['moved_top1']}/{co['moved_rows']} ({100*co['moved_top1_accuracy']:.2f}%)|{g['certified']}/2|{row['counting']['key_bits']:.1f}|");times.append('s='+str(width)+': '+', '.join(f"{x['seconds']:.1f}" for x in g['rows'])+'s')
 cohort_text=(f"Largest passing s={cohort['support']} cohort: {cohort['certified']}/4 certified plants; {cohort['null_legal']}/2 nulls admitted legal keys." if cohort else('Cohort ineligible: no s≥6 passed the complete rule.'if highest is None or highest<6 else'Cohort pending.'))
 if final and highest is not None and highest>=6:assert cohort,'REQUIRED_COHORT_MISSING'
 largest=str(highest)if highest is not None else'none (previous s4 retained in qualification)';rs=[x for x in diag['rows']if '_restart' in x['tag']];legacy=read(R/'LEGACY1265.json')['call']['seconds']
 anatomy_text=''
 if ladder['rows'] and not ladder['rows'][-1]['passed'] and (R/'ANATOMY_FINAL1265.json').exists():
  width=ladder['rows'][-1]['support'];failed=[x for x in read(R/'ANATOMY_FINAL1265.json')['rows']if x['support']==width]
  anatomy_text='**Failure anatomy, s='+str(width)+'.** '+'; '.join(f"{x['tag'].split('_')[-1]} selects{x['selected_true_support']}/{x['true_support']} true support rows, true-support-restricted values{x['true_support_value_correct']}/{x['queried_moved_rows']}, query-compatible top8 moves{x['query_compatible_letters']}/{x['letters']}, beam checks{x['beam_checks']}"for x in failed)+'. These post-seal diagnostics distinguish support, value and conversion losses; true-support-restricted ranking does not refit values. Expected-width errors remain'+', '.join(f"{x['width_max_error']:.2g}"for x in failed)+', while finite row/column projection residuals are retained in the receipt.\n\n'
 body=f'''# TCSUPPORT — step1265

**Support finding causes the s6 failure; correct supports restore2/2 certificates. The single fix projects every soft update to the declared expected width. Largest passing fresh whole-text width: s={largest}.** {stage}; all26 moves unknown, text and card names supplied. No Eye input was read, hashed or fitted; no newly readable text appeared.

|Stage1 on both graded1259 s6 inputs|EN moved top1|FI moved top1|Certified|
|---|---:|---:|---:|
|True supports; values fitted|132/132|108/108|2/2|
|True one-hot tables to converter|132/132|108/108|2/2|
|No oracle, each of4 external seeds|1/132|10/108|0/8 calls|

Support/table calls take125.0/125.0s and5.0/5.0s. Unassisted calls take{min(x['seconds']for x in rs):.1f}–{max(x['seconds']for x in rs):.1f}s under600s caps; watchdog overshoot receives no key credit. All four seeds give the same moved score, despite selected true supports varying40–42/156 EN and61–64/156 FI. Old expected widths average3.74/2.56, range0.01–30.74/0.01–26.06 instead of6. Support search is binding on these two cases; extra seeds did not rescue it. The diagnosis was written before the fix; implementation overlapped the remaining baseline calls without changing them.

**One change, then frozen.** Cyclic KL row/column and expected moved-mass projections enforce width throughout initialization and every EM update. Soft matrices remain approximate; a mass constraint does not select an exact support. Counts, prior, temperature, damping,120s soft budget, converter (top8,beam64), and exact support-s certifier are unchanged. A preplant numerical helper repair raised the projection ceiling80→512; the premature freeze and failed numerical precheck are preserved. No fresh plant was generated under that freeze. Corrected freeze b78da70c9 precedes every new plant; no recovery tuning followed.

Qualification passes:10 full-size known-key round trips/10,270 characters;2 injected faults rejected;3 fitted exhaustive solution sets agree with brute force and SAT (domains4/1325/10595, one solution each); fitted12-card s6/s8 recover original moves in47.9/46.8s; pushed1259 83-card s4 certifies in{legacy:.1f}s. Known-key controls are distinct from fitted recovery checks.

|s|Plant moved top1|Whole-text shuffle top1|Certified plants|Key bits /6,550 text bits|
|---|---:|---:|---:|---:|
'''+ '\n'.join(lines)+f'''

Call times, plants and controls in sealed order: {'; '.join(times)}. Caps600s inclusive, ≤120s soft. Pass requires2/2 exact all-message legal replays, plant moved-top1≥90% and control≤10%; stop at first failure. Bits estimate26log2(C(83,s)×!s), before reader exclusions. {cohort_text}

{anatomy_text}Start2026-11-10T15:42:31Z; deadline19:12:31Z; checkpoint{elapsed:.1f} awake seconds (nonsleeping-Mac UTC elapsed). Eight exact-ID works,2EN2FI pilot plus2EN2FI cohort, were pushed9535c0cca before plants;1,500 source/reservation metadata records and linked aliases checked through1260. Sources are A27-folded, copy-projected prose; no author/anthology independence claim. Baseline7890246f2,1249 encoder and certifier pins are preserved. Initial disk12.8GiB; no launch below6GiB; at most2 numerical workers, one thread each. Bulk, caches and temporary files stay under ignored generated/sp1265. Shared ledgers, other-lane files and historical receipts are preserved. Finite failures are UNKNOWN for family exclusion; these supplied-text component tests earn no owner recovery-gate credit.

Tracked row: **2026-11-10 |1265|width-projected soft pass→1259 converter/exact replay|version W(s),k26|whole text (1,027 letters) and names|600s**. [Receipts](../results/tcsupport_1265_20261110/) include per-letter anatomy, seals, exact seed/re-encryption replay and bulk hashes; restore public bodies with scripts/sp1265_restore.py.
'''
 (ROOT/'notes/TCSUPPORT_20261110.md').write_text(body)
 if final:
  summary=f"The six-card failure comes from finding the moved supports: supplying them restores both exact puzzle certificates, while four unassisted seeds recover none. The frozen expected-width fix passes through width {largest}; all text and names were supplied and nothing newly readable appeared."
  pending=summary+'\n\n|Tier|Hypothesis|Expected observation|Test|Result|Numerical line|\n|---|---|---|---|---|---|\n'
  pending+='|1|Wrong support estimates cause the width6 cliff|True supports restore recovery|Two graded EN/FI inputs, supports/tables/no-oracle4seeds|Support finding identified; no cipher SIGNAL|Support2/2,table2/2,no-oracle0/8; moved100%/100% versus0.76%/9.26%|\n'
  pending+=f"|1|Expected-width projection can move the whole-text cliff|Fresh width>4 passes90%/10% and exact replay|Frozen ladder5,6,8,12,16 stoppingfirstfailure|Largest passing fresh s={largest}; finite failure UNKNOWN for family exclusion|"+'; '.join(f"s{r['support']}: plant{100*r['plant_moved_top1']:.2f}%,control{100*r['shuffle_moved_top1']:.2f}%,cert{r['certified']}/2"for r in ladder['rows'])+'|\n\n'
  pending+='Tracked number: 2026-11-10 |1265|width-projected soft pass +1259 converter|version W(s),k26|known letters=whole text and names|budget600s.\n\nReport: notes/TCSUPPORT_20261110.md; receipts: results/tcsupport_1265_20261110/.\n'
  (ROOT/'notes/pending/step1265_IDEAS_ROWS.md').write_text(pending)

if __name__=='__main__':
 summarize_diagnosis()
 failure_anatomy()
 reproduce_inputs()
 audit_and_manifest()
 write_report()
