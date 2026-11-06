"""Final administrative freshness, manifest validation and readable report."""
from m95_1137_finish import *
from m95_1137_stage0 import allowed
def freshness():
    res=read(R/'RESERVATIONS1137.json');used=set(res['used_ids']);safe=res['exact_candidate_paths'];assert all(allowed(p) for p in safe)
    rows=[];collisions=[];heads=[];seen=set()
    for lane in range(1,16):
        root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}')
        if not (root/'.git').exists():continue
        head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip();heads.append(dict(lane=lane,head=head))
        raw=subprocess.check_output(['git','cat-file','--batch'],cwd=root,input=''.join(head+':'+p+'\n' for p in safe).encode());pos=0
        for p in safe:
            assert allowed(p)
            end=raw.index(b'\n',pos);header=raw[pos:end];pos=end+1
            if header.endswith(b' missing'):continue
            size=int(header.split()[-1]);blob=raw[pos:pos+size];pos+=size+1;h=hashlib.sha256(blob).hexdigest()
            if h in seen:continue
            seen.add(h);obj=json.loads(blob);primary=set()
            for key in ['reserved_ids','used_ids','source_ids','reserved_or_used_book_ids']:
                primary.update(int(v) for v in obj.get(key,[]) if isinstance(v,(str,int)) and str(v).isdigit())
            rows.append(dict(path=p,sha256=h,bytes=size,lane=lane))
            overlap=sorted(used&primary)
            if overlap:collisions.append(dict(path=p,lane=lane,book_ids=overlap))
    write(R/'FRESHNESS_FINAL1137.json',dict(status='NO_PRIMARY_RESERVATION_COLLISION' if not collisions else 'LATE_METADATA_COLLISION',used_ids=sorted(used),initial=pin(R/'RESERVATIONS1137.json'),unique_blobs=len(rows),heads=heads,collisions=collisions,rows=rows,scope='Read-only exact committed reservation metadata only, including running1135/1136; no scientific results. Prior-union fields are not reclassified as new reservations. Missing/protected descriptor qualifications remain unchanged.'))
    assert not collisions,collisions
