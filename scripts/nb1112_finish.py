"""Independent literal replay, synthetic seed replay, compact final receipts."""
from nb1112_sources import *
from nb1112_readability import features,independent_features
def independent():
 clock('stage5_independent_before');subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/nb1112_literal.cpp'),'-o',str(G/'literal_recheck')],check=True)
 rows=[];chars=0;namings=0
 for outp in sorted((G/'outputs').glob('*.json')):
  out=read(outp)
  if 'top'not in out:continue
  label=outp.stem;inputp=G/f'inputs/{label}.txt';v=list(map(int,inputp.read_text().split()));it=iter(v)
  n,A,nb,W,lang,topk,supplied,hastruth=[next(it)for _ in range(8)];actions=[[next(it)for _ in range(n)]for _ in range(2)];packet=[]
  for _ in range(nb):packet.append([next(it)for _ in range(next(it))])
  for rank,r in enumerate(out['top']):
   tokens=[n,A,nb]+sum(actions,[])+r['inverse_naming']
   for ct,pt in zip(packet,r['plaintext']):tokens+=[len(ct)]+ct+pt
   z=subprocess.run([str(G/'literal_recheck')],input=' '.join(map(str,tokens)),text=True,capture_output=True,check=True)
   count=int(z.stdout);chars+=count;namings+=1
   if A==27 and nb==9:
    a=features(r['plaintext']);b=independent_features(r['plaintext']);assert all(abs(a[k]-b[k])<1e-7 for k in a)
   rows.append(dict(output=pin(outp),rank=rank+1,characters=count,literal_decrypt=True,literal_reencrypt=True))
 write(G/'independent_rows.json',rows)
 write(R/'INDEPENDENT_RECHECK1112.json',dict(status='PASS',namings=namings,characters=chars,native=pin(G/'literal_recheck'),source=pin(ROOT/'scripts/nb1112_literal.cpp'),rows=pin(G/'independent_rows.json'),readability_scalar_recount=True,disagreements=0,Eye_reads=0))
 return namings,chars
def replay():
 clock('stage5_seed_replay_before');seal=read(R/'PILOT_INPUT_SEAL1112.json');rows=[];prepare_nulls()
 for c in seal['rows']:
  x=read(ROOT/c['answer']['path']);fresh=natural(x['model'],c['seed'],c['book']);assert fresh==x
  child,cert=make_null(None,x['ciphertext'],c['null_seed'],truth=None);assert child==read(ROOT/c['null']['path'])['ciphertext']and json.loads(json.dumps(cert))==read(ROOT/c['null_certificate']['path'])
  rows.append(dict(case=c['case'],source_seed=c['seed'],null_seed=c['null_seed'],plaintext_naming_ciphertext_source_exact=True,null_and_rejection_history_exact=True,strict_checks=cert['checks']))
 # Verify exposed truth telemetry cannot change solver output, using the widest
 # four pilot calls and replaying without the comparison-only truth map.
 p=read(R/'PILOT1112.json');width=max(r['width']for r in p['summary']if 'PILOT_PASS'in r);telemetry=[]
 for c in seal['rows']:
  x=read(ROOT/c['answer']['path']);old=read(G/f'outputs/pilot{c["case"]}_w{width}.json');out=beam(x['model'],x['ciphertext'],width,f'no_oracle{c["case"]}_w{width}',topk=5)
  for k in ['status','observed_glyphs','retained_prefixes','full_naming_count_if_unpruned','expansions','top']:assert out[k]==old[k],('TELEMETRY_INFLUENCE',k)
  telemetry.append(dict(case=c['case'],width=width,identical_selection_without_truth=True,output=out['output']))
 write(R/'SEED_REPLAY1112.json',dict(status='PASS',plants=len(rows),strict_nulls=len(rows),rows=rows,truth_telemetry_off=telemetry,no_output_conditioned_resampling=True,source_book_raw_and_normalized_pins_rechecked=all(pin(b[k]['path'])==b[k]for b in read(R/'SOURCES1112.json')['books']for k in ['raw','normalized'])))
