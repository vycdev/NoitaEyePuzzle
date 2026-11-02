"""Close the blocked rebuild; never fabricate a missing experimental denominator."""
from __future__ import annotations
import collections, datetime, hashlib, json, math, pathlib, statistics, time
import numpy as np
from scipy.stats import beta,binom
from rebuild899 import (header_mask,apply_common,lag_bin,joint,map_keeping_null,
                        floor,final_label,SpecificationMissing)
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
START=datetime.datetime(2026,11,2,11,43,tzinfo=datetime.timezone.utc)
t0=time.monotonic()

def save(name,obj):
 (P/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')

def clock(stage,**extra):
 now=datetime.datetime.now(datetime.timezone.utc)
 assert (now-START).total_seconds()<10800
 with (P/'CLOCK.jsonl').open('a') as out:out.write(json.dumps({'utc':now.isoformat(),'stage':stage,'charged_awake_seconds':(now-START).total_seconds(),**extra})+'\n')

def cp(k,n):
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.0,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.0]

clock('STAGE1_PARTIAL_AGGREGATE_BEFORE')
a=json.loads((P/'CROSS_OBSERVER.json').read_text());old=json.load(open(P.parent/'record_window_20261102/CONFIRM.json'))
comparisons={}
for key,v in a['cells'].items():
 stage,cell=key.split('/')
 expected=old[stage]['groups'][cell]
 comparisons[key]={'n_equal':v['n']==expected['n'],'event_counts_equal':v['events']=={k:expected['events'][k] for k in v['events']},'first_fail_equal':v['first_fail']==expected['first_fail']}
assert all(all(v.values()) for v in comparisons.values())
a['CONFIRM_aggregate_comparisons']=comparisons
# Saved row and CONFIRM both agree for every implemented field; CMm5 is not inferred.
save('CROSS_OBSERVER.json',a)
clock('STAGE1A_PARTIAL_AGGREGATE_CHECKPOINT',groups=len(comparisons))

# Full-card specification remains unavailable. Agreement cannot be run legitimately.
reason=('The frozen prose-only rebuild lacks the exact unchanged CMm5 map-algebra '
        'contract and its five historical named-map exceptions. Stage1a requires every '
        'card count; the task permits opening894/891 code only after BOTH1a and1b. '
        'No saved flags, guessed exceptions or old observer calls replace that contract.')
save('AGREEMENT.json',{'status':'NOT_RUN','reason':reason,'fresh_study_packets_per_graded_cell':0,'planned':2048,'comparisons':{cell:{m:{'new_count':None,'n':0,'p':None} for m in ['MAPW','LATE5','joint']} for cell in ['HDR_I','HDR_K']},'not_a_rebuild_disagreement':True,'legacy_891_894_source_observer_code_opened':False})
clock('STAGE1B_GATED_CHECKPOINT',status='NOT_RUN',reason='stage1a full-card contract unavailable')

# Four real primitive mutations traverse the same fail-closed production label.
clock('STAGE2_DIAGNOSTIC_CONTROLS_BEFORE')
free=[True]*20;opening=1;H=3;W=9
base=header_mask(free,opening,W,H)
private=[[100*b+i for i in range(20)] for b in range(9)]
common=[[2000+i for i in range(20)] for b in range(9)]
masks=[base[:] for _ in private]
pt=apply_common(private,common,masks)
protected=[[False]*20 for _ in private]
null,_=map_keeping_null(pt,masks,protected,lambda b,p,r:3000+100*b+p,'899|diagnostic|null')
fixture={'mask':masks,'null':null,'packet_ids':['899|a','899|a'],'bins':[lag_bin(k) for k in [4,5,8,9,16,17,32,33,64]]}
def validate(z):
 issues=[]
 if z['bins']!=[0,1,1,2,2,3,3,4,4]:issues.append('lag-bin boundaries')
 try:joint(True,True,*z['packet_ids'])
 except ValueError:issues.append('different-packet conjunction')
 if z['null']==pt:issues.append('null retains every shared free character')
 if any(take and not(opening<pos<=opening+H) for m in z['mask'] for pos,take in enumerate(m)):
  issues.append('common provenance outside hard header')
 return issues
clean=validate(fixture);assert not clean
faults={}
for kind in ['lag-bin off-by-one','different-packet joint','null keeps shared records','header shares past bound']:
 z={k:([r[:] for r in v] if k in ['mask','null'] else v[:]) for k,v in fixture.items()}
 if kind=='lag-bin off-by-one':z['bins']=[lag_bin(k+1) if k<64 else 4 for k in [4,5,8,9,16,17,32,33,64]]
 elif kind=='different-packet joint':z['packet_ids'][1]='899|other'
 elif kind=='null keeps shared records':z['null']=[r[:] for r in pt]
 else:z['mask']=[header_mask(free,opening,W,H+1) for _ in private]
 issues=validate(z);label=final_label(None,integrity=not issues)
 assert issues and label=='FAILED_CONTROL'
 faults[kind]={'detected':issues,'final_label':label,'full_card_stage2_credit':False}
