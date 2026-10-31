print('772_CLOSE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
"""Delivery-only ledger/map/time summaries; no cohort producer or decision changes."""
from base772 import *
def audit():
 clock('delivery_audit_before',delivery=True);cc=list(rows(D/'CLOCK.jsonl'))
 def first(name):return min(c['awake_seconds']for c in cc if c['stage']==name)
 def last(name):return max(c['awake_seconds']for c in cc if c['stage']==name)
 spans=dict(stage0=first('stage0_checkpoint'),stage1=last('stage1_checkpoint')-first('stage1_before'),stage2=last('stage2_checkpoint')-first('stage2_before'),stage3=last('stage3_checkpoint')-first('precohort_final_controls_before'),stage4=last('stage4_checkpoint')-first('stage4_gate_wait_before'),validation=max(last('validation_complete'),last('validation_supplement_checkpoint'))-first('validation_before'))
 limits=dict(stage0=900,stage1=1500,stage2=1200,stage3=900,stage4=6000,validation=1200);unused=sum(max(0,limits[k]-spans[k])for k in['stage0','stage1','stage2','stage3']);borrow=max(0,spans['stage4']-6000);save('STAGE_BUDGET_AUDIT.json',dict(seconds=spans,nominal_limits=limits,unused_earlier_seconds=unused,stage4_borrowed_seconds=borrow,borrow_within_unused=borrow<=unused,wait_included=True,awake_hard_cap=14400,delivery_reserve=1500,frozen_time_shrink=read(D/'MAIN_ALLOCATION.json')['shrink'],stage_limit_cut_cell=bool(read(D/'MAIN_ALLOCATION.json')['shrink'])))
 z=read(D/'MAIN_TABLES.json');f=read(D/'FINAL_LABEL.json');facts=dict(labels=f,primary={},report={},pairs={},fresh_K0_R63=z['comparisons']['K0_W1:R63_W2/all'],stage1=read(D/'TRIM_AUDIT.json')['label'],STARTUP_STALL=len(list(rows(D/'STARTUP_STALLS.jsonl')))if(D/'STARTUP_STALLS.jsonl').exists()else 0)
 for a in PRIMARY+REPORT:
  if a+'/all'not in z['groups']:continue
  g=z['groups'][a+'/all'];facts['primary'if a in PRIMARY else'report'][a]=dict(n=g['n'],median={k:g['scalar'][k]['median']for k in['passages','merged_windows','R','J','M','S2','n5','largest']},events={k:g['events'][k]for k in['RUN5','joint','CM','CM5','CM5F','NOBIN5F']},bin1=g['gates']['bin1'],S2_band=g['gates']['S2_band'])
 for a in['K0_W1','K0_F1','K0_B3','R63_W2','R63_B3_NULL']:facts['pairs'][a]={k:z['comparisons']['R63_B3:'+a+'/all'][k]for k in['CM','CM5','CM5F','NOBIN5F']}
 save('FINAL_FACTS.json',facts);save('RUNTIME.json',dict(python=sys.version,executable=sys.executable,numpy=np.__version__,platform=list(os.uname()),threads=1,worker_partition='main even and odd trial indices; paired within each trial; pooled half EN and FI',frozen_code_unchanged=read(D/'FROZEN_CODE_AUDIT.json')['all_unchanged'],delivery_only_helpers=['close772.py']))
 print(canon(facts),flush=True);checkpoint('delivery_audit')
def map_update():
 p=ROOT/'data/research-map.json';d=json.loads(p.read_text(encoding='utf-8-sig'));n=next(x for x in d['nodes']if x['id']=='fingerprint-catalogue');f=read(D/'FINAL_LABEL.json');z=read(D/'MAIN_TABLES.json');g=z['groups']['R63_B3/all'];e=g['events'];addition=' Step772 delayed-window BACK3: source counts363/111→391/115 confirmed; saved TRIM_NOT (low224/256,high135/256 lose at least2short windows), all532 conflicts behind240further losses start in clocks0–2. Fresh corrected R63 '+str(g['n'])+' blocks, CM/CM5/CM5F='+ '/'.join(str(e[k]['count'])for k in['CM','CM5','CM5F'])+',RUN5='+str(e['RUN5']['count'])+'; '+f['label']+'/'+f['RUN']+'/'+f['COST']+'. Synthetic conditional source comparison only; no readable Eye text, fit, key bits or recovery credit.'
 if 'Step772 delayed-window BACK3:'not in n['observed']:n['observed']+=addition
 evidence=dict(path='notes/DELAY_WINDOW_TEXT_20261031.md',label='Step772: delayed-reader lead-in source correction, frozen controls and paired results')
 if evidence not in n['evidence']:n['evidence'].append(evidence)
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');save('MAP_UPDATE.json',dict(existing_node='fingerprint-catalogue',new_node=False,scoreboard_applied=False,evidence=evidence));checkpoint('delivery_map')
def qualifications():
 p=ROOT/'notes/DELAY_WINDOW_TEXT_20261031.md';text=p.read_text();late=read(D/'LATE_SAVED_COUNTS.json');paragraph='LATE_DESCRIPTIVE: the extra saved-count census independently reproduces all six769 passage/merged/extra-window summaries, the saved K0:R63 discordances763:227,30:18,28:10,1:4, and R63W2 R median'+str(late['R63_W2_R']['median'])+'. These checks were finalized during the gate wait, carry zero decision weight, and change no selected setting. [Late saved census](../results/delay_window_text_20261031/LATE_SAVED_COUNTS.json). Arithmetic qualification: L−h≥24 is the condition for the consistent suffix from first-hold clockh to the window end. A different24-clock prefix can survive accidentally; this does not change the actual detector-based TRIM_NOT label. The single allowed no-value repair retained every pilot row, source and packet byte-for-byte and retained the original frozen pins; the authenticated audit permits only that clock-call repair and its audit adapter. [Repair replay](../results/delay_window_text_20261031/NO_VALUE_FIX1_REPLAY.json).'
 if 'extra saved-count census'not in text:text=text.replace('Unbuilt agent-only ideas, ranked by cheapness times plausibility:',paragraph+'\n\nUnbuilt agent-only ideas, ranked by cheapness times plausibility:')
 a=read(D/'MAIN_ALLOCATION.json')
 if not a['report_n']:text=text.replace('Report-only cells: . All carry zero label/score weight.','Report-only cells R63_B3S, R63_W1_B3, TWIN41_B3 and RECOIL2_B2 are NOT_RUN under the frozen time-only shrink, never measured zero. They carry zero label/score weight.')
 z=read(D/'MAIN_TABLES.json');splits={}
 for lang in['en','fi']:
  splits[lang]={ev:{ref:z['comparisons']['R63_B3:'+ref+'/'+lang][ev]for ref in['K0_W1','K0_F1','K0_B3','R63_B3_NULL']}for ev in['CM5','CM5F']}
 save('LANGUAGE_QUALIFICATION.json',dict(report_only=True,does_not_gate=True,splits=splits));qualification='Language qualification (zero extra gate): '+ '; '.join(lang.upper()+' CM5/CM5F all-four-contrast passes='+str(all(v['p_R']<.01 for v in splits[lang]['CM5'].values()))+'/'+str(all(v['p_R']<.01 for v in splits[lang]['CM5F'].values()))for lang in['en','fi'])+'. [Language splits](../results/delay_window_text_20261031/LANGUAGE_QUALIFICATION.json). The extra independent observer checks every added BACK equality directly from the raw18 committed windows, and independently enumerates exact original/merged cycle counts on16balanced blocks per primary cell. [Independent added ties and exact cycles](../results/delay_window_text_20261031/INDEPENDENT_ADDED_TIES_AND_CYCLES.json).'
 if 'Language qualification (zero extra gate)'not in text:text=text.replace('Unbuilt agent-only ideas, ranked by cheapness times plausibility:',qualification+'\n\nUnbuilt agent-only ideas, ranked by cheapness times plausibility:')
 p.write_text(text);checkpoint('delivery_qualifications')
def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file()or any(x in p.parts for x in['tmp','cache'])or p.suffix=='.log'or p.name.endswith('.watch.json')or p.name=='WORK_STATE.md':continue
  h=hashlib.sha256()
  with p.open('rb')as f:
   for data in iter(lambda:f.read(1048576),b''):h.update(data)
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=h.hexdigest()))
 save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(v['bytes']for v in files),bulk_ignored=True,excluded_volatile=['*.log','*.watch.json','WORK_STATE.md','tmp/','cache/'],scientific_files_sealed_after_validation=True));checkpoint('delivery_manifest')
def ledger_finish():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();first,rest=text.split('\n\n',1);sentences=first.splitlines();assert len(sentences)==5
 sentences[0]='On October31, I tested whether giving the delayed reader three extra matching letters restores repeated groups in simulated messages.'
 sentences[1]='The older counts were confirmed, but the first explanation failed its fixed check because high-copy blocks also lost the short windows.'
 sentences[3]='The conclusions depend on assuming that the published map and return sites mark matching letters.'
 sentences[4]='No readable Eye text appeared, and the next useful test is to explain the remaining missed patterns in the saved simulations.'
 if not read(D/'MAIN_ALLOCATION.json')['report_n']:
  extra='\n'.join('|2026-10-31 /Tier1 /772-'+a+'|Frozen report-only corrected-source cell.|NOT_RUN under the frozen time-only shrink; no empirical zero or weight.|'for a in REPORT)+'\n'
  marker='|2026-10-31 /Tier1 /772-control|'
  if '/772-R63_B3S|'not in rest:rest=rest.replace(marker,extra+marker)
 p.write_text('\n'.join(sentences)+'\n\n'+rest);checkpoint('delivery_ledger_finish')
if __name__=='__main__':globals()[sys.argv[1]]()
