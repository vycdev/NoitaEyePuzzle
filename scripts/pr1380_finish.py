"""Compact closeout after the mandatory Stage0 stop; no further scientific runs."""
import sys
sys.dont_write_bytecode=True
from pr1380_run import *

def run():
 clock('close_before');s0=read(R/'STAGE0.json');assert s0['status']=='FAIL_REQUIRED_UNSAT_PREMISE';sat=read(R/'DELETION_SAT_CERTIFICATE.json');assert sat['all_nine_physical_reencrypt'] and sat['true_row23_missing']
 # Preserve the original frozen sources, executable and S inputs exactly.
 for v in read(R/'PINS.json')['files']:assert pin(ROOT/v['path'])==v
 f=read(R/'FREEZE.json')
 for v in f['sources']+[f['binary'],f['baseline']]:assert pin(ROOT/v['path'])==v
 es=[json.loads(l) for l in (R/'CHILDREN.jsonl').read_text().splitlines()];active=set();peak=0;la=[];re=[]
 for e in es:
  if e['event']=='launch':assert e['pid'] not in active;active.add(e['pid']);peak=max(peak,len(active));la.append(e)
  else:assert e['pid'] in active;active.remove(e['pid']);re.append(e)
 assert not active and len(la)==len(re) and peak<=2
 outputs=[]
 for e in la:
  path=G/'outputs'/(e['tag']+'.json');o=compact_native(path);assert o.get('peak_rss_bytes',0)<=3*1024**3;outputs.append(dict(tag=e['tag'],status=o['status'],seconds=o['elapsed_seconds'],rss=o.get('peak_rss_bytes')))
 checkpoint('CHILD_AUDIT',launches=len(la),reaps=len(re),peak_native_workers=peak,outputs=outputs,all_reaped=True,native_rss_cap_bytes=3*1024**3,peak_native_rss_bytes=max(v['rss'] or 0 for v in outputs),controller_incident='Two exact-toy summaries initially attempted to JSON-encode huge text sets after their native children were reaped. Both controllers were interrupted, then receipts parsed from bounded64KiB prefixes. An optional-checker compilation briefly overlapped the controller encodings; strict all-compute-process<=2 is therefore not claimed. Native solver concurrency stayed<=2. No system or unrelated process was changed.',rss_query='A scoped ps query for the two own native PIDs was denied by the sandbox; native self-getrusage supplies all solver RSS receipts.')
 bulkfiles=sorted(p for p in G.rglob('*') if p.is_file());assert not any(p.is_fifo() for p in G.rglob('*'));bulk=sum(p.stat().st_size for p in bulkfiles)
 checkpoint('BULK_MANIFEST',bytes=bulk,files=[pin(p) for p in bulkfiles],retention='Ignored outputs include two complete exact text sets; no tracked plaintext dump. Reproduction: compile pr1380_refill/baseline and toycheck/toyfast with clang++ -O3 -std=c++17; use pr1380_run init/freeze/stage0, then pr1380_control_finish and pr1380_finish. Expected Stage0 mandatory stop, no Stage1/2 invocation.',source_scope='Only allowed frozen task sources/data, task-owned files, AGENTS and explicitly authorized artifact checker; no fresh/Eye/private input.')
 probes={t:read(R/('PROBE_SEAL_'+t+'.json')) for t in ('TOY7','ORACLE_NOLOSS','DELETED_ORACLE')};native=sum(o['seconds'] for o in outputs);known=read(R/'PROBE_GRADE_ORACLE_NOLOSS.json');short=read(G/'outputs/MAIN_OFF60.json');original=read(BR/'outputs/MAIN_EN_a.json');oracle=read(G/'outputs/ORACLE_OFF60.json');deleted=read(G/'outputs/DELETED_DECODE.json');counts=s0['enumeration']
 minimum=min(json.loads(l)['free_bytes'] for l in (R/'CLOCK.jsonl').read_text().splitlines())
 checkpoint('CLOSE',status='STOPPED_AS_REQUIRED_STAGE0',main_probe_banks_run=0,main_decodes_run=0,null_runs=0,handoff_written=False,fresh_runs=0,Eye_reads_hashes_fits=0,children=len(la),children_reaped=len(re),peak_native_workers=peak,native_worker_seconds=native,bulk_bytes=bulk,minimum_free_bytes=minimum,historical_pins_preserved=True,readable_synthetic_counterexample=True,sat_witness_correct=976,owner_recovery_gate_credit=0)
 close=read(R/'CLOSE.json')
 lines=['# PROBEBANK — step 1380, lane 2','',
 '**The complete-bank thrashing question remains unmeasured: the mandatory Stage 0 deleted-row UNSAT premise is false.** Its EN1 oracle bank admits **498,261** distinct full-ciphertext texts after true row23 is removed (498,294 with it restored). A separate sparse-deck checker finds a legal alternative in 40 nodes; independent Python legality/bank/prefix and physical all-nine replay verify it. This synthetic counterexample is **976/1,027 (95.03%) correct** and has substantial readable continuations with corrupted stretches. It is below98%, supplies no recovery-gate credit, and was never returned by the frozen decoder. A sound probe cannot make this satisfiable bank UNSAT. Per “FAIL: stop and report”, Stages1/2 and the dependent Stage3 diagnostics were not run; no null verdict, EN_a wrong-commitment depth or fresh handoff exists.',
 '', '**Other Stage 0 checks pass.** The 7-card exhaustive product contains102,966 keys; brute force, probe-off and probe-on each certify the same15 texts/15 keys. Four known-key controls check36 messages/4,108 characters across all nine lengths. All27 true rows and8,555 true key/trajectory cell values survive the EN1 oracle probe. The source/binary/probe procedure was frozen before checks; no main-bank tuning occurred.',
 '', '|Probe control|Input → ordinary root → probed rows|Extra name/key values deleted|Rounds|Root action cells fixed|Worker s|', '|---|---:|---:|---:|---:|---:|']
 for tag,label in [('TOY7','7-card'),('ORACLE_NOLOSS','EN1 oracle'),('DELETED_ORACLE','EN1 minus true23')]:
  p=probes[tag];root=sum(p['row_counts_after']) # all three had no singleton deletions
  lines.append(f"|{label}|{p['rows_before']} → {root} → {p['rows_after']}|0 /0|{p['round_count']} fixpoint|{p['root_fixed_before']} → {p['root_fixed_after']}|{p['worker_seconds']:.3f}|")
 lines += ['', 'These are control banks only. EN_a3/8, FI03/8, EN_a25%, MAIN_NULL and FI_a3/8 repaired received **no Stage1 probing or Stage2 decoding**. Row removals above all come from unchanged ordinary propagation; singleton probing makes zero additional deletions. Oracle name domains are already29 singletons.',
 '', 'Probe-off replays reproduce the frozen executable’s60s certificate sets and best witness exactly. The instrumented frozen-source copy and probe-off copy agree on complete outputs and expansion hashes at29,313 oracle expansions (`5873614511006402548`) and1,345 MAIN_EN_a expansions (`14788374932173552129`). Time-capped node totals naturally differ; the original executable has no hash hook. The self-contained certificate adapter avoids reading the non-allowlisted old1298 include and matches native witness numbers exactly.',
 '', '|Short frozen-order replay|Failures|Nodes/s|Certificates / return|', '|---|---:|---:|---|',
 f"|EN1 oracle, off60s|{oracle['failures']}|{oracle['nodes']/oracle['elapsed_seconds']:.2f}|33 /1,027 correct; S gap0.023840212|",
 f"|MAIN_EN_a, off60s|{short['failures']}|{short['nodes']/short['elapsed_seconds']:.2f}|0 /abstain|",
 f"|1376 MAIN_EN_a,1,200s baseline|{original['failures']}|{original['nodes']/original['elapsed_seconds']:.2f}|0 /abstain|",
 f"|Deleted oracle, probed60s|{deleted['failures']}|{deleted['nodes']/deleted['elapsed_seconds']:.2f}|0 /abstain|",
 '', 'The exact toy enumerator exhausts2,081,106/2,081,209 nodes in273.937/284.073s (deleted/restored), with894,933/894,940 physical failures. It enumerates whole rows only on first emitted use; unused rows are completed canonically. The independent sparse checker is validated on the same four known-key controls before replaying the sealed counterexample text. Exact-enumerator text counts are diagnostics, not frozen best-first returns or null tests. Main-call S gaps, best/worst accuracy,1360 verdicts and truth-path diagnostics are unavailable because those calls are forbidden by the failed Stage0 requirement.',
 '', f"Start {START}; Stage0 stops at{s0['seconds']:.1f}/2,400 measured awake seconds; close at{close['awake_seconds']:.1f}/12,600. {len(re)}/{len(la)} native children reaped, peak native RSS{max(v['rss'] or 0 for v in outputs)/1024**3:.2f}GiB; free disk minimum{minimum/1024**3:.2f}GiB; ignored bulk{bulk/1024**3:.2f}GiB. Huge controller summary encoding was interrupted after child reaping and replaced with bounded parsing; an optional compile briefly overlapped those encodings, so strict total compute-process concurrency is not certified. Native solver concurrency never exceeded2. Historical frozen pins remain unchanged; no fresh/Eye/private input, other-clone/job access, shared-ledger edit, install, external post or system change.",
 '', 'Receipts: `results/probebank_1380_20261117/STAGE0.json`, `DELETION_SAT_CERTIFICATE.json`, `EXACT_RECEIPT_*.json`, `CHILD_AUDIT.json`, `BULK_MANIFEST.json`. Bulk and the independently replayable witness remain under `generated/pr1380/`.',
 '', 'NEXT: Replace the impossible EN1 deletion-UNSAT prerequisite with a sound negative-control rule before rerunning PROBEBANK.']
 (ROOT/'notes/PROBEBANK_20261117.md').write_text('\n'.join(lines)+'\n')
 (ROOT/'notes/pending/step1380_IDEAS_ROWS.md').write_text('''# Step 1380 Tier 1 handoff

|Tier|Date / step|Hypothesis / test|Result|Numerical evidence / receipt|
|---|---|---|---|---|
|1|2026-11-17 /1380|PROBEBANK exact root singleton rows and name cells before frozen1370 search|UNCLEAR; mandatory Stage0 stop|7-card15/15 texts match brute force;36 known-key messages pass; EN1 oracle27/27 true rows and8,555 true cells survive. Deleted true-row23 toy is SAT:498,261 texts, independently replayed976/1,027-correct readable synthetic alternative. Main banks/null not run; no handoff. notes/PROBEBANK_20261117.md; results/probebank_1380_20261117/|

The deleted-row EN1 oracle is satisfiable, so the required UNSAT correctness check cannot pass for any sound probe. The mandatory Stage0 stop prevented the complete-bank/null benchmark; the frozen decoder abstained on the deletion replay, and no fresh or Eye run occurred.

|Date|Step|Solver|Setting|Known fraction|Dev result|Budget per call|
|---|---:|---|---|---|---|---|
|2026-11-17|1380|frozen1370 best-first plus exact root row/Q singleton probing|names unknown, 29 cards, L1249|385/1,027 (3/8);253/1,027 (25%) planned|Main0/3 measured; Stage0 deleted-bank UNSAT premise disproved; readable SAT counterexample976/1,027, no gate credit|Probe≤1,500 worker-s/bank planned; decode1,200s planned; controls60s; exact finite checks≤600s;≤2 native workers|

NEXT: Replace the impossible EN1 deletion-UNSAT prerequisite with a sound negative-control rule before rerunning PROBEBANK.
''')
 print(json.dumps(close))
if __name__=='__main__':run()
