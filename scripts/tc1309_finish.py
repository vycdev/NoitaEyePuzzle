"""Physical replay, compact report, ledger and manifest for TCCHRON2."""
from tc1309_run import *
import statistics

def physical(p,key,text):
 hits=0;total=0
 for b,row in enumerate(text):
  cards=dict(enumerate(key['q']))
  for t,x in enumerate(row):
   hits+=cards[p['readers'][x]]==p['ciphertext'][b][t];total+=1
   cards={r:cards[(key['T'][x][r]+1)%p['n']]for r in range(p['n'])}
 return hits,total

def replay():
 clock('replay_before');rows=[]
 for pp in read(R/'RESTORE.json')['pins']:assert pin(ROOT/pp['path'])==pp
 work=read(R/'WORK.json')
 for k in ('native','source','smoother','ladder'):assert pin(ROOT/work[k]['path'])==work[k]
 if(R/'SCHEDULING.json').exists():
  pp=read(R/'SCHEDULING.json')['source'];assert pin(ROOT/pp['path'])==pp
 tags=set()
 for sp in sorted(R.glob('SEAL_*.json')):
  seal=read(sp)
  for field in ('outputs','native_and_checkpoints','warm_and_smoother'):
   for pp in seal.get(field,[]):assert pin(ROOT/pp['path'])==pp
  tags.update(Path(pp['path']).stem for pp in seal['outputs'])
 for tag in sorted(tags):
  p=read(G/'inputs'/(tag+'.json'));o=read(G/'outputs'/(tag+'.json'));w=read(G/'outputs'/(tag+'.warm.json'));sm=read(G/'outputs'/(tag+'.smoother.json'))
  mode=o['mode']
  if mode in ('full','prefix'):assert o['proposals']==work['proposals']
  if mode=='cal':assert o['proposals']==100000
  ps=20 if mode=='cal'else min(480,work['prefix_steps']*2)if mode=='prefix'else work['prefix_steps']if p['fraction'] else 0
  cs=10 if mode=='cal'else 0 if mode=='prefix'else work['chrono_steps']*(2 if not p['fraction']else 1)
  assert sm['prefix_steps']==ps and sm['chrono_steps']==cs
  for text in (o['plaintext'],w['plaintext'],sm['plaintext']):
   if text is not None:assert violations(text,p['ties'])==0
  if tag.endswith('_full')and(G/'outputs'/(tag[:-5]+'.warm.json')).exists():
   assert(G/'outputs'/(tag+'.warm.json')).read_bytes()==(G/'outputs'/(tag[:-5]+'.warm.json')).read_bytes(),'FULL_START_DIFFERS_FROM_WARM_ONLY'
   oldsm=read(G/'outputs'/(tag[:-5]+'.smoother.json'));assert sm['plaintext']==oldsm['plaintext']and sm['history']==oldsm['history']and sm['prefix_history']==oldsm['prefix_history']
  hits,total=physical(p,o['key'],o['plaintext']);assert hits==o['reader_hits'];assert(hits==total)==o['certificate'];assert certificate(p,o['key'],o['plaintext'])==o['certificate']
  rows.append(dict(tag=tag,physical_hits=hits,characters=total,certificate=o['certificate'],tie_violations=0))
 for name in ('CHILDREN','CONTROLLERS'):
  rr=[json.loads(x)for x in (R/(name+'.jsonl')).read_text().splitlines()]
  assert sorted(r['pid']for r in rr if r['event']=='launch')==sorted(r['pid']for r in rr if r['event']=='reap')
  assert all(r['reaped']and r['returncode']==0 for r in rr if r['event']=='reap')
 dump('REPLAY',dict(status='PASS',rows=rows,physical_characters=sum(r['characters']for r in rows),all_children_reaped=True,zero_tie_violations=True,pins_unchanged=True));clock('replay_checkpoint');return rows

def final_roundtrip():
 assert pin(G/'search')==read(R/'NATIVE_PATCH.json')['binary']
 p=read(PG/'inputs/roundtrip0.json');a=read(PG/'answers/roundtrip0.json');p['ties']=read(G/'ties/TRUE.json')['groups'];stem=G/'tmp/roundtrip'
 child([G/'search',str(stem)+'.in',G/'lm_en.bin',str(stem)+'.final','0','1309001',str(stem)+'.warm'],'final_roundtrip',15)
 o=parse(str(stem)+'.final');assert o['plaintext']==a['plaintext']and certificate(p,o['key'],o['plaintext'])
 dump('FINAL_ROUNDTRIP',dict(status='PASS',characters=1027,binary=pin(G/'search'),same_unique_case_as_setup=True,reason='Final binary recheck after the pre-calibration clock-field normalization; no model or puzzle-key logic changed.'))