key=json.loads((P/'KEY_ROUNDTRIPS.json').read_text())
save('CONTROLS.json',{'status':'PARTIAL_DIAGNOSTIC_ONLY_FULL_STAGE2_NOT_RUN','reason':reason,'clean_primitive_validation':not clean,'clean_final_label':final_label(None),'mutations':faults,'key_roundtrips':{k:key[k] for k in ['status','counts','chars','doubles','distinctKeys']},'REAL':{'status':'NOT_RUN','n_per_machine':0,'planned':512,'MAPW':None,'LATE5':None,'p':None},'full_stage2_pass':False})
clock('STAGE2_DIAGNOSTIC_CHECKPOINT',faults_detected=4,full_stage2_pass=False)

# Correct only a citation metadata URL, using the local public-reference manifest.
books=json.loads((P/'BOOKS.json').read_text())
manifest=json.load(open(P.parent.parent/'data/reference_texts/newton_ms28_manifest.json'))
books['books']['U1']['url']=manifest['source']['url']
books['books']['U1']['url_provenance']='data/reference_texts/newton_ms28_manifest.json source.url'
save('BOOKS.json',books)

clock('STAGE3_CONDITIONAL_POWER_BEFORE')
N={'U1':{'HDR_I':4096,'HDR_K':2048,'DRF_I':4096},'U2':{'HDR_I':2048,'HDR_K':2048},'U3':{'HDR_I':2048,'HDR_K':1024}}
rates={'HDR_I':{'en':46/1024,'fi':10/1024},'HDR_K':{'en':32/1024,'fi':20/1024},'DRF_I':{'en':21/1024,'fi':14/1024}}
forecast={}
for book,cells in N.items():
 lang=books['books'][book]['language'];forecast[book]={}
 for cell,n in cells.items():
  p=rates[cell][lang];threshold=math.ceil(n*.02)
  forecast[book][cell]={'planned_n':n,'language':lang,'joint_language_study_prior':p,'prior_count':round(p*1024),'prior_n':1024,'floor_lower_bound':.02,'actual_book_MAPW':None,'actual_book_floor':None,'reach_power_at_2pct_lower_bound':float(binom.sf(threshold-1,n,p)),'reach_power_at_1_5x_2pct':float(binom.sf(threshold-1,n,.03)),'reach_power_at_0_5x_2pct':float(binom.sf(threshold-1,n,.01)),'rejection_power_vs_null':None,'report_only':book=='U3','actual_885_source_depth_forecast':'NOT_RUN: independent source/card prerequisites not passed'}
save('FORECAST.json',{'status':'CONDITIONAL_LANGUAGE_PRIORS_AND_POWER_ONLY_NOT_FULL_STAGE3','before_any_untouched_encryption':True,'untouched_encrypted':0,'power_rule':'Exact Bin(n,p) reach at ceil(n*.02). This is an optimistic lower-floor scenario, not a realized per-book floor or a paired-null power calculation.','rates_provenance':'894 note per-language study splits; no rate selected from step899 samples','U3_scope':'Both Finnish joint priors (10/1024 HDR_I;20/1024 HDR_K) fall below the universal2% floor. U3 would be report-only. No untouched Finnish effect has been measured.','table':forecast,'sample_cuts':[],'depth_table':{'path':'results/threaded_ancestry_20261102/YIELD.json','used_for_joint_forecast':False,'reason':'No independently generated source cohort; no fabricated covariance/depth transfer.'}})
save('PILOT.json',{'status':'NOT_RUN','reason':reason,'planned_per_graded_U1':256,'n':0,'machine_forecast':None,'sample_cuts':[],'no_time_based_cut_claim':True})
clock('STAGE3_CONDITIONAL_POWER_CHECKPOINT',full_stage3=False)

# Saved-cohort retrospective diagnostics: explicitly not new validation.
scalars=collections.defaultdict(lambda:collections.defaultdict(list));flags=collections.defaultdict(dict)
for line in (G/'cross_rows.jsonl').open():
 r=json.loads(line);key=(r['stage'],r['cell'])
 for f in ['S2','bins','deep4plus','gap_counts']:scalars[key][f].append(r[f])
 flags[key][r['index']]=r['joint_map_late']
