#!/usr/bin/env python3
"""Rule-specific synthetic freeze, authenticated by unchanged947 entry points."""
from h3a27963_common import *
setup()
from a27_eye947_recount import gate_audit
from a27_eye947_eye import SEEDS

def freeze(rule):
 checkpoint('freeze_'+rule+'_before');t=time.monotonic()
 assert not(G/f'eye_{rule}/RUN_STARTED.json').exists()
 gate=gate_audit(rule);assert gate['gate_pass'];save(R/f'GATE_COLLECTOR_{rule}.json',gate)
 save(R/f'FROZEN_COLLECTOR_{rule}.json',read(G/f'gate_{rule}/RESULT.json'))
 save(R/f'GATE_OUTPUT_SEAL_{rule}.json',read(G/f'gate_{rule}/ALL_OUTPUTS_SEALED.json'))
 v=read(R/f'RUNNER_VALIDATION_{rule}.json');assert v['label']=='RUNNER_VALIDATED'
 for row in v['rows']:assert row['correct']==1027 and row['result']['null_counts']==[0]*4 and all(s['complete']for s in row['searches'].values())
 files={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('a27_eye947_*'))if p.is_file()}
 files.update({str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('h3a27963_*'))if p.is_file()})
 for name in ['PINS.json','BOOK_PINS.json','STANDIN_PLAN.json','NULL_BUILD.json','COUNT_CONTROLS.json','CAP_CONTROL.json',f'GATE_COLLECTOR_{rule}.json',f'FROZEN_COLLECTOR_{rule}.json',f'GATE_OUTPUT_SEAL_{rule}.json',f'RUNNER_VALIDATION_{rule}.json']:
  files[str((R/name).relative_to(ROOT))]=sha(R/name)
 auth=dict(authorized_rules=[rule],files=files,null_seeds=SEEDS,search_cap_seconds=900,numerical_workers=1,before_rule_eye_access=True,gate_sha256=sha(R/f'GATE_COLLECTOR_{rule}.json'),validation_sha256=sha(R/f'RUNNER_VALIDATION_{rule}.json'))
 save(R/'AUTHORIZATION.json',auth);save(R/f'AUTHORIZATION_{rule}.json',auth)
 text=f'''# Step963 frozen conditional A27 Eye authorization: {rule}

Owner/orchestrator step963 authorizes one ciphertext-only Eye attempt for this rule only after the946 gate and947 synthetic runner validation pass and this freeze is pushed. Before this freeze, the owner-directed Stage0 only authenticated the raw/framed byte hashes. No Eye packet was parsed or fitted for this rule. Earlier rules may have an authenticated shared input cache; this rule may use it only after its own push.

Gate: {gate['label']}; plant characters {[g['correct']for g in gate['grades']if g['kind']=='PLANT']} /1027; null accepted keys {[g['accepted_keys']for g in gate['grades']if g['kind']!='PLANT']}. Collector SHA {sha(R/f'GATE_COLLECTOR_{rule}.json')}; frozen946 collector SHA {sha(ROOT/'scripts/a27_speed946_jobcollect.py')}; independent947 collector SHA {sha(ROOT/'scripts/a27_eye947_gatecollect.py')}. All accepted gate keys physically decrypt and re-encrypt exactly.

Runner validation: two separately seeded parents exact1027/1027, four certified nulls per parent complete and empty. Seeds and books are the unchanged947 STANDIN_PLAN contract. Validation SHA {sha(R/f'RUNNER_VALIDATION_{rule}.json')}. Runner SHA {sha(ROOT/'scripts/a27_eye947_eye.py')}; null builder SHA {sha(ROOT/'scripts/a27_eye947_eyenulls.py')}; adapter source933 SHA {sha(ROOT/'scripts/c1k1_eye_frame933.py')}; independent recount SHA {sha(ROOT/'scripts/a27_eye947_recount.py')}. All other package, configuration, engine, model, book and runner pins are authenticated by AUTHORIZATION_{rule}.json and PINS.json.

Alphabet abcdefghijklmnopqrstuvwxyz plus SPACE; full unknown27^6*82*83 nominal key space;729 keyword[0:2] partitions; affine naming; unchanged integer946 engine. Acceptance is {'unchanged full-text v3'if rule=='B2'else'LEGALITY'}. Ties maximize native four-gram score then lexicographic keyword/multiplier/offset; legality-only scores are zero. No cribs or threshold changes.

Frame933: east1,west1,east2,west2,east3,west3,east4,west4,east5; drop only original c0, retain c1 onward; lengths98/102/117/101/136/123/118/119/113. Raw source SHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08. One shared raw read; subsequent rules authenticate the cached packet only after their own pushed freeze.

Four null seeds: {SEEDS[rule]}. Byte-identical904/759/discover881 law. Certify all four before fitting: exact per-body histograms, fixed opening values, all36 first-fork relations, all18 discovered actual-parent isomorph blocks under the common injective rich bijection, protected masks/fixed positions/block boundaries, and no adjacent doubles. Construction failure ends NULL_BUILD_BLOCKED; never redraw seeds.

One numerical worker for runner validation and Eye searches. Search four nulls then parent, at most900 machine seconds per search including preparation, all729 partitions, durable chunk seals, unchanged heartbeats and one-shot sentinels. Gates may use two workers only while the long-job status is terminal or idle. Task cap14400 machine seconds and14400 awake seconds;1200-second closeout reserve. Only owned paths and accounting differ from947: its9000-used guard sees total_used-5400 to enforce this task's14400-second budget. No engine, instrumentation, null, search, tie or acceptance changes.

Exact decision rule: EYE_EMPTY requires all five searches complete and zero accepted keys. EYE_CANDIDATE requires a parent key independently decrypting/re-encrypting all1027 characters and four empty nulls; preserve every accepted key/full text/features and give a plain reading verdict. NULL_ACCEPTS takes precedence and blocks parent fitting. Any cap or missing partition is INCOMPLETE, never a rejection, with only a results-only lane3 REQUEST_DRAFT. Legality/v3 is not proof of prose. Report the existing aggregate matched-character histogram; per-body longest prefixes remain unavailable from frozen counters.

AUTHORIZATION.json and EYE_RUN947.md are path-compatibility copies of this rule's committed authorization and protocol for the unchanged947 entry point. FREEZE_PUSHED.json must point to the successfully pushed commit containing them. No rerun is authorized. No private fixture, historical Eye answer, running-job work directory, forbidden948/951 path, lane3clone, scheduler request or external research post is accessed.
'''
 (R/f'EYE_RUN963_{rule}.md').write_text(text);(R/'EYE_RUN947.md').write_text(text)
 # The already-launched controller retains952's old local receipt filename.
 # This identical compatibility alias is inside957 storage only.
 (R/f'EYE_RUN952_{rule}.md').write_text(text)
 charge('freeze_'+rule,time.monotonic()-t);checkpoint('freeze_'+rule+'_prepared')
if __name__=='__main__':freeze(sys.argv[1])
