"""Task-owned compact replay, manifest, report and pending ledger closeout."""
from sp1265_campaign import *
def optional(name,default=None):
 p=R/(name+'.json');return read(p)if p.exists()else default

def replay_inputs():
 clock('sealed_input_seed_replay',True);rows=[]
 for receipt in sorted(R.glob('INPUTS_width*.json')):
  for c in read(receipt)['cases']:
   if c['type']!='plant':continue
   pp,aa=plant(c['language'],c['seed'],c['support'],600,role='pilot');ip=G/'replay'/(c['tag']+'.input.json');ap=G/'replay'/(c['tag']+'.answer.json');write(ip,pp);write(ap,aa);assert pin(ip)['sha256']==c['input']['sha256'];assert pin(ap)['sha256']==c['answer']['sha256'];rows.append(dict(tag=c['tag'],input_and_answer_seed_hashes_match=True))
 for i,(n,width)in enumerate(((4,2),(7,6),(8,8))):
  a=2;rng=random.Random(1265000002000+i);key=model.wide_key(1265000002100+i,width,n,a);text=[[rng.randrange(a)for _ in range(12+i)]for _ in range(2)];pp=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=90,copies=[],support=width,fold_words=True);ip=G/'replay'/f'tiny{i}.input.json';write(ip,pp)
  for recovered in read(G/'outputs'/f'tiny{i}.json')['keys']:model.verify(pp,recovered)
  rows.append(dict(tag=f'tiny{i}',deterministic_qualification_input_replay=True))
 dump('INPUT_REPLAY1265',dict(utc=utc(),status='PASS',sealed_replay_only=True,rows=rows))

