"""Compact closeout, independent physical replay, shared ledger and manifests."""
from to1300_run import *

def fold_pending(text):
 rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  pp=pin(p);marker='<!-- FOLDED1300 '+str(p.relative_to(ROOT))+' '+pp['sha256']+' -->';body=p.read_text()
  def rebase(match):
   target=match[2]
   if not target.startswith('../'):return match[0]
   path,sep,anchor=target.partition('#')
   if (ROOT/'notes'/path).resolve().exists():return match[0]
   dest=(p.parent/path).resolve()
   if not dest.is_relative_to(ROOT):return match[0]
   return match[1]+os.path.relpath(dest,ROOT/'notes')+(sep+anchor if sep else '')+match[3]
  body=re.sub(r'(\[[^\]\n]*\]\()([^\s)]+)(\))',rebase,body)
  if marker not in text:text+='\n\n'+marker+'\n'+body.rstrip()+'\n'
  rows.append(pp);p.unlink()
 prior=read(R/'LEDGER_FOLD.json')['rows']if(R/'LEDGER_FOLD.json').exists()else[]
 dump('LEDGER_FOLD',dict(rows=prior+rows,links_rebased=True));return text,rows

def replay():
 clock('audit_before');chars=0;calls=0;complete=0;source=read(R/'PILOT_FREEZE0.json')['source'];assert pin(ROOT/source['path'])==source
 rest=read(R/'RESTORE.json')
 for pp in rest['pins']:assert pin(ROOT/pp['path'])==pp
 for rr in rest['plants']:
  for key in ('old_input','old_answer','input','answer'):assert pin(ROOT/rr[key]['path'])==rr[key]
 for model in rest['LM']['models']:
  for key,suffix in (('native_table','bin'),('tables','npz')):assert pin(G/f'lm_{model["language"]}.{suffix}')['sha256']==model[key]['sha256']
 assert read(R/'TOY.json')['enumerated_key_text_pairs']==14515200
 for lang in ('en','fi'):
  cc=[json.loads(v)for v in (G/'tmp'/f'audit_{lang}.json.curve.jsonl').read_text().splitlines()];assert len(cc)==918 and all(v['true_key_in_exact_domains']for v in cc)
 for seal in sorted(R.glob('SEAL_*.json')):
  ss=read(seal);pp=ss['output'];assert pin(ROOT/pp['path'])==pp;out=read(ROOT/pp['path']);tag=Path(pp['path']).stem;p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));g=read(R/('GRADE_'+tag+'.json'));pt=out.get('plaintext',[])
  correct=sum(x==y for rr,tt in zip(pt,ans['plaintext'])for x,y in zip(rr,tt));assert correct==g['correct'];assert sum(map(len,pt))==g['covered']
  full=len(pt)==9 and all(len(rr)==len(cc)for rr,cc in zip(pt,p['ciphertext']));cert=full and 'key'in out and certificate(p,out['key'],pt);assert cert==g['certificate']
  if 'key'in out:
   assert out['key']['q']==p['fixed_q'];chars+=physical(p,out['key'],pt);assert abs(lm_score(pt,p['language'])-out['lm'])<1e-7
  calls+=1;complete+=cert
  curve=G/'outputs'/(tag+'.json.survival.jsonl')
  if curve.exists():assert read(R/(tag+'.survival.json'))==[json.loads(v)for v in curve.read_text().splitlines()]
 life=[json.loads(v)for v in (R/'CHILDREN.jsonl').read_text().splitlines()];la=[r for r in life if r['event']=='launch'];re=[r for r in life if r['event']=='reap'];assert sorted(r['pid']for r in la)==sorted(r['pid']for r in re) and all(r['reaped']for r in re)
 assert all(r.get('verified_absent')for r in re if r.get('returncode')is None)
 dump('REPLAY',dict(status='PASS',calls=calls,complete_certificates=complete,independent_physical_prefix_characters=chars,full_key_control_characters=3081,toy_pairs=14515200,old_pins_unchanged=True,children_launched=len(la),children_reaped=len(re),OS_reaped_unknown_exit=sum(r.get('returncode')is None for r in re),deadline_cleanup_kills=sum(r.get('returncode')==-9 for r in re)));clock('audit_checkpoint')

