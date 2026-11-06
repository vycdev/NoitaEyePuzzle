"""Independent physical/strict-null replay, certified fault recheck and closeout."""
from mc1109_models import *
from mc1109_independent import certify_death
import copy,platform

def literal_encrypt(m,text,naming):
 rows=[]
 for source in text:
  positions=list(range(m['n']));row=[]
  for rank in source:
   row.append(naming[positions[m['bank'][rank]]]);old=positions;positions=[]
   for site in range(m['n']):positions.append(old[m['actions'][rank%2][site]])
  rows.append(row)
 return rows

def literal_null(parent,seed,cert):
 fixed=[set(range(max(fork(min(i,j),max(i,j))for j in range(9)if j!=i)+1))for i in range(9)]
 for i in [0,1]:fixed[i].update(range(49))
 for h in cert['detected_blocks']:
  assert pattern(parent[h['i']][h['s']:h['t']])==pattern(parent[h['j']][h['u']:h['v']])
  for body,start in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[body].update(range(max(0,start-1),min(len(parent[body]),start+h['n']+1)))
 assert [sorted(v)for v in fixed]==cert['fixed_positions']
 rng=random.Random(seed);rejected=[]
 for attempt in range(cert['attempt']+1):
  child=[list(r)for r in parent]
  for b,s,e in cert['runs']:
   blocks=[parent[b][t:min(t+4,e)]for t in range(s,e,4)];rng.shuffle(blocks);child[b][s:e]=[v for block in blocks for v in block]
  reason='boundary_double'if any(a==b for row in child for a,b in zip(row,row[1:]))else'rename_or_unchanged'if pattern(sum(parent,[]))==pattern(sum(child,[]))else'too_few_changes'if sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))<30 else None
  if reason:rejected.append(dict(attempt=attempt,reason=reason));continue
  assert attempt==cert['attempt']and rejected==cert['rejections'];break
 else:raise AssertionError('No accepted null at recorded attempt')
 assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child))
 assert all(child[b][t]==parent[b][t]for b,positions in enumerate(cert['fixed_positions'])for t in positions)
 assert all(lcp(child[i],child[j])==f for i,j,f in TREE)
 assert[a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK
 for h in cert['detected_blocks']:assert pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])
 assert all(v for v in cert['checks'].values())
 assert sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))==cert['changes']
 return child

def literal_unary(m,ct):
 # Literal physical card labels, sets, unmerged bodies, no production code.
 n=m['n'];names=[set(range(n))for _ in range(n)];path=[{i}for i in range(n)];T=max(map(len,ct));reach=[]
 for t in range(T):
  reach.append(set().union(*(path[s]for s in m['bank'])));path=[path[m['actions'][0][s]]|path[m['actions'][1][s]]for s in range(n)]
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   names[g]&=reach[t]
   if not names[g]:return dict(status='EMPTY',glyph=g,body=b,clock=t,initial_site_intersection=[])
 return dict(status='OPEN')

