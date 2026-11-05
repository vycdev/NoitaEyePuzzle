"""Compact NO_QUALIFIER report, task-only handoff and reproducibility receipts."""
from na1058_common import *
import ast

def main():
    t=clock('closeout_report_start')
    selection=read(R/'SELECTION1058.json');assert selection['status']=='NO_QUALIFIER'
    inv=read(R/'INVARIANTS1058.json');audit=read(R/'RESERVATIONS1058.json')
    recount=read(R/'RECOUNT1058.json');assert recount['status']=='PASS'
    controls=read(R/'INVARIANT_CONTROLS1058.json');assert controls['status']=='PASS'
    source=read(R/'EYE_STRUCTURE_ACCESS1058.json')
    stage0=[json.loads(l) for l in (R/'CLOCK1058.jsonl').read_text().splitlines() if json.loads(l)['stage']=='stage0_complete'][0]
    write(R/'STAGE_STATUS1058.json',dict(verdict='NO_QUALIFIER',stage0='COMPLETE_LATE',stage0_seconds=stage0['awake_seconds'],
        stage0_deadline_seconds=900,stage0_overrun_seconds=stage0['awake_seconds']-900,
        stage1='COMPLETE_ALL_SEVEN_REFUTED_UNDER_FROZEN_COPY_ASSUMPTION',
        stage2='SKIPPED_PRESCRIBED_NO_QUALIFIER',stage3='SKIPPED_PRESCRIBED_NO_QUALIFIER',
        stage4='SKIPPED_PRESCRIBED_NO_QUALIFIER',stage5='SKIPPED_PRESCRIBED_NO_QUALIFIER',
        retained_machines=0,recovery_controls=0,pilot_plants=0,pilot_nulls=0,owner_gate_plants=0,owner_gate_nulls=0,
        eye_exhaustive_runs=0,eye_key_fits=0,eye_keys_emitted=0,readable_eye_text=False,request_draft=False,
        request_reason='No pilot or fresh gate pass, so no Eye run or long-job request is authorized or required. This is the task-prescribed early completion, not an unimplemented recovery stage.'))
    write(R/'FRESHNESS_LIMITS1058.json',dict(records=audit['records'],unique_blobs=audit['unique_blobs'],
        direct_coverage=audit['direct_coverage'],missing_direct_metadata=audit['missing_direct_metadata'],
        source_use=0,public_source_downloads=0,natural_plants=0,
        qualification='Inherited reservation unions are conservative, not proof of complete direct metadata coverage. No independent1009/1056manifest was found; protected1015/1045/1050 and excluded1047 were not opened.1052book records, including unused/retired reservations, were included through public metadata. No reserved book was fetched or used, so none receives fresh-pilot/gate credit.'))
    files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        if p.name=='eye_structure_packet.json':
            files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=PACKET_SHA,hash_source='Inherited authenticated Stage1 packet; not reopened for manifest.'))
        else:files.append(pin(p))
    write(R/'GENERATED_MANIFEST1058.json',dict(files=files,bulk_ignored=True,
        regenerate=['Set PYTHONDONTWRITEBYTECODE=1; use /Users/vycdev/eyeloop/venv/bin/python.',
                    'na1058_stage0.py audits current permitted metadata; committed inventory hashes bind this historical audit.',
                    'na1058_build_controls.py rebuilds the owned helpers and synthetic group controls.',
                    'na1058_invariants.py is a single-use historical command, not permission to repeat Eye access; use retained MAPS1058.json and na1058_recount.py for ordinary reproduction.',
                    'na1058_recount.py independently checks all saved invariant numbers and proof witnesses.'],
        dependencies='Python3 standard library; Apple clang++ C++17. No installation, network research fetch or external package.',
        seeds='1058000000 for group controls;1058100000..1058100003 for matched nulls. Natural-source seeds unused.'))
    raw=inv['raw'];pair=recount['affine_pair_witness'];geo=recount['merged_coordinate_geometry']
    model_rows=[]
    for row in selection['models']:
        reason='Affine agreement/short-word obstruction' if row['predicate']=='affine_refuted' else 'Fixed point30 plus open path49→4→23' if row['model']=='DTRI' else '81-label component exceeds maximum orbit42' if row['model']=='S3C7C41' else '81-label component exceeds maximum orbit78'
        model_rows.append(f"|{row['model']}|{reason}|4/4 refuted|SCREEN_OUT|")
    map_rows=[]
    names=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
    for i,h in enumerate(read(R/'MAPS1058.json')):
        z=raw['maps'][i]
        map_rows.append(f"|{i}|{names[h['i']]}→{names[h['j']]}|{h['s']}:{h['t']}→{h['u']}:{h['v']}|{len(h['arrows'])}|{','.join(map(str,z['fixed'])) or 'none'}|{','.join(str(len(c)) for c in z['closed_cycles']) or 'none'}|{max((len(p)-1 for p in z['open_paths']),default=0)}|")
    elapsed=t['awake_seconds']/60
    text=f'''# Nonabelian successors — step1058, lane2

No readable Eye text appeared. **NO_QUALIFIER: all seven frozen machines fail exact group-action invariants under every output labelling, conditional on every frozen detected passage being an equal-plaintext copy with equal entering source context.** Six complete finite recipes are scoped NEW against the reviewed ledger; DTRI is an explicit extension. No new abstract group is claimed. There are no recovery pilots, owner gates, exhaustive Eye searches, emitted Eye keys or long-job request. The prescribed Stage1 early exit completes this task.

Start **2026-11-05T07:14:44Z**; report snapshot **{t['utc']}**, **{elapsed:.3f} minutes**. Every elapsed second is conservatively charged as machine time; BUDGET1058 adds a three-minute final Git allowance. One serial numerical worker, one thread, at most one synchronous numerical child; no subagents. The200-minute machine allowance,20-minute reserved closeout and3.5-hour awake cap remain binding. Stage0 completed at{stage0['awake_seconds']:.3f}seconds, **{stage0['awake_seconds']-900:.3f}seconds late** for its15-minute milestone; this is disclosed, not credited as on time. Stage1 completed at1313.756seconds, within its one-hour deadline. No remaining admitted scientific stage was blocked by data, an unbuilt helper or the time cap.

## Pins, reservations and freeze

[PINS1058](../results/nonabelian_1058_20261105/PINS1058.json) binds1054 model/encrypter, forward-chart census, finalizer, gate/null scripts and compact receipts, the959 framing verifier and byte-pinned core751. The933/959 canonical packet is **{PACKET_SHA}**. It was regenerated from the exact public `data/derived/messages.json` source after both canonical generated959 files were absent; raw SHA was checked and the normalized bytes match the pinned packet exactly. This was one Stage1 source read, ciphertext structure only. No previous1054 Eye search was rerun.1054 used no readability judge; no new judge/card was introduced because no candidate reached recovery.

The source audit reads **{audit['records']} permitted committed metadata records /{audit['unique_blobs']} unique blobs**, covering{len(audit['direct_coverage'])}/53 steps directly, across available clone HEADs and lane1/lane2 origin/main.1004 and1006–1057 are the declared range.1052’s eight public book records, including unused/retired reservations, are included. No protected alias is followed. Direct metadata is missing for **{', '.join(map(str,audit['missing_direct_metadata']))}**; inherited unions are conservative and do not certify complete direct coverage. No independent1009/1056 manifest was found. The protected/excluded steps are covered only by inherited public unions, never their trees or processes. Eight IDs were reserved and pushed before any synthetic group-control fixture; **zero books were fetched or planted**. See [reservations](../results/nonabelian_1058_20261105/RESERVATIONS1058.json) and [limits](../results/nonabelian_1058_20261105/FRESHNESS_LIMITS1058.json).

[MACHINES1058](../results/nonabelian_1058_20261105/MACHINES1058.json) and [NOVELTY1058](../results/nonabelian_1058_20261105/NOVELTY1058.json) distinguish new finite recipes from old affine, dihedral, context-atlas and regular-block primitives. The four required new recipes are AQ82, AT82, ABIT82 and AQ41; S3C7C41 and W13C5 are additional scoped new recipes. The original screen freeze is preserved. A C++17 `apply`/`std::apply` name collision prevented the first native build, before any group-control or target measurement. Renaming the helper, with unchanged composition/predicates, is recorded in PREFLIGHT_CORRECTION1058. The corrected [V2 freeze](../results/nonabelian_1058_20261105/SCREEN_FREEZE1058_V2.json) was pushed before the controlled code ran on the Eye structure.

During provenance inspection before this freeze, an initial filename discovery was broader than the exact-path rule, and the first80 lines of historical MAPS.json displayed part of map0. No protected content was opened or hashed; no new statistic or framed packet was read at that point. Prior reports already expose all18 maps. The freeze is prospective for code, proposals and measurement, **not a claim of unseen Eye structure**. Two own metadata-audit sessions were interrupted to replace per-blob Git calls and repeated regex filtering with batched reads and precompiled filters; no plants existed. A concurrent edit of the owned reset code initially left an unstaged change during rebase; committing that own file and rebasing delivered reservations before controls. These operational corrections changed no target result.

## Machines and the copied-span implication

All models use A27 ranks0..26, canonical labels0..82, fixed readers `floor(83*a/27)`, previous-source context b initially0 and paid keys **k=1..82,u/v=0..81,q=0..82**. Their nominal full domain is **45,763,544 tuples,25.447695 bits** each; the universal no-double legality restriction can only reduce it. No free naming table, hidden random deck or supplied key part exists. State g emits `g(r_a)`, then right-composes the fixed keyed permutation U(a,b). Every body resets. A key is legal only if U(a,b)(r_c) differs from r_a for every a,b,c; injective readers give local decoding, and this condition proves no adjacent doubles.

AQ82 uses affine multiplier γ^[u(a+1)+v*b²] and QROW shift row u*b+v*b². AT82 uses triangular b(b+1)/2 in multiplier and row. ABIT82 uses the parity of b to select multiplier exponent u versus v and the other coefficient’s row. AQ41 doubles AQ82’s exponent, restricting multipliers to order41. DTRI uses sign(−1)^(a+b+u) with a triangular shift row. S3C7C41 uses canonical regularS3 actions on seven blocks of six and an independent41-cycle (orbits42+41). W13C5 uses one context-selected regularS3 block,13-block rotation and an independent5-cycle (orbits78+5). Exact shifts, reset maps and every finite parameter range are in `na1058_models.py`.

For any equal source/context continuation, both states right-compose the same U. Thus **σ=g_right g_left⁻¹ is constant** throughout the copied span and maps each output to its partner. It belongs to the indicated group; noncommuting σ values are allowed. This proof predicts partial group elements only for genuine copies, **not every accidental equality-pattern isomorph**. Consequently all closure claims below retain the frozen all-passages-copy assumption. No plaintext equivalence class or recovery credit is inferred from ciphertext-pattern equality.

## Exact labelling-invariant results

The pinned core751 detector yields **18 partial bijections**. Raw coordinate closure count is **69**:10 at depth2,33 at depth3,26 at depth4. Same-pair/same-offset interval merging yields **12 windows and7 coordinate closures**:4 triangles and3 four-cycles, matching767’s receipt. However, the three overlapping groups (maps8/9,10/11/12/13,14/15/16) have inconsistent arrow unions. They are **not12 valid merged partial permutations**; no conflicting arrow is overwritten to manufacture a group claim. Therefore merged group-word and label-algebra tests are unavailable, while their geometry is fully recounted.

Historical C5 extras-dependent noncommutation is **119/173 defined comparisons**. Including named-only pairs gives **128/182**, reported separately. The arrow union has components **81+1+1**, with isolated labels28 and35. All83 labels occur in the1027-character framed packet; **zero adjacent doubles**. A closure walk, a permutation’s closed cycle and a fixed point are distinct quantities.

|Machine|Invariant refutation under any labelling|Matched nulls|Verdict|
|---|---|---|---|
{chr(10).join(model_rows)}

**Affine proof.** The frozen native search finds2,604 words through length4 with at least two fixed labels and a moved label, plus18 generator-pair commutators with fixed and moved labels. It visits36/1,296/46,440/938,232 prefixes, pruning only domains smaller than3 for the ordinary test. An affine permutation fixing two distinct field points is identity. Moreover every affine commutator is a translation; a translation with any fixed point is identity. Both are exact obstructions under a common arbitrary conjugacy.

One frozen word, encoded [0,1,20,27] with generator2i=map i and2i+1=its inverse, fixes labels3,33,43,49,59,60,67 but sends56→23. The commutator [17,19,16,18] fixes17,63,79 and sends73→14. Independent replay verifies every arrow. A shorter post-measurement rendering uses maps **8 and9**: both send **3→22 and4→37**, but map8 sends **42→54**, while map9 sends **42→82**. Two affine permutations agreeing on two inputs must agree everywhere, since the difference is an affine polynomial with two roots. All three equalities/inequalities survive arbitrary relabelling. This is a deductive certificate, not a selected p-value.

**Dihedral proof.** Map0 fixes30 and has49→4→23. A nonidentity rotation on83 points fixes nothing; a reflection squares to identity, so49→4 would force4→49. Identity cannot move49. This refutes all conjugate D83 actions before the larger affine certificate is needed.

**Orbit proof.** Every arrow joins labels in one group orbit. The81-label connected component cannot fit in an action with maximum orbit42 or78. This argument permits arbitrary labelling and arbitrary legal keyed updates in those fixed action groups.

|Map index|Bodies|Zero-based half-open intervals|Domain|Fixed labels|Closed cycle lengths|Longest open path, arrows|
|---|---|---|---|---|---|---|
{chr(10).join(map_rows)}

Full arrows, per-map paths/cycles and closure witnesses are in [MAPS1058](../results/nonabelian_1058_20261105/MAPS1058.json) and [INVARIANTS1058](../results/nonabelian_1058_20261105/INVARIANTS1058.json). This settles simultaneous completion into the proposed groups under the all-copy assumption; it does **not** exclude affine/dihedral machines that generate some detected passages accidentally, with changed context, or with restarts. The inconsistent overlapping unions make that qualification material even for larger permutation groups.

## Controls, null interpretation and prescribed early exit

[Invariant controls](../results/nonabelian_1058_20261105/INVARIANT_CONTROLS1058.json):12 reduced sets at degrees5/7/11 plus4 degree83 sets, four partial affine maps per set under random global labelling. **0/16 false refutations**. Three sensitive negative controls are caught: a two-fixed/moved map, a nontranslation commutator and a broken reflection path. These validate the structural screen; they are not the Stage2 complete recovery-finalizer census or supplied-key plaintext controls.

The unchanged1030/947/759 null kernel protects **every core751 span and border**, all opening/fork cells and all first49 E1/W1 cells; it preserves exact per-body histograms, all83 labels and zero doubles. Four seeds1058100000..3 change **453/456/458/467 cells**, pass the>=30 total and>=10% free-change requirements, and each independently redetects18 passages. The frozen maps are transported by **one common label permutation**. All four are refuted for every proposed group. Null construction is feasibility-conditioned, without a mixing or exchangeability theorem.

There is an algebraic limit to the requested admission rule: if every protected passage map is conjugated by the same π, a labelling-invariant group-realisation predicate has exactly the same answer on parent and null. Hence a future parent that passed this purely structural predicate would make all these nulls pass too, triggering the task’s **uninformative** clause. This experiment has no Eye/null contrast or new significance claim. Informative recovery/null comparisons would require an additional frozen, powered observable; they cannot be obtained from this invariant alone.

**Kept0/7.** Stage2 recovery controls0, Stage3 pilot plants/nulls0/0, Stage4 fresh owner-gate plants/nulls0/0, Stage5 exhaustive Eye runs0, legal Eye keys emitted0 and readable outputs0. These are prescribed **SKIPPED_NO_QUALIFIER**, not failed recoveries, legal-key exhaustion or incomplete implementation. No REQUEST_DRAFT1058 is appropriate. The98% plus proven-equivalence owner gate remains unchanged and unused.

## Independent recount, budget and preservation

[RECOUNT1058](../results/nonabelian_1058_20261105/RECOUNT1058.json) uses a second implementation: graph BFS, weak-component path classification, all-root cycle enumeration deduplicated by rotation/reversal, scalar partial compositions and label-by-label certificate replay. It agrees on parent and four nulls, per-map fixed points/paths/cycles, all noncommutation counts and69 raw closures. Its separate interval-component merge verifies12 windows,7 coordinate closures and3 inconsistent unions. A dynamic counter of identical partial actions independently reproduces all native short-word counts; state counts by depth are36/1,047/20,920/122,084. Every emitted recovery witness is recounted: **0 emitted /0 re-encryptions required**. Cached Stage1 packet/nulls verify lengths, labels, zero doubles and every null transport; the original Eye source is never reopened.

All historical scientific source pins remain preserved. No private fixture or scratch search, historical Eye answer, protected job content/process, other-clone write, game/save/Steam/login, package/global installation, contact/external research post, other-process intervention, system/power setting or event-log access occurred. Public corpus downloads0. Git delivery is the explicitly requested repository push. Shared IDEAS/README/AGENTS/research-map files and other pending files are not edited by this lane. Task-local bulk/caches/binaries are ignored and bound by GENERATED_MANIFEST1058; compiler temporary storage is repository-local.

The delivery checks run AST parsing on owned Python scripts, independent recount, frozen-source hashes, whitespace and `scripts/check_artifact_budget.py` on staged changes. No research-map build is run; lane1 owns it. Closeout budget and checks receipts record the final snapshot plus the conservative Git reserve. No cipher SIGNAL, Tier2 promotion or fresh recovery authorization follows.

NEXT: Build synthetic provenance controls for a group-invariant screen that allows accidental and restarted isomorphs, before another small-group recovery campaign.
'''
    (ROOT/'notes/NONABELIAN_20261105.md').write_text(text)
    pending='''# Step1058 — lane2 Tier1 handoff

Seven finite nonabelian machines were frozen, including six new complete recipes, and all fail exact group-action tests under every labelling if all18 detected passages are assumed to be equal-context plaintext copies. No readable Eye text appeared; four matched structural nulls fail identically, so no recovery pilot, owner gate or exhaustive Eye search was started.

|Tier1 ID|Hypothesis/test|Result and scope|Receipt|
|---|---|---|---|
|1058-AQ82/AT82/ABIT82/AQ41|Affine context-row and bit-selected machines can realise all frozen passage maps under some labelling.|SCREEN_OUT: maps8/9 agree3→22 and4→37 but disagree42→54/82;2,604 short words fix>=2 and move another;18 commutators fix and move. Exact conditional group-completion obstruction, not a source-free cipher exclusion.|notes/NONABELIAN_20261105.md; RECOUNT1058|
|1058-DTRI|A small triangular dihedral row repairs commuting translation transport.|SCREEN_OUT: map0 fixes30 and contains49→4→23, impossible for identity,83-rotation or reflection. Explicit extension, no new group credit.|INVARIANTS1058; MACHINES1058|
|1058-S3C7C41/W13C5|Finite-key regularS3/block actions on42+41 or78+5 support the map.|SCREEN_OUT:81-label arrow-union component exceeds maximum orbit42/78 under every conjugacy. Both complete recipes scoped new; primitives inherited.|RECOUNT1058|
|1058-map/null|Merged closure geometry and group compatibility must remain separate; an invariant screen needs an informative comparator.|18raw maps/69closures;12merged coordinate windows/7closures but3inconsistent arrow unions. Legacy NC119/173; all-pair128/182; components81+1+1;0doubles. All4 common-conjugation nulls refuted identically; any invariant-only parent pass would force all-null pass, hence uninformative.|NULL_SCREEN1058; RECOUNT1058|
|1058-control/closeout|Independently verify the structural stop before recovery.|16affine positive sets,0false refutations;3negative controls caught; independent recount/word counts PASS. Kept0/7; recovery controls/pilot/gate/Eye searches0; emitted keys0/readable0; NO_QUALIFIER. Stage0 milestone late64.581s; prefreeze historical-map exposure and pretarget build/audit repairs disclosed.|STAGE_STATUS1058; DELIVERY_CHECKS1058|

The closure is conditional on every detected passage being a genuine equal-context plaintext copy; accidental or restarted isomorphs remain open. Full report: notes/NONABELIAN_20261105.md; compact receipts: results/nonabelian_1058_20261105/.

NEXT: Build synthetic provenance controls for a group-invariant screen that allows accidental and restarted isomorphs, before another small-group recovery campaign.
'''
    (ROOT/'notes/pending/step1058_IDEAS_ROWS.md').write_text(pending)
    syntax=[]
    for p in sorted((ROOT/'scripts').glob('na1058_*.py')):
        ast.parse(p.read_text(),filename=str(p));syntax.append(pin(p))
    preserved=[]
    for p in read(R/'PINS1058.json')['files']:
        if p['path'].startswith('scripts/'):
            assert sha(ROOT/p['path'])==p['sha256'];preserved.append(p)
    for p in read(R/'SCREEN_FREEZE1058_V2.json')['code']:
        assert sha(ROOT/p['path'])==p['sha256']
    write(R/'DELIVERY_CHECKS1058.json',dict(status='PASS',syntax=syntax,preserved_scientific_sources=preserved,
        independent_recount=pin(R/'RECOUNT1058.json'),frozen_target_code_unchanged=True,
        recovery_witnesses=0,shared_files_edited=False,research_map_build_run=False,
        note='Staged artifact-budget and whitespace commands are enforced by checkpoint after this receipt is staged.'))
    end=clock('closeout_ready_to_commit',status='NO_QUALIFIER')
    write(R/'BUDGET1058.json',dict(start_utc=START.isoformat(),snapshot=end,
        numerical_workers_max_used=1,threads_per_worker=1,subagents=0,
        conservative_machine_seconds=end['awake_seconds'],final_git_reserve_seconds=180,
        charged_with_git_reserve_seconds=end['awake_seconds']+180,machine_cap_seconds=12000,
        awake_cap_seconds=12600,closeout_reserve_seconds=1200,
        stage0_milestone_missed_seconds=stage0['awake_seconds']-900,
        numerical_helpers_remaining=0,clock_basis='All UTC elapsed charged as awake/machine; owner describes never-sleeping Mac. No power/event logs.'))
    checkpoint('close NO_QUALIFIER with independent proofs and lane1 handoff')
if __name__=='__main__':main()
