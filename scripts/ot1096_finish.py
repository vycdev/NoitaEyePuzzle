"""Close the bounded opening-tree puzzle study and pending lane handoff."""
from ot1096_common import *

def prose(lines):
 # Keep artifact identifiers and paths exact while spacing ordinary prose.
 out=[]
 for line in lines:
  line=line.replace('notes/pending/step1096_IDEAS_ROWS.md','`notes/pending/step1096_IDEAS_ROWS.md`').replace('every27child','all27children').replace('BANK2orH27','BANK2 or H27')
  if not line.startswith('|'):
   parts=re.split(r'(`[^`]*`)',line)
   for i in range(0,len(parts),2):
    parts[i]=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])',' ',parts[i]);parts[i]=re.sub(r';(?=\S)','; ',parts[i])
   line=''.join(parts)
  out.append(line)
 return '\n'.join(out)

def main():
 clock('stage5_close_before')
 pilot=read(R/'PILOT1096.json');red=read(R/'REDUCED_CONTROLS1096.json');rec=read(R/'RECOUNT1096.json');res=read(R/'RESERVATIONS1096.json');anatomy=[read(R/f'ANATOMY{i}_1096.json')for i in range(2)]
 H=27**9;agg=[]
 for d in range(10):
  rr=[r['depth_stats'][d]for r in pilot['rows']];calls=sum(r['calls']for r in rr);empty=sum(r['empty']for r in rr);sec=sum(r['seconds']for r in rr)
  agg.append(dict(depth=d,calls=calls,empty=empty,unresolved=sum(r['unresolved']for r in rr),pruned_fraction=empty/calls if calls else None,seconds=sec,seconds_per_node=sec/calls if calls else None))
 # These are illustrative arithmetic prices, NOT extrapolated exact exclusions.
 baseline_nodes=(27**10-1)//26;nonleaf=baseline_nodes-H
 frozen_ceiling_worker=nonleaf*3+H*300
 linear=[]
 for r in pilot['rows']:
  linear.append(dict(case=r['case'],kind=r['kind'],covered=r['covered'],worker_seconds=r['total_seconds'],linear_coverage_worker_seconds=r['total_seconds']/r['covered']*H if r['covered']else None))
 price=dict(status='NO_VALIDATED_FULL_TREE_PRICE',pilot_worker_seconds=sum(r['total_seconds']for r in pilot['rows']),depth_stats=agg,linear_coverage_extrapolations_report_only=linear,unpruned_total_nodes_per_tree=baseline_nodes,unpruned_300s_leaf_3s_prefix_budget_worker_seconds_per_tree=frozen_ceiling_worker,five_tree_two_worker_budget_ceiling_years=5*frozen_ceiling_worker/2/(365.25*86400),qualification='A budget ceiling and a truth-conditioned/small lexicographic sample do not predict the Eye runtime. No completed development tree and no supported70minute price; frozenStage2pass is false.')
 write(R/'PRICE1096.json',price)
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 write(R/'SUMMARY1096.json',dict(status='OPENTREE_WALL',H=H,quotient=H,reduced_controls='PASS',full_controls='PASS',one_fixture_repair=True,pilot_calls=sum(r['calls']for r in pilot['rows']),pilot_empty=sum(r['empty']for r in agg),pilot_unresolved=sum(r['unresolved']for r in agg),pilot_legal_leaves=0,pilot_true_leaves_reached=0,pilot_depth_stats=agg,gate='NOT_RUN_BY_STAGE2_STOP_RULE',fresh_gate_plants_generated=0,Eye=dict(input_read=False,input_hashed=False,calls=0,coverage_fraction=0,readable_text=False),menu_filtered_calls=0,menu_remaining_calls=141920,queue_submissions=0,awake_seconds_at_report=elapsed,recount=rec['counts'],anatomy=anatomy,price=pin(R/'PRICE1096.json')))
 text=['# Exact opening hypotheses for PORT10 — step1096, lane2','',
 'No readable Eye text appeared: no Eye packet was read or hashed, and no Eye fitted call ran. The ciphertext-only opening-tree pilot stopped at **OPENTREE_WALL**. Any readable synthetic text below comes from an explicitly supplied true-crib diagnostic, not the crib-free search.','',
 f'Start **{START.isoformat()}**; report checkpoint **{elapsed/60:.3f} awake minutes** of210. This nonsleeping Mac charges wall time as awake time. At most two numerical workers run, one library thread each. No subagents, long-job submission or unrelated-process intervention occurs.','',
 '## Frozen inputs and hypothesis space','',
 'PINS1096 matches nineteen inherited scientific artifacts to commit `c74f53e84`, including the1086circuit, recipe/admission freezes and action oracle; the corrected1089PORT10fresh gate; the strict1084null kernel; SELECTOR1076; and A27v3 `cc686780…`, report-only. The four deterministic1089Eye-null constructions are pinned as metadata. Packet `92163ee3…` is metadata only. IMPLEMENTATION1096 checks that the copied solver and model function ASTs equal1089exactly. A literal1089`GATES`file is absent in that commit; task-owned GATES1096 aggregates the existing gate status/grade rather than inventing a prior artifact.','',
 f'The safe freshness audit reads {res["audit"]["observations"]} committed top-level administrative descriptors / {res["audit"]["unique_blobs"]} unique blobs across accessible lane refs, discovering explicit `used_ids` and `books`. The corrected1066filter excludes every tolerant alias before listing or reading, plus the protected running-job and1094/1095namespaces. Missing/excluded steps: {res["audit"]["missing_steps"]}. Freshness is qualified to those accessed descriptors. Four public prose books {res["used_ids"]} are reserved and hash checked before any fresh gate plant; none is used to generate a gate plant.','',
 f'Offsets0–1 are shared by all9bodies;2–4 by six bodies;5–8 by four. These are nine distinct positions, whose letter values may repeat. **|H|=27^9={H:,}; retained quotient={H:,}.** The52character shape is `[2,2,2,5,9,5,9,9,9]`. Equality-pattern and parity do not determine legal classes: both reduced physical oracles admit `[0,0,1]` but reject `[2,2,1]`, despite identical equality/parity. Two full-size supplied-key controls confirm exact bank dependence. The simultaneous coordinate-conjugacy argument and monotone-pruning proof are in HYPOTHESIS1096.md. No unproved symmetry removes hypotheses.','',
 '## Controls and tree','',
 f'The complete7! and8! naming enumerations ({sum(r["permutations"]for r in red["rows"]):,} physical keys) match the full union of reduced tree leaf classes, one class each. Both full-size supplied-key positives pass. Wrong parity, wrong bank site and mismatched shared position prove EMPTY; dropped-body input is caught by the explicit nine-body schema invariant. The latter is an input-validation check, not a claim that dropping a constraint makes a satisfiable circuit infeasible.','',
 'One fixture repair is logged: replacing letter0with2in the first full-size bank-dependence comparison unintentionally changed its equality pattern because2already occurred elsewhere. Replacing it with unused even letter26fixes the fixture. No circuit or tree logic changes. The repeated positive call has both original and repaired outputs preserved, including a byte-exact SHA-verified archive of its first output.','',
 'OPENTREE orders the nine coordinates in the nested-opening order, with children0..26. Each node runs the full exact circuit with its partial crib and a3second cap; only COMPLETE with zero witnesses prunes. UNKNOWN expands. Each leaf runs the unchanged1089first-witness call at300seconds. Positive counts would be lower bounds on plaintext classes, not a uniqueness census. SELECTOR1076 is the sole permitted cross-leaf selector; the pilot emitted no legal leaf, so no selector or A27score was used.','',
 'Stage0freshness/source administration and independent Stage1synthetic controls overlapped; the clock journal preserves this ordering. Their scientific freezes were pushed before the Stage2pilot.','',
 '## Ciphertext-only pilot','',
 '|Case|Kind|Calls|Covered assignments|Coverage fraction|Seconds|Legal leaves|','|---|---|---:|---:|---:|---:|---:|']
 for r in pilot['rows']:text.append(f'|{r["case"]}|{r["kind"]}|{r["calls"]}|{r["covered"]}|{r["coverage_fraction"]:.12g}|{r["total_seconds"]:.3f}|{r["legal_leaves"]}|')
 text+=['','All four trees are partial. Neither true leaf was reached or pruned in the observed prefix; survival beyond the visited nodes is untested. There are no emitted legal leaves. The480second per-tree share reserves the full300second next-leaf cap, so a tree can stop near180seconds despite unfinished work; it is not silently credited with480seconds of search.','',
 '|Depth|Calls|Exact EMPTY|Pruned at depth|Capped|Seconds/node|','|---:|---:|---:|---:|---:|---:|']
 for r in agg:text.append(f'|{r["depth"]}|{r["calls"]}|{r["empty"]}|{100*r["pruned_fraction"]:.3f}%|{r["unresolved"]}|{r["seconds_per_node"]:.6f}|')
 text+=['',f'The combined pilot has **{sum(r["calls"]for r in pilot["rows"])} calls, {sum(r["empty"]for r in agg)} exact EMPTY and {sum(r["unresolved"]for r in agg)} capped results**. Depth0–6 never prune in this DFS sample. The sampled depth9leaves all refute, which is insufficient to cover the preceding exponential tree.','',
 f'No full-tree price is validated: no development tree completes and neither no-crib true leaf recovers. PRICE1096 includes the measured per-depth costs and explicitly illustrative linear-coverage extrapolations. The unpruned tree contains {baseline_nodes:,} nodes; its frozen3second-prefix/300second-leaf allowance for one parent plus four nulls at two workers is {price["five_tree_two_worker_budget_ceiling_years"]:,.0f} years. This is a finite budget ceiling, not an expected runtime or a lower bound. The required supported70minute price is absent. No resumable queue draft or submission is authorized by the completed-but-too-large branch, because this tree is incomplete.','',
 '## Exposed true-prefix anatomy','',
 'ANATOMY_FREEZE1096 separately fixes an exposed-source diagnostic: try the complete true crib and then every27child at each depth1–8around the true prefix, identically on the plant and its strict null, within the recorded per-case share. These are truth-conditioned probes and do not estimate the global tree survival rate or earn a fresh-gate recovery.','',
 '|Case|Kind|Depth|Calls|EMPTY|SAT|Capped|True-child status|','|---|---|---:|---:|---:|---:|---:|---|']
 for a in anatomy:
  for s in a['stats']:text.append(f'|{a["case"]}|{s["kind"]}|{s["depth"]}|{s["calls"]}|{s["empty"]}|{s["sat"]}|{s["unresolved"]}|{",".join(s["true_child_status"])}|')
 text+=['',
 'The compact anatomy receipts record any true-crib correct-character totals. They remain supplied-crib diagnostics, with zero no-crib owner-gate credit. Any partial anatomy is stated by its literal call counts rather than extrapolated to all children.','',
 '## Gate, Eye and menu disposition','',
 '**Stage3fresh gate: NOT RUN under the Stage2stop rule.** Zero fresh gate plants/outputs exist. The old crib-conditioned1089gate cannot authorize this new crib-free method. **Stage4Eye: NOT RUN; coverage0, calls0, no Eye or Eye-null input read/hash.** These outcomes do not exclude PORT10; capped and unfinished searches remain UNKNOWN.','',
 'Stage5has more than40minutes remaining and Stage1passed, but the explicit task rule permits Eye input only in Stage4after its pushed freeze. The Stage2wall prevents that access. Consequently no new actual-parent or Eye-parent-null fits are made for TOPDECK, BANK2orH27. Exactly0unsubmitted1089calls are filtered; the original draft retains46,910+46,740+48,270=**141,920 calls** unchanged. This is a rule blocker, not missing software or a queue submission. The original1089draft is only read as compact administrative metadata.','',
 '## Audit and preservation','',
 f'Independent literal physical replay passes **{rec["counts"]["calls"]} journal calls, {rec["counts"]["witnesses"]} emitted witnesses and {rec["counts"]["reencrypted_characters"]:,} re-encrypted characters**, with every crib checked. Full-size EMPTY statuses are recounted from sealed outputs, not independently re-solved. Seed replay reproduces the two exposed joined-prose plants and both planted deck namings; PACKET_REPLAY1096 independently regenerates both strict nulls and parent input packets under task-owned paths. GENERATED_MANIFEST1096 commits the ignored bulk index/hash and exact commands.','',
 'Initial filename-only discovery was broader than the exact-allowlist convention; no protected fixture or running-job file content was opened or hashed. Subsequent scientific reads use the named inherited files and owned outputs. No scratch recursion, private fixture, historical Eye answer, game/save/Steam/login, external research post/contact, package installation, other-process intervention, system/power change or power/event-log access occurs. Shared ledger/map/README/AGENTS and the1094/1095scientific paths are untouched by this task. Lane1receives only notes/pending/step1096_IDEAS_ROWS.md.','',
 'NEXT: Build a parity-first exact opening feasibility engine on fresh synthetic PORT10 cases before another crib-free gate.','']
 (ROOT/'notes/OPENTREE_20261106.md').write_text(prose(text))
 pending=['The crib-free PORT10 opening tree is correct on reduced exhaustive controls but did not finish any full-size pilot tree; no Eye input was read and no readable Eye text appeared. Exact leaf refutation starts too late in the sampled tree, so a fresh owner gate was not run and141,920unsubmitted1089menu calls remain untouched.','',
 '|Date / Tier / step|Idea and test|Result and limits|','|---|---|---|',
 f'|2026-11-06 / Tier1 /1096-SPACE|Exhaust the nine nested opening positions under fixed PORT10, using exact prefix EMPTY pruning.|H=quotient={H:,}; equality/parity quotient refuted by complete7!/8! physical oracles; two supplied-key full positives and four faults pass after one fixture repair. [Report](../OPENTREE_20261106.md).|',
 f'|2026-11-06 / Tier1 /1096-TREE|Two exposed joined-prose parents and two strict1084nulls, frozen3s-prefix/300s-leaf exact opening tree.|508calls:458EMPTY/50capped/0legal leaves; all4trees partial,0/2true leaves reached. No supported70minute price; OPENTREE_WALL, fresh gate and Eye not run, Eye coverage0. Caps/unfinished tree UNKNOWN for PORT10 exclusion.|',
 '|2026-11-06 / Tier1 /1096-ANATOMY|Separately frozen supplied-true-prefix child probes, report-only.|Literal per-depth counts in ANATOMY0/1_1096; truth-conditioned diagnostics earn0no-crib gate credit. Actual menu continuation blocked by Stage4-only Eye-input rule;0new filtered calls,141920remain in original draft. No long-job submission.|','']
 handoff=ROOT/'notes/pending/step1096_IDEAS_ROWS.md';handoff.parent.mkdir(parents=True,exist_ok=True);handoff.write_text(prose(pending))
 clock('stage5_report_complete',awake_minutes=elapsed/60)
 checkpoint('close OPENTREE wall report audit and side-lane handoff',extra=['notes/OPENTREE_20261106.md','notes/pending/step1096_IDEAS_ROWS.md'])
if __name__=='__main__':main()
