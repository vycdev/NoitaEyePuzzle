"""Stage4 disposition, stage6 report/manifest, never a scheduler submission."""
from jp1088_common import *
def verdicts(rows):
    out={}
    for tag in ('K','KL'):
        subset=[r for r in rows if r['arm'].startswith(tag+'_plant')]
        unknown=[r for r in subset if r['historical_status']=='UNKNOWN']
        closed=sum(r['status'] in ('UNSAT','RECOVERED','SAT_ALTERNATE') for r in unknown)
        true=[r for r in subset if r['cube']['origin']==(36 if 'plant0' in r['arm'] else 70)]
        recovered=sum(r['status']=='RECOVERED' for r in true)
        label='BEATS_CAP' if recovered==2 and closed*2>=len(unknown) else 'PARTIAL' if closed or recovered else 'WALL'
        out[tag]=dict(verdict=label,calls=len(subset),formerly_UNKNOWN=len(unknown),closed=closed,true_recovered=recovered,true_total=2,
                      seconds=sum(r['seconds'] for r in subset),crib_positions=1027,affine_prior=tag=='KL')
    for tag in ('P2','P0','P2_KL','P0_KL'):
        sub=[r for r in rows if r['rung']==tag];recovered=sum(r['status']=='RECOVERED' for r in sub)
        # Only true cubes in these latent screens. Passing those would require
        # the matching wrong-origin grid before declaring BEATS_CAP/drafting.
        out[tag]=dict(verdict='NEEDS_MATCHING_CUBE_GRID' if recovered==2 else 'PARTIAL' if recovered else 'WALL',
                      calls=len(sub),true_recovered=recovered,true_total=2,seconds=sum(r['seconds'] for r in sub),
                      crib_positions=302 if tag.startswith('P2') else 0,affine_prior=tag.endswith('_KL'),
                      cap_seconds=1200 if tag.endswith('_KL') else 240)
    return out