def audit():
 clock('final_replay',True);pins=read(R/'PINS1265.json')
 for x in pins['pins']:assert sha(subprocess.check_output(['git','show',x['commit']+':'+x['path']]))==x['sha256']
 for x in pins['frozen_dependencies']:assert pin(ROOT/x['path'])==x
 if (R/'FREEZE1265.json').exists():ensure_freeze()
 changed=subprocess.check_output(['git','diff','--name-only','328310bfc','--','scripts/wf1261_*.py','scripts/wd1259_*.py','scripts/rd1256_*.py','scripts/rx1254_*.py'],text=True).splitlines();assert not changed
 certificates=characters=0
 for op in sorted((G/'outputs').glob('*.json')):
  if op.name.endswith(('.soft.json','.round.json','.progress.json','.late_uncredited.json')):continue
  out=read(op);ip=G/'inputs'/op.name
  if not ip.exists()and op.stem.startswith('tiny'):ip=G/'replay'/(op.stem+'.input.json')
  if 'keys'not in out or not ip.exists():continue
  p=read(ip)
  for k in out['keys']:model.verify(p,k);certificates+=1;characters+=sum(map(len,k['plaintext']))
 live=set()
 for e in map(json.loads,(R/'CHILDREN1265.jsonl').read_text().splitlines()):
  if e['event']=='launch':live.add(e['pid'])
  else:live.remove(e['pid'])
 assert not live
 dump('REPLAY1265',dict(utc=utc(),status='PASS',certificates=certificates,characters=characters,pinned_sources=len(pins['pins']),frozen_dependencies=len(pins['frozen_dependencies']),historical_scientific_changes=changed,unreaped_own_children=0,scope='Every owned output key: exact W(s) law, reader exclusions, physical/pull encoders, decoding, crib and copy replay. No Eye input.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore']
 dump('BULK_MANIFEST1265',dict(utc=utc(),files=files,bytes=sum(x['bytes']for x in files),dependencies=['Python3.12','numpy','scipy','python-sat','macOS libproc'],commands=['python -B scripts/sp1265_restore.py','python -B scripts/sp1265_diagnose.py','python -B scripts/sp1265_source_audit.py','python -B scripts/sp1265_campaign.py freeze','python -B scripts/sp1265_controls.py','python -B scripts/sp1265_campaign.py (only after all qualification checks pass)','python -B scripts/sp1265_finish.py'],seeds='FREEZE1265 and INPUTS manifests; regenerate in fresh owned storage, preserving receipts.'))
 return certificates,characters

def anatomy():
 rows=[]
 for gp in sorted(R.glob('GRADE_width*.json')):
  name=gp.stem[6:];cases=read(R/('INPUTS_'+name+'.json'))['cases'];grade=read(gp)
  for c in cases:
   if c['type']!='plant':continue
   gr=next(v for v in grade['rows']if v['tag']==c['tag']);p=read(ROOT/c['input']['path']);a=read(ROOT/c['answer']['path']);op=G/'outputs'/(c['tag']+'.json');out=read(op);z=np.load(str(op)+'.marginals.npy');rd=read(str(op)+'.round.json');q=queried(p,a);selected=values=moved=compatible=0
   for meta in rd['letters']:
    j=meta['letter'];true={r for r,v in enumerate(a['T'][j])if r!=v};selected+=len(true&set(meta['pool']))
    for r in q[j]&true:values+=max(true-{r},key=lambda v:(float(z[j,r,v]),-v))==a['T'][j][r];moved+=1
    compatible+=any(all(v['row'][r]==a['T'][j][r]for r in q[j])for v in rd['top_choices'][str(j)])
   rows.append(dict(tag=c['tag'],support_selected=selected,support_total=26*p['support'],restricted_value_correct=values,moved_rows=moved,compatible_letters=compatible,letters=26,soft_moves=out.get('soft',{}).get('accepted_support_moves'),support_iterations=out.get('soft',{}).get('support_iterations'),exact_seconds=max(0.,op.stat().st_mtime-Path(str(op)+'.round.json').stat().st_mtime) if out.get('rounding',{}).get('stage')=='SAT_needed' else 0.,exact_timing='Own round-receipt to final-receipt interval, including exact setup/replay/cleanup; zero when rounding already certifies',certified=gr['certified']))
 dump('ANATOMY_FINAL1265',dict(utc=utc(),post_seal_only=True,rows=rows));return rows

def report(ana):
 d=read(R/'DIAGNOSIS1265.json');ladder=optional('LADDER1265',dict(rows=[],highest_passing=None));cohort=optional('COHORT1265');stop=optional('STOP1265');rt=optional('ROUNDTRIPS1265',{});ff=optional('FAULTS1265',{});finite=optional('EXHAUSTIVE1265',{});fit=optional('FITTED1265',{});legacy=optional('LEGACY1265');elapsed=clock('report',True);rec=[];sup=[]
 for r in d['recalls']:
  label=f"{r['origin'][2:]} W({r['support']}) {r['language']}";rec.append('|'+label+'|'+'|'.join(f"{100*x['recall']:.2f}"for x in r['rows'])+'|');vals=[]
  for m in (2,4,8):
   x=next(x for x in d['rows']if x['tag']==f"diag_{r['origin']}_s{r['support']}_{r['language']}_m{m}");vals.append(('SAT 'if x['certified']else'cap ')+f"{x['seconds']:.1f}")
  sup.append(label+': '+', '.join(vals))
 largest=str(ladder['highest_passing'])if ladder['highest_passing']is not None else'none at s≥6'
 checks=f"Known-key round trips {rt.get('count',0)}/10 (full-size); faults rejected {ff.get('count',0)}/2; fitted finite exact solution sets {len(finite.get('rows',[]))}/3; small fitted W(6/8/12) certificates {len(fit.get('rows',[]))}/3; pushed1261 W(5) certificate {int(bool(legacy))}/1."
 if fit.get('rows'):checks+=' Small-case seconds: '+', '.join(f"{x['call']['seconds']:.1f}"for x in fit['rows'])+'.'
 if legacy:checks+=f" W(5) regression: {legacy['call']['seconds']:.1f}s."
 if stop:checks+=' **Stopped at '+stop['error']+'.** The declared failed-check stop rule forbids the width ladder and cohort; no second fix or retuning.'
 if stop:
  extra=[]
  for ap in sorted(R.glob('ANATOMY_FITTED_s*.json')):
   x=read(ap);c=x['accuracy']['counts'];extra.append(f"s{ap.stem.split('s')[-1]} {x['status']}, support{x['support_selected']}/{x['support_total']}, moved top1{c['moved_top1']}/{c['moved_rows']}, conversion{x['rounding_stage']}, {x['call']['seconds']:.1f}s")
  if extra:checks+=' Qualification anatomy: '+'; '.join(extra)+'.'

 lines=[];times=[]
 for row in ladder['rows']:
  s=row['support'];gr=read(R/f'GRADE_width{s}.json');pa=gr['aggregate']['plant'];co=gr['aggregate']['shuffle'];lines.append(f"|{s}|{pa['moved_top1']}/{pa['moved_rows']} ({100*pa['moved_top1_accuracy']:.2f}%)|"+(f"partial {co['moved_top1']}/{co['moved_rows']}; ERROR retained"if row.get('missing_accuracy')else f"{co['moved_top1']}/{co['moved_rows']} ({100*co['moved_top1_accuracy']:.2f}%)")+f"|{gr['certified']}/2|{row['counting']['key_bits']:.1f}|");times.append(f"W({s}) seconds, plant/control EN then FI: "+', '.join(f"{x['seconds']:.1f}"for x in gr['rows']))
 width=('|s|Plant moved-row top1|Shuffle top1|Certified|Key bits vs6,550 text bits|\n|---|---:|---:|---:|---:|\n'+'\n'.join(lines)+'\n\n'+'; '.join(times)+'.')if lines else'Width ladder not run under the qualification stop rule; no width-frontier claim.'
 co=(f"Cohort s={cohort['support']}: {cohort['certified']}/4 plants certified; {cohort['null_legal']}/2 legal null outputs."if cohort else'Cohort not run: no qualifying s≥6 result.')
 anatomy_text=('Plant anatomy: '+'; '.join(f"{x['tag'].split('_')[-1]}: support {x['support_selected']}/{x['support_total']}, true-support-restricted values {x['restricted_value_correct']}/{x['moved_rows']}, converter moves matching planted query rows {x['compatible_letters']}/26, exact {x['exact_seconds']:.1f}s"for x in ana)+'.\n\n')if ana else''
 failure_text=''
 if optional('WIDTH_FAILURE1265'):
  failure_text='**Reader-feasibility failure.** The English shuffle raises an infeasible-assignment error during hard support initialization; its moved-row accuracy is unavailable and is never imputed as zero. One plant completed before the runner exception; its peer was restarted only within its unused cumulative600s allowance. All four original cases and the error are retained. The scientific fitter/settings remain frozen. A synthetic same-mechanism witness is letter1, support{0,2,3,6,9,12}: every other support row is a reader and cannot map to2, while2 cannot fix itself; column2 has no incoming edge. The actual offending pool was not logged. Both plants round-certified after warm initialization with zero support exchanges; they do not demonstrate an EM rescue of a hard case. A separate feasible-support selector and unapplied patch are prepared; five exhaustive small domains (1,994 supports) and15 score/repair cases pass. This is legality-only construction work, with no repaired fitted recovery claim. The first failed width stops s8/12/16 and the cohort.\n\n'
 next_task='Integrate the tested reader-feasible selector and requalify W(6) support EM on fresh plants and matched controls.'
 body=f'''# TCSUPPORT — step 1265

**1261 W(6) top-(s+8) support recall is 69.87% EN/73.72% FI; supplied supersets certify 3/18 calls. Rank widening fails its 95% rule, so exact-s support EM was selected. Largest fresh width passing the complete rule: {largest}.** W(6) plants certify 2/2, but the complete rule fails on a control error. Whole text and card names were supplied; no new readable text appeared.

|Frozen table/case|top s %|s+2 %|s+4 %|s+8 %|
|---|---:|---:|---:|---:|
{chr(10).join(rec)}

Supplied true-support supersets, +2/+4/+8 wrong rows: {'; '.join(sup)} (seconds). Caps reserve output time inside 300 s. Every case falls short of the declared 95% recall threshold; the decision was written before implementation while the remaining ablations completed. No supplied support enters fresh recovery.

**Frozen fix.** A 120 s width-projected warm fit initializes exact-s supports. Values refit inside each support; one-row exchanges use backward derivative and warm evidence, accepted only when the full projected forward emission loss improves; three restarts share 400 s total fitting. The inherited Sinkhorn likelihood is a surrogate. The 1261 converter (top8, beam64) and exact support-s certifier remain, requiring exact legal physical/pull/decoder replay. Budgets are 600 s inclusive, two single-thread numerical workers. The freeze precedes all fresh qualification plants. {checks}

{width}

Untested W(8/12/16) key counts are 1,275.4/1,920.2/2,556.5 bits against6,550 text bits.

{anatomy_text}{failure_text}{co} A width needs ≥90% queried moved-row top1 on plants, ≤10% on whole-text shuffles, and both all-message certificates. Key bits are 26 log₂(C(83,s)!s), before reader exclusions.

Start 2026-11-10T17:03:02Z; deadline 20:33:02Z; report checkpoint {elapsed:.1f} awake seconds. Eight exact-ID public works were reserved and pushed before fresh plants; normalized titles and linked-provider aliases checked. Sources are A27-folded, copy-projected prose. A possible duplicate-edition reservation was replaced before plants; historical commits remain. Initial free disk 15.2 GiB; launches require ≥6 GiB. New bulk/cache/temp writes stay under ignored generated/sp1265. Historical scientific sources and shared ledgers remain intact. Synthetic puzzles only; no Eye read/hash/fit, owner-gate credit or new cipher SIGNAL. Capped search remains UNKNOWN for family exclusion.

Tracked row: **2026-11-10|1265|exact-s support EM→1261 converter/exact replay|version W(s), k=26|known letters: whole text 1,027 and names|budget 600 s**. [Compact receipts](../results/tcsupport_1265_20261110/).

NEXT: {next_task}
'''
 (ROOT/'notes/TCSUPPORT_20261110.md').write_text(body)
 p=ROOT/'notes/pending/step1265_IDEAS_ROWS.md';p.parent.mkdir(exist_ok=True);p.write_text(f'''# Step1265 Tier1 rows

Frozen1261 W(6) support recall reaches only 69.87% EN and 73.72% FI at top s+8, so widening fails the 95% rule. Exact-s support EM certifies 2/2 fresh W(6) plants, but a control error prevents any complete width pass; no new readable text appeared.

|Date|Step|Tier|Method|Version|Known letters|Budget|Result|
|---|---|---|---|---|---|---|---|
|2026-11-10|1265|1|Hard supports, masked value EM, likelihood-accepted exchanges; pinned converter/exact replay|W(s),k26|Whole text1,027 and card names|600s/call|Largest passing {largest}; {checks}|

Report: notes/TCSUPPORT_20261110.md; receipts: results/tcsupport_1265_20261110/. Capped search is UNKNOWN for exclusion; no Eye/gate credit.

NEXT: {next_task}
''')
 for document in (ROOT/'notes/TCSUPPORT_20261110.md',ROOT/'notes/pending/step1265_IDEAS_ROWS.md'):
  text=document.read_text();text=re.sub(r'(?<![/_A-Za-z0-9])([A-Za-z]+)([0-9]+)',r'\1 \2',text);text=text.replace('A 27','A27');text=re.sub(r'([0-9])(s\b|GiB\b|log₂)',r'\1 \2',text);text=text.replace('support{','support {');document.write_text(text)
if __name__=='__main__':
 replay_inputs();ana=anatomy();counts=audit();report(ana);dump('FINAL1265',dict(utc=utc(),certificates=counts[0],characters=counts[1],elapsed=clock('final_complete',True),new_readable_text=False));checkpoint('Final support diagnosis qualification frontier and pending rows')
