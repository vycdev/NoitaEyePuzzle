"""Read-only scientific audit, compact report and owned artifact manifest."""
from m61b_common import *
import subprocess
def certify(cert,parent,child):
 validate_framing(parent);validate_framing(child);assert parent!=child
 assert digest(parent)==cert['parent_sha256'] and digest(child)==cert['null_sha256'];perm=cert['permutation'];assert sorted(perm)==list(range(83))
 for b in range(9):
  assert collections.Counter(parent[b])==collections.Counter(child[b]);assert parent[b][:OPEN[b]+1]==child[b][:OPEN[b]+1];assert all(x!=y for x,y in zip(child[b],child[b][1:]))
 for h in cert['witnesses']:
  i,j=h['body_pair'];s,t=h['starts'];n=h['length'];a=child[i][s:s+n];b=child[j][t:t+n]
  f={};rev={}
  for x,y in zip(a,b):assert f.setdefault(x,y)==y and rev.setdefault(y,x)==x
  assert n-len(set(a))==h['repeat_strength'] and sum(x==y for x,y in zip(a,b))==h['literal']
  for body,start in [(i,s),(j,t)]:
   assert child[body][start:start+n]==[perm[x] for x in parent[body][start:start+n]]
   for pos in [start-1,start+n]:
    if 0<=pos<L[body]:assert child[body][pos]==parent[body][pos]
def audit():
 checkpoint('stage5_before_audit');start=time.monotonic();fr=read(R/'EYE_FREEZE.json')
 for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('FROZEN_PIN_CHANGED',p)
 for p,h in fr['binaries'].items():assert sha(G/p)==h
 for p,h in fr['tables'].items():assert sha(G/'tables'/p)==h
 assert sha(G/'lm27.npy')==fr['lm_sha256']
 seals=0;nulls=0;residuals=0;admitted=0
 from m61b_models import encode,SIZES
 for kind in ['PILOT','GATE']:
  for m in SIZES:
   seal=read(R/f'{kind}_{m}_OUTPUT_SEAL.json');manifest=read(R/f'{kind}_{m}_INPUT_COMMITMENT.json')
   for row in manifest['inputs']:assert sha(G/'inputs'/f'{row["label"]}.json')==row['sha256']
   for row in seal['rows']:assert sha(G/'outputs'/f'{row["label"]}.json')==row['sha256'];seals+=1
   for cert in read(R/f'{kind}_{m}_NULL_CERTIFICATES.json')['rows']:
    label=cert['label'];certify(cert,read(G/'inputs'/f'{label}_PLANT.json')['ciphertext'],read(G/'inputs'/f'{label}_NULL.json')['ciphertext']);nulls+=1
   for row in read(R/f'{kind}_{m}_EQUIVALENCE.json')['rows']:
    if row['residual']:assert row['nontrivial_class_proven'] and row['both_legal_full_reencrypt'];residuals+=len(row['residual'])
 from m61b_eye import INPUT,EXPECTED
 assert sha(INPUT)==EXPECTED;parent=read(INPUT)['ciphertext']
 for row in fr['rows']:
  m=row['model'];folder=G/f'eye_{m}'
  for row2 in read(R/f'EYE_{m}_OUTPUT_SEAL.json')['rows']:
   assert sha(folder/f'{row2["label"]}_OUTPUT.json')==row2['sha256'];seals+=1
  for i,cert in enumerate(read(R/f'EYE_{m}_NULL_CERTIFICATES.json')['rows']):certify(cert,parent,read(folder/f'NULL{i}_INPUT.json')['ciphertext']);nulls+=1
  o=read(folder/'PARENT_OUTPUT.json');reported=read(R/f'EYE_{m}_RESULT.json');assert reported['legal']==o['stats']['legal'] and reported['v3_admitted']==len(o['accepted_indices']);admitted+=reported['v3_admitted']
  assert len(reported['recounts'])==5 and all(x['label']=='PASS' for x in reported['recounts'])
 for row in read(R/'ALL_EYE_OUTPUTS_SEAL.json')['rows']:assert sha(R/f'EYE_{row["model"]}_OUTPUT_SEAL.json')==row['seal_sha256']
 for row in read(R/'PROFILE_RESULTS.json')['rows']:
  assert all(x['status']=='EXHAUSTIVE' for x in [row['eyes']]+row['nulls']);assert len(row['null_certificates'])==4
 write(R/'FINAL_AUDIT.json',dict(label='PASS',original_framed933_sha256=EXPECTED,frozen_code_model_source_documents_and_tables_unchanged=True,sealed_outputs_verified=seals,actual_null_certificates_independently_rechecked=nulls,synthetic_equivalent_residual_characters=residuals,parent_v3_admitted=admitted,eye_calls=50,profile_calls=100,all_profile_calls_exhaustive=True,old_eye_runners_not_imported_or_run=True))
 charge('stage5_audit',time.monotonic()-start);checkpoint('stage5_audit_complete',seals=seals,nulls=nulls)