retro={}
for key,fields in scalars.items():
 stage,cell=key
 if cell.endswith('_NULL'):continue
 q=a['cells'][f'{stage}/{cell}'];n=q['n'];ev=q['events'];machine=cell.split('__')[-1]
 nul=flags.get((stage,cell+'_NULL'));p=None;wins=None;losses=None;nulljoint=None
 if nul is not None:
  assert set(flags[key])==set(nul)
  wins=sum(v and not nul[i] for i,v in flags[key].items());losses=sum(not v and nul[i] for i,v in flags[key].items())
  p=float(binom.sf(wins-1,wins+losses,.5)) if wins+losses else 1.
  nulljoint=sum(nul.values())
 retro[f'{stage}/{cell}']={'cohort':'894_SAVED_NOT_FRESH899','n':n,'events':ev,'joint_interval95':cp(ev['joint_map_late'],n),'floor':None if cell.startswith('REAL__') else floor(ev['MAPW'],n,machine),'null_joint':nulljoint,'paired_p':p,'wins':wins,'losses':losses,'S2_median':statistics.median(fields['S2']),'bin_medians':np.median(fields['bins'],axis=0).tolist(),'deep4plus_means':np.mean(fields['deep4plus'],axis=0).tolist(),'gap_medians':np.median(fields['gap_counts'],axis=0).tolist(),'gap_means':np.mean(fields['gap_counts'],axis=0).tolist(),'budget':[0,11,18,62,1] if machine=='I_ARC' else [0,11,16,46,0],'first_fail':q['first_fail'],'languages':q['language'],'CMm5':'NOT_RECOMPUTED'}
save('SAVED_DIAGNOSTICS.json',retro)

cells={}
for book,items in N.items():
 for cell,n in items.items():
  cells[f'{book}/{cell}']={'status':'NOT_RUN','planned_n':n,'n':0,'MAPW':None,'LATE5':None,'CMm5':None,'JOINT51':None,'joint':None,'floor':None,'joint_interval95':None,'null_joint':None,'paired_p':None,'S2_median':None,'deep_bins':None,'first_fail':None,'gap2_12':None,'language':books['books'][book]['language'],'reason':reason}
# Conservative total includes full cross elapsed, book/network scan elapsed, key elapsed bound,
# 60s preparation/compiler reserve, and all finish computations; no overlap discount.
key_before=[json.loads(x) for x in (P/'CLOCK.jsonl').read_text().splitlines() if 'VENDOR_KEY_CONTROLS_BEFORE' in x][-1]
key_upper=(datetime.datetime(2026,11,2,11,56,28,tzinfo=datetime.timezone.utc)-datetime.datetime.fromisoformat(key_before['utc'])).total_seconds()
machine=a['machine_seconds']+books['seconds']+key_upper+60+(time.monotonic()-t0)
assert machine<3600
main={'label':final_label(None),'status':'BUILD_BLOCKED','reason':reason,'fresh_graded_packets':0,'fresh_null_packets':0,'fresh_untouched_packets':0,'cells':cells,'drift_control':'NOT_RUN; power not established','Finnish_scope':'894 credit is NOT TESTED on untouched Finnish in899. It is neither confirmed nor refuted in Finnish; U3 remains report-only under the language-study prior.','weight_handoff':{'heavy_repetition':0,'unknown':0,'shared_ledger_changed':False,'894_credit_reversed':False,'891_factory_redteam_completed':False},'machine_seconds_conservative':machine,'machine_minutes_conservative':machine/60,'awake_seconds_at_close':(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),'readable_unknown':False,'full_899_task_completed':False,'remaining_external_blocker':'Access-order rule plus absent authoritative unchanged-card prose; not a missing package, compute budget, data download, or code-writing difficulty.','helper_processes_remaining':0,'caps':{'machine':3600,'awake':10800,'workers':2}}
save('MAIN.json',main)
clock('STAGE4_GATED_CHECKPOINT',fresh_packets=0,label=main['label'])

