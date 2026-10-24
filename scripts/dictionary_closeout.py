"""Documentation-only aggregation of already retained task receipts; never reads Eye data."""
import json, pathlib, hashlib, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/dictionary_key_sweep_20261023';GEN=OUT/'generated'
def read(p):return json.loads(p.read_bytes())
def write(n,r):(OUT/n).write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
menu=read(OUT/'RUN_MENU.json');configs=read(GEN/'CONFIGS.json');allowed=set(menu['ids']);completed=[];tops=[]
for c in configs:
 if c['id'] not in allowed:continue
 p=GEN/('TOP_'+c['id']+'.json')
 if p.exists():
  r=read(p);completed.append(r['receipt'])
  if c['family']=='keyword_xgak':tops.extend(r['top'])
missing=[c for c in configs if c['id'] in allowed and not (GEN/('TOP_'+c['id']+'.json')).exists()]
partial=[r for r in completed if r['family']=='keyword_xgak']
write('RESULT_keyword_xgak.json',dict(family='keyword_xgak',status='PARTIAL; deadline guard stopped before next configuration',configurations=len(partial),planned_configurations=sum(c['family']=='keyword_xgak' and c['id'] in allowed for c in configs),settings=partial,nominal_key_settings=sum(r['nominal_keys'] for r in partial),supported_key_settings=sum(r['supported_keys'] for r in partial),all_openings_valid_keys=sum(r['all_openings_valid_keys'] for r in partial),unvisited_configurations=[c['id'] for c in missing],gate_credit=0))
(GEN/'FAMILY_TOP_keyword_xgak.json').write_text(json.dumps(sorted(tops,key=lambda r:(-r['score'],r['config'],r['key']))[:200]),encoding='utf8')
alias={'shared_swap82':'shared_swap30','signed_cyclic':'cyclic_gak','columnar_steps':'cyclic_gak','printable_cyclic':'cyclic_gak','game_seeded_cyclic':'cyclic_gak','sparse_faro':'faro_out_hold','printable_insertion':'fixed_insertion','game_seeded_xgak':'keyword_xgak','purho_cyclic_gak':'cyclic_gak','purho_keyword_xgak':'keyword_xgak','purho_hold_out':'faro_out_hold','purho_hold_in':'faro_in_hold','purho_class_redblack':'class_xgak','purho_class_altar':'class_xgak','purho_solitaire_gap':'solitaire83','purho_solitaire_direct':'solitaire83'}
rows=[];allsettings=[]
for p in sorted(OUT.glob('RESULT_*.json')):
 r=read(p);settings=r['settings'];allsettings+=settings;nominal=sum(s['nominal_keys'] for s in settings);supported=sum(s['supported_keys'] for s in settings);seconds=sum(s['seconds'] for s in settings);f=r['family']
 rows.append(dict(family=f,mechanism=alias.get(f,f),configurations=len(settings),nominal_key_settings=nominal,supported_key_settings=supported,all_openings_valid_keys=sum(s['all_openings_valid_keys'] for s in settings),seconds=seconds,nominal_keys_per_second=nominal/seconds if seconds else None,status=r.get('status','COMPLETE'),receipt=p.name))
basegroups=[r for r in rows if r['family'] not in ('two_word_cyclic','noita_literals','crc_recipes')]
cal=[]
for p in sorted(OUT.glob('CALIBRATION_*.json')):
 r=read(p);cal.append(dict(receipt=p.name,family=r['family'],planted_key=r.get('planted_key'),rank=r['rank'],ties=r.get('tied_top_score_keys'),keys=r.get('enumerated_dictionary_keys'),passed=r['passed'],seconds=r.get('seconds')))
write('SWEEP_TOTALS.json',dict(implementation_groups=len(basegroups),mechanisms=len(set(r['mechanism'] for r in basegroups)),group_aliases=alias,primary_distinct_keys=1255247,new_noita_literals=3342,distinct_key_union=1258589,nominal_word_pairs=50000000,actual_packet_passes=len(allsettings),nominal_key_settings=sum(r['nominal_key_settings'] for r in rows),supported_key_settings=sum(r['supported_key_settings'] for r in rows),all_openings_valid_keys=sum(s['all_openings_valid_keys'] for s in allsettings),primary_menu_planned=len(allowed),primary_menu_completed=len(completed),primary_menu_unvisited=[c['id'] for c in missing],per_implementation=rows,calibrations=cal,positive_full_dictionary_controls=sum(r['passed'] for r in cal),failed_full_dictionary_controls=sum(not r['passed'] for r in cal),scope='Settings and key spellings are not deduplicated by numerical key/deck equivalence. Compound keys count ordered pairs, not unique concatenations. Noita and CRC aggregates add recipes, not cipher mechanisms. Passing literal-key controls give no original-key gate credit.'))
write('CLOSEOUT.json',dict(start_utc='2026-10-23T17:50:11Z',declared_research_cap_utc='2026-10-23T21:30:11Z',observed_closeout_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),next_action='Documentation, final already-selected output inspection, checks, commit/push and stop; no new research',timing_limit='Deadline checks were between configurations. D0048 has a 38603.031 second wall receipt spanning an unobserved wall-clock gap; it completed before the next guard rejected further settings. This run did not meet the requested 3-4 hour wall-clock bound. Cause of the gap is not established.',remaining_main_settings=len(missing),arbitrary_unknown_key_fits=0,original_key_gate_credit=0,original_key_gate_changed=False,external_posts=0,external_contacts=0,game_executions=0,steam_logins=0,login_dependent_downloads=0))
print(json.dumps({k:v for k,v in read(OUT/'SWEEP_TOTALS.json').items() if k not in ('per_implementation','calibrations','group_aliases','scope')}))
