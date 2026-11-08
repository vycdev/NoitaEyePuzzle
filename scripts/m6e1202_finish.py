"""Independent physical replay, compact manifest, and owner-facing closeout."""
from m6e1202_research import *
def table(rows,fields):
 out=['|'+'|'.join(fields)+'|','|'+'|'.join('---'for _ in fields)+'|']
 for r in rows:out.append('|'+'|'.join(str(r.get(k,''))for k in fields)+'|')
 return '\n'.join(out)
def main():
 clock('closeout_start');worker_allowance('closeout')
 from m6e1202_stage3 import verify_freeze
 f,fp=verify_freeze();monitors=[json.loads(line)for line in(R/'CHILDREN1202.jsonl').read_text().splitlines()];assert all(m.get('reaped')for m in monitors);replays=[]
 for ip in sorted((G/'inputs').glob('*.json')):
  x=read(ip)
  if not isinstance(x,dict)or not all(k in x for k in('config','ct','engine')):continue
  candidates=[G/'outputs'/ip.name,G/'outputs'/('selected_'+ip.name)]
  if ip.name=='pilot_2.json':candidates.append(G/'outputs/selected_pilot_null.json')
  for op in candidates:
   if not op.exists():continue
   o=read(op);check(o,x['config'],x['ct'])
   if o.get('status')=='SAT':replays.append(dict(input=pin(ip),output=pin(op),cells=sum(map(len,o['plaintext'])),legal=True,physical_reencryption=True,selected=op.name.startswith('selected_')))
   if o.get('prefix_witness'):replays.append(dict(input=pin(ip),output=pin(op),prefix=True,cells=sum(map(len,o['prefix_witness']['plaintext'])),legal=True,physical_reencryption=True))
 write(R/'REPLAY1202.json',dict(status='PASS',freeze_pins_preserved=True,freeze_pushed_commit=fp['commit'],all_scientific_children_reaped=True,returned_keys=len(replays),cells=sum(x['cells']for x in replays),rows=replays,implementation='Literal independent physical popcount-rank/chart calculation in m6e1202_model.replay, separate from native phaseTable lookup. All native returned and selected keys audited.'))
 manifests=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1202.json',dict(root=str(G.relative_to(ROOT)),files=manifests,total_bytes=sum(x['bytes']for x in manifests),bulk_ignored=True,regeneration='Task-owned m6e1202 scripts; pinned public Gutenberg URLs and historical engine sources; deterministic seeds in reservations and input seals. Original seed1202 source-header correction preserved in catalogue metadata.'))
 controls=read(R/'CONTROLS1202.json');pilot=read(R/'PILOT1202.json');eye=read(R/'EYE_LEGALITY1202.json');tail=read(R/'TAIL1202.json')if(R/'TAIL1202.json').exists()else dict(rows=[]);gate=read(R/'OWNER_GATE1202.json')if(R/'OWNER_GATE1202.json').exists()else dict(status='NOT_RUN');now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 matched=pilot['matched'];tailrows=tail['rows'];readable=eye.get('readable_Eye',False);clocks=[json.loads(line)for line in(R/'CLOCK1202.jsonl').read_text().splitlines()];stage2=next(x for x in clocks if x['stage']=='stage2_complete')
 report=f'''# M16EYE — step1202, lane2

{'Readable Eye text appeared.'if readable else'No readable Eye text appeared.'}

Start **{START.isoformat()}**, closeout **{now.isoformat()}**; **{elapsed:.3f} charged awake seconds** of14400. All elapsed time is charged on the owner-declared nonsleeping Mac; no power/event logs were consulted. Stage0 completed at359.691s and stage1 at487.330s; build preparation overlapped the source-header preflight, all before R benchmarks. Stage checkpoints and the final FREEZE1202 were committed and pushed. Eye bytes were {'read only after the pushed freeze'if eye.get('kind')not in('NOT_RUN',None)else'never read or hashed in this step'}.

The long-job runner began reporting `m1family_1200 running` at the fresh-pilot wave check, so all subsequent solver waves use one child while that status persists. The three full1800s pilot calls therefore serialized. Stage2 finished at{stage2['utc']}, charged{stage2['awake_seconds']:.3f}s, {max(0,stage2['awake_seconds']-7200):.3f}s past its two-hour planning target; the per-call budgets and four-hour hard cap were preserved. The matched engines all visited only their first outer setting, so no solve-time speed advantage is established. Every reported timing includes shared-host scheduling; there is no controlled CPU-time comparison or solve-time scaling estimate.

The unchanged framed host is M1-6, A27 `abcdefghijklmnopqrstuvwxyz `, nine bodies E1,W1,E2,W2,E3,W3,E4,W4,E5 with lengths98,102,117,101,136,123,118,119,113. Drop c0, original c1 becomes solver t=0. M1-6 pays516.332770221bits; periods13/17/19/23, canonical ranks0..5, all nonzero multipliers and bijective source powers, shift0..82; offsets0..3 in first5 bodies, zero in remaining4; tau[a]in0..5. BOS uses phase offset zero at each body; the preceding letter carries across cell49. One arbitrary common83-glyph naming. R gets ciphertext alone; no language score enters search. Counting crossover is a first-moment bound, not a first-death prediction. No M1-3 host variants or DESIGNS1200 designs were run.

Inherited OLD and PM binaries/sources,1199 freezes, framed-packet expected SHA, S1199 tables,1196/1199 parent-null builder and A27v3 rule `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69` are pinned in PINS1202. OLD/PM task-owned builds add counters, periodic progress and clock checks without changing search choices. C keeps OLD chronological DFS/Hall search and replaces local support with fixed-point forward/backward body-chain support on `(letter,tau[letter])` states and phase-labelled edges. Adjacent equal letters must retain the same tau. Naming and reusable tau domains link chains; consistency of nonadjacent occurrences remains the exact DFS responsibility. Chain propagation alone is a necessary-domain relaxation, not a complete decoder.

Controls **{controls['status']}**:12 reduced M1-6 puzzles,6cross49, complete keysets identical to brute force,OLD,PM,C;24 deliberately broken-domain mutants caught;2 independently proved injective-BOS faults UNSAT. All3 engine runs of the same1027cell supplied-key case return the exact text and independently reencrypt. The finite keyset space restricts the active alphabet to2or3letters and supplies BOS letters in the short cases or all except four boundary cells in the51cell cases. It exhausts211680mechanical/tau/text tuples, recording all observed naming assignments; unused naming completions and tau entries outside the reduced alphabet are quotiented. CONTROLS_SCOPE1202 gives the full scope. All timed unknown-key R benchmarks receive ciphertext alone. Symmetry audit exhausts72candidate keys/puzzle on12puzzles,6cross49; identity/reflection and unused tau changes cover the declared reduced returns. This is a finite audit, not a global completeness claim. For power1, reflection a'=26-a,u'=-u,c'=c+28u,tau'[26-a]=tau[a] preserves every clock/site/glyph for all6tau values. S1199's unchanged EN/FI character4gram tables select only among certified identity/reflection members, after search.

Public plant books: EN PG16,PG45; FI PG52021,PG53272. Spares EN PG514 and FI PG58087. Explicit book fields in accessible committed1180-1201 reservations were excluded before plants. Initial unvalidated Finnish IDs failed public language-header checks and were replaced before any plant generation; both catalogue receipts are retained. Plant windows follow the inherited1183/1196 segmented word-boundary prose/copy/mask law, not nine continuous unedited passages. Repeated windows within a book can overlap; no universal historical-corpus independence claim is made. The pilot and proposed gate use their explicitly assigned plant books; exposed tail packets draw from the full same-language bank including the reserved spare. The selector retains1199's reserved calibration books unchanged. Exact source bytes/URLs/hashes are in SOURCES1202. Two inherited descriptor fields still name older steps; PROVENANCE_CLARIFICATION1202 preserves that frozen artifact and identifies the actual1180-1201 reservation check and step1202 plant seeds.

Matched development R benchmark,600second outer cap each, on the sealed1199 M1-6 EN/FI wave0 packets. Old answers remain unopened here. `max_depth` is the deepest chronological DFS prefix visited, not a complete recovered witness; naming-first PM may visit many naming nodes at depth0. `nodes` counts offset-DFS calls; `branches` counts exact inner DFS calls, including naming decisions. Outer settings count exact search progress and do not estimate eventual solve time. A5second internal deadline reserve allows results to flush under the outer supervisor.

{table(matched,['engine','language','status','seconds','max_depth','nodes','branches','global_settings'])}

Best engine **{pilot['engine']}**, by completed calls, then total outer settings, then total chronological depth; fixed tie order OLD,PM,C. Fresh1800second pilot outputs were sealed before answers. **POWERED1202={pilot['POWERED1202']}**, **NULL_RESOLVES1202={pilot['NULL_RESOLVES1202']}**. Pilot plant correctness after S1199: {[x['after']for x in pilot['plants']]}/1027. Frozen cap **{pilot['frozen_cap']}seconds**.

{table([dict(label=['EN plant','FI plant','structural null'][i],**x)for i,x in enumerate(pilot['rows'])],['label','status','seconds','max_depth','nodes','branches','global_settings'])}

The pilot null uses the inherited1199 structural parent builder: opening/copy/border/histogram preservation with four-cell block shuffles and seed replay. It is separate from the proposed gate's original1199 first49-preserving independent tail-shuffle nulls. Null readability is evaluated only on complete legal outputs. Capped plants are unsuccessful for recovery and UNKNOWN for exclusion; capped nulls supply no UNSAT certificate.

Owner gate: **{gate['status']}**. Eye branch: **{eye.get('kind')} / {eye.get('status',eye.get('verdict'))}**. {eye.get('reason','The Eye and structural nulls use identical frozen solver caps. Only completed UNSAT calls can support the declared finite-host exclusion.')}

{table(eye.get('rows',[]),['label','status','seconds','cap_seconds','readable'])if eye.get('rows')else'No Eye call was admitted; no Eye-derived fit, readability claim or model exclusion is made.'}

Absorbing synthetic tail: **{len(tailrows)}** fresh exposed plants, **{sum(x['status']=='SAT'for x in tailrows)}SAT**, **{sum(x['status']=='CAPPED'for x in tailrows)}CAPPED**; no gate credit or additional Eye authorization. Next frozen-cap tail call fits before the20minute closeout reserve: **{tail.get('next_wave_fits',False)}**; remaining time at tail stop{tail.get('remaining_seconds')}.

{table(tailrows,['wave','language','status','seconds','max_depth','nodes','branches','global_settings'])}

Independent physical replay **PASS** on{len(replays)}returned/selected key records and{sum(x['cells']for x in replays)}cells. Finite keyset equivalence controls separately replay all legal reduced candidates. Generated artifacts are ignored and hashed in GENERATED_MANIFEST1202; compact staged metadata pass the artifact budget. At most2solver children, dropping to1if the longjob status says running; status checked before stages and waves, one library thread,6GiB per child, timed foreground-owned libproc supervision with1199/1200 ESRCH/wait4 handling. All owned children were reaped. No other process was touched; no game/saves/login/private fixture/historical answer, system setting, external research post or contact. Only task-owned paths changed; shared ledger/map/README/AGENTS and historical outputs preserved.

NEXT: Develop exact shared-naming support between repeated glyph occurrences in M1-6 R on reduced synthetic puzzles, then compare at the same frozen budgets.
'''
 (ROOT/'notes/M16EYE_20261108.md').write_text(report)
 pending=f'''The M1-6 R result was {eye.get('status',eye.get('verdict'))}; {'readable Eye text appeared'if readable else'no readable Eye text appeared'}.  The new chain engine passed exact finite controls, and the matched pilot measured the search wall without granting recovery or exclusion credit.

|Step|Tier|Hypothesis|Test|Result|Numbers|Receipt|
|---|---|---|---|---|---|---|
|1202 M16EYE controls|1|Retaining letter/tau chain state improves exact M1-6 propagation|Complete reduced keysets, boundary cases, mutants, supplied-key replay|NOTHING for plaintext; control PASS|12puzzles,6cross49,24mutants,3x1027 supplied-key cells|notes/M16EYE_20261108.md;results/m16eye_1202_20261108/CONTROLS1202.json|
|1202 M16EYE R power|1|OLD/PM/C can power M1-6 R or complete structural-null legality|600s matched engine pairs; fresh1800s EN/FI/null; conditional frozen Eye branch|{'UNCLEAR'if not readable else'SIGNAL'}|POWERED={pilot['POWERED1202']};NULL_RESOLVES={pilot['NULL_RESOLVES1202']};gate={gate['status']};Eye={eye.get('status',eye.get('verdict'))};tail={len(tailrows)}|notes/M16EYE_20261108.md;results/m16eye_1202_20261108/PILOT1202.json|
'''
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1202_IDEAS_ROWS.md').write_text(pending)
 clock('closeout_complete',replay_records=len(replays),charged_awake_seconds=elapsed);checkpoint('final physical replay report pending rows and generated manifest')
if __name__=='__main__':main()