def old_reference():
 # Score the old1301 rounded starting key without another annealing run.
 p=read(G/'inputs/positive1.json');stem=G/'tmp/old1301';native_input(p,str(stem)+'.in')
 child([G/'search',str(stem)+'.in',G/'lm_en.bin',str(stem)+'.out','0','1283',PG/'outputs/positive75.warm'],'old1301_start',15)
 o=parse(str(stem)+'.out');ans=read(G/'answers/positive1.json')
 r=dict(start_correct=sum(x==y for rr,tt in zip(ans['plaintext'],o['plaintext'])for x,y in zip(rr,tt)),start_names=sum(x==y for x,y in zip(ans['key']['q'],o['key']['q'])),start_reader_hits=o['reader_hits'],start_certificate=certificate(p,o['key'],o['plaintext']),old_start_pin=pin(PG/'outputs/positive75.warm'),receipt=read(PR/'GRADE_positive75.json')['rows'][0],no_annealing_rerun=True)
 dump('OLD1301_REFERENCE',r);return r

def aggregate(rows):
 keys=sorted({(r['language'],r['fraction'],r['arm'])for r in rows})
 return [dict(language=lang,fraction=frac,arm=arm,seeds=len(rr),passes=sum(r['success']for r in rr),median_correct=statistics.median(r['correct']for r in rr),warm_correct=[r['warm_correct']for r in rr],median_warm=statistics.median(r['warm_correct']for r in rr),median_raw=statistics.median(r['smoother_correct']for r in rr if r['smoother_correct']is not None)if any(r['smoother_correct']is not None for r in rr)else None)
  for lang,frac,arm in keys for rr in [[r for r in rows if(r['language'],r['fraction'],r['arm'])==(lang,frac,arm)]]]

def fold(text):
 folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  pp=pin(p);marker='<!-- FOLDED1309 '+pp['path']+' '+pp['sha256']+' -->';body=p.read_text()
  def rebase(m):
   target=m[2]
   if not target.startswith('../'):return m[0]
   dest=(p.parent/target.split('#',1)[0]).resolve()
   if (ROOT/'notes'/target.split('#',1)[0]).resolve().exists()or not dest.is_relative_to(ROOT):return m[0]
   return m[1]+os.path.relpath(dest,ROOT/'notes')+('#'+target.split('#',1)[1]if'#'in target else'')+m[3]
  body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
  already=bool(re.search(r'<!-- FOLDED\S* '+re.escape(pp['path'])+' '+pp['sha256']+r' -->',text))
  if not already:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
  pp['already_folded']=already;folded.append(pp);p.unlink()
 dump('LEDGER_FOLD',dict(rows=folded));return text

