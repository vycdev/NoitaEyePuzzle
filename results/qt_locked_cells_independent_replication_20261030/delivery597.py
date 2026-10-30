import json,hashlib,pathlib,datetime,collections
import numpy as np
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';rows=json.loads((G/'main/scores.json').read_text());s=json.loads((D/'MAIN_SUMMARY.json').read_text());c=json.loads((D/'MAIN_COMPARISONS.json').read_text());v=json.loads((D/'VALIDATION.json').read_text());gate=json.loads((D/'PILOT_GATE.json').read_text())
by={(r['trial'],r['id']):r for r in rows};ts=sorted(t for t,id in by if id=='K0');rng=np.random.default_rng(597490000);extra={}
for a,b in [('QT_K0_2','K0'),('QT_TC6_2','K0'),('QT_TC6_3','K0'),('QT_K0_2','QT_TC6_2')]:
 for field in ('S2','E8','five_joint','six_joint','occ0','occ1','occ2','occ3','occ4','late'):
  get=lambda q: float(q['occ'][int(field[-1])] if field.startswith('occ') else q[field])
  ds=np.array([get(by[t,a])-get(by[t,b]) for t in ts]);draw=ds[rng.integers(0,64,(10000,64))].mean(axis=1)
  extra[a+' minus '+b+' '+field]={'mean':float(ds.mean()),'interval95':[float(x) for x in np.quantile(draw,[.025,.975])]}
(D/'PAIRED_ALL.json').write_text(json.dumps(extra,indent=2,sort_keys=True)+'\n')
lines=[]
for cell in A_CELLS if False else ('K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'):
 for lang in ('en','fi'):
  z=s[cell+'_'+lang];b=lambda x: '/'.join(f'{i:.3f}' for i in x)
  occ=' / '.join(f"{x['hits']}/{x['opportunities']} ({x['rate']:.4f})" for x in z['occupancy']);hits='/'.join(str(z['floor_hits'][x]) for x in ('passages','extras','closures','noncommuting','triangle_agreements','max_offsets'))
  lines.append(f"|{cell} {lang.upper()}|{b(z['S2_band'])}|{b(z['E8_band'])}|{z['pooled_S2']}/36864; {z['pooled_E8_numerator']}/{z['pooled_E8_denominator']}|{occ}|{hits}|{z['five_joint']}/{z['six_joint']}|")
