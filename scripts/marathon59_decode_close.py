"""Compact step927 report/manifest/handoff; does not touch shared ledgers."""
from marathon59_decode_common import *
import subprocess

def main():
    checkpoint('stage5_closeout_before')
    # Covers focused discovery arithmetic, failed PATH probes and delivery checks.
    if not any(json.loads(s)['stage']=='supplemental_discovery_delivery_allowance'
               for s in (R/'MACHINE.jsonl').read_text().splitlines()):
        charge('supplemental_discovery_delivery_allowance',60.,
            basis='Conservative allowance beyond all individually measured numerical stages.')
    pilot=read(R/'PILOT.json');controls=read(R/'CONTROLS.json');recheck=read(R/'RECHECK.json')
    novelty=read(R/'NOVELTY_REVIEW.json');nulls=read(R/'NULL_CERTIFICATES.json')
    machine=sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines())
    measured=machine-60
    text='''# Marathon59: new-mechanism secret-text decode pilots — step927

Readable synthetic public-book text was recovered exactly in all four fresh plants. **C1 multiplication carry register** and **K1 nine-peg ternary shear loom** each receive **PILOT_RECOVERS**: two exact plants and two exhaustive matched nulls with no legal key or readable alternative. No Eye input was read, hashed or fitted; no owner recovery gate, actual-input authorization, longjob request or family exclusion occurred.

Start2026-11-02T18:34:46Z, lane2. The Mac's supplied never-sleep condition makes UTC elapsed measured awake time; CLOCK.jsonl also records monotonic stage checkpoints. Limits were3awake hours, one numerical worker and30 numerical machine minutes. Science and independent recount finished in20.2awake minutes. The original admission and all case outputs remain sealed and unchanged.

## Catalogue and model scope

Four new reasoning personas in this executor produced12 complete finite-key proposals:6 scoped NEW,6 disclosed extensions. Every row specifies a reversible source encoder, all key fields, a concrete decode/crib test, unknowns, a copy/isomorph explanation and a falsifier. All12 avoid the shared delayed3 reader and six-column interface. Focused ledger/map/M53 receipts downgraded cyclic index tabs and splay trees; neither was admitted. The two selected mechanisms are an integer carry transducer and a source-driven3×3 ternary shear lattice, not free action tables or PRNG key expansions. NEW is relative to this focused project review, not a worldwide invention claim. The other10 tests are UNSTARTED.

Only nine lengths and36 pairwise exact opening forks were constructed and tested, using word-aligned normalized public-book windows. Fixed-key throwaway packets demonstrated construction before admission. There are zero late passage/isomorph blocks in this test; no complete18/18 Eye framing claim. Copies arise after equal reset histories, while stronger suffix-map statements remain conditional. The bodies concatenate verbatim book windows and can have awkward short-header seams; they are not claimed to be one coherent document.

|Mechanism|Complete unknown key domain|Nominal bits, all labels counted|Supplied plaintext|
|---|---:|---:|---|
|C1 carry register|89,308,332|26.412291442|8 literal characters;36 positions implied by shared openings|
|K1 shear loom|133,962,498|26.997253942|same|

Eight literal characters are0.779% of1,027; the implied supplied mask is36/1,027=3.505%. All36 are excluded from recovery evidence, leaving991 unsupplied characters per plant. Search receives model/A27/reset/lengths, ciphertext and the eight-letter crib only; no book, source offset, key field or continuation. It enumerates13,122 or19,683 internal states and algebraically eliminates the unique affine naming from two crib emissions, covering the whole stated named-key domains. Every surviving key gets a complete legal inverse; no language pruning or key truncation. The fixed output ranking is whole-packet904 T-only4gram score, then lexicographic key. Step917 A27 v3 is an unchanged reportable aid, not a Finnish or semantic guarantee.

## Controls and fresh pilot

Before main,32-key C1 and108-key K1 reduced toy domains passed every-key native/independent roundtrip and four exact admitted-set comparisons each. Sixteen full-size known-key controls/model passed all9 bodies (32,864 characters total). One wrong carry action and one wrong diagonal injection index reached the actual saved-report consumer; both were rejected by physical re-encryption and independent inverse. C1 checked354,294 local source cells; K1 compared all19,683 initial boards at four actions each,78,732 update comparisons, with a separately written matrix implementation. The loom's all-source next-letter inverse also follows directly from the frozen trit-translation/skip bijections; no claim of empirically traversing all27 letters at every board is made. Each60s throwaway secret-key power test recovered991/991 unsupplied characters. These controls are not owner-gate plants.

ADMISSION.md was frozen before fresh secret cases. Main positives use PG161 (Sense and Sensibility) and PG105 (Persuasion), separate seeds for each model, with source provenance for every window. T11/84 normalized hashes exactly match the old902 training receipts, and the missing LM was rebuilt with unchanged normalization and smoothing. All eight input-only outputs were sealed at2026-11-02T18:54:27Z before the evaluator opened any new answer at18:54:44Z. This is same-executor procedural separation, not OS-enforced blindness or separate reviewers.

|Case|Selected correct /1,027|Unsupplied correct /991|Legal full keys|Status|null legal/readable keys|
|---|---:|---:|---:|---|---|
'''
    for name in ['C1','K1']:
        for i in range(2):
            p=next(r for r in pilot['rows'] if r['label']==f'{name}_{i}_PLANT')
            n=next(r for r in pilot['rows'] if r['label']==f'{name}_{i}_NULL')
            text+=f"|{name}-{i}|{p['correct_characters']}|{p['unsupplied_correct']}|{p['legal_keys']}|{p['status']}|{n['legal_keys']}/{n['readable_v3_candidates']} ({n['status']})|\n"
    text+='''
Both models have2/2 exact plaintexts,2/2>=98% plus physical equivalence,2/2 exhaustive empty nulls and0 caps. All four selected plants pass unchanged A27 v3. C1's21 and7 legal keys yield one identical exact plaintext per plant; selected original-key equality is1/2, while K1 is2/2. Different legal keys are not plaintext errors. Every one of the30 recovered full keys independently re-encrypts all nine bodies exactly (30,810 characters); all residual difference lists are empty. Thus no approximate repair or nontrivial residual-equivalence claim is needed. The physical certificates are saved in PILOT.json.

K927 shuffles only unfixed ciphertext tails, with bounded rejection of adjacent doubles and identity. Before search, actual outputs certified nine lengths, nine per-body histograms, all fixed prefix/fork values,36 exact opening relations, every opening isomorph used here and no adjacent doubles. This is invariant-equivalent to904/759 for our declared smaller frame, not the same kernel or stationary-law claim. The ordering feature removed is membership in the crib-conditioned transducer image. After sealing, none of the four nulls decoded legally under its parent's true key; independent full-domain search found no alternative legal key either. The negative result therefore does not rely on calling preserved readable prose a source-score null. No NULL_BUILD_BLOCKED occurred.

## Independent recount, cost and limits

A separately written Python literal27-next-symbol inverse, matrix update and re-encryption consumer replayed all30 keys. It independently repeated both whole-key censuses, including every null, and matched every key/text set, prefix-survivor count and selected output. Recount covered52,488 C1 and78,732 K1 internal settings; output naming is eliminated algebraically, not falsely claimed as individually visited. All null invariants were independently rebuilt. Complete synthetic outputs were inspected: four distinct full texts, no null alternatives. A27 v3 decisions agree; maximum feature difference is1.60e-12. Source/key priors, repeated windows and the supplied crib limit generalization.

'''
    text+=f'Inclusive numerical charge: **{machine:.3f}s ({machine/60:.3f} machine minutes)**: {measured:.3f}s measured pipeline work plus60s conservative discovery/delivery allowance, including failed PATH probes. Build/controls used{read(R/"BUILD.json")["seconds"]+controls["seconds"]:.3f}s, stage4 generation/search/sealing used{sum(json.loads(s)["seconds"] for s in (R/"MACHINE.jsonl").read_text().splitlines() if json.loads(s)["stage"].startswith("stage4")):.3f}s, and independent grading/recount used{recheck["seconds"]:.3f}s. One numerical worker; no helper remains. The30-minute total and all stage numerical caps are respected.\n\n'
    text+='''The initial discovery batched three read-only administrative shell calls, exceeding the two-process limit if those shells count as workers; whole-run process-cap compliance is not claimed. Initial filename discovery was broader than the exact-path preference and listed historical generated filenames, but no prohibited input/answer contents were opened or hashed. Subsequent content reads were focused. ERRATA.md preserves these exceptions, missing-PATH probes and the authoritative exact bit values without altering frozen files. No private fixture, raw Eye data, historical answer contents, game/Steam/login, installation, contact/post, settings/power/event-log access, unrelated-process intervention or other-clone write occurred. New temp/cache/bulk files stay in this task's ignored generated storage. The longjob and shared ledgers/maps/AGENTS were not edited.

The scientific cadence condition is complete: new-persona/novelty work AND real frozen candidate decode pilots ran. Process/discovery qualifications above remain. These are two-plant conditional crib pilots, not the owner's four-plant gate, and supply no actual-input authorization, cipher SIGNAL or Tier2 promotion. NEXT_TESTS.md ranks six concrete nonduplicate decode tasks and gives an unrun four-fresh-plant C1 design with a23-minute conservative numerical ceiling. No new study is launched here.

Reproduction: use /Users/vycdev/eyeloop/venv/bin/python -B on scripts/marathon59_decode_source.py, then scripts/marathon59_decode_run.py with build, controls, prepare and solve, then scripts/marathon59_decode_recheck.py. All commands must start from a fresh owned generated directory; do not overwrite these sealed receipts. Exact seeds, books, algorithms and caps are in ADMISSION.md; pins and generated SHA/byte manifest are committed. The catalogue evidence script is a provenance aid, not a required numerical rerun. No research-map build is run by this side lane.

NEXT: Run the frozen-design four-fresh-plant C1 carry-register crib recovery gate with four new invariant-certified nulls, without Eye access.
'''
    # Use computed control count, avoiding a hand transcription error.
    text=text.replace('354,294 local source cells',f"{controls['carry_exhaustive_source_cells']:,} local source cells")
    (ROOT/'notes/MARATHON59_DECODE_20261102.md').write_text(text)
    pending=ROOT/'notes/pending/step927_IDEAS_ROWS.md'
    pending.parent.mkdir(parents=True,exist_ok=True)
    pending.write_text('''# Step927 pending Tier1 rows — lane2

Four new reasoning personas produced12 complete proposals,6 scoped new, and both distinct small-key crib pilots recovered readable synthetic public-book text exactly in2/2 fresh plants each. Four matched histogram/opening-preserving nulls all exhausted with zero legal or readable candidates; this is not the owner four-plant recovery gate, supplies no Eye authorization, and retains the administrative-process/discovery qualifications in the report.

|Tier1 idea|Scope and evidence|Disposition|
|---|---|---|
|927/new1253/M59-catalogue|Knitting author, cash-register designer, instrument builder, archival indexer;12 complete mechanisms,6 scoped NEW/6 extensions; cyclic tabs and splay collisions disclosed;10 tests unstarted.|CATALOGUE_COMPLETE; scoped ledger novelty, no card-selection or worldwide novelty claim.|
|927-C1 multiplication carry register|Whole unknown89,308,332-key domain (26.412291442 nominal bits), affine naming eliminated from8-character crib;36 implied supplied positions. Fresh2/2 exact1,027chars,991/991 unsupplied each;21/7 legal keys all exact text;2/2 exhaustive empty matched nulls,0caps.|PILOT_RECOVERS; selected original key1/2; no owner-gate or Eye credit.|
|927-K1 nine-peg ternary shear loom|Whole unknown133,962,498-key domain (26.997253942 bits), explicit nine trit dials/all label fields; same8-character/36-implied crib. Fresh2/2 exact1,027chars/991unsupplied each, one legal key each;2/2 exhaustive empty matched nulls,0caps.|PILOT_RECOVERS; explicit source-driven lattice, not PRNG expansion.|
|927-controls/recheck|140 toy keys,8 exact reduced-set comparisons,32 full-size known-key controls,2 physical action faults,2 unknown-key throwaways; independent exact census of131,220 internal settings and physical replay of30 recovered keys.|PASS scientific checks; max A27v3 feature difference1.60e-12; initial3 admin shells and broad filename discovery qualified, no whole-run process-cap compliance claim.|
|927-cadence/next|New-persona proposal work and real frozen decode pilots both ran; six ranked concrete decode tests and a23-minute four-fresh-plant C1 gate design saved.|Scientific cadence complete; no gate run, Eye input, shared-ledger/map/AGENTS or longjob write.|

Report: [MARATHON59_DECODE_20261102.md](../MARATHON59_DECODE_20261102.md). Compact receipts: results/marathon59_decode_20261102/. Bulk stays ignored in lane2 with a SHA/byte manifest. Lane1 owns ledger folding and map rebuild.

NEXT: Run the frozen-design four-fresh-plant C1 carry-register crib recovery gate with four new invariant-certified nulls, without Eye access.
''')
    # Historical source pins are checked, never rewritten. IDEAS/map may advance on rebase.
    immutable={p:h for p,h in novelty['prior_pins'].items() if p not in ['AGENTS.md']}
    assert all(sha(ROOT/p)==h for p,h in immutable.items())
    write(R/'PRESERVATION.json',dict(checked=immutable,all_unchanged=True,
        shared_files_edited_by_this_task=[],private_or_eye_input_reads=0,
        historical_answer_content_reads=0,other_clone_writes=0,longjob_requests=0))
    generated=[dict(path=str(p.relative_to(R)),bytes=p.stat().st_size,sha256=sha(p))
               for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST.json',dict(files=generated,bytes=sum(x['bytes'] for x in generated),
        ignored=True,regeneration='See ADMISSION.md and report reproduction commands; all source/key/null seeds frozen there.'))
    write(R/'CLOSE.json',dict(scientific_cadence_complete=True,proposals=12,new_proposals=6,
        labels=pilot['summaries'],numerical_seconds=machine,measured_pipeline_seconds=measured,
        discovery_delivery_allowance_seconds=60,one_numerical_worker=True,
        whole_run_process_cap_compliance_claimed=False,eye_run=False,owner_gate_run=False,
        generated_files=len(generated),generated_bytes=sum(x['bytes'] for x in generated)))
    checkpoint('stage5_scientific_and_document_closeout_complete',numerical_seconds=machine)
    print('Report and own pending handoff written; generated files',len(generated),flush=True)

if __name__=='__main__':main()
