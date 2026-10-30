"""Rebuild only Stage 1 and the binding insensitive stop; never open Eye input."""
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
 os.environ[name]='1'
import pathlib,json,hashlib,datetime,statistics,collections,math,sys
from fractions import Fraction
import pipeline as s
P=s.P;G=s.G;R=s.R

def exact_integer_power(rows):
 """Count ordered bootstrap samples by threshold, using integer polynomials."""
 groups={t:{r['level']:r for r in rows if r['trial']==t} for t in sorted({r['trial'] for r in rows})}
 pairs=[dict(language=g[0]['language'],z=g[0]['corrected'][1],a=g[10]['corrected'][1]) for g in groups.values()]
 cohorts=[[p for p in pairs if p['language']==lang] for lang in ['en','fi']]
 denominator=math.prod(len(c)**4 for c in cohorts)
 def count(t,strict):
  polynomial=[1]
  for c in cohorts:
   eligible=[p for p in c if p['z']<t or (not strict and p['z']==t)]
   u=sum(p['a']>t for p in eligible);v=len(eligible)-u
   coeff=[math.comb(4,k)*u**k*v**(4-k) for k in range(5)]
   out=[0]*(len(polynomial)+4)
   for i,a in enumerate(polynomial):
    for j,b in enumerate(coeff):out[i+j]+=a*b
   polynomial=out
  return sum(polynomial[6:])
 numerator=sum(count(t,False)-count(t,True) for t in sorted({p['z'] for p in pairs}))
 f=Fraction(numerator,denominator)
 return {'passing_ordered_bootstrap_samples':numerator,'all_ordered_bootstrap_samples':denominator,'exact_probability':str(f),'probability':float(f),'percent':float(f*100),'cohort_sizes':[len(c) for c in cohorts],'scope':'Exact empirical paired bootstrap conditional on these 32 source/key groups; not a population power confidence bound.'}

def summary(rows):
 out={}
 for dose in [0,5,10,20]:
  a=[r for r in rows if r['level']==dose]
  out[str(dose)]={'n':32,'accepted_packet_count':sum(r['accepted_windows']>0 for r in a),'detection_fraction':sum(r['accepted_windows']>0 for r in a)/32,'corrected_median':[statistics.median(r['corrected'][d] for r in a) for d in range(2)],'true_total_median':[statistics.median(r['total'][d] for r in a) for d in range(2)],'corrected_valid':[sum(r['valid'][d] for r in a) for d in range(2)],'false_endpoint_max':[max(r['false_endpoints'][d] for r in a) for d in range(2)],'false_endpoint_median':[statistics.median(r['false_endpoints'][d] for r in a) for d in range(2)]}
 return out

