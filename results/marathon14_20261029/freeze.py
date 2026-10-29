from common import *
import run,shape
clock('Stage1 before protocol and runtime/source pins; no fresh source/key packets')
assert read('PRECHECK.json')['status']=='PASS';assert read('HAND_CHECKS.json')['status']=='PASS'
assert pin(OUT/'CATALOG.json')['sha256']==(OUT/'CATALOG.sha256').read_text().strip()
prior=json.loads((ROOT/'results/tc_late_onset_20261029/protocol.json').read_text());paths=set(OUT.glob('*.py'))|set(OUT.glob('*.cjs'))
for name in ['saved_replays.jsonl.IO.json','hand_packets.jsonl.IO.json']:
 for p in json.loads((GEN/name).read_text()):
  if '/generated/' not in p or p.endswith('.txt'):paths.add(Path(p))
paths.update([ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/quarantine_amplitude_dial_20261029/independent.py'])
paths.update(Path(x['path']) for x in read('PRECHECK.json')['authenticated'])
paths.update([OUT/'CATALOG.json',OUT/'PRECHECK.json',OUT/'HAND_CHECKS.json',OUT/'OVERLAP.json',ROOT/'results/tc_late_onset_20261029/protocol.json',ROOT/'results/quarantine_amplitude_dial_20261029/protocol.json'])
region=run.target_region();save('V5_REGION.json',region);paths.add(OUT/'V5_REGION.json')
pins=[pin(p) for p in sorted(paths)];save('MODULE_PINS.json',dict(frozen_before_fresh_draw=True,pins=pins))
p=dict(task='Owner/orchestrator step171 Marathon14, lane2, synthetic-only Tier1',start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=CAP,namespace=171000000,
 owned=['results/marathon14_20261029/','notes/MARATHON14_20261029.md','notes/pending/step171_IDEAS_ROWS.md'],
 gate='8TB3 plus8QM8 saved packets authenticate and reproduce ciphertext/fullpacket,physical decode,S2,all64lag/opportunities,D66,allcard-v2 fields. No scientific mismatch. PRECHECK PASS. Four48tick hand fixtures physical-state exact before protocol.',
 framing=prior['framing'],source=prior['source'],
 source_rule='Unchanged nine-body armA Q.source(trial,A), nine pinned books, all36openingrelations,83labels,1027characters. Exact121 BE(3) recipe in increasing fork order: uniform one child, same-book uniform3letter immediate-after-fork replacement, descendant overrides; whole plans conditioned only on exact36relations. Namespace171 source RNG. Same source/baseTCkey for all laws,controls and freshTB3. Sourcecap100000; no score conditioning.',
 key='TC.makeKey(m16,level3,c=.015673386) unchanged109 salt on fresh171 trials. Each9bodies resets same key/state. New171 extra-key streams per idea. No full natural development draws before pilot.',
 catalog=dict(ideas=20,new_scoped=read('CATALOG.json')['new_count'],personas=5,ranking=read('CATALOG.json')['ranking'],selected=ENCODERS,ranking_sha256=pin(OUT/'CATALOG.json')['sha256']),
 arms={
 'ER3':'Permanent TC deck, seven-state level starts0. Eachletter charge independently sampled[-1,-1,0,+2]; clamp level+charge into0..6. Before emission reader sites transformed by independent keyed F-permutation for that level. Common-noise monotone boundary coalescence is the proposed delayed healing; permanent TC differences persist.',
 'VR':'At time t rebuild from original deck through all past ticks u<t. Use U_a at tick u iff u+ttl[a]>=t; otherwise commonS. ttl[a]=6+max(two independent uniform integers0..24), quenched perletter. Noncommuting actions retain their original chronological position; no false cancellation/commutation assumption. An event affects exactly ttl emissions. Finitehistory extension, not abstract-new.',
 'WH2':'Permanent TC until two consecutive completed word lengths have respective keyed parityp0,p1, and at least8ticks since last accepted handoff. At acceptance after SPACE reset deck to absoluteclock deck D after t+1 commonS actions. Record current word parity eachSPACE; start previous=-1,lastreset=-8. The shared alphabet-key control reassigns SPACE together with tables.',
 'MIN8':'Permanent TC. After decoding each bigram, append its keyed integerhash0..2^31-2, retaining8. After8hashes, reset deck to absoluteclock deck iff newest hash is strict leftmost minimum (minimum index7). Ties with an earlier minimum fail. No comparison between messages is available to encoder.',
 'guard':'Before emission, if previous output face occupies requested bank, replace only that temporary reader site with first site in keyed guard_order outside bank that does not hold previousface. Does not mutate stored deck. Bank remains injective and is causally reconstructible. Guard is part of every new model, its counts reported. TB3 baseline unchanged and inactiveguard.'},
 controls='Shared alphabet-key permutation, same source blocks, all9bodies,initialdeck,commonS,frames,parities,guardorder. Reassign read/action/charge/ttl/bigramhash tables and SPACE marker jointly. Diagnostic same-key-marginal controls, not nulls expected to lack source structure/readable supplied plaintext.',
 pilot='32peridea plus32pairedfreshTB3;16EN16FI each. Also32matchedkeyshuffle peridea. Advance iff pooledslope>=0 OR pairedone-sided signflip p<.01, AND S2central95contains66 AND eachstructure>=4/32 AND zerodoubles. Pair trial/source/basekey slopes idea-TB3. Fixed131071MCsignflips,seed171900001+catalogselectedindex,inclusiveties/addone. Individual exploratory selector,no menu-adjusted discovery claim. Atmost2advance ranked mostonset_v5,thenlargerpooledslope,thencatalogorder.',
 screen='128fresh original+128matchedcontrol perselectedidea;atmost2. Soleconfirmationwinner by mostonset_v5,thenlargerpooledslope,thencatalogorder; no additional unregistered screen gate.',
 confirmation='256fresh original+256matchedcontrol ofsolewinner,128EN128FI. No advancingpilot: NONE,stop scientific sampling afterpilot;screen/confirmNOT_RUN,neverzerocounts.',
 definitions={'central95':'inclusiveinverseempiricalceil(.025n),ceil(.975n);n32ranks1/32,n1284/125,n2567/250',
 'counts':'corner b>=110.904 AND S2<=66;triple addsC6>=32.5091324;onsetcorner addsdefinedE8<=.227;onset_v5 addsall4packetmarginalswithinV5_REGION',
 'marginals':'Use taskquoted156 RATE ratios:Fearly=R1-4/R1-32,Flate=R17-32/R1-32,opportunityweightedOLSlog((c+.5)/n)versusbinindex0,1,2,3;Rearly/Rflat perstep140. This matches taskEye+0.118902 and1.0303. Step155 countfractions andmidpoint slopeareadifferentconvention,notmixed. Missingratiosnotzero;missingfailsv5. Rank=(1+#finite<=Eye)/(nfinite+1).',
 'v5':'Namednotesdonotdefineapacketlevelreference. Freeze exact66-returnmultinomialgeometry withp=(4,11,17,34)/66;independentlyenumerateall52394compositions,finite-massconditionalcentral95foreachmarginal. Packetmustpassall4,missingfails. Also requirecohortv5:all4publishedEyevaluesincohortcentral95. This operationalreferencewaschosenbeforefreshdraws;noiidcalibratedEyeprobabilityclaimed.',
 'D66':'unchangedstep140geometricdescriptivescoreonly;notselectionorleadrequirement',
 'run':'DESCRIPTIVEONLY:foreachpairwithnonemptycommonprefixandfirstmismatchd,longestconsecutiveequalpositionsstrictlyafterdthroughendofrealoverlap,includinglags>64. Reportmaxover36pairsandnumberofpairswithlongest>=8. No window13selection,run-census,Holm,p-value,thresholdpromotion.',
 'structure':'unchangedcardv2:passages>=18,extras>=13,maxoffsets>=4,closures>=69(nonUNKNOWN),noncommuting>=119,triangleagreements>=25withzerofailures. Eachitemhits>=ceil(.1n).',
 'JOINT':'All6publishedcardscalarsinsidecohortcentral95,all6structurefrequenciespass,zerodoubles,andS2=66insidecentral95. Notsamepacketallscalars.'},
 reading={'TAIL+SHAPE LEAD':'confirmationonset_v5>=5/256 AND cohortv5 AND pooledslope>=0 AND JOINT AND structure','WEAK':'confirmationS2rangecontains66ANDslopecentral95containsquotedEyevalue,butstrictleadfails','NONE':'otherwise,includingnoadvancingpilot'},
 allocation={'pilot':171020000,'screen':171100000,'confirm':171200000,'rule':'ScanIDs;booktrialmod9;alternatekeptEN/FIuntiln/2each;disjointstages,noresultreplacement'},
 validation='Allgeneratedpacketsforward/decodeexact,range,length,all36openings,zerodoubles,samesourcepaired. 16independentphysicaldecodes+6scalars,C6,S2,E8,64lags,D66,runreadings;8exactfullpacketseedreplays. Missingdataregenerateorpreciselydocument. Nooutput164read.',
 resources='OneawaitedsinglethreadNodeworker,Pythonpools1,noagents,busywaitorhelpersafterfinish. nice10attemptmaybesandboxdenied,noescalation. Allwritesnewtaskfilesorrepositorygenerated. NoEyearrays/hash/fit,privatefixture/scratchtraversal,historicalEyeplaintext,downloads/installs,game/saves/logins,contacts/externalresearchpost,otherprocessintervention,system/power/eventlogs,sharedledger/mapeditsorresearchmapbuild.',
 eye_constants=dict(counts=shape.EYE_COUNTS,opportunities=shape.EYE_OPPORTUNITIES,simple=run.SIMPLE_EYE,D66=shape.EYE['shape'],card='publishedunchangedFINGERPRINT_CARD_V2.json'),pins=pins)
save('protocol.json',p);(OUT/'protocol.sha256').write_text(pin(OUT/'protocol.json')['sha256']+'\n');clock('Stage1 protocol SHA256 frozen before all fresh draws checkpoint')