def disposition():
 p=read(R/'PILOT1112.json');assert p['status']=='NAMEBEAM_WALL','Passing pilot requires Stage3, do not finish early'
 if(R/'GATE_EYE_DISPOSITION1112.json').exists():pushed(R/'GATE_EYE_DISPOSITION1112.json');return
 write(R/'GATE_EYE_DISPOSITION1112.json',dict(pilot='NAMEBEAM_WALL',stage3='SKIPPED_BY_EXPLICIT_TASK_BRANCH',fresh_owner_gate_cases=0,FREEZE1112='NOT_ISSUED',stage4='SKIPPED_GATE_NOT_AUTHORIZED',Eye_sweeps=0,Eye_parent_nulls=0,Eye_raw_reads=0,Eye_cached_reads=0,REQUEST_DRAFT_1112_READY=False,gate_books_generated=0,reason='No tested width recovers at least3of4plants, even with the true member supplied. Pruned empty beams are heuristic failures, not proofs of family impossibility or null discrimination. Owner gate unchanged.',owner_rule_sha256=hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest()))
 clock('stage3_and_stage4_skipped',reason='NAMEBEAM_WALL');checkpoint('stage3 and stage4 disposition no recovery gate or Eye access')
def survival():
 p=read(R/'PILOT1112.json');rows=[]
 for r in p['plants']:
  trace=[json.loads(line)for line in(ROOT/r['trace']['path']).read_text().splitlines()]
  depths=[]
  for d in trace:
   if d['new_glyph']:
    depths.append(dict(depth=d['depth'],body=d['body'],clock=d['clock'],glyph=d['glyph'],pool_rank=d['true_rank_in_pool'],survives=d['true_alive'],true_score=d['true_score'],cutoff_score=d['cutoff_score'],score_gap=d['true_score']-d['cutoff_score'],best_score=d['best_score'],retained=d['beam_after']))
  rows.append(dict(width=r['width'],case=r['case'],member=r['member'],drop=r['drop'],depths=depths))
 write(R/'TRUTH_SURVIVAL1112.json',dict(rows=rows,rank_scope='Exact rank among that step candidate pool while the true predecessor survives. -1 is censored after predecessor loss; no global exhaustive rank is asserted.',all_pilot_calls=12,all122_members_preserved=True))
 write(R/'CONTROL_REPAIR1112.json',dict(repairs=1,when='Before any pilot generation, supplemental reduced control8',seed=1112100008,n=7,A=3,lengths=[2,2,2],cause='Joint-clock floating-point addition is not bit-identical to SELECTOR1076 body-order addition and reverses two near-tied first places.',body_order_first_score=-19.043349463810134,body_order_second_score=-19.043349463810138,joint_clock_second_score=-19.04334946381013,repair='Recompute complete candidates in literal frozen selector body order before final rank; unchanged table and pruning.',all16_controls_pass_after=True,original_eight_passed_before=True,implementation=pin(ROOT/'scripts/nb1112_native.cpp')))
def manifest():
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and 'cache'not in p.relative_to(G).parts and 'tmp'not in p.relative_to(G).parts and not p.name.endswith('_run.log')]
 write(R/'GENERATED_MANIFEST1112.json',dict(files=files,total_bytes=sum(q['bytes']for q in files),excluded='Temporary/cache files and mutable *_run.log console transcripts only; all scientific inputs/outputs and replay receipts included.',regeneration=['/Users/vycdev/eyeloop/venv/bin/python scripts/nb1112_stage0.py','/Users/vycdev/eyeloop/venv/bin/python scripts/nb1112_stage1.py','/Users/vycdev/eyeloop/venv/bin/python scripts/nb1112_stage2.py seal','/Users/vycdev/eyeloop/venv/bin/python scripts/nb1112_stage2.py run','/Users/vycdev/eyeloop/venv/bin/python scripts/nb1112_finish.py'],qualification='Administrative audit snapshots and UTC/seconds vary; source, seeds, literal actions, ranking table and scientific outputs are pinned. Rebuilding a Mach-O binary may change platform metadata. No Eye packet needed.',dependencies=dict(python=sys.version,numpy=__import__('numpy').__version__,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],numerical_workers=1,max_worker_threads=2)))
