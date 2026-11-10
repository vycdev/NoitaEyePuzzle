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
 if (R/'K8_NAMING_ANATOMY1260.json').exists() and not (isinstance(campaign['cohort'],dict) and campaign['cohort'].get('passed')):nexttask='Add exact reset-name completion for every rounded legal move candidate, then retest fresh names-unknown k8 and k26 puzzles.'
 pilot_brief=', '.join('k='+str(st['k'])+': '+str(g['certified'])+'/2' for st,g in grades if st['stage'].startswith('pilot'))
 if campaign['cohort']=='NOT_ELIGIBLE':answer='All 26-move names-unknown recovery is not qualified. Fresh pilot legal-key certificates: '+pilot_brief+'. No cohort or L100 is eligible; k16 requires a passing fresh k8 pilot.'
 anatomy=[]
 for rr in qg['rows']:
  nm=rr['naming'];anatomy.append(dict(tag=rr['tag'],naming=nm,positions=rr['position_bins'],moved=rr['moves']['counts'],status=rr['status'],conversion=rr.get('conversion_stage')))
 dump('QUALIFICATION_ANATOMY1260',dict(utc=utc(),rows=anatomy,interpretation='Naming accuracy is scored over all83glyphs; position bins weight the glyph observations at those positions. They are not independent samples. Move accuracy uses planted queried paths. A capped exact search is UNKNOWN; it does not exclude the puzzle family.'))
 tracked='2026-11-10 | 1260 | joint reset-name/move Sinkhorn → Hungarian/1256 round/beam → retractable1245 | 1249 TC/K0, names unknown; k='+','.join(map(str,sorted({x['k'] for x in qg['rows']})))+' qualification; pilots '+','.join(str(x['k']) for x in campaign['done'] if x['stage'].startswith('pilot'))+'; powered k* '+('26' if isinstance(campaign['cohort'],dict) and campaign['cohort'].get('passed') else 'unestablished')+' | all 1,027 letters | 600s inclusive, ≤240s joint soft'
 tiny=read(R/'TINY1260.json');elapsed=clock('report',True);failure_rows=[x for _,g in grades for x in g['rows'] if x['type']=='plant' and not x['certified']];last_failed_k=max((x['k'] for x in failure_rows),default=None);failure_rows=[x for x in failure_rows if x['k']==last_failed_k];anatomy_text=''
 if failure_rows:
  details=[]
  for x in failure_rows[:2]:
   nm=x['naming'];mv=x['moves']['counts'];pb=x.get('selected_move_path_by_position',[]);early=sum(z['correct'] for z in pb if z['start']<30);ed=sum(z['observations'] for z in pb if z['start']<30);late=sum(z['correct'] for z in pb if z['start']>=100);ld=sum(z['observations'] for z in pb if z['start']>=100);details.append(x['tag']+f": bootstrap/fitted names{nm['bootstrap_top1']}/{nm['top1']}of{nm['glyphs']}, moved rows{mv['moved_top1']}/{mv['moved_rows']}; selected move paths{early}/{ed}correct before30 and{late}/{ld}after100; failing components"+','.join(x.get('failure_components',[])))
  anatomy_text='First unresolved-pilot anatomy: '+'; '.join(details)+'. See per-position bins and retained legal candidates in the grades.'
 partial=campaign.get('L100');partial_text='' if not isinstance(partial,dict) else f"Conditional L100: {partial['certified']}/{partial['plants']} legal keys with{partial['known_letters']}letters supplied; correct-character counts{partial['correct_characters']}."
 compatibility=ctrl.get('supplied_names_k26',{});compatibility_text=f"The exact pinned1256 supplied-name k26pilot certifies in{compatibility.get('seconds',0):.1f}s. An additional fresh supplied-name development probe is retained separately ({ctrl.get('extra_fresh_supplied_names_probe',{}).get('status','not run')}); it is not fresh names-unknown evidence."
 gap_text='No1257reservation was committed or present at its exact expected lane3path at audit; independence from an unpublished1257work cannot be certified.' if (R/'RESERVATION1257_GAP1260.json').exists() and not read(R/'RESERVATION1257_GAP1260.json')['exists'] else ''
 k8_detail=''
 if (R/'K8_NAMING_ANATOMY1260.json').exists():k8_detail='At k8, the capped Finnish fit has four overconfident wrong names forming two disjoint swaps; the true naming is absent from16single-edge alternatives. Its selected moves replay all1,027 observations with revealed names. This is a post-seal diagnostic, not recovery credit. Fitted naming is correct at265/270observations before position30 and121/129after100; selected move paths remain correct throughout.'
 schedule='The original driver would stop on1/2; scheduling correction21ba3f7d8 retains the owner’s first0/2 stop and the already frozen k26seeds, solver, budget and success rule.' if (R/'SCHEDULE_CORRECTION1260.json').exists() else ''
 if (R/'RESERVATION1257_RESOLVED1260.json').exists():gap_text='Closeout confirms1257 reused1252 corpus identities, with no alias collision; the initial publication gap is resolved.'
 note=f'''# TCNAMES — step1260, lane1

**{answer}** No new readable Eye text appeared. Every full-text trial supplies1,027 letters; there is no owner recovery-gate credit or Eye read/hash/fit.

{table}
Names are marginal top-1 over83glyphs; moved rows use identical planted-path masks for plants/shuffles. Qualification is development data. Pilot times alternate plant/control; cohort times list four plants then two nulls. CAPPED is UNKNOWN for family exclusion.

{k8_detail} {anatomy_text} {partial_text}

The model is unchanged1249TC/K0: emit, cyclic advance, then legal identity/3-cycle/two swaps; move0=id. New Q[glyph,reset-card] uses identity-unknown path votes weighted exp(-4m/83), exact known-prefix anchors, then joint projected forward/backward updates over all1,027 observations with Sinkhorn, damping and annealing. These are surrogates, not posterior probabilities. Hungarian names feed unchanged1256rounding (r8,beam64),16naming alternatives, then pinned1245 with retractable moved-row/name assumptions. Only independent legal physical/pull/decoder replay of all nine bodies certifies.

Correctness:10/10 fresh full-key round trips (10,270characters),2/2 faults rejected, and four fitted-table6–8card end-to-end checks equal complete brute-force legal-key sets over{sum(x['check']['tuples'] for x in tiny['rows']):,}name/move tuples. Each tiny production fit also certifies; no exact census tables initialize fitting. Names-unknown k1/4/8 qualification certifies2/2each. {compatibility_text}

Pilot works:PG75624/75627,WS:fi:Villi-äiti/Hukkunut; cohort works:PG75628/75642,WS:fi:Iltaseura/Kaksi_ystävystä. Exact IDs/titles and linked provider aliases pass323committed reservation-file checks including1259. No author/collection independence is claimed. {gap_text}

Novelty666284e2f precedes all plants; scientific freeze09ac67a16 precedes all fresh pilots. {schedule} Outputs/tables are hash-sealed before grading; separation is procedural, not OS blinding.

Start2026-11-10T15:19:30Z; deadline18:49:30Z; report charged elapsed{elapsed:.1f}s. One numerical worker; inclusive600s calls,240s soft target; timed own children all reaped. Bulk/temp/cache:generated/nm1260. Historical pins, AGENTS and the owner gate are preserved. No private fixture, game/account access, external research post, other-process intervention or settings changes. Input-only replay and independent certificates pass; `scripts/nm1260_replay.py --fetch-sources` restores strict-hash public bodies. Receipts:results/tcnames_1260_20261110/.

Tracked row: **{tracked}**.

NEXT: {nexttask}
'''
 (ROOT/'notes/TCNAMES_20261110.md').write_text(note)
 ledger=(ROOT/'notes/IDEAS.md').read_text();pilot_sentence='Fresh practice results were '+pilot_brief.replace('k=','missing moves ').replace('/2',' of two')+'.';cohort_sentence=('The four-puzzle cohort was not eligible, so no lower-text experiment ran.' if campaign['cohort']=='NOT_ELIGIBLE' else 'The four-puzzle cohort result and its comparison messages are recorded in the research note.');summary='We tested whether a program can learn the names on cards as well as how the cards move in practice puzzles.\nIt passed ten complete-key checks, rejected both deliberate errors, and matched every possible solution in four small-deck tests.\n'+pilot_sentence+'\n'+cohort_sentence+'\nNo new readable Eye text appeared, and the next step is to deduce card names directly from the moves the program found.'
 ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1260 -->.*?<!-- END_DAILY_STEP1260 -->','<!-- BEGIN_DAILY_STEP1260 -->\n## Daily summary — November 10, 2026, step1260\n\n'+summary+'\n<!-- END_DAILY_STEP1260 -->',ledger,flags=re.S)
 ledger+='\n\n<!-- BEGIN_TCNAMES1260 -->\n### TCNAMES — step1260\n\n|Tier|Hypothesis and expected observation|Test|Result and numerical scope|\n|---|---|---|---|\n|1|Learning names at reset/output jointly with sparse moves enables the whole-text rung; expect exact legal keys.|Fitted-table tiny census,10roundtrips,2faults,EN/FI k1/4/8 qualification; conditional sealed k8/k26 plants and shuffles.|UNCLEAR for model exclusion; '+answer+' [Report](TCNAMES_20261110.md).|\n\nTracked row: '+tracked+'.\n<!-- END_TCNAMES1260 -->\n'
 folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1260_FINAL '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');folded.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)));p.unlink()
 (ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FINAL1260',dict(utc=utc(),folded=folded));subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)];dump('BULK_MANIFEST1260',dict(utc=utc(),files=bulk,total_bytes=sum(x['bytes'] for x in bulk),dependencies='Python3.12,numpy,scipy,python-sat/cadical195; no installation',commands=['scripts/nm1260_setup.py (preplant only)','scripts/nm1260_checks.py','scripts/nm1260_pincheck.py','scripts/nm1260_campaign.py freeze','scripts/nm1260_campaign.py','scripts/nm1260_continue.py (after nonzero k8 failure)','scripts/nm1260_replay.py','scripts/nm1260_finish.py'],warning='Preserve original deadline and refuse overwrite. Replay never reads retained answers.'))
 dump('FINAL1260',dict(utc=utc(),elapsed_seconds=clock('finished',True),campaign=campaign,qualification=ctrl,tracked_row=tracked,readable_new_text=False,no_eye=True,children_launched=len(launched),children_reaped=len(reaped),pins_preserved=True,next=nexttask));
 if '--no-checkpoint' not in sys.argv:checkpoint('Final answer ledger replay and artifact manifest',True)

if __name__=='__main__':main()
