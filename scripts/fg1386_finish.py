"""Close the FAIRGATE synthetic development run and its shared research record."""
import sys
sys.dont_write_bytecode=True
import fg1386_run as m
import json,re,hashlib
P=m.P;ROOT=m.ROOT;G=m.G;R=m.R
NEXT='Complete the public-work exclusion audit under an explicit metadata allowlist and run the frozen decoder on five sealed fresh cases.'
def blocked_gate():
 choice=m.read(R/'DECODER_CHOICE.json');m.clock('stage3_before')
 if not choice['eligible']:
  m.check('STAGE3',status='SKIPPED',reason='Chosen decoder fails the development eligibility rule',fresh_plants_generated=0,fresh_cases_decoded=0);return
 scope=m.read(R/'SOURCE_SCOPE_CHECK.json')
 p=m.packet('en0');prefixes=[sum(x>=0 for x in row) for row in p['crib']]
 assert all(all(x>=0 for x in row[:k]) and all(x<0 for x in row[k:]) for row,k in zip(p['crib'],prefixes))
 # Freeze the chosen decoder and requested gate rule. This is explicitly not a
 # completed source/generator freeze and cannot authorize plant generation.
 m.check('GATE_FREEZE',status='DECODER_FROZEN_SOURCE_AUDIT_BLOCKED',before_any_fresh_generation=True,binary=choice['binary'],source=choice['source'],adapter=m.pin(ROOT/'scripts/mc1383_eval.h'),runner=m.pin(ROOT/'scripts/fg1386_run.py'),flags=(['--fair'] if choice['fair'] else [])+(['--rowbranch','complete'] if choice['complete'] else []),experiment='frequent',beam_width=20000,beam_bytes=256<<20,rule=m.pin(m.H/'RULE_FREEZE.json'),tables=m.read(R/'BUILD.json')['tables'],seconds_per_case=1200,workers=2,threads=1,plant_protocol=dict(cards=29,law='L1249',readers=[29*x//27 for x in range(27)],names='blank',moves='unknown except structural identity row0',lengths=list(map(len,p['ciphertext'])),known_fraction='7/16',known_prefixes=prefixes,known_characters=sum(prefixes),source_requirement='Two English and two Finnish unused, alias-checked public works; same source and framing protocol as1378; complete prior-work inventory required',null='Same known-prefix-preserving suffix shuffle as1378 null_en0'),pass_rule='>=3/4 return>=1007/1027 under unchanged R2; every residual certified equivalent by legal planted/recovered keys; independent exact all-nine re-encryption; matched null returns no text or fails -2.46 floor; all five outputs sealed before answers',source_scope=m.pin(R/'SOURCE_SCOPE_CHECK.json'),generation_authorized_by_this_incomplete_freeze=False)
 m.check('STAGE3',status='BLOCKED_READ_SCOPE',decoder_eligible=True,reason=scope['reason'],first_required_outside_scope=scope['first_required_outside_scope'],fresh_plants_generated=0,fresh_cases_decoded=0,source_inventory_paths_opened=False,blocker_is_missing_implementation=False,gate_pass=False,null_verdict='NOT_RUN',no_eye_credit=True)

def report():
 assert not m.REPLAY,'REPLAY_MUST_NOT_OVERWRITE_SHARED_REPORT'
 s0=m.read(R/'STAGE0.json');s1=m.read(R/'STAGE1.json');s2=m.read(R/'STAGE2.json');c=m.read(R/'DECODER_CHOICE.json');s3=m.read(R/'STAGE3.json')
 rows=s1['rows'];elapsed=m.clock('close_before');events=m.records(R/'CHILDREN.jsonl');launches=[x for x in events if x['event']=='launch'];reaps=[x for x in events if x['event']=='reap'];assert {(x['pid'],x['tag']) for x in launches}=={(x['pid'],x['tag']) for x in reaps}
 peak=max(x.get('peak_sampled_rss_bytes',0) for x in reaps);free=min(x['free_bytes'] for x in m.records(R/'CLOCK.jsonl'));dev={x['plant']:x for x in c['rows']}
 def val(x):return '—' if x is None else str(x)
 lines=[]
 for arm,row in zip('ABC',rows):
  lines.append(f"|{arm}: {'fi1 binary unchanged' if arm=='C' else 'en1 '+('binary' if arm=='A' else 'complete')+' fair'}|{row['certificates']}|{val(row['best_correct'])}/{val(row['worst_correct'])}|{val(row['truth_S_rank'])}|{val(row['returned_correct']) if row['returned'] else 'abstain'}|{val(row['truth_first_exit_top20_depth'])}|")
 fresh='BLOCKED: required public-work exclusion inventories are outside the explicit read scope.' if s3['status']=='BLOCKED_READ_SCOPE' else 'SKIPPED: development eligibility fails.'
 text=f'''# FAIRGATE — step 1386, lane 1

**The fresh gate did not run.** {'Neither fair arm recovered en1; the unchanged 1378 binary decoder is selected.' if not c['fair'] else 'The validated fair arm is selected.'} It returns at least 98% on **{c['dev_passed']}/4 development plants**, with a clean matched null. {fresh} Readable synthetic text appeared; no Eye input was read or fitted, and this run earns no fresh recovery-gate credit.

**Stage 0 PASS** in {s0['stage_seconds']:.1f}s. Flag-off reproduces all 284,812 expansions and domain/depth SHA256 `6fe4605fe921ed37`, plus first-certificate SHA256 `2ccfabd900279b4c`. Fair binary, fair complete and brute force give the same one toy text from 102,966 candidate keys. Four full-key controls pass 36 messages/4,108 characters, covering both languages and all nine lengths. Frozen R2 independently reproduces saved en0 **1,022/1,027** and fi0 **1,027/1,027**. Complete receipts: `STAGE0.json`, `OFF_REPLAY.json`, `BASIC.json`, `RULE_CHECK.json`.

The only scheduling change is `--fair`: among frontier states within 1e-12 of the highest priority, select the least-expanded first-decision subtree; resolve equal counts by the historical order. Score, pruning, frequency order, legal rows and R2 remain fixed. The new integer fills existing state padding; the effective frontier remains 3,215 states. A Python pre-exec memory-limit attempt failed before native execution; the corrected calls retain the inherited/native limits and sampled 3 GiB RSS watchdog. No output or accuracy result preceded that correction, and the stage clock was not reset.

**Stage 1**, 900 s per call; all three official outputs sealed before grading. Best/worst counts cover retained texts (the unchanged binary mode stores the best 1,000); every top 20 R2 candidate is retained; returned witnesses and planted controls pass independent legal pull/push all-nine replay, proving any returned residual equivalent. Returned plain text and keys stay in ignored bulk.

|Arm|Certificates|Best/worst correct|Truth S rank|R2 correct /1,027|Truth exits top 20 at depth|
|---|---:|---:|---:|---|---:|
{chr(10).join(lines)}

Frontier exit means the historical S/decided/depth rank; fair popping also balances subtree expansions. Post-seal truth is annotation only; each diagnostic matches its official prefix. No exit seen in the recorded diagnostic prefix is censored, rather than proof of no later exit. `DIAGNOSTIC_ARM_*.json` gives exact ranks, depths and prefix lengths.

**Stage 2 {s2['status']}**: {s2.get('reason','fair-arm validation completed')}. Choice is **{c['chosen']}**, eligible={str(c['eligible']).lower()}. The baseline combines saved en0 {val(dev.get('en0',{}).get('returned_correct'))}, en1 {val(dev.get('en1',{}).get('returned_correct'))}, fi0 {val(dev.get('fi0',{}).get('returned_correct'))} and new fi1 {val(dev.get('fi1',{}).get('returned_correct'))}. The saved null has zero certificates and returns nothing; it is development evidence only.

**Stage 3 {s3['status']}**. The permitted `cs1356_fresh.py` source audit first requires `results/lnsrepair_1350_20261117/SOURCE_AUDIT.json` and `FRESH_SOURCES.json`; `b2_1358_fresh.py` requires `results/rowgate_1351_20261117/SOURCES.json`. Those public-work inventories are outside the named read paths; their contents were not opened. The permitted records contain no complete inventory of all previously used works and aliases. This is a rule boundary, not a missing helper or unavailable public book. `GATE_FREEZE.json` freezes the decoder/rule/budget while explicitly marking the incomplete source audit; it cannot authorize generation.

|Fresh case|Certificates / accuracy / truth rank|Verdict|
|---|---|---|
|EN0, EN1, FI0, FI1|not generated or decoded|NOT RUN|
|Matched English null|not generated or decoded|NOT RUN|

|Date|Step|Solver|Version|Known|Dev|Fresh|Per-case budget|
|---|---:|---|---|---|---|---|---|
|2026-11-17|1386|{c['chosen']} plus frozen R2|L1249, names unknown, 29 cards|7/16;449/1027|{c['dev_passed']}/4 at 98%;null clean|{s3['status']}|1,200s fresh;900s dev|

Start **2026-11-17T20:05:14Z**; research close {elapsed:.1f}/12,600 measured awake seconds. At most two single-thread numerical workers; {len(reaps)} launched children reaped, peak sampled RSS {peak/1024**2:.1f}MiB, minimum free disk {free/1024**3:.2f}GiB. All task/cache/temp/bulk writes are repository-local. No protected plants, private fixture, other-clone writes, Eye data, game/account/system changes or external research posts. Shared pending receipts and final checks are recorded in `HOUSEKEEPING.json` and `FINAL.json`.

NEXT: {NEXT}
'''
 (ROOT/'notes/FAIRGATE_20261117.md').write_text(text)
 m.check('FINAL',status='COMPLETE_PERMITTED_WORK',stage0='PASS',arms=rows,choice=c['chosen'],eligible=c['eligible'],dev_passed=c['dev_passed'],fresh_status=s3['status'],fresh_decoded=0,gate_credit=False,readable='synthetic development only',start_utc='2026-11-17T20:05:14Z',children_launched=len(launches),children_reaped=len(reaps),max_sampled_rss_bytes=peak,min_free_bytes=free,next=NEXT)




def housekeeping():
 assert not m.REPLAY,'REPLAY_MUST_NOT_EDIT_SHARED_LEDGER'
 final=m.read(R/'FINAL.json');choice=m.read(R/'DECODER_CHOICE.json');s1=m.read(R/'STAGE1.json');stage3=m.read(R/'STAGE3.json')
 pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));folded=[];chunks=[]
 for path in pending:
  data=path.read_text();folded.append(dict(file=path.name,**m.pin(path)))
  chunks.append('\n\n<!-- Folded '+path.name+' by FAIRGATE1386; original receipt in HOUSEKEEPING.json. -->\n'+data+'\n')
 passed=choice['dev_passed'];tag=choice['chosen'];arms=s1['rows'];arm_result='; '.join(x['tag']+':'+str(x['certificates'])+' certificates/'+str(x['returned_correct'])+' correct returned' for x in arms)
 summary="""We tested sharing search time between early card moves on synthetic English and Finnish puzzles.
The small exhaustive check, known-key controls, and unchanged-search replay all passed.
The chosen decoder recovered at least 98 percent of %d of four practice texts under the fixed selection rule.
Readable synthetic text appeared and the saved shuffled control stayed unreadable, but the fresh test could not audit unused books within the permitted read paths.
The next task is to complete that public-source audit and run the fresh comparison.
"""%passed
 block=f"""<!-- BEGIN_DAILY_FAIRGATE_1386 -->
## Daily summary — November 17, 2026, step 1386

{summary}<!-- END_DAILY_FAIRGATE_1386 -->

<!-- BEGIN_FAIRGATE_1386 -->
## Step 1386 — FAIRGATE

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1386-CORRECT|Fair equal-score subtree scheduling preserves toy texts and flag-off historical order.|PASS:1 toy text from102966 keys in brute/binary/complete;36 known-key messages/4108 characters;284812 expansions and first-certificate hash exact;R2 regrade1022/1027 EN,1027/1027 FI.|
|2026-11-17 /1386-FAIR|Equal-score first-decision alternatives share work and recover en1 at 98% under frozen R2.|UNCLEAR within 900s calls: {arm_result}; all three outputs sealed before grading; no model exclusion.|
|2026-11-17 /1386-ELIGIBLE|The chosen decoder passes3/4 development cases with its matched null clean.|{tag}: {passed}/4 at 98%;saved null clean;eligibility={choice['eligible']}; saved baseline results count as exposed development, not fresh trials.|
|2026-11-17 /1386-FRESH|A fresh sealed2EN+2FI+null gate validates the frozen decoder at1200s/case.|UNCLEAR: {stage3['status']};0 plants generated/decoded; required complete public-work alias inventory outside explicit read scope; no fresh/Eye credit.|

|Date|Step|Solver|Version|Known fraction|Dev result|Fresh result|Budget per case|
|---|---:|---|---|---|---|---|---|
|2026-11-17|1386|{tag} plus frozen R2|L1249, names unknown, 29 cards|7/16;449/1027|{passed}/4 at 98%;null clean|{stage3['status']}|1,200s fresh;900s dev|

[Report](FAIRGATE_20261117.md) · [Receipts](../results/fairgate_1386_20261117/)

NEXT: {NEXT}
<!-- END_FAIRGATE_1386 -->

"""
 ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();assert 'BEGIN_FAIRGATE_1386' not in old,'DO_NOT_DUPLICATE_LEDGER';ideas.write_text(block+old+''.join(chunks))
 readme=ROOT/'README.md';old=readme.read_text();new=f"""# Noita Eye Messages

**FAIRGATE: {passed}/4 development recoveries; fresh gate {stage3['status']}.** [Fair subtree scheduling](notes/FAIRGATE_20261117.md) passes the exhaustive and284812-expansion historical checks. Frozen R2 is unchanged; readable synthetic text appeared and the saved null stays clean. The complete public-work exclusion inventory is outside the named read paths, so no fresh plants were generated and no Eye recovery credit is claimed.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html) · [Receipts](results/fairgate_1386_20261117/)

"""
 old,count=re.subn(r'(?s)^# Noita Eye Messages\n\n.*?\n\n\[Ledger\].*?\n\n',new,old,count=1);assert count==1
 marker='|---|---|---|---|---|\n';assert marker in old
 old=old.replace(marker,marker+f'|2026-11-17 /1386|{tag}+R2; L1249, names unknown,29cards|7/16,449/1027|{passed}/4 dev;null clean;fresh {stage3["status"]}|1200s fresh;900s dev|\n',1)
 old=re.sub(r'^NEXT:.*$', 'NEXT: '+NEXT,old,flags=re.M)
 if folded:old+='\nFinished lane reports folded into the ledger and map: '+', '.join(x['file'] for x in folded)+'.\n'
 readme.write_text(old)
 data_path=ROOT/'data/research-map.json';data=json.loads(data_path.read_text());node=next(x for x in data['nodes'] if x['id']=='tc-k0-unpowered-1234')
 brief=f'Step1386 FAIRGATE: fair equal-priority subtree scheduler passes exact toy/known-key/R2 checks and284812-node historical hash replay. {arm_result}. Chosen {tag}: {passed}/4 dev>=98%, saved null clean. Fresh gate {stage3["status"]}: required complete work-alias metadata outside read scope;0 plants generated/decoded;no fresh/Eye credit.'
 node['observed']+=' '+brief
 node['limits']+=' Step1386 is synthetic exposed development; the incomplete source audit prevents a fresh recovery claim.'
 node['next']=NEXT
 evidence=dict(path='notes/FAIRGATE_20261117.md',label='FAIRGATE1386 fair scheduling and source-scope receipt')
 if not any(x['path']==evidence['path'] for x in node.get('evidence',[])):node.setdefault('evidence',[]).append(evidence)
 for chunk in chunks:node['observed']+=' Shared pending record folded: '+chunk
 data['updated']='2026-11-17';data['history'].insert(0,dict(date='2026-11-17',summary=brief+' Pending records folded: '+', '.join(x['file'] for x in folded)))
 data_path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 for path in pending:path.unlink()
 m.check('HOUSEKEEPING',folded=folded,summary_sentences=5,tracked_row=True,readme_updated=True,map_node=node['id'],pending_after=[x.name for x in (ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')])

def manifest():
 m.clock('manifest_before')
 files=[m.pin(path) for path in sorted(G.rglob('*')) if path.is_file() and not path.is_relative_to(G/'replays')]
 m.check('BULK_MANIFEST',root=str(G.relative_to(ROOT)),files=files,bytes=sum(x['bytes'] for x in files),ignored=True)
 m.check('REPRODUCE',commands=['export FG1386_REPLAY_ROOT=$PWD/generated/fg1386/replays/run1','python -B scripts/fg1386_run.py init','python -B scripts/fg1386_run.py build','python -B scripts/fg1386_run.py basic','python -B scripts/fg1386_run.py rulecheck','python -B scripts/fg1386_run.py replay','python -B scripts/fg1386_run.py stage0check','python -B scripts/fg1386_run.py stage1start','python -B scripts/fg1386_run.py arm A & python -B scripts/fg1386_run.py arm B & wait','python -B scripts/fg1386_run.py arm C','python -B scripts/fg1386_run.py stage1finish','python -B scripts/fg1386_run.py stage2start','python -B scripts/fg1386_run.py choose','python -B scripts/fg1386_finish.py blocked_gate'],notes='Real run: basic and rulecheck overlapped the fixed-node replay within2 workers; all completed before Stage0. Original Stage1Start receipt includes45s wrapper correction. Source-scope receipt is required to reproduce the blocked close. No fresh-generator implementation or gate pass is claimed.',python=m.PY,required_inputs='Named EL1378/BFB1374 development inputs and full-key roundtrip witnesses; mc1383 scripts/receipts; exact tables pinned in BUILD',sources=[m.pin(ROOT/('scripts/'+f)) for f in ['fg1386_refill.cpp','fg1386_run.py','fg1386_finish.py']],no_fresh_or_eye=True)

if __name__=='__main__':globals()[sys.argv[1]]()