def report(namings,characters):
 p=read(R/'PILOT1112.json');c=read(R/'CONTROLS1112.json');sources=read(R/'SOURCES1112.json');audit=read(R/'RESERVATIONS1112.json')['audit'];summary=p['summary'];drop=[]
 for r in p['plants']:
  d=r['drop'];drop.append(f"|{r['width']:,}|{r['case']}|{d['depth'] if d else 'survives'}|{str(d['body'])+':'+str(d['clock']) if d else '—'}|{d['glyph'] if d else '—'}|{d['true_rank_in_pool'] if d else '—'}|{d['true_score']-d['cutoff_score'] if d else 0:.6f}|{r['seconds']:.6f}|")
 rows='\n'.join(f"|{r['width']:,}|{r['plants_recovered']}/4|{r['true_naming_survives']}/4|{r['nulls_readable']}/4|{r['forecast_122_members_2_workers_seconds']:.3f}|"for r in summary if 'PILOT_PASS'in r)
 planted=[r for r in p['plants']if r['width']==256];elapsed=clock('stage5_report_before')
 note=f'''# NAMEBEAM: language-guided naming beam — step 1112

No readable decoded text appeared. **NAMEBEAM_WALL:** every tested width loses all four true naming prefixes, and every plant/member call ends with an empty retained beam. The explicit task branch skips the fresh owner gate and Eye sweep: **zero gate plants, zero FREEZE1112, zero Eye reads or hashes, zero Eye-parent nulls and zero Eye decoder calls**. Empty pruned beams do not exclude any Marathon 90 family.

Start **2026-11-06T07:33:24Z**, maximum 12,600 measured awake seconds. This nonsleeping Mac charges elapsed UTC time; report at {elapsed:.3f} seconds. Each stage is committed and pushed. Production is serial, one numerical thread; maximum permitted workers two. Bulk, temporary files and caches stay under generated/nb1112. No helper survives the final delivery.

## Frozen model and decoder

All **122 literal MEMBERS1109 members** are preserved unchanged. Every body resets to the same injective 83-card glyph naming; source ranks are0..26, even ranks select C^27 and odd ranks select the member's other whole permutation. Given the member and naming, locate each emitted glyph in the physical deck: its unique read rank is the plaintext, and rank parity fixes the next action. Thus naming is the only hidden key; the explicit outer choice is the122-member list. Unobserved glyph entries are completed canonically without altering any ciphertext.

NAMEBEAM1112 branches only when a glyph first appears, over unoccupied initial sites currently occupying legal read ranks. It checks rank<27 at every occurrence. Nine bodies advance jointly in (local clock,body) order, pruning to width W immediately at each new glyph. Shared identical ciphertext-prefix edges contribute once to pruning score. No known opening, source plaintext, guessed word or forced copy constrains the search. The exposed planted naming enters only the comparison-only telemetry path and never affects scores, pruning or selection.

The **unchanged SELECTOR1076 five-gram table**, SHA256 5d1340fbcfc43f6406136809f4f3dd4edbe33a2b9d649a3ba95ffe1dfb55426a, supplies all character probabilities. Final complete outputs use its unchanged body-order sum and exact tie rule: plaintext lexicographic, then naming. Shared-prefix pruning is the new search heuristic; it does not change the final selector or the frozen report-only **A27v3 card**, SHA256 {V3_SHA}. Calibration books22408,26734,25780,45723,21415,5803 and readability books11/84 are disjoint from all planted books. These exact pinned tables/books were read in lane1 and copied only into this clone.

## Controls and one repair

**16 reduced instances** (7cards/3ranks) each enumerate all5,040 complete namings. Full-width beam counts, every available top-five output and language-off counts agree exactly. Eight shallow cases have at least five alternatives; their full legal naming counts are72,432,168,104,240,432,432,216. Four full-size supplied-naming plants decrypt **4/4 exactly,4,108characters**. Four faults are proved impossible before the beam call because both action images of the read bank are disjoint from that bank; repeating a glyph consecutively therefore cannot occur under any naming. All four die.

The original eight longer controls passed. Supplemental shallow control8 exposed one near-tie ordering mismatch: joint-clock double addition differed by a few last bits from SELECTOR1076's body-order sum. The single allowed repair recomputes final complete scores in literal SELECTOR1076 order. All16 controls then pass; no pilot plant existed at repair time and no language table or pruning setting was tuned. Widest pilot calls replay identically with comparison-only truth telemetry disabled.

## Fresh source and strict-null pilot

The corrected fail-closed freshness audit checks **{audit['observations']} accessible allowlisted administrative metadata observations** over1004 and1006–1112. The filename allowlist is asserted before every content batch/read; protected aliases and input/output/generated/truth namespaces are excluded. books and used_ids are parsed. Missing/excluded descriptors: {','.join(map(str,audit['missing_steps']))}. The own1112 descriptor was not yet committed at audit time. Coverage is conditional on accessible metadata, not a claim about protected contents. The initial Git filename inventory covered tracked results paths before top-level/tag filtering; only asserted allowlisted administrative blobs were read. The regeneration script tightens filename enumeration to top-level JSON pathspecs with protected aliases excluded before listing.

177 candidate book IDs were reserved before source reads. Four prospectively title-approved prose books supply one plant each:224 A pair of blue eyes;767 Agnes Grey;1093 The Beast in the Jungle;1164 The iron heel. Source law is the established1054/1076 verbatim-window builder with no copy overlays, disclosed artificial framing joins and member-conditioned four-character windows for the fixed first49mask. All36 reset forks, lengths and first49mask hold; no random letter edits are used. Three of four planted truth texts pass A27v3; the first misses the word-cost criterion despite its four-gram score passing. This source limitation is disclosed and no plant is redrawn.

The two pilot families, **CREVASSE_LADDER and MATRIX_EJECT**, were chosen by the smallest preexisting1109 family times, before new outcomes. Their planted members are14/6 and13/1 respectively. Seeds1112200000..3 and strict-null seeds1112250000..3 are sealed and pushed before decoder calls. Each null is a1109-style synthetic-parent strict block shuffle preserving all first49/fork cells, no doubles, per-body histograms, detected copies and borders; global equality changes. Null changes are{','.join(str(r['null_changes'])for r in read(R/'PILOT_INPUT_SEAL1112.json')['rows'])}. Exact seed/rejection-history replay passes. No actual-Eye parent is used.

Plants use the exposed true member only, an optimistic test of naming recovery. Each null is searched over all retained members of its family (16 or15), then its best complete output is graded. All widths run unchanged on the same exposed development cohort.

|Width|Plants >=98% plus equivalence|True naming retained|Readable selected nulls|122-member/2-worker forecast seconds|
|---:|---:|---:|---:|---:|
{rows}

Every plant and null member call returns no complete naming. Reported correct characters are consequently zero **returned** characters, rather than1,027 characters of a purported wrong plaintext. The0/4 readable-null result is beam exhaustion, **not established language discrimination**. Forecasts multiply the maximum observed complete member-call time by122/2; they measure price of this failing search and are finite estimates, not worst-case bounds. No width reaches the3/4 recovery condition, so no fresh gate is generated or graded and no sweep request is issued.

## Truth-loss anatomy

Depth counts distinct glyphs assigned across the jointly processed packet. Body is zero-based; clocks are local and zero-based. Rank is the exact true candidate's position in that step's generated candidate pool, before truncation, conditional on its predecessor surviving. Gap is true pruning score minus the worst retained score (negative loses). The full per-occurrence traces and per-depth rows are pinned in ignored bulk; after loss, pool rank -1 means the true predecessor was already absent, not an unconditional full-search rank.

|Width|Plant|Drop depth|Body:clock|New glyph|True pool rank|Score gap to cutoff|Member seconds|
|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(drop)}

The immediate language truncation removes true histories before later hard constraints or longer word context can rescue them. Raising width only delays this failure; this establishes a search/pruning wall under these frozen books and settings. It is not evidence against the eight puzzle families, a recovered Eye naming, or a new cipher SIGNAL. Residual equivalence has no successful plant to certify; the general separate decrypter would constructively certify any returned alternative by exact re-encryption.

## Independent checks and preservation

A separate literal C++ card-array decrypter and forward encrypter recheck **{namings} reported namings / {characters} characters**, with zero disagreements. Python physical decoding also checks every emitted top-five naming at call time. All four fresh prose parents, naming draws, source-window records, four strict nulls and their deterministic rejection histories replay exactly; widest calls select identically without truth telemetry. A27v3 vector/scalar equations agree for every reported full-size output. The manifest binds source inputs, binary/table hashes, seeds and all generated receipts with exact regeneration commands.

No raw or cached Eye input is opened, searched or hashed. Gate books1938/2021/2153/2360 remain reserved and unread. No kt1110/tt1111 outputs, long-job copy, m69_queue_1082/generated, private fixture, scratch search, historical answer, game/save/Steam/login, external research post/contact, package/global install, unrelated-process intervention, settings, power or event-log access occurs. Shared IDEAS/README/AGENTS/map and other pending files remain untouched; no research-map build runs. Artifact budget and staged whitespace checks run at every checkpoint. The98% plus proven-equivalence owner rule is unchanged.

Compact receipts: [pins](../results/namebeam_1112_20261106/PINS1112.json), [controls](../results/namebeam_1112_20261106/CONTROLS1112.json), [beam](../results/namebeam_1112_20261106/NAMEBEAM1112.json), [input seal](../results/namebeam_1112_20261106/PILOT_INPUT_SEAL1112.json), [pilot](../results/namebeam_1112_20261106/PILOT1112.json), [gate disposition](../results/namebeam_1112_20261106/GATE_EYE_DISPOSITION1112.json), [independent replay](../results/namebeam_1112_20261106/INDEPENDENT_RECHECK1112.json), [seed replay](../results/namebeam_1112_20261106/SEED_REPLAY1112.json), [manifest](../results/namebeam_1112_20261106/GENERATED_MANIFEST1112.json).

NEXT: Build a delayed-pruning naming decoder with exact multi-body continuation lookahead before language truncation, then measure true-history survival on fresh synthetic prose plants.
'''
 # Keep compact report prose readable without changing numeric receipts.
 for a,b in [('are0','are 0'),('the122','the 122'),('books22408','books 22408'),('books11/84','books 11/84'),('7cards/3ranks','7 cards/3 ranks'),('all5,040','all 5,040'),('are72,432','are 72,432'),('exactly,4,108characters','exactly, 4,108 characters'),('control8','control 8'),('All16','All 16'),('over1004','over 1004'),('and1006','and 1006'),('own1112','own 1112'),('each:224','each: 224'),(';767','; 767'),(';1093','; 1093'),(';1164','; 1164'),('established1054','established 1054'),('first49mask','first 49 mask'),('All36','All 36'),('preexisting1109','preexisting 1109'),('are14/6','are 14/6'),('and13/1','and 13/1'),('Seeds1112200000','Seeds 1112200000'),('seeds1112250000','seeds 1112250000'),('a1109-style','a 1109-style'),('first49/fork','first 49/fork'),('are788','are 788'),('rather than1,027','rather than 1,027'),('The0/4','The 0/4'),('the3/4','the 3/4'),('by122/2','by 122/2'),('books1938','books 1938'),('The98%','The 98%')]:note=note.replace(a,b)
 note=note.replace('These exact pinned tables/books were read in lane1 and copied only into this clone.','The selector table and two readability books were copied from lane 1 into this clone; all six selector-training source hashes were also verified there read-only.')
 note=note.replace('[pilot](../results/namebeam_1112_20261106/PILOT1112.json),','[pilot](../results/namebeam_1112_20261106/PILOT1112.json), [per-depth survival](../results/namebeam_1112_20261106/TRUTH_SURVIVAL1112.json),')
 (ROOT/'notes/NAMEBEAM_20261106.md').write_text(note)
 pending=f'''# Step1112 Tier1 handoff

NAMEBEAM tests language-guided naming for the122 unchanged Marathon90 members using a pinned five-gram model. All tested widths lose every true prefix, so no fresh gate or Eye decode is authorized and no readable decoded text appears.

|Tier|Idea / scope|Result|Evidence|
|---|---|---|---|
|1|NAMEBEAM1112 exact reduced naming controls, SELECTOR1076 and A27v3 unchanged|16/16 exhaustive full-width/top5 and language-off controls;4/4 supplied full-size decrypts;4/4 proved faults rejected. One pre-plant floating-addition-order repair.|notes/NAMEBEAM_20261106.md; results/namebeam_1112_20261106/CONTROLS1112.json|
|1|Exposed true-member naming-beam width pilot on2 cheapest Marathon90 families,4 fresh prose plants and4 strict synthetic-parent nulls|NAMEBEAM_WALL; widths256/4096/65536 each0/4recovery; no returned naming, no readable null. Per-depth truth loss and price in pilot; no family exclusion or cipher SIGNAL.|results/namebeam_1112_20261106/PILOT1112.json|
|1|Fresh owner gate and frozen Eye sweep|Skipped by required failure branch;0gate cases,0FREEZE1112,0Eye reads/hashes/fits/sweeps. Owner98%+equivalence rule unchanged.|results/namebeam_1112_20261106/GATE_EYE_DISPOSITION1112.json|

NEXT: Build a delayed-pruning naming decoder with exact multi-body continuation lookahead before language truncation, then measure true-history survival on fresh synthetic prose plants.
'''
 for a,b in [('Step1112','Step 1112'),('Tier1','Tier 1'),('the122','the 122'),('all122','all 122'),('for the122','for the 122'),('16/16 exhaustive','16/16 exhaustive'),(';4/4','; 4/4'),('Marathon90','Marathon 90'),('on2','on 2'),('families,4','families, 4'),('and4','and 4'),('0/4recovery','0/4 recovery'),('0gate','0 gate'),('0FREEZE1112','0 FREEZE1112'),('0Eye','0 Eye'),('Owner98%','Owner 98%')]:pending=pending.replace(a,b)
 (ROOT/'notes/pending/step1112_IDEAS_ROWS.md').write_text(pending)
 write(R/'PRESERVATION1112.json',dict(shared_files_edited=[],Eye_reads=0,Eye_hashes=0,private_fixture_access=False,other_clone_writes=False,external_posts=False,unrelated_process_intervention=False,persistent_settings_changed=False,all_bulk_temp_cache_under='generated/nb1112',gate_rule_unchanged=True,stage5_awake_seconds=elapsed))
def main():
 disposition();replay();namings,characters=independent();survival();report(namings,characters);manifest();clock('stage5_complete');checkpoint('stage5 independent replay manifests and final NAMEBEAM_WALL handoff')
if __name__=='__main__':main()
