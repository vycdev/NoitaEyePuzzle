from common import *
import run,shape
clock('Stage0 before protocol/module freeze; no fresh packet drawn')
assert read('PRECHECK.json')['status']=='PASS'
old=ROOT/'results/marathon13_20261029';prior=json.loads((ROOT/'results/tc_late_onset_20261029/protocol.json').read_text())
paths=set(OUT/n for n in ['common.py','encoders.cjs','legacy_encoders.cjs','worker.cjs','independent.py','run.py','freeze.py','shape.py','onset.py'])
for name in ['saved_v2_replays.jsonl.IO.json']:
 for p in json.loads((GEN/name).read_text()):
  if '/generated/' not in p or p.endswith('.txt'):paths.add(Path(p))
# Exercise of the saved source path loads the lazy modules; also assert the
# complete historical drawn-packet IO set is represented before fresh draws.
for p in json.loads((old/'generated/pilot_packets.jsonl.IO.json').read_text()):
 if '/generated/' not in p or p.endswith('.txt'):paths.add(Path(p))
paths.update([ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json'])
paths.update(Path(x['path']) for x in read('PRECHECK.json')['authenticated'])
paths.update([old/'protocol.json',old/'GENERATED_MANIFEST.json',ROOT/'results/tc_late_onset_20261029/GENERATED_MANIFEST.json',ROOT/'results/tc_lag_profile_20261029/GENERATED_MANIFEST.json'])
assert (OUT/'legacy_encoders.cjs').read_bytes()==(old/'encoders.cjs').read_bytes()
assert (OUT/'shape.py').read_bytes()==(old/'shape.py').read_bytes()
historical={x['path']:x for x in prior['pins']}
for p in sorted(paths):
 if str(p) in historical:assert pin(p)==historical[str(p)],str(p)
pins=[pin(p) for p in sorted(paths)];save('MODULE_PINS.json',dict(frozen_before_fresh_draw=True,pins=pins))
p=dict(task='Owner/orchestrator step156 quarantine amplitude dial; synthetic supplied-key only',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=CAP,namespace=156000000,
 owned=['results/quarantine_amplitude_dial_20261029/','notes/QUARANTINE_AMPLITUDE_DIAL_20261029.md','notes/pending/step156_IDEAS_ROWS.md'],
 gate='Before any fresh draw replay8Q4+8TS4+8TB3 through unchanged historical code; exact ciphertext/key/source/fullpacket, supplied-key physical decoding,S2,all64lags,D66,allcard-v2 fields. Scientific mismatch stops. PRECHECK PASS required.',
 precheck_adapter_correction='First saved-only harness omitted the TB3 stage metadata field. All shared fields, including ciphertext/source/key, were identical. Added the original stage field and replayed all24 before protocol or fresh draws; first attempt retained under generated. No scientific output mismatch or historical code change.',
 framing=prior['framing'],source=prior['source'],
 source_rule='Unchanged Q.source(trial,A), same9books,openingtree,motifs,substitution law. Step121 BE(3) recipe in increasing fork order, samebook3letter immediate-after-fork replacement on one uniformly selected child; descendant edits overwrite. Condition only on exact36openingrelations, cap100000; no output-score conditioning. Namespace156 RNG for BE(3); same realization across all arms,controls,pairedTB3.',
 key='Unchanged TC.makeKey(m16,level3,c=.015673386), historical109 salt and fresh156 trial IDs. QM starts with unchanged Q4.key (148 extra-key salt), plus new156 mixing; QTC starts with exact TC transcript, no new TC proposal/rejection. Fixed key at reset of each9bodies.',
 arms={
 'QM':'Q4 plus k extra letter-keyed transpositions in each of active37F and42N, k in1,2,4,8. Common Q4 activeS first, then the selected pairs in F and N, then unchanged emitted-card FIFO insertion. Every pair has distinct uniformly selected endpoints. Draw8pairs/class/letter in fixed order and use prefixes for nested dial. FIFO sites never mixed; Q4 k0 is historical reference, no new k0 selection.',
 'QTC':'Exact step121 TC-m16-L3 key and BE(3) source plus4-slot emitted-card FIFO. Choose4nonreaderF sites uniformly once. To reserve FIFO sites without a second source/key knob, canonically delete those sites from every exact TC action cycle (first-return induced permutation on remaining79sites); then apply exactly Q4 FIFO insertion. No altered crossing rate,m,source,online guard or new action rejection. Underlying full TC actions retained in packet. This is the explicit necessary 83site FIFO lift, not byte equality of the final augmented action with TC. It tests this canonical lift only.',
 'FIFO':'Gather U_a has U_a[q3]=read[a],U_a[q2]=q3,U_a[q1]=q2,U_a[q0]=q1, and at j with restrictedU[j]=read[a],U_a[j]=q0. Emit then gather. All4FIFO sites excluded from reader bank and mixing. Reconstructible fixed actions; guard must remain0.'},
 controls='One shared alphabet-key permutation per trial; permute read/action/pairs/mixing/underlyingTC tables together. Same original source in all9bodies,deck,commonS,FIFO. Preserves planted isomorph blocks/opening tree. Same key marginal diagnostic control, not a known-unreadable null; no unknown-key recovery or null readability test.',
 pilot='32original+32keyshuffle perQM1,QM2,QM4,QM8,QTC;16EN16FI. Additional32 fresh TB3 exact baseline on same sources/basekeys for paired QTC test. Select QM among structure>=4/32 each and S2central95contains66 by most onset+shape,then lowest medianD66,then smallestk. No eligiblek stopsQM, report curve/crossing. QTC advances iff one-sided paired sign-flip permutation p<.01 and all6structurefloors. Test mean(QTC D66 - pairedTB3 D66),131071MonteCarlo signflips,seed156900001,addone inclusive p. No unpaired or historical-baseline substitute.',
 screen='128fresh+128matched controls for advancingQM and/orQTC; pick at most1 by most onset+shape; ties lowerD66median,then encoderorderQM1,QM2,QM4,QM8,QTC. No posthoc eligibility.',
 confirmation='256fresh+256matched controls for sole screen winner. Other arms confirmation NOT_RUN. Central95 inverse empirical ceil(.025n),ceil(.975n); structure required ceil(.1n)=4/13/26 at32/128/256.',
 counts={'corner':'b>=110.904 AND S2<=66','triple':'corner AND C6>=32.5091324','onset_corner':'triple AND E8 defined <=.227','onset_shape':'onset_corner AND S2>0 AND D66<=7.814727903251179'},
 JOINT='All6unchanged card-v2 scalar Eye values in inclusive central95 AND all6structurefrequencies>=ceil(.1n) AND zero doubles AND S2=66 inside central95. Same-packet structure joint hits also reported.',
 reading={'SHAPE LEAD':'confirmation onset_shape>=5/256 AND JOINT AND structure','WEAK':'confirmation shape_hits>0 AND S2central95contains66 but noSHAPELEAD (shape and amplitude individually reachable)','NONE':'otherwise; stopped/unrun confirmation unavailable, never zero'},
 D66='Byteidentical step140/148 shape.py and geometric region. Descriptive normalized66return deviance, no calibrated chisquare significance claim. No concurrent155output read.',
 simple_stats={'bins':'1-4,5-8,9-16,17-32,33-64','F_early':'R(1-4)/R(1-32),undefined if no1-32returns','F_late':'R(17-32)/R(1-32),same convention','log_rate_slope':'Opportunityweighted OLS log((count+.5)/opportunity) versus binindex0,1,2,3;halfcount applied in every bin. Exact formula in run.simple; regularization predeclared for sparse packets. Also report pooled value.','R_early_over_R_flat':'R_early=R1-4/R5-32;R_flat=R17-32/R5-16;report their quotient and both component ratios, undefined if denominator0.','rank':'Inclusive lower addone (1+#finitevalues<=Eye)/(nfinite+1); undefined/missing counts explicit. Descriptive,no selectors.'},
 eye_constants={'counts':shape.EYE_COUNTS,'opportunities':shape.EYE_OPPORTUNITIES,'D66':shape.EYE['shape'],'simple':run.SIMPLE_EYE,'card':'Unchanged published FINGERPRINT_CARD_V2.json; no actual Eye arrays/files/hash access'},
 allocation={'pilot':156020000,'screen':156100000,'confirm':156200000,'rule':'scantrialIDs,alternate retained EN/FI until n/2each;book=trialmod9. Disjointstages;no resampling on score'},
 validation='All packets supplied-key forward/decode,range,length,36openingrelations,zerodoubles and4tickgap forQM/QTC. Independent cycle-enumeration action construction for every key. Independent physical-location decoding,scalars,C6,all64lagrecount,D66 on16packets across laws/controls/languages/stages;16fullseedreplays. Abort on mismatch,no replacement.',
 resources='One active single-thread Node worker,Python numericalpools1,3.5hUTCcharged awake cap,clock before/after stages. nice+10 attempted,may be sandboxdenied; no escalation. All writes in taskgenerated and taskownedfiles. No subagents,Eye fitting,155,146or148otherencoders,furtherarms,downloads,installs,game,saves,logins,contacts,externalresearchposts,otherprocessintervention,system/power/eventlogs. Sharedledgers unchanged.',
 pins=pins)
save('protocol.json',p);(OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'\n');clock('Stage0 protocol and complete runtime/source pins frozen checkpoint')