def readable_report():
    kills=read(R/'KILL_TABLE1137.json')['rows'];eyes=read(R/'EYE_CENSUS1137.json')['rows'];cores=read(R/'EXACT_CORESCREEN_FINAL1137.json')['rows'];re=read(R/'REENCRYPTION1137.json');elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    table='| Design | First rejection | Fact or certificate |\n|---|---|---|\n'
    for row in kills:
        model=row['design']
        fact=row['fact'] if row['screen']=='1054' else f"0 / 27,224 keys; {next(r['core']['size'] for r in eyes if r['model']==model)}-cell deletion-minimal core"
        table+=f"| {model} | {row['screen']} | {fact} |\n"
    census='| Design | Exact edge-screen survivors | Fresh pilot | Eye legality | Minimal core |\n|---|---:|---|---|---:|\n'
    for row in eyes:
        c=next(c['survivors'] for c in cores if c['model']==row['model'])
        census+=f"| {row['model']} | {c:,} | 2/2 exact; 4/4 nulls empty | DEAD, 0 / 27,224 | {row['core']['size']} cells |\n"
    (ROOT/'notes/MARATHON95_20261106.md').write_text(f'''# Marathon95 — feedback, voices and context readers, step 1137

No readable Eye text appeared. **Twenty-four proposals, including twelve scoped new complete rules, produced seven admitted and powered designs. All seven complete Eye legality censuses were DEAD.** Their independently checked, deletion-minimal cores contain 9–11 cells. No fresh owner gate or selected Eye decode ran because no design was Eye-OPEN.

The conservative start was **2026-11-06 17:07:40 UTC**. Every elapsed second on this nonsleeping Mac counts against the 12,600-second limit. Final verification reached **{elapsed:.3f} seconds ({elapsed/60:.2f} minutes)** before the last push. One numerical worker and one numerical-library thread were used; synchronous children were waited and reaped. There were no subagents. Each stage was committed and pushed, with ordinary pull/rebase/push handling concurrent deliveries. The clock receipt records the final delivery time.

Five previously unused perspectives were a magnetotactic bacterial chain-fracture microscopist, radiolarian skeleton-lattice curator, cryoconite granule microstratigraphy technician, saccadic corollary-discharge physiologist, and bacteriophage capsid-portal motor biophysicist. These were one executor's perspectives. [PERSONAS1137](../results/marathon95_1137_20261106/PERSONAS1137.json) records the occupation-stem audit against earlier marathon notes, IDEAS and the map. Round one supplied 16 rules, eight new; round two supplied eight rules, four new, explicitly briefed by the first kill table. [Novelty](../results/marathon95_1137_20261106/NOVELTY1137.json) and [round-two novelty](../results/marathon95_1137_20261106/NOVELTY_ROUND2_1137.json) credit earlier feedback, interleaving, context, deleted-symbol and reader-walk primitives. “New” means a complete local rule, not a new abstract cipher family or worldwide novelty. Ninety-six literal counterexamples to the 1135 grammar's same-parity forgetting property separate the displayed normalized rules; this is not an exhaustive quotient under arbitrary naming or source relabelling.

Each rule pays two mechanical bits plus one of 6,806 shared affine glyph namings: **27,224 tuples, or 14.732591 bits**. Source names remain fixed A27. There is no hidden deck, fitted chart, or unrestricted 83! naming claim. The three CT rules feed actually emitted numeric glyphs back into the trajectory, so every naming stays paid. Other designs use small voice, context or reader registers. The inverse was specified before catalogue screens and never prunes by language. [Class inversion](../results/marathon95_1137_20261106/CLASS_INVERSION1137.md), [first proposals](../results/marathon95_1137_20261106/PROPOSALS1137.json), [second-round plan](../results/marathon95_1137_20261106/ROUND2_PLAN1137.json).

Stage 0 pinned packet metadata 92163ee3 under the 933/959 framing, UNARY_SCREEN1100, the 1054 labelling screen, CORESCREEN1133, MASKSAT1133, the 1119 joined-prose builder, strict 1084 nulls, A27 v3, and the unchanged owner rule. The reservation audit explicitly parsed `used_ids` and reserved 320 book IDs before reading source content. Missing or protected descriptors give no freshness assurance. Other lanes' scientific results remained unopened: only committed reservation metadata and the frozen 1135 grammar definition were eligible. The final metadata audit found no conflicting primary reservation for the two used books.

Fresh pilot sources were PG52001, *The Little Child's Book of Divinity*, and PG52002, *Mitchelhurst Place*, volume 2. These are joined normalized prose, including doctrinal/question-and-answer prose, with every window and artificial join disclosed. They are not two continuous fiction passages. Reused PG11/84 training prose supplied development checks and receives no freshness or owner-gate credit.

The final admission replay followed the requested order: literal existential F witnesses; the frozen 1054 source checks; exact reachable-edge relations for all 241 committed facts and their 482 unary endpoints, jointly intersected over the parameters; then complete literal first-49 projected-mask witnesses. All 24 designs admitted F. Seventeen failed the two-source 1054 contract, which rejects that source/design contract rather than the general cipher mechanism. Seven passed. Exact 83-bit state DPs saturated every legal raw/context state after 3–7 outputs and certified prefix, chart-boundary and tail relations. Six designs retained all 27,224 tuples; LAG_DIFFERENCE retained 867. Those are individual-edge feasibility counts, not whole-packet legality. Each later Eye census restored the full 27,224-tuple domain. [Final ordered chain](../results/marathon95_1137_20261106/EXACT_CORESCREEN_FINAL1137.json).

{table}
The 1054 fact names above identify missing copied spans, detected/nonidentity/merged maps, closures, noncommutation, output balance, peak frequency, or all 83 labels. None of those 17 source-contract failures is a class-wide exclusion. The initial conservative edge envelope earned no separate exclusion credit; the exact reachable relations replaced it before the final ordered admission replay.

The mask test checks all 49 projected equalities and inequalities. It does not assume that a complete state rejoin is necessary. The first bounded witness domain left two one-predecessor rules UNKNOWN. A separately pushed completion protocol varied four letters and shared the final letter, then checked every output literally. Those historical caps remain UNKNOWN; no failed recovery was regraded. Each of the seven final designs has a mask witness for all four mechanical settings. Two reduced exhaustive checks qualify each replacement kernel, and fourteen further finite-state edge comparisons match literal enumeration.

Each survivor passed eight reduced complete key/plaintext-set comparisons, two full-size supplied-key plants that retained their true key, and two faults with independently proved adjacent-double UNSAT premises. Totals are **56 reduced packets, 14 full-size plants and 14 proved faults**, with no scientific disagreement. The independent forward C++ core checker also passed 14 reduced exhaustive partial-source cases and 14 proved faults. [Consumer controls](../results/marathon95_1137_20261106/CONTROLS1137.json), [core-checker controls](../results/marathon95_1137_20261106/CORE_CHECKER_CONTROLS1137.json).

The frozen pilot used plant seeds 1137100000–1 and strict-null seeds 1137150000–3. All **14 planted texts recovered 1,027/1,027 characters**, and all **28 model/null calls exhausted empty**. The two case seeds and books were paired across designs, not fourteen independent source/key draws. Outputs and selections were sealed and pushed before answer grading. Separation was procedural within one executor; no independent-evaluator or OS-isolation claim is made. The predeclared lexicographic selector only ranks complete legal sets. All planted plaintexts were unique and recovered exactly. [Pilot protocol](../results/marathon95_1137_20261106/PILOT_PROTOCOL1137.json), [output seal](../results/marathon95_1137_20261106/PILOT_OUTPUT_SEAL1137.json), [power results](../results/marathon95_1137_20261106/POWER1137.json).

FREEZE1137 reached origin before the sole raw Eye import. The cache matched 92163ee3, all 36 opening forks and the full first-49 mask. The seven Eye calls exhausted **190,568 tuples with zero legal keys**. The 28 model/null calls exhausted **762,272 tuples with zero keys**. Each death core was checked over the full key domain by forward source branching and inverse search; every one-cell deletion has a literal re-encrypted legal witness. Removed cells branch over all 27 source letters. The cores total 68 atoms. Four shared Eye-parent null packets used seeds 1137300000–3 and replayed inside the census stage. Their locked prefixes contain the same killing cores, so their zero OPEN rate is not independent calibration. [Freeze](../results/marathon95_1137_20261106/FREEZE1137.json), [complete censuses and core certificates](../results/marathon95_1137_20261106/EYE_CENSUS1137.json).

{census}
There are no final capped calls or incomplete cores. Fresh owner-gate seeds 1137400000–3 and null seeds 1137450000–3 were not generated: the powered-and-Eye-OPEN condition was false. No decode request or priced-completion draft was needed. These exclusions cover the seven exact affine-naming rules; they do not exclude broader feedback, multi-voice or context-reader families, change the owner rule, or supply a cipher SIGNAL or Tier 2 promotion.

Preparation mistakes remain explicit. The initial inherited base-source adapter left temporary W1 placeholders equal to E1, so its initial 16 admission rows lacked a required source fork and receive **zero admission, exclusion or recovery credit**. Those receipts were preserved unchanged. A separately pushed source preparation added all 36 source-fork, 18 copy and verbatim-window checks before fresh fixed-seed qualified calls. This did not regrade a recovery. A Python syntax error in a new core-control comprehension was fixed before its first consumer call; no wrong scientific value was returned. Initial filename-only discovery listed committed result names more broadly than the exact-path rule before filtering; it opened no private or protected content. Later content reads used exact allowlists. [Preparation correction](../results/marathon95_1137_20261106/PREPARATION_CORRECTION1137.json), [build repair](../results/marathon95_1137_20261106/BUILD_REPAIRS1137.json).

Closeout replayed **192 synthetic seed cases** and independently re-encrypted **{re['total_keys']} returned keys over {re['total_characters']:,} characters**, including nonselected and partial-core witnesses. The standalone synthetic regenerator passed without an Eye import or census. Inherited pins, frozen runtime and the owner rule are unchanged. Bulk remains ignored under `generated/m95_1137`, with hashes and exact regeneration instructions. Lane 1 folded the finished step 1136 handoff, retained the running 1135 handoff, added 24 Tier 1 rows and a five-sentence daily summary, and linked this kill table into the existing map node. Map tests and staged artifact checks pass. No new Completed section was added to AGENTS.md.

No private fixture or scratch search, historical puzzle answer, forbidden running output, other-clone write, game/Steam/save/login access, global install, system or power change, power/event-log access, contact or external research post occurred. Network use was public Gutenberg retrieval and authorized Git delivery. All own helpers finished.

NEXT: Promote the seven certified ordered prefix cores into a reusable pre-Eye admission screen for feedback, voice, and context-reader designs.
''')
def main():
    clock('final_audit_before');freshness();preserve();man=read(R/'GENERATED_MANIFEST1137.json');cached={r['path']:r for r in read(R/'EYE_CACHE_MANIFEST1137.json')['files']}
    for rec in man['files']:
        if rec['path'] in cached:assert rec==cached[rec['path']] and (ROOT/rec['path']).stat().st_size==rec['bytes']
        else:assert pin(ROOT/rec['path'])==rec,rec['path']
    readable_report();assert len(read(R/'KILL_TABLE1137.json')['rows'])==24
    write(R/'FINAL_AUDIT1137.json',dict(status='PASS',standalone_regenerator='PASS:192synthetic seed replays; complete consumer forward checks; no Eye import or census',generated_files=len(man['files']),manifest_bytes=man['total_bytes'],raw_Eye_imports=1,complete_Eye_calls=7,complete_Eye_parent_null_calls=28,gate_runs=0,core_sizes=[r['core']['size'] for r in read(R/'EYE_CENSUS1137.json')['rows']],ledger_rows=24,final_handoff_fold=read(R/'LEDGER_FOLD_FINAL1137.json'),workers=1,threads=1,additional_original_Eye_reads=0))
    clock('final_audit_complete');checkpoint('final audit standalone regeneration freshness preservation and readable report')
if __name__=='__main__':main()