# Concise report with all no-run cells exposed, followed by useful saved-packet audit.
lines=['# Record-window red-team, step899','',
'No readable unknown plaintext appeared or was sought. **BUILD_BLOCKED**. The requested fresh-book red-team was not completed; no weight changes are authorized. The independent partial observer reproduces the saved primary measurements exactly, but the required complete prose-only rebuild cannot pass its access gate.','',
'Start **2026-11-02T11:43:00Z**, conservatively earlier than the first recorded tool clock. All elapsed UTC time is charged awake. Numerical work is serial except for the brief overlap of the saved-packet recount with book preparation; at most two task workers. No helper remains. The complete compact status is [MAIN](../results/record_window_redteam_20261102/MAIN.json).','',
'## Exact blocker and independence','',
'The initial permitted prose names inherited cards and factory components without complete definitions. The initial [REBUILD_FROZEN](../results/record_window_redteam_20261102/REBUILD_FROZEN.json) explicitly records that incomplete contract. Subsequent committed prose resolved the lengths/opening tree, literal MAPW, S2 and JOINT51; the separately sealed [supplement](../results/record_window_redteam_20261102/PROSE_SUPPLEMENT.md) states every additional reading. No complete independent source/observer build or precomparison freeze is claimed.','',
'The remaining external blocker is the **unchanged CMm5 map-algebra definition, including the five historical named-map exceptions**. Prose summaries name them but do not give the full original semantics/identities. The task says, “Only after (a) and (b) may you open894’s code, and only to diagnose a disagreement.” Stage1a demands every card count. Reading that code to supply the missing contract first, or copying saved CMm5 flags, would bypass that instruction. This is a specification/access-order block, not an implementation or resource failure. No891/894 law, source, observer, counter or census code was opened. Only the explicitly permitted vendor key/encoder modules were used unchanged.','',
'## Stage outcomes','',
'- Stage1a: **partial only**. All28,672 saved synthetic packets (18 parent/null/reference groups) agree on every independently implemented field and corresponding CONFIRM aggregate. All eight confirmation parent cells and their nulls are included. CMm5 was not independently rebuilt, so this is not a passed cross-observer or an OBSERVER_BUG finding.',
'- Stage1b: **NOT_RUN**; no fresh2048/cell generator comparison, no p values, no REBUILD_DISAGREES claim.',
'- Stage2: **partial diagnostics only**.64/64 distinct keys per machine round-trip65,728 characters each; zero doubles. Four actual primitive mutations reach the same fail-closed finalizer as FAILED_CONTROL. REAL512/machine and the full-card integrated controls are NOT_RUN; the diagnostic catches do not grant stage2 credit.',
'- Stage3: two eligible public books acquired and pinned; language priors and exact lower-floor reach-power scenarios recorded. No independent885-table source forecast or256/cell pilot ran. No sample cuts were invoked.',
'- Stage4: **NOT_RUN**, gated by stage1; the3-hour/60-machine-minute limits did not cause the omission.','',
'## Fresh graded cells: no denominators invented','',
'Every requested fresh cell has n=0. Joint, its95% interval, realized floor, paired null and p are all **N/A**, never zero-hit results. The same applies to MAPW, LATE5, CMm5, JOINT51, S2, deep bins, first failures, language effects and gap2–12 spectra.','',
'|Book|Cell|Planned n|Completed n|Joint / floor;95% interval; null;p|',
'|---|---|---:|---:|---|']
for name,c in cells.items():lines.append(f"|{name.split('/')[0]}|{name.split('/')[1]}|{c['planned_n']}|0|N/A; NOT_RUN|")
lines+=['','DRF_I onU1 was not run, so power to separate the failing drift law from the header law is unestablished. No UNPOWERED or efficacy label can be assigned.','',
'## Saved894 cohort recount, retrospective only','',
'These values are **the existing894 packets**, independently remeasured; they are not fresh899 validation. [CROSS_OBSERVER](../results/record_window_redteam_20261102/CROSS_OBSERVER.json) gives row-field and CONFIRM aggregate comparisons. [SAVED_DIAGNOSTICS](../results/record_window_redteam_20261102/SAVED_DIAGNOSTICS.json) includes every S2/raw-bin median, deep-bin mean versus budget, first-failure table, language split and gap2–12 spectrum. The CMm5 count is deliberately absent.','',
'|894 cohort/cell|n|MAPW|LATE5|JOINT51|Joint; exact95%|Own floor|Null joint|Paired p|',
'|---|---:|---:|---:|---:|---|---:|---:|---:|']
for name,c in retro.items():
 ev=c['events'];lo,hi=c['joint_interval95'];nul='N/A' if c['null_joint'] is None else str(c['null_joint']);pv='N/A' if c['paired_p'] is None else f"{c['paired_p']:.6g}";fv='N/A (reference)' if c['floor'] is None else f"{100*c['floor']:.3f}%"
 lines.append(f"|{name}|{c['n']}|{ev['MAPW']}|{ev['LATE5']}|{ev['JOINT51']}|{ev['joint_map_late']} ({100*lo:.3f}–{100*hi:.3f}%)|{fv}|{nul}|{pv}|")