def main():
    clock('stage4_before');bench=read(R/'BENCHMARK1088.json');assert bench['completed'] and 'affine_latent_extension' in bench
    v=verdicts(bench['rows']);write(R/'VERDICTS1088.json',dict(formulation='TRANSPORT_MATCH',rungs=v,
          per_plant0_KL='BEATS_CAP: both formerlyUNKNOWN selected roots close, true36 exact in33.537463958s.',
          caveat='Plant1 true70 was UNRUN in964, not a capped cube; it is supplemental. K/KL aggregate requires both true plants. Latent screens returning keys would need the matching origin grid; UNKNOWN is not refutation.'))
    if any(r['rung'].startswith('P') and r['certificate'] is not None for r in bench['rows']):
        raise RuntimeError('LATENT_RECOVERY_REQUIRES_MATCHING_GRID_AND_CONDITIONAL_STAGE4; do not issue a no-draft report')
    s=status('stage4');queue=read(ROOT/'results/queue_run_1082_20261105/JOBQUEUE1082.json')
    q=copy.deepcopy(queue);q['previous']=pin(ROOT/'results/queue_run_1082_20261105/JOBQUEUE1082.json')
    q['previous_collector']=queue.get('collector');q['collector']=pin(R/'COLLECT1088_READY.json')
    q['as_of_utc']=dt.datetime.now(dt.timezone.utc).isoformat();q['joint1088']=dict(status='NOT_QUEUED',draft=False,
          price_hours=None,position=None,reason='Neither plaintext-free/short-crib rung recovered either planted text. One full-text affine-prior point recovery is insufficient for a latent long job.')
    q['ranking1088']='Keep the already-running M69 package first, then the unchanged1059Kalevala prefix tail. The joint solver has no eligible ciphertext-side rung and is not inserted.'
    q['scheduler_status1088']=s;q['collector1088']=pin(R/'COLLECT1088_READY.json')
    write(R/'JOBQUEUE1088.json',q)
    write(R/'DISPOSITION1088.json',dict(draft_written=False,submitted=False,joint_price_hours=None,queue_position=None,
          gate_drafted=False,gate_run=False,Eye_run=False,Eye_read_hash_fit=False,stage5='NOT_TRIGGERED_SYNTHETIC_ONLY',
          demonstrated_solving_crib=1027,shortest_necessary_crib_length='UNKNOWN; cap failures do not prove a lower bound',
          P2_literal_crib_positions=302,owner_gate_credit=0,reason='No P2/P0 recovery at either free or affine naming. No draft/price/full-sweep extrapolation; preserveM69and1059tail.'))
    clock('stage4_checkpoint',draft=False,submitted=False,queue_position=None)
    if '--disposition-only' in sys.argv:return
    clock('stage6_before');recount=read(R/'RECOUNT1088.json');assert recount['passed']
    checks=[]
    for x in read(R/'PINS1088.json')['files']:
        p=ROOT/x['path'];checks.append(dict(path=x['path'],expected=x['sha256'],actual=sha(p),passed=sha(p)==x['sha256']))
    assert all(x['passed'] for x in checks), 'HISTORICAL_PIN_CHANGED'
    write(R/'PRESERVATION1088.json',dict(passed=True,checks=checks,frozen_solver=pin(R/'CODE_FREEZE1088.json'),
          shared_ledger_readme_agents_maps_not_edited=True,no_live_M69_tree_read_copied_hashed_or_signaled=True))
    lines=[]
    for r in bench['rows']:
        lines.append(f'|{r["arm"]}|{r["cube"]["origin"]}|{r["historical_status"]}|{r["status"]}|{r["seconds"]:.3f}|')
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    g=recount['groups'];notes=f'''# Joint passage solver and terminal M69 collector — step1088, lane3

Only supplied synthetic text was recovered; no unknown or Eye plaintext appeared. **TRANSPORT_MATCH is PARTIAL at full-text K/KL and WALL in every latent-text screen.** One true cube under the original affine-deck prior returns a legal key in 33.537 seconds and re-encrypts all 1,027 supplied plaintext characters exactly, where 964 returned UNKNOWN at 1,200 seconds. No long-job draft, price, submission or Eye run is authorized by these results.

UTC start **{START.isoformat()}**; report checkpoint **{now.isoformat()}**, **{elapsed/60:.3f} awake minutes**. The nonsleeping-Mac premise charges all UTC elapsed time. One numerical worker and one library thread were used throughout. All step1088numerical children have returned; the separate M69 job is untouched.

## Freeze, inputs and timing

Stage0's40source/receipt pins and six exact964packet/answer hashes pass at347.304seconds, inside15minutes. A supplementary local-ref metadata audit completes at979.892seconds:2,789observations, explicit `used_ids`/`books`, protected namespaces excluded before reads. Reservations cover1004and1006–1088; direct gaps1015/1045/1050are protected and own1088was not yet committed during the audit. Both audits reserve the same32IDs. RESERVATION_AMENDMENT1088 preserves the original formulation bytes and updates only the administrative reservation pin; model/settings do not change. PG58001is used once, with source/key/naming seeds1088101000/1088201000/1088111000. SOURCE_USE1088records use separately from the immutable initial reservation.

The964protocol, partitions, PG30160/30162plants and PG209null, collected302outcomes,965/970sources/receipts, CORES1071, TRANSPORT_THEORY1085,1082program/request/queue, owner rule and report-only A27v3(`cc686780…`) are pinned. Exact frozen965/970binaries are authenticated read-only in lane2; no foreign clone is written. The missing final965source stays a historical reproducibility limit. The new native code explicitly derives from its preserved diagnostic_v2snapshot, not that unavailable final source.

Stage1finishes at305.683seconds; final Stage2controls/freeze at1283.393seconds. FORMULATIONS1088freezes one formulation before any benchmark call. CODE_FREEZE1088binds its final code/binary. Early implementation/reservations were pushed as `e8c39f271`; final delivery adds the independently recounted results. Sources and solver stay frozen; the pre-latent supplementary comparison and its larger budget are recorded separately.

## Independent terminal collector

`COLLECT1088_READY.json` provides pins and a command. The production CLI first calls only `~/eyeloop/longjob_runner.sh status`, and refuses unless the exact job is finished/failed/expired. It imports no1082driver/collector. It authenticates retained inputs/state/prefixes, four prescribed per-machine null windows and seals before any Eye coverage, both fixed halves, all chunk input/count/depth fields, gap/overlap-free retained prefixes, key seals and exact RESULT coverage. A missing key seal is reconstructed from its saved chunk **in owned collector output**, without writing to the source.

**11/11fixtures pass**: complete, partial two-half, gap, overlap, missing null seal, key-in-chunk, nonterminal, bad RESULT, changed retained prefix, null-order fault and existing key seal. The partial fixture has `[0,12)` and `[32,44)` coverage per machine; exact remainder `[12,32)` plus `[44,64)`,120seeds across three machines. Nonterminal refusal precedes source access; every fixture source stays unchanged. KEY means an authenticated sealed key candidate, not readable text or recovery-gate credit. New chunk hashes commit observed bytes; they are not an independent replay of every native seed. **No actual M69tree is opened, hashed, copied or collected.**

## Frozen formulation and controls

The new lever reads a passage isomorph as a partial **output relabelling**, not a physical-coordinate automorphism. Equal source plus equal preceding three letters lets mapped cards be equated at the two entering deck states. Bijective transition edges are folded in both directions before endpoint guesses. The native model sums all cyclic reader ranks inside each unchanged physical-origin cube, avoiding965's censored per-rank subcalls. Exact three-pair matching supports replace marginal reciprocity/count checks once X/Ycoordinates fix. KL additionally propagates its original affine initial-deck prior as an exact table. Unrestricted K retains all legal964actions; no970short-action restriction discards the witnesses.

The latent backend is an owned964SMT fork. Entering-state transport is guarded by source/context equality; it invents no context crib. P2uses302literal positions at2xopening lengths48/48/48/10/18/10/40/40/40; P0uses zero. Both retain18declared synthetic passage relations and36forks. They contain no language prior; v3is report-only.

Controls: two full-size supplied-key witnesses; four sensitive faults; two independently identified original UNSAT NULL_Kcubes; two final soft-priority witness bindings; a positive/negative latent SMT test. Four reduced N5/A2/K1cases compare exhaustive decoding of10,800legal keys each with both CP-SAT plaintext-class sets, with/without guarded transport: exact agreement in all cases. Forty-eight native matching-support cases agree with exhaustive involution sets. Every required control passes; no formulation repair is needed. A source-helper parenthesis typo was fixed before generation, not a failed solver control.

Plant0/1graphs shrink from39,556/39,061raw nodes to26,713/26,749;381/373direct transport joins and11,443/10,920congruence joins,29/35fold passes. These are graph reductions, not plaintext recovery rates.

## Cube census and cap comparison

All original origin=`read[0]`, empty-path cubes and base inputs are unchanged. Plant1's true origin70was **UNRUN** in964; two supplemental true cubes are excluded from formerly-UNKNOWN denominators. Four formerlyUNKNOWN K/KLcubes per plant remain in the screen. Plant0true36was UNKNOWN in both original arms.

The initial enclosing cap is240seconds, below the permitted1,200maximum, to finish every required origin/null/fresh call and the conditional rungs. This is a shorter censored screen, not a1,200-second failure claim. Before **any latent call**, LATENT_AFFINE_PLAN1088freezes four additional1,200-second P2/P0calls carrying the already-existing KLaffine prior forward. Koutcomes motivate this added comparison; it is not a new formulation, a retrospective regrade or an owner gate. Neither completed short call is repeated.

|Arm|Origin|964 status|1088 status|Wall seconds|
|---|---:|---|---|---:|
{chr(10).join(lines)}

K closes **{g['K']['formerly_UNKNOWN_closed']}/{g['K']['formerly_UNKNOWN']}** formerlyUNKNOWNcubes; true plants **{v['K']['true_recovered']}/2**; **{v['K']['verdict']}**. KL closes **{g['KL']['formerly_UNKNOWN_closed']}/{g['KL']['formerly_UNKNOWN']}**; true plants **{v['KL']['true_recovered']}/2**; aggregate **{v['KL']['verdict']}**. Pooled closure is7/8in the original UNKNOWNplant screen, versus0/8at964's1,200-second cap. Plant0KLalone is a per-plant BEATS_CAPpoint: true36exact plus selected origin0refuted. Plant1prevents a two-plant pass. No hardware-controlled speedup ratio is inferred.

The two NULL_Lcubes return UNKNOWN and no key; they are not certified empty. The fresh full-text PG58001plant also returns {g['K_FRESH']['statuses']}, with its one deliberately false passage isolated to branch ranking. This separately marked candidate tests constraint isolation, not automatic identification of false Eye copies.

Both unrestricted P2/P0screens recover0/2at240seconds per call. Both affine-prior P2/P0screens recover0/2at1,200seconds per call: **WALL** under those fixed settings. Only the two true cubes are used for each latent screen; no full wrong-origin sweep is claimed. All UNKNOWNs remain unknown for model exclusion.

## Stall anatomy and disposition

Unrestricted plant0true36reaches depth82/29,343nodes and no complete leaf; at its deepest propagated node47initial labels,1reader and854action images remain open. Affine plant1true70reaches depth81/12,706nodes and no leaf: labels are fixed,4readers and925action images remain open; exact side matching activates **zero** times. Plant0KL's successful call activates it4,463times and reaches one leaf at depth10. The residual practical wall couples uncertain bank coordinates to action choices. `action_images_never_fixed` is observed only at successfully propagated nodes, not a uniqueness count. Root-refuted rows have uninitialized domain-diagnostic zeroes; those zeroes do not mean all variables fixed.

The SMT cases build their transport/path constraints and then cap without a key. No certified variable-domain census or search depth is exposed by those capped SMTcalls; their last build stages, available stats and exact caps are retained. No node/depth estimate is invented.

ANATOMY1088 independently counts the input constraints: P2 has666plaintext classes,171named classes and495latent classes;302literal crib positions propagate to359named positions. Nine of18entering-context guards are already true from those inputs. P0 leaves all666classes latent, with seven guards true through declared copy overlaps. These are static input facts, not internal SMT domains. Each affine case still has two naming coefficients,26non-origin reader variables and324action-endpoint slots in the model; no complete certified key assignment is returned.

Only a **1,027-character whole-text crib plus the affine prior** demonstrates a solving true cube. A shortest necessary crib is UNKNOWN;302-character cap failures prove no information-theoretic lower bound. No P2/P0rung recovers a text, so no long-job program, kill/resume campaign, owner gate or REQUEST_DRAFT_1088_READY is built. Full-sweep price and new queue position are N/A; capped costs do not price a complete sweep. JOBQUEUE1088preserves runningM69first and the unchanged1059Kalevala tail second. Nothing is submitted.

CORES1071is CORES_WEAK;8/10/14/17remain diagnostic candidates. No18-window source-copy claim about the actual eyes follows from these guaranteed-copy plants. TRANSPORT_THEORY1085does not justify treating a partial map as a global automorphism. This is method development, not new cipher SIGNAL or Tier2promotion; owner98%-plus-equivalence gate credit is zero.

## Recount, regeneration and preservation

RECOUNT1088independently recounts **{recount['controlled_calls']}controlled calls / {recount['benchmark_calls']}benchmark calls**, the original cube IDs/statuses, and every returned full-size SATkey. An independent forward-deck implementation re-encrypts **{recount['independent_SAT_characters']}SAT-output characters** in **{recount['independent_SAT_witnesses']}witnesses**, plus4,108generation-packet characters. Recount verifies source windows, source/context projection, fresh key/naming seeds and the false candidate's isolation. UNSAToutcomes are recounted solver results, not external proof traces.

`python -B scripts/jp1088_replay.py --output generated/jp1088/new_seed_replay` recreates exact964and1088synthetic packet/answer bytes in new owned storage, from pinned public texts and declared seeds. `jp1088_recount.py` never imports the production encoder/search. GENERATED_MANIFEST1088commits ignored bulk hashes, dependencies, seeds and exact reproduction commands. Completed outputs are preserved; do not rerun the census into existing seal paths.

All writes/caches/temporary files are task-owned repository paths. Historical sources/receipts/frozen pins and owner rules remain unchanged. Initial filename-only discovery was broader than the exact-path guidance; no protected contents were opened/hashed and all later reads are allowlisted. One exact own-helper pgrep attempt failed because sysmond was unavailable; it enumerated/signaled nothing. No private fixture/scratch search, historical Eye-answer access, game/save/login, package/global install, contact/external research post, unrelated-process action, settings/power change or event-log audit occurs. Public PG58001fetch and requested Gitdelivery are the only network activity besides Gitfreshness fetches.

Shared IDEAS/README/AGENTS/maps and other pending files are not edited. No research-map build runs in this side lane. Tier1rows and the two-sentence handoff are in `notes/pending/step1088_IDEAS_ROWS.md`.

NEXT: Freeze and test bank-first branching after affine naming fixes, on fresh synthetic full-text plants, to activate exact action matching before most action guesses.
'''
    def readable(line):
        if line.startswith('|'):return line
        parts=re.split(r'(`[^`]*`)',line)
        for i in range(0,len(parts),2):
            s=parts[i].replace('true36','true origin 36').replace('true70','true origin 70')
            s=re.sub(r'\bStage([0-6])',r'Stage \1',s)
            s=re.sub(r'(\d)([A-Za-z])',r'\1 \2',s)
            s=re.sub(r'([a-uw-z])(?=\d)',r'\1 ',s)
            s=re.sub(r'([a-z])([A-Z])',r'\1 \2',s)
            s=re.sub(r'([A-Z_]{2,})(?=[a-z])',r'\1 ',s)
            s=re.sub(r'([;,:])(?=[A-Za-z])',r'\1 ',s)
            s=re.sub(r';(?=\S)',r'; ',s)
            s=re.sub(r'(?<=[A-Za-z]):(?=\d)',r': ',s)
            s=re.sub(r'(?<=[A-Za-z]),(?=\d)',r', ',s)
            s=re.sub(r',(?=\d{4})',r', ',s)
            s=re.sub(r'(\d{4}-\d{2}-\d{2}) T(?=\d)',r'\1T',s)
            s=s.replace('X/Ycoordinates','X/Y coordinates').replace('2 xopening','2× opening')
            s=s.replace('Koutcomes','K outcomes').replace('ID s','IDs')
            s=s.replace('Gitdelivery','Git delivery').replace('Gitfreshness','Git freshness')
            parts[i]=s
        return ''.join(parts)
    notes='\n'.join(readable(line) for line in notes.split('\n'))
    (ROOT/'notes/JOINT_PASSAGE_20261106.md').write_text(notes)
    pending='''The reformulated puzzle solver closed seven of eight formerly capped origin cubes and recovered one supplied whole text with the original affine-deck prior, but recovered no unknown text in the passage-only or two-times-opening screens. The independent M69collector passes eleven synthetic fixtures and is ready for use only after the named job terminates; no long-job draft or Eye run was made.

|Task ID / reference|Tier|Hypothesis or tool|Result and scope|Receipts / next|
|---|---|---|---|---|
|JP1088_COLLECT / JOBQUEUE1082|1|Independent terminal-only M69 collector|READY; 11/11 synthetic fixtures, exact partial two-half remainder, seals/key-chunk recovery; actual running tree untouched|COLLECT1088_READY; collect only after named terminal status|
|JP1088_TRANSPORT / new1623 / new1596|1|Entering-state output-relabelling constraints, bijective graph folding, exact side-matching and joint bank-rank propagation|PARTIAL K/KL: 7/8 old UNKNOWN cubes close; only 1/2 true affine cases recovered, 33.537 s for 1,027 supplied characters. Free and affine P2/P0 recover 0/2 each; no draft/price/gate/Eye credit|JOINT_PASSAGE_20261106; RECOUNT1088; next frozen bank-first branching on fresh synthetics|
|JP1088_SOFT_FAULT / new1596|1|A fresh reserved PG58001 plant plus one explicitly soft false passage|Ranking-only isolation holds; full-text unrestricted recovery caps. This does not classify false actual Eye copies or validate CORES_WEAK windows|FRESH1088; SOURCE_USE1088; no new source-copy claim|
'''
    (ROOT/'notes/pending/step1088_IDEAS_ROWS.md').write_text(pending)
    clock('stage6_report_checkpoint',recount=True,draft=False)
