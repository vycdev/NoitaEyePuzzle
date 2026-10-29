"""Compact receipts and lane1 handoff; reads only this run's closed outputs."""
from common import *

def f(x):return f'{x:.6f}'
def cell(z):return f(z['AUC']) if 'AUC' in z else 'FAILED (frozen optimizer)'
def table(headers,rows):return '|'+ '|'.join(headers)+'|\n|'+ '|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+ '|'.join(map(str,r))+'|' for r in rows)+'\n\n'

def report():
 clock('Closeout before report and manifest');d=load('NULL_DIAGNOSIS.json');p=load('PROTOCOL_V2.json');main=load('MAIN.json') if (O/'MAIN.json').exists() else None;eye=load('EYE_READ.json') if (O/'EYE_READ.json').exists() else None
 title='# Discriminator ceiling v2 — step326\n\n'
 verdict=eye['full']['verdict'] if eye else p.get('stopped','INCOMPLETE')
 text=title+f'**Verdict: {verdict}. Stage1: {d["classification"]}.** No readable Eye plaintext appeared. This study classifies ciphertext summaries; it does not recover a key or plaintext and earns no recovery-gate credit.\n\n'
 text+='## Replay and null diagnosis\n\nStep 320 namespace 320000000 was regenerated from its unchanged worker, feature and learner code. All 20 pilot AUCs match exactly, including 0.6357421875; FEATURE_SEAL.json is byte-identical to 320. The copied common helper changes only the time cap to12600 seconds.\n\n'
 rows_=[]
 for family in ['independent32','independent64','same_source32','same_key32']:
  for s in ['out','all']:
   for k in ['logistic','knn']:
    z=d['families'][family][s][k];rows_.append([family,s,k,z['n'],f(z['mean']),f(z['q95']),f(z['central95'][0])+'–'+f(z['central95'][1]),f(z['observed320_percentile']),f(z['upper_rank_p'])])
 text+=table(['Null family','Block','Learner','Replicates','Mean AUC','95th percentile','Central95%','320 empirical CDF','320 upper-rank p'],rows_)
 z=d['independent32'];inside=z['central95'][0]<=d['observed320']<=z['central95'][1]
 text+=f'The predeclared primary is all-block logistic. The observed320 AUC lies {"inside" if inside else "outside"} the 32-group central95% interval; {z["observed320_percentile"]:.1%} of fresh replicates are at or below it. Both independent-size means must be ≤ .55 for NOISE. Driving factor: {d["driving_factor"] or "none under the declared classification"}; factor means are diagnostics rather than independent causal proofs. Ambiguous flag: {d["ambiguous"]}.\n\n'
 fresh=load('INDEPENDENT32.json')['values'];above=sum(q['all']['logistic']>.60 for q in fresh)
 text+=f'The empirical 32-group primary null SD is {z["SD"]:.6f}; {above}/{len(fresh)} fresh nulls exceed the original .60 instrument cutoff. These are descriptive calibration quantities, without a new selected cutoff.\n\n'
 perm=load('PERMUTATIONS.json');text+=f'{perm["n"]} within-group label-swap permutations of320 features passed through the complete nested 4-fold selection pipeline, with directions unflipped.\n\n'
 text+=table(['Block','Learner','Mean','95th percentile','Central95%','320 upper-rank p'],[[s,k,f(v['mean']),f(v['q95']),f(v['central95'][0])+'–'+f(v['central95'][1]),f(v['upper_rank_p'])] for s,ks in perm['summary'].items() for k,v in ks.items()])
 text+='## Frozen v2 rule and rehearsal\n\n'+p['rule']+'. Positive control AUC 1.000000. No feature, cipher arm, learner, grid or direction changed. Null-factor adjustment: '+str(p.get('null_factor'))+'.\n\n'
 if main:
  text+='The full serialized main/finalizer path was rehearsed on 4 training and 4 test groups before PROTOCOL_V2 was sealed, including every verdict branch, all block ablations, JSON roundtrip, full packet plus 9 omissions and rejection of a second input read. The initial balanced four-group dummy exposed an empty-fold kNN indexing issue: it populates only two fixed folds. That failed fixture is preserved; the successful dummy uses four English training groups to populate all four frozen folds and a balanced four-group test set. No learner or scientific main setting changed (REHEARSAL_FIX.json). Stage 3 has 128 training groups and 64 separately generated test groups, balanced by language, over 7 cipher arms plus the duplicate K0 null control. The duplicate null is excluded from 7-class softmax.\n\n'
  text+='There are 127 independent size-matched null replicates, each with its own 128 training groups and 64 test groups; tuning uses training only. This count was frozen to permit Holm 6 significance: minimum rank p=1/128=.0078125, rather than 1/41=.02439 with 40 replicates. Pairwise inference uses primary out-of-card logistic, unflipped second-arm-positive AUC, empirical upper rank and Holm alpha.05. Intervals use2000 matched-group bootstrap resamples stratified by language.\n\n'
  text+='## Held-out main\n\n'
  rows_=[]
  for key,ss in main['heldout'].items():
   if all(a in ARMS[:4] for a in key.split('/')) or key=='K0/K0-independent':
    for s in ['out','all']:
     for kind in ['logistic','knn']:
      z=ss[s][kind];rows_.append([key,s,kind,f(z['AUC']),f(z['CI95'][0])+'–'+f(z['CI95'][1]),f(z['null_rank_p']),f(z['Holm_p']) if 'Holm_p' in z else 'descriptive',str(z.get('SEPARABLE','descriptive'))])
  text+=table(['Pair','Block','Learner','AUC','Group-bootstrap95%','Null-rank p','Holm p','SEPARABLE'],rows_)
  text+='All 22 pair tables and every single-block/all-minus-block ablation are in MAIN.json. Primary persistent-pair block ablations follow; they are descriptive and cannot replace the frozen primary.\n\n'
  text+=table(['Pair','P','T','S','C','minusP','minusT','minusS','minusC'],[[key]+[cell(ss[s]['logistic']) for s in ['P','T','S','C','minus_P','minus_T','minus_S','minus_C']] for key,ss in main['heldout'].items() if all(a in ARMS[:4] for a in key.split('/'))])
  if main.get('failed_fits'):
   text+=f'{len(main["failed_fits"])} descriptive ablation fits hit the unchanged optimizer cap. Those cells have explicit FAILED status; no failed iterate or reduced grid was accepted. The controller was given error handling before test generation, with successful-model/validation equality verified on the four-group dummy (OPERATIONAL_AMENDMENT.json). Every required out/all model had to succeed before test generation. The numerical receipt pins the first failure at K0/LF4, S only, penalty .01, fold0, iteration300, max gradient .00721846 versus the frozen .001 acceptance threshold. This leaves these individual ablation endpoints incomplete under the user’s unchanged-learner restriction; it does not supply a negative AUC.\n\n'
  text+='## Calibration and typicality\n\nSeven-arm softmax uses step 320’s penalty selection and out-of-fold temperature fit; training reliability holds each validation fold out of temperature estimation. Test reliability is evaluated on independently generated sealed test groups. These probabilities are conditional on this finite synthetic prior, not posterior probabilities that a real cipher family is true.\n\n'
  text+=table(['Set','Test accuracy','Test ECE'],[[s,f(v['accuracy']),f(v['ECE'])] for s,v in main['test_reliability'].items()])
  text+=table(['Set','Confidence bin','N','Accuracy','Mean confidence'],[[s,f(v['lower'])+'–'+f(v['upper']),v['n'],f(v['accuracy']),f(v['confidence'])] for s,z in main['test_reliability'].items() for v in z['bins']])
  text+='Per-arm Mahalanobis models use training means/scales and .5 empirical + .5 identity covariance; 64 test distances form each reference distribution. Typicality is the upper-tail midrank,1−(less+.5equal+.5)/65; larger is more typical. Resolution is 1/65 and the minimum is .007692. MAIN.json retains out-of-card and all block reference summaries and mean calibrated probabilities by true test arm.\n\n'
 if eye:
  text+='## One Eye read\n\nFINAL_SEAL was written before the exclusive create+flock. The finalizer opened data/derived/messages.json once, removed c0, and computed full and leave-one-message-out summaries from the same bytes. There was no Eye-dependent fitting, selection or decoder. All-nine lengths, opening tree and published prior summaries were already known; this is held-out synthetic validation, not a fresh reserved-message prediction.\n\n'
  full=eye['full'];text+=table(['Arm','All-block probability','Out probability','Out typicality','All typicality','LOMO all-probability range','LOMO out-typicality range'],[[a,f(full['probabilities']['all'][a]),f(full['probabilities']['out'][a]),f(full['typicality']['out'][a]['typicality']),f(full['typicality']['all'][a]['typicality']),f(eye['probability_spreads']['all'][a]['min'])+'–'+f(eye['probability_spreads']['all'][a]['max']),f(eye['out_typicality_spreads'][a]['min'])+'–'+f(eye['out_typicality_spreads'][a]['max'])] for a in ARMS])
  text+=f'Final verdict: **{full["verdict"]}**. '
  if 'driving_block' in full:text+=f'Driving block: {full["driving_block"]}; minimum per-arm distance/reference99 ratios: '+json.dumps(full['driving_block_min_distance_over_ref_q99'])+'. '
  text+='Omission verdicts: '+json.dumps({n:z['verdict'] for n,z in eye['leave_one_message_out'].items()})+'. These describe sensitivity of the fixed classifier, with matched omission references; no omitted-Eye retraining occurs.\n\n'
 text+='## Scope, checks and preservation\n\nThis is a ceiling for the frozen finite learner bank and the specified nine-book/source/key mixture only. It cannot bound arbitrary discriminators or establish an information-theoretic ceiling. Typicality and classification can diagnose source/model mismatch but cannot identify a cipher or plaintext. No new readable text, verified decoder, recovery credit or Tier2 promotion is claimed.\n\n'
 vals=[json.loads(f.read_text()) for f in O.glob('*_VALIDATION.json')];text+=f'{sum(v.get("packets",0) for v in vals):,} generated packets have independent physical decryption/re-encryption checks ({sum(v.get("physical_reencrypted_characters",0) for v in vals):,} characters); canonical card counters and detector spot checks run in every extraction. Complete audit details are in FINAL_AUDIT.json when main completed. All input dependencies, including320’s formerly unclosed lazy dependency, were pinned in INPUT_CLOSURE before fresh null draws.\n\n'
 clocks=[json.loads(s) for s in (O/'CLOCK.jsonl').read_text().splitlines()];text+=f'Start {load("START.json")["start_utc"]}; latest checkpoint {clocks[-1]["utc"]}, charged {clocks[-1]["charged_seconds"]:.3f} seconds, 12600-second cap. Charge is max UTC/monotonic elapsed. The legacy replay retains step 320 stage labels in its clock lines; it is step 326 Stage 0. One serial worker and numerical pools 1; no installation or network fetch. The launcher records inherited below-normal priority 10; an attempted additional nice+10 was denied by the sandbox and changed no setting. No power/event logs were accessed.\n\n'
 text+='Only this task’s result directory, report and pending handoff are written. Historical320 bytes and other running-step paths remain unchanged. No scratch/private fixture, historical Eye answer, game/save/login, external post/contact, unrelated-process intervention or persistent setting change occurred. Bulk synthetic packets, models, logs and features are ignored and hashed in GENERATED_MANIFEST.json. Shared ledger/map/README/AGENTS were not edited.\n\n'
 nxt='Test source-prior robustness of the frozen discriminator on independently pinned natural-text source laws, using synthetic data only.'
 text+='NEXT: '+nxt+'\n'
 note=ROOT/'notes/DISCRIMINATOR_CEILING_V2_20261029.md';note.write_text(text)
 pending=ROOT/'notes/pending/step326_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 small=d['independent32'];large=d['independent64']
 plain='The earlier failed negative control was consistent with ordinary sampling variation under the declared rule.' if d['classification']=='NOISE' else 'The earlier negative control was classified as a generation artefact under the declared rule.'
 plain+=' The frozen follow-up ended '+verdict+' and produced no readable Eye plaintext.'
 pending.write_text('# Step326 lane2 handoff\n\n'+plain+'\n\n'+table(['Tier','Hypothesis','Expected observation','Test','Result','Numbers','Report'],[['1','320 negative-control failure is sampling noise rather than a generation artefact','Fresh same-family nulls center near chance; factor controls identify any excess','500 label permutations;40 nulls at32/64 groups;40 source/key split nulls each','NOTHING ('+d['classification']+')',f'primary means32={small["mean"]:.6f},64={large["mean"]:.6f};q95={small["q95"]:.6f}/{large["q95"]:.6f}','notes/DISCRIMINATOR_CEILING_V2_20261029.md'],['1','Frozen189-feature bank discriminates persistent arms under calibrated controls','Main AUC exceeds size-matched null and Holm 6; one descriptive Eye classification','128 training/64 test groups;127 size-matched nulls;one locked Eye read' if eye else 'Explicit instrument stop before main/Eye','UNCLEAR',verdict,'results/discriminator_ceiling_v2_20261029/MAIN.json' if main else 'results/discriminator_ceiling_v2_20261029/PROTOCOL_V2.json']]))
 files=[pin(q) for q in sorted(G.rglob('*')) if q.is_file()];save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(q['bytes'] for q in files),note='Synthetic plaintext/key/streams and models only; original Eye bytes were not copied.'))
 clock('Closeout report/manifest checkpoint')

if __name__=='__main__':report()
