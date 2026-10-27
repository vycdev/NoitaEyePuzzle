"""Compact reports/manifests for this completed synthetic-only side run."""
import json
import ast
import platform
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode=True
import anchor_site_recovery_20261027 as R

ROOT,OUT,GEN=R.ROOT,R.OUT,R.GEN
NEXT='Recover the initial deck from ciphertext on fresh anchor_site plants with both read and destination banks supplied.'

def write(path,text):
    with Path(path).open('x',encoding='utf8',newline='\n') as f:f.write(text)

def artifacts():
    R.clock('Before compact artifact closeout')
    scope=R.read(OUT/'SCOPE.json');shared=[]
    for old in scope['shared_preservation']:
        new=R.pin(old['path']);assert new==old;shared.append(new)
    corpus=[]
    for old in scope['inputs']:
        if 'CORPUS_' in old['path']:
            new=R.pin(old['path']);assert new==old;corpus.append(new)
    R.put(OUT/'PRESERVATION.json',dict(shared=shared,public_corpora=corpus,all_equal=True,
        protected_inputs_accessed=False,eye_input_read_hashed_or_fitted=False,
        shared_files_written=False,external_posts=False,other_processes_altered=False,
        settings_or_security_exceptions_changed=False,clock=R.clock('Preservation checkpoint')))
    keys=[]
    for p in R.read(OUT/'CIPHER_SEAL.json')['rows']:
        r=R.read(p['output']['path']);keys.append(dict(stem=p['stem'],family=p['family'],language=p['language'],
            read=r['read'],dest=r['dest'],phi=r['phi'],covered=r['covered'],seconds=r['seconds'],
            evaluations=r['evaluations'],output_sha256=p['output']['sha256']))
    R.put(OUT/'CIPHER_SELECTED_KEYS.json',dict(rows=keys))
    witnesses=R.read(GEN/'ident_portable_5.json')
    R.put(OUT/'IDENTIFIABILITY_WITNESSES.json',dict(rows=[dict(id=r['id'],language=r['language'],
        changed=r['max_nonglobal_changed'],key=r['witness']) for r in witnesses['rows']]))
    R.put(OUT/'EXECUTION_INTERRUPTION.json',dict(
        native_v1='Initial native solver completed batch2 development and frozen batch3:8/8 supplied reads,7/8 unknown components.',
        development_v2='After adding read-bank restarts, old batch3 case0 solved in a post-answer development retry. This earns no validation credit.',
        windows_error='WinError225: Operation did not complete successfully because the file contains a virus or potentially unwanted software.',
        affected='generated/recover_v2.exe: successful initial development execution, later unreadable/blocked at freeze and launch. No security settings, exclusions, security logs or quarantine state were changed or inspected.',
        batch4='Eight plants were generated after an unsuccessful native protocol-write call; no fitted output completed. A legacy CLI boolean also selected the unknown rung for its known argument. Batch4 is uncredited and preserved, and portable CLI handles the rung explicitly.',
        fallback='Explicit synthetic JSON input to portable JavaScript; fresh batch5 frozen before generation;8/8 exact for both rungs.',
        preservation='Blocked binary left untouched; no attempts to rename, unblock, or change its permissions. Original native source is retained in scripts/anchor_site_native_v1_20261027.cpp.'))
    generated=[]
    for p in sorted(GEN.rglob('*')):
        if p.suffix=='.exe':
            generated.append(dict(path=p.relative_to(ROOT).as_posix(),hash_status='Native executable not reopened during closeout; see historical freeze/error receipt.'))
            continue
        if not p.is_file():continue
        try:
            r=R.pin(p);r['path']=p.relative_to(ROOT).as_posix();generated.append(r)
        except OSError as e:
            generated.append(dict(path=p.relative_to(ROOT).as_posix(),hash_status='Unreadable OS artifact',error=str(e)))
    R.put(OUT/'GENERATED_MANIFEST.json',dict(files=generated,
        rationale='Bulk synthetic plaintext/ciphertext, temporary native builds, frozen copies, LM tables and per-case trajectories remain ignored; committed compact selected keys permit independent regeneration/replay.'))
    R.put(OUT/'ENVIRONMENT.json',dict(python=sys.version,node=R.run(['node','--version']).strip(),
        platform=platform.platform(),packages='Python/Node standard libraries only for portable recovery, no installation.',
        workers=4,numerical_threads=1,node_v8_pool=1,
        temp=str(GEN/'tmp'),tmp=str(GEN/'tmp'),pip_cache=str(GEN/'pip-cache')))

