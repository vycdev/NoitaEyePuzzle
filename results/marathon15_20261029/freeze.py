from common import *
clock('Stage2 before final protocol freeze; no fresh source/key packets')
assert read('PRECHECK.json')['status']=='PASS' and read('REHEARSAL.json')['status']=='PASS' and read('CONTROLLER_REHEARSAL.json')['status']=='PASS'
assert pin(OUT/'CATALOG.json')['sha256']==(OUT/'CATALOG.sha256').read_text().strip()
paths=set(OUT.glob('*.py'))|set(OUT.glob('*.cjs'))
for label in ['saved_replay','hand','saved_mechanisms']:
    for p in json.loads((GEN/(label+'_packets.jsonl.IO.json')).read_text()):
        if '/generated/' not in p or p.endswith('.txt'):paths.add(Path(p))
paths.update([ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/marathon14_20261029/independent.py',ROOT/'results/lag_shape_redteam_20261029/counter.py'])
paths.update(Path(x['path']) for x in read('PRECHECK.json')['authenticated'])
paths.update(OUT/n for n in ['CATALOG.json','OVERLAP.json','PRECHECK.json','POWER.json','REHEARSAL.json','CONTROLLER_REHEARSAL.json'])
pins=[pin(p) for p in sorted(paths)]
save('MODULE_PINS.json',dict(frozen_before_fresh=True,pins=pins))
p=dict(task='Owner/orchestrator step199 Marathon15 lane2, synthetic-only Tier1',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=CAP,namespace=199000000,
 owned=['results/marathon15_20261029/','notes/MARATHON15_20261029.md','notes/pending/step199_IDEAS_ROWS.md'],
 source='Exactly T121.packet(TB3,m16,level3,c=.015673386) baseline; original Q.source(A), original121 BE3 salt and109 key salt with disjoint199 trial IDs. Reuse exact baseline plaintext and basekey within every model/control pair. No changed source laws, optional motifs, substitutions or score conditioning. Nine public books read-only from exact lane1 paths.',
 allocation={'pilot':199020000,'screen':199100000,'rule':'scan trials;book=trialmod9;alternating retained EN/FI until half each; disjoint stages'},
 models={'DW':'TC S unchanged;16 transposition walk edges perletter. First x uniform83, every subsequent x=previous y. Bernoulli c selects opposite F/N for y, else same region excludingx. Ordered key-time product.',
 'SR':'Random keyed rings on F41/N42; common forward1 rotation then same41 Bernoulli c matchedcross swaps. Eachletter16 swaps: x uniform83; with c,y uniformother ring; else equalchoice prev/next ringneighbor.',
 'PC':'F split13/14/14,N14/14/14 after keyed shuffles; uniformcommon withinchamber perms then cycle origins at six selectedportal destinations in chamberorder. Eachletter16 swaps x uniform83, y uniformsamechamber excludingx withprob1-c, elseuniformallotherchambers. One global portalcycle, not actionbank choice.',
 'common':'c=.015673386;whole lettertranscript rejected until U[p]=S[T[p]] avoidsread[a] on all readerp;cap100000 proposals/letter. One fixed U per letter at every occurrence, no online guard/reset. Key RNG compactJSON [199000000,key,id,trial] to SHA256 first32LE/Mulberry. All9 bodies reset same key. Every new model uses same TC initialdeck/read/partition.'},
 controls='32/128 shared alphabet-key shuffles per original model and TB3, same source and one permutation across all9bodies. Reassign read,actions,transcripts,attempts together. Exact source blocks retained and fixedaction block maps checked. Structured diagnostic controls, not expected unreadable/no-structure nulls. Not selectiontests.',
 preparation='8 authenticated originalTB3 fullpacket replays +all256 saved returnrecounts and historical19 onsets;3 independent48tick handfixtures;16 saved-source model/control fixtures;allreceipt/analysis selectors/statuses/missing/infinity/export/report branches and null paths exercised beforefreeze.',
 power='1024replicates;each registered idea32 pairs x/y independently resampled saved256TB3 Lmax,treated=min(64,y+2),control=x. Same exactsignflip/Holm3 at.01;one-sided95% exact binomial lowerpower>=.80. Fixedseed199900000. Stopfreshpilotforunpoweredidea;retainp1inmenu. Capabilityunderempiricalnoiseonly.',
 pilot='32pairs perpoweredidea against pairedfreshTB3,16EN16FI,pluskeyshufflepermodel/reference. Sole target is increase64lagLmax. Exactpairedmean signflip byintegersubsetsum,inclusiveties;inferentialnullassumessymmetric/exchangeablesignsconditionalonpairedmagnitudes. Holm3 registeredideas alpha.01;positive meanshift AND each6structure>=4/32 AND zerodoubles required. No replacements,tuningorpostpilotmechanisms.',
 screen='128fresh pairs perALLpilotpassingideas pluskeyshufflecontrols/reference. Report cardv3,exact155provisionalcohortv5,onsetcorner,S2interval,all164runstatistics,fullandE1W1dropped. No256confirmation. All6structurefloor13/128.',
 definitions={'card':'Exact six cardv2 references and thresholds inherited;J=allscalarcentral95 AND S2contains66 AND all6structurehitfreq>=ceil(.1n) AND zero doubles. v3=J ANDE8contains15/66;primary=J ANDE8contains.227.',
 'v5':'Cohortonly:primaryANDfour155exactcountfraction/midpointslope/unsmoothedearlyflatmarginalcontainments. No packetv5 geometry. Inf retained asorderedobservation,missingexcludedperstatistic.',
 'corners':'b>=110.904 AND S2<=66;tripleaddsC6>=32.5091324;onsetaddsdefinedE8<=.227. Alsoexact15/66sensitivity.',
 'central95':'Inclusive inverseempirical ranksceil(.025*n_valid),ceil(.975*n_valid), onebased;32=1/32,128=4/125.',
 'runs':'164:positiveprefix/genuinemismatchd;lags1..64strictlyafterd,clipavailablepositions. Lmaxlongestmaximalrun,N4/N8numberofmaximalruns>=4/8,RFfractionreturnpositionsinruns>=2. Missingopportunitiesbreakruns. Countall36pairs;alsofixeddeleteE1W1. NoEyeinput.',
 'D66':'Unchanged14066-normalizedprofilegeometry;descriptiveonly;threshold7.814727903251179. Noindependenceclaim.'},
 reading={'LEAD':'Exploratoryn128:cohortv5ANDonsetcorner>=3ANDatleast1anypair/window13runpacket','WEAK':'structureAND(onsetcorner>=1ORrun13>=1)butnotLEAD','NONE':'otherwise,includingbindingpilotstop'},
 validation='Everyproductionencode/decode exact,legality/range/length/no-double/tree/sourcepairassertions;allmaximalcopiedsource>=8spanmapwitnesses;bothrunreadingsindependentregex onallpackets;oneperarm/control/stagephysicaldecoder+independentscalars;8fullseedreplays;pin/IOclosureunchanged.',
 resources='Oneawaitedsinglethreadworker;Pythonpools1;nice10requestmaybedeniedwithoutescalation. Nohelperleft. Alltemp/cache/bulkwritesrepositorylocal. NoEyeinput/read/hash/fit,privatefixture/scratchsearch,historicalanswer,game/saves/login,download/install,contact/externalresearchpost,otherprocessintervention,system/power/eventlogs,sharedledger/map/AGENTS/READMEeditsormapbuild.',
 pins=pins)
save('protocol.json',p);(OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'\n');clock('Stage2 protocol fully frozen before fresh draws checkpoint')