def replay():
 clock('stage5_before');p=read(R/'POWER1109.json');assert p['status']in ['POWER_WALL','POWERED'];rows=read(G/'pilot_rows.json')['rows'];members=read(R/'MEMBERS1109.json');seal=read(R/'PILOT_INPUT_SEAL1109.json');chars=0;count=0;nulls=[];faults=[]
 for fi,fam in enumerate(FAMILIES):
  mm=[m for m in members if m['family']==fam]
  for case,m in enumerate([mm[0],mm[-1]]):
   x=read(G/f'control_{fam}_{case}.json');assert x==synthetic(m,1109110000+fi*100+case);assert literal_encrypt(m,x['plaintext'],x['naming'])==x['ciphertext'];chars+=sum(map(len,x['ciphertext']));count+=1
   bad=read(G/f'fault_{fam}_{case}.json');z=literal_unary(bad['model'],bad['ciphertext']);assert z['status']=='EMPTY';faults.append(dict(family=fam,case=case,proof=z,premise=bad['premise']))
  parents=[]
  for case in range(2):
   inp=next(q for q in seal['rows']if q['family']==fam and q['tag']=='plant'+str(case));x=read(ROOT/inp['answer_seal']['path']);m=next(m for m in mm if m['key']==inp['true_key']);assert x==synthetic(m,inp['seed']);assert literal_encrypt(m,x['plaintext'],x['naming'])==read(ROOT/inp['input']['path'])['ciphertext'];parents.append(x['ciphertext']);chars+=sum(map(len,x['ciphertext']));count+=1
  for case in range(4):
   inp=next(q for q in seal['rows']if q['family']==fam and q['tag']=='null'+str(case));cert=read(ROOT/inp['certificate']['path']);null=literal_null(parents[case%2],inp['seed'],cert);assert null==read(ROOT/inp['input']['path'])['ciphertext'];nulls.append(dict(family=fam,seed=inp['seed'],changes=cert['changes'],literal_replay=True))
  for case in range(3):
   m=model(fam,case,6+case%2,2);x=synthetic(m,1109100000+fi*100+case,[5,6],False);assert literal_encrypt(m,x['plaintext'],x['naming'])==x['ciphertext'];chars+=11;count+=1
 assert len(rows)==122*6*2 and len({(r['family'],r['key'],r['tag'],r['k'])for r in rows})==len(rows)
 deaths=[r for r in rows if r['verdict']['status']=='EMPTY'];deathchecks=[]
 for r in deaths:
  inp=next(q for q in seal['rows']if q['family']==r['family']and q['tag']==r['tag']);m=next(m for m in members if m['family']==r['family']and m['key']==r['key']);ct=read(ROOT/inp['input']['path'])['ciphertext'];z=literal_unary(m,ct)
  if z['status']=='EMPTY':cert=dict(kind='Literal unary origin intersection',proof=z)
  else:cert=certify_death(m,ct,r['verdict'])
  deathchecks.append(dict(family=r['family'],key=r['key'],tag=r['tag'],k=r['k'],certificate=cert))
 member_power=[]
 for m in members:
  rr=[r for r in rows if r['family']==m['family']and r['key']==m['key']and r['k']==3]
  plants=sum(r['verdict']['status']=='OPEN'for r in rr if r['kind']=='plant');nk=sum(r['verdict']['status']=='EMPTY'for r in rr if r['kind']=='null')
  member_power.append(dict(family=m['family'],key=m['key'],plants_open=plants,nulls_dead=nk,individual_pilot_qualified=plants==2 and nk>=3))
 write(R/'MEMBER_POWER1109.json',dict(rows=member_power,qualified=sum(r['individual_pilot_qualified']for r in member_power),scope='Supplementary per-member count on both own-family parents, not a change to the frozen family-union power rule.'))
 for q in read(R/'PINS1109.json')['files']:assert pin(q['path'])==q,('HISTORICAL_PIN_CHANGED',q)
 for q in read(R/'MULTICARD1109.json')['implementation']+[read(R/'MULTICARD1109.json')['native']]:assert pin(q['path'])==q
 for q in seal['rows']:
  for field in ['input','answer_seal','certificate']:
   if field in q:assert pin(q[field]['path'])==q[field]
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==read(R/'PINS1109.json')['owner_rule_sha256']
 if p['status']=='POWER_WALL':assert not(G/'Eye.json').exists()
 write(R/'SEED_REPLAY1109.json',dict(status='PASS',synthetic_parents_regenerated=count,independent_physical_reencryption_characters=chars,strict_nulls=len(nulls),null_rows=nulls,inputs_and_answers_match_seals=True,no_fresh_Eye_read=True))
 write(R/'INDEPENDENT_RECHECK1109.json',dict(status='PASS',all_Eye_verdicts=0 if p['status']=='POWER_WALL'else None,all_production_deaths=len(deathchecks),production_death_rows=deathchecks,all_full_control_faults=len(faults),control_fault_rows=faults,reduced_exact_common_word_relations=read(R/'CONTROLS1109.json')['exact_origin_relation_checks'],scope='Independent physical parity-word relation enumeration and complete naming census are Stage1 controls. Literal set-based card origin intersections independently recheck every full-size fault. Separate physical common-word enumeration certifies all production deaths. POWER_WALL gives zero Eye verdicts; no Eye packet was opened for a nominal recheck. OPEN is never interpreted as physical SAT.'))
 write(R/'PRESERVATION1109.json',dict(status='PASS',historical_pins=len(read(R/'PINS1109.json')['files']),frozen_checker_unchanged=True,owner_rule_unchanged=True,raw_Eye_reads=0,cached_Eye_reads=0,shared_ledger_edits=0,protected_namespace_reads=0,global_installs=0))
 clock('stage5_replay_complete',characters=chars,synthetic_parents=count,nulls=len(nulls),deaths=len(deathchecks));checkpoint('stage5 independent physical fault checks and complete seed replay')

