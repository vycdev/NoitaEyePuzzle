"""Compact closeout for NOGOODBANK; shared ledger files remain untouched."""
from ng1381_run import *
def run():
 clock('CLOSEOUT_BEGIN');st0=read(R/'STAGE0.json');st1=read(R/'STAGE1.json');st2=read(R/'STAGE2.json');dg=read(R/'DIAGNOSTICS.json');pdg=read(R/'PATH_DIAGNOSTICS.json');handoff=read(R/'HANDOFF_DECISION.json')['written'];root={x['tag']:x for x in read(R/'ROOT_CHARACTER_STATS.json')['rows']}
 children=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()];launches=[c for c in children if c['event']=='launch'];reaps=[c for c in children if c['event']=='reap'];assert collections.Counter(c['pid'] for c in launches)==collections.Counter(c['pid'] for c in reaps)
 active=set();peak=0
 for c in children:
  if c['event']=='launch':active.add(c['pid']);peak=max(peak,len(active))
  else:active.remove(c['pid'])
 assert not active and peak<=2
 seals=[read(p) for p in R.glob('SEAL_*.json')];rss=max(s.get('peak_rss_bytes',0) for s in seals);clocks=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines()];free=min(c['free_bytes'] for c in clocks);assert free>=6*1024**3 and rss<=3*1024**3
 assert read(R/'VALIDATED_STAGE0.json')['status']=='PASS';assert read(R/'VALIDATED_STAGE2.json')['status']=='PASS';assert read(R/'AUDITED_NOGOODS.json')['status']=='PASS'
 # Preserve prior frozen source/binary/S commitments.
 for p in read(R/'PINS.json')['files']:assert pin(ROOT/p['path'])==p
 frozen=read(R/'FINAL_FREEZE.json');assert pin(G/'refill')==frozen['binary']
 for source in read(R/'FREEZE.json')['sources']+[read(R/'FREEZE.json')['driver']]:assert pin(ROOT/source['path'])==source
 checkpoint('CHILD_AUDIT',launched=len(launches),reaped=len(reaps),active_children=0,peak_research_children=peak,peak_native_or_verifier_rss_bytes=rss,minimum_free_bytes=free,all_tracked_children_reaped=True,controller='Bounded FIFO/census collection and post-seal grading; toy brute also rerun in a timed/reaped verifier child. Initial shell compiles were synchronously reaped; final build separately audited.',temporary_path_exception='Two task-owned py_compile cache files briefly landed under scripts/__pycache__ and were removed. No historical/shared source changed.')
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()];checkpoint('BULK_MANIFEST',files=manifest,total_bytes=sum(x['bytes'] for x in manifest),regenerate='python -B scripts/ng1381_build.py; python -B scripts/ng1381_run.py init/build/freeze/stage0; python -B scripts/ng1381_strength.py; python -B scripts/ng1381_validate.py STAGE0; python -B scripts/ng1381_run.py stage1; python -B scripts/ng1381_pipeline.py; python -B scripts/ng1381_validate.py STAGE2; python -B scripts/ng1381_audit.py. Run each slash-delimited mode separately, in a clean task-owned output directory; existing receipts are immutable.',dependencies='Apple clang++ C++17; Python3.12 NumPy; inherited1370/1376/1380 synthetic packets, row banks and frozen language tables; no new plant or corpus draws.')
 rs=st2['rows'];by={r['tag'][7:]:r for r in rs};main_pass=all((by[t]['returned_correct'] or 0)>=1007 for t in ('MAIN_EN_a','MAIN_FI0'))
 readable=any(r['returned'] for r in rs if r['tag']!='DECODE_MAIN_NULL')
 intro=('Readable synthetic control text appeared. ' if readable else 'No readable return appeared. ')+('The two tested main3/8 banks pass development98% returns, with the null clean and control retained.' if main_pass and st2['control_kept'] else 'Root probing plus exact learned nogoods does not achieve both required main3/8 returns within the frozen budget.')
 probe_lines=[]
 for s in st1['banks']:
  t=s['tag'];truth_status='n/a (null)' if t=='MAIN_NULL' else str(read(R/('PROBE_GRADE_'+t+'.json'))['true_rows_survived'])+'/'+str(read(R/('PROBE_GRADE_'+t+'.json'))['true_key_cells_survived'])
  b=s['cells_before'];a=s['cells_after'];rc=root[t]
  probe_lines.append(f"|{t}|{s['rows_before']} → {s['rows_after_ordinary_root']} → {s['rows_after']}|{s['rows_deleted_by_probing']}|{b['key_cell_values']} → {a['key_cell_values']}|{s['round_count']} / {s['worker_seconds']:.1f} / {s['status']}|{rc['before']['fixed_plaintext_characters']} → {rc['after']['fixed_plaintext_characters']}|")
 decode_lines=[]
 for r in rs:
  old=r['baseline1376'];accuracy='—' if r['best_correct'] is None else f"{r['best_correct']}/{r['worst_correct']}";ret=str(r['returned_correct']) if r['returned'] else 'abstain';gaptext=f"{r['gap']:.9f}" if r['gap'] is not None else '—';ruletext=f"{r['rule1360_score4']:.4f}/{r['rule1360_accept']}" if 'rule1360_score4' in r else '—'
  decode_lines.append(f"|{r['tag'][7:]} ({r['status']})|{r['failures']} / {r['nogood_prunes']}|{r['nodes']} / {r['nodes_per_second']:.2f} ({old['nodes_per_second']:.2f})|{r['frontier_peak']} / {r['maximum_depth']}|{r['certified_texts']} / {accuracy}|{ret} / {gaptext} / {ruletext}|")
 ng_dist='; '.join(f"{r['tag'][7:]}: "+', '.join(f"{k}:{v}" for k,v in r['nogood_sizes'].items()) for r in rs)
 min_secs=sum(r['minimisation_seconds'] for r in rs);ngsum=sum(r['nogood_count'] for r in rs);prunes=sum(r['nogood_prunes'] for r in rs)
 text=f'''# NOGOODBANK — step 1381, lane 2

**Readable synthetic Finnish text appeared: FI0 and the repaired FI_a control both return 1,027/1,027 correct. EN_a returns nothing. Root probing plus learned nogoods therefore fails the required combined recovery result; no fresh handoff was written.** Q25_EN_a remains unmeasured: its frozen bank and original row-seed packet are outside the read allowlist. An allowed compiled builder exactly round-trips the known EN_a bank, but cannot recreate Q25 without those seeds. No replacement bank or fresh plant was used.

Stage 0 PASS: both flags off reproduce the 1370/1380 hashes **5873614511006402548** at 29,313 oracle expansions and **14788374932173552129** at 1,345 EN_a expansions; the 60-second oracle best also matches. All four toy modes equal brute force over 102,966 keys: 15 texts/15 keys. Four known-key controls pass 36 messages/4,108 characters across all nine lengths. Oracle probing preserves every true row and checked cell; both flags return 1,027 correct in 60 seconds. The deleted-row bank abstains in 60 seconds. The corrected changed-emission control is UNSAT at the ordinary root; a separate legal-row control removes 83/83 analytically impossible toy rows by probing while preserving the true row.

|Probing bank|Input → root → final rows|Extra removed|Key/name values before → after|Rounds / worker s / end|Fixed plaintext chars|
|---|---:|---:|---:|---|---:|
{chr(10).join(probe_lines)}

Value counts start after ordinary propagation and cover forward action rows plus Q; fixed plaintext includes the 385 supplied characters. All banks reached fixpoints. Every true row and all 8,555 checked key/trajectory values survive in each plant. Stage-wide outputs were sealed before grading.

|Decode, 1,200 s each|Failures / NG prunes|Nodes / nodes/s (1376)|Frontier / depth|Texts / best,worst correct|Return / S gap /1360 score,pass|
|---|---:|---:|---:|---:|---|
{chr(10).join(decode_lines)}

All seven certified texts independently pass legal-key, bank/prefix, S recount and exact physical all-nine replay: 63 messages/7,189 characters. Both returned texts are exact. The null is clean by abstention. Rule1360 is unknown-mean order-4 score ≥−2.46; the frozen S gap is **{MARGIN}**. These are open synthetic development results, with no fresh-gate, Eye or exclusion credit. Rates include expansion hashing and NG bookkeeping; 1376 rates are historical point comparisons.

Nogoods retain exact equality/exclusion restrictions on action-row cells and Q cells because 1370 branches cells. Each failure gets at most 64 deletion replays from the exact root. Global indexed subset checks cut nodes before push/expand; the 200,000-core/512-MiB store caps were not reached. The branch formula, S, priority, frontier-cap formula and accept rule are unchanged; adaptive activity still counts executed propagation failures.

There are **514 cores/566 prunes**, taking **2,375.4 worker seconds** to minimise. EN_a alone spends **1,187.7/1,200 seconds** on minimisation. EN_a's 265 literal-core sizes: **2–4: 21; 5–8: 64; 9–49: 180**, mean **15.53**. Null: **21/64/164** in the same bins, mean **14.50**; FI0/control learn none. Exact distributions and letter-group counts are in the compact receipts. Size-two cell restrictions may be separately feasible but jointly contradictory; large capped cores are not proved irreducible. Every stored core replays to contradiction. None can prune a true EN_a partial state. Its best expanded state under frozen frontier ordering is depth 108, first rejects truth at **depth 14**, and decodes **zero unknown characters**.

Start **{read(R/'START.json')['start_utc']}**; closeout checkpoint **{clock('report_checkpoint'):.1f}/12,600** measured awake seconds. Tracked children **{len(launches)}/{len(reaps)}** reaped, peak **{peak} workers**, RSS **{rss/1024**3:.2f} GiB**, minimum free **{free/1024**3:.2f} GiB**. Bulk stays ignored with hashes and regeneration commands. Receipts preserve the corrected negative-control graph, late builder adapter and removed task-owned Python-cache writes. Historical/main pins and shared ledgers are unchanged; no fresh/Eye/private input, other clone, other process or system setting was touched.

NEXT: Test domain-entailment matching and sound unit propagation of the sealed EN_a nogoods, with the same FI0/control/null checks.
'''
 (ROOT/'notes/NOGOODBANK_20261117.md').write_text(text)
 summary=('Root probing deleted additional rows while preserving all planted values; exact learned nogoods were sound but did not recover both main3/8 banks.' if not main_pass else 'Both tested complete3/8 banks returned at least98% under frozen probing and exact nogoods.')+' Q25 bank and original row-seed inputs were unavailable within the explicit read allowlist; no fresh plants or Eye data were opened.'
 rows=['# Pending Tier1 rows — step1381, 2026-11-17','',summary,'','|Date|Step|Solver|Puzzle|Known fraction|Dev result|Budget per call|Verdict|','|---|---:|---|---|---|---|---|---|']
 for r in rs:
  rows.append(f"|2026-11-17|1381|NOGOODBANK root probe + exact learned nogoods|names unknown, 29 cards, L1249|385/1027 (3/8)|{r['tag'][7:]}: {r['certified_texts']} certified; return {r['returned_correct'] if r['returned'] else 'abstain'}; {r['failures']} failures/{r['nogood_prunes']} NG prunes|≤1200 worker-s probing;1200s decode|{'UNCLEAR' if r['returned'] else 'NOTHING'}|")
 rows.append('|2026-11-17|1381|NOGOODBANK|names unknown, 29 cards, L1249|253/1027 (25%)|Q25_EN_a not run: exact bank outside explicit input allowlist|not launched|UNCLEAR|')
 (ROOT/'notes/pending/step1381_IDEAS_ROWS.md').write_text('\n'.join(rows)+'\n')
 checkpoint('CLOSE',status='RESEARCH_COMPLETE',awake_seconds_at_research_close=clock('research_close'),handoff_written=handoff,readable_control=readable,eyes_read=False,fresh_plants=0,main_pass=main_pass,source_pins_preserved=True)
 print(json.dumps(dict(awake=clock('finish_end'),tracked_children=len(launches),peak_rss_gib=rss/1024**3,bulk_bytes=sum(x['bytes'] for x in manifest),handoff=handoff)))
if __name__=='__main__':run()