def manifest():
    assert read(R/'RECOUNT1088.json')['passed'];files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and p.name not in ('GENERATED_MANIFEST_FULL1088.json',):files.append(pin(p))
    out=G/'GENERATED_MANIFEST_FULL1088.json';write(out,dict(files=files,self_excluded=True))
    write(R/'GENERATED_MANIFEST1088.json',dict(status='SEALED',files=len(files),bytes=sum(x['bytes'] for x in files),
          full_manifest=pin(out),dependencies='Python3.12 stdlib, z3, ortools, Apple clang++C++17; no package installation.',
          seeds=dict(source=1088101000,key=1088201000,naming=1088111000,solver=1088123345,
                     matching=1088001000,reduced_classes=1088002000,small_latent=1088003000,
                     historical=[964101000,964101001,964171000],historical_naming=[964111000,964111001,964181000]),
          reproduction=['Compile only if the ignored binary is absent: clang++ -O2 -std=c++17 scripts/jp1088_solver.cpp -o generated/jp1088/solver',
             PY+' -B scripts/jp1088_replay.py --output generated/jp1088/new_seed_replay',
             PY+' -B scripts/jp1088_recount.py'],
          single_cube_example=PY+' -B scripts/jp1088_run.py generated/jp1088/new_seed_replay/benchmark_inputs/K_01_KL_plant0_36.json generated/jp1088/new_seed_replay/new_KL0_output.json --cap 240',
          preservation='Read-only historical/foreign inputs. All newbulk/tmp/cachewrites repository-local. No liveM69orEyeinput access. Completed formal calls are never overwritten/repeated.'))
    clock('stage6_manifest_checkpoint',files=len(files),bytes=sum(x['bytes'] for x in files))
if __name__=='__main__':
    if '--manifest' in sys.argv:manifest()
    else:main()
