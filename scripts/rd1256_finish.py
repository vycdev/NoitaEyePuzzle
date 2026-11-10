"""Compact sealed-results closeout, ledger and owned bulk manifest."""
from rd1256_common import *

def main():
 clock('closeout');campaign=read(R/'CAMPAIGN1256.json');controls=read(R/'CONTROLS1256.json');events=[json.loads(x) for x in (R/'CHILDREN1256.jsonl').read_text().splitlines()];launched=[(x['tag'],x['pid']) for x in events if x['event']=='launch'];reaped=[(x['tag'],x['pid']) for x in events if x['event']=='reap'];assert sorted(launched)==sorted(reaped)
 for x in read(R/'PINS1256.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
 for x in read(R/'FREEZE1256.json')['code']:assert pin(ROOT/x['path'])==x
 monitor=[]
 for ev in events:
  if ev.get('event')!='reap' or not ev.get('reason'):continue
  late=G/'outputs'/(ev['tag']+'.late_uncredited.json');record=dict(event=ev)
  if late.exists():
   terminal=read(late);record.update(late=pin(late),terminal_status=terminal.get('status'),terminal_keys=len(terminal.get('keys',[])))
  monitor.append(record)
 dump('MONITOR1256',dict(utc=utc(),exceptions=monitor,policy='Terminal outputs discarded under the frozen supervisor remain uncredited; CAPPED isUNKNOWN. A failed memory read at terminal exit on one shuffled control retained complete soft tables and an uncredited UNSAT terminal file; the cause is not established. No solver setting changed.'))
 from rd1256_puzzle import model
 for sp in sorted(R.glob('SEAL_*.json')):
  for r in read(sp)['rows']:
   for field in ('input','output','marginals','soft','rounding'):
    if field in r:assert pin(ROOT/r[field]['path'])==r[field]
   p=read(ROOT/r['input']['path']);out=read(ROOT/r['output']['path'])
   for key in out['keys']:model.verify(p,key)
 helper_start=time.monotonic();cmd=[PY,'-B','scripts/m98_1158_limit.py','120','scripts/rd1256_replay.py'];helper=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=125);hp=G/'outputs'/'replay_helper.log';hp.write_text(helper.stdout);dump('HELPER1256',dict(utc=utc(),command=cmd,seconds=time.monotonic()-helper_start,returncode=helper.returncode,log=pin(hp),supervisor=pin(ROOT/'scripts/m98_1158_limit.py'),reaped=True));assert helper.returncode==0,helper.stdout;print(helper.stdout,flush=True)
 grades=[(x,read(R/('GRADE_'+x['stage']+'.json'))) for x in campaign['done']];p16=read(R/'GRADE_pilot16.json');s2=read(R/'STAGE2_1256.json');cohort=campaign.get('cohort');kstar=campaign.get('highest_pilot_2of2') if cohort and cohort['POWERED'] else None
 pct=lambda v:f'{100*v:.2f}%'
 table='|Test|Legal-key certificates, plants|Moved-row top-1 / top-5, plant; shuffled control|Inclusive seconds per call|\n|---|---|---|---|\n'
 timing=[];scaling=[]
 for stage,g in grades:
  a=g['aggregate']['plant'];b=g['aggregate']['shuffle'];plant=(pct(a['moved_top1_accuracy'])+' / '+pct(a['moved_top5_accuracy'])) if a['moved_rows'] else 'not measured';control=(pct(b['moved_top1_accuracy'])+' / '+pct(b['moved_top5_accuracy'])) if b['moved_rows'] else 'not run';ts=', '.join(f"{r['seconds']:.2f}" for r in g['rows']);table+=f"|{stage['stage']}|{g['certified']}/{g['plants']}|{plant}; {control}|{ts}|\n"
  st=[r['soft_seconds'] for r in g['rows'] if r['type']=='plant' and r.get('soft_seconds') is not None];
  passes=[]
  for rr in g['rows']:
   if rr['type']!='plant':continue
   md=read(G/'outputs'/(rr['tag']+'.json')).get('soft') or {};it=md.get('iterations',0);sec=md.get('seconds')
   if it and sec is not None:passes.append(dict(tag=rr['tag'],iterations=it,seconds=sec,seconds_per_completed_iteration=sec/it))
  timing.append(dict(stage=stage['stage'],soft_seconds=st,passes=passes,inclusive_seconds=[r['seconds'] for r in g['rows']]))
  if stage['stage'].startswith('pilot') and passes:scaling.append('k'+str(stage['k'])+': '+', '.join(str(z['iterations'])+' iterations in '+f"{z['seconds']:.2f}s" for z in passes))
 lower=[dict(stage=st['stage'],certified=g['certified'],plants=g['plants'],statuses=[rr['status'] for rr in g['rows']],correct_characters=[rr.get('correct') for rr in g['rows']]) for st,g in grades if st['stage'].startswith('rung')];dump('LOWER_RUNGS1256',dict(utc=utc(),rows=lower,soft_scope='1254soft pass needs full text and card names; T/L100 use pinned 1245 exact backend only. L100 supplies896of1027characters.'));lowerbrief='; '.join(z['stage']+': '+str(z['certified'])+'/'+str(z['plants'])+' legal keys ('+', '.join(z['statuses'])+')' for z in lower);ctrl=read(R/'LADDER_CONTROLS1256.json')['rows'];ct='; '.join(f'k{k} '+str(sum(r['k']==k and r['certified'] for r in ctrl))+'/2' for k in (1,2,4,8));anatomy=[]
 for r in p16['rows']:
  if r['type']=='plant' and 'anatomy' in r:
   a=r['anatomy'];anatomy.append(f"{r['tag']}: {a['query_correct_letters']}/{a['unknown_letters']} unknown moves agree on all queried rows, {a['original_correct_letters']}/{a['unknown_letters']} match the original whole move, {a['beam_checks']} round/beam replays")
 if campaign['stop']=='STAGE2_STOP':
  answer=f"The frozen converter certifies {p16['certified']}/2 fresh k=16 supplied-text puzzles; the Stage 2 stop closes the ladder. No k20/k26 cohort or T pilot is eligible."
  nexttask='Build an exact completion of partially observed legal moves from all high-confidence moved rows, then retest fresh k=16 supplied-text puzzles.'
 elif kstar==26:
  answer=f"The legal-move converter passes the K cohort with all 26 variable moves unknown: {cohort['certified']}/4 exact plants and {cohort['null_legal']}/2 legal null keys. The conditional lower-rung results are below."
  nexttask='Extend the global soft card-table pass to learn unknown card names from supplied text, then test fresh T-rung practice puzzles.'
 else:
  answer=f"The highest 2/2 pilot is k={campaign.get('highest_pilot_2of2')}; powered cohort k* is {kstar if kstar else 'not established'} for this converter."
  nexttask='Diagnose the first failing unknown-move level using moved-row and legal-completion ambiguity on fresh supplied-text puzzles.'
 a=p16['aggregate']['plant'];b=p16['aggregate']['shuffle'];lead=f"**{answer}** {lowerbrief}. No new readable text appeared: all K tests supply 1,027 plaintext letters and card names; no Eye input was read, hashed or fitted. CAPPED is UNKNOWN, never model rejection; these component tests supply no owner recovery-gate credit."
 tracked=f"2026-11-10 | 1256 | soft tables → legal rounding/beam → moved-row folded1245 | 1249 TC/K0, k={','.join(str(x['k']) for x in campaign['done'] if x['stage'].startswith('pilot'))}; cohort k*={kstar if kstar else 'unestablished'} | 1,027 letters and names at K | 600s inclusive, ≤120s soft"
 elapsed=clock('report',True)
 txt=f'''# TCROUND — step1256, lane1

{lead}

{table}
Cohort call times list four plants followed by two nulls; other rows list plants, except pilot16 which alternates plant/control.

The T and L100 calls use the pinned exact backend because the soft pass requires full text and card names. L100 supplies 896 characters; capped calls give no known-letter reduction.

Stage 1 passes: 10/10 fresh known-key round trips (10,270 characters), 2/2 injected reset/timing faults rejected, four exhaustive-mode 6–8-card legal-move/certificate sets and maximum scores equal brute force, and {ct}. Each accepted key independently passes literal physical, pull-encoder, decoder, legal-move and all-nine-body checks. Reduced checks establish correctness, not recovery power.

The converter uses the pinned 1254 surrogate tables and scores summed row log probabilities over legal identity, 3-cycle and two-disjoint-swap moves. Rows with off-diagonal maxima ≥.01 and their strongest targets form a support pool capped at 16; partial evidence is padded to 8 potential completion sites by remaining row mass. This restricted search is heuristic. It retains r=8 moves per letter, tests a 64-key score-ranked beam, then supplies at most 128 moved rows and zero identity rows as retractable assumptions to pinned 1245. A core releases its least-confident row; no guessed support or released row becomes a permanent domain restriction. Exact legal replay alone certifies.

At k=16, plant moved-row top-1/top-5 is {a['moved_top1']}/{a['moved_rows']} and {a['moved_top5']}/{a['moved_rows']}; shuffled control is {b['moved_top1']}/{b['moved_rows']} and {b['moved_top5']}/{b['moved_rows']}. The frozen 90%/10% signal rule {'passes' if s2['signal_pass'] else 'fails'}. {'; '.join(anatomy)}. Full per-letter, retained-choice, beam and core diagnostics are in the grade/anatomy receipts. Unqueried original-key differences can be legal equivalents. Soft passes: {'; '.join(scaling)}; TIMING1256 also records seconds per completed iteration; the 120 s cap limits any inference about convergence scaling. No higher-level result is inferred from a capped search.

The exact 1249 law, fixed 26-letter order, copied-prose projection, 1245 rungs and paired 24-swap null construction are preserved. A cohort passes only at ≥3/4 exact supplied texts with zero legal null output; null statuses remain explicit. Source works are PG75619, PG75623, WS:fi:Kärsivä_kukka_(1881), WS:fi:Kuoleva_vanki. Exact IDs, normalized whole titles and linked cross-provider aliases were checked against committed reservations through 1255 before plants. PG75623 is a magazine containing fiction; no fiction-only, independent-author or anthology-disjointness claim is made.

Start 2026-11-10T13:15:57Z; deadline 16:45:57Z; report charged elapsed {elapsed:.1f}s. Nonsleeping-Mac UTC elapsed is conservatively charged. Novelty/reservations were pushed before plants; converter freeze was pushed before Stage 2 plants. All outputs, marginal arrays and round choices were hash-sealed before answer grading; separation is procedural, not OS blinding. Calls include startup/build/replay, run as foreground children under own-child libproc memory/time limits, and every child is reaped. One shuffled control had a failed own-child memory read at process exit and remains CAPPED despite an uncredited UNSAT terminal file (MONITOR1256). One numerical worker per call; bulk/temp/cache under ignored generated/rd1256. Historical pins, owner 98%+proven-equivalence gate and AGENTS remain unchanged. No private fixture, historical answer, game/account access, external post, other-process intervention or settings change.

Tracked row: **{tracked}**.

Compact receipts: results/tcround_1256_20261110/. Input-only replay: `~/eyeloop/venv/bin/python -B scripts/rd1256_replay.py`; add `--fetch-sources` for strict-hash public-body restoration. BULK_MANIFEST1256 records seeds, commands, dependencies and owned-file hashes. Stage clocks/checkpoints and sealed per-call times are retained.

NEXT: {nexttask}
'''
 (ROOT/'notes/TCROUND_20261110.md').write_text(txt);dump('TIMING1256',dict(rows=timing,interpretation='Inclusive600s caps; soft120s cap. Timed caps do not measure unconstrained convergence scaling.'))
 ledger=(ROOT/'notes/IDEAS.md').read_text();summary=f'''We tested whether approximate card tables can be rounded into exact legal moves for practice puzzles.
The converter passed every required small correctness check and the tests with one, two, four and eight missing moves.
With every variable move hidden and the full practice text and card names given, it solved {cohort['certified'] if cohort else 0} of four fresh puzzles and returned no key for either comparison message.
Searches with the card names hidden returned no complete moves within the fixed time limits.
No readable Eye text appeared, and the next task is to teach the approximate method to learn the hidden card names.'''
 ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1256 -->.*?<!-- END_DAILY_STEP1256 -->','<!-- BEGIN_DAILY_STEP1256 -->\n## Daily summary — November 10, 2026, step 1256\n\n'+summary+'\n<!-- END_DAILY_STEP1256 -->',ledger,flags=re.S)
 assert '<!-- BEGIN_TCROUND1256 -->' not in ledger
 ledger+='\n\n<!-- BEGIN_TCROUND1256 -->\n### TCROUND — step1256\n\n|Tier|Hypothesis and expected observation|Test|Result and numerical scope|\n|---|---|---|---|\n'+f"|1|Whole legal moves convert useful soft moved rows into exact practice keys; expect2/2 at k16.|Pinned1254soft tables, legal log-score rounding,r8/beam64,moved-row-first retractable1245SAT;600s inclusive; fresh EN/FI and shuffled text.|UNCLEAR for model exclusion; k16 {p16['certified']}/2 certified; moved top1 {a['moved_top1']}/{a['moved_rows']} plant versus {b['moved_top1']}/{b['moved_rows']} control; cohort k*={kstar if kstar else 'unestablished'}. [Report](TCROUND_20261110.md).|\n\nTracked row: "+tracked+'.\n<!-- END_TCROUND1256 -->\n'
 folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  data=p.read_bytes();ledger+='\n\n<!-- FOLDED1256_FINAL '+str(p.relative_to(ROOT))+' '+sha(data)+' -->\n'+data.decode().replace('(../','(');p.unlink();folded.append(pin(p) if p.exists() else dict(path=str(p.relative_to(ROOT)),sha256=sha(data)))
 (ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FINAL1256',dict(utc=utc(),folded=folded));subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)];dump('BULK_MANIFEST1256',dict(utc=utc(),files=files,total_bytes=sum(x['bytes'] for x in files),dependencies='Python3.12,numpy,python-sat/cadical195; one numerical thread. No installation.',commands=['python -B scripts/rd1256_setup.py','python -B scripts/rd1256_controls.py','python -B scripts/rd1256_campaign.py freeze','python -B scripts/rd1256_campaign.py','python -B scripts/rd1256_replay.py'],warning='Production refuses overwrite and retains original deadline. For new experiments use a new owned directory/clock and fresh seeds; input replay never searches or reads retained answers.'))
 dump('FINAL1256',dict(utc=utc(),elapsed_seconds=clock('finished',True),campaign=campaign,tracked_row=tracked,readable_new_text=False,no_eye=True,children_launched=len(launched),children_reaped=len(reaped),pins_preserved=True,next=nexttask));checkpoint('Final report ledger replay and artifact manifest',True)
if __name__=='__main__':main()
