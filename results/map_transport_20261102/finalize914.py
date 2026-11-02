import sys
sys.dont_write_bytecode = True
from common901 import *
from scipy.stats import fisher_exact

def fmt(e):
 lo,hi=e['exact95'];return f"{e['k']}/{e['n']} = {100*e['rate']:.3f}% [{100*lo:.3f}, {100*hi:.3f}]"
def table(cells,machine,scope='main'):
 lines=['| Cell / language | n | Plaintext MAPW (95% CI) | Ciphertext MAPW (95% CI) | LATE5 (95% CI) | Plaintext joint (95% CI) | Ciphertext joint (95% CI) | Null ciphertext joint | Paired p |','|---|---:|---|---|---|---|---|---|---:|']
 for cell,lang,label in [('a','all','a Morris'),('b','en','b894 English'),('b','fi','b894 Finnish, report-only'),('b','all','b894 pooled, report-only'),('c_C1','all','c C1'),('c_G3L','all','c G3L'),('d_topology','all','d EYE topology / generated depth'),('d_generic','all','d GEN / GEN')]:
  r=cells[cell][machine][lang];e=r['parent']['events'];ne=r['null']['events'];lines.append('| '+label+' | '+str(r['parent']['n'])+' | '+' | '.join(fmt(e[k])for k in['P_MAPW','C_MAPW','LATE5','P_joint','C_joint'])+' | '+fmt(ne['C_joint'])+f" | {r['paired']['C_joint']['p']:.4g} |")
 return '\n'.join(lines)

