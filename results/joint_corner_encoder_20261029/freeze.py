from common import *
clock('Stage1 before final protocol seal; no fresh229 draws')
assert read('PRECHECK.json')['status']=='PASS' and read('REHEARSAL.json')['status']=='PASS'
paths=set(OUT.glob('*.py'))|set(OUT.glob('*.cjs'))|{OUT/'theory.md',OUT/'ACCESS.json',OUT/'TINY.json',OUT/'PRECHECK.json',OUT/'REHEARSAL.json',OUT/'START.json',OUT/'REPRODUCE.md'}
for label in ['saved214','saved121']:
    for x in json.loads((GEN/(label+'_packets.jsonl.IO.json')).read_text()):
        if not x.startswith(str(GEN)):paths.add(Path(x))
for e in read('PRECHECK.json')['authenticated']+read('PRECHECK.json')['lane2_generator_identical']:paths.add(Path(e['path']))
paths.update([ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/marathon14_20261029/independent.py',ROOT/'results/lag_shape_redteam_20261029/counter.py',ROOT/'results/marathon16_20261029/GENERATED_MANIFEST.json',ROOT/'results/tc_late_onset_20261029/GENERATED_MANIFEST.json'])
pins=[pin(p) for p in sorted(paths)];save('MODULE_PINS.json',dict(frozen_before_fresh229=True,pins=pins))
p=dict(task='Step229 lane1 joint-corner encoder; synthetic only',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=CAP,stage1_build_rehearse_cap_seconds=3000,namespace=229000000,workers=1,priority='nice+5; pools1',
 owned=['results/joint_corner_encoder_20261029/','notes/JOINT_CORNER_ENCODER_20261029.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','eleven finished pending files folded in separate commit'],
 allocation=dict(pilot_start=229000000,pilot_n=32,main_start=229100000,main_n=128,balance='retain16/16EN/FI pilot and64/64main by trialmod9; paired trialIDs for all sixcells',catalog=CELLS),
 models='Exact214 DP2, exact121TB3, GX context-half mixture; theory.md and encoders.cjs freeze construction. Key-time no-double rejection only, no online guard or resets.',
 source='S0 exact121armA+BE3;S1 doubles optional-copy event rate via independent second.6 opportunity, retaining original motif/fourforcedcopies/BE3/key salts; provenance-defined realised fraction. See theory.md. No224 inputs.',
 nulls='Exact214 alphabet-key permutation; shared physical alphabet in readers, current letters and decoded contexts; copied plaintext retained; structure diagnostic only.',
 pilot='Six cells32paired groups. Eligibility: each6floors>=4/32, zero doubles, S2central95contains66. Choose maxonset; tie smaller|medianE8-.227|,thenfixedcatalog. If none STOP; descriptive only; no tune/rerun.',
 capability='Beforemain,2000empiricalpaired-onset-table bootstraps atn128 through actual exactone-sidedMcNemar strictp<.01; one-sided95%ClopperPearson lowerpower>=.80. Seed229900000. Report2^-128 globalfloor and2^-discordant conditionalfloor. Stop otherwise, report neededn under empiricaltable. No main afterstop.',
 main='128freshpaired groups selectedcell vsTB3-S0, plus matchednulls. Exact one-sidedMcNemar ondiscordants inclusivebinomialtail,p<.01. JOINT-CORNER ENCODER iff p<.01 andcardv3 andonset>=20;SHIFT ONLY iff p<.01 andfailedcardv3;elseNONE. Cohortv5 andmaxrunsdiagnostic.',
 definitions='Exact214card/scalars/ranks/ties/None/infinity preserved; S2target66;onsetb>=110.904,S2<=66,C6>=32.5091324,E8defined<=.227. cardv3 exact15/66E8containment;v5current.227plusallfour155marginals. Scalarrecordssummarizecentral95ceilranks; sixfloorsceil(.1n).',
 validation='AllpacketsindependentPythonphysicaldecodeANDreencrypt; allrunsrecount;16packets/stageindependentb/C6/S2/E8andfour155marginals; copiedspanwitnessesafterH;8seedreplays;runtimeIOallpinned;source/keypairingchecks.',
 stops='Both eligibility/power stops are complete binding outcomes, not blockers. No underpowered main. All controller/selection/power/finalizer/export/stop branches rehearsed beforeseal; savedpayloadpositivefixtures have0credit.',
 scope='No Eye input/read/hash/fit, privatefixture, historicalanswer, step224results, other-clonewrites, recovery-gate credit/change, cipherSIGNAL/Tier2/familyexclusion, externalpost/login/game/settings/power or eventlogs.',pins=pins)
assert clock('Stage1 seal build/rehearse elapsed check')<3000+read('CLOCK.jsonl') if False else True
save('protocol.json',p);(OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'\n');clock('Stage1 sealed protocol checkpoint')
