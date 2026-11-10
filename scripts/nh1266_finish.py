"""Compact answer, shared-lane ledger, manifests and strict closeout receipts."""
from nh1266_campaign import *

def frac(n,d):return f'{100*n/max(d,1):.1f}% ({n}/{d})'
def main():
 clock('closeout');diag=read(R/'DIAG1266.json');campaign=read(R/'CAMPAIGN1266.json') if (R/'CAMPAIGN1266.json').exists() else dict(done=[],cohort='NOT_RUN',W5='NOT_RUN')
 # Independent replay is an explicitly timed/reaped child; no retained answers.
 tick=time.monotonic();cmd=[PY,'-B','scripts/nh1266_replay.py','--write-receipt'];proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120);lp=G/'outputs/replay_helper.log';lp.write_text(proc.stdout);dump('HELPER1266',dict(command=cmd,seconds=time.monotonic()-tick,returncode=proc.returncode,log=pin(lp),reaped=True));assert proc.returncode==0,proc.stdout
 print(proc.stdout,flush=True)
 for x in read(R/'FREEZE1266.json')['code']:assert pin(ROOT/x['path'])==x
 ds='|Names supplied|Choice|Certificates (of2)|Seconds EN/FI|Names top-1 EN/FI|Moved rows EN/FI|\n|---|---|---|---|---|---|\n'
 for f in (25,50,75):
  for way in ('early','random'):
   rr=sorted([x for x in diag['rows'] if x['fraction']==f and x['way']==way],key=lambda x:x['language']);ds+=f"|{rr[0]['count']}/83 ({f}%)|{way}|"+str(sum(int(x['certified']) for x in rr))+'/2|' +', '.join(f"{x['seconds']:.1f}" for x in rr)+'|'+', '.join(str(x['names_top1'])+'/83' for x in rr)+'|'+', '.join(str(x['moves']['counts']['moved_top1'])+'/'+str(x['moves']['counts']['moved_rows']) for x in rr)+'|\n'
 gs=[]
 for p in sorted(R.glob('GRADE_*.json')):gs.append((p.stem[6:],read(p)))
 scopes=[];scope_by_tag={}
 for name,g in gs:
  for r in g['rows']:
   op=G/'outputs'/(r['tag']+'.json');o=read(op);lp=Path(str(op)+'.layers.json');completed=[e for e in read(lp).get('layers',[]) if e.get('complete')] if lp.exists() else [];soft=Path(str(op)+'.soft_names.npy').exists();kind='exact_key' if o.get('keys') else ('exact_prefix_model' if completed else ('soft_tables' if soft else ('unfitted_supervisor_placeholder' if o['status']=='CAPPED' else 'bootstrap_and_identity_prior')));z=dict(stage=name,tag=r['tag'],kind=kind,reason=o.get('reason'),seconds=r['seconds'],layers=o.get('layers'),certification_route=o.get('reason') if o.get('keys') else None);scopes.append(z);scope_by_tag[r['tag']]=z
 dump('FITTED_SCOPE1266',dict(utc=utc(),rows=scopes,raw_grades_preserved=True,placeholder_metrics_are_not_fitted_outputs=True))
 table='|Test|Certified plants; controls|Names top-1 plants; controls|Moved rows plants; controls|Inclusive seconds|\n|---|---|---|---|---|\n'
 for name,g in gs:
  a=g['aggregate']['plant'];b=g['aggregate']['shuffle'];star='†' if any(scope_by_tag[x['tag']]['kind']=='unfitted_supervisor_placeholder' for x in g['rows'] if x['type']=='plant') else '';controls=[x for x in g['rows'] if x['type']!='plant'];cn='—' if not b['glyphs'] else frac(b['names_top1'],b['glyphs']);cm='—' if not b['moved_rows'] else frac(b['moved_top1'],b['moved_rows']);table+=f"|{name}|{g['certified']}/{g['plants']}; {sum(x['certified'] for x in controls)}/{len(controls)}|{frac(a['names_top1'],a['glyphs'])}{star}; {cn}|{frac(a['moved_top1'],a['moved_rows'])}{star}; {cm}|"+', '.join(f"{x['seconds']:.1f}" for x in g['rows'])+'|\n'
 pg=[(n,g)for n,g in gs if n.startswith('pilot')];headline='; '.join(f"{n}: {g['certified']}/{g['plants']}" for n,g in pg) or 'No fresh pilot completed'
 anatomy=[]
 for name,g in pg:
  for x in g['rows']:
   if x['type']!='plant' or x['certified']:continue
   anatomy.append(f"{x['tag']}: completed depth {x['layers'].get('completed_depth',0)}, attempted {x['layers'].get('attempted_depth',0)}, first wrong observed naming at depth {x.get('first_wrong_observed_name_layer')}, {x['layers'].get('retractions',0)} retractions.")
 controls=read(R/'CONTROLS1266.json') if (R/'CONTROLS1266.json').exists() else {};tiny=read(R/'TINY1266.json') if (R/'TINY1266.json').exists() else dict(rows=[]);tuples=sum(x['check']['tuples'] for x in tiny['rows']);sup=read(R/'SUPPLIED_NAMES1266.json') if (R/'SUPPLIED_NAMES1266.json').exists() else {}
 nexttask='Defer unobserved names and unused moves through exact completion, then retest fresh k8/k26 practice puzzles.'
 dump('FINAL1266',dict(utc=utc(),headline=headline,diagnosis_cases=len(diag['rows']),checks=controls,campaign=campaign,next=nexttask,elapsed=clock('final_receipt',True)))
 report=f'''# TCHORIZON — step 1266, lane 1

**The frozen names-unknown solver does not pass all 26 moves: {headline}.** No new readable Eye text appeared. Every practice letter was supplied; this gives no owner recovery-gate credit. Capped searches remain UNKNOWN for exclusion. k16, the cohort, and W5 are not eligible.

{table}

Pilot times alternate EN plant/control, FI plant/control; qualifications are EN/FI. Top-1 uses the returned key, latest completed prefix model, or retained soft table. † includes an unfitted supervisor uniform/identity fallback (EN k8); its actual fitted names/moves are unavailable. The fitted FI k8 key is83/83 names and20/20 moved rows. Controls report bootstrap/identity priors on identical planted queried-row masks. Raw soft scores remain in GRADE receipts. All batch outputs were sealed before grading; blinding is procedural.

Stage1 uses only the two graded1260 k26 plants, unchanged1260 numerical/conversion functions, and exact partial-name clamps. Each600s call has a240s soft target. Nominal25/50/75% rounds to21/42/62 names; early ranks minimum depth over resets, random sets are seeded/nested. Here top-1 means frozen1260 soft marginals.

{ds}

Early62/83 is the only setting certifying both cases; a percentage alone does not predict success. Untouched-card reach at depths0–9/10–29/30–59/60–99/100+ is EN73/90,79/180,33/270,7/358,1/129 and FI73/90,63/180,41/270,9/358,0/129. The full per-depth receipt tracks physical cards touched by earlier moved supports; cyclic advance alone does not mark them.

The exact solver adds observation products at depths1,2,4,8,12,20,32,48,72,104,136. No full-text fold imports future observations. Earlier whole moves and observed names become retractable assumptions; cores release them. Soft tables only order phases and legal candidates. Every1256 top8/beam64 move tuple now receives **exact** reset-name completion: physical paths force observed names, inconsistent tuples are rejected, and unused names are completed bijectively. Tiny exhaustive checks justify this equivalence.

The initial layer requests interruption at30s, followed by240s soft ordering (120s with names supplied), then exact continuation to585s. Glucose4 can defer interruption: EN k8's first slice returned at417.5s and starved the soft pass. The outer600s child cap is strict; over-cap outputs earn no certificate. All successful qualifications and the FI k8 pilot certified through exact name completion, not completed depth growth.

EN k26 completes depths1/2/4/8 with total names correct1/2/4/15 of83; observed-name counts are1/1,2/2,4/6,14/18. Its first observed name error is at depth4; it stalls at12 with8 retractions. EN k8 and FI k26 complete no layer and use0 retractions. Input-only post-seal witnesses independently re-encrypt each first reset observation: one name is fixed,82 unused names admit82! completions (prefix only). Choosing unobserved key completions is unnecessary solver work, not an inconsistent opening. Full anatomy is retained in GRADE/RESET receipts.

Correctness passes:10 supplied-key round trips/10,270 letters,2 rejected faults, and3 fitted6–8-card solution-set comparisons against {tuples:,} brute-force name/move tuples. Supplied-name pinned1256 k26 certifies in {sup.get('row',{}).get('seconds',0):.1f}s. Independent replay checks physical/pull/decode certificates, seals and frozen pins. All42 inputs also regenerate exactly from public catalogues/seeds, without retained answers or old-step writes.

Novelty fc2ea76e0 and initial freeze8fc0b4d23 precede plants. One CaDiCaL API failure on a supplied-key check is preserved; Glucose4 refreeze d8e8c8a82 precedes fresh unknown-name trials. No post-qualification solver tuning. Eight works were reserved by exact ID/title/linked aliases through1265; the late audit is clear (SOURCES/RESERVATIONS receipts). No author/collection independence claim.

Start2026-11-10T17:11:20Z; hard deadline20:41:20Z; UTC elapsed conservatively charges awake time. At most2 numerical workers; all own children timed/reaped; launch floor6GiB, initial free17,571,840,000bytes. All task writes stay repository-local. No Eye read/hash/fit, private fixture, game/account access, external post, other-process intervention or settings change. AGENTS and historical pins are preserved.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|2026-11-10|1266|Exact depth layers + exact name completion|1249 TC/K0; names unknown|1,027 supplied; lower rung untested|600s inclusive/case;2 workers|

Receipts: results/tchorizon_1266_20261110/; bulk: generated/nh1266/. Input regeneration: `python -B scripts/nh1266_restore.py --fetch-sources --rebuild-supplied`; audit retained outputs: `python -B scripts/nh1266_replay.py` (or `--inputs-only` when ignored outputs are absent); unscored refit of one committed packet: `python -B scripts/nh1266_refit.py TAG`. Timed fit outputs can vary; original seals remain immutable.

NEXT: {nexttask}
'''
 (ROOT/'notes/TCHORIZON_20261110.md').write_text(report)
 ledger=(ROOT/'notes/IDEAS.md').read_text();fold=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1266_FINAL '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();fold.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
 by=dict(gs)
 summary=f'We tested whether solving the beginnings of practice messages can reveal their hidden card names.\nGiving the older program roughly three quarters of the names solved both examples when those names were chosen from the beginnings.\nThe new program certified {by["pilot8"]["certified"]} of two eight-move examples and {by["pilot26"]["certified"]} of two examples with all 26 moves hidden.\nNo readable Eye text appeared, and every practice letter was supplied.\nNext we will leave unseen card names and unused moves open until the program needs them.'
 begin='<!-- BEGIN_DAILY_STEP1266 -->';end='<!-- END_DAILY_STEP1266 -->';left=ledger.index(begin);right=ledger.index(end)+len(end);ledger=ledger[:left]+begin+'\n## Daily summary — November 10, 2026, step1266\n\n'+summary+'\n'+end+ledger[right:]
 ledger+='\n\n|Step|Tier|Hypothesis and test|Result|\n|---|---|---|---|\n|1266|1|Opening-outward exact names/moves with retractable layers; graded1260 partial-name curve; frozen600s fresh TC/K0 practice puzzles.|UNCLEAR: '+headline+'; no readable Eye text or recovery-gate credit. [Report](TCHORIZON_20261110.md).|\n\nTracked number: 2026-11-10 |1266| depth-layered exact joint names/moves |1249TC/K0| known letters1,027|600s inclusive,2workers.\n\nNEXT: '+nexttask+'\n';(ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FINAL1266',dict(folded=fold))
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];dump('BULK_MANIFEST1266',dict(utc=utc(),files=manifest,total_bytes=sum(p['bytes'] for p in manifest),dependencies='Python3.12,numpy,scipy,python-sat; versions in environment receipt',regenerate=[PY+' -B scripts/nh1266_restore.py --fetch-sources --rebuild-supplied',PY+' -B scripts/nh1266_replay.py --inputs-only',PY+' -B scripts/nh1266_refit.py TAG'],fit_reproduction='TAG must be one of the42 committed synthetic packets; new owned output storage, unscored; original seals never overwritten; timed output hashes may vary'))
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);checkpoint('Final report ledger manifests and replay',True)
if __name__=='__main__':main()
