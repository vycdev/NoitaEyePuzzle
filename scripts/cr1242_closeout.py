"""Task-only receipts, ledger/map update and compact generated manifests."""
from cr1242_io import *
from cr1242_stage0 import dump
import ast, collections, re, subprocess

GEN=ROOT/'generated/cr1242'
NEXT='Build an incremental SAT oracle that learns conflicting opening-name guesses across all nine bodies, then test it on fresh synthetic messages.'

def load(path,purpose='final own receipt audit'):return json.loads(read(path,purpose))

def publish_record():
    checkpoint('closeout_record_start')
    primary=load(OUT/'PRIMARY_LADDER1242.json');roots=load(OUT/'ROOT_REPLAY1242.json')
    grades=[]
    for p in sorted(OUT.glob('GRADE_m*1242.json')):
        g=load(p);grades.append(g)
    # No actual decoder input may be silently described as synthetic.
    eye=load(GEN/'raw_Eye.json','final ciphertext-only native-input access audit')['ct']
    eyedigest=hashlib.sha256(bytes(v for row in eye for v in row)).hexdigest();actual=[];payloads=collections.defaultdict(set)
    for p in sorted((GEN/'inputs').glob('*.txt')):
        b=read(p,'attest native serialized input read; final retrospective file coverage')
        lines=b.splitlines();a=list(map(int,lines[0].split()));assert a[0]==1242
        n=sum(a[7:16]);start=16+27*84+a[1]+n;ct=a[start:start+n]
        if hashlib.sha256(bytes(ct)).hexdigest()==eyedigest:actual.append(str(p.relative_to(ROOT)))
        if p.name.startswith(('m3_','m4_')):
            assert a[5]==0
            payloads[p.name.split('_')[0]].add(hashlib.sha256(lines[1]).hexdigest())
    assert not actual,'Use an actual-result-aware closeout after an authorized actual call'
    assert all(len(v)==1 for v in payloads.values())
    # Verify output seals; duplicated wave/rung references are checked once.
    seen=set();count=0
    for p in sorted(OUT.glob('SEAL_*1242.json')):
        s=load(p)
        for row in s.get('rows',[]):
            path=row.get('output')
            if not path or path in seen:continue
            seen.add(path);b=read(path,'selected output seal integrity')
            assert hashlib.sha256(b).hexdigest()==row['sha256'];count+=1
    for p in sorted((ROOT/'scripts').glob('cr1242_*.py')):ast.parse(read(p,'own source syntax closeout').decode())
    pins=load(OUT/'PINS1242.json')
    assert hashlib.sha256(read(pins['S3']['path'],'historical S3 preservation hash only')).hexdigest()==pins['S3']['sha256']
    for row in pins['raw']:
        assert hashlib.sha256(read(row['local'],'own authenticated raw-cache preservation hash only')).hexdigest()==row['sha256']
    summary=dict(utc=utc(),skeleton_verdict='DIFFERENT selection; original378tie contract and18windows exactly replayed',model_known_packets=28,model_characters=28756,random_key_controls=200,faults=4,
                 primary=primary['rungs'],matched_rounds=grades,root_actual_orientation_checks=roots['actual_orientation_checks'],root_positive_controls=roots['fresh_physical_positive_controls'],
                 historical_hosts=sum(len(v) for v in roots['families'].values()),actual_decoder_calls=0,readable_Eye=False,output_seals_checked=count,
                 bilingual_payloads={k:sorted(v) for k,v in payloads.items()},next=NEXT)
    dump('SUMMARY1242.json',summary)
    table=['| Decoder / information | Owner accuracy + legal replay | Strict | Exact | Nulls |', '|---|---:|---:|---:|---|']
    for name in ['L20','OT12','R']:
        g=primary['rungs'][name];status=f"{g['owner']}/{g['plants']} completed"
        if g.get('unrun'):status+=f"; {len(g['unrun'])} cases unrun"
        table.append(f"| Primary, {name} | {status} | {g['strict']}/{g['plants']} | {g['exact']}/{g['plants']} | {g['readable_nulls']}/{g['nulls']} readable |")
    for g in grades:
        table.append(f"| {g['batch']} | {g['owner']}/{g['plants']} | {g['strict']}/{g['plants']} | {g['exact']}/{g['plants']} | {g['readable_nulls']}/{g['nulls']} readable |")
    block='\n'.join(table)+'''\n\nPrimary outcomes are component diagnostics with the correct EN/FI objective supplied. Their legal iid nulls also have random crib prefixes. Those facts prevent treating the primary table alone as an unlabelled natural-crib actual-input gate, regardless of the L20 accuracy result. Its unchanged outputs, grades and equivalence certificates are preserved. The original R rung completes two plants; two further plants and two nulls are unrun because the next unchanged 600-second call cannot fit the remaining 75-minute stage budget. Unrun answers were not opened for grading.\n\nThe prospective correction preserves paired natural first49 strings, every S3 window and border, legacy entries, bridge prefixes, body histograms and no doubles, with at least 30 changed ciphertext cells. The bilingual pipeline uses one fixed 0.5 EN + 0.5 FI conditional objective for every case, constant mode 0 and no true-language routing. Its trigram and fourgram variants differ only in objective context length. Both new child clocks include input parsing and record the winning leaf time; no selected leaf after 600 seconds is retained. Earlier unused preparation plans, including the language-labelled fourgram/bridge-order variants, generated no recovery plants and earn no power credit. Each completed matched cohort is independently sealed before its answers are opened.\n\nHistorical sensitivity covers **12 main 1228 designs, 72 completed 1228 tails and 34 exact 1230 hosts**. All **118 Eye host cells and 944 current-parent host cells reject under both source contracts**, across **32,904 orientation/contract checks**. All **3,656 new full chronological positive controls** survive their own source contract. The old 1228 parent cohort differs; this replay uses the exact 1230 parents throughout and does not relabel the old cohort. The first adapter precheck omitted a descriptor-only ALIGN constant; a second caught a Fletcher checksum terminal tied by the expanded source. Both were repaired before any root decision. Fletcher controls retain tied terminals and satisfy both checksums by exact repair on two private payload cells per body. Earlier valid precheck inputs replay byte for byte. These are structural replays, not new unknown-key plaintext fits or broader family exclusions.\n\n**No fitted Eye decoder call and no readable Eye output.** No held-back gate or actual route is released by an unpowered or incomplete pipeline. Gate books remain outside all objective training. REQUEST_DRAFT_1242 records any unfinished routes; nothing is submitted. The A27 v3 gold control passes exactly, 32 reduced exhaustive puzzles agree on 1,216 naming assignments, and all completed selected-output seals are checked.\n'''
    note=read('notes/CLEANROOM_20261110.md','final report update').decode()
    start='<!-- FINAL_OUTCOME1242 -->';end='<!-- END_FINAL_OUTCOME1242 -->'
    note=note[:note.index(start)+len(start)]+'\n'+block+'\n'+note[note.index(end):]
    note=note.replace('This report is a running checkpoint; the final outcome block will be written after the sealed synthetic ladder and the authorized sensitivity tail.','The frozen source contract and mechanical model replay exactly; the independent discovery selection differs, and no actual-input decoder is released without its own matched recovery gate.')
    (ROOT/'notes/CLEANROOM_20261110.md').write_text(note)
    (OUT/'REQUEST_DRAFT_1242.md').write_text('Unsubmitted continuation record. No job or actual-input run has been submitted.\n\nPrimary R: two additional plants and two nulls unrun at the 75-minute stage limit; original evaluator answers remain ungraded. Source/settings/input commitments remain preserved.\n\nAny actual route still needs a completed, same-information four-plant/four-null held-back gate under one frozen unlabelled objective. BANK1236_SP is unopened unless an explicit later actual-access receipt says otherwise. No bulk-job path or other clone was written.\n\nNEXT: '+NEXT+'\n')
    daily='''<!-- BEGIN_DAILY_STEP1242 -->
## Daily summary — November 10, 2026, step 1242

We rebuilt the repeated-passage finder and the card puzzle rules using new code.
All eighteen published passages and their original links check out, while a broader automatic selection adds different links.
The new decoder recovered practice text with opening help, and we tested stronger comparison messages before considering the real puzzle.
No readable Eye text appeared.
The next task is to test a solver that can learn from conflicting guesses across the whole opening.
<!-- END_DAILY_STEP1242 -->

'''
    ledger=read('notes/IDEAS.md','lane1 final ledger maintenance').decode()
    if '<!-- BEGIN_DAILY_STEP1242 -->' not in ledger:ledger=daily+ledger
    ledger=ledger.replace('[OPENTREE_20261109.md](../OPENTREE_20261109.md)','[OPENTREE_20261109.md](OPENTREE_20261109.md)')
    pending=subprocess.check_output(['git','ls-files','notes/pending/*_IDEAS_ROWS.md'],cwd=ROOT).decode().splitlines();folded=[]
    for p in pending:
        b=read(p,'lane1 fold pending rows, never follow job links');text=b.decode().replace('](../','](')
        ledger+='\n\n<!-- FOLDED1242 '+p+' '+hashlib.sha256(b).hexdigest()+' -->\n'+text.strip()+'\n';(ROOT/p).unlink();folded.append(p)
    rows='''
<!-- BEGIN_CLEANROOM1242_ROWS -->
## Step 1242 — independent foundations and second decoder

| Tier 1 hypothesis | Expected observation and test | Result | Numerical scope |
|---|---|---|---|
| Repeat geometry can be rediscovered from raw ciphertext | Frozen previous-occurrence finder,20matched nulls, exact tie comparison | UNCLEAR selection; exact contract replay | 57maximal Eye pairs;25selected; null mean1.0. Original18windows and109+17+252=378ties replay exactly; independent hypothesis109+32+263=404. |
| Written card-action chronology matches old known-key packets | Independent scalar/inverse-location implementations and source-partition audit | NOTHING new; instrument PASS | 28/28packets,28,756characters;4faults;200random keys;28/28source partitions exactly S3+anchor. |
| A lossless discrepancy decoder can work below20known letters | Fresh49pilot and sealed600second L20/OT12/Rladder | UNCLEAR; no actual permission | Pilot1027/1027; primary owner3/4,2/4,0/2completed; strict2/4,2/4,0/2. Four Rcases unrun; primary known-language/iid-prefix-null qualification retained. |
| Stronger controls remove crib/language information gaps | Prospective paired protected shuffles and fixed bilingual objective on fresh cases | See completed matched-round table | No true-language label, same natural crib strings, S3/borders/bridge/histograms/no doubles; no Eye fitting without full held-back gate. |
| Historical root deaths survive alternative link selection | Independent finite inverse-name propagation under both partitions | NOTHING new; all retained deaths replay | 118hosts;32,904actual orientation/contract checks;3,656fresh physical positive controls. Both contracts reject118Eyeand944current-parent host cells. |
<!-- END_CLEANROOM1242_ROWS -->
'''
    if '<!-- BEGIN_CLEANROOM1242_ROWS -->' not in ledger:ledger+='\n'+rows
    (ROOT/'notes/IDEAS.md').write_text(ledger);dump('FINAL_LEDGER_FOLD1242.json',dict(utc=utc(),paths=folded))
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**No readable Eye text appeared.** CLEANROOM independently replayed all 18 S3 windows and 378 source ties, with 28/28 known-key model checks. Its broader repeat selection differs; the new decoder and matched controls leave the unknown-key puzzle open.\n\n[Report](notes/CLEANROOM_20261110.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: '+NEXT+'\n')
    m=load('data/research-map.json','lane1 update existing copied-action node')
    for n in m['nodes']:
        if n['id']=='copied-action-origin-1233':
            n['observed']='All 18 actual S3 windows and 378 source ties replay independently in 1242; the literal5:54/7:58 bridge is separate from the18 window starts. Mechanical controls 28/28 pass. Original and expanded source contracts retain the historical root deaths. Primary L20/OT12 owner accuracy 3/4 and 2/4 is qualified by supplied language and iid crib nulls; fresh unlabelled matched trials are in the 1242 report. No readable Eye text.'
            n['limits']='Necessary roots are not full SAT. Expanded automatic selection is a distinct 404-tie hypothesis, not a silent S3correction. Capped/unpowered recovery is UNKNOWN for exclusion. A fresh matched held-back gate under one unlabelled objective remains mandatory for actual fitting.'
            n['next']=NEXT
            if not any(x['path']=='notes/CLEANROOM_20261110.md' for x in n['evidence']):n['evidence'].append(dict(label='1242 independent foundations, matched decoder trials and root sensitivity',path='notes/CLEANROOM_20261110.md'))
    m['updated']='2026-11-10';(ROOT/'data/research-map.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
    checkpoint('closeout_record_complete',seals_checked=count)

def manifest():
    checkpoint('generated_manifest_start');rows=[]
    for p in sorted(GEN.rglob('*')):
        if not p.is_file() or p.is_symlink():continue
        b=read(p,'owned generated manifest hash only; evaluator contents never interpreted')
        rows.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
    parts=[]
    for i,start in enumerate(range(0,len(rows),256)):
        name=f'GENERATED_MANIFEST1242_PART{i:03d}.json';dump(name,dict(files=rows[start:start+256]));p=OUT/name
        parts.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),files=len(rows[start:start+256])))
    dump('GENERATED_MANIFEST1242.json',dict(utc=utc(),files=len(rows),bytes=sum(r['bytes'] for r in rows),parts=parts,
         dependencies=dict(python=sys.version,platform=sys.platform),
         reproduction='Restore authenticated raw/known-key/source bytes by PINS/SOURCES/manifests into an empty task clone. Run cr1242_skeleton.py,cr1242_model.py,cr1242_ties.py,then cr1242_foundations.py. Compile cr1242_search.cpp; cr1242_run.py prepare/controls/pilot_make/pilot_run/pilot_grade/ladder_make; run L20,OT12and bounded cr1242_primary.py finish/grade. Historical root replay: compile cr1242_root_replay.cpp,then prepare/run. Objective preparation: cr1242_rounds.py prepare1,cr1242_mix.py prepare/controls3/controls4; prospective matched freezes then cr1242_matched.py make/run/grade for the named completed cohorts. Preserve all old outputs; do not rerun into this populated directory. Native caps and node counts depend on machine load.'))
    checkpoint('generated_manifest_complete',files=len(rows),bytes=sum(r['bytes'] for r in rows))

if __name__=='__main__':
    if sys.argv[1]=='record':publish_record()
    else:manifest()
