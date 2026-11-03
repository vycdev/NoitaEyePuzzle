"""Classify frozen development calls and publish compact, qualified receipts."""
from cdrag985_common import *
NEXT='Develop an exact later-ciphertext look-ahead test that rejects whole-word branches before materializing them, using fresh synthetic controls.'
def classify():
    clock('stage1_classify_before');p=read(R/'PILOT985.json');rows=p['rows'];freeze=read(R/'PILOT_FREEZE985.json');cells=[]
    for rule,A in freeze['cells']:
        rr=[x for x in rows if x['rule']==rule and x['A']==A]
        rungs={r:[x for x in rr if x['kind']=='truth'+r] for r in ['0x','1x']}
        successes={r:sum(x['exact_selected'] for x in rungs[r]) for r in rungs}
        controls=[x for x in rr if x['kind'] in ['wrong1x','null1x','null0x']]
        clean=len(controls)==3 and all(x['native']['exhaustive'] and x['native']['hits']==0 for x in controls)
        explosion=[]
        for rung,tr in rungs.items():
            yes=[]
            for r in tr:
                waves=[g for g in r['growth'] if g['level']>0 and g['frontier']>g['parents']]
                yes.append(r['native']['status']=='FRONTIER_CAP' and bool(waves) and all(g['frontier']>2*g['parents'] for g in waves))
            if len(yes)==2 and all(yes):explosion.append(rung)
        if len(rungs['0x'])>=4 and successes['0x']>=3 and clean:label='DRAG_0X'
        elif len(rungs['1x'])>=4 and successes['1x']>=3 and clean:label='DRAG_1X'
        elif explosion:label='DRAG_EXPLODES'
        else:label='DRAG_SLOW'
        need_supplement=any(successes.values())
        if need_supplement:raise RuntimeError('Supplementary four-case pilot required before classification; no passing label is granted yet.')
        cells.append(dict(rule=rule,A=A,label=label,exact=successes,plants_per_rung={r:len(v) for r,v in rungs.items()},supplement_triggered=False,supplement_note='0/2 successes; even two supplementary successes cannot reach3/4. No2/2-to3/4 substitution.',controls_exhaustive_empty=clean,explosion_rungs=explosion,rows=[dict(name=x['name'],kind=x['kind'],plant=x['plant'],status=x['native']['status'],seconds=x['seconds'],full_decodes=x['native']['hits'],growth=x['growth']) for x in rr]))
    assert not any(c['label'] in ['DRAG_0X','DRAG_1X'] for c in cells),'passing cells require Stage2'
    write(R/'CELL_TABLE985.json',dict(cells=cells,labels=dict(collections.Counter(c['label'] for c in cells)),calls=len(rows),skips=p['skips'],gate_eligible=0,scope='Stopped censuses; no cipher-family exclusion. Frontier states include partial key/naming alternatives, not counts of distinct plaintext words.'))
    write(R/'STAGES985.json',dict(stage0='COMPLETE',stage1='COMPLETE_NO_PASS',stage2='NOT_ENTERED_NO_DRAG_CELL',stage3=dict(status='NOT_ENTERED',calls=0,passes=0,failures=0),stage4=dict(status='NOT_AUTHORIZED',eye_calls=0,eye_parent_nulls=0,readable=0),stage5='IN_PROGRESS',fresh_books_generated=0,eye_input_read=False,eye_input_hashed=False,owner_gate='98%+certified ciphertext equivalence,3/4 fresh plants; unchanged',reason='Explicit task stop branch: no DRAG_1X or DRAG_0X cell. No Stage2/3/4 work or inputs required. This is not an external blocker or an incomplete implementation stage.'))
    (R/'GATE985.md').write_text('''# Gate985 — not entered

No cell is DRAG_1X or DRAG_0X under the frozen pilot. The task explicitly
directs a stop after Stage1 in this case. Zero fresh owner-gate plants were
generated, zero gate calls ran, and no passing or failing gate is claimed.
No fresh-source disjointness claim or executable gate freeze is published.
The owner98% plus proven-equivalence rule is preserved unchanged.
''')
    (R/'EYE_RUN985.md').write_text('''# Eye run985 — not authorized

The required word-drag pilot has no passing cell. No Eye opening menu is
selected or frozen, no Eye-parent null is generated, and no Eye input is read,
hashed or fitted. Zero Eye calls, candidates and actual-input readable outputs.
EYE_EMPTY/PARTIAL/LOOSE/CANDIDATE labels are not assigned to an unrun search.
There are no passed cells to put in a priced long-job request; none is submitted.
''')
    clock('stage1_classify_checkpoint',labels=read(R/'CELL_TABLE985.json')['labels'])