body='\n'.join(lines)
text=f'''# Locked queued-reader cells: independent replication, October 30, 2026

**ARCHIVED_REPLAY_AGREES; fresh DIRECTION_CONFIRMED. No readable unknown text appeared or was sought.** This is a synthetic mechanism replication, not a null-law validation, cipher signal, weight change, fitted recovery, or recovery-gate result. Whole-block 95% paired intervals for all three QT early differences from K0 and the nested stronger-minus-weaker late contrast are below zero. These results are conditional on the frozen public books and source/key law; blocks share nine books and are not independent book samples.

Start 08:33:37 UTC, cap 10,800 seconds, single worker and numerical thread. Stage clocks: controls 08:37:56, pilot gate 08:38:20, main start 08:38:36, validation start 08:39:25, validation complete 08:39:52 UTC. The measured doubled largest-cell forecast was {gate['forecast_seconds']:.1f} seconds, below the 90-minute research allowance plus the separate 20-minute delivery reserve. It priced one validation scoring pass but omitted an explicit separate charge for the slow recount; this is a forecasting qualification, although the actual main and validation stages both finished in under two minutes. No Eye input, private fixture, game, external contact, protected-block null, or fitted recovery was used.

## Frozen design and controls

[Freeze](../results/qt_locked_cells_independent_replication_20261030/FREEZE.json) pins K0, LF4_TC6, QT_K0_2, QT_TC6_2, QT_TC6_3; queue blank handling, emit-before-update, d=2/3, modulo alphabet size, per-body reset, original spare site and nested eight/six action tapes. The unchanged TB3/A+BE3 public source/key factory and canonical passage discovery are declared shared dependencies; all 65 step582 input pins match. Original source and key modules have other exports, but the corrected adapter calls only their source/key functions. There is no producer encoding or measurement call in the corrected adapter. Conditional rejection counts and attempts are in [pilot](../results/qt_locked_cells_independent_replication_20261030/PILOT_GATE.json) and [main validation](../results/qt_locked_cells_independent_replication_20261030/VALIDATION.json); no outcome-selected redraw occurred. Source structural and key proposal caps remain unchanged.

Physical pull-deck versus independent inverse-location state agreed at every tick on 6,132 N7–N9 binary toy words through length 8, both delays and both guard settings; all exact decodes and label reversals passed. Isolated forks produced zero unguarded early equalities, 368 guarded early equalities and 640 guarded post-flush covariance failures in 34,560 checked post-flush ticks. Prewritten fixtures cover zero returns/undefined E8, recurrent versus first returns, lag 4/5/8/64, support 24/25 and a global triangle conflict. A closure passes only on 69 actual certificates: there is no arbitrary closure cap treated as a pass. Full-size supplied keys verify nested prefixes and exact decode.

Sixteen archived groups (8 EN/8 FI), all five cells, agree on source, key, ciphertext, every emitted tick, passages, guard counts and independent lag/structure fields: 80 packets and 82,160 characters. This is exact archived-group reproducibility, not a requirement that new sample counts match history. The actual summary/comparison/failure writers were rehearsed on both real archived rows and an empty rebuild.

Preparation fixes: the first unguarded toy trace incorrectly reported guard firings despite leaving ciphertext unchanged; it was fixed and the entire toy suite passed on its one rerun. The first archive harness called the producer's combined source packet function, which also executed its encoder and measurements; that attempt did **not** satisfy the independent-call rule. The source-only adapter replaced it and the full 16-group archive replay passed again. The first sensitivity rehearsal used unsuitable non-83 labels/short bodies and then hit a NumPy integer-power error; the fixture was corrected to 1,027-character, 83-label, no-double packets and rerun before the pilot. The first slow recount invocation had an indentation error; fixing it and rerunning passed. These rejected preparations are not credited as controls.

The fixed equality instrument plants eight early versus late events into complete packets. At n=64, two-sided alpha .05, 1,000 whole-packet resamples detected 1,000/1,000. These packets share the same deliberately large planted shift up to label permutations, so this establishes sensitivity only for that strong fixed instrument shift, not general power or a family-origin hypothesis. Pilot: 16 excluded matched blocks, 8 per language, 80 original packets, no protected-block nulls. No noisy pilot floor rate was used as a gate and no cell was reselected.

## Fresh main: per-language results

64 matched blocks, 32 EN and 32 FI, used identical source and key-core draws across five cells. Book quotas are EN 11/11/10 and FI 6/6/5/5/5/5. Every one of 320 original packets independently decoded and re-encrypted exactly (328,640 characters), with zero adjacent doubles. Percentile bands below are individual-group 2.5th/median/97.5th percentiles; pooled S2 is numerator/total lag 1–32 opportunities, pooled E8 is early numerator/S2. Occupancy bins are 1–4, 5–8, 9–16, 17–32 and 33–64. Floor hits are passage/extra/closure/noncommuting/triangle/retired offset; current joint omits offset, historical joint includes it. Every cell/language has triangle as its binding current floor.

|Cell/language|S2 band|E8 band|Pooled S2; E8|Pooled occupancy hits/opportunities (rate), five bins|Floor hits P/X/C/NC/T/O|Five/six joint|
|---|---|---|---|---|---|---|
{body}

The predeclared whole-block contrasts are:

|Difference|Mean|95% paired bootstrap interval|
|---|---:|---:|
|QT_K0_2 minus K0, early|{c['early_QT_K0_2']['mean']:.5f}|[{c['early_QT_K0_2']['interval95'][0]:.5f}, {c['early_QT_K0_2']['interval95'][1]:.5f}]|
|QT_TC6_2 minus K0, early|{c['early_QT_TC6_2']['mean']:.5f}|[{c['early_QT_TC6_2']['interval95'][0]:.5f}, {c['early_QT_TC6_2']['interval95'][1]:.5f}]|
|QT_TC6_3 minus K0, early|{c['early_QT_TC6_3']['mean']:.5f}|[{c['early_QT_TC6_3']['interval95'][0]:.5f}, {c['early_QT_TC6_3']['interval95'][1]:.5f}]|
|QT_K0_2 minus QT_TC6_2, late 9–64|{c['late_stronger']['mean']:.5f}|[{c['late_stronger']['interval95'][0]:.5f}, {c['late_stronger']['interval95'][1]:.5f}]|

Intervals are 10,000 fixed-seed paired whole-block percentile bootstrap resamples, pointwise, not independent-book intervals. The broader unselected S2, E8, each occupancy bin and joint contrasts are in [PAIRED_ALL](../results/qt_locked_cells_independent_replication_20261030/PAIRED_ALL.json); no CANDIDATE/PARTIAL verdict is inherited or created.

## Independent validation and reproduction

Eight fresh main blocks (4 EN/4 FI), all five cells, regenerated into empty owned storage and matched canonical full packet JSON, source, key, ciphertext and fast score exactly. A separately written slow position/graph recount agreed on all 40 packets; all summary, comparison and failure tables rebuilt byte-for-byte from the saved main score rows. [Validation](../results/qt_locked_cells_independent_replication_20261030/VALIDATION.json) includes book quotas, rejections and attempts. [Generated manifest](../results/qt_locked_cells_independent_replication_20261030/GENERATED_MANIFEST.json) records size and SHA-256 for ignored bulk files; [reproduction commands](../results/qt_locked_cells_independent_replication_20261030/REPRODUCE.md) and frozen hashes bind the workflow. This does not establish null mixing, guard/flush attribution or a cipher-family exclusion.
'''
(D.parents[1]/'notes/QT_LOCKED_CELLS_INDEPENDENT_REPLICATION_20261030.md').write_text(text)
(D.parents[1]/'notes/pending/step597_IDEAS_ROWS.md').write_text('''# Step 597 handoff\n\nThe independently rebuilt queued readers reproduce the archived groups and show the same early suppression and stronger-tape late reduction in 64 fresh matched groups. Triangle support is the binding current floor in every cell and language; this synthetic result neither validates a null law nor recovers readable Eye text.\n\n| Tier | Task | Result | Evidence |\n|---|---|---|---|\n| 1 | Locked queued-reader five-cell independent replication | ARCHIVED_REPLAY_AGREES; DIRECTION_CONFIRMED; no weight change | [Report](../QT_LOCKED_CELLS_INDEPENDENT_REPLICATION_20261030.md); 16 archived groups, 64 fresh matched blocks, 8-block independent recount |\n''')
print('report rows',len(lines))