def report():
    old=R.read(OUT/'STAGE2_AUDIT_3.json');a=R.read(OUT/'STAGE2_AUDIT_5.json');i=R.read(OUT/'STAGE3.json');c=R.read(OUT/'CIPHER_AUDIT.json');n=R.read(OUT/'NAMING_CONTROLS.json');s=R.read(OUT/'STAGE1.json')
    assert not c['gate_ready'], 'A passing result needs a separately reviewed frozen protocol; this closeout must not silently omit it.'
    known=a['modes']['KNOWN']['rows'];unknown=a['modes']['UNKNOWN']['rows']
    non=sum(r['nonglobal_renaming']>0 for r in i['rows']);trials=sum(r['trials'] for r in i['rows'])
    naming=sum(r['correct'] for r in n['rows'])/(8*1027)
    table='\n'.join(f"| {label} | {c['families'][f]['full']}/8 | {c['families'][f]['exact_unnamed']}/8 | {c['families'][f]['exact']}/8 | {100*c['families'][f]['min_coverage']:.2f}–{100*c['families'][f]['max_coverage']:.2f}% |" for f,label in [('anchor','Anchor-site plants'),('no_double','Random no-double controls'),('generic_anchor','Generic-shuffle anchored controls'),('free_cycle','Free-swap single-cycle controls')])
    ident_table='\n'.join(f"| {r['id']} {r['language'].upper()} | {r['trials']} | {r['same_plaintext']} | {r['different_plaintext']} | {r['min_changed']}–{r['max_changed']} |" for r in i['rows'])
    note=f'''# Anchor-site recovery — October 27, 2026

**Known-plaintext recovery succeeds on the fresh reader-anchored single-cycle plants.** The final portable solver recovers a complete legal physical explanation on 8/8 fresh plants, both with the read sites supplied and with no key component supplied. Ciphertext-only recovery remains incomplete: {c['families']['anchor']['exact']}/8 exact plaintexts; no exact-plaintext gate protocol is ready.

## Scope and clock

Owner/orchestrator Tier1 side run on `side/anchor`, dedicated anchor worktree. Conservative start **2026-10-27 20:26:00 UTC**; cap **14,400 measured awake elapsed seconds including closeout**. Windows QueryUnbiasedInterruptTime measures awake elapsed time, including shared-load waiting. Initial reading is charged before the first measurement. [Scope](../results/anchor_site_recovery_20261027/SCOPE.json), [clock journal](../results/anchor_site_recovery_20261027/CLOCK.jsonl).

All plants use the familyfit fixed `cycle83_anchor_site` key/source prior: emit before update, a legal single 83-cycle, a distinct read bank with no adjacent ring sites, and destinations outside the read bank and unequal to their own read+1. Destinations may coincide. The nine c1 body lengths are 98/102/117/101/136/123/118/119/113; c0 is omitted; reset the same deck before every body. The all-template character edit source has nominal 0.12 opportunities and the exact 36-pair opening tree. Only the exact public Gutenberg 1400 EN /11940 FI corpus paths from the main checkout are read. These books provide four English and one Finnish complete natural opening roots; fresh keys and edits do not create independent books or unlimited roots.

All writes, temp, pip cache and builds stay in this worktree. At most four CPU worker processes are used; V8 background pool1 and numerical-library threads1. Own wake requests reset on controller/native exit. No subagents, installs, downloads, Eye input reads/hashes/fits, private fixtures, historical answers, game/saves/login, contacts, external posts, unrelated-process changes, persistent/security settings or power/event-log access occur. Shared files and main corpora are pinned and unchanged. User-assigned ledger/map integration is reserved for the orchestrator; only the pending rows are written.

## 1. Exact ring equation

Let Q=inverse(S), and choose cycle coordinates x with x(Q(p))=x(p)+1 mod83. Write x_a=x(r_a) for a read and z_a=x(Z_a) for the physical destination Z_a. The slot-to-card familyfit encoder emits from r_a, applies S, and swaps the emitted card's new slot Q(r_a) with Z_a. In the ring it therefore emits at x_a, advances every card by 1, then swaps x_a+1 with z_a. The emitted card ends at z_a immediately after its own update.

If that card next emits as b at time t+g, and no intervening auxiliary swap displaces it, its position just before that emission is z_a+(g−1). Thus **x_b−z_a=g−1 mod83**. A different emitted card always occupies the source endpoint x_h+1, so an un-emitted tracked card is displaced precisely when, after that step's advance, it occupies the active destination z_h; it is then sent to x_h+1. The test must use that after-advance position. Cross-body equations need common reset-path information and are not asserted by these within-body votes.

Independent explicit card motion matches the untouched familyfit encoder and deterministic decoder on 32 fresh plants /32,864 characters. All {s['clean']:,} clean repeat gaps satisfy the offset. There are {s['displaced']:,} displaced gaps; {s['displaced_fitting_clean_equation']} happen to satisfy the clean equation too, so equality alone is no cleanliness certificate. [Stage1 receipt](../results/anchor_site_recovery_20261027/STAGE1.json).

## 2. Known-plaintext recovery

For supplied reads, each consecutive same-card pair votes z_a=x_b−(g−1). Modal legal destinations initialize a physical repair. Run a symbolic deck of initial-slot names, observe the required card at each named read, and infer its initial slot from its first sighting. The score is the sum of row and column maxima of the initial-slot/card observation count matrix. Score2N is a complete consistent partial bijection, whose unobserved entries can be completed; every claimed witness is additionally checked by independent explicit encryption and decryption across all9 resets. Wrong coordinates are repaired by destination coordinate ascent and restarts, using the same fixed destination at every occurrence of a letter.

With no component supplied, robust bipartite repeat-gap coordinate starts estimate the reads/destinations; legal-bank packing and modal destinations initialize the same physical objective. Repair also moves and exchanges reads. No letter score enters this stage. Global ring rotation can always normalize phi(card0)=0 after selection.

The first frozen native cohort (batch3) was8/8 with reads, **7/8 without**, with one capped120s UNKNOWN at1992/2054 consistency. It is preserved without regrading. Development showed that its restarts moved destinations but left the bank fixed; allowing bank restarts solved the failed case in a post-answer retry, which earns no validation credit. Windows subsequently blocked that revised executable with WinError225; no security change was made. Batch4 produced no fitted outputs and is uncredited. The portable JavaScript implementation and its settings were then frozen before an entirely new batch5. [Original protocol/results](../results/anchor_site_recovery_20261027/STAGE2_AUDIT_3.json), [portable freeze](../results/anchor_site_recovery_20261027/PORTABLE_STAGE2_PROTOCOL.json), [interruption](../results/anchor_site_recovery_20261027/EXECUTION_INTERRUPTION.json).

| Fresh batch5 rung | Exact plaintext and every ciphertext | Selected time per case | Frozen cap |
| --- | --- | --- | --- |
| Read sites supplied | 8/8 (4EN+4FI) | {min(r['seconds'] for r in known):.3f}–{max(r['seconds'] for r in known):.3f}s | 5s |
| Nothing supplied | 8/8 (4EN+4FI) | {min(r['seconds'] for r in unknown):.3f}–{max(r['seconds'] for r in unknown):.3f}s | 180s |

All 16 selected witnesses exactly re-encrypt and decrypt all 16,432 characters. After normalizing global rotation, both rungs recover all 83 initial-deck positions in all 8 cases; the unknown rung also recovers all 225 read entries belonging to letters used in these plants. Its 3 unused Finnish read entries can vary. These are complete compatible keys, not necessarily the original destinations: the supplied-read solutions match 212/228 planted destination entries. Unused or observationally interchangeable entries cannot be credited as exact original-key recovery. The component comparisons are post-answer diagnostics and did not select outputs. [Sealed physical audit](../results/anchor_site_recovery_20261027/STAGE2_AUDIT_5.json), [component diagnostic](../results/anchor_site_recovery_20261027/AFTER_ANSWER_COMPONENTS.json).

## 3. Identifiability

Given one legal key, decryption is deterministic: a ciphertext card occupies one slot; distinct reads assign at most one letter; its update is then fixed. A card outside the bank is an invalid physical decode. Different keys can give different valid plaintexts for the same ciphertexts.

Exact exhaustive searches over single legal destination moves, single legal read moves, destination exchanges and initial-deck transpositions test {trials:,} alternative keys across the 8 batch5 cases. In {non}/8 cases they find valid plaintext alternatives **beyond any global one-to-one letter renaming**, changing 1–6 of 1027 characters. Every saved witness independently re-encrypts all 9 ciphertexts. The one case without a local witness is not a global uniqueness result.

| Case | Keys tested | Valid same plaintext | Valid different plaintext | Changed characters among different texts |
| --- | --- | --- | --- | --- |
{ident_table}

There is also an exact named ambiguity in every case: reindexing both read and destination arrays by one cyclic permutation of the letter names preserves all ciphertexts and changes all1027 named characters. This constructs one witness per case; it is not an exhaustive enumeration of the full naming group. Language/source restrictions can discriminate between these legal texts, but the cipher equations alone cannot. [Search receipt](../results/anchor_site_recovery_20261027/STAGE3.json), [compact full witness keys](../results/anchor_site_recovery_20261027/IDENTIFIABILITY_WITNESSES.json).

## 4. Ciphertext-only recovery and controls

The [pipeline/source freeze](../results/anchor_site_recovery_20261027/CIPHER_PROTOCOL.json) precedes all fresh batch6 plants and controls. The solver receives only A and the ciphertexts. It jointly fits the initial label permutation, independent read bank and one legal destination per read, using exact trajectories and fixed state updates. Eight tempered replicas plus destination sweeps maximize raw physical coverage; reset-prefix and verified clean-gap counts only break ties. An uncovered event receives no inferred letter and no auxiliary swap; its card still advances. Those incomplete paths are search diagnostics, not legal plaintext decodes. A blanket clean-gap constraint would be false for displaced cards, so clean differences are enforced through their full physical paths.

All32 packets get180 wall seconds, conservatively bounding awake time, with the same seeds by paired case and identical settings. If and only if coverage is1027/1027, a frozen10s fourgram substitution scorer names the read sites. It uses log(count+.05) from the pinned public corpora, frequency initialization and annealed naming permutations. All selected outputs are hashed before answer evaluation. This is automated answer-sealed evaluation with input-only solver packets; evaluator and solver have no OS permission isolation, so it is not a formal blinded owner recovery gate.

The eight no-double controls are random sequences conditioned only on the exact opening tree and absence of doubles. The generic-shuffle controls retain fixed reader anchoring but replace the83-cycle by a generic legal common shuffle. Free-swap controls retain the83-cycle and all-active one-swap update, but free the first swap endpoint. All encoded families share each case's source draw and use independent keys. Every selected trajectory, including incomplete control fits, is independently replayed in an explicit moving-deck Python simulator:32,864 checked events.

| Suite | Complete physical decode | Exact unnamed output | Exact named plaintext | Selected coverage range |
| --- | --- | --- | --- | --- |
{table}

Plants score{c['families']['anchor']['languages']['en']['exact']}/4 exact EN and{c['families']['anchor']['languages']['fi']['exact']}/4 exact FI. Control and plant coverage ranges overlap; no coverage cutoff is selected. {c['null_readability']} Abstention on both plants and controls supplies no useful null separation. No projected partial text is scored or counted as recovery. [All sealed outputs](../results/anchor_site_recovery_20261027/CIPHER_SEAL.json), [independent audit](../results/anchor_site_recovery_20261027/CIPHER_AUDIT.json), [compact selected keys](../results/anchor_site_recovery_20261027/CIPHER_SELECTED_KEYS.json).

The separate development control supplied the **true unnamed physical tokens** and tested only naming:0/8 exact at10s/case, {100*naming:.2f}% correct characters overall. This is not ciphertext-only recovery or gate credit. Sparse rare-letter naming and the non-unique model witnesses matter even after coordinates become available. [Naming control](../results/anchor_site_recovery_20261027/NAMING_CONTROLS.json).

## 5. Gate readiness and closeout

The requirement of at least3/4 exact fresh plaintexts per language with clean controls fails. No exact-plaintext gate protocol is drafted or launched, and no actual Eye run is authorized by these results. Heuristic recovery failure remains UNKNOWN for excluding this model; no new cipher SIGNAL or Tier2 promotion is claimed. The owner's exact-plaintext gate and all historical receipts remain unchanged.

The pending Tier1 ledger rows and the two-sentence summary are in [anchor pending rows](pending/anchor_IDEAS_ROWS.md). Shared AGENTS/README/IDEAS/map files are unchanged; the read-only map suite passes11 tests. [Reproduction](../results/anchor_site_recovery_20261027/REPRODUCE.md), [bulk hashes](../results/anchor_site_recovery_20261027/GENERATED_MANIFEST.json), [preservation](../results/anchor_site_recovery_20261027/PRESERVATION.json), [closeout](../results/anchor_site_recovery_20261027/CLOSEOUT.json). Commit and push are confined to side/anchor.

NEXT: {NEXT} This needs new owner/orchestrator direction and is not started here. The suppression-counter task remains retired.
'''
    write(ROOT/'notes/ANCHOR_SITE_RECOVERY_20261027.md',note)
    summary=f'''# Pending anchor Tier1 rows — October 27, 2026

The fixed reader-anchored ring equation and physical known-plaintext recovery work: the final frozen fresh cohort is 8/8 with reads supplied and 8/8 with no key component supplied, while exact alternative plaintexts beyond global renaming exist in 7/8 cases. Ciphertext-only recovery is {c['families']['anchor']['exact']}/8, its controls give no useful separation, and no gate protocol is ready; the next proposed synthetic task is to recover the initial deck with both banks supplied.

| Date / Tier | Hypothesis | Test and numerical result | Outcome |
| --- | --- | --- | --- |
| 2026-10-27 / Tier1 | Fixed reader anchoring creates a repeat-gap equation | 32 plants/32,864 characters;10,997 clean gaps satisfy x_b−z_a=g−1;4,002 displaced,16 accidental fits | UNCLEAR: exact synthetic mechanism verified, no Eye SIGNAL |
| 2026-10-27 / Tier1 | Known plaintext plus supplied reads identifies a legal decoder | Fresh4EN+4FI:8/8 exact,0.026–0.058s; all9 bodies re-encrypt | UNCLEAR: prerequisite passes; original entries need not be unique |
| 2026-10-27 / Tier1 | Known plaintext with no key components recovers the physical model | Initial frozen cohort7/8 at120s; revised portable fresh4EN+4FI8/8 at5.305–7.047s,180s caps | UNCLEAR: prerequisite passes; first failure preserved |
| 2026-10-27 / Tier1 | Ciphertexts uniquely identify named plaintext in anchor_site | {trials:,} exact local alternative keys;7/8 have non-renaming witnesses changing1–6/1027; all8 have full-name permutation witnesses | NOTHING for model-only uniqueness in those witnessed cases; no universal exclusion |
| 2026-10-27 / Tier1 | True unnamed tokens can be named by the frozen fourgram scorer | Development8 cases:0/8 exact,{100*naming:.2f}% characters,10s/case | UNCLEAR: rare-name limitation, no gate credit |
| 2026-10-27 / Tier1 | Joint ciphertext-only two-bank/initial-deck recovery | Fresh4EN+4FI:{c['families']['anchor']['full']}/8 complete,{c['families']['anchor']['exact']}/8 exact;180s/case;8 no-double+8 generic-anchor+8 free-cycle controls, overlapping coverage | UNCLEAR: bounded recovery UNKNOWN, no useful null separation, no gate draft |

[Full report](../ANCHOR_SITE_RECOVERY_20261027.md) and [compact receipts](../../results/anchor_site_recovery_20261027/CIPHER_AUDIT.json). Shared research-map and ledger integration belongs to the orchestrator. No Eye input access, fitted Eye key, readable Eye output, new SIGNAL, Tier2 or gate credit; suppression counter stays retired.

NEXT: {NEXT} New direction required; not started.
'''
    write(ROOT/'notes/pending/anchor_IDEAS_ROWS.md',summary)