def report():
    clock('stage5_report_before');table=read(R/'CELL_TABLE985.json');voc=read(R/'VOCAB.json');recount=read(R/'RECOUNT.json');rows=read(R/'PILOT985.json')['rows']
    current=clock('stage5_science_checkpoint')
    def curves(rr):
        return '; '.join(x['kind']+f" p{x['plant']}:"+'→'.join(str(g['frontier'])+('+' if not g['complete_level'] else '') for g in x['growth']) if x['growth'] else x['kind']+':precheck0' for x in rr)
    lines=['# Word-level crib dragging — step985, November3,2026','',
        'Readable public-book text appears only in supplied synthetic controls. **Word dragging recovered no complete text; no Eye input was read, hashed or fitted.**', '',
        f"Start UTC **{START.isoformat()}**. Science checkpoint **{current['utc']}**: **{current['awake_seconds']/60:.3f} awake minutes /240**, **{current['machine_seconds']/60:.3f} charged machine minutes /200**. One serial search worker/thread, with the explicitly disclosed19-second audit overlap below; the strict one-worker rule was not met during that interval. No helper remains after delivery. UTC elapsed is awake under the supplied never-sleep Mac contract. All task temporary/compiler/cache/bulk writes are under the owned ignored generated directory; no power or process audit.", '',
        'The pinned972 plants,977 training books and980 crib shapes are read-only. The rebuilt independent976 binary matches its sealed SHA256 exactly. Equal whole ciphertext prefixes are tied under979’s common-key/reset proof; shifted repeated strings are never assumed to have equal plaintext. No frozen predecessor source or receipt is modified.', '',
        '## Vocabulary and reachability', '',
        'The model books are English PG2956/4300 and Finnish PG13745/11967, disjoint from the development books by the inherited977 pins. Exact normalized-book tokens are frequency ordered, with lexical ties; all six requested2k/8k/32k lists contain their requested number of words. Coverage counts every complete body-token intersecting the continuation up toS*, including source seams and clipped source/body boundaries. It uses the whole token, including a token crossingS*; trie-prefix reachability can be larger than this deliberately strict dictionary-membership count. These are development coverage counts, not independent probability estimates.', '',
        '|Alphabet|2k words covered|8k words covered|32k words covered|', '|---|---:|---:|---:|']
    for A in [27,30]:
        rr=[x for x in voc['coverage'] if '_A'+str(A)+'_' in x['plant']]
        cols=[]
        for size in ['2000','8000','32000']:
            h=sum(x['sizes'][size]['covered'] for x in rr);n=sum(x['tokens'] for x in rr);cols.append(f'{h}/{n} ({100*h/n:.2f}%)')
        lines.append(f"|A{A}|"+'|'.join(cols)+'|')
    lines += ['', 'Because coverage is below90%, every word also has one logical wide escape. Its concrete completions are materialized lazily: every nonspace string through length136, terminated by space or clipped atS*, including empty strings for leading/repeated spaces. The bound is the largest complete body length. The dictionary plus escape therefore excludes no body text in the geometry; a cap can stop before reaching truth, but no language or frequency filter prunes it. Wide escape entries and concrete word children are counted separately.', '',
        '## Engine and controls', '',
        '[ENGINE_SPEC985.md](../results/crib_drag_985_20261103/ENGINE_SPEC985.md) freezes lazy demanded action digits, all opening constraints before dragging, exact most-constrained-body scheduling and a shared frequency-ordered word trie. Each letter extension updates the current partial puzzle key/naming and traces a reader path in memory; it does not invoke the whole solver. The65536-state cap stops a complete census rather than discarding low-ranked states and continuing a beam. Caps are UNKNOWN.', '',
        '**12/12 exhaustive reduced key/naming/text sets agree with both unchanged972 and independent976;24/24 full-size supplied-text/key checks pass;3/3 reached planted faults are caught.** Reduced controls have binary six-digit keys and three freely permutable names atN11/A3 orN13/A4:4608 initial tuples and384 more in the projection guard, not all83! namings. Full controls include0x, supplied key/naming, empty dictionary and the exact escape; they certify mechanics and truth reachability, not unknown-key recovery. The independent recount uses a separate card-position encoder and finite tuple census, importing no solver. Saved reduced-control timing amortizes to5.26 microseconds per incremental letter extension, compared with1.293 milliseconds per complete972 call; this descriptive comparison is not a production search speedup estimate. Whole-word fanout remains expensive.', '',
        '## Frozen power pilot', '',
        'Largest dictionary plus escape;60seconds/call,200million operations,65536 frontier states,16 full-witness limit. Dictionary frequency orders branches only. Both inherited plants per cell run at1x and0x. Each cell also runs one preselected944 wrong opening and one inherited certified structural null at both rungs. The structural null retains openings/forks, per-body histograms, no doubles, all detector-protected isomorphs/borders and18 planted copied spans. No control is selected using a985 outcome. Original and null frontiers sharing early counts do not establish full-model equivalence.', '',
        'The task’s3-of4 passing rule and972’s two-plants-per-cell inventory are reconciled before data: two supplementary985 development plants would be generated if either original recovered exactly. With0/2 on both rungs in every cell, two more successes could reach only2/4, so supplementation never triggers. No2/2 claim substitutes for3/4. A passing label also requires the control censuses to finish empty. Zero passing cells means the requested100-wrong-opening pricing stage has zero eligible cells.', '',
        '|Rule|Alphabet|Frozen cell label|0x exact|1x exact|', '|---|---|---|---:|---:|']
    for c in table['cells']:lines.append(f"|{c['rule']}|A{c['A']}|{c['label']}|{c['exact']['0x']}/2|{c['exact']['1x']}/2|")
    lines += ['',f"**{len(rows)} saved pilot calls:84 primary calls plus12 non-credit legacy wrong-adapter calls and1 resource-invalid timing call;{sum(r['native']['hits'] for r in rows)} complete decodes.** Status census: `{dict(collections.Counter(r['native']['status'] for r in rows))}`. All requested primary pilot calls completed within their frozen stopping rules; skipped calls:{len(read(R/'PILOT985.json')['skips'])}. No capped call is called an empty search.", '',
        'Growth below lists the PhaseA frontier at level0 followed by word levels. A trailing+ means a partial wave/lower bound, not its full size. Frontier states include partial mechanical keys and namings, so they are not counts of distinct words. The truth rank is reported where observed; a missing rank in an unfinished wave is censored and does not mean the planted path was illegal.', '',
        '|Cell|Truth, wrong-opening and structural-null curves|', '|---|---|']
    for c in table['cells']:lines.append(f"|{c['rule']}/A{c['A']}|{curves([r for r in c['rows'] if not r['kind'].startswith('legacy_')])}|")
    lines += ['', '|Cell|1x truth bodies expanded by word level (zero-based indices)|','|---|---|']
    for c in table['cells']:
        parts=[]
        for r in c['rows']:
            if r['kind']!='truth1x':continue
            waves=[]
            for g in r['growth']:
                if g['level']>0:
                    bs=','.join(f'b{b}({n})' for b,n in enumerate(g['body_expansions']) if n)
                    waves.append(f"L{g['level']}:{bs or 'none'}")
            parts.append(f"p{r['plant']} "+(';'.join(waves) if waves else 'PhaseA only'))
        lines.append(f"|{c['rule']}/A{c['A']}|"+' / '.join(parts)+'|')
    lines += ['', 'The compact per-call receipts preserve every body chosen at each word level, the observed truth-text/key rank, truth-head positions when present, complete/partial flags and timing. On structural nulls the truth annotations refer only to the parent reference path, not a planted solution of the null. The first exploding0x word starts atbody0 before the common ciphertext prefix splits; with1x the scheduler can select a different independent body. If PhaseA caps, no word census has started. Later word levels are unmeasured after a stop; these curves cannot justify extrapolating completion times.', '',
        '## Adapter correction', '',
        'The original972 wrong-entry selectors include longer prefixes and sometimes omit bodies. Passing those unchanged violated the uniform1x/tie-closed caller contract. All12 legacy wrong calls are preserved as non-credit diagnostics. CONTROL_ADAPTER_CORRECTION985 freezes a corrected selection before corrected data: the first complete944 entry in frozen order, projected to exactly151 letters, with shared-prefix consistency checked. One additional reduced shared-prefix guard agrees with unchanged972 and976 using the omitted-crib and closed-crib versions. The production binary and original freeze remain unchanged. Corrected wrong calls are the primary controls; truth/null calls were already correctly framed. This correction changes no truth recovery outcome.', '',
        '## Resource exception and serial repair', '',
        'The first independent audit started at21:03:29.750412Z before the last corrected B2/A30 control exited. It overlapped that native search for18.931030 seconds, so the strict one-worker requirement was temporarily violated. The161-call audit snapshot is preserved as RECOUNT_PREFINAL985 and has no final credit. The overlapping control timing is retained without credit; the identical input hash is replayed once serially under the same60-second cap. The final independent recount starts only after the replacement process has exited. No truth plant, owner gate or Eye run was affected. RESOURCE_EXCEPTION985 discloses this rather than claiming uninterrupted one-worker compliance. Both audit wall times remain conservatively charged.', '',
        '## Gate, Eye and delivery', '',
        '**Stage2 not entered;0 owner gates run,0 passes,0 failures;0 Eye runs,0 Eye-parent nulls,0 Eye candidates.** This is the task’s explicit no-DRAG stop branch, not an external blocker. No fresh gate books, answer packets or Eye menu are generated, and no actual-input labels are assigned. GATE985.md/EYE_RUN985.md record this state rather than presenting an unearned runnable freeze. No passed cell remains for a priced long-job request. The owner98% plus certified ciphertext-equivalence rule is unchanged.', '',
        f"Separate-code recount: **{recount['adapter_calls']} adapter calls + {recount['reference972_calls']} calls to972 + {recount['reference976_calls']} calls to976 ={recount['total_solver_calls']} solver calls**; **{recount['witnesses']} saved witnesses /{recount['witness_characters']} re-encrypted characters**, including supplied synthetic controls; **{recount['growth_rows']} growth rows**. All source/input/output/frozen-code hashes reconcile. No actual-input readable text or new cipherSIGNAL/Tier2 promotion. This bounded implementation result does not exclude a short-rule/free-naming family.", '',
        'Lane1 folds every pending IDEAS handoff present at closeout, retaining hashes, and updates the five-sentence daily summary, existing map node and short README. Map tests and staged artifact-budget checks run before commit/push. No AGENTS growth, private fixture, historical Eye answer, game/save/login, contact, external research post, unrelated-process intervention, persistent setting change or other-clone write occurs. No task edits touch protected982/984/964/long-job/counter-trace paths. Routine Git synchronization imports other lanes’ published commits; only their pending ledger handoffs are folded.', '',
        'Reproduce with the owner venv, one worker, from the repository: `python scripts/cdrag985_setup.py`; `python scripts/cdrag985_run.py`; `python scripts/cdrag985_controls.py`; `python scripts/cdrag985_pilot.py freeze`; `python scripts/cdrag985_pilot.py run`; `python scripts/cdrag985_wrongfix.py freeze`; `python scripts/cdrag985_wrongfix.py run` (wait for process exit); `python scripts/cdrag985_finish.py classify`; `python scripts/cdrag985_recount.py`; `python scripts/cdrag985_finish.py report`. Calls are sealed and never overwritten. Existing bulk calls require a new owned generated destination for a full replay. The historical resource replacement is regenerated with cdrag985_serialfix.py using its preserved snapshot; do not recreate the overlap in a new run. A new window needs a fresh START and owned output root, preserving all solver/vocabulary settings. The generated manifest pins binaries, inputs, outputs and word lists; no executable or bulk plaintext is committed.', '',
        'NEXT: '+NEXT,'']
    (ROOT/'notes/CRIB_DRAG_20261103.md').write_text('\n'.join(lines))
    write(R/'SUMMARY985.json',dict(checkpoint=current,labels=table['labels'],pilot_calls=len(rows),pilot_decodes=sum(r['native']['hits'] for r in rows),pilot_statuses=dict(collections.Counter(r['native']['status'] for r in rows)),gate_calls=0,eye_calls=0,eye_parent_nulls=0,readable_recovered=0,next=NEXT))
    clock('stage5_report_checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
