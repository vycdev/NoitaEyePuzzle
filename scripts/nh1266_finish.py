"""Compact answer, shared-lane ledger, manifests and strict closeout receipts."""
from nh1266_campaign import *

def frac(n,d):return f'{100*n/max(d,1):.1f}% ({n}/{d})'
def main():
 clock('closeout');diag=read(R/'DIAG1266.json');campaign=read(R/'CAMPAIGN1266.json') if (R/'CAMPAIGN1266.json').exists() else dict(done=[],cohort='NOT_RUN',W5='NOT_RUN')
 # Independent replay is an explicitly timed/reaped child; no retained answers.
 tick=time.monotonic();cmd=[PY,'-B','scripts/nh1266_replay.py'];proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120);lp=G/'outputs/replay_helper.log';lp.write_text(proc.stdout);dump('HELPER1266',dict(command=cmd,seconds=time.monotonic()-tick,returncode=proc.returncode,log=pin(lp),reaped=True));assert proc.returncode==0,proc.stdout
 print(proc.stdout,flush=True)
 for x in read(R/'FREEZE1266.json')['code']:assert pin(ROOT/x['path'])==x
 ds='|Names supplied|Choice|Certificates EN/FI|Seconds EN/FI|Names top-1 EN/FI|Moved rows EN/FI|\n|---|---|---|---|---|---|\n'
 for f in (25,50,75):
  for way in ('early','random'):
   rr=sorted([x for x in diag['rows'] if x['fraction']==f and x['way']==way],key=lambda x:x['language']);ds+=f"|{rr[0]['count']}/83 ({f}%)|{way}|"+'/'.join(str(int(x['certified'])) for x in rr)+'|'+', '.join(f"{x['seconds']:.1f}" for x in rr)+'|'+', '.join(str(x['names_top1'])+'/83' for x in rr)+'|'+', '.join(str(x['moves']['counts']['moved_top1'])+'/'+str(x['moves']['counts']['moved_rows']) for x in rr)+'|\n'
 gs=[]
 for p in sorted(R.glob('GRADE_*.json')):gs.append((p.stem[6:],read(p)))
 scopes=[];scope_by_tag={}
 for name,g in gs:
  for r in g['rows']:
   op=G/'outputs'/(r['tag']+'.json');o=read(op);lp=Path(str(op)+'.layers.json');completed=[e for e in read(lp).get('layers',[]) if e.get('complete')] if lp.exists() else [];soft=Path(str(op)+'.soft_names.npy').exists();kind='exact_key' if o.get('keys') else ('exact_prefix_model' if completed else ('soft_tables' if soft else ('unfitted_supervisor_placeholder' if o['status']=='CAPPED' else 'bootstrap_and_identity_prior')));z=dict(stage=name,tag=r['tag'],kind=kind,reason=o.get('reason'),seconds=r['seconds'],layers=o.get('layers'),certification_route=o.get('reason') if o.get('keys') else None);scopes.append(z);scope_by_tag[r['tag']]=z
 dump('FITTED_SCOPE1266',dict(utc=utc(),rows=scopes,raw_grades_preserved=True,placeholder_metrics_are_not_fitted_outputs=True))
 table='|Test|Certified plants; controls|Names top-1 plants; controls|Moved rows plants; controls|Seconds (EN plant/control, FI plant/control)|\n|---|---|---|---|---|\n'
 for name,g in gs:
  a=g['aggregate']['plant'];b=g['aggregate']['shuffle'];star='†' if any(scope_by_tag[x['tag']]['kind']=='unfitted_supervisor_placeholder' for x in g['rows'] if x['type']=='plant') else '';controls=[x for x in g['rows'] if x['type']!='plant'];cn='—' if not b['glyphs'] else frac(b['names_top1'],b['glyphs']);cm='—' if not b['moved_rows'] else frac(b['moved_top1'],b['moved_rows']);table+=f"|{name}|{g['certified']}/{g['plants']}; {sum(x['certified'] for x in controls)}/{len(controls)}|{frac(a['names_top1'],a['glyphs'])}{star}; {cn}|{frac(a['moved_top1'],a['moved_rows'])}{star}; {cm}|"+', '.join(f"{x['seconds']:.1f}" for x in g['rows'])+'|\n'
 pg=[(n,g)for n,g in gs if n.startswith('pilot')];headline='; '.join(f"{n}: {g['certified']}/{g['plants']}" for n,g in pg) or 'No fresh pilot completed'
 anatomy=[]
 for name,g in pg:
  for x in g['rows']:
   if x['type']!='plant' or x['certified']:continue
   anatomy.append(f"{x['tag']}: completed depth {x['layers'].get('completed_depth',0)}, attempted {x['layers'].get('attempted_depth',0)}, first wrong observed naming at depth {x.get('first_wrong_observed_name_layer')}, {x['layers'].get('retractions',0)} retractions.")
 controls=read(R/'CONTROLS1266.json') if (R/'CONTROLS1266.json').exists() else {};tiny=read(R/'TINY1266.json') if (R/'TINY1266.json').exists() else dict(rows=[]);tuples=sum(x['check']['tuples'] for x in tiny['rows']);sup=read(R/'SUPPLIED_NAMES1266.json') if (R/'SUPPLIED_NAMES1266.json').exists() else {}
 nexttask='Make names for unobserved glyphs implicit in each exact layer, complete them by matching, and retest fresh k8/k26 practice puzzles.'
 dump('FINAL1266',dict(utc=utc(),headline=headline,diagnosis_cases=len(diag['rows']),checks=controls,campaign=campaign,next=nexttask,elapsed=clock('final_receipt',True)))
 report=f'''# TCHORIZON — step 1266, lane 1

**{headline}.** These are whole-known-text practice-puzzle fits; no owner plaintext-recovery gate credit or Eye input run. No new readable Eye text appeared. A capped search remains UNKNOWN for exclusion.

{table}

Top-1 uses the returned exact key, else the latest completed exact-layer model, else the soft table. † aggregates contain a supervisor uniform/identity fallback: no fitted output exists for that case. Those fallback scores are bookkeeping, not learned names or moves. UNSAT controls report bootstrap/identity priors. It is a selected fitted value, not a calibrated marginal. Controls use the same planted queried-row masks. Raw soft tables and separate soft accuracies remain retained. Qualification rows are development checks; fresh batches are sealed before any grading (procedural blinding only).

Stage 1 reuses only the two already graded 1260 k26 plants. Its top-1 columns are the frozen1260 soft marginals. The frozen1260 numerical and conversion functions are unchanged; exact partial-name adapters restrict the naming table and add matching SAT clauses. Each call has600s inclusive,240s soft target. Fractions round to21/42/62 names; random sets are seeded and nested, early sets rank each glyph's minimum depth over the nine resets.

{ds}

The pure-anchor reach, by positions0–9/10–29/30–59/60–99/100+, is EN73/90,79/180,33/270,7/358,1/129 and FI73/90,63/180,41/270,9/358,0/129. “Untouched” tracks physical card identities in every earlier moved support; ordinary cyclic advance does not mark a card. The receipt retains every individual depth.

The one fix is exact depth-layered joint naming/moves. Observation products enter at depths1,2,4,8,12,20,32,48,72,104,136; no full-text fold imports future observations. At each completed layer, whole-move selectors and observed names are carried as retractable assumptions. UNSAT cores release assumptions; phase ordering cannot exclude a legal key. Opening layers request interruption at30s, then1260 soft tables receive240s (120s with names supplied), and the exact layers resume to585s with output reserve. Glucose4 returned the first k1 slice at79.7s; the600s child watchdog remains strict. The unchanged1256 legal top8/beam64 is amended to complete the reset names exactly for **every** move tuple: observed physical paths force names, conflicts reject the tuple, and unused names receive a bijection completion. A finite beam failure supplies no exclusion.

{' '.join(anatomy)} Full names-correct-per-layer and core-release anatomy are in GRADE receipts. Cohort status: {campaign.get('cohort')}; conditionalW5: {campaign.get('W5')}.

Checks: {controls.get('status','not complete')};10 known-key round trips/10,270 characters; two injected reset/timing faults rejected. Three reduced6–8-card audits compare production-fitted keys, the complete layered SAT solution set, exact name completion, and independent brute force over {tuples:,} name/move tuples. Supplied-name exact1256 input status {sup.get('status')}, {sup.get('row',{}).get('seconds',0):.1f}s. All fitted certificates independently replay physical, pull and decode paths; final input seeds and pins replay without reading retained answer files.

Novelty/reservations commitfc2ea76e0 and initial solver freeze8fc0b4d23 precede fresh plants. A CaDiCaL clear-interrupt API error on one supplied-key check is retained; Glucose4 compatibility refreeze d8e8c8a82 precedes every fresh unknown-name trial. No solver tuning follows qualification answers. Eight exact IDs/normalized titles/linked aliases were checked against all committed source/reservation metadata through1265: EN PG75852/75858 pilots and75867/75869 cohort; FI WS:fi:Automaatteja/Eero_Villi pilots and Ei_enää_nuori/Elan_kysymyksiä cohort. No author/anthology independence claim. Start2026-11-10T17:11:20Z; deadline20:41:20Z; UTC elapsed conservatively charges awake time on the nonsleeping Mac. Two numerical workers maximum; native calls timed/reaped, disk floor6GiB; initial free17,571,840,000bytes. All task writes are owned/repository-local; original pins and AGENTS remain untouched. No Eye read/hash/fit, private fixture, game/account access, external research post, other-process intervention or settings change. Receipts: results/tchorizon_1266_20261110/; bulk: generated/nh1266/; regeneration: setup, diag, campaign freeze, checks, campaign, replay, finish scripts.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1266|Depth-layered exact joint names/moves plus exact reset-name conversion|1249 TC/K0; names unknown|1,027 supplied; no lower rung established|600s inclusive/case;2 workers|

NEXT: {nexttask}
'''
 (ROOT/'notes/TCHORIZON_20261110.md').write_text(report)
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1266_FINAL '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
 summary=f'We tested whether solving the beginnings of practice messages can reveal their hidden card names.\nThe earlier solver was measured with one quarter, one half, and three quarters of the names supplied.\nThe new exact solver adds message layers and withdraws earlier choices when they conflict.\nThe fresh pilot results were {headline}.\nNo readable Eye text appeared, and the experiment used only synthetic messages.'
 begin='<!-- BEGIN_DAILY_STEP1266 -->';end='<!-- END_DAILY_STEP1266 -->';left=ledger.index(begin);right=ledger.index(end)+len(end);ledger=ledger[:left]+begin+'\n## Daily summary — November 10, 2026, step1266\n\n'+summary+'\n'+end+ledger[right:]
 ledger+='\n\n|Step|Tier|Hypothesis and test|Result|\n|---|---|---|---|\n|1266|1|Opening-outward exact names/moves with retractable layers; graded1260 partial-name curve; frozen600s fresh TC/K0 practice puzzles.|UNCLEAR: '+headline+'; no readable Eye text or recovery-gate credit. [Report](TCHORIZON_20261110.md).|\n\nTracked number: 2026-11-10 |1266| depth-layered exact joint names/moves |1249TC/K0| known letters1,027|600s inclusive,2workers.\n\nNEXT: '+nexttask+'\n';(ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FINAL1266',dict(folded=fold))
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];dump('BULK_MANIFEST1266',dict(utc=utc(),files=manifest,total_bytes=sum(p['bytes'] for p in manifest),dependencies='Python3.12,numpy,scipy,python-sat; versions in environment receipt',regenerate=['nh1266_setup.py','nh1266_diag.py','nh1266_campaign.py freeze','nh1266_checks.py','nh1266_campaign.py','nh1266_replay.py','nh1266_finish.py']))
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);checkpoint('Final report ledger manifests and replay',True)
if __name__=='__main__':main()
