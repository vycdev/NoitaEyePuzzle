from common import *
clock('Stage3 before final protocol seal; no fresh cohorts drawn')
assert read('PRECHECK.json')['status']=='PASS' and read('REHEARSAL.json')['status']=='PASS'
assert pin(OUT/'CATALOG.json')['sha256']==(OUT/'CATALOG.sha256').read_text().strip()
paths=set(OUT.glob('*.py'))|set(OUT.glob('*.cjs'))
for label in ['saved_replay','hand','saved_mechanisms']:
    for x in json.loads((GEN/(label+'_packets.jsonl.IO.json')).read_text()):
        if '/generated/' not in x or x.endswith('.txt'):paths.add(Path(x))
paths.update(Path(x['path']) for x in read('PRECHECK.json')['authenticated'])
paths.update([ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/marathon14_20261029/independent.py',ROOT/'results/tc_late_onset_20261029/GENERATED_MANIFEST.json'])
paths.update(OUT/x for x in ['ACCESS.json','CATALOG.json','OVERLAP.json','TINY.json','HAND.json','theory.md','PRECHECK.json','POWER_FLOOR.json','POWER.json','REHEARSAL.json','START.json'])
pins=[pin(p) for p in sorted(paths)]
save('MODULE_PINS.json',dict(frozen_before_fresh=True,pins=pins))
p=dict(task='Owner/orchestrator step214 lane1 Marathon16; synthetic only',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=CAP,namespace=214000000,workers=1,
 owned=['results/marathon16_20261029/','notes/MARATHON16_20261029.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','eleven snapshotted notes/pending handoffs'],
 allocation=dict(pilot_start=214020000,pilot_n=32,main_start=214100000,main_n=128,balance='scan IDs book=trialmod9; retain half EN/half FI; alternate languages'),
 models=dict(AC3='H3 decoded suffix selects keyed shuffled83-site chart C_h. For each(h,a) sample alpha uniform1..82,beta uniform0..82, U(x)=C_h(alpha*C_h^-1(x)+beta mod83); reject until read[a] absent from U(read[*]).',DC3='Same H3 chart construction with alpha uniform{+1,-1}; new chart for each context. Not one global dihedral coordinate.',DP2='H2 suffix; independently shuffle F41 and N42 for each context/letter. Shuffle matching endpoints on F/N and exchange their mapped origins with independent probability.015673386 for41pairs. Reject the whole map until reader-ejection holds.',common='Same base deck/read/partition as paired109/121 key. Emit deck[read[a]], then gather viaU(h,a), then shift decoded suffix. Sentinel is alphabet size. Transition PRF SHA256 compactJSON [214000000,action,id,trial,h,a] first32LE / Mulberry32; chart uses[214000000,chart,id,trial,h]. Tables may be constructed lazily but are deterministic and part of the key. All9 bodies reset same key. No score conditioning or online face guard; cap100000 proposals per context/letter.'),
 source='Exactly121 TB3 arm-A+BE3 with m16 level3 c.015673386; original121/109 salts plus fresh214 IDs. Same plaintext and base deck/readers in each group. Nine pinned public books. No new source law, motif, substitution or selection. Exact36 opening relations;1027 characters.',
 nulls='One shared alphabet permutation across9 bodies. Transform every current/context letter through the same permutation for new models; TB3 readers and actions permuted together. Source copied blocks untouched. Diagnostic structure-preserving assignment null, not an absent-language null.',
 primary='One-sided exact paired sign test on TB3_E8-arm_E8; ties<=1e-12 removed. Positive mean decrease additionally required. Holm across all3 at strict.01. No S2 OR endpoint. Missing E8 pairs omitted and denominator/floor reported; no imputation.',
 pilot_rule='Every six structure item at least4/32, zero doubles, power control PASS, positive mean E8 decrease, Holm3 p<.01. Freeze all3; stopped arms p1 in family.',
 power='Resolution recorded before draws; n32 raw2^-32,Holm3*3.1024 simulations/arm of common-uniform binomial thinning from savedTB3 E8 to E8-.05 at savedS2, through actual Holm selector. One-sided95% binomial lower power>=.80. Highly paired monotone numerical alternative; no arbitrary-noise or physical-independent-return claim.',
 main_rule='Only pilot survivors;128 new paired groups. Card-v3, provisional cohort-v5, six structure floors>=13/128, onset counts versus freshTB3 and historical10-19/256. CANDIDATE iff v3 AND cohort-v5 AND >=5 onset/128; elseNONE. Exploratory scaling of historical lower endpoint, not an equivalence/noninferiority test. No max-run gate; runs diagnostic only. No256 confirmation.',
 definitions='Canonical8B card scalars; exactS2, E8; step155 count fractions and opportunity-weighted bin-midpoint slope; nonfinite handling from frozen stats.py. No packet-v5 or156/171 rate-based definitions. Onset currentTRIPLE+E8: b>=110.904,S2<=66,C6>=32.5091324,E8<=.227; exact15/66 sensitivity separately.',
 validation='All worker exact roundtrips/range/length/openings/no-doubles; all copied span witnesses afterH and independent full/deleted run recounts; each model/control/language/stage independently reconstructed in Python including PRF/transition tables and numeric counters;8fullseedreplays; runtime IO checked against frozen source/runtime pins.',
 scope='No Eye input/hash/fit, step213 theory/output, private fixture, other-clone writes, unknown-key recovery or gate credit; read allowlist ACCESS.json.',pins=pins)
save('protocol.json',p);(OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'\n')
clock('Stage3 final protocol sealed checkpoint')
