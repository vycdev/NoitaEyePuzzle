"""Compact EDITCELLS receipts and explicitly authorized solver hand-off notes."""
from ec1267_common import *

def run():
    clock('closeout_before');handoff=read(R/'HANDOFF.json')['rows'];a,b=handoff
    placement=read(R/'PLACEMENT.json');pilot=read(R/'PLACEMENT_PILOT.json');resume=read(R/'RESUME_TEST.json')
    assert read(R/'REPLAY.json')['all_passed'] and resume['all_passed']
    # Compact the combined optimal-set list without dropping a single branch.
    machine=read(R/'REPAIRED_CONTRACT.json')
    (R/'REPAIRED_CONTRACT.json').write_text(json.dumps(machine,separators=(',',':'),sort_keys=True)+'\n')
    endpowers=[]
    for layout in pilot['layouts']:
        p=next(v for v in layout['metrics'] if v['metric']=='end_share')
        endpowers.append(dict(tag=layout['tag'],languages=p['languages']))
    summary=dict(answer='Exact minima for the fixed-background 1251 necessary closure model, not recovered text or full-key existence.',minima=handoff,
                 placement=dict(status='UNPOWERED_BOTH_LAYOUTS',pilot_packets=len(pilot['rows']),main_packets=0,p=None,end_share_power=endpowers),
                 longjob=dict(name='editcells_1267',requested_after_push=True,max_hours=24,workers_limit=2,workers_used=1,resume_test=resume),
                 readable_text=False,Eye_decoder_run=False,Eye_key_fit=False,recovery_gate_credit=0)
    dump('SUMMARY',summary)
    text=f'''# EDITCELLS — step1267, lane3

**The exact necessary-closure minima are S3: 2 physical edit cells; U: 3.**
S3 has **940 optimal pairs, completely enumerated**. U enumeration is
**CAPPED at 5,000 triples**; its minimum 3 is proved, its full optimum list is not.
No readable Eye text appeared; no Eye decoder or puzzle-key fit ran.

| Fixed-background copy hypothesis | S3 | U |
|---|---:|---:|
| Candidate windows |18|29|
| Minimum edits; lower UNSAT bound |2;1|3;2|
| Selected edit cells `(body,pos)` |{a['best_edits']}|{b['best_edits']}|
| Independent copy equalities kept / full |{a['repaired_counts']['independent_copy_equalities']}/252|{b['repaired_counts']['independent_copy_equalities']}/349|
| Whole-window backbone equalities |{a['backbone_counts']['independent_copy_equalities']} (12 windows)|{b['backbone_counts']['independent_copy_equalities']} ({b['backbone_windows']} windows)|
| Raw window-cell equalities kept / full |{a['repaired_counts']['window_cell_equalities']}/515|{b['repaired_counts']['window_cell_equalities']}/802|

Coordinates are zero-based, header stripped; bodies 6/7/8 are E4/W4/E5.
The pinned U is the 29-window union, not the 25-window discovery subset. The
252/349 counts are source-equality **rank increments over fixed background**,
not raw window offsets. Every S3 optimum keeps 250 and touches exactly two
of bodies 6–8; this is conditional geometry, not recovered changed letters.
The selected S3 branch maximizes retained rank, then pairs, raw window cells,
then lexicographic order. U uses that preference within its capped list only.

All candidate-window endpoints are optimization variables. An edited cell
removes every incident candidate equality, then every source equivalence,
implied run and aligned-state chart composition is rebuilt jointly. Background
opening/mask equalities remain fixed, even at selected cells. Each conflicting
primitive support is rebuilt before its physical-endpoint clause is posted.
The original 1251 checker and an independent flood-fill closure reproduce both
old 1257 witnesses with zero colliding rows. Six known-answer tiny contracts
match brute force including every optimum; 10 exact-copy C0nd plants have
minimum 0, and 10 shared-overlap 1–4-edit plants admit the planted optimum.
All 20 full-size controls are independently physically replayed (20,540 letters).
Negative supports replay independently; a second cardinality encoding and
one-worker CP-SAT confirm the lower bounds. [Proofs and full branches](../results/editcells_1267_20261110/REPAIRED_CONTRACT.json),
[model scope](../results/editcells_1267_20261110/LAW.md).

**Placement is unpowered; p is not computed.** Before location controls the
six statistics, tie policy and 20-per-arm-per-language pilot were frozen:
end proximity, distinct bodies, absolute offset spread, all in bodies 6–8, shared-opening
distance and same-offset concentration. Controls use two fresh-downloaded
public EN/FI plays, the same geometry and C0nd keys, with the Eye minimum count
of uniformly drawn eligible or boundary-trim edits. Fixed-background endpoints
are excluded from physical control mutations; no detection resampling occurs.
All 160 pilot optimizations finish exactly, but no statistic classifies at least
8/10 heldout packets in each arm and language in either layout. Therefore the
500-per-arm main is stopped by its power rule; no Bonferroni placement or claim
of random/concentrated actual blanks follows. [Frozen plan](../results/editcells_1267_20261110/PLACEMENT_PLAN.json),
[pilot counts](../results/editcells_1267_20261110/PLACEMENT_PILOT.json).

The machine hand-off lists every S3 optimum, the capped U list, and a full
jointly checked branch per layout: explicit runs, implied runs, partial maps,
fixed background and retained equalities. These are **necessary-only source
hypotheses**. Choose one branch; never combine their punctures, assume commuting
maps, authenticate a literal copy, or infer a complete legal key from survival.
The original 98% plus proven-equivalence recovery gate is unchanged and earns 0 credit.

A 24-hour, at-most-2-worker long-job request follows commit/push to finish U
enumeration; the program actually uses one worker. An own-child interruption
test preserves 5,000→{resume['first_checkpoint_sets']}→{resume['after_resume_sets']} completed sets across restart,
without duplicates, with atomic checkpoint/progress files. The extra test sets
stay ignored and are not silently substituted for the frozen 5,000-set hand-off.
Start 2026-11-10T17:56:52Z; all elapsed UTC charged against the 3-hour awake cap.
Owned bulk/cache stays local; historical pins and other-lane files are preserved.
[Reproduction](../results/editcells_1267_20261110/REPRODUCE.md).

NEXT: Add the 940 guarded S3 repair branches to a fresh synthetic solver benchmark and measure recovery gain.
'''
    (ROOT/'notes/EDITCELLS_20261110.md').write_text(text)
    pending=f'''The fixed-background copy constraints require exactly two physical edits for S3 and three for U; all 940 S3 optima retain 250/252 independent copy equalities, versus 228 for the 12-window backbone. U enumeration is capped at 5,000, both placement pilots fail power (no p-value), and a tested 24-hour resumable U enumeration is requested after push; no readable text or Eye decoding occurred.

| Step | Tier | Idea / question | Outcome | Evidence |
|---|---|---|---|---|
|1267|1|EDITCELLS: minimum shared physical edit cells under full1251 closure|S3 exact2,940 complete optima; U exact3,enumeration CAPPED5,000; repaired rank250/252 and{b['repaired_counts']['independent_copy_equalities']}/349 versus backbones228/{b['backbone_counts']['independent_copy_equalities']}|notes/EDITCELLS_20261110.md; results/editcells_1267_20261110/REPAIRED_CONTRACT.json|
|1267|1|Uniform-edit versus boundary-trim placement resolution|UNPOWERED:160 exact pilot packets, neither layout passes 8/10 each arm/language; main 0,p N/A; no new cipher SIGNAL or gate credit|results/editcells_1267_20261110/PLACEMENT_PILOT.json|
|1267|1|Resumable U optimum enumeration|Own-child checkpoint/kill/resume passes5,000→{resume['first_checkpoint_sets']}→{resume['after_resume_sets']},0 duplicates; request editcells_1267,24h,2-worker limit (one used)|results/editcells_1267_20261110/RESUME_TEST.json; scripts/ec1267_longjob.py|
'''
    (ROOT/'notes/pending/step1267_IDEAS_ROWS.md').write_text(pending)
    facts=ROOT/'notes/EYE_FACTS.md';old=facts.read_text();marker='## Constraints for the solver lanes'
    if '**Hard conditional consequence — EDITCELLS1267:**' not in old:
        numbers=[int(v) for v in re.findall(r'^(\d+)\. ',old,re.M)];number=max(numbers)+1
        fact=f'''{number}. **Hard conditional consequence — EDITCELLS1267:** with 1251's fixed background and all stable candidate windows, the exact minimum number of physical-cell punctures needed by 1251 necessary source/chart closure is **S3=2; U=3**, with independently replayed UNSAT at 1/2. All 940 S3 optima are enumerated; all lie in bodies 6–8 and retain 250/252 independent copy equalities, versus 228 for the 12-window backbone. Selected S3 cells are {a['best_edits']}; selected U cells are {b['best_edits']}, retaining{b['repaired_counts']['independent_copy_equalities']}/349 versus{b['backbone_counts']['independent_copy_equalities']} for its 16-window backbone. U enumeration is **CAPPED at 5,000**, not a complete optimum/domain claim. These are physical endpoints shared across windows, not 1257 window-cell units. Survival is necessary only; no complete legal key or actual changed letter is certified. [Report](EDITCELLS_20261110.md), [joint repaired contracts and alternatives](../results/editcells_1267_20261110/REPAIRED_CONTRACT.json), [proof replay](../results/editcells_1267_20261110/REPLAY.json).

**Controlled measurement — EDITCELLS1267:** the frozen uniform-cell versus boundary-trim pilot comprises 160 C0nd EN/FI packets over the same copy geometry, with exact fitted minima and fixed-background-safe physical edits. None of six statistics passes 8/10 heldout packets in both arms/languages in either layout. Placement is **UNPOWERED**, main 0 and p N/A; neither random placement nor special concentration of actual blanks is established. The deterministic last-group property of S3 optima is not an independent statistical signal. A tested 24-hour resumable U enumeration is requested after push. No readable Eye text, decoder, key fit or recovery-gate credit. [Frozen plan](../results/editcells_1267_20261110/PLACEMENT_PLAN.json), [pilot](../results/editcells_1267_20261110/PLACEMENT_PILOT.json).

'''
        assert old.count(marker)==1
        old=old.replace(marker,fact+marker,1)
        constraint='\n\n- **EDITCELLS1267, necessary-only source branches:** replace the 12-window S3 backbone with ONE jointly rebuilt two-cell branch from the 940 certified alternatives when testing this source hypothesis; the selected branch keeps 250/252 independent equalities. U needs at least 3 physical punctures; its 5,000 saved triples are a CAPPED list. Load explicit source equalities/runs/maps from REPAIRED_CONTRACT, keep background fixed, and rebuild full closure. Do not combine alternative punctures, infer plaintext letters or a key, impose commuting maps, or use the unpowered placement pilot as a hard cut.\n'
        old=old.replace(marker,marker+constraint,1);facts.write_text(old)
    pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ec1267_*'))]
    dump('FINAL_CODE_PINS',dict(pins=pins))
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():
            data=p.read_bytes();manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    dump('BULK_MANIFEST',dict(files=manifest,bytes=sum(v['bytes'] for v in manifest),regeneration='See REPRODUCE.md; seeds and exact scripts are committed. Dynamic libraries and public prose stay ignored.'))
    clock('closeout_complete',bulk_bytes=sum(v['bytes'] for v in manifest))
if __name__=='__main__':run()