def report(doc):
 d=doc['detectability'];power=doc['exact_power'];a=d['summary']
 lines=['# Forced repeat coverage: Eye versus natural prose V2 — step 532','',
 '**ESTIMATOR_INSENSITIVE. No readable unknown text appeared or was sought.** The mandatory Stage 1 whole-group pilot-power prediction is below 0.5, so the task requires a stop before rehearsal, natural-reference generation, the binding pilot or Eye access. The pre-registered scoreboard receives no change.','',
 'Start: 2026-10-30 06:15:03 UTC. The hard cap is four hours; UTC elapsed is conservatively charged as measured awake time on this never-sleeping Mac. Stage boundaries and checkpoints are in CLOCK.jsonl. One serial numerical worker was used at a time. A requested `nice -n 10` priority reduction was denied by the sandbox (`setpriority: Operation not permitted`); the command continued at its existing priority. No process or system setting was changed, and no helper remains running.','',
 'The detector, score cutoff ≥97, correction q_all=0/q_post=48 and domains 1,027/867 are unchanged from the fresh 498b continuation and step 524. INSTRUMENT_FREEZE.json, PRIOR_INSTRUMENT_FREEZE.json and both input-pin receipts record their byte identities. This is a coverage statistic, not a decoder; no key, plaintext, letter names or cipher class is recovered.','',
 'Stage 1 uses the physical **unerased** 489 TB3 A+BE3 pinned-book source because the required prediction concerns Stage 3’s unerased natural-source pilot. Additional matched unplanted packets supply that prediction’s baseline. No erasure, new reference law, dose tuning or outcome-based seed selection was introduced. Trial IDs are the 32 consecutive uniform seeds 532900000–532900031, outside the reference/pilot namespace; all four dose arms retain the same source/key group. They yield 11 English and 21 Finnish groups. The natural pilot’s specified four-English/four-Finnish balance is imposed in the exact bootstrap, rather than selecting Stage 1 seeds for language.','',
 '| Planted dose | Packets with ≥1 accepted window | Corrected median all/post | True total median all/post | Corrected ≤ total all/post | False endpoint median post; maximum |',
 '|---|---:|---:|---:|---:|---:|']
 for dose in [0,5,10,20]:
  v=a[str(dose)];pair=lambda k:'/'.join(f'{x:g}' for x in v[k])
  lines.append(f"| {dose}% | {v['accepted_packet_count']}/32 (100%) | {pair('corrected_median')} | {pair('true_total_median')} | {pair('corrected_valid')} of32 | {v['false_endpoint_median'][1]:g}; {v['false_endpoint_max'][1]} |")
 lines += ['',
 'The 5/10/20% plants contain 52/104/206 endpoint positions, all in the post domain. True total coverage counts every repeated four-gram occurrence, including inherited, incidental, same-body and overlapping occurrences. Both counters agree; all 128 packets pass independent inverse-location physical decode and exact re-encryption across **131,456 characters**, with no adjacent ciphertext doubles. All 128 corrected estimates are below their total truth in both domains. These finite results do not turn the correction into a universal logical lower bound.','',
 '**Single-packet acceptance is already 100% at zero dose.** The smallest tested positive dose with at least half accepted is therefore 5%, but there is no identifiable positive detection threshold: even the unplanted baseline exceeds one half. Counting any accepted window does not establish detection of the newly added copy. The estimator sees inherited sharing in this source, which makes the required above-baseline pilot much harder.','',
 f"The exact whole-group prediction is **{power['exact_probability']} = {power['probability']:.12g} ({power['percent']:.6f}%)**: {power['passing_ordered_bootstrap_samples']:,} passing ordered bootstrap samples out of {power['all_ordered_bootstrap_samples']:,}. Each bootstrap draw retains its matched unplanted and +10% packet; four groups are resampled from each language with replacement. For each possible maximum unplanted post value t, the integer polynomial counts samples with that maximum and at least six positive values strictly above t. The unplanted nearest-rank 95th percentile of eight is exactly its maximum. A separate 256-sample exhaustive toy oracle agrees with the pre-frozen floating implementation, and an independent exact-integer implementation reproduces it to floating precision. This is exact conditional empirical bootstrap power, not a population guarantee or a new binding pilot. No approximation using the 100% acceptance fraction was substituted for the actual decision rule.",'',
 'Within matched whole packets, the median corrected-post increments at 5/10/20% are 16/17.5/52 positions. Differences between the arm medians are different statistics and are not substituted for those paired increments. The +10% gain is small relative to whole-packet baseline variation; the exact predicted power is well below the frozen 0.5 stop threshold.','',
 '| Requested downstream quantity | Result |','|---|---|',
 '| Stage 2 guaranteed-positive rehearsal and all finalizer branches | NOT RUN: binding Stage 1 stop; not a failed rehearsal |',
 '| K0 natural median and central 95% all/post band | NOT GENERATED |',
 '| LF4-TC6 natural median and central 95% all/post band | NOT GENERATED |',
 '| K0 and LF4-TC6 pilot separation counts | NOT RUN; not 0/8 |',
 '| Eye corrected all/post coverage | NOT MEASURED; Eye cache read/hash/application count 0 |',
 '| Equivalent planted dose and interval | NOT IDENTIFIABLE: no Eye-minus-natural difference was measured |',
 '| False alignments explaining an Eye excess | NOT MEASURED; Stage 1 false-endpoint counts above are conditional diagnostics only |',
 '| 200 protected-block shuffled Eye nulls | NOT RUN: downstream Eye access is gated off |',
 '| Scoreboard | No change for ESTIMATOR_INSENSITIVE |','',
 'The Stage 2 positive selection rule was frozen before Stage 1: select the first 20% packet by trial ID with an accepted window. It was not executed because this stop takes precedence. Step 524’s five serialized fixtures and failed positive receipt remain unchanged. Stage 1’s actual exporter → unchanged detector → two independent union counters → correction → report renderer is rebuilt byte-for-byte in a task-owned empty directory. The exact bootstrap calculation, summaries and stop report also rebuild from the serialized packets. This audit earns no Stage 2 rehearsal PASS and cannot release a downstream stage.','',
 'This is a genuine finite-prior sensitivity result under the frozen natural pilot rule, not an implementation blocker, estimator invalidity finding, plaintext claim or cipher-family exclusion. The source/key model is conditional on the pinned public books, tree, fork and inherited sharing. The output does not change family weights or earn recovery-gate credit. The owner’s 98% plus certified-equivalence gate remains unchanged.','',
 'No Eye-containing file was opened or hashed, including the authenticated 487 cache. No private fixture, historical Eye answer, game, saves, login, download, package installation, external post/contact, unrelated process, system setting, power setting or event log was accessed. All task writes, bulk and caches remain repository-local. The solver and coset lines are not reopened. Lane 1 folds incoming ledger handoffs, updates the five-sentence daily summary and current brief, rebuilds the research map, checks its tests and the staged artifact budget, and commits/pushes this result.','',
 'Receipts: [freeze](../results/forced_repeat_eye_vs_natural_v2_20261030/INSTRUMENT_FREEZE.json), [Stage 1 rows](../results/forced_repeat_eye_vs_natural_v2_20261030/DETECTABILITY.json), [exact power](../results/forced_repeat_eye_vs_natural_v2_20261030/EXACT_POWER.json), [stop seal](../results/forced_repeat_eye_vs_natural_v2_20261030/OUTPUT_SEAL.json), [rebuild](../results/forced_repeat_eye_vs_natural_v2_20261030/REBUILD.json), and [reproduction](../results/forced_repeat_eye_vs_natural_v2_20261030/REPRODUCE.md).','',
 'NEXT: Build and power-test a whole-packet incremental-repeat statistic on fresh unerased natural-source pairs, with inherited sharing controlled and all Eye inputs sealed.','']
 return '\n'.join(lines)

