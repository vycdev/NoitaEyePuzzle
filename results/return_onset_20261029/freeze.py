from common import *

clock('Stage0 before protocol freeze')
assert not (OUT/'PROTOCOL.json').exists()
p=dict(task='step106 lane1 late-onset return red-team and block-edit source',
 start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),cap_seconds=10800,
 namespace=dict(base=106000000,pilot=106000000,screen=[106100000+i*10000 for i in range(6)],confirm=106200000,validation=106300000),
 direction='PRE-REGISTERED: onset late; Eye E8 low (one-sided lower tail). Step103 direction was descriptive.',
 framing='Nine c1 body arrays, c0 excluded, existing lengths and opening tree unchanged.',
 definition='For each i<j first mismatch s, eligible iff 0<s<min(lengths). For k1..64 compare body_i[s+k] with body_j[s+k] only when inside both bodies. Bins1-4,5-8,9-16,17-32,33-64. S2=sum1..32; E8=sum1..8/S2. For every eligible pair with any primary return, onset=min such k; P8=fraction onsets<=8, median onset. Zero denominators remain missing.',
 redteam='Fresh code independent of post_divergence_returns, s2_redteam and step103. Seal Eye and ALL packet outputs of92m8,98m16,96A0, plus ranks, before opening step103 EYE_PROFILE/SAVED_REFERENCE or reference implementation. Exact count mismatch STOP after Stage0 with diff. Compare every packet diagonal lag/bin count to sealed step103 bulk, and aggregate ranks to saved references.',
 saved='Authenticate against original committed SHA/size manifests; missing/bad cohorts skipped without regeneration. All requested92/94/98 armA plus96A0/A2. Cross-clone reads only, never104/105 research directories.',
 rank='Inclusive add-one lower=(1+#plant<=Eye)/(n+1); two-sided=min(1,2*(1+min(#<=,#>=))/(n+1)). Below2.5th iff strictly below empirical lower central95 endpoint ceil(.025n). S2<=100 subset rank unavailable if n<20. Intervals inclusive ceil(.025n)/ceil(.975n):128=4/125,256=7/250.',
 cuts=[[0,1,2],[3,5],[4],[6,7,8]],
 redteam_reading='REPLICATED iff exact recount matches AND E8 below2.5th in>=3 armA cohorts. ROBUST additionally E8 OR P8 below2.5th in BOTH92m8 and92m16 for>=3/4 same cluster cuts (report all m8/m16 cohorts). FRAGILE iff replicated but not robust. Otherwise NOT REPLICATED. Continue1-2 underFRAGILE.',
 BE='Wrapper only around unchanged step96 A0 source/key. Forks in increasing fork position then minimum member order, as step103. At each fork uniformly choose a child; replace L symbols immediately AFTER fork symbol in all that child group by same-length contiguous fragment at uniform same-book offset. Apply in fork order so descendants inherit edits. Baseline substitutions/copies carried unless within replacement block. No length changes. Jointly reject whole edit plans ONLY for exact opening-tree violation or adjacent doubles. No score/key/source resampling. Maximum1000000 plans/packet; cap STOP. Report every rejection and conditioning if>50%.',
 allocation='First n/2 trials%9<3 EN and n/2 FI from each base, interleaved; all9books. Pilot64 m8L4. Screen128 per(m8,m12,m16)x(L3,L6), order m thenL. Confirm256 fresh promoted cell. Distinct namespace seeds, no tuning.',
 reuse='Unchanged hash-pinned step96 A0 wrapper,C6 mask/code; step90/92 m-key/source; cardv2 scorer/structure from lane2; step76 totalEye(trial,.6) and SAMPLER.diff. Import reference S2 only after fresh outputs sealed. No encoder/action changes.',
 pilot='One-sided asymptotic Mann-Whitney, continuity/tie correction: pilotE8<saved96m8A0n192,p<.01. Else STOP too weak.',
 screen='Every cell: cardv2 flat_all,b,bc,T_b,T_bc,EW_b; S2,dropE1W1,C6,E8,P8, median and central95 vs published Eye scalars. corner b>=110.904 AND S2<=66; triple also C6>=32.509. 0 doubles required. Promote at most1 highest triple,then corner,then smallerm,then smallerL; requires triple>=4/128 OR corner>=6/128.',
 confirm='256fresh fullcardv2 including structure,S2,C6,E8 and LOBO b tails. JOINT iff every cardv2 primary scalar+structure item AND S2 inside central95. LOBO exclude each book in turn, report b upper addone tails.',
 reading='ONSET LEAD iff confirmtriple>=5/256 AND corner>=13/256 AND JOINT AND EyeE8 insidecentral95. Else ONSET ONLY iff anyscreen EyeE8 AND S2 insidecentral95. NO ONSET iff noscreen EyeE8 insidecentral95. If E8inside but S2outside in every such cell, report intermediate NONE OF FROZEN READINGS rather than force category. Report matchingm saved armA median S2 differences for eachcell.',
 validation='Independent second implementation on>=16seededrandom saved/new packets plus cached sole-readEye; all new plants supplied-key roundtrip, exact tree/length/range,0doubles; deterministic replay selected plants.',
 Eye_scope='Only frozen deterministic return-lag computations (E8,P8,median onset,S2,cluster cuts and ranks). No Eye b/C6/card/structure recomputation, fitting or recovery; published constants only.',
 resources='One Python controller plus one awaited single-thread Node child max; native numerical/UV/V8 pools1, no detached workers; tasklocal ignored generated temp/cache.',
 own_code=[pin(OUT/x) for x in ['common.py','onset.py','freeze.py']],
 inherited_pins=obj(ROOT/'results/c6_cause_20261029/PROTOCOL.json')['pins'])
save('PROTOCOL.json',p)
(OUT/'PROTOCOL.sha256').write_text(hashlib.sha256((OUT/'PROTOCOL.json').read_bytes()).hexdigest()+'\n')
clock('Stage0 protocol frozen checkpoint')
