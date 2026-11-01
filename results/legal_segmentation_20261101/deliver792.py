print('792_DELIVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from study792 import *
clock('delivery_before',delivery=True)
z=read(G/'main/ENUMERATION.json');n=read(G/'native/NATIVE.json');v=read(D/'VALIDATION.json');c=read(D/'CHANNEL.json')
assert z['total_states']==44284 and z['total_graphs']==1264 and v['states']==44284 and v['graphs']==1264
assert z['minimal_order_witness']==[5,41,44]and c['fibre']['positive_states']==19 and c['fibre']['zero_support_states']==4356
save(D/'ENUMERATION.json',z);save(D/'NATIVE.json',n)
for name in ['input.json','output.json','md']:(D/('WITNESS.'+name)).write_bytes((G/('main/witness.'+name)).read_bytes())
rows=[]
for a in n['attempts']:
 if a['phase']!=0:continue
 x,y=a['counts'];rows.append(f"|{a['factor']}|{5*a['factor']}|{x['raw_windows']} / {y['raw_windows']}|{x['merged_windows']} / {y['merged_windows']}|{x['raw_closures']} / {y['raw_closures']}|different|")
summary_rows='\n'.join(f"|{a['length']}|{a['states']}|{a['graphs']}|{a['varying_raw_floor_fibres']}|{a['richer_fibres']}|"for a in z['summaries'])
channel_hist=str(c['histograms_preserved']).lower();channel_open=str(c['first_symbol_preserved']).lower();channel_cuts=str(c['cuts_preserved']).lower()
report=f'''# Legal detector segmentation with a fixed merged graph — step792, lane2

No readable text appeared or was sought. **CONTROL_ORDER_MISSED** is the first-match run label. The independently checked descriptive result is **LEGAL_COUNTEREXAMPLE, scaled toy scope**: two actual detector-legal string pairs have the identical complete positional merged graph but raw passages/extras3→4 and exact raw closure walks0→1. A separate restricted theorem proves sufficiency of the explicitly richer guarded labelled representation. Native positional sufficiency remains **UNRESOLVED**; the frozen lift menu yields **NO_NATIVE_WITNESS**. No old or merged card, family point, actual key bit or recovery-gate permission changes.

Start UTC: **2026-11-01T03:32:13Z**. All elapsed UTC is charged awake on the owner-described never-sleeping Mac, with a10800s hard cap and final1500s reserved. [CLOCK](../results/legal_segmentation_20261101/CLOCK.jsonl) records before-stage and checkpoint clocks; independent numerical/rebuild work finishes at03:41:54.136405Z,581.136405 charged seconds. Stage1 took under4minutes; the enumeration took17.8seconds, the native menu7.4seconds, and independent validation plus the empty rebuild163.1seconds. No sleep/power/event-log audit occurred.

## Conditioning object and frozen rules

The complete positional graph G is serialized as **ordered body lengths; every body-pair/offset/start/end union interval; every distinct named positional edge; every active connected component**. Positive-overlap merging is separate for each named body pair and offset; touching intervals stay separate. Isolated positions are implicit from lengths. Labels, raw boundaries/multiplicity, maps, cuts and censor metadata are discarded. The redundant edge/component fields are checked, and the SHA256 covers the entire object, not just R/J/M, sizes, isomorphism, or790's component-only receipt hash.

The second object H retains G, scan cuts and ordered actual label pairs on each union with one-position guards inside its original scan domain. It retains conflicts and their positions but no raw boundaries. It is deliberately richer; all conclusions name which object is conditioned upon. [SCOPE](../results/legal_segmentation_20261101/SCOPE.json), [pre-enumeration seal](../results/legal_segmentation_20261101/SEAL.json), [proof](../results/legal_segmentation_20261101/PROOF.md).

For i<j, cut_j is the maximum common-prefix length with earlier bodies. Offset d scans [max(cut_i,cut_j−d),min(length_i,length_j−d)). A detector window is a maximal sliding bijection in both map directions. Only then apply richness=length−distinct-source-labels and literal-fraction predicates. Scaled thresholds are length≥3, richness≥1, literal≤1/4; native checks use length≥24, richness≥3, literal≤1/4 and alphabet0..82. No adjacent doubles are admitted. No scaled number is native evidence.

Closure walks preserve770's convention: body-simple except the root closure, zero net offset, nonempty common interval, depth≤8, no immediate inverse of the same edge, smallest root and reverse orientations identified. They count edge walks, not independent relations or cycle-space rank. We count uncapped exactly. A69-stopped native counter reports AT_LEAST69, even when an independent uncapped count is exactly69. Original751's20million-node stop is UNKNOWN, not zero; this task's small exact counts never need it. Synthetic extras equal passages because the two-body domain cannot contain any of the historical special reference identities; none of those identities was copied into the new implementation.

## Controls and their order

Five actual supplied-string fixtures traversed serialization→detector→full graph hash→raw/merged counts→decision→renderer→independent validator before enumeration. Their serialized control thresholds are scaled length2, repeats0, literal≤1; the enumeration uses the separately frozen length3/repeats1/literal≤1/4 settings. Faulty consumers were rejected for algebraic-list substitution, one-direction map errors, touching merges, treating discarded maps as retained, scalar-only/wrong-graph joins, global relabelling as a segmentation effect, and extra walks as extra relations. Forward-only and inverse-only conflicts, positive-overlap/touching fixtures, identical G with changed maps, and changed G with equal R/J/M are retained in [PILOT](../results/legal_segmentation_20261101/PILOT.json). Algebraic graph fixtures remain explicitly algebraic; they never count as legal ciphertexts.

**Control-order limitation:** the initial pilot distinguished EXACT69, AT_LEAST69 and UNKNOWN status rows and rejected a mutated status, but did not carry an actual69-walk graph through the complete count/consumer/render chain. That graph rehearsal was added after enumeration. It uses12 parallel edges on one body pair and3 on a disjoint pair, exactly C(12,2)+C(3,2)=69 raw walks and0 merged walks; a real consumer replacing capped AT_LEAST by EXACT is rejected. [Late control](../results/legal_segmentation_20261101/LATE_CONTROL.json). Thus the first-match label is CONTROL_ORDER_MISSED, and no compliant-replication credit is claimed. The original pilot/seal and timings are preserved. Numerical outputs were not repaired or regraded.

## Exact finite domain and minimal witness

The frozen domain is two equal-length supplied sequences, n=3,4,5,6, at most four labels, global restricted-growth canonical names beginning0, and no doubles within either body. The boundary between the bodies imposes no adjacency rule. Order is increasing n and lexicographic concatenated sequence. Witness order minimizes (n,first index,second index) within a full-G fibre with differing raw-floor vectors. No SAT/SMT/CP, key or language search is used.

|length|canonical states|complete graphs|G fibres with varying raw floors|richer H fibres|
|---|---:|---:|---:|---:|
{summary_rows}

Total **44284 states,1264 graph fibres,48 fibres with varying raw floors**,18816 richer fibres and0 richer floor conflicts. Independent Burnside counts per n are (16·3^(2n−2)+24)/24. Counts are asserted before comparisons. Domain-wide absence at n3/4 is finite only; it is not a sufficiency theorem.

The minimal witness is indices **(5,41,44)**:

- A: body0=`01010`, body1=`10101`.
- B: body0=`01010`, body1=`10121`.

Their complete G hash is `e307112249d64ba163a1bf6e9b4a85d03d71187ab9a60ca675433300013e9ad7`. Both have cuts0,0; unions (0,1,−2,[2,5)), (0,1,0,[0,5)), (0,1,+2,[0,3)); exactly11 distinct positional edges; components of sizes6 and4; R10,J2,M3. Names and coordinates agree literally. [Complete strings/windows/maps/graphs](../results/legal_segmentation_20261101/WITNESS.output.json), [actual rendered result](../results/legal_segmentation_20261101/WITNESS.md).

A returns3 raw windows, each map{{0:1,1:0}}. B returns4: offset−2 [2,5) map{{0:1,1:0}}; offset0 [0,3) with that map; offset0 [2,5) map{{0:1,1:2}}; offset+2 [0,3) with the latter map. B's whole offset0 union is not bijective: source1 maps to0 at position1 and2 at position3. Both B subwindows are genuinely maximal detector outputs. The raw closure0→1 is a two-window retrace on overlap[2,3), with0 duplicate traversals and0 missing raw covers. Merged closures stay0. Noncommutation0→4; triangle agreements/failures0/0 on both. The equality patterns differ, so global output relabelling cannot explain the effect.

This proves raw ingredient non-measurability with respect to G in the scaled domain. It does not prove a native old-card Boolean change or conditional family information. It supplies a legal-string counterpart to790's caution about incompatible union maps, rather than legitimizing its arbitrary algebraic replacement as a native null.

## Native lifts, theorem and channel contract

The sealed token-lift menu used factors8,12,16,24 and two within-token phase alternatives. Phase1 is a common global relabelling of phase0, so there are8 nominal checks but only4 structurally distinct pairs. Every pair runs the native predicates on actual strings with no doubles and labels within0..82. They all change the full graph despite equal scalar R/J/M within each pair. No graph was reduced to scalar counts to accept them.

|factor|body length|raw windows A/B|merged windows A/B|exact raw closures A/B|full graph|
|---|---:|---|---|---|---|
{chr(10).join(rows)}

All merged closure counts are0. No native closure69 crossing or native old/merged-card pass is certified. [All native attempts/hashes](../results/legal_segmentation_20261101/NATIVE.json). **NO_NATIVE_WITNESS in this finite menu is not negative evidence or a native sufficiency theorem.** No alternate menu was selected after those results.

The restricted H theorem applies to fixed local maximal-bijection detectors at either threshold scale: enumerate subintervals inside each union, test validity/predicates and the two guarded extensions. Every actual raw window appears, and every accepted reconstruction is an actual maximal window in the original scan domain. This determines segmentation and maps exactly; exact closures follow. The missing information in G is the ordered label-pair/conflict pattern, the cut and boundary extension data. The theorem does not silently promote H to the original conditioning object. Native G sufficiency remains unresolved.

The witness G fibre contains exactly **19 canonical n5 states**; the other **4356 canonical n5 states have zero support** for that fibre. [CHANNEL](../results/legal_segmentation_20261101/CHANNEL.json) lists every state and defines a deterministic cyclic successor on those19 states. It maps actual strings to actual strings, preserves the entire named G, lengths, no-double condition and cuts (cuts preserved: {channel_cuts}). Histogram preservation is {channel_hist}; even first-symbol preservation is {channel_open}; longer protected openings are not asserted. This finite permutation has an explicit inverse. No detailed balance, sampling uniformity, mixing or cipher/source conditional distribution follows. A separately declared artificial uniform law on the19 states would be invariant under the permutation, but is not an empirical null. Native base-mask positivity is not certified; this toy graph has R10/J2, outside the published native bands. No histogram/opening/B-preserving native graph-conditioned null has been established.

## Independent validation and execution

An independent C++ sliding observer and exhaustive interval observer agree on **all44284 toy states**, including complete maps and predicates. A separate BFS overlap merger, union-find positional graph, two-body pairwise closure formula, map-consistency/equality test, and noncommutation recount agree. Rich guarded reconstruction passes44284 toy plus16 native supplied strings. All16 native strings independently reproduce their full hashes and counts. Every toy row and the entire enumeration/native/witness output regenerate in empty task storage and compare canonically; renderer bytes also match. The five original actual pilot chains replay in separate empty storage. All14 named historical scientific files have unchanged SHA256/size. [VALIDATION](../results/legal_segmentation_20261101/VALIDATION.json).

The task-local watcher derives from790, uses correct proc_pid_rusage nanoseconds and wait4 seconds/microseconds, forwards interruptions to its own child's process group and collects that child. The corrected demonstration forwards SIGTERM15, exits0 and reports collected=true before numerical work. One initial demo had a missing `exit` builtin under−S; it was collected and fixed to `sys.exit`. A second, mistagged demo hit its own10s cap and was collected before numerical work. These are setup corrections, not value-changing logic repairs. **STARTUP_STALL0; numerical relaunches0; value-changing logic repairs0; late controls1.** Numerical/validation/native children all exit0 and are collected; no helper remains running. The original demo receipts are preserved in ignored bulk.

Execution uses the owner's absolute Python with−I−S−B through unchanged boot754, non-login pipes, first-statement markers/faulthandler, task-local temp/cache and a single serial numerical worker with library threads1. No Node replay was needed. Only task-owned paths were written. No step788 note/results, Eye data/read/hash/reconstruction/fit, new cipher cohort, source download, family test, unknown-key solver, recovery gate, private fixture, historical answer, other process, system setting, game, login, contact or external research post was accessed. Shared IDEAS/README/AGENTS/maps and other pending files remain untouched. Discovery rests through793; no882 fresh comparison or NOT_READY specification was launched. Git delivery is the expressly authorized repository push.

Reproduction and receipts: [exact commands](../results/legal_segmentation_20261101/REPRODUCE.md), [input pins](../results/legal_segmentation_20261101/INPUT_PINS.json), [compact artifact manifest](../results/legal_segmentation_20261101/ARTIFACT_MANIFEST.json), [ignored bulk manifest](../results/legal_segmentation_20261101/GENERATED_MANIFEST.json). Original old/merged cards and thresholds remain unchanged; **zero family points, zero actual key bits removed, zero recovery/gate credit**.

Unbuilt agent-only ideas, ranked by subjective plausibility divided by cost:

1. Freeze a sparse-anchor native lift that separates repeated anchor occurrences by≥24, rehearse the complete count69 chain first, then test literal equality of every union/edge:15minutes, plausibility0.8,3.2/hour.
2. Prove which guard/cut data can be removed from H without losing exact reconstruction, using tiny exhaustive fibres:20minutes, plausibility0.7,2.1/hour.
3. Enumerate a tiny same-G fibre under additional histogram and protected-opening constraints, explicitly listing zero-support states before proposing a null:30minutes, plausibility0.6,1.2/hour.

NEXT: Freeze and test a sparse-anchor native legal pair preserving every merged interval and positional edge, with the complete count69 consumer control before enumeration.
'''
assert sum(a['richer_fibres']for a in z['summaries'])==18816
(ROOT/'notes/LEGAL_SEGMENTATION_20261101.md').write_text(report)
pending='''# Step792 — lane2 Tier1 handoff

Actual detector-legal toy strings can share the full named positional merged graph while raw windows and closures differ. The eight frozen native lifts preserve scalar R/J/M but change the full graph, so native sufficiency and native graph-conditioned null positivity remain unresolved; the late count69 production control makes this run CONTROL_ORDER_MISSED, with zero family/key/gate credit.

|Step/Tier|Question|Evidence and result|Limits/artifacts|
|---|---|---|---|
|792 / Tier1|Can legal raw segmentation change with complete positional G fixed?|CONTROL_ORDER_MISSED; descriptive LEGAL_COUNTEREXAMPLE_TOY. Exhaustive44284 canonical states, lengths3–6,≤4labels, no doubles;1264 graphs,48 varying fibres. Minimal01010/10101 versus01010/10121 has raw3→4, closures0→1, identical3 unions/11 positional edges/components6+4; merged closures0.|Scaled length3/repeats1/literal≤1/4, no native Boolean-card or predictive-family claim. notes/LEGAL_SEGMENTATION_20261101.md; results/legal_segmentation_20261101/|
|792 / Tier1|Does a richer labelled graph determine segmentation?|Restricted theorem: G plus cuts and ordered label pairs with one-position guards reconstructs all raw maximal windows/maps.44284 toy and16 native supplied-string reconstruction checks pass.|Explicitly richer object; native positional sufficiency UNRESOLVED. PROOF.md, VALIDATION.json.|
|792 / Tier1|Native lift and lawful conditional channel?|NO_NATIVE_WITNESS in8 nominal/4 structural lifts. Exact toy fibre19states,4356zero-support n5states; cyclic actual-string channel preserves full G/no-doubles/cuts, loses histograms/first symbols.|No cipher prior/null p-value, mixing, native B positivity or recovery permission. Complete count69 consumer added late;0value repairs,0startup stalls,14historical hashes unchanged, exact empty rebuild. CHANNEL.json, LATE_CONTROL.json.|

NEXT: Freeze and test a sparse-anchor native legal pair preserving every merged interval and positional edge, with the complete count69 consumer control before enumeration.
'''
(ROOT/'notes/pending/step792_IDEAS_ROWS.md').write_text(pending)
clock('delivery_scientific_checkpoint',delivery=True,first_match='CONTROL_ORDER_MISSED',compact_outputs=True)
# Only owned task storage is enumerated. Manifest never traverses historical results.
def entry(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
save(D/'GENERATED_MANIFEST.json',dict(files=[entry(p)for p in sorted(G.rglob('*'))if p.is_file()],scope='Ignored task-owned generated storage only; includes original failed setup demos and all original/empty numerical products'))
paths=[p for p in D.iterdir()if p.is_file()and p.name not in ['ARTIFACT_MANIFEST.json','CLOCK.jsonl']]+[ROOT/'notes/LEGAL_SEGMENTATION_20261101.md',ROOT/'notes/pending/step792_IDEAS_ROWS.md']
save(D/'ARTIFACT_MANIFEST.json',dict(files=[entry(p)for p in sorted(paths)],self_excluded=True,live_clock_excluded=True))
print('792_DELIVERY_COMPLETE',flush=True)