def finish():
 clock('closeout_before');final_roundtrip();s1=read(R/'STAGE1.json');stages={n:read(R/(n+'.json'))for n in ('STAGE2A','STAGE2B','STAGE3')if(R/(n+'.json')).exists()};ref=old_reference();audit=replay()
 control=[r for r in s1['rows']if r['mode']=='full'];prefix=next(r for r in s1['rows']if r['mode']=='prefix')
 rows=stages.get('STAGE2B',{}).get('rows',[])+stages.get('STAGE3',{}).get('rows',[]);warms=stages.get('STAGE2A',{}).get('rows',[]);agg=aggregate(rows);wagg=aggregate(warms)
 lowest={arm:{lang:min(r['fraction']for r in rows if r['language']==lang and r['arm']==arm and r['success'])for lang in ('en','fi')if any(r['language']==lang and r['arm']==arm and r['success']for r in rows)}for arm in ('NONE','TRUE','SHUFFLED','DETECTED')}
 if s1['status']!='PASS':answer=f"The reproducible 75% control passes {s1['passes']}/3 seeds, below the required 2/3; the lower-letter experiment stops."
 elif not any(stages.get('STAGE2B',{}).get('lift',{}).values()):answer='The fixed-work warm start does not establish the required NONE-versus-TRUE lift at 25%.'
 else:answer='The fixed-work pilot shows a conditional tie lift; the lower rungs and shuffled controls delimit it.'
 readable=sum(r['success']for r in s1['rows']+rows if'NULL'not in r['arm'])
 time_stop=read(R/'TIME_LIMIT.json')if(R/'TIME_LIMIT.json').exists()else None
 time_text=('Time-limited continuation: '+time_stop['blocker']+' Unrun calls: '+', '.join(time_stop['unrun'])+'.')if time_stop else''
 readable_sentence=f'Readable synthetic practice text appeared in {readable} certified counted call(s).'if readable else'No new readable practice text appeared.'
 nxt='Trace exact move and name constraints at the first failing English75% warm-start observation before another lower-letter pilot.'if s1['status']!='PASS'else'Test exact partial-name and move completion across true copy classes on the weakest25% synthetic cell.'
 def low(arm):return ', '.join(lang.upper()+': '+(str(int(lowest[arm][lang]*100))+'%'if lang in lowest[arm]else'none tested passing')for lang in ('en','fi'))
 verdict=stages.get('STAGE2B',{}).get('lift',{});structural=stages.get('STAGE3',{}).get('structural',{})
 verdict_text='; '.join(lang.upper()+': '+('LIFT'if v else'NO LIFT')for lang,v in verdict.items())or'not run: positive-control stop'
 structural_text='; '.join(lang.upper()+': '+('structural lift'if v else'no structural lift')for lang,v in structural.items())or'not run: prerequisite unmet'
 table='\n'.join(f"|{r['seed']} {'prefix'if r['mode']=='prefix'else'TRUE'}|{r['correct']}|{r['names_correct']}|{r['warm_correct']}|{r['smoother_correct']if r['smoother_correct']is not None else'—'}|{'yes'if r['certificate']else'no'}|"for r in s1['rows'])
 pilot_table='\n'.join(f"|{r['language'].upper()} {int(r['fraction']*100)}% {r['arm']}|{r['passes']}/{r['seeds']}|{r['median_correct']:g}|{r['warm_correct']}|"for r in agg)
 warm_table='\n'.join(f"|{r['language'].upper()} {int(r['fraction']*100)}% {r['arm']}|{r['median_warm']:g}|{r['median_raw']:g}|"for r in wagg)
 curves=[]
 for r in s1['rows']:
  cc=r['checkpoints'];curves.append(str(r['seed'])+(' prefix'if r['mode']=='prefix'else' TRUE')+': '+','.join(str(c['correct'])+'/'+str(c['names_correct'])for c in cc))
 if s1['status']!='PASS':
  diagnosis=f"The retained warm key already misses the answer: TRUE warm counts {[r['warm_correct']for r in control]}; raw smoother counts {[r['smoother_correct']for r in control]}. Old1301 starts at {ref['start_correct']}/1027 with {ref['start_names']}/29 names, then certifies 1027 after {ref['receipt']['proposals']:,} proposals. This locates initialization and search-path failure; unchanged rounding is performed before annealing, with no late rounding stage. The curves show whether subsequent search repairs that start. Different smoother/annealer seeds and fixed counts prevent a causal wall-budget comparison."
 else:diagnosis='The required75% seed control passes; all later inferences remain conditional on the same reused synthetic plants.'
 work=read(R/'WORK.json');duration=clock('report_clock');free=shutil.disk_usage(ROOT).free
 note=f'''# TCCHRON2 — step1309, lane1

**{answer}** {readable_sentence} Synthetic development only; no Eye read/hash/fit, new cohort, p83 or owner-gate credit.

|EN75% seed/start|Correct/1027|Names/29|Warm key|Raw smoother|Exact replay|
|---|---:|---:|---:|---:|---|
{table}

Pass is≥1007/1027 plus a legal key satisfying supplied letters and arm ties and independently re-encrypting all nine bodies exactly. Such a witness certifies every residual difference as ciphertext-equivalent. Counts include supplied letters:25%/10%/0% supply253/98/0, propagated by TRUE to253/101/0. Invalid projections are not recovered passages. Seed1309001's duplicate is reproducibility only, not a fourth seed.

{diagnosis} {time_text}

Checkpoint curves (correct characters/names): warm, eight equal proposal intervals, final retained legal candidate. Full scores, reader hits and proposal indices are in GRADE receipts.
{'  '.join(curves)}

{('|Cell/arm|Passes/seeds|Median correct/1027|Warm key by seed|'+chr(10)+'|---|---:|---:|---|'+chr(10)+pilot_table)if agg else'25% full pilot: not run under the positive-control stop rule.'}

{('|Warm-only cell/arm|Median selected key/1027|Median raw smoother/1027|'+chr(10)+'|---|---:|---:|'+chr(10)+warm_table)if wagg else'Warm-start-only25%/10%/0% table: EN and FI, NONE/TRUE/SHUFFLED, all unrun under that same stop rule.'}

NONE versus TRUE: **{verdict_text}**. TRUE versus SHUFFLED: **{structural_text}**. Lowest pilot pass: {'; '.join(arm+' '+low(arm)for arm in lowest)}. The separate75% control is not a lower-letter rung. Unrun controls support no verdict.

Fixed work: {work['prefix_steps']} prefix sweeps and{work['chrono_steps']} chronological sweeps; {work['proposals']:,} annealing proposals/call, calibrated once to about 1200s with two simultaneous samples. Prefix-only uses min(480,twice prefix count); at 0% the absent prefix allocation becomes twice the chronological count. The unchanged1301 objective, legal rounding, moves, temperature schedule and every-proposal tie assertions remain. TRUE651 classes; DETECTED697 frozen thinned classes, not validated blind detection. Clean SHUFFLED protects entire supplied-letter classes; zero wrong propagated letters. Counts and source pins froze before grading. The recorded count-clamp,0% allocation and launcher-deadline corrections preserve numerical work; the last corrects only the watchdog before the full pilot.

Correctness: one known-key1027/1027 round trip; broken tie rejected; both LMs match pinned binary tables; full seed1309001 repeated twice gives bitwise-identical soft tables, rounded keys and final native output. Physical final replay:{sum(r['characters']for r in audit):,} emissions; zero tie violations. Outputs/checkpoints sealed before answer-based grading; procedural separation, not OS isolation. Native clock fields encode proposal indices in fixed mode; elapsed seconds remain in child receipts.

|Date|Step|Solver/version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1309|Chronological1266+1283/1301 fixed work; narrow L1249, names unknown,p=29; ties NONE/TRUE/DETECTED|TRUE control EN75%; lower-letter frontier unchanged|{work['proposals']:,} proposals + fixed sweeps,~1200s/call;2workers|

Start2026-11-11T07:29:00Z;12600s awake cap; report at{duration:.1f}s, with UTC/disk checkpoints each stage. Initial disk{read(R/'START.json')['free_bytes']/1024**3:.2f}GiB; final{free/1024**3:.2f}GiB, every launch≥6GiB. All bulk/temp/cache under generated/tc1309, below1GiB. All children timed/reaped. No other-lane paths, installs, accounts, game, contacts/posts, other-process actions or settings changes. AGENTS and historical receipts preserved.

Receipts: [summary](../results/tcchron2_1309_20261111/SUMMARY.json), [physical replay](../results/tcchron2_1309_20261111/REPLAY.json), [bulk manifest](../results/tcchron2_1309_20261111/BULK_MANIFEST.json).

NEXT: {nxt}
'''
 (ROOT/'notes/TCCHRON2_20261111.md').write_text(note)
 summary=dict(answer=answer,readable_practice_calls=readable,positive_passes=s1['passes'],positive_seeds=3,positive_rows=s1['rows'],pilot=agg,warm_only=wagg,lowest=lowest,NONE_vs_TRUE=verdict,TRUE_vs_SHUFFLED=structural,next=nxt,owner_gate_credit=0,time_limit=time_stop)
 dump('SUMMARY',summary)
 dump('STAGES',dict(stage0='PASS',stage1=s1['status'],**{n:stages.get(n,{}).get('status','NOT_RUN_POSITIVE_STOP'if s1['status']!='PASS'else'NOT_RUN_PREREQUISITE')for n in ('STAGE2A','STAGE2B','STAGE3')}))
 ledger=ROOT/'notes/IDEAS.md';text=fold(ledger.read_text());assert '<!-- BEGIN_TCCHRON1307 -->'in text
 daily=f'''<!-- BEGIN_DAILY_STEP1309 -->
## Daily summary — November 11, 2026, step1309

We made the practice-message search stop after fixed amounts of work so repeating the same starting choices gives the same answer.
Repeating those choices produced identical starting guesses and final answers.
The English control with three quarters of its letters supplied passed {s1['passes']} of three tries, and the prefix-only comparison recovered {prefix['correct']} of 1,027 letters.
{('The control stop rule prevented the harder tests, so this run cannot say whether ties replace missing letters.'if s1['status']!='PASS'else'The harder practice tests are recorded below, with true and shuffled repeats compared separately.')}
The real puzzle was never opened or fitted, and the next task is {nxt[0].lower()+nxt[1:]}
<!-- END_DAILY_STEP1309 -->

'''
 block=f'''\n\n<!-- BEGIN_TCCHRON2_1309 -->
### TCCHRON2 — step1309

|Tier|Hypothesis|Expected observation/test|Result/scope|
|---|---|---|---|
|1|Fixed work makes the chronological tie-aware small-deck control reproducible over runs and robust over seeds.|Repeat1309001 twice bitwise; TRUE EN75 seeds1309001–3 require2/3 passes; prefix-only seed1309001; ≥1007 plus legal all-nine replay.|UNCLEAR: {answer} [Report](TCCHRON2_20261111.md).|
|1|True ties replace supplied letters at 25%, then10% and0%.|Warm-only EN/FI NONE/TRUE/SHUFFLED2seeds per cell; full25% NONE/TRUE2seeds; lift=one extra pass or150 median characters.|{'UNCLEAR: unrun by required positive-control stop.'if s1['status']!='PASS'else'UNCLEAR: conditional results in report and SUMMARY.'} No Eye fit, family exclusion or recovery-gate credit.|

Numerical line: TRUE75% {s1['passes']}/3; median{statistics.median(r['correct']for r in control):g}/1027; warm{[r['warm_correct']for r in control]}; prefix{prefix['correct']}/1027. Repeated seed bitwise identical.

|Date|Step|Solver/version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1309|Fixed-work chronological1266+1283/1301; narrow L1249,names unknown,p29;NONE/TRUE/DETECTED|TRUE EN75%control; pilot lowest{' / '.join(low(a)for a in ('NONE','TRUE','DETECTED'))}|{work['proposals']:,} proposals+fixed sweeps;~1200s/call;2workers|

NEXT: {nxt}
<!-- END_TCCHRON2_1309 -->
'''
 assert '<!-- BEGIN_TCCHRON2_1309 -->'not in text;ledger.write_text(daily+text+block)
 mp=ROOT/'data/research-map.json';data=read(mp)
 for node in data['nodes']:
  if node['id']in ('deck-shuffles','tc-k0-unpowered-1234'):
   assert any(e['path']=='notes/TCCHRON_20261111.md'for e in node['evidence'])
   node['evidence'].append(dict(label='TCCHRON2 1309 fixed-work reproducibility and three-seed control',path='notes/TCCHRON2_20261111.md'))
   node['observed']+=f" Step1309: bitwise fixed-work duplicate PASS; TRUE EN75 {s1['passes']}/3 seeds; correct{[r['correct']for r in control]}, prefix{prefix['correct']}/1027. "+answer
   node['limits']+=' Step1309 repeats the same development plants; fixed work removes run-time stopping variability, not seed sensitivity. No fresh gate, Eye fit or p83 credit.';node['next']=nxt
 write(mp,data)
 dump('LEDGER_RECONCILIATION',dict(step1307='Already present in IDEAS and both map nodes; verified and preserved without duplication.',step1309='Added to IDEAS and the same existing nodes.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];total=sum(p['bytes']for p in files);assert total<1024**3
 dump('BULK_MANIFEST',dict(files=files,total_bytes=total,dependencies='Python3.12,numpy,scipy,clang++; no installs',seeds=[1309001,1309002,1309003],commands=[[PY,'-B','scripts/tc1309_run.py',m]for m in ('setup','repeat','positive')]+[[PY,'-B','scripts/tc1309_ladder.py',m]for m in ('warm','pilot','extension')]+[[PY,'-B','scripts/tc1309_finish.py']],regeneration='Use Python at /Users/vycdev/eyeloop/venv/bin/python -B. tc1309_run.py setup restores pinned1307 bulk and builds native code. Historical WORK.json supplies frozen counts (do not recalibrate for exact reproduction). Run repeat, positive; only if STAGE1 PASS run tc1309_ladder.py warm then pilot then conditional extension; run tc1309_finish.py. A new authorized run needs new paths and clock. Recreate missing1283/1307 bulk with their exact pinned sources before setup; no answer-based output restoration.',determinism='Scientific native outputs, soft tables and rounded keys are bitwise seed reproducible; receipt timestamps and elapsed duration vary.'))
 dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_checkpoint'),bulk_bytes=total,free_bytes=free,note_words=len(note.split()),all_children_reaped=True,next=nxt));print(json.dumps(summary),flush=True)

if __name__=='__main__':finish()
