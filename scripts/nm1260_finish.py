"""Concise answer, qualification anatomy, independent replay and lane1 ledger."""
from nm1260_campaign import *

def qualification_grade():
 data=read(R/'LADDER_CONTROLS1260.json');cases=[];rows=[]
 for row in data['rows']:
  tag=row['tag'];cases.append(dict(tag=tag,type='plant',k=row['k'],input=row['input'],answer=pin(G/'answers'/(tag+'.json'))));rows.append(dict(row,type='plant'))
 seal=[]
 for row in rows:
  d=dict(row)
  for suf,label in (('.marginals.npy','marginals'),('.names.npy','names'),('.soft.json','soft'),('.round.json','rounding')):
   p=Path(str(ROOT/row['output']['path'])+suf)
   if p.exists():d[label]=pin(p)
  seal.append(d)
 dump('SEAL_qualification',dict(utc=utc(),before_answer_reveal=True,development_not_fresh_pilot=True,rows=seal));return grade('qualification',cases,rows)

def main():
 clock('closeout');ctrl=read(R/'CONTROLS1260.json');qg=qualification_grade();campaign=read(R/'CAMPAIGN1260.json') if (R/'CAMPAIGN1260.json').exists() else dict(done=[],highest_passing_k=None,cohort='NOT_ELIGIBLE',L100='NOT_ELIGIBLE',stop='STAGE1_QUALIFICATION_FAILED')
 events=[json.loads(s) for s in (R/'CHILDREN1260.jsonl').read_text().splitlines()];launched=[(x['tag'],x['pid']) for x in events if x['event']=='launch'];reaped=[(x['tag'],x['pid']) for x in events if x['event']=='reap'];assert sorted(launched)==sorted(reaped)
 for x in read(R/'PINS1260.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
 if (R/'FREEZE1260.json').exists():ensure_freeze()
 for sp in sorted(R.glob('SEAL_*.json')):
  for row in read(sp)['rows']:
   for field in ('input','output','marginals','names','soft','rounding'):
    if field in row:assert pin(ROOT/row[field]['path'])==row[field]
 # The helper is a timed, reaped own child and stays in this task's storage.
 tick=time.monotonic();cmd=[PY,'-B','scripts/m98_1158_limit.py','120','scripts/nm1260_replay.py'];proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=125);lp=G/'outputs'/'replay_helper.log';lp.write_text(proc.stdout);dump('HELPER1260',dict(command=cmd,seconds=time.monotonic()-tick,returncode=proc.returncode,log=pin(lp),reaped=True));assert proc.returncode==0,proc.stdout
 print(proc.stdout,flush=True)
 grades=[(d,read(R/('GRADE_'+d['stage']+'.json'))) for d in campaign['done']]
 fmt=lambda num,den:f'{100*num/max(1,den):.1f}% ({num}/{den})'
 table='|Test|Certificates, plants; controls|Names top-1, plants; controls|Moved rows top-1, plants; controls|Inclusive seconds|\n|---|---|---|---|---|\n'
 def tab(stage,g):
  a=g['aggregate']['plant'];b=g['aggregate']['shuffle'];cn='not run' if not b['glyphs'] else fmt(b['top1'],b['glyphs']);cm='not run' if not b['moved_rows'] else fmt(b['moved_top1'],b['moved_rows']);cc=sum(x['certified'] for x in g['rows'] if x['type']=='shuffle');nc=sum(x['type']=='shuffle' for x in g['rows']);times=', '.join(f"{x['seconds']:.1f}" for x in g['rows']);return f"|{stage}|{g['certified']}/{g['plants']}; {cc}/{nc} shuffled|{fmt(a['top1'],a['glyphs'])}; {cn}|{fmt(a['moved_top1'],a['moved_rows'])}; {cm}|{times}|\n"
 for k in sorted({x['k'] for x in qg['rows']}):
  ss=[x for x in qg['rows'] if x['k']==k];a={z:sum(x['naming'][z] for x in ss) for z in ('glyphs','top1','hungarian','bootstrap_top1','bootstrap_hungarian')};a.update({z:sum(x['moves']['counts'][z] for x in ss) for z in ('moved_rows','moved_top1')});table+=tab('qualification k'+str(k),dict(rows=ss,aggregate=dict(plant=a,shuffle=dict(glyphs=0,moved_rows=0)),certified=sum(x['certified'] for x in ss),plants=len(ss)))
 for st,g in grades:table+=tab(st['stage'],g)
 if ctrl['status']!='PASS':
  answer='The names-unknown solver did not qualify: '+str(ctrl.get('stop'))+'. No fresh pilot, cohort or partial-text run is eligible.';nexttask='Diagnose reset-name recovery on the failed full-size qualification using exact supplied moves versus fitted moves, with early-position evidence held fixed.'
 else:
  cohort=campaign['cohort']
  if isinstance(cohort,dict):answer=f"All26moves and names unknown: cohort {cohort['certified']}/4 legal plant keys, {cohort['null_legal']}/2 legal null keys; cohort {'passes' if cohort.get('passed') else 'fails'} the frozen rule."
  else:answer=f"Highest passing names-unknown pilot k={campaign['highest_passing_k'] if campaign['highest_passing_k'] is not None else 'unestablished'}; the fresh ladder stops under the frozen rule. Cohort and L100 are not eligible."
  nexttask='Improve the first failing names-unknown rung using the sealed name and moved-row anatomy, then repeat fresh controls.'
  if campaign['done']:
   gg=read(R/('GRADE_'+campaign['done'][-1]['stage']+'.json'));badcontrols=[x for x in gg['rows'] if x['type']=='shuffle' and x['naming']['top1']>x['naming']['bootstrap_top1']]
   if badcontrols:nexttask='Calibrate naming accuracy against a larger matched shuffled-text sample, then predeclare the next names-unknown pilot.'
  if isinstance(cohort,dict) and cohort.get('passed'):nexttask='Develop and qualify the names-unknown partial-text solver on fresh L100 practice puzzles, including matched nulls.'
 anatomy=[]
 for rr in qg['rows']:
  nm=rr['naming'];anatomy.append(dict(tag=rr['tag'],naming=nm,positions=rr['position_bins'],moved=rr['moves']['counts'],status=rr['status'],conversion=rr.get('conversion_stage')))
 dump('QUALIFICATION_ANATOMY1260',dict(utc=utc(),rows=anatomy,interpretation='Naming accuracy is scored over all83glyphs; position bins weight the glyph observations at those positions. They are not independent samples. Move accuracy uses planted queried paths. A capped exact search is UNKNOWN; it does not exclude the puzzle family.'))
 tracked='2026-11-10 | 1260 | joint reset-name/move Sinkhorn → Hungarian/1256 round/beam → retractable1245 | 1249 TC/K0, names unknown; k='+','.join(map(str,sorted({x['k'] for x in qg['rows']})))+' qualification; pilots '+','.join(str(x['k']) for x in campaign['done'] if x['stage'].startswith('pilot'))+'; powered k* '+('26' if isinstance(campaign['cohort'],dict) and campaign['cohort'].get('passed') else 'unestablished')+' | all 1,027 letters | 600s inclusive, ≤240s joint soft'
 tiny=read(R/'TINY1260.json');elapsed=clock('report',True);failure_rows=[x for _,g in grades for x in g['rows'] if x['type']=='plant' and not x['certified']];anatomy_text=''
 if failure_rows:
  details=[]
  for x in failure_rows[:2]:
   nm=x['naming'];mv=x['moves']['counts'];pb=x.get('selected_move_path_by_position',[]);early=sum(z['correct'] for z in pb if z['start']<30);ed=sum(z['observations'] for z in pb if z['start']<30);late=sum(z['correct'] for z in pb if z['start']>=100);ld=sum(z['observations'] for z in pb if z['start']>=100);details.append(x['tag']+f": bootstrap/fitted names{nm['bootstrap_top1']}/{nm['top1']}of{nm['glyphs']}, moved rows{mv['moved_top1']}/{mv['moved_rows']}; selected move paths{early}/{ed}correct before30 and{late}/{ld}after100; failing components"+','.join(x.get('failure_components',[])))
  anatomy_text='First unresolved-pilot anatomy: '+'; '.join(details)+'. See per-position bins and retained legal candidates in the grades.'
 partial=campaign.get('L100');partial_text='' if not isinstance(partial,dict) else f"Conditional L100: {partial['certified']}/{partial['plants']} legal keys with{partial['known_letters']}letters supplied; correct-character counts{partial['correct_characters']}."
 compatibility=ctrl.get('supplied_names_k26',{});compatibility_text=f"The exact pinned1256 supplied-name k26pilot certifies in{compatibility.get('seconds',0):.1f}s. An additional fresh supplied-name development probe is retained separately ({ctrl.get('extra_fresh_supplied_names_probe',{}).get('status','not run')}); it is not fresh names-unknown evidence."
 gap_text='No1257reservation was committed or present at its exact expected lane3path at audit; independence from an unpublished1257work cannot be certified.' if (R/'RESERVATION1257_GAP1260.json').exists() and not read(R/'RESERVATION1257_GAP1260.json')['exists'] else ''
 note=f'''# TCNAMES — step1260, lane1

**{answer}** No new readable text appeared: every trial supplies the whole practice text. No Eye input was read, hashed or fitted; there is no owner recovery-gate credit.

{table}
{anatomy_text} {partial_text}

These are development qualification rows unless labelled pilot/cohort. Names use marginal top-1 over all83glyphs; Hungarian and bootstrap counts are retained in the grade. Shuffled comparisons are absent where qualification prevented the fresh ladder. CAPPED is UNKNOWN, not a family rejection.

The new table Q[glyph,reset-card] is bootstrapped by deterministic paths with unknown moves temporarily identity and weights exp(-4m/83), where m is prior unknown moves. Exact prefixes before the first unknown move anchor names. A joint projected forward/backward pass updates all move tables and Q on every1,027-observation pass, with Sinkhorn projection, damping, annealing and three deterministic restarts. These are heuristic surrogates, not posterior probabilities. Hungarian names and fitted move tables feed the unchanged1256 legal converter (r8,64-key beam);16low-margin naming alternatives precede pinned1245 with moved rows and names as retractable assumptions. Lowest-confidence core members are released. Only independent legal physical/pull/decoder replay of all nine bodies certifies.

Correctness:10/10 fresh known-key round trips,10,270characters;2/2 reset/timing faults rejected. Four fitted-table end-to-end checks (6/7/8cards,2/3letters) agree on the complete finite legal-key sets with brute force over names and moves; each has one legal key and the production heuristic also certifies. The census examines {sum(x['check']['tuples'] for x in tiny['rows']):,} name/move tuples. No exact census table initializes the fit. {compatibility_text} All qualification details remain explicit in CONTROLS1260.

Source IDs:PG75624/75627(pilot),PG75628/75642(cohort); WS:fi:Villi-äiti/Hukkunut(pilot),Iltaseura/Kaksi_ystävystä(cohort). Exact IDs, whole normalized titles and linked Gutenberg/Runeberg aliases were checked against323committed reservation files, including1259, before plants. This asserts no author/collection independence. {gap_text} The pinned1249 copied-prose law, move order, reader exclusions and paired-null construction are unchanged. Novelty/reservations were pushed in666284e2f before plants; production freeze09ac67a16 precedes every fresh pilot plant.

Start2026-11-10T15:19:30Z; deadline18:49:30Z; report elapsed{elapsed:.1f}s, conservatively charged UTC time on this nonsleeping Mac. Calls are inclusive, foreground-owned, memory/time supervised and reaped; one numerical worker. Bulk/temp/cache stay in generated/nm1260. Historical pins and AGENTS are preserved. No private fixture, game/account access, external research post, other-process intervention or settings change. Input-only seed replay (`scripts/nm1260_replay.py`, optional `--fetch-sources`) and independent certificates pass; compact receipts:results/tcnames_1260_20261110/.

Tracked row: **{tracked}**.

NEXT: {nexttask}
'''
 (ROOT/'notes/TCNAMES_20261110.md').write_text(note)
 ledger=(ROOT/'notes/IDEAS.md').read_text();summary='We tested whether the hidden names on cards can be learned along with their moves in practice puzzles.\nThe program passed ten complete-key checks, rejected both deliberate faults, and passed four exhaustive tiny-deck checks.\nThe full-size qualification results are recorded in the linked note and determine whether larger tests are eligible.\nEvery accepted key must reproduce all nine practice messages exactly, including legal moves.\nNo readable Eye text appeared, and all work used synthetic messages with their full text supplied.'
 ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1260 -->.*?<!-- END_DAILY_STEP1260 -->','<!-- BEGIN_DAILY_STEP1260 -->\n## Daily summary — November 10, 2026, step1260\n\n'+summary+'\n<!-- END_DAILY_STEP1260 -->',ledger,flags=re.S)
 ledger+='\n\n<!-- BEGIN_TCNAMES1260 -->\n### TCNAMES — step1260\n\n|Tier|Hypothesis and expected observation|Test|Result and numerical scope|\n|---|---|---|---|\n|1|Learning names at reset/output jointly with sparse moves enables the whole-text rung; expect exact legal keys.|Fitted-table tiny census,10roundtrips,2faults,EN/FI k1/4/8 qualification; conditional sealed k8/k26 plants and shuffles.|UNCLEAR for model exclusion; '+answer+' [Report](TCNAMES_20261110.md).|\n\nTracked row: '+tracked+'.\n<!-- END_TCNAMES1260 -->\n'
 folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1260_FINAL '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');folded.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)));p.unlink()
 (ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FINAL1260',dict(utc=utc(),folded=folded));subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)];dump('BULK_MANIFEST1260',dict(utc=utc(),files=bulk,total_bytes=sum(x['bytes'] for x in bulk),dependencies='Python3.12,numpy,scipy,python-sat/cadical195; no installation',commands=['scripts/nm1260_setup.py (preplant only)','scripts/nm1260_checks.py','scripts/nm1260_pincheck.py','scripts/nm1260_campaign.py freeze','scripts/nm1260_campaign.py','scripts/nm1260_replay.py','scripts/nm1260_finish.py'],warning='Preserve original deadline and refuse overwrite. Replay never reads retained answers.'))
 dump('FINAL1260',dict(utc=utc(),elapsed_seconds=clock('finished',True),campaign=campaign,qualification=ctrl,tracked_row=tracked,readable_new_text=False,no_eye=True,children_launched=len(launched),children_reaped=len(reaped),pins_preserved=True,next=nexttask));checkpoint('Final answer ledger replay and artifact manifest',True)

if __name__=='__main__':main()
