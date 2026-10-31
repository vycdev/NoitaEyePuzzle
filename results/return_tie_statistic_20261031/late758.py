"""Late descriptive reductions only; no science-code or frozen-rule changes."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *
def tables():
 cells=collections.defaultdict(list);support=collections.defaultdict(lambda:dict(n_low=0,at_least73=0,exact73=0,max_events=0))
 for r in stream(G/'saved_rows.jsonl'):
  cells[r['cell']].append(r)
  if r['t']<=.35:
   s=support[r['cell']];s['n_low']+=1;s['at_least73']+=r['events']>=73;s['exact73']+=r['events']==73;s['max_events']=max(s['max_events'],r['events'])
 boxes={}
 for cell,v in cells.items():
  boxes[cell]={}
  for b in('<40','40-54','55-95','>95'):
   for t in('<.35','.35-.60','>.60'):
    z=[r for r in v if countband(r['events'])==b and tieband(r['t'])==t];boxes[cell][b+'/'+t]=dict(n=len(z),cluster_share=qs([r['cluster_share']for r in z]),t=qs([r['t']for r in z]))
 old=load(M/'CLUSTERS.json')['rows'];oldstats={}
 for group,cell in [('prose','661prose/K0/PROSE/wnatural'),('R0','750main/K0/R0/wR0')]:
  ts={r['trial']for r in old if r['group']==group};v=[r for r in cells[cell]if r['trial']in ts];assert len(v)==64;oldstats[group]=summarize(v)
 scores=load(P/'SITE_SCORES.json');obs=[e for e in scores['events']if e['bin']==4 and e['features'][12]];eye_n=len(obs);eye_flag=sum(e['features'][-2]for e in obs);bands=load(P/'ALLOCATION.json')['bands'];bins=collections.defaultdict(list)
 for r in stream(G/'feature_rows.jsonl'):
  sel=[(x,y)for x,y in zip(r['X'],r['y'])if x[9]and x[12]]
  v=dict(uid=r['uid'],n_stratum=len(sel),accidents=sum(not y for x,y in sel),accident_flags=sum(x[-2]for x,y in sel if not y),accident_triples=sum(x[-1]for x,y in sel if not y))
  bins['all_panel'].append(v)
  if inband(r,bands):bins['matched_band'].append(v)
  if inband(r,bands)and r['t']<=.35:bins['matched_low_t'].append(v)
  if len(sel)==eye_n:bins['exact_stratum_size'].append(v)
  if inband(r,bands)and r['t']<=.35 and len(sel)==eye_n:bins['matched_low_t_exact_stratum_size'].append(v)
 conditional={}
 for k in('all_panel','matched_band','matched_low_t','exact_stratum_size','matched_low_t_exact_stratum_size'):
  v=bins[k];den=sum(r['accidents']for r in v);conditional[k]=dict(n=len(v),stratum_event_count=qs([r['n_stratum']for r in v]),accidental_events=den,near_rate=sum(r['accident_flags']for r in v)/den if den else None,triple_rate=sum(r['accident_triples']for r in v)/den if den else None,blocks_at_least_eye_flags=sum(r['accident_flags']>=eye_flag for r in v),eye_flag_count=eye_flag,scope='Selected by existing event count / lag bin / map sides only; descriptive, no gate or p-value')
 return {'BAND_SHARE_BOXES_LATE_DESCRIPTIVE.json':dict(status='LATE_DESCRIPTIVE',cells=boxes),'ORIGINAL64_SPLIT_HALF_LATE_DESCRIPTIVE.json':dict(status='LATE_DESCRIPTIVE',cells=oldstats,limitations='Spearman-Brown sampling ceiling is conditional on unverified parallel-half/independence assumptions. Shared clocks, overlapping map constraints and finite events can violate them; these are not proved upper bounds or crossed-source key reliabilities.'),'SAVED_LOW_T_SUPPORT_LATE_DESCRIPTIVE.json':dict(status='LATE_DESCRIPTIVE',cells=dict(support)),'LEGALITY_COUNT_MATCH_LATE_DESCRIPTIVE.json':dict(status='LATE_DESCRIPTIVE',Eye_existing_feature_reduction=dict(bin=4,map_sides=2,events=eye_n,gap_flags=eye_flag),panels=conditional,interpretation='Single-event accidental near-equality rates are not whole-block rarity. Match stratum opportunities before treating five flagged sites as unusual; no independence p-value is asserted.')}
def markdown(z):
 out=['# Saved cluster share by count and true-tie band','', 'LATE_DESCRIPTIVE; each cell is median cluster share (n). A dash has n=0. SITES rows are report-only and never enter training, calibration or power.','']
 for cell,v in z['cells'].items():
  out += ['## '+cell,'','|Event band|t < .35|.35 <= t <= .60|t > .60|','|---|---|---|---|']
  for b in('<40','40-54','55-95','>95'):
   vals=[]
   for t in('<.35','.35-.60','>.60'):
    a=v[b+'/'+t];m=a['cluster_share']['median'];vals.append((f'{m:.4f}'if m is not None else'—')+f' (n={a["n"]})')
   out.append('|'+b+'|'+'|'.join(vals)+'|')
  out.append('')
 return'\n'.join(out)+'\n'
if __name__=='__main__':
 clock('late_descriptive_before');ts=tables()
 for n,z in ts.items():save(n,z)
 (P/'BAND_SHARE_TABLES.md').write_text(markdown(ts['BAND_SHARE_BOXES_LATE_DESCRIPTIVE.json']))
 d=G/'late_empty_rebuild';d.mkdir(exist_ok=False);again=tables()
 for n,z in again.items():save(n,z,d);assert objsha(load(d/n))==objsha(load(P/n))
 assert markdown(again['BAND_SHARE_BOXES_LATE_DESCRIPTIVE.json'])==(P/'BAND_SHARE_TABLES.md').read_text();save('LATE_DESCRIPTIVE_REBUILD.json',dict(status='PASS',tables=list(ts),canonical_equal=True,all_values_from_frozen_serialized_rows=True));clock('late_descriptive_checkpoint')
