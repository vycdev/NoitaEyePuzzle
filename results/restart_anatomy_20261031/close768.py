print('768_CLOSE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from io768 import *
from kernel768 import *
def close():
 clock('stage3_gate_closeout_start');st=state();assert st['active']==[] and st['eye_reads']==0;assert read(D/'PILOT_VALIDATION.json')['all_pass'];assert read(D/'PILOT_EMPTY_REBUILD.json')['all_pass'];assert read(D/'FROZEN_CODE_AUDIT.json')['all_pass']
 power=read(D/'PILOT_POWER.json');rs=list(rows(G/'pilot/rows.jsonl'));assert len(rs)==2816;table=tables(rs,128,'pilot');assert canon(table)==canon(read(D/'PILOT_TABLES.json'))
 check={}
 for m in MACHINES:
  get=lambda h,k:[r[k] for r in rs if r['machine']==m and r['hypothesis']==h and r[k] is not None]
  ax=auc(get('H0','X'),get('S2','X'));ar=auc(get('S2','rho'),get('FM2','rho'));check[m]=dict(X_AUC=ax,rho_AUC=ar);assert ax==power['cells'][m]['X_AUC'] and ar==power['cells'][m]['rho_AUC']
 save('POWER_EMPTY_REBUILD.json',dict(all_pass=True,input_rows=len(rs),cells=check,main_not_run_by_frozen_gate=True))
 save('MAIN_STATUS.json',dict(status='NOT_RUN',reason='Both machines failed the frozen pilot instrument gates; no main allocation is permitted or informative under this protocol.',requested_per_cell=1024,actual_per_cell=None,rows=None,zero_is_not_a_not_run_value=True))
 save('NO_EYE_READ.json',dict(status='NOT_RUN',reason='UNPOWERED on both machines; explicit owner rule forbids Stage4.',raw_array_reads=0,raw_array_hashes=0,allowed_fragment_reads=0,read_was_not_spent=True,events=None,e_min=None,mu_hat=None,body_assignment=None))
 save('STAGE5_STATUS.json',dict(eye_dependent='NOT_RUN',reason='The one-read gate stayed closed, so consecutive event positions, cut placement, mu and per-body assignment are unavailable.',receipt_only_checks='DONE',synthetic_corner_supplement='report-only, no Eye read required; separately recorded if available'))
 compat={m:dict(status='NOT_RUN') for m in MACHINES};label=finalizer(state(),compat);assert label=='UNPOWERED';save('FINAL_LABEL.json',dict(label=label,per_machine=compat,read_permitted=False,scoreboard_change='none',readable_text=False,gate_unchanged=True,control_sha256=sha(D/'CONTROL_LEDGER.json')))
 (D/'PILOT_TABLES.md').write_text(render(table,label,compat))
 save('SYNTHETIC_TABLE_SEAL.json',dict(utc=clock('stage3_no_main_seal')['utc'],purpose='Pilot audit only; does not authorize an Eye read',pilot_bounds=bounds(table),files={n:sha(D/n) for n in ['PILOT_TABLES.json','PILOT_POWER.json','PILOT_VALIDATION.json','PILOT_EMPTY_REBUILD.json','POWER_EMPTY_REBUILD.json','FINAL_LABEL.json','MAIN_STATUS.json','NO_EYE_READ.json']},label_code=sha(D/'kernel768.py'),control=sha(D/'CONTROL_LEDGER.json')))
 clock('stage4_closed_without_read',reason='UNPOWERED',raw_eye_reads=0)
def supplements():
 clock('late_descriptive_synthetic_corner_start')
 # Only publicly generated synthetic packets; never the actual Eye array.
 sys.path.insert(0,str(OLD));import run759 as R;import source759 as S
 selected=[];counts=collections.Counter()
 for q in rows(OLD/'generated/main/packets.jsonl'):
  if q['id'] not in ['K0_w2','R_6_3_w2'] or q['control']:continue
  cell=q['id'],q['language']
  if counts[cell]>=16:continue
  counts[cell]+=1;selected.append(q)
  if sum(counts.values())==64:break
 assert set(counts.values())=={16};R.native();cache={};out=[]
 from validate768 import slow_recount
 for index,q in enumerate(selected):
  trial=q['trial'];idx=q['index'];key=q['key'];which=(trial,idx,q['w'])
  if which not in cache:cache[which]=S.generate(trial,idx,q['w'])
  s=cache[which];assert s['source_hash']==q['source_hash'];ct=[codec(key,b) for b in s['pt']];assert ct==q['S'];assert all(codec(key,c,True)==b for c,b in zip(ct,s['pt']));r=analyze(ct)
  if index<16:
   slow,es=slow_recount(ct);assert all(slow[x]==r[x] for x in slow)
  out.append(dict(trial=trial,index=idx,machine=q['machine'],language=q['language'],source_hash=s['source_hash'],cipher_hash=digest(ct),**r))
  if (index+1)%8==0:clock('late_descriptive_corner_checkpoint',packets=index+1)
 with (G/'corner_rows.jsonl').open('w') as f:
  for r in out:f.write(canon(r)+'\n')
 cells={}
 for m,lang in itertools.product(MACHINES,['all','en','fi']):
  ss=[r for r in out if r['machine']==m and (lang=='all' or r['language']==lang)];assert len(ss)==(32 if lang=='all' else 16)
  cells[f'{m}/{lang}']=dict(n=len(ss),X=desc([r['X'] for r in ss]),W=desc([r['W'] for r in ss]),rho=desc([r['rho'] for r in ss]),with_restart=sum(r['W']>0 for r in ss),X_ge3=sum(r['X']>=3 for r in ss),X_ge6=sum(r['X']>=6 for r in ss),k=desc([r['k'] for r in ss]),c=desc([r['c'] for r in ss]))
 save('CORNER_SUPPLEMENT.json',dict(status='LATE_DESCRIPTIVE',weight=0,selection='First16 EN and16 FI saved stream originals per K0_w2/R_6_3_w2; fixed source-corner model, no selection by outcomes',source_regenerated=True,keys_reused_from_packets=True,full_nine_body=True,physical_and759_decode=True,slow_recount=16,cells=cells,rows_hash=digest(out),does_not_affect_label=True))
 # First trio requires no raw read: summarize the published window receipts only.
 maps=read(ROOT/'results/passage_map_group_structure_20261029/MAPS.json');groups={}
 for name,ids in [('E1_W1_E2',{0,1,2}),('E4_W4_E5',{6,7,8})]:
  hs=[h for h in maps if h['i'] in ids and h['j'] in ids];ms=merge(hs);groups[name]=dict(windows=[{k:h[k] for k in ['id','i','j','offset','start','end','length','distinct']} for h in hs],window_count=len(hs),merged_count=len(ms),X=len(hs)-len(ms),W=sum(len(w['windows'])>=2 for w in ms),recurrences_in_windows=sum(h['length']-h['distinct'] for h in hs),recurrences_in_windows_warning='Summed window recurrences overlap and are not distinct events. Consecutive-event positions were not read. Different offsets in first trio do not form restarts.')
 save('FIRST_TRIO_RECEIPT_COMPARISON.json',dict(status='DESCRIPTIVE',weight=0,groups=groups,no_raw_eye=True))
 # Supplemental reference action-size summaries across both languages, as762 assigned LOW.
 from setup768 import support
 bs=read('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json');freq={}
 for lang in ['en','fi']:
  ab=next(b['alphabet'] for b in bs if b['language']==lang);co=collections.Counter(''.join(b['text'] for b in bs if b['language']==lang));freq[lang]=[co[c]/sum(co.values()) for c in ab]
 keysets=collections.defaultdict(list)
 for q in rows(OLD/'generated/main/keys.jsonl'):
  lang='en' if q['A']==27 else 'fi'
  for m in MACHINES:
   if len(keysets[m,lang])<40:keysets[m,lang].append((q['trial'],q['keys'][m]))
  if all(len(keysets[m,l])==40 for m,l in itertools.product(MACHINES,['en','fi'])):break
 for q in rows('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/flat_arm_redteam_20261030/generated/main/packets.jsonl'):
  if q['id']=='K0_LOW' and not q['control'] and len(keysets['K0_LOW',q['language']])<40:keysets['K0_LOW',q['language']].append((q['trial'],q['key']))
  if all(len(keysets['K0_LOW',l])==40 for l in ['en','fi']):break
 summary={}
 for (m,lang),ks in keysets.items():
  nums=[];weighted=[];by_pair=collections.defaultdict(list)
  for trial,k in ks:
   wsum=wv=0.
   for a,b in itertools.combinations(range(len(k['read'])),2):
    v=len(support(k['actions'][a],k['actions'][b]));nums.append(v);by_pair[f'{a}/{b}'].append(v);w=freq[lang][a]*freq[lang][b];wv+=w*v;wsum+=w
   weighted.append(wv/wsum)
  summary[m+'/'+lang]=dict(n_keys=len(ks),pairs_per_key=len(by_pair),moved=desc(nums),min=min(nums),max=max(nums),frequency_weighted_moved=desc(weighted),by_pair={p:desc(v) for p,v in by_pair.items()},keys=[t for t,k in ks])
 save('BILINGUAL_ACTION_SUPPORTS.json',dict(status='LATE_DESCRIPTIVE',weight=0,cells=summary,does_not_affect_label=True))
 clock('late_descriptive_supplements_complete',corners=64)
def report():
 clock('report_start');label=read(D/'FINAL_LABEL.json');power=read(D/'PILOT_POWER.json');tab=read(D/'PILOT_TABLES.json');floors=read(D/'SAVED_FLOORS.json');supports=read(D/'ACTION_SUPPORTS.json');valid=read(D/'PILOT_VALIDATION.json');rebuild=read(D/'PILOT_EMPTY_REBUILD.json');corner=read(D/'CORNER_SUPPLEMENT.json') if (D/'CORNER_SUPPLEMENT.json').exists() else None
 stalls=list(rows(D/'STARTUP_STALLS.jsonl')) if (D/'STARTUP_STALLS.jsonl').exists() else [];save('STARTUP_STALLS.json',dict(count=len(stalls),events=stalls));repairs=read(D/'REPAIRS.json')
 compact=[]
 for h in HYP:
  r={'hypothesis':h}
  for m in MACHINES:
   z=tab[f'{m}/{h}/all'];r[m]=dict(X=z['X']['median'],rho=z['rho']['median'],rho_n=z['rho']['n'],X95=z['X']['central95'],rho_X_ge3=z['rho_X_ge3'],X_ge3=z['X_ge3'])
  compact.append(r)
 save('FINAL_NUMBERS.json',dict(label=label['label'],readable_text=False,Eye=dict(X_from_published_bounds=6,c_provisional_from_arrows=18,k_provisional_from_arrows=9,rho_provisional=1/3,consecutive_events=None,e_min=None,mu_hat=None,body_assignment=None,reason='UNPOWERED; raw read never spent'),pilot=compact,power=power['cells'],supports={m:supports['cells'][m]['substitution'] for m in MACHINES},startup_stalls=len(stalls)))
 lines=['# Restart anatomy — step 768, lane 2','',
 'No readable unknown Eye text appeared or was sought. **UNPOWERED.** Both machines failed the frozen instrument gates, so the main compatibility cohort and the one permitted Eye read are **NOT_RUN**, never zero. No plaintext/key trial, recovery-gate credit, scoreboard update or cipher SIGNAL is authorized.',
 '',f'Start {START.isoformat()}; three-hour measured-awake cap using UTC elapsed on the owner-described never-sleeping Mac, with final25 minutes reserved. All numerical work was serial, native watchdog derived from pinned watch765.cpp (correct Mac timebase), absolute Python3.12 -I -S -B through unchanged boot754.py, non-login shell and pipes. Python entry points print markers and enable faulthandler before local imports. Node uses single-threaded/V8-pool1 flags and fatal-error reporting; the unedited constructor prints its own entry marker. Watchdog supervision sleeps; no ps or other-process intervention occurred.',
 '', 'The question, exact geometry, hypotheses, consecutive-event definition, central95 rule, and lead having seen the arrows were post hoc. This tests a conditional region reading, not a source law for all nine bodies and not a full-card cohort. It cannot establish that the windows are plaintext copies or separate K0 from R_6_3.',
 '', 'The replacement source uses759’s exact book rotation and uniformly draws unedited contiguous public normalized book windows from the eligible starts with no adjacent equal characters. Copied joins with doubles are rejected. E4/W4 share E4[64,107) at+3; E4/E5 share E4[56,99) at+1; their overlap induces W4/E5−2. Only the trio shares the20-character opening; the other six bodies are independent filler. The full unedited751 detector runs on every nine-body block; only trio hits enter the statistic. This deliberately imposes the exposed geometry. SOURCE_AVAILABILITY.json discloses the thin eligible Finnish windows: for example11940 has only6 eligible136-character starts and13920 has3. This is a narrow conditional source, not a claim about generic Finnish prose.',
 '', 'Before the first pilot block, the pre-cohort seal pinned the code, protocol, forecast, checklist and ledger. Actual restart components have at least two overlapping same-pair/same-offset windows. Singleton hits contribute0 toX and no restart events. This resolves the wording in the direction of the supplied c18/k9 and the requirement that rho is missing when no merged restart exists. The W4/E5−1 singleton is consequently outside the restart event recount; no raw values there are needed. This clarification and additional early-read/AUC controls were completed before the final pre-cohort seal and first pilot block.',
 '', 'The instrument correctly rejects actual wrong consumers: nonconsecutive triple inflation, coalescing left/right conflicts at the same q, merging across offsets, reading a lag in mixed body coordinates, rho=0 with no restart, pooling pilot rows into main, wrong-side permutation composition (same cardinality can hide wrong support sites), and an early Eye callback. Serialized rows exercise all8 frozen labels, UNDEFINED at63 observations, the actual reducer/finalizer/renderer, and the ledger-driven production path. Exact cut/c_cross DP agrees with32 tiny exhaustive subset enumerations. See CONTROL_CHECKLIST.json, COUNTER_CONTROLS.json and FINALIZER_REHEARSAL.json.',
 '', 'The saved-floor figures reproduce exactly on4608 rows (1536 per arm).',
 '', '|Arm|Joint|Drop closures|Drop passages|Drop triangle|Drop noncommuting|Passages+closures|', '|---|---:|---:|---:|---:|---:|---:|']
 for m in ['K0_w2','R_6_3_w2','K0_w1']:
  z=floors['cells'][m];lines.append(f"|{m}|{z['joint']}|{z['drop']['closures']}|{z['drop']['passages']}|{z['drop']['triangle_agreements']}|{z['drop']['noncommuting']}|{z['passages_closures_joint']}|")
 lines+=['','Dropping extras leaves the joint unchanged in all three arms. This is algebraic: extras counts hits outside at most five fixed ones, hence extras≥passages−5; passages≥18 forces extras≥13. There are0 exceptions among4608 rows. Given passages, closure pass counts are202/643,146/266,183/510. Thus passages and closures dominate the map-text joint floors, but the full joint is not exactly their conjunction: the remaining floors exclude16,6,22 rows respectively.',
 '', 'All supplied conflict endpoints match the committed window bounds: E4/W4(80,101); E4/E5(66,89),(69,97),(70,98); W4/E5(72,100),(73,101). X=6 is confirmed from window merging. Union-arrow arithmetic gives provisional(c,k)=(7,2),(6,5),(5,2), totals18/9 and rho1/3. Arrow receipts lack the positions needed to verify consecutiveness, so these are explicitly not a completed event recount. The two E5-odd-body claims, actual e_min, c_cross, mu_hat/interval, and minimum per-body assignment remain NOT_RUN. Across offsets, W4/E5 agreement is0 of9,8,8 shared labels; W1/E2 is0 of20,5,5,4,4,20 (same multiset under pair ordering).',
 '', 'For an immediate substituted action, support is computed as U_b∘inverse(U_a), and transported through D1 into ciphertext labels. Forty first-stream saved English keys per arm/all351 unordered pairs give:',
 '', '|Machine|Median moved|Range|Median share|Frequency-weighted mean share|','|---|---:|---|---:|---:|']
 for m in ['K0','K0_LOW','R_6_3']:
  z=supports['cells'][m];v=z['substitution'];lines.append(f"|{m}|{v['median']}|{v['min']}–{v['max']}|{v['share']:.6f}|{z['frequency_weighted']['mean_share']:.6f}|")
 lines+=['','The median action sizes confirm the lead’s reading; the ranges for this explicit40-key selection are wider than the supplied19–32/15–24. The exact lead-selected40 key IDs were not specified, so a different selection may explain that range discrepancy. ACTION_SUPPORTS.json gives every pair and key ID; BILINGUAL_ACTION_SUPPORTS.json supplements both languages, including435 FI pairs/key, with no decision weight. Individual actions move nearly the whole deck. This arithmetic forecasts partial relabelling retention for substitutions and near-total change for insertions; it cannot forecast X without repeat locations, detector censoring, delay/read transients and copy-edge behavior. Multiple edits and5-letter islands can compound their supports; no K0/R63 separation was forecast.',
 '', 'The128-block/cell pilot completed all22 cells,2816 rows,64 EN+64 FI per cell. Nothing is pooled into a main cohort. Gate AUC direction is S2.X above H0.X and FM2.rho above S2.rho, complete nonmissing rho observations only. Missing rho is never converted to zero.',
 '', '|Machine|X AUC|rho AUC|S2/FM2 rho n|Both≥.80|','|---|---:|---:|---|---|']
 for m in MACHINES:
  z=power['cells'][m];lines.append(f"|{m}|{z['X_AUC']:.6f}|{z['rho_AUC']:.6f}|{z['rho_counts']['S2']}/{z['rho_counts']['FM2']}|No|")
 lines+=['', 'The low X AUC even reverses the proposed direction. This demonstrates instrument failure under the frozen synthetic region/source, not evidence against a deck or support for a copy boundary. H0 already has copy edges where independent text resumes; the arithmetic alone did not model their selection by the detector. Censoring and edge attribution have not been separately quantified here. The all-component main forecast was about'+f"{read(D/'MAIN_FORECAST.json')['forecast_total_seconds']:.1f}"+'seconds for1024/cell, but the explicit power rule barred that stage on both machines; time was not the blocker.',
 '', 'Pilot pooled medians and central95 bounds follow. rho in this rendered table is conditional on X≥3; the compatibility rule requires64 such nonmissing observations. Unconditional-on-X rho summaries (still conditional on a restart existing) are also in PILOT_TABLES.json and FINAL_NUMBERS.json. No Eye compatibility comparison was made.',
 '', (D/'PILOT_TABLES.md').read_text(),
 '', 'Every language-specific table, per-pair window count, X/W/k/c/rho/e_min/c_cross/minimum and maximum/mu_hat/overlap distribution, conflict-lag histogram, odd-body share, and X≥3 count is in PILOT_TABLES.json. Some cells have fewer than64 qualifying rho observations and would be UNDEFINED under the frozen compatibility rule. With UNPOWERED, that rule is never applied to the Eye. No final scientific bounds or label code were changed after pilot values.',
 '', f"Validation:64 balanced blocks/cell (32 EN+32 FI), {valid['physical_characters']:,} characters, physically re-encrypt and decode through759’s separate routine. NS/FM are explicit nonmachine calibration channels; their trajectories are checked independently by label locations and759 one-step inverse-location decoding with the supplied current deck/effective read bank. A separately written pairwise consecutive recount verifies X,k,c,e_min on16 blocks/cell (8 EN+8 FI). Eight balanced trials regenerate keys and all176 source/channel objects by hash. Row counts and identities are asserted before rebuilding every pilot table in fresh empty storage; canonical JSON matches. The AUC gate also independently rebuilds. Frozen scientific hashes pass. No Eye recount is claimed.",
 '', 'Report-only synthetic supplement: '+('64 saved759 corner blocks (32 per machine,16 EN+16 FI) regenerate their sources and physically reproduce/decode full nine-body ciphertexts. See CORNER_SUPPLEMENT.json.' if corner else 'NOT_RUN.')]
 if corner:
  for m in MACHINES:
   z=corner['cells'][m+'/all'];lines.append(f"{m}: {z['with_restart']}/32 have merged restart components; {z['X_ge3']}/32 haveX≥3; {z['X_ge6']}/32 reach the published EyeX6; medianX={z['X']['median']}.")
 lines+=['','The E1/W1/E2 published receipts contain5 windows at differing offsets, all singleton per pair/offset, so X=W=0; they have no same-offset restart under the frozen definition. Their summed within-window recurrence count is25, versus41 across the trio’s10 windows, but overlapping recurrence sums are not distinct event counts. FIRST_TRIO_RECEIPT_COMPARISON.json gives bounds and lengths. No raw values were read to embellish this descriptive comparison.',
 '', 'The requested exact conditional mu interval is implemented as equal-tail inversion of the Poisson-binomial total with event conflict probability1−(1−mu)^b. It is exact only under its conditional independent-event working model, not an unconditional confidence statement about correlated selected Eye recurrences. Because the read stayed closed, there is no measured mu or action-size exclusion; in particular, no claim that mu’s upper end is below15/83 is made. DIFFERENCE_CANDIDATES.json records NOT_RUN rather than inventing a body assignment.',
 '', f"Repairs: {repairs['logic_repairs']} post-cohort logic fix, {repairs['no_value_repairs']} post-cohort no-value fixes, {repairs['formatting_repairs']} formatting fixes;2 pre-cohort no-value control setup corrections (isolated import path, accidentally nondiscriminating permutation fixture). The first pilot incorrectly compressed adjacent duplicate corpus letters; it is preserved, with its successful validation, in RETIRED_COMPRESSED_PILOT.json and ignored retired packets. Its K0 X/rho AUCs were.381348/.406122 and R63.313904/.518413; no rows are pooled. One logged logic repair samples unedited eligible corpus windows instead, redoes source/codec controls and the pre-cohort seal, and redraws all128 blocks/cell at fresh namespace768040000+. The final main namespace would be768200000+. There were {len(stalls)} STARTUP_STALL events. No killed numerical child, missing output treated as zero, or post-Eye repair occurred. The finalizer reads the sealed live ledger, not fixture defaults. Later report-only tables are labeled LATE_DESCRIPTIVE and cannot alter the label or spend a read.",
 '', 'All writes, temp files, caches and bulk outputs stayed within this clone’s ignored generated storage. No shared ledger/map/README/AGENTS changes,766/767 reads, private fixture or historical answer access, game/save/login, download/install, contact, external post, system/power change, event-log access, unrelated-process intervention, solver, Eye key/plaintext trial or fitted recovery run occurred. The owner98% plus proven-equivalence recovery gate remains untouched.',
 '', 'Unbuilt ideas, ranked by cheapness times plausibility:',
 '', '1. Attribute saved pilot restarts to imposed copy edges versus interiors using supplied synthetic text, with the detector unchanged (10min; subjective plausibility.8; score4.8/hour).',
 '2. Derive detector-censoring probabilities from saved relative-deck trajectories and repeat locations, including delayed read transients (25min;.65;1.56/hour).',
 '3. Preregister and power a region-conditioned replacement instrument on fresh books before any new Eye read request (60min;.6;.6/hour).',
 '', 'NEXT: Attribute saved pilot restarts to imposed copy edges versus shared-span interiors with the unedited751 detector, on synthetic packets only.']
 (ROOT/'notes/RESTART_ANATOMY_20261031.md').write_text('\n'.join(lines)+'\n')
 save('DIFFERENCE_CANDIDATES.json',dict(status='NOT_RUN',reason='UNPOWERED; Eye event positions were not read',minimum_positions=None,body_assignment=None,E3_overlay=None))
 k=power['cells']['K0'];r=power['cells']['R_6_3']
 (ROOT/'notes/pending/step768_IDEAS_ROWS.md').write_text('Step768 tested a frozen synthetic restart instrument for isolated letter differences, copy boundaries and state-changing controls. Both machines failed the power gate, so no main compatibility cohort or raw Eye read ran; no readable text appeared and no scoreboard update applies.\n\n|Step|Tier|Question|Result|Evidence|\n|---|---|---|---|---|\n'+f"|768|1|Do same-offset restarts identify isolated deck-letter differences versus boundaries?|UNPOWERED: K0 X/rho AUC {k['X_AUC']:.6f}/{k['rho_AUC']:.6f}; R_6_3 {r['X_AUC']:.6f}/{r['rho_AUC']:.6f}; required .80 each. 128/cell,22 cells,2816 rows; main/Eye NOT_RUN; one source-fidelity repair and full fresh redraw, initial pilot preserved; no readable text, zero gate credit or weight.|notes/RESTART_ANATOMY_20261031.md; results/restart_anatomy_20261031/|\n"+'|768|1 descriptive|Saved map-text floors and relative-action support|4608 floor rows reproduce joint186/140/161; extras redundant algebraically. Passages+closures202/146/183 dominate but are not identical to full joint. Median moved shares27/83 K0,22/83 R63; report-only.|results/restart_anatomy_20261031/SAVED_FLOORS.json; ACTION_SUPPORTS.json|\n')
 clock('report_complete',label='UNPOWERED',startup_stalls=len(stalls))
def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and not p.name.endswith(('.log','.watch.json')):files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(files=files,all_ignored=True,raw_eye_values=False,excluded='Transient launcher logs/watch receipts; current launcher is still writing those.'))
 save('DELIVERY_CLOCK.json',clock('delivery_checkpoint',generated_files=len(files)))
def budget():
 import runpy,subprocess,pty,tty,errno
 mod=runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'))
 def git(*args):
  master,slave=pty.openpty();tty.setraw(slave);p=subprocess.Popen(['git','--no-pager','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=ROOT,stdin=slave,stdout=slave,stderr=slave);os.close(slave);chunks=[]
  while True:
   try:
    data=os.read(master,65536)
    if not data:break
    chunks.append(data)
   except OSError as e:
    if e.errno==errno.EIO:break
    raise
  os.close(master);rc=p.wait();out=b''.join(chunks)
  if rc:raise subprocess.CalledProcessError(rc,p.args,out)
  return out
 mod['main'].__globals__['git']=git
 rc=mod['main']();save('ARTIFACT_BUDGET.json',dict(exit=rc,script='scripts/check_artifact_budget.py',per_command_git_configuration=True));assert rc==0
if __name__=='__main__':globals()[sys.argv[1]]()