def finalize():
    R.clock('Before final source/answer-seal verification')
    original=R.read(OUT/'STAGE2_PROTOCOL.json')
    v1=next(p for p in original['sources'] if p['path'].endswith('.cpp'))
    assert R.pin(ROOT/'scripts/anchor_site_native_v1_20261027.cpp')['sha256']==v1['sha256']
    portable=R.read(OUT/'PORTABLE_STAGE2_PROTOCOL.json')
    assert R.pin(ROOT/'scripts/anchor_site_known_20261027.cjs')['sha256']==portable['sources'][0]['sha256']
    cipher=R.read(OUT/'CIPHER_PROTOCOL.json')
    for name,snapshot in zip(['anchor_site_cipher_20261027.cjs','anchor_site_naming_20261027.cjs','anchor_site_recovery_20261027.cjs'],cipher['frozen_sources'][:3]):
        assert R.pin(ROOT/'scripts'/name)['sha256']==snapshot['sha256']
    def functions(p):
        text=Path(p).read_text(encoding='utf8');tree=ast.parse(text)
        return {node.name:ast.get_source_segment(text,node) for node in tree.body if isinstance(node,ast.FunctionDef)}
    current=functions(ROOT/'scripts/anchor_site_recovery_20261027.py')
    frozen_cipher=functions(cipher['frozen_sources'][3]['path'])
    frozen_portable=functions(portable['sources'][2]['path'])
    compared=[]
    for names,old in [(['cipher_queue','partial_replay','naming_controls'],frozen_cipher),
                      (['portable','repeat_votes','infer_deck','encrypt','decrypt'],frozen_portable)]:
        for name in names:assert current[name]==old[name],name;compared.append(name)
    for p in R.read(OUT/'CIPHER_INPUT_HASHES.json')['inputs']:assert R.pin(p['path'])==p
    for p in R.read(OUT/'SCOPE.json')['shared_preservation']:assert R.pin(p['path'])==p
    journal=[json.loads(line) for line in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    assert all(0<=r['used_seconds']<14400 for r in journal)
    scripts=['anchor_site_recovery_20261027.py','anchor_site_closeout_20261027.py',
             'anchor_site_recovery_20261027.cjs','anchor_site_known_20261027.cjs',
             'anchor_site_cipher_20261027.cjs','anchor_site_naming_20261027.cjs',
             'anchor_site_identifiability_20261027.cjs','anchor_site_recovery_20261027.cpp',
             'anchor_site_native_v1_20261027.cpp']
    R.put(OUT/'CLOSEOUT.json',dict(status='Research complete; final staging/artifact check/commit/push follow',
        branch=R.run(['git','branch','--show-current']).strip(),clock=R.clock('Research/documentation/source verification complete'),
        cap_seconds=14400,gate_ready=False,gate_protocol_drafted=False,eye_input_access=False,
        primary_algorithms_byte_equal_to_freeze=True,controller_functions_unchanged=compared,
        original_native_source_preserved=True,all32cipher_input_hashes_unchanged=True,shared_files_unchanged=True,
        recorded_checkpoints_within_awake_cap=len(journal),
        validation=dict(stage1_characters=32864,clean_gap_equalities=10997,known_plaintext_selected_keys=16,
            known_plaintext_characters_independently_replayed=16432,cipher_selected_characters_independently_replayed=32864,
            map_tests=11,map_tests_pass=11,owned_node_syntax='PASS on all5 JS files',owned_python_ast='PASS'),
        source_pins=[R.pin(ROOT/'scripts'/p) for p in scripts],
        next=NEXT,restrictions='No new scientific stage, actual Eye run or gate attempt after this closeout.'))
    print('Frozen algorithm/source, all32input hashes and shared-file preservation PASS')

if __name__=='__main__':
    if sys.argv[1]=='artifacts':artifacts()
    elif sys.argv[1]=='report':report()
    elif sys.argv[1]=='finalize':finalize()