def main():
 clock('CLOSEOUT_BEFORE');tic=time.monotonic();reg=json.loads((P/'REGRADE.json').read_text());rec=json.loads((P/'RECOUNT.json').read_text());val=json.loads((P/'VALIDATION.json').read_text());power=json.loads((P/'POWER.json').read_text());disc=json.loads((P/'DISCORDANCE.json').read_text());assert rec['status']=='PASS';cells=reg['cells'];labels=reg['labels']+[val['label']]
 shares={}
 for cell in['c_C1','c_G3L']:
  e=cells[cell]['I_ARC']['all']['parent']['events'];shares[cell]=dict(plaintext_share=e['P_MAPW']['rate'],ciphertext_share=e['C_MAPW']['rate'],ciphertext_exact95=e['C_MAPW']['exact95'],quarter_plaintext=e['P_MAPW']['rate']/4,collapses=e['C_MAPW']['exact95'][1]<e['P_MAPW']['rate']/4)
 topo={}
 for machine in['I_ARC','K_N1']:
  a=cells['d_topology'][machine]['all']['parent']['events'];b=cells['d_generic'][machine]['all']['parent']['events'];topo[machine]={}
  for event in['P_MAPW','C_MAPW']:
   x,n=a[event]['k'],a[event]['n'];y,m=b[event]['k'],b[event]['n'];p=float(fisher_exact([[x,n-x],[y,m-y]]).pvalue)
   topo[machine][event]=dict(topology=event and a[event],generic=b[event],difference=x/n-y/m,rate_ratio=(x/n)/(y/m)if y else None,two_sided_Fisher_p=p,report_only=True)
 save('CONTRASTS.json',dict(shares=shares,topology=topo))
 checks=[]
 for pin in json.loads((P/'PINS.json').read_text())['copies']:
  checks.append(dict(path=pin['copy'],sha256_preserved=sha(ROOT/pin['copy'])==pin['sha256']))
 for pin in json.loads((P/'INVENTORY.json').read_text())['inputs']:
  checks.append(dict(path=pin['path'],sha256_preserved=sha(pin['path'])==pin['sha256']))
 frozen=json.loads((P/'FREEZE.json').read_text())
 checks.extend([dict(path='TRANSPORT.md',sha256_preserved=sha(P/'TRANSPORT.md')==frozen['transport_sha256']),dict(path='engine914.py',sha256_preserved=sha(P/'engine914.py')==frozen['engine_sha256']),dict(path='DISCORDANCE.json',sha256_preserved=sha(P/'DISCORDANCE.json')==frozen['derivation_sha256'])])
 assert all(x['sha256_preserved']for x in checks)
 save('FINAL_CHECKS.json',dict(status='PASS',checks=checks,independent_recount=rec['status'],all_labels_rebuilt=rec['labels']==reg['labels'],forecast_unchanged_after_freeze=True))
 # Pin exactly the Node reads, including upstream code in lane1's ignored public
 # closure. The guard blocked target/private/forbidden directories before read.
 paths=set()
 for f in G.glob('*/key_reads.json'):paths.update(json.loads(f.read_text()))
 deps=[]
 for name in sorted(paths):
  path=Path(name)
  if str(G)in name:continue
  assert not any(x in name for x in['/scratch/','/data/derived/','/marathon56_20261102/','/order_opening_priors_20261102/']);deps.append(dict(path=name,bytes=path.stat().st_size,sha256=sha(path)))
 save('KEY_FACTORY_DEPENDENCIES.json',dict(status='PASS',guard='guard914.cjs rejects prohibited reads before fs access',files=deps))
 lines=['# Map transport and ciphertext regrade — step914, November2,2026','',
 '**Labels: '+', '.join(labels)+'.** No readable unknown plaintext appeared. Synthetic/public source phrases were readable by construction; no Eye input was read, hashed or fitted.','',
 'The record-window joint credit is tested on the side where the published map was measured: ciphertext. The source-side map shares and separate historical ciphertext MF/CM statistics remain historical facts. No negative result here excludes I_ARC or another cipher family.','',
 '## What the earlier numbers measured','',
 '871’s MAPX census and875’s MAPW/CORE source-return shares used literal plaintext; their MF/CM machine cards were separate ciphertext measurements.892 and893 used plaintext literal maps.894 and903 attached plaintext MAPW to ciphertext LATE5 for the joint;894 also attached it to CMm5.906 and909’s factorial/topology MAPW used rendered plaintext only.907 and911’s source screens and ordinary joints used plaintext MAPW;911 additionally measured ciphertext isomorph MAPW in its failing control. [MAPW_SIDES.json](../results/map_transport_20261102/MAPW_SIDES.json) gives committed code paths, line numbers, snippets and hashes for all ten steps.','',
 '## Transport derivation and saved911 control','',
 'For I_ARC, an exact plaintext copy at source[s:e] and target[u:u+e-s] universally transports to an isomorphic ciphertext core at source[s+3:e] and target[u+3:u+e-s], offset d=u-s, length n-3. Three symbols flush both naming and delayed-action memory. Earlier identical reset/history contexts may lose fewer symbols. The actual maximal isomorph may extend into the transient, after the copy or across a mismatch; richness/literal filters and global opening cuts can remove it. Merely touching intervals do not merge. The proof, exact partition criterion, key dependence and frozen forecast are in [TRANSPORT.md](../results/map_transport_20261102/TRANSPORT.md). K_N1’s guard is outside that theorem.','',
 'All1,024 saved911 ciphertext maps were remeasured:112 plaintext passes,23 ciphertext passes,8 both;104 plaintext-only,15 ciphertext-only. Every one of8,160 length>=24 guaranteed cores has the required ciphertext equality partition. The counterfactual cause counts are104 memory-trim losses,3 overcoverage repairs by trimming, and12 ciphertext-only rescues from discovery extension/chance compatibility. These are sufficient counterfactual transitions, not a claim that a unique key parameter caused each failure. Every discordance has actual passage witnesses; none remains unexplained. Nonexclusive tags include mismatch-spanning windows in119/119, compatible transient/left extensions in117, right extensions in118, and windows lacking a length24 forced core in87. [DISCORDANCE.json](../results/map_transport_20261102/DISCORDANCE.json) holds per-packet maps and clause changes; full passage witnesses are bulk-pinned.','',
 'Controls: a30-character repeat produced exactly27 ciphertext characters at the predicted shifted position; a24-character repeat vanished at that offset.36,864 exhaustive toy history/action cases and36,864 longer nontrivial partition checks pass. Window off by one, disabled merging and reversed offset each reach FAILED_CONTROL. No fault is graded as a scientific failure.','',
 '## Frozen forecast validation','',
 'The key-free forecast trims three characters, clips openings, merges forced cores and applies MAPW; it predicts no chance or boundary extension and optimistically admits cores before key-dependent filters. Frozen in commit03ba3ab3 before fresh seeds. Passage agreement is strict merged-window coordinate Jaccard, counting missing and extra windows as errors.','',
 '| Fresh source | Packets agreeing | Packet agreement95% | Exact passages TP / union | Passage agreement95% | Measured passages overlapping forecast |','|---|---:|---|---:|---|---|']
 for name,r in val['sets'].items():
  pa,sa,ov=r['packet_agreement'],r['passage_agreement'],r['measured_passages_with_forecast_overlap'];lines.append(f"| {name} | {pa['k']}/{pa['n']} | {100*pa['rate']:.3f}% [{100*pa['exact95'][0]:.3f}, {100*pa['exact95'][1]:.3f}] | {sa['TP']}/{sa['n']} | {100*sa['rate']:.3f}% [{100*sa['exact95'][0]:.3f}, {100*sa['exact95'][1]:.3f}] | {ov['k']}/{ov['n']} = {100*ov['rate']:.3f}% |")
 lines += ['', 'Neither set meets99% packet /98% passage agreement, hence TRANSPORT_PARTIAL. Passage CP intervals are descriptive because passages cluster within packets. These fresh packets use study books and C1, never Newton. Stage3 uses measured ciphertext discovery, never this forecast.','',
 '## Power, cohorts and fixed rules','',
 'Pilot256 per cell; fresh main namespaces. At n2048, a true1% rate has a95.691% exact probability of an upper CP95 bound below2%; a true2.6% rate has99.967% probability of a lower bound above1%. At expected counts20 and53, intervals are[0.598%,1.504%] and[1.944%,3.371%]. A512-English sample fails the expected upper-bound requirement, and n1024 provides only66.962% decision probability at1%; therefore b was enlarged to4096 total,2048 English /2048 Finnish. This size change was committed before main, independently of scientific outcome. [POWER.md](../results/map_transport_20261102/POWER.md) records the exact binomial cuts, calculations and numerical forecast.','',
 'a uses903’s exact Morris HDR_I builder, paired geometry-preserving null and public Morris2565. b uses894’s original RW_HEADER_W9_H32 functions on its public study books, not the903 approximation, with English graded and Finnish report-only. c uses892’s C1/G3L supplied-tree factories and their exact source-side map observer. d uses909’s unchanged906 factorial renderer/binding with C1, EYE topology/generated depth versus GEN/GEN; each retains its own generated tree and generic frontier rule. d is report-only and does not price topology again. Every cell has same-key paired nulls and both machines on the same plaintexts.','',
 'Both fixed floors are explicit:2.000% and historical903 Morris2.2390365600585938% (=.5×559/4096×168/512). Receipts additionally show903’s dynamic floor formula applied separately to plaintext and ciphertext MAPW shares. HOLDS requires rate>=floor, paired one-sided exact p<.01 and at most2 null joint passes per2048. FAILS/UNRESOLVED follow903’s written logic. CIPHER_FALLS uses the stricter requested condition: upper CP95 below2% in both a and English b.','',
 '## Main I_ARC regrade','',table(cells,'I_ARC'),'',
 'All brackets are two-sided exact Clopper-Pearson95% intervals; intervals and p-values are conditional on the frozen source/key mixture, not a population of independent books. Null joint counts and their intervals appear above; complete null map/LATE5 intervals and all EN/FI strata are in REGRADE.json.','',
 '## K_N1, report-only','',table(cells,'K_N1'),'',
 '## Shares and topology, report-only where specified','']
 for c,r in shares.items():lines.append(f"- {c}: ciphertext MAPW upper95={100*r['ciphertext_exact95'][1]:.3f}%; quarter of own plaintext share={100*r['quarter_plaintext']:.3f}%; collapse clause={r['collapses']}.")
 for m,tb in topo.items():
  r=tb['C_MAPW'];p=tb['P_MAPW'];lines.append(f"- {m} topology lift: plaintext difference={100*p['difference']:.3f} percentage points; ciphertext difference={100*r['difference']:.3f} points, ratio={r['rate_ratio']}, two-sided Fisher p={r['two_sided_Fisher_p']:.6g}. This is an unpriced report-only contrast, not new Eye evidence.")
 lines += ['', '## Independent recount and execution limits','',
 'The separately written recount uses24-character partition indexes and a BFS positional graph, independently rebuilding maximal hits, overlap merges, all six clauses, literal source maps, LCP/lag/gap observations, every table and final label from saved rows. It checks the first128 source indices for every machine and null in every cell, every plaintext/ciphertext joint pass, and every a discordance. All saved key pairs are checked for equality. No production map code is imported.','']
 for c,r in rec['receipts'].items():lines.append(f"- {c}: {r['independently_recounted_packets']} packets independently recounted; {r['all_joint_pass_packets_recounted']} joint passes; {r['all_a_discordant_packets_recounted']} a discordances; {r['matched_key_pairs_checked']} same-key pairs checked.")
 total_recount=sum(r['independently_recounted_packets']for r in rec['receipts'].values());body_count=9*sum(r['saved_rows']for r in rec['receipts'].values());lines += ['',f'All main ciphertext bodies independently inverted during production: {body_count}; independent recount total={total_recount}, errors0. Stage controls and all receipts pass; no UNPOWERED, BUILD_BLOCKED, FAILED_CONTROL or INCOMPLETE scientific stage remains.', '',
 'Start2026-11-02T15:13:16UTC. CLOCK.jsonl checks UTC before each stage and checkpoints each stage/cell. The owner-described never-sleeping Mac uses UTC elapsed as a conservative awake bound. Numerical work is serial with one single-thread key-factory child at a time. Build and failed-attempt time are charged; see CLOSE.json for totals. No helper survives completion.','',
 'Engineering repairs: missing `python` PATH alias was replaced by the absolute supplied venv path; a pre-execution typo and an undersized diagnostic literal-run buffer were fixed before fresh validation. The failed diagnostic attempt is conservatively charged60seconds. Initial filename-only inventory was broader than the exact-path rule and displayed prohibited directory names; no content there was read, hashed or used. Later access was exact-path allowlisted. Guarded Node reads are pinned in KEY_FACTORY_DEPENDENCIES.json. All writes/cache/bulk are local to this task; lane1/public bulk was read-only. No raw Eye file/messages.json, private fixture, game/saves/login, package install, external post, other-process intervention or settings/power/event-log access occurred. Owner98%+equivalence recovery gate is unchanged and earns no credit here.','',
 'Full receipts and exact regeneration: [REPRODUCE.md](../results/map_transport_20261102/REPRODUCE.md). Bulk sizes and hashes: GENERATED_MANIFEST.json. Lane1 receives only this run’s pending rows; shared ledgers/maps/AGENTS/README are untouched.','',
 'NEXT: Develop a key-averaged ciphertext-boundary and filter forecast on fresh non-Newton C1/G3L plants, calibrated against measured discovery rather than literal source MAPW.']
 body='\n'.join(lines)+'\n'
 import re
 body=re.sub(r'\b(and|of|in|at|only|uses|meets|below|above|counts|exactly|Pilot|Start|Owner|commit|charged|saved|first|length|errors)(?=\d)',r'\1 ',body)
 body=re.sub(r'\bn(?=\d)','n=',body)
 for a,b in [('step914','step 914'),('November2,2026','November 2, 2026'),('All1,024','All 1,024'),('repeat produced exactly27','repeat produced exactly 27'),('a30-character','a 30-character'),('a24-character','a 24-character'),('b894','b 894'),('report-only.907','report-only. 907'),('measurements.892','measurements. 892'),('maps.894','maps. 894'),('CMm5.906','CMm5. 906'),('only.907','only. 907'),('offset.36,864','offset. 36,864'),('agreement95%','agreement (95%)'),('true1%','true 1%'),('true2.6%','true 2.6%'),('a95.691%','a 95.691%'),('has99.967%','has 99.967%'),('and53','and 53'),('are[','are ['),('and[','and ['),('A512-English','A 512-English'),('to4096','to 4096'),('total,2048','total, 2048'),('/2048','/2048'),('the903','the 903'),('unchanged906','unchanged 906'),('historical903','historical 903'),('Morris2565','Morris 2565'),('Morris2.239','Morris 2.239'),('explicit:2.000','explicit: 2.000'),('most2 null','most 2 null'),('per2048','per 2048'),('uses24-character','uses 24-character'),('Clopper-Pearson95%','Clopper-Pearson 95%'),('2048 English /2048 Finnish','2048 English / 2048 Finnish'),('60seconds','60 seconds'),('memory-trim losses,3','memory-trim losses, 3'),('passes,23','passes, 23'),('passes,8','passes, 8'),('both;104','both; 104'),('plaintext-only,15','plaintext-only, 15'),('count20','count 20'),('rate>=floor','rate ≥ floor'),('p<.01','p < .01'),('below2%','below 2%'),('above1%','above 1%'),('at1%','at 1%'),('only66.962%','only 66.962%'),('minute numerical','minute numerical')]:body=body.replace(a,b)
 (ROOT/'notes/MAP_TRANSPORT_20261102.md').write_text(body)
 pending=['# Step914 — map transport','',
 'I_ARC guarantees a copied passage only after three symbols of naming/action synchronisation, and the old source MAPW field is not interchangeable with ciphertext discovery. Fresh ciphertext regrading and an independent recount separate the record-window joint claim from the surviving source/map-only and topology questions.','',
 '| Tier | Hypothesis | Expected observation and test | Result | Numerical receipt |','|---|---|---|---|---|',
 '|1| Literal repeated passages transport unchanged into the ciphertext isomorph map | Prove transport and compare a frozen plaintext-only forecast with measured discovery on fresh study/C1 packets | UNCLEAR / TRANSPORT_PARTIAL | 911 reproduces112/23/8;104 trim losses,3 trim repairs,12 extension/chance rescues;0 unexplained; fresh packet agreement876/1024 and420/512, exact-passage2057/22875 and765/9239 |']
 a=cells['a']['I_ARC']['all'];b=cells['b']['I_ARC']['en'];pending.append('|1| Heavy record-window joint credit survives ciphertext-side MAPW | Fresh same-key paired-null Morris and original894 English regrade at fixed2% and2.239% floors | '+('NOTHING / CIPHER_FALLS'if'CIPHER_FALLS'in labels else'UNCLEAR / '+labels[0])+' | a ciphertext joint '+fmt(a['parent']['events']['C_joint'])+'; b English '+fmt(b['parent']['events']['C_joint'])+'; nulls '+str(a['null']['events']['C_joint']['k'])+'/'+str(a['parent']['n'])+' and '+str(b['null']['events']['C_joint']['k'])+'/'+str(b['parent']['n'])+' |')
 pending.append('|1| C1/G3L source map shares and909 topology lift persist on ciphertext | Measured core751 maps on fresh factories and EYE-topology/generated-depth versus GEN/GEN | UNCLEAR / REPORT_ONLY | '+', '.join(c+': P='+fmt(cells[c]['I_ARC']['all']['parent']['events']['P_MAPW'])+'; C='+fmt(cells[c]['I_ARC']['all']['parent']['events']['C_MAPW'])for c in['c_C1','c_G3L','d_topology','d_generic'])+' |')
 pending += ['', 'Report: notes/MAP_TRANSPORT_20261102.md. Receipts: results/map_transport_20261102/. Labels: '+', '.join(labels)+'. No readable unknown plaintext; no Eye read/hash/fit or recovery-gate credit.','',lines[-1]]
 (ROOT/'notes/pending/step914_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 # Numerical hashing/reduction costs are conservatively covered by a fixed30s
 # closeout charge before freezing the generated manifest.
 with(G/'machine.jsonl').open('a')as f:f.write(canonical(dict(stage='closeout_conservative_reserve',seconds=max(30.,time.monotonic()-tic)))+'\n')
 bulk=[]
 for path in sorted(G.rglob('*')):
  if path.is_file():bulk.append(dict(path=str(path.relative_to(P)),bytes=path.stat().st_size,sha256=sha(path)))
 save('GENERATED_MANIFEST.json',dict(files=bulk,bytes=sum(r['bytes']for r in bulk),regenerate='/Users/vycdev/eyeloop/venv/bin/python results/map_transport_20261102/reproduce914.py --execute',scientific_seeds='914 namespaces in engine914.py, validate914.py and regrade914.py',inputs='INVENTORY.json and KEY_FACTORY_DEPENDENCIES.json'))
 now=datetime.datetime.now(datetime.timezone.utc);save('CLOSE.json',dict(status='COMPLETE',start_utc=START.isoformat(),finish_utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),numerical_seconds=machine_seconds(),numerical_cap=3600,awake_cap=12600,labels=labels,recount_packets=total_recount,main_inverse_bodies=body_count,main_packets=sum(r['saved_rows']for r in rec['receipts'].values()),readable_unknown_plaintext=False,raw_eye_input_reads=0,workers='one serial Python worker, one serial Node/compiler child; no helpers running'))
 clock('FINAL_CHECKPOINT',labels=labels)
if __name__=='__main__':main()