lines+=['','The original untouched HDR_I joint22/1024 remains above its2% point floor. This recount finds no primary-statistic reason to undo894; it also supplies no new-book replication. Its exact95% interval includes values below the floor.','',
'## Books and Finnish scope','',
'The local Kalevala5186/7000 files are exposed study books. Newton is the specified reused894 untouched book,1267bytes, SHA256c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19. U2 is [William Morris, The Story of the Glittering Plain, PG2565](https://www.gutenberg.org/ebooks/2565),270,042bytes; U3 is [Hanna Ongelin, Ennen ja nykyään1, PG15988](https://www.gutenberg.org/ebooks/15988),299,105bytes. Both downloaded without login. [BOOKS](../results/record_window_redteam_20261102/BOOKS.json) records exact URLs/hashes and the explicit3,189-file targeted committed metadata/notes exposure check. There were no recorded candidate title/ID/author matches; this does not certify unrecorded historical runs. No untouched packet was encrypted.','',
'894 per-language joint priors: HDR_I English46/1024 (4.492%), Finnish10/1024 (0.977%); HDR_K English32/1024 (3.125%), Finnish20/1024 (1.953%). Both Finnish priors are below the minimum2% floor, so U3 would be report-only. [FORECAST](../results/record_window_redteam_20261102/FORECAST.json) records exact reach powers at that lower floor, explicitly without claiming realized per-book MAPW floors, paired-null power, or an885-depth transfer.','',
'**Finnish scope:894’s credit is not tested on untouched Finnish here; it is neither confirmed nor refuted in Finnish.** The891 factory red-team remains pending. Heavy repetition0/Unknown0;894’s existing credit is neither removed nor independently endorsed.','',
'## Exposure, limits and delivery','',
'All widths/windows, supplied framing/frontiers, MAPW/LATE5/CMm5/JOINT51 definitions, budgets/floors, source-factory selection and REAL comparators remain Eye-exposed. During post-initial-freeze prose discovery, the committed step747 INPUT metadata with Eye-derived equality coordinates was also opened; this extra exposure is disclosed in PROSE_SUPPLEMENT. It was never used by a new source generator or observer. No raw Eye ciphertext, private fixture, historical plaintext answer or Eye-key fit was read, hashed or attempted.','',
'No game/saves/Steam/login, package installation, contact/external research post, unrelated-process intervention, persistent settings or power/event logs. All new files/temp/cache are local to this task. Read-only other-clone data were pinned public books/vendor modules. The owner98% plus proven-equivalence recovery gate is unchanged and unused. Shared ledgers, README, AGENTS and maps were untouched.','',
 f"Conservative numerical/machine accounting **{machine:.3f}seconds ({machine/60:.3f}minutes)**, including full recount wall time, all book/network preparation, the vendor-key elapsed upper bound,60seconds preparation/compiler reserve and finish calculations, without overlap discounts. Awake at close **{main['awake_seconds_at_close']:.1f}seconds**, below10800. CLOCK.jsonl contains before/checkpoint records for executed and gated stages. Bulk is ignored with a SHA256/size manifest; see REPRODUCE.md.",'',
'NEXT: Supply a complete prose-only CMm5 algebra and named-map exception contract, then rerun the frozen899 rebuild and its original fresh-book allocations before changing894’s credit.']
(P.parent.parent/'notes/RECORD_WINDOW_REDTEAM_20261102.md').write_text('\n'.join(lines)+'\n')
pending='''|2026-11-02 / Tier1 / step899 record-window red-team|Independent prose-only rebuild of894 RW_HEADER, enlarged Newton and fresh EN/FI transport.|**BUILD_BLOCKED**: full CMm5 algebra/named-map exception contract absent from prose; original code access gated until full observer and generator agreement. Partial recount28,672 saved packets: zero implemented-field or CONFIRM-count differences;128 distinct key roundtrips pass. Fresh study, REAL controls, pilot, main and drift NOT_RUN; no weight change;891 factory red-team remains pending.|[Report](../RECORD_WINDOW_REDTEAM_20261102.md)|

The saved primary map/late counts reproduce exactly, including894’s Newton header22/1024 above its2% floor, but this is a recount of old packets. Two unused public books were pinned; no fresh-book/Finnish result exists, and a complete prose-only card contract is required before the requested red-team can grade894’s credit.
'''
(P.parent.parent/'notes/pending/step899_IDEAS_ROWS.md').write_text(pending)
clock('REPORT_CHECKPOINT',label=main['label'],machine_seconds_conservative=machine)
print(json.dumps({'label':main['label'],'packets_recounted':a['packets'],'comparison_disagreements':a['disagreements'],'machine_seconds':machine,'awake_seconds':main['awake_seconds_at_close']},indent=2))