def report():
 checkpoint('stage5_before_report');cost={x['model']:x for x in read(R/'COST.json')['rows']};pilots={x['model']:x for x in read(R/'PILOT_RESULTS.json')['rows']};gates={x['model']:x for x in read(R/'GATE_RESULTS.json')['rows']};eyes={x['model']:x for x in read(R/'EYE_RESULTS.json')['rows']};profiles=read(R/'PROFILE_RESULTS.json')['rows'];labels=collections.Counter(x['label'] for x in profiles)
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();charged=sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines());assert elapsed<4500
 charge('conservative_all_awake_overhead',max(0,elapsed-charged));write(R/'BUDGET.json',dict(start_utc=START.isoformat(),report_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed,awake_cap=12600,conservative_machine_seconds=elapsed,machine_cap_seconds=4500,accounting='Conservatively charge every elapsed awake second, including coding/reading/network/git and all otherwise uncharged generation/helpers. One numerical worker; all helpers serial.',workers=1))
 commit=read(R/'EYE_ACCESS_RECEIPT.json')['committed_and_pushed_freeze'];qual=sum(x['qualifying'] for x in gates.values());exact=sum(c==1027 for x in gates.values() for c in x['correct']);nonexact=qual-exact
 table=['# Legality-depth profile, diagnostic only\n','Depth counts legal framed symbols from each independent body reset. Different maxima can use different keys. Failure position is the zero-based index equal to depth. Nulls are that machine\'s four certified938/943 Eye-parent nulls; this does not cross-profile every other machine\'s null draws.\n','|Machine|Body|Eye|Null0|Null1|Null2|Null3|Eye first failure|Null0..3 first failures|Label|','|---|---|---:|---:|---:|---:|---:|---|---|---|']
 for row in profiles:
  for b in range(9):
   vals=[row['machine'],b,row['eyes']['rows'][b]['depth']]+[n['rows'][b]['depth'] for n in row['nulls']]+[','.join(row['eyes']['rows'][b]['first_failure']),'; '.join(','.join(n['rows'][b]['first_failure']) for n in row['nulls']),row['label']]
   table.append('|'+ '|'.join(map(str,vals))+'|')
 (R/'PROFILE_TABLE.md').write_text('\n'.join(table)+'\n')
 txt=f'''# M61 completion, owner gates, Eye runs and legality depths — step943, lane2

No readable Eye text appeared. All ten frozen M61 machines pass their owner gates and their single authorized Eye runs are EYE_EMPTY: zero legal keys, zero v3 admissions, zero legal/admitted keys in all40 certified Eye-parent nulls. Every production and independent recount call is exhaustive, with no cap or blocked null. The requested C5 map screen was neither rerun nor replaced.

Start2026-11-02T21:29:25Z. Report checkpoint{datetime.datetime.now(datetime.timezone.utc).isoformat()}; {elapsed:.1f} awake seconds of12,600. Conservative numerical charge{elapsed/60:.3f} machine minutes of75: EVERY elapsed awake second is charged, including implementation, public downloads, git and otherwise uncharged helper work. One numerical worker, no subagents, serial helpers and repository-local temporary/cache/bulk storage. [CLOCK](../results/m61_gate_eye_20261102/CLOCK.jsonl), [BUDGET](../results/m61_gate_eye_20261102/BUDGET.json).

Stage0 pins HEAD{read(R/'PINS.json')['head']},940 PROPOSALS_FREEZE and unchanged model SHA89ec9291285dc6f182c8c92afa9476f7d896a2be9a8e1b49cab7dba94d1932a1, all requested934/938 gate/Eye documents and917 A27v3 cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69. All60 of940's known-key packets replay exactly from their published seeds, with exact plaintext/ciphertext digests and literal inverses. The new model copy changes only the owned common-module import; no940 equation, key domain or model file is changed. [PINS](../results/m61_gate_eye_20261102/PINS.json), [CONTROL_REPLAY](../results/m61_gate_eye_20261102/CONTROL_REPLAY.json).

Stage1 times one actual full-domain whole-key cost call per machine on a fresh PG1342 map plant, without crib or naming hints. Affine namings number6806; the27 source shifts are exhaustively counted after legal internal-stream recovery and algebraically rejected together for impossible streams. No map/source/seed/key is solver input. Only completed legal texts reach unchanged A27v3, then904 T-only4gram descending and numeric-key ascending.120s or10000 ngram-pass capacity is incomplete. All ten are COST_READY. PILOT uses fresh PG345/1260; source seeds943000000+100j+i, key943010000+100j+i, null943020000+100j+i. All20 source plants have18/18 literal copied relations and36/36 exact opening forks checked before solving. Both plants qualify in every machine; all20 actual904/759 nulls are empty. Source books are disjoint from934/938/940 and no packet is replaced. [COST](../results/m61_gate_eye_20261102/COST.json), [PILOT_RESULTS](../results/m61_gate_eye_20261102/PILOT_RESULTS.json), [SOURCES](../results/m61_gate_eye_20261102/SOURCES.json).

Independent action construction imports no production model/search code and exactly matches all137,133 state/letter actions,11,382,039 permutation cells and137,133 transitions. Production maintains inverse positions; the independent census reverses every loop and maintains a forward deck, with separately constructed action tables and scalar v3 features. Both agree on full counts, two64-bit fingerprints, exact retained ngram-pass key/text/decision sets and selected outputs; every admitted key re-encrypts through the original literal Python equations. Fingerprints are compact probabilistic audits of the full legal set, not mathematical set-identity proofs. Same-executor procedural answer separation is disclosed; it is not OS-enforced blinding. [INDEPENDENT_ACTION_CONTROLS](../results/m61_gate_eye_20261102/INDEPENDENT_ACTION_CONTROLS.json).

Stage2 proves all45 pairs ciphertext-inequivalent, using a legal framed synthetic ciphertext from one machine with zero preimages over the other machine's complete finite domain; both censuses agree and no language filter defines membership. This is an emitter-class counterexample, not a universal natural-source statement. Four fresh gate books PG2701/2591/768/2600 use source943200000+100j+i, key943210000+100j+i, null943220000+100j+i. GATE_M61_ID documents freeze each gate before generation, retaining934/938's map, owner success,120s/call, null and scoring rules. All80 gate outputs are sealed GLOBALLY before any grading. {qual}/40 plants qualify, {exact} exact and {nonexact} nonexact; the latter have explicit residual positions and two legal keys re-encrypting all1027 values identically. N3 plant0 has no v3 admission and correctly counts as failure; its other3 qualify. Every one of40 gate nulls has zero admitted text. [EQUIVALENCE](../results/m61_gate_eye_20261102/EQUIVALENCE.json), [GATE_RESULTS](../results/m61_gate_eye_20261102/GATE_RESULTS.json).

|Machine|Literal keys|Full cost seconds|Pilot correct /1027|Gate correct /1027|Gate qualifying|Eye legal /v3|Null legal, each4|
|---|---:|---:|---|---|---:|---|---|
'''
 for m in cost:txt+=f'|{m}|{cost[m]["domain"]:,}|{cost[m]["seconds"]:.6f}|{pilots[m]["correct"]}|{gates[m]["correct"]}|{gates[m]["qualifying"]}/4|{eyes[m]["legal"]}/{eyes[m]["v3_admitted"]}|{eyes[m]["null_legal"]}|\n'
 txt+=f'''
Stage3 EYE_RUN_M61 and all runtime/model/language/table pins were committed AND pushed as **{commit}** before first Eye read/hash. Reserved predictions and the depth rule were written first. Only the read-only authenticated933 framed JSON was opened, SHA25692163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. No adapter/raw input or933/938 Eye runner was used. All40 Eye-parent nulls, seeds943900000+4j+i, are certified before any search. Exactly50 production calls, one parent and four nulls per machine, are globally sealed before interpretation; all50 independent recounts agree. Affine namings admitting full legal decodes0/6806, internal streams0 and replay failures0 for each parent. With zero legal keys there are no top-three legal texts or admitted texts to quote. [EYE_RUN_M61](../results/m61_gate_eye_20261102/EYE_RUN_M61.md), [EYE_RESULTS](../results/m61_gate_eye_20261102/EYE_RESULTS.json), [EYE_CANDIDATES](../results/m61_gate_eye_20261102/EYE_CANDIDATES.md).

Stage4 uses a NEW prefix-only instrument, never the old one-shot runners. It profiles each of938's ten M60 machines and all ten Eye-run M61 machines on the framed eyes and that machine's four matched certified938/943 nulls:100 exhaustive profile calls. The40 historical938 nulls are reconstructed from original seeds and exactly match their original certified digests. Twenty no-double fault controls and twenty full-prefix positive controls pass before the Eye freeze. The profiler emits no key, source text, score or candidate and changes nothing. Each body resets independently; its maximum can use a different key/naming from other bodies, so these are per-body bounds rather than joint-key survival.

The pre-access rule compares Eye depth to the MAXIMUM of four null depths per body: EYES_DEEPER requires at least6 positive differences and no negative difference; LIKE_NULLS requires every absolute difference<=2; otherwise MIXED. Results: **{dict(labels)}**. Opening forks cannot separately fail on legal prefixes in these deterministic injective same-reset emitters: equal ciphertext prefixes force equal source prefixes, while distinct fork ciphertexts force distinct source symbols. No-double is checked directly. An impossible first symbol is body reset; a later impossible inverse is ordinary transition. The complete per-body Eye and four-null depth/failure counts are in [PROFILE_TABLE](../results/m61_gate_eye_20261102/PROFILE_TABLE.md) and [PROFILE_RESULTS](../results/m61_gate_eye_20261102/PROFILE_RESULTS.json). The null kernel fixes the opening prefixes, so many matching depths are forced by construction; these labels are descriptive, not a powered fresh discriminator. All180 Eye-body maxima are6–15 symbols and fail at an ordinary transition. These diagnostics are calibration, select/prune/change nothing, and any future model designed from them requires a fresh owner gate.

|Machine|Eye legal-prefix depths, bodies0..8|Depth label|
|---|---|---|
'''
 for r in profiles:txt+=f'|{r["machine"]}|{[x["depth"] for x in r["eyes"]["rows"]]}|{r["label"]}|\n'
 txt+='''
One report adapter failed after A1 pilot outputs had been sealed, before any answer reveal: duplicate dictionary field label. Rename the receipt field only, preserve the original source and resume the sealed output without a production rerun. No scientific control failed. Before gates the reverse census was strengthened with independently reconstructed IDENTICAL tables; original pilot source/binary revisions are retained under ignored generated/ with matching freeze hashes. The additional naming-report entry point changes no census computation. REPAIRS.json preserves both changes. No source, model, seed, score, selection or threshold was retuned. The copied null wrapper retains its inherited harmless extra EOF blank line; its frozen bytes are preserved.

The exact finite machines fail before language grading. This settles only their frozen A27 source, affine output naming, reset and933 framing, not arbitrary namings, languages, machines or cipher families. No new cipher SIGNAL or Tier2 promotion. Shared IDEAS/README/AGENTS/maps, every934/938/940 file and other pending files are untouched. No private fixture/historical Eye answer/raw Eye, game/save/login, external research post/contact, package/global install, other-clone write, other-process intervention, system/power/event-log or settings action. There are no remaining helpers.

Reproduce synthetic work in a NEW owned output directory by changing only m61b_common's R/START, then run m61b_run.py stage0, build, pilots; m61b_independent.py; m61b_run.py equivalence, gates. The model copied from940 must remain byte-identical except its common import; all exact seeds, normalized corpus hashes and frozen settings are committed. Public Gutenberg normalization/fetch and T-only LM construction are in the owned source/readability modules; the940 public normalized files and LM can be copied read-only, or rebuilt by fetch plus model(). Rebuild the two libraries with clang++ -O3 -std=c++17 -dynamiclib m61b_native.cpp, and m61_null_kernel.cpp+m61_null_detect.cpp. Python3.12/numpy, clang++ and standard library only. Mach-O binary hashes also depend on exact build path/toolchain. Bulk arrays, answers, corpora, candidate sets, tables and executables remain ignored, with hash/size manifest. Never rerun m61b_eye.py execute; audit the sealed outputs. The new profiler may be replayed diagnostically without keys/text, using its frozen rule.

NEXT: Synthetically gate one bounded projective-output-naming transducer, paying every naming parameter in the full key domain.
'''
 (ROOT/'notes/M61_GATE_EYE_20261102.md').write_text(txt)
 (R/'EYE_TOP3.md').write_text('# All-legal Eye texts\n\nEvery parent has zero legal keys. No top-three legal text exists.\n')
 pending='''# Step943 Tier1 rows for lane1 folding

All ten frozen M61 machines passed their owner gates, but their authorized single Eye runs and all40 certified null runs admitted zero legal keys or readable text. A new frozen legality-depth profile compared all ten M60 and ten M61 machines with their matched938/943 nulls without selecting or changing anything.

|Tier|Machine|Cost seconds|Pilot|Gate|Eye|Evidence|
|---|---|---:|---|---|---|---|
'''
 for m in cost:pending+=f'|1|M61 {m}|{cost[m]["seconds"]:.6f}|2/2 >=98%+equivalent|{gates[m]["qualifying"]}/4 GATE_PASSES|EYE_EMPTY,0 legal,0 v3;4 nulls0|notes/M61_GATE_EYE_20261102.md; results/m61_gate_eye_20261102/EYE_{m}_RESULT.json|\n'
 pending+=f'|1|M60/M61 frozen per-body legality-depth diagnostic|100 exhaustive calls|20 positive+20 no-double controls pass|Diagnostic only|{dict(labels)}; no keys/text emitted|results/m61_gate_eye_20261102/PROFILE_TABLE.md|\n'
 (ROOT/'notes/pending/step943_IDEAS_ROWS.md').write_text(pending)
 manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(G.rglob('*')) if p.is_file()]
 write(R/'GENERATED_MANIFEST.json',dict(files=manifest,regeneration='See notes/M61_GATE_EYE_20261102.md. Synthetic reproduction only; NEVER rerun one-shot Eye execute.'))
 checkpoint('stage5_report_complete',profiles=dict(labels),gate_qualifying=qual,gate_exact=exact)
if __name__=='__main__':audit();report()
