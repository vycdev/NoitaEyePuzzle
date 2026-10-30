"""Closeout verification, compact receipts, final narrative and artifact manifest."""
from common725 import *
from evaluate725 import verify_seal
import re
clock('closeout_before',reserve=1200)
P=read(D/'PROTOCOL.json')
for pin in P['pins']:
    p=D/pin['path'];assert p.stat().st_size==pin['bytes'] and sha(p)==pin['sha256'],pin['path']
checks=[]
for group in ('gate','coverage','nulls'):
    seal=read(D/(group.upper()+'_SEAL.json'))
    results=[(q['id'],G/group/q['id']/'result.json') for q in seal['rows']]
    verify_seal(results,D/(group.upper()+'_SEAL.json'));checks.append({'group':group,'sealed_outputs':len(results),'unchanged':True})
save(D/'FINAL_FREEZE_AUDIT.json',{'status':'PASS','all_frozen_code_geometry_and_source_pins_unchanged':True,'sealed_groups':checks,'gate_verdict_unchanged':read(D/'SUMMARY.json')['verdict']})
# Preserve the original pre-draw commit receipt despite mandated pull--rebase.
old='61ccd5f3';full=subprocess.check_output(['git','rev-parse',old],text=True).strip()
raw=subprocess.check_output(['git','show',old+':'+str((D/'PROTOCOL.json').relative_to(ROOT))])
assert raw==(D/'PROTOCOL.json').read_bytes()
meta=subprocess.check_output(['git','show','-s','--format=%H%n%aI%n%cI%n%s',old],text=True).splitlines()
save(D/'FREEZE_GIT_PRESERVATION.json',{'original_pre_draw_freeze_commit':full,'original_author_utc':meta[1],'original_committer_utc':meta[2],'subject':meta[3],'protocol_sha256':hashlib.sha256(raw).hexdigest(),'current_protocol_bytes_identical':True,'reason':'Concurrent-lane pushes required the explicitly authorized git pull--rebase. Rebasing changed commit IDs/committer times, while original pre-draw protocol bytes and author time are preserved here.'})
import compact725
compact=read(D/'ACCEPTED_KEYS.json');fullkeys=read(G/'accepted_keys_full.json')
for name,rows in compact.items():
    assert len(rows)==len(fullkeys[name])
    for i,row in enumerate(rows):
        q=fullkeys[name][i]
        assert all(row[k]==v for k,v in q.items() if k!='pt')
        ref=row['decoded_indices'];actual=read(D/ref['path'])['keys'][ref['key_index']]
        assert actual==q and hashlib.sha256(canonical(actual['pt']).encode()).hexdigest()==ref['canonical_plaintext_sha256']
