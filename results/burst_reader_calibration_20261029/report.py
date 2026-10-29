"""Compact final delivery from frozen summaries; no raw Eye access."""
from common import *
import csv,io,math

def main():
    clock('4 before report')
    pilot=read('PILOT.json');decision=read('VERDICT.json');main=read('MAIN.json') if (OUT/'MAIN.json').exists() else None
    power=', '.join(f"{s} AUC={v['auc_LF4_vs_LF3']:.9f}" for s,v in pilot['power'].items())
    txt=['# Burst reader-score calibration, step338','',f"**{decision['verdict']}.** No readable Eye text appeared or was sought. The binding pilot used32 fresh whole nine-message groups per truth reader and one matched304-style block null per group. {power}. The required AUC is≥.75 under either score.",'',
         'This tests whether the descriptive327 burst ratio identifies a reader under a declared full-length synthetic prior. It does not fit an Eye key, recover plaintext, provide a calibrated Bayes factor, exclude a cipher family, promote a cipher SIGNAL/Tier2 result, or earn recovery-gate credit. Only committed327 MAIN.json/EYE.json summaries were read; no raw Eye file was opened or hashed.','',
         '## Frozen experiment','',
         'The9 lengths are98/102/117/101/136/123/118/119/113, with the full published opening tree (all2; six-body5; four-body9; three-body20; E1/W1/E2 at24). Each fork child independently chooses50% independent same-book continuation,25% near-duplicate with0–4 additional substitutions, or25% near-duplicate with1–2 indels. Distinct sibling fork letters enforce the exact known opening tree; these mandatory forks are separate from additional edits. Later descendants overwrite their suffix; cropping can hide edits. Both scores receive only output bursts, without branch types/counts/mixture weights. This is a conditional two-book source law, not an estimate of the Eye edit process.','',
         'EN pg1400 and FI pg11940 are balanced. All4 readers share each source and base key; LF3/LF4/K0 use the same TC8 actions, and historical TB3 uses its TC16 actions. Histories reset to zero per body; the temporary previous-output guard and read definitions are unchanged. The4×3 matrices have4 truth arms and3 scored candidates LF4/LF3/K0, with TB3 as a challenger truth.','',
         'S1 is the327 score code and probabilities unchanged (bins1–24 and≥25, Jeffreys.5, pooled short-window k1–k4 spectra). S2 has120 bins and Jeffreys.5, learned only from out-of-fold truth groups:8 balanced matched-replicate folds exclude the entire replicate, all matched arms and nulls. No group scores itself; TB3 and nulls never train candidate spectra. Eye S2 is the mean of its8 fold-model log scores using only the published burst lists. Synthetic scores use their own heldout fold; finite training-fit variation remains a limitation.','',
         'Every selected pair uses the exact327 finalizer: opening excluded as a count but its last equality anchors the first burst; truncate after the last aligned equality; exclude the terminal unequal run. Bursts/pairs are correlated and their number varies. Whole-group empirical distributions, rather than independent-burst sample sizes, define this calibration.','',
         '## Rehearsal and power','',
         'Namespace338000000 supplied2 throwaway groups per reader plus matched nulls. The complete serialized production finalizer ran twice with identical summaries, score streams and S2 spectra. The copied S1 function reproduces EYE.json’s entire aggregate object exactly, including LF4/LF3=2.30831e7, from50 published bursts. Boundary/mutation controls exercise the real finalizer. The protocol, complete scientific code and input hashes were sealed before the first draw.','',
         f"Namespace338100000:32 groups per reader,128 originals+128 matched nulls. {power}. AUC uses per-group log(LF4/LF3), LF4 positive and LF3 negative, with half credit for ties. The pilot gate was {'passed' if pilot['power_pass'] else 'failed'}.",'']
    if main is None:
        txt+=['The frozen instruction requires stopping as TOO_WEAK when neither AUC reaches.75. Accordingly namespace338200000 was not drawn:0/256 main groups per reader. Main confusion matrices, Eye percentiles, full-window Eye S2 calibration and the chance rate of reaching2.3e7 are **not estimated**; a two-group rehearsal is not scientific evidence for those quantities. This is a completed mandatory-stop result, not an externally blocked main or a negative reader identification.','']
    else:
        txt+=['## Sealed main and Eye calibration','',
              'Namespace338200000 supplied256 groups per reader:1024 originals+1024 matched nulls. Every raw group and worker receipt was closed and hashed before finalization. Full distributions, all nulls, chance counts and fold Eye scores are in MAIN.json and PAIRWISE.csv. Empirical quantiles use linear interpolation; Eye percentiles use midranks.','']
        for score in ('S1','S2'):
            s=main['summary'][score];txt +=[f'### {score}','', '|Truth / argmax|LF4|LF3|K0|','|---|---:|---:|---:|']
            for r in READERS:txt.append('|'+r+'|'+'|'.join(str(s['confusion'][r][c]) for c in CANDIDATES)+'|')
            txt+=['','|LF4/LF3 population|Eye percentile|≥2.3e7 count /256|','|---|---:|---:|']
            for r in READERS:
                d=s['pairwise_distributions']['LF4/LF3'][r];c=s['chance_LF4_over_LF3'][r]['literal_2.3e7'];txt.append(f"|{r}|{d['eye_percentile_midrank']:.3f}%|{c['hits']}/{c['n']}|")
            txt+=['']
        txt +=[f"Frozen verdict: **{decision['verdict']}**. CALIBRATED_X requires every X/Y contrast to meet the own-reader central95 and every-other-truth99th-percentile conditions under both scores. ALL_MISFIT means every truth fails at least one coordinate of the S2 marginal central99 rectangle; it is not a joint99% region. The exact per-contrast checks are in VERDICT.json.",'']
        buf=io.StringIO();w=csv.writer(buf);w.writerow(['score','ratio','population','n','mean','sd','q005','q025','median','q975','q99','q995','EyeLogRatio','EyePercentile','hitsGEeye'])
        for score in ('S1','S2'):
            for key,pops in main['summary'][score]['pairwise_distributions'].items():
                for pop,d in pops.items():
                    q=d['quantiles'];w.writerow([score,key,pop,d['n'],d['mean'],d['sd'],q['0.005'],q['0.025'],q['0.5'],q['0.975'],q['0.99'],q['0.995'],d['eye_log_ratio'],d['eye_percentile_midrank'],d['at_or_above_eye']])
        (OUT/'PAIRWISE.csv').write_text(buf.getvalue())
    txt+=['## Verification, limits and delivery','',
          'Every original body passes published-engine encode/decode and independent inverse-location forward/inverse replay. Every original and null has exact lengths, all36 opening relationships and zero adjacent repeats. Nulls preserve exact body histograms, opening/fork sites and all original detected block positions under one common feasible label permutation;2048 transposition proposals plus histogram-conditioned residual shuffle follow304, with only seed namespace changed. This is not a uniform/mixing-certified null. Independent burst counts match every scored packet. Eight full/fast key-factory comparisons run in every worker call. A fresh8-replicate seed replay is byte-identical to the corresponding sealed scientific stream.','',
          'One serial Node worker, one thread/pool; no packages/downloads were needed. The own-process priority request and inherited result are in PRIORITY.json. START.json/CLOCK.jsonl give UTC and maximum anchored-monotonic/UTC elapsed time against the3.5-hour cap; the owner-described Mac never sleeps. All task/cache/bulk writes stay in task-owned repository storage. No running-step forbidden path, private fixture/historical answer, game/save/login/contact/external post, other-process intervention, settings/power or event logs were accessed. Shared ledgers/maps and AGENTS.md were not edited.','',
          'NEXT: Design a whole-group reader statistic using burst locations and censoring, and test its LF4-versus-LF3 power on a separately frozen source prior before any Eye use.','']
    (ROOT/'notes/BURST_READER_CALIBRATION_20261029.md').write_text('\n'.join(txt))
    pending=['# Step338 Tier1 rows','',
       'The frozen burst reader score was tested on fresh full-length nine-message groups with unknown continuation edits and matched block-preserving nulls. '+('Both pilot AUCs failed the required.75 power threshold, so the main calibration was correctly stopped.' if main is None else f"The sealed256-group-per-reader main gives the predeclared verdict {decision['verdict']}, conditional on the frozen source/key prior."),'',
       '|Hypothesis|Expected observation|Test|Result|','|---|---|---|---|',
       f"|327’s LF4-over-LF3 composite burst ratio reliably identifies whole groups.|AUC≥.75 under S1 or full-window cross-fit S2.|32 groups per truth reader, balanced EN/FI; hierarchical50/25/25 continuation prior;304 matched nulls.|**{'UNCLEAR / '+decision['verdict']}**: {power}; main groups/reader={256 if main else 0}. No readable text or key fit.|",'',
       'Report: notes/BURST_READER_CALIBRATION_20261029.md; receipts: results/burst_reader_calibration_20261029/. No cipher SIGNAL, Tier2 promotion or recovery-gate credit.','']
    (ROOT/'notes/pending/step338_IDEAS_ROWS.md').write_text('\n'.join(pending))
    manifest=[pin(p) for p in sorted(GEN.iterdir()) if p.is_file()]
    save('GENERATED_MANIFEST.json',{'files':manifest,'total_bytes':sum(p['bytes'] for p in manifest)})
    clock('4 report checkpoint')

if __name__=='__main__':main()
