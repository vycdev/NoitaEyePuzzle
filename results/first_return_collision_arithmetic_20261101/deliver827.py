print('ENTRY827_DELIVERY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runtime827 as R
import hashlib
import json
import re
import resource
import subprocess
import time

FREEZE='85e6de96ccb1e851028c2d2ab57024bd9780d376'

def git(*args):
    return subprocess.check_output(['git','-c','maintenance.auto=false','-c','gc.auto=0',
                                    '-c','pack.threads=1',*args],cwd=R.ROOT).decode().strip()

def ledger():
    R.checkpoint('ledger','before')
    target=R.ROOT/'notes/IDEAS.md'
    text=target.read_text()
    summary='''## Daily summary — November 1, 2026, step827

We explained why different arithmetic steps can produce the same visible result after hidden positions are skipped.
The explanation uses runs of hidden positions and their shared endpoints instead of searching through every starting position for every pair.
In the fixed 101-position example, the 162 conflicting pairs split into groups of 82, 42, 24 and 14, while 4,788 pairs never conflict.
Both methods agreed on all 29 made-up examples, and an error in a prewritten count is preserved and disclosed without changing the frozen science.
No readable Eye text appeared, the alphabet bound remains 42 to 52, and the earlier slow pilot and unrun native aggregate calculations remain unchanged.

'''
    text=re.sub(r'\A## Daily summary[^\n]*\n.*?(?=\n(?:<!--|## ))',summary.rstrip(),text,count=1,flags=re.S)
    section='''<!-- first-return-collision-arithmetic step827 -->
## Step827 — arithmetic collision characterization without alphabet search

|Date / Tier / ID|Question / method|Result and scope|
|---|---|---|
|2026-11-01 / Tier1 /827-proof|Resolve995/821-Q2 and825-U1: necessary/sufficient arithmetic conflict predicate, general prime/consecutive S.|COLLISION_CHARACTERIZATION_COMPLETE for hidden-clock maximal runs and endpoint-clique union: R<=(p-1)h, W<=(h+1)R/2; explicit witnesses/converse, h0 no collisions, fixed-S reflection/step inversion proved. Sparse-interval formulas require2h<p; no translation symmetry assumed. [Report](FIRST_RETURN_COLLISION_ARITHMETIC_20261101.md).|
|2026-11-01 / Tier1 /827-graph|Explain fixed native graph by pre-frozen hop-length signature partition.|162=82DIRECT_SINGLE+42DIRECT_LONG+24SINGLE_LONG+14BOTH_LONG;4788absent.1396endpoint buckets/1494runs/1624witnesses; all4950pairs/all83states authenticated. No alpha optimization/inverse catalogue;42..52and capped exact-alpha UNKNOWN unchanged.|
|2026-11-01 / Tier1 /827-domain|Both-direction complete small/native validation; empty independent raw-cycle deletion rebuild.|29cells:p5/7/11/13 eachN2..p-1,p101/N83;9920map states/6174pairs/418716pair-states per domain;2122runs/2750witnesses.242140semantic/report bytes match; all absent pairs/witnesses/claimed pair orbits retained. General proof is not inferred from census.|
|2026-11-01 / Tier1 /827-controls|Complete predicate/graph/count/decision/report/parser/consumer before cold pilot.|12faults rejected,2actual false arithmetic assertions refuted,2legal naming companions zero-credit;18small routes. Interface limits disclosed. Pilot all native pairs/both algorithms0.438759CPU; factor2forecast463.594886<600. Four physical builds only; no late science repair.|
|2026-11-01 / Tier1 /827-error|Preserve false decimal in original85e6de96 frozen proof.|Correct expression2*sum1..17+66*18 was incorrectly evaluated1188; actual306+1188=1494 in both algorithms/seals. Frozen files unchanged; scalar not credited, no rerun/regrade/domain reduction. FROZEN_PROSE_COUNT_ERROR.md.|
|2026-11-01 / Tier1 /827-history-runtime|Only after own seals compare825 named committed graph/summary; one worker, own-handle interruption/collection.|All92540graph bytes/8300maps/4950records match via825 regeneration->history adapter.825pre-pilot diagnostic repair and historical comparison-adapter failure retained.822PILOT_TOO_SLOW,824native aggregateNOT_RUN and823native aggregateNOT_RUN preserved. CPU/manifests/children in receipts; no828/829dependency, Eye access/text, family points, likelihood, actual bits or recovery credit. Gate unchanged/unused.|
|2026-11-01 / Tier1 /827-U1|Prove divisor/interval formula for endpoint-bucket multiplicities on this fixed model.|UNBUILT rank1;30min;no alphabet search.|
|2026-11-01 / Tier1 /827-U2|Derive componentwise bounds from bucket cliques, retaining capped UNKNOWN.|UNBUILT rank2;40min.|
|2026-11-01 / Tier1 /827-U3|Classify source restrictions defeating reset-word necessity.|UNBUILT rank3;30min;proof only.|
|2026-11-01 / Tier1 /827-U4|Account for menu/naming/reset mechanical description costs without fitting.|UNBUILT rank4;25min.|
|2026-11-01 / Tier1 /827-U5|Prove deterministic delay bounds for certified menus.|UNBUILT rank5;30min;no recatalogue.|
|2026-11-01 / Tier1 /827-U6|Characterize supplied-coordinate copied-word transport.|UNBUILT rank6;40min;no Eye input.|

'''
    assert '<!-- first-return-collision-arithmetic step827 -->' not in text
    text=text.replace(summary.rstrip(),summary+section,1)
    folds=[]
    for pending in sorted((R.ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=pending.read_bytes()
        text+='\n\n### Step827 administrative handoff fold — '+pending.stem+'\n\n'
        text+=raw.decode('utf-8-sig').replace('](../','](')+'\n'
        folds.append(dict(path=str(pending.relative_to(R.ROOT)),**R.pin(pending),
                          scientific_replay=False,link_adjustment='remove one parent level after moving from pending to notes'))
        pending.unlink()
    target.write_text(text.rstrip()+'\n')
    R.write(R.HERE/'FOLD_RECEIPT.json',dict(utc=R.utc(),folds=folds,administrative_only=True))
    readme=R.ROOT/'README.md'
    old=readme.read_text(); body=old[old.index('[Step819]'):]
    body=body[:body.index('\nNext:')]
    brief='''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step827](notes/FIRST_RETURN_COLLISION_ARITHMETIC_20261101.md) explains arithmetic first-return collisions using runs of hidden positions and shared endpoints. The fixed graph's 162 conflicting pairs split exactly into 82 direct/single-hidden, 42 direct/long-run, 24 single/long-run and 14 long/long pairs; 4,788 pairs never conflict.

Both methods and the sealed empty rebuild agree on all 29 synthetic cases, 6,174 pairs and 418,716 pair-state checks. Twelve faults were rejected before the pilot; one frozen prose count error is preserved and disclosed. No alphabet search or inverse catalogue ran: [step821](notes/FIRST_RETURN_ALPHABET_CAPACITY_20261101.md) and [step825](notes/FIRST_RETURN_CAPACITY_REDTEAM_20261101.md) retain 42–52 and exact alpha UNKNOWN. Step825's diagnostic repair and comparison-adapter failure, step822 PILOT_TOO_SLOW, and step824's unevaluated native aggregate remain unchanged.

'''
    readme.write_text(brief+body+'\n\nNext: Prove a divisor/interval formula for endpoint-bucket multiplicities on this fixed model, without another alphabet search.\n')
    path=R.ROOT/'data/research-map.json'; data=json.loads(path.read_text())
    node=next(n for n in data['nodes'] if n['id']=='arithmetic')
    node['observed']+=' Step827 proves the general hidden-run endpoint-clique characterization and explains the same162edges as82+42+24+14;29synthetic cells/6174pairs/418716pair-state checks and242140semantic/report bytes match the independent empty rebuild. Step825 independently retains42..52/exact-alpha UNKNOWN.'
    node['limits']+=' Step827 preserves an incorrect frozen decimal run-count evaluation1188; correct formulas and both sealed outputs give1494, with no frozen science repair or rerun. This is a mechanical description, not recovered bits or measured Eye likelihood.825diagnostic repair/comparison-adapter failure,822PILOT_TOO_SLOW and824native aggregateNOT_RUN remain unchanged; interval/source-support/segmentation lines rest.'
    node['next']='Prove a divisor/interval formula for the endpoint-bucket multiplicities on this fixed synthetic model, without another alphabet search; do not start without new direction.'
    node['evidence'].insert(0,dict(path='notes/FIRST_RETURN_COLLISION_ARITHMETIC_20261101.md',label='Step827: hidden-run theorem, exact162edge partition and disclosed frozen count error'))
    node['evidence'].insert(1,dict(path='notes/FIRST_RETURN_CAPACITY_REDTEAM_20261101.md',label='Step825: independent threshold audit with retained pre-pilot and adapter failures'))
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    R.checkpoint('ledger','after',folded=len(folds))

def snapshot():
    R.checkpoint('delivery_snapshot','before')
    seal=json.loads((R.HERE/'SOURCE_SEAL.json').read_text())
    assert all(R.pin(R.HERE/name)==pin for name,pin in seal['files'].items())
    assert R.pin(R.BOOT)==seal['bootstrap']
    blobs={}
    for name in seal['files']:
        rel=str((R.HERE/name).relative_to(R.ROOT))
        original=git('rev-parse',FREEZE+':'+rel); current=git('hash-object',rel)
        assert original==current
        blobs[name]=dict(original_blob=original,current_blob=current)
    R.write(R.HERE/'FREEZE_PROVENANCE.json',dict(original_freeze=FREEZE,original_utc='2026-11-01T13:03:57.894262+00:00',
             delivery_head=git('rev-parse','HEAD'),identical_original_source_blobs=blobs,utc=R.utc()))
    rows=R.rows(); measured=sum(r['child_cpu']+r['supervisor_cpu'] for r in rows)
    admin_cpu=time.process_time()+resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime
    total=measured+admin_cpu+210
    assert total<600 and all(r['collected'] for r in rows)
    R.write(R.HERE/'RUNTIME_SUMMARY.json',dict(utc=R.utc(),start=R.START.isoformat(),
             measured_supervised_cpu=measured,direct_snapshot_cpu=admin_cpu,preparation_delivery_allowance=210,
             conservative_inclusive_cpu=total,cpu_cap=600,supervised_children=len(rows),collected=len(rows),
             failures=sum(r['exit'] not in (0,23) for r in rows),stalls=sum(r['startup_stall'] for r in rows),
             relaunches=0,detached_helpers=0,first_freeze=FREEZE,scientific_files_unchanged=True,
             frozen_prose_count_error_retained=True,readable_eye_text=False))
    R.checkpoint('delivery_snapshot','after',conservative_cpu=total)
    R.write(R.HERE/'MANIFEST.json',dict(utc=R.utc(),regeneration='REGENERATE.md',
             ignored_files={str(p.relative_to(R.HERE)):R.pin(p) for p in sorted(R.GEN.rglob('*')) if p.is_file()},
             historical_paths_unchanged=json.loads((R.HERE/'HISTORICAL_COMPARISON.json').read_text())['inputs']))

def closeout():
    R.checkpoint('closeout','before')
    ledger_path=R.ROOT/'notes/IDEAS.md'
    ledger_path.write_text(ledger_path.read_text().rstrip()+'\n')
    checks_path=R.HERE/'DELIVERY_CHECKS.json'
    checks=json.loads(checks_path.read_text())
    checks['delivery_whitespace_warning']='Initial git diff --check flagged one extra ledger EOF blank; trimmed in closeout, no scientific change.'
    checks['direct_delivery_commands']='All returned/collected by executor; supervised child receipts are separately complete.'
    R.write(checks_path,checks)
    R.write(R.HERE/'PUBLICATION.json',dict(utc=R.utc(),original_freeze=FREEZE,
             scientific_delivery_commit=git('rev-parse','HEAD'),origin_main_after_push=git('rev-parse','origin/main'),
             initial_push='PASS',rebase_needed=False,frozen_sources_unchanged=True,
             status='COLLISION_CHARACTERIZATION_COMPLETE for valid theorem/formulas; false frozen decimal not certified'))
    note=R.ROOT/'notes/FIRST_RETURN_COLLISION_ARITHMETIC_20261101.md'
    text=note.read_text()
    marker='## Final delivery receipt\n'
    assert marker not in text
    text+='''
## Final delivery receipt

The complete semantic certificate OBJECT.json is239518bytes; its report2312,
consumer146and decision164bytes, totaling242140. All12/12supervised children
were wait4-collected, including the expected interruption; measured supervised
CPU4.062463seconds. With the210second preparation/direct-delivery allowance
and measured snapshot overhead, conservative inclusive CPU was214.553502seconds
at13:10:21Z, below600. Final receipts may conservatively update snapshot overhead.
No helper remains. Map build passed231nodes/7routes/67scoped exclusions,
all11normal map tests passed, and the staged artifact check passed. One delivery
whitespace warning (extra ledger EOF blank) was trimmed, with no scientific
change. Ready825rows were folded and deleted with a size/hash receipt.

Original freeze85e6de96 and scientific delivery3018c3d1 were pushed successfully
without rebase; PUBLICATION/FREEZE_PROVENANCE preserve exact IDs and source blobs.
No frozen scientific source changed after pilot. The retained scalar error and
all earlier failure/NOT_RUN scopes remain visible.
'''
    note.write_text(text)
    R.checkpoint('closeout','after')

if sys.argv[1]=='ledger':ledger()
elif sys.argv[1]=='snapshot':snapshot()
elif sys.argv[1]=='closeout':closeout()
else:raise ValueError(sys.argv[1])