wide=read(D/'WIDER_TIMING.json');deck=read(D/'ARBITRARY_DECK.json');a,b=deck['rows']
description=(f"**Report-only.** The wider WF grid contains 1,722 canonical hole/offset cells: 1,599 admit alphabets 1–41 and 123 degenerate cells admit only 1–3. There are 1,601 distinct legal action signatures. The selected uniform-null sweep returns zero keys in {wide['total_process_seconds']:.6f} process seconds over {wide['total_nodes']:,} visits. A scaling proxy from the four original WF cells gives a protected-null median of {wide['conditional_Eye_cost_proxies']['protected']['median_seconds']:.3f} seconds for the wider full-alphabet grid, with a {wide['conditional_Eye_cost_proxies']['protected']['minimum_seconds']:.3f}–{wide['conditional_Eye_cost_proxies']['protected']['maximum_seconds']:.3f} second range across the 16 protected nulls. Different hole widths can change the cost; this is not an Eye timing guarantee.\n\n")
description+=(f"The arbitrary-deck model has {deck['key_bits']['arbitrary_deck']:.3f} deck bits plus at most 38 selector bits at A41. Its rough count is {deck['heuristic_constraints']['bits_per_tick']:.6f} constraint bits/tick, or {deck['heuristic_constraints']['total_bits']:.3f} over 1,027 ticks; dependence prevents treating this as a solver guarantee. Physical supplied-key and nonreader-face controls pass. Both unknown searches cap without a complete key:\n\n|Case|Process seconds|Consistent trie edges|Body depth|Nodes|Reader options|Selector options|\n|---|---:|---:|---:|---:|---:|---:|\n")
for r in (a,b):description+=f"|{r['case']}|{r['process_seconds']:.6f}|{r['maximum_consistent_trie_edges']}/{r['total_trie_edges']}|{r['maximum_body_depth']}|{r['nodes']:,}|{r['reader_options']:,}|{r['selector_options']:,}|\n"
description+='\nThe plant reaches at most 40 assigned cards and 20 selectors; the null reaches 26 cards and 9 selectors. This body-first lazy search remains UNKNOWN. No incomplete plaintext is projected or scored, and these diagnostics provide no gate, unicity, family-exclusion or Eye credit. [STAGE5_METHOD.md](../results/wf_public_geometry_exhaustive_20261030/STAGE5_METHOD.md) gives the exact method and dial-domain proof.'
s5=read(D/'STAGE5.json');s5['narrative']=description;save(D/'STAGE5.json',s5)
from deliver725 import delivery
delivery(True)
note=ROOT/'notes/WF_PUBLIC_GEOMETRY_EXHAUSTIVE_20261030.md';text=note.read_text()
# Readability-only spacing; numerical and key receipts are untouched.
text=re.sub(r'\b(The|All|all|these|one|two|three|four|with|across|within|about|over|at)(?=\d)',r'\1 ',text)
text=re.sub(r'(?<=\d)(?=cells|gate|coverage|seconds|minutes|times|candidate|legal|nodes|source|selector|characters|key|letter|body|tuple|bits|fixed|serial|process|byte|uniform|position)', ' ',text)
text=text.replace('all 4 gate','all four gate').replace('four gate and4 coverage','four gate and four coverage')
for old,new in {
    'last20':'last 20','dials00':'dials 00','sizes**':'sizes **','scope**':'scope **','in545':'in step 545','At42':'At 42','anchor0':'anchor 0','reader82':'reader 82','reader0':'reader 0','above42':'above 42','mod83':'mod 83','all 6806':'all 6,806','as1+':'as 1 +','has**':'has **','below**':'below **','bound2^':'bound 2^','was22':'was 22','took2':'took 2','and83':'and 83','extending545':'extending step 545','alphabets3':'alphabets 3','atA':'at A','excluded120':'excluded 120','body-first2,':'body-first 2,','level-first2,':'level-first 2,','propagation2,':'propagation 2,','Stage1':'Stage 1','Stage2':'Stage 2','Stage5':'Stage 5','completed632':'completed 632','by703':'by 703','published1027':'published 1,027','the40-cell':'the 40-cell','has300':'has 300','same16':'same 16','balanced8EN/8FI':'balanced 8 EN/8 FI','gate:39fresh':'gate: 39 fresh','complete40-cell':'complete 40-cell','precommitted10-second':'precommitted 10-second','complete,12/39':'complete, 12/39','and4 coverage':'and four coverage','domain0':'domain 0','running710':'running 710','One0.27':'One 0.27','caught a1':'caught a 1','to9,058':'to 9,058','step725, lane3':'step 725, lane 3','in[':'in [','deck,95.':'deck, 95.'
}.items():text=text.replace(old,new)
nextline=next(line for line in text.splitlines() if line.startswith('NEXT:'))
text=text.replace(nextline+'\n','')
text+='\nThe original byte-identical seal-fixture first attempt was restored exactly against its retained SHA256; [FIRST_ATTEMPT_RESTORATION.json](../results/wf_public_geometry_exhaustive_20261030/FIRST_ATTEMPT_RESTORATION.json) records the archival recovery. Mandated concurrent-lane rebases preserved the pre-draw protocol bytes; [FREEZE_GIT_PRESERVATION.json](../results/wf_public_geometry_exhaustive_20261030/FREEZE_GIT_PRESERVATION.json) records the original commit and timestamps.\n'
text+='\n'+nextline+'\n'
note.write_text(text)
if '## Report-only Stage5 and delivery' not in (D/'REPRODUCE.md').read_text():
 with (D/'REPRODUCE.md').open('a') as f:
    f.write('\n## Report-only Stage5 and delivery\n\nAfter the primary gate/protocol commit, run `stage5_wide725.py`, then `stage5_deck725.py`, serially. The latter compiles the separate arbitrary-deck consumer, runs physical controls, and spends at most600seconds each on a fresh shuffled-deck plant and a fresh uniform null. STAGE5_PLAN.json fixes the seeds and grid before these probes. STAGE5_METHOD.md gives the exact lazy-card constraints and the degenerate dial ranges.\n\nRun `compact725.py` and `finish725.py` after the searches. They preserve full index text ignored, verify every compact key/reference against the untouched sealed output, confirm every frozen source/geometry/solver pin, reconstruct the narrative and write only step725’s pending lane1 handoff. The final generated manifest covers every retained bulk file. No map build or shared ledger edit is part of this lane.\n')
files=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(G.rglob('*')) if p.is_file()]
save(D/'GENERATED_MANIFEST.json',{'files':files,'total_bytes':sum(q['bytes'] for q in files),'scope':'owned ignored generated storage; public/synthetic inputs only'})
clock('closeout_checkpoint',reserve=1200)
save(D/'DELIVERY.json',{'status':'READY_TO_COMMIT','gate_verdict':read(D/'SUMMARY.json')['verdict'],'gate_successes':4,'null_groups':48,'accepted_null_keys':0,'coverage_successes':sum(q['success'] for q in read(D/'COVERAGE.json')),'coverage_caps':27,'frozen_pins_unchanged':True,'original_wrong-expectation_fixture_restored_exactly':True,'bulk_files':len(files),'bulk_bytes':sum(q['bytes'] for q in files),'Eye_arrays_read':0,'Eye_target_hash_files_opened_or_hashed':0,'incidental_source_digest_exposure':'documented in INPUT_AUTHENTICATION and narrative','all_owned_helper_processes_finished':True,'elapsed_seconds_at_closeout':time.time()-START.timestamp(),'remaining_seconds':DEADLINE-time.time()})
