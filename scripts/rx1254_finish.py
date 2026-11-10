"""Compact closeout from sealed1254receipts; no research searches."""
from rx1254_common import *
def pct(x):return f'{100*x:.2f}%'
def span(xs,digits=1):return f'{min(xs):.{digits}f}–{max(xs):.{digits}f}' if xs else 'none'
def main():
 clock('stage_closeout');events=[json.loads(x) for x in (R/'CHILDREN1254.jsonl').read_text().splitlines()];launched=[(x['tag'],x['pid']) for x in events if x['event']=='launch'];reaped=[(x['tag'],x['pid']) for x in events if x['event']=='reap'];assert sorted(launched)==sorted(reaped),'OWN_CHILD_NOT_REAPED';sig=read(R/'SIGNAL1254.json');assert sig['stop_rule_fires'];ab=read(R/'ABLATION1254.json');gr=read(R/'GRADE_SIGNAL_PLANTS1254.json');tiny=read(R/'TINY_MARGINALS1254.json');dec=read(R/'DECIMATION_CONTROLS1254.json');rows=sig['rows'];k16=[x for x in rows if x['k']==16 and not x['control']];allplant=[x for x in rows if not x['control']]
 for x in read(R/'PINS1254.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
 for x in read(R/'FREEZE_STAGE2_1254.json')['solver']:assert pin(ROOT/x['path'])==x
 # Seal integrity and independent key replay are checked without fitting anything.
 from rx1254_puzzle import model
 for name in ('SIGNAL1254','ABLATION1254'):
  for r in read(R/('SEAL_'+name+'.json'))['rows']:
   for field in ('input','output','marginals','soft'):
    if field in r:assert pin(ROOT/r[field]['path'])==r[field]
   p=read(ROOT/r['input']['path']);out=read(ROOT/r['output']['path'])
   for key in out['keys']:model.verify(p,key)
 trows=[]
 for x in k16:
  out=read(G/'outputs'/(x['tag']+'.json'));trows.append(dict(tag=x['tag'],status=x['status'],marginal=x['accuracy']['counts'],passes=x['soft']['iterations'],first_conflict=x['decimation']['first_SAT_conflict_depth'],remaining_assumptions=x['decimation']['remaining_rows'],soft_restarts=x['decimation']['soft_restarts'],timing=x['timing'],active_observations=out['progress']['word_equations'],all_soft_observations=x['soft']['all_observations_per_pass'],rows=sum(z['rows'] for z in x['accuracy']['per_letter']),row_error=x['soft']['row_error'],column_error=x['soft']['column_error']))
 dump('ANATOMY1254',dict(utc=utc(),k=16,rows=trows,scope='Post-seal diagnostics only; finite approximation/search failure does not exclude the puzzle family.'))
 table='|k|Plant top-1 / top-5|Shuffled-text top-1 / top-5|Moved-row top-1 / top-5 (plant; control)|\n|---|---|---|---|\n'
 for d in sig['aggregate']:
  a=d['plant'];b=d['control'];table+=f"|{d['k']}|{pct(a['top1_accuracy'])} / {pct(a['top5_accuracy'])}|{pct(b['top1_accuracy'])} / {pct(b['top5_accuracy'])}|{pct(a['moved_top1_accuracy'])} / {pct(a['moved_top5_accuracy'])}; {pct(b['moved_top1_accuracy'])} / {pct(b['moved_top5_accuracy'])}|\n"
 at='|Supplied move|Certified paired plants|Call seconds|\n|---|---|---|\n'
 for a in ab['rows']:at+=f"|{a['arm']}|{a['owner']}/{a['plants']}|{', '.join(f'{v:.2f}' for v in a['seconds'])}|\n"
 dc=[x['decimation']['first_SAT_conflict_depth'] for x in allplant if x.get('decimation') and x['decimation']['first_SAT_conflict_depth'] is not None];a16=sig['aggregate'][-1];control=a16['control']['top1_accuracy'];softtimes=[x['soft']['seconds'] for x in allplant];actual=[x['seconds'] for x in allplant];elapsed=clock('prepare_report',True)
 nexttask='Test a frozen full-table rounding and legal-move completion pass on fresh k=16 plants, using a moved-row control criterion.'
 tracked='2026-11-10 | 1254 | Sinkhorn smoother + core-guided folded1245 | 1249 TC/K0 component, k=8/16 unknown free legal TC2 moves; k* unestablished | all 1,027 letters (98–136/body) and card names | 300s inclusive, ≤120s initial soft; ablation 300s'
 ownerby={}
 for k in (8,16):
  tags={x['tag'] for x in allplant if x['k']==k};ownerby[k]=sum(x['owner'] for x in gr['rows'] if x['tag'] in tags)
 txt=f'''# TCRELAX — step1254, lane1

**The soft estimator ranks all 2,051 queried k16 rows correctly, including 97/97 moved rows, but the frozen hybrid certifies 0/2 k=16 keys. Stage 2 stops the ladder: raw top-1 is {a16['top1_ratio']:.3f}× its shuffled-text control, below the frozen 3× rule. Hybrid k* is not established; no four-plant/two-null cohort or T pilot is eligible.** Supplied-text hybrid pilots certify k8 {ownerby[8]}/2 and k16 {ownerby[16]}/2. No new readable text appeared: all 1,027 plaintext characters and card names were supplied; no Eye input was read, hashed or fitted. CAPPED is UNKNOWN for family exclusion, with no owner-gate credit.

Start 2026-11-10T12:23:24Z; four-hour deadline 16:23:24Z. Nonsleeping-Mac UTC elapsed is conservatively charged; report checkpoint {elapsed:.1f}s. Every solver call includes startup, build and replay under a reaped foreground child; at most two computing workers, one in production calls. Bulk/temp/cache are confined to ignored `generated/rx1254/`. NOVELTY1254 was pushed in 0c00c129e before plants; Stage 1 passed before the production freeze 2e32acd06. Stage clocks, inclusive child times, seals and hashes are in `results/tcrelax_1254_20261110/`.

The family and source law are exactly 1249, with 1245 modules pinned to 3eadf6ec0: emit before cyclic advance and T_a; T_a is identity, a 3-cycle or two swaps, T0=id, with the same reader-bank restriction. “Free” means unknown among those legal moves, not an unrestricted 83! permutation. The fixed 26-letter order, fixture generator, copied-source projection, grader and matched-null construction are unchanged. New development IDs are PG75556, PG75557, WS:fi:Kadonnut_kilpa-ajohevonen and WS:fi:Kadonnut_sulhanen. Whole titles/IDs and linked PG/Runeberg aliases pass committed-reservation checks. The English works include a historical juvenile narrative and an illness memoir; no fiction-only, independent-author or anthology-disjointness claim. These are A27-folded, copy-projected prose windows. Stage 2 reuses the previously graded 1249 pilot fixtures; no fresh-blindness claim is made.

The new heuristic propagates dense card-position tables through every observation, combines backward card messages and expected transition counts, then applies masked Sinkhorn normalization, damping, temperature and deterministic restarts. It uses an identity-heavy sparse-move prior. Soft tables are surrogates, not exact posterior marginals or exact Baum–Welch likelihoods. At most 384 confident rows become retractable SAT assumptions. UNSAT cores release the lowest-confidence row; exclusions affect only later soft updates because a core forbids a conjunction, not every individual row. Original legal-key replay alone certifies output.

Stage 1: **10/10** fresh full-size known-key packets, **10,270** characters, pass physical/pull/matrix orientation replay; **2/2** injected reset/emission-timing faults reject. Four reduced 6/7/8-card enumerations agree on legal certificates; mean-row total-variation gaps from exact uniform legal-key marginals are {', '.join(f"{x['mean_row_TV']:.4f}" for x in tiny['rows'])}. These four observations have unique conditional keys, so the gap measures soft error rather than calibrated posterior uncertainty. Decimation+SAT certifies **6/6**, EN/FI at k=1,2,4. These controls do not establish recovery power.

{table}
Each accuracy pools two packets on identical queried planted-path rows; controls shuffle text within each message while retaining letters, lengths, ciphertext, names and supplied moves. All eight outputs and marginal arrays were hash-sealed before answer files were opened; separation is procedural, not OS blinding. Each completed soft pass uses all 1,027 observations. The raw k16 identity baseline is {pct(a16['plant']['identity_baseline'])}; the control above 1/3 makes the requested 3× rule unattainable even for perfect plant accuracy (ceiling {1/control:.3f}×). This limits that usability test; it is not a proof of zero information. Moved-row top-1 is 100% on plants versus 0% on controls. The decimator selects 384 identity rows per k=16 plant and none of the 49/48 moved rows. No pilot assumption core appears: 384 assumptions remain, so feedback restarts never trigger. The exact backend activates only 36/44 of 1,027 observations. K16 timing is about 120 s soft, 75–79s SAT solving, 15.5–15.7s candidate extraction and 7.9–9.1s gate refinement; remaining time includes model copying/refinement overhead. The conversion policy leaves the useful moved-row information unused. Table normalization residuals and per-packet diagnostics are retained in SELECTION_ANATOMY1254/ANATOMY1254. Initial relaxation takes {span(softtimes)}s; plant calls take {span(actual)}s. No full-cohort result is invented from these pilots.

The stop branch runs the frozen 1249 NEXT ablation on two fresh paired EN/FI plants. Both arms keep exactly 16 unknowns: first 17 of the frozen order minus supplied space(26), versus minus supplied next-order letter l(11), the original first 16 baseline. All four outputs are sealed before grading; no soft guidance is used.

{at}
These are development ablations, not four-plant/two-null cohorts. Stages 3/4 are conditionally not run under the required stop, not failed or externally blocked experiments. Input-only replay reproduces **28** old 1249 packets/null certificates and all fresh control/ablation inputs. Historical pins and production freeze hashes remain intact. One filename-only results inventory was broader than the exact-path convention when locating source reservation metadata; no protected/private or historical answer content was accessed through it. Exact paths were used thereafter. Shared pending rows are folded into IDEAS and removed; no AGENTS growth, external post, installation, account/game use, other-process intervention or settings changes.

|Date|Step|Solver|Family version (k unknown moves)|Known letters needed|Budget|
|---|---|---|---|---|---|
|{tracked}|

Reproduce inputs: `~/eyeloop/venv/bin/python -B scripts/rx1254_replay.py`; missing own public bodies: `scripts/rx1254_restore.py` (strict body hashes); 1249 restoration uses its pinned reproduce script. Exact seeds/caps/commands, dependencies, frozen pins and a SHA-256/size bulk manifest accompany the receipts. All task writes stay in this clone.

NEXT: {nexttask}
'''
 (ROOT/'notes/TCRELAX_20261110.md').write_text(txt)
 ledger=(ROOT/'notes/IDEAS.md').read_text();summary=f'''We tested whether approximate card positions help an exact practice-puzzle solver use every observation.
The approximation ranked every queried planted row correctly, but its tentative choices included no moved rows at the harder level.
The hybrid certified {ownerby[8]} of two supplied-text puzzles with eight missing moves and {ownerby[16]} of two with sixteen, while the required comparison stopped the larger test.
A paired test then supplied the space move or the next scheduled letter move, with results recorded in the research note.
No new readable Eye text appeared, and no real Eye message was read or fitted.'''
 ledger=re.sub(r'<!-- BEGIN_DAILY_STEP1254 -->.*?<!-- END_DAILY_STEP1254 -->','<!-- BEGIN_DAILY_STEP1254 -->\n## Daily summary — November 10, 2026, step1254\n\n'+summary+'\n<!-- END_DAILY_STEP1254 -->',ledger,flags=re.S)
 marker='<!-- BEGIN_TCRELAX1254 -->';assert marker not in ledger
 ledger+='\n\n'+marker+f'''\n### TCRELAX — step1254

|Tier|Hypothesis and expected observation|Test|Result and numerical scope|
|---|---|---|---|
|1|Global soft card positions expose mixed-move bridges; expect3×control raw top1 at k16.|All-observation Sinkhorn/expected-count surrogate, retractable-row assumptions in pinned1245; paired1249k8/k16plants and shuffled text,300s.|UNCLEAR for exclusion; requested signal rule fails ({a16['top1_ratio']:.3f}×). k8{kval(ownerby,8)}/2,k16{kval(ownerby,16)}/2 certified pilots; no powered full cohort. Queried rows2051/2051 and moved rows97/97rank correctly at k16, but384selected identity rows include0moved rows; raw-score ceiling blocks3×control. [Report](TCRELAX_20261110.md).|
|1|Supplying space connects more stretches than supplying the next frozen-order move.|Two paired fresh EN/FI plants per arm, exactly 16 unknowns, frozen1245,300s.|UNCLEAR; space{ab['rows'][0]['owner']}/2 versus l{ab['rows'][1]['owner']}/2; no gate credit.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
|{tracked}|
<!-- END_TCRELAX1254 -->
'''
 folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=p.read_bytes();ledger+='\n\n<!-- FOLDED1254_FINAL '+str(p.relative_to(ROOT))+' '+sha(b)+' -->\n'+b.decode().replace('(../','(');p.unlink();folded.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(b)))
 (ROOT/'notes/IDEAS.md').write_text(ledger);dump('LEDGER_FINAL1254',dict(utc=utc(),folded=folded))
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 # Own-tree manifest only: no private/historical input walk.
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)];dump('BULK_MANIFEST1254',dict(utc=utc(),files=files,total_bytes=sum(x['bytes'] for x in files),dependencies='Python3.12,numpy,pysat/cadical195; one numerical thread per child',reproduce='python -B scripts/rx1254_replay.py; production: python -B scripts/rx1254_pilot.py; conditional ablation: python -B scripts/rx1254_ablation.py; controls: python -B scripts/rx1254_controls.py',regeneration_warning='Production commands intentionally refuse overwriting prior outputs; use a new owned local replay/output directory for a full rerun. Input replay needs no solver.'))
 dump('FINAL1254',dict(utc=utc(),elapsed_seconds=clock('stage_final',True),hybrid_kstar=None,hybrid_pilot_owner=ownerby,full_cohorts='Not run under Stage2 stop rule',signal_aggregate=sig['aggregate'],ablation=ab['rows'],readable_new_text=False,no_eye=True,next=nexttask,tracked_row=tracked,pins_preserved=True,children_launched=len(launched),children_reaped=len(reaped)))
 checkpoint('Final report ledger replay and artifact manifest',True)

def kval(d,k):return d[k]
if __name__=='__main__':main()