def finish():
 clock('closeout_before');assert read(R/'STAGE3.json')['status']=='COMPLETE';replay()
 p=read(R/'STAGE1_0.json')['rows'];dump('PILOT_LAYERS',dict(rows=[dict(tag=r['tag'],layers=[json.loads(v)for v in (G/'outputs'/(r['tag']+'.json.progress.json.layers.jsonl')).read_text().splitlines()])for r in p]));w=read(R/'STAGE3.json');baselines=w['baselines'];wrong=w['rows'];assert not any(r['success']for r in p)
 exact=[r for r in wrong if r['exact_death_certified']];beamdeaths=[r for r in wrong if r['death_position']is not None];capped=[r for r in wrong if r['status']=='CAPPED']
 assert not any(r['certificate']for r in p+wrong+baselines),'REVIEW_UNEXPECTED_COMPLETE_DECODE'
 nxt='Build a names-clamped lazy backtracker with endpoint propagation, then repeat the same 83-card half-known controls.'
 answer='True card names do not make this finite-width lazy search tractable at83 cards: both half-known pilots fail before reading the missing text.'
 table='\n'.join('|'+str(r['language']).upper()+'|511|'+str(r['correct'])+'/1027|'+str(r['covered'])+'|'+('yes'if r['certificate']else'no')+'|'+f"{r['seconds']:.2f}"+'|'for r in p)
 losses='; '.join(r['language'].upper()+': event'+str(r['survival']['first_loss']['event'])+', position'+str(r['survival']['first_loss']['position'])+', '+str(r['survival']['first_loss']['generated'])+' generated'for r in p)
 lasts='; '.join(r['language'].upper()+': event'+str(r['events'])+', position'+str(r['survival']['last']['position'])for r in p)
 deathtable=[]
 for k in (1,2,5,20):
  cells=[]
  for lang in ('en','fi'):
   rr=[r for r in wrong if r['k']==k and r['language']==lang];dd=[str(r['death_position'])for r in rr if r['exact_death_certified']];bb=[str(r['death_position'])+'*'for r in rr if r['death_position']is not None and not r['exact_death_certified']];cells.append(', '.join(dd+bb)if dd+bb else 'none')
  deathtable.append('|'+str(k)+'|'+cells[0]+'|'+cells[1]+'|')
 times=[r['seconds']for r in exact];speed=f'{min(times):.4f}–{max(times):.4f}s native elapsed'if times else 'none'
 gaps=[r['matched_prefix_LM_gap_to_true_names']for r in wrong if r.get('matched_prefix_LM_gap_to_true_names')is not None]
 note=f'''# TCORACLE83 — step 1300, lane 1

**This frozen lazy beam fails with true names at 83 cards: neither half-known pilot returns a candidate or an all-nine certificate.** No complete readable recovery appeared. This tests one finite-width solver, not the tractability of every names-supplied method. No Eye input was read, hashed or fitted; no owner-gate credit.

|Language|Known|Correct|Emitted|All-nine certificate|Seconds|
|---|---:|---:|---:|---|---:|
{table}

Zero means no final candidate survived, rather than a saved text with 1,027 wrong characters. Lowest passing rung: **EN none; FI none**. The 25%/10%/0% ladder, matched shuffle nulls and fresh validation are skipped under their required prerequisites.

**Failure mechanism.** Width 2,048, diversity 64, 1,200-second cap, all 83 reset names clamped; unchanged 1283 float64 four-gram LM primary. The auxiliary smoother is replaced by frozen zero tie weights. During supplied text, every move explanation therefore has the same score. Both true keys are removed at event 4, position 2: EN has 6,562 candidates, FI 6,642. Each true key exists before width pruning. The beams subsequently empty at EN position 9 / FI position 12, after 1,842,792,430 / 143,529,844 branches. Neither is an exact inconsistency proof. The conditional retry requires caps with truth still alive, so it does not apply. PILOT_LAYERS and survival receipts give every completed observation's width, branches and retained true rank; pre-pruning ranks are uncomputed (-1). Pilot timings include observer cost.

**Correctness.** The 1294 source/1283 pins and both LMs match. All eight 1297 p83 packets regenerate exactly; full move answers are regenerated from their original seeds. Compact domains retain identity exclusions until a nonidentity image narrows the moves to compatible 3-cycles or two swaps. Explicit and symbolic toy solution sets equal the independent enumerator: 83,520 / 20,880 / 5,400 across 14,515,200 key/text pairs. Three p83 full-key controls recover and re-encrypt 3,081/3,081 characters. Separate diagnostic processes preserve truth at 918/918 observations per language, checking 115,372 historical move images; their results never steer search. Independent physical replay verifies every saved prefix.

**Wrong names.** Two plants per language, k = 1/2/5/20 random transpositions, three draws each: 48 calls, each capped at 60 seconds with 511 supplied letters. Four matched true-name controls return EN 59/51 and FI 53/68 correct supplied characters, all without certificates. Observers are disabled in both timing arms. Transpositions may overlap or cancel; actual displaced-name counts are recorded.

{len(exact)}/48 calls die before any pruning; {len(beamdeaths)-len(exact)} additional beam deaths follow pruning; {len(capped)} calls cap. Proved-rejection times: {speed}. Positions below are zero-based; * denotes an uncertified beam death.

|Transpositions|EN death positions /6|FI death positions /6|
|---:|---|---|
{chr(10).join(deathtable)}

Survivors' LM gaps on matching covered positions range from {min(gaps)if gaps else 'NA'} to {max(gaps)if gaps else 'NA'}. These supplied-prefix scores do not distinguish names. Individual correct/1027 counts, certificates, death positions and times are in [STAGE3](../results/tcoracle_1300_20261111/STAGE3.json). This beam cannot yet serve as an exact names test after width pruning.

|Date|Step|Solver / version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1300|Lazy exact domains / narrow L1249, names supplied, p83/A27/3j|No passing rung; EN/FI 511 fail|1,200s/call; width 2,048; wrong names 60s; ≤2 workers|

Start **2026-11-11T04:19:01Z**; 12,600-second awake limit, UTC stage checkpoints in CLOCK/CLOSE. Initial disk {read(R/'START.json')['free_bytes']/1024**3:.2f} GiB; ≥6 GiB before launches. Bulk/cache/temp: generated/to1300. Calls have native/outer deadlines and background QoS. One controller cleanup error was repaired without reruns or solver changes; its adopted child was confirmed OS-reaped, exit code unknown. RUNNER_REPAIR preserves the delta. Historical sources, receipts and AGENTS are preserved; no installs, other-lane writes, accounts, game, contacts or settings changes.

NEXT: {nxt}
'''

 (ROOT/'notes/TCORACLE_20261111.md').write_text(note)
 summary=dict(answer=answer,pilot=p,lowest_passing=dict(en=None,fi=None),wrong_names=dict(calls=len(wrong),exact_deaths=len(exact),all_deaths=len(beamdeaths),uncertified_beam_deaths=len(beamdeaths)-len(exact),capped=len(capped)),stage2='NOT_RUN: no Stage1 pass',stage4='NOT_RUN: no common passing rung',readable_complete_recovery_outputs=0,owner_gate_credit=0,next=nxt)
 dump('SUMMARY',summary);dump('STAGES',dict(stage0='PASS',stage1='FAIL both; truth pruned before beam exhaustion',stage2='NOT_RUN: conditional prerequisite failed',stage3='COMPLETE',stage4='NOT_RUN: conditional prerequisite failed',retry='NOT_RUN: both beams exhaust after width pruning; conditional alive-at-time-cap rule does not apply'))
 ledger=ROOT/'notes/IDEAS.md';text,folds=fold_pending(ledger.read_text());daily=f'''<!-- BEGIN_DAILY_STEP1300 -->
## Daily summary — November 11, 2026, step1300

We supplied every correct card name and tested whether the search could read eighty-three-card practice messages with half their letters given.
Both English and Finnish searches stopped before recovering the missing text, and neither returned a complete readable answer.
The exact move checks passed, but keeping only two thousand forty-eight possibilities removed the true move explanation at the third character.
Forty-eight wrong-name tests produced {len(exact)} certain rejections, while the remaining cases need the limits recorded in the report.
The next task is to keep ambiguous moves open until later supplied letters can reject them, using the known card names to shorten each check.
<!-- END_DAILY_STEP1300 -->

'''
 block=f'''\n\n<!-- BEGIN_TCORACLE1300 -->
### TCORACLE83 — step1300

|Tier|Hypothesis|Test /control|Result /scope|
|---|---|---|---|
|1|Supplying true reset names makes missing-text lazy move search tractable at83cards.|PinnedL1249/3j/1283LM,511supplied; EN/FI1200s; exact toy sets,3full-key roundtrips,2true-key exactness audits.|UNCLEAR for family; solver fails0/2. EN{p[0]['correct']}/1027, FI{p[1]['correct']}/1027, no all-nine certificates; truth width-pruned at third character. Lower ladder/fresh stopped by prerequisite. [Report](TCORACLE_20261111.md).|
|1|Wrong reset names are cheap to reject exactly.|2plants/language, k1/2/5/20,3draws each,60s each;4matched true-name controls.|{len(exact)}/48 certified deaths; {len(beamdeaths)-len(exact)} other beam deaths; {len(capped)} caps. No readable recovery, Eye fit or owner-gate credit. [Individual calls](../results/tcoracle_1300_20261111/STAGE3.json).|

|Date|Step|Solver /version|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1300|Compact lazy exact domains /narrowL1249, **names supplied, p83**|No passing rung; EN/FI511 fail; lower untested|1200s/call,width2048; wrong names60s;≤2workers|

NEXT: {nxt}
<!-- END_TCORACLE1300 -->
'''
 assert '<!-- BEGIN_TCORACLE1300 -->'not in text;ledger.write_text(daily+text+block)
 mp=ROOT/'data/research-map.json';data=read(mp)
 for node in data['nodes']:
  if node['id'] in ('deck-shuffles','tc-k0-unpowered-1234'):
   node['evidence'].append(dict(label='TCORACLE1300 names-supplied p83 lazy-domain controls',path='notes/TCORACLE_20261111.md'))
   node['observed']+=f' Step1300 p83 names-supplied lazy domains: half-known EN/FI 0/2 passes, both true keys width-pruned at character3; wrong names {len(exact)}/48 exact deaths. No Eye fit or recovery-gate credit.'
   node['limits']+=' Step1300 domains are exact but finite-width pruning is heuristic; early supplied-text LM ties make neutral tie ranking uninformative. Names-unknown frontier unchanged.'
   node['next']=nxt
 write(mp,data)
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];dump('BULK_MANIFEST',dict(files=files,bytes=sum(p['bytes']for p in files),regeneration='In clean owned storage: python -B scripts/to1300_run.py setup; python -B scripts/to1300_run.py pilot 0; python -B scripts/to1300_wrong.py; python -B scripts/to1300_finish.py. Use lane venv Python; pinned public1283 sources and copied1297 packets/tables are verified. Timed beam output is not guaranteed bitwise identical.',dependencies='Python3.12,numpy,clang++; no installations',synthetic_only=True))
 dump('CLOSE',dict(utc=utc(),awake_seconds=clock('closeout_checkpoint'),free_bytes=shutil.disk_usage(ROOT).free,note_words=len(note.split()),all_helpers_reaped=True,next=nxt))
 print(json.dumps(summary),flush=True)
if __name__=='__main__':finish()