def seal():
 s.verify();s.clock('insensitive_closeout_before');d=s.get(P/'DETECTABILITY.json');assert d['verdict']=='ESTIMATOR_INSENSITIVE'
 exact=exact_integer_power(d['rows']);assert abs(exact['probability']-d['predicted_pilot_power']['probability'])<1e-12
 s.put(P/'EXACT_POWER.json',exact)
 assert summary(d['rows'])==d['summary']
 doc={'verdict':'ESTIMATOR_INSENSITIVE','detectability':d,'exact_power':exact,'eye_read_count':0,'downstream':'NOT RUN: pre-registered Stage1 predicted power <0.5'}
 s.put(P/'REPORT_INPUT.json',{'verdict':doc['verdict'],'DETECTABILITY':s.pin(P/'DETECTABILITY.json'),'EXACT_POWER':s.pin(P/'EXACT_POWER.json'),'eye_read_count':0,'downstream':doc['downstream']})
 (P/'REPORT.md').write_text(report(doc))
 s.put(P/'OUTPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verdict':doc['verdict'],'Eye_read_hash_application_count':0,'files':{f:s.pin(P/f) for f in ['DETECTABILITY.json','EXACT_POWER.json','REPORT_INPUT.json','REPORT.md','closeout.py']}})
 s.clock('insensitive_checkpoint')

def rebuild():
 s.verify();s.clock('stage1_empty_rebuild_before');d=s.get(P/'DETECTABILITY.json')
 assert s.pin(G/'detectability/packets.jsonl')==d['packets']
 target=G/'final_empty_rebuild';target.mkdir(exist_ok=False)
 rows=s.rebuild_route(G/'detectability_route',target/'route')
 assert rows==d['rows'] and summary(rows)==d['summary']
 exact=exact_integer_power(rows);assert exact==s.get(P/'EXACT_POWER.json')
 s.put(target/'EXACT_POWER.json',exact)
 text=report({'verdict':'ESTIMATOR_INSENSITIVE','detectability':dict(d,rows=rows,summary=summary(rows)),'exact_power':exact})
 (target/'REPORT.md').write_text(text);assert (P/'REPORT.md').read_bytes()==(target/'REPORT.md').read_bytes()
 s.put(P/'REBUILD.json',{'status':'PASS','scope':'Stage1 only: 128 serialized packets -> actual exporter -> unchanged detector -> independent interval/set union counters -> correction -> rows and renderer; all route outputs byte identical. Independent exact-integer power and stop report reconstructed in empty directory.','physical_packets':128,'physical_characters':sum(r['physical']['chars'] for r in rows),'Stage2_rehearsal_credit':False,'Eye_read_hash_application_count':0,'report':s.pin(P/'REPORT.md')})
 s.clock('stage1_empty_rebuild_checkpoint')

if __name__=='__main__':
 {'seal':seal,'rebuild':rebuild}[sys.argv[1]]()