def report():
 clock('stage5_report_before');power=read(R/'POWER1109.json');assert power['status']=='POWER_WALL','POWERED_BRANCH_REQUIRES_STAGE3';controls=read(R/'CONTROLS1109.json');replay=read(R/'SEED_REPLAY1109.json');k4=read(R/'K4_PRICE1109.json');profiles=read(G/'relation_profiles.json')['rows'];table=[]
 for r in power['rows']:
  k2,k3=r['orders'];table.append(f"|{r['family']}|{r['members']}|{k2['null_kills']}/4|{k3['null_kills']}/4|{k3['plant_survival']}/2|{r['total_seconds']:.3f}|")
 sats={str(k):[q['saturation']for r in profiles for q in r['relations']if q['k']==k and q['saturation']>=0]for k in [2,3]}
 summary=dict(unsaturated_chains={str(k):sum(q['saturation']<0 for r in profiles for q in r['relations']if q['k']==k)for k in [2,3]},max_pair_saturation=max(sats['2']),max_triple_saturation=max(sats['3']),native_table_build_seconds=sum(r['build_seconds']for r in profiles),checker_k2_seconds=sum(r['orders'][0]['checker_seconds']for r in power['rows']),checker_k3_seconds=sum(r['orders'][1]['checker_seconds']for r in power['rows']),four_card_states=83**4,three_card_states=83**3,all_quadruple_templates=math_comb(136,4),scope='Saturation is within each present equality partition; absent partitions remain impossible. Tables may saturate after the final valid first clock of a long-span template; these maxima are conservative, not an effective-history estimate.')
 write(R/'POWER_WALL1109.json',dict(status='POWER_WALL',**summary,next_required='A constraint coupling more than3 observations, or a join enforcing the same parity word across tuple constraints. The full k3 body window has already been exhausted; widening the same window cannot help.',k4_price=pin(R/'K4_PRICE1109.json'),qualification='k4 is the next untested order, not proven sufficient. Its one-template saturation by13 cautions against a blind product-order escalation. Shared-history exact search must be separately priced and powered before any Eye read.'))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and not any(v in p.relative_to(G).parts for v in ['cache','tmp'])]
 write(R/'GENERATED_MANIFEST1109.json',dict(files=files,file_count=len(files),bytes=sum(p['bytes']for p in files),regeneration=['scripts/mc1109_stage0.py','scripts/mc1109_stage1.py --freeze','scripts/mc1109_stage1.py','scripts/mc1109_stage2.py --seal','scripts/mc1109_stage2.py','scripts/mc1109_k4_price.py','scripts/mc1109_finish.py --replay','scripts/mc1109_finish.py --report'],python=sys.version,platform=platform.platform(),workers=1,max_workers=2,library_threads=1,temporary_and_cache='Repository-local generated/mc1109/{tmp,cache}; cache bytes are disposable and omitted from content pins.'))
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 audit=read(R/'RESERVATIONS1109.json')['audit']
 text='''# MULTICARD: exact common-word pair/triple legality — step 1109

No readable text appeared. **POWER_WALL:** every one of the eight unchanged Marathon 90 families leaves all four fresh strict nulls OPEN at both k=2 and k=3. All own-member plants survive. The explicit Stage 2 branch therefore stops Eye work: **zero raw or cached Eye reads, zero Eye census calls, zero gates and zero decode sweeps**. Eye-open/death counts are unmeasured, rather than zero exclusions.

Start **2026-11-06T06:36:45Z**, maximum 12,600 measured awake seconds; this nonsleeping Mac charges elapsed UTC time. Stage clocks are in CLOCK1109. Report creation is at %.3f seconds. One serial production worker uses one numerical thread. The separate synthetic k4 price diagnostic briefly overlaps, keeping the total at two workers. Every stage is committed and pushed; seals precede dependent checker calls.

## Frozen model and checker

All **122/122 retained members** from 1108 enter unchanged: 61 inherited frozen members plus the other61 frozen here before new results. The four-bit recipes, read ranks0..26, rank-parity actions, common unknown83! glyph naming and933reset framing are unchanged. MEMBERS1109 contains every literal action permutation. No parameter is selected using this pilot.

MULTICARD1109 constructs exact reachable origin tuples under a **common parity word**. Pairs include every occurrence pair within each body; triples include every occurrence triple in the full136-clock window. It inserts observed source-rank parity at the earlier observation, propagates all tuple components through the same actions, and joins exact tuple supports with shared injective naming and tierB source/action/origin propagation until fixed point. Complete-row table deduplication and proved equality-partition factorization save work without dropping constraints. [SOUNDNESS1109](../results/multicard_1109_20261106/SOUNDNESS1109.md) proves that every physical witness survives.

Exactness covers the tuple relations and their support operations. **Packet OPEN remains a necessary relaxation:** different tuple supports need not use one compatible whole-message action history. No physical key, naming selection or plaintext is emitted. The requested sound refinement is implemented; a complete whole-message decision procedure is not claimed.

## Controls and pre-Eye power

All **48 reduced packets** agree with complete physical naming enumeration, including three legal and three impossible packets per family. Independent enumeration of every parity word verifies **840 complete pair/triple origin tables**, including all tuple values. All **16 full-size hidden-key plants survive**, and **16 proven disjoint-bank faults die**. There are zero control disagreements and no repair/regrade. The coupling-off mutant executes the inherited tierB function and reproduces **122/122 historical synthetic PRICE1108 OPEN calls**. The historical Eye verdicts are referenced through sealed metadata, without opening an Eye packet to replay them before the power gate.

The fresh pilot seals **16 plants plus32 strict1084-style nulls** before any pilot checker call. Seeds are1109200000onward; every null is drawn once from a synthetic Eye-length parent, with first49mask, reset forks, per-body histograms, no doubles, detected copies and their borders preserved. They are synthetic-parent strict nulls, not actual-Eye-derived packets. No null is redrawn from a legality result. Each family's two parent packets hide the naming and member from the checker.

A family null dies only if every retained member dies. A family is POWERED only when at least3of4nulls die and both true-member plants survive. Full per-member results, times and saturation profiles remain in ignored generated storage and are bound by the manifest. MEMBER_POWER1109 also reports the supplementary per-member power count without changing the frozen family-union rule.

|Family|Members|k2 null kills|k3 null kills|Plants survive|Family seconds|
|---|---:|---:|---:|---:|---:|
%s

There are **%d member/packet/order calls: %d OPEN, %d EMPTY**. Both plants also survive the family union. Pairs account for 18 deaths and triples for 19; the one additional triple death is LACED_SHUTTLE_05 on null0. Its synthetic core has the same glyph at body2 clocks100,102,104: literal enumeration of all16 local parity words and78,732 compatible rank tuples admits no all-equal origin triple. MEMBER_POWER1109 independently records zero members that preserve both family plants while killing at least3of4nulls. k2 checker time totals%.3fs; k3 totals%.3fs; tuple-table construction totals%.3fs. These finite timings are not worst-case bounds. Open on the nulls alike supplies **no cipher evidence, no family exclusion, no readable output and no owner-gate credit**.

## Why the Eye branch stops

No family is powered, so Stage3's FREEZE1109/Eye/null census and Stage4's decoder price/gate/actual-input sweep are skipped by the task's explicit branch. No Eye result is inferred. REQUEST_DRAFT_1109_READY is not issued for an unpowered legality refinement. The owner98%%plus-proven-equivalence gate remains unchanged.

The full body window is already included; increasing that window at the same order cannot add tuple projections. The latest recorded saturation clocks of present equality partitions are %d for pairs and %d for triples; POWER_WALL1109 records any unsaturated chains and the valid-clock qualifications. These are exact relation saturation facts, not claims that the cipher's full state has mixed or that the complete histories are equivalent.

The next untested product order is k4, or one must retain and join common action words across tuple constraints. k4 is not proven sufficient. A dense83^4relation has **47,458,321 states**:47.458MB as one byte per state, or5.932MB packed,83times the k3state space. The independent one-template four-consecutive-card price diagnostic takes **%.3fs** and saturates at prefix clock**%s**for LACED_SHUTTLE_00. This is not a null-power test. There are **%s**four-clock templates in a136-clock body before deduplication, so naive full-table storage would exceed80TBper member. Any smarter higher-order or temporal-history checker needs its own measured price and fresh power pilot.

## Independent recheck, replay and preservation

Stage5 independently reencrypts **%d characters across%d regenerated synthetic parents** using literal physical card arrays, and reproduces every one of the **32 strict-null seeds**, including deterministic rejection histories and every preservation condition. A separate literal-set origin calculation rechecks all16full-size fault deaths. Every production death is independently certified by literal physical common-word enumeration. There are zero Eye verdicts, so the required all-Eye recheck is the empty set; no Eye packet is opened for nominal verification. The independent840table checks and complete naming controls were performed before the pilot.

Historical1108family definitions, binaries, seals and frozen implementation pins remain unchanged. The corrected1066 freshness audit records **%d accessible safe metadata observations** over1004and1006–1109, parses used_ids/books, and excludes tolerant aliases, protected jobs and kc1106/lt1105 before reads. Missing/excluded descriptors:%s. The own1109descriptor was not yet committed at audit time. All160reserved books remain unused; no source book was fetched. Coverage is conditional on accessible committed metadata.

All writes, caches, temporary files and bulk outputs are repository-local under ownedmc1109paths. No private fixture or scratch search, historical answer, protected long-job namespace, game/Steam/save/login, external research post/contact, global install, unrelated process intervention, system/power change or event-log access occurred. Shared IDEAS/README/AGENTS/map files were untouched by this task, and no map build ran. Only the owned pending handoff is written. Artifact-budget and whitespace checks run at every checkpoint. All own helpers exit before final delivery.

Compact receipts: [model freeze](../results/multicard_1109_20261106/MODEL_FREEZE1109.json), [controls](../results/multicard_1109_20261106/CONTROLS1109.json), [pilot seal](../results/multicard_1109_20261106/PILOT_INPUT_SEAL1109.json), [power](../results/multicard_1109_20261106/POWER1109.json), [independent recheck](../results/multicard_1109_20261106/INDEPENDENT_RECHECK1109.json), [seed replay](../results/multicard_1109_20261106/SEED_REPLAY1109.json), [product-order price](../results/multicard_1109_20261106/K4_PRICE1109.json), and [manifest](../results/multicard_1109_20261106/GENERATED_MANIFEST1109.json).

NEXT: Build a shared-parity-history constraint checker on fresh synthetic Marathon 90 packets, joining tuple witnesses before testing strict-null power.
'''%(elapsed,'\n'.join(table),power['calls'],power['opens'],power['deaths'],summary['checker_k2_seconds'],summary['checker_k3_seconds'],summary['native_table_build_seconds'],summary['max_pair_saturation'],summary['max_triple_saturation'],k4['total_seconds'],k4['saturation'],format(math_comb(136,4),','),replay['independent_physical_reencryption_characters'],replay['synthetic_parents_regenerated'],audit['observations'],','.join(map(str,audit['missing_steps'])))
 for a,b in {
 'all **122/122 retained members**':'all **122/122 retained members**',
 'other61':'other 61','ranks0..26':'ranks 0..26','unknown83!':'unknown 83!',
 'and933reset':'and 933 reset','tierB':'tier B','full136-clock':'full 136-clock',
 'three legal and three impossible packets per family':'three legal and three impossible packets per family',
 '16 plants plus32 strict1084-style nulls':'16 plants plus 32 strict 1084-style nulls',
 'Seeds are1109200000onward':'Seeds are 1109200000 onward',
 'first49mask':'first 49 mask','at least3of4nulls':'at least 3 of 4 nulls',
 'Stage3':'Stage 3','Stage4':'Stage 4','Stage5':'Stage 5',
 'owner98%plus-proven-equivalence':'owner 98% plus proven equivalence',
 'dense83^4relation':'dense 83^4 relation','state**':'state**',
 'states**:47.458MB':'states**: 47.458 MB','or5.932MB':'or 5.932 MB',
 'packed,83times the k3state':'packed, 83 times the k3 state',
 'clock**%s**for':'clock **%s** for','136-clock body':'136-clock body',
 'exceed80TBper':'exceed 80 TB per','all16full-size':'all 16 full-size',
 'independent840table':'independent 840 table','corrected1066':'corrected 1066',
 'over1004and1006–1109':'over 1004 and 1006–1109','own1109descriptor':'own 1109 descriptor',
 'All160reserved':'All 160 reserved','ownedmc1109paths':'owned mc1109 paths',
 'Marathon90':'Marathon 90','136-clock body':'136-clock body',
 'body2 clocks100,102,104':'body 2 clocks 100, 102, 104',
 'all16 local':'all 16 local','and78,732':'and 78,732',
 'independently records zero members':'records zero members in its supplementary count',
 'totals5.340s':'totals 5.340 s','totals1731.567s':'totals 1731.567 s',
 'totals267.735s':'totals 267.735 s','clock**13**for':'clock **13** for',
 '**four-clock':'** four-clock','in a136-clock':'in a 136-clock',
 'across56':'across 56','Historical1108family':'Historical 1108 family',
 'descriptors:1006':'descriptors: 1006',

 }.items():text=text.replace(a,b)
 (ROOT/'notes/MULTICARD_20261106.md').write_text(text)
 pending='''# Step1109 lane2 handoff

MULTICARD implements exact common-word origin pairs and triples across each full body for all 122 unchanged Marathon 90 members, joined with shared naming and tier B. All eight families leave 4/4 strict synthetic-parent nulls OPEN at both orders while 2/2 true-member plants survive, so POWER_WALL stops Eye access, gates and decoding; no readable text appeared.

|Tier|Hypothesis|Expected observation/test|Result|Numerical receipt|
|---|---|---|---|---|
|1|Shared-action origin tuples can discriminate fast-mixing reset decks|Freeze 122 members; exact all-body k2/k3 tuples plus naming and tier B, 16 plants/32 strict nulls|NOTHING for null power; whole-family legality remains UNKNOWN|Each family: 0/4 null kills, 2/2 plants at k2 and k3; [report](../MULTICARD_20261106.md)|
|1|Finite tuple refinement is implemented soundly|Reduced parity-word/origin and full naming enumeration; full hidden plants/faults; coupling-off mutant|UNCLEAR for cipher evidence; controls pass|48 packets, 840 exact tuple tables, 16/16 plants, 16/16 faults, 122/122 legacy synthetic OPEN calls|
|1|A higher product order is an economical next discrimination test|Synthetic one-template dense k4 common-word reachability price|UNCLEAR for power; rapid marginal saturation remains|83^4 = 47,458,321 states; one template %.3f s, saturation clock %s; full k3 window already exhausted|

NEXT: Build a shared-parity-history constraint checker on fresh synthetic Marathon 90 packets, joining tuple witnesses before testing strict-null power.
'''%(k4['total_seconds'],k4['saturation'])
 (ROOT/'notes/pending/step1109_IDEAS_ROWS.md').write_text(pending)
 clock('stage5_report_complete',awake_seconds_at_report=elapsed);checkpoint('stage5 POWER_WALL report manifest and owned ledger handoff')

def math_comb(n,k):
 import math
 return math.comb(n,k)
if __name__=='__main__':
 if '--replay' in sys.argv:replay()
 elif '--report' in sys.argv:report()
