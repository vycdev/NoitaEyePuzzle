import json,collections,statistics
from pathlib import Path
P=Path(__file__).resolve().parent
load=lambda n:json.loads((P/n).read_text())
a=load('generated/aggregates.json');pack=load('generated/packet.json'); laws=load('generated/laws.json')
out=[]
for co in (121,141):
 for lang in ('en','fi'):
  ps=[p for p in pack if p['cohort']==co and p['language']==lang];ss=[z for z in a if z['cohort']==co and z['language']==lang]
  out.append(dict(cohort=co,language=lang,packets=len(ps),packet_mean_return=statistics.mean(p['returns']/p['positions'] for p in ps),packet_mean_k=statistics.mean(p['support_sum']/p['positions'] for p in ps),packet_mean_reader_fixed=statistics.mean(p['fixed_reader_fraction_sum']/p['positions'] for p in ps),pooled_positions=sum(z['positions'] for z in ss),pooled_returns=sum(z['returns'] for z in ss),unequal=sum(z['unequal'] for z in ss),unequal_changed=sum(z['unequal_support_changed'] for z in ss)))
rows=[q for p in laws for q in p['pairs']];r={}
for lag in (1,4,8,16,32,64):
 valid=[q for q in rows if len(q['actual'])>=lag];r[str(lag)]={'n':len(valid),'iid_mean':statistics.mean(q['curve'][lag-1] for q in valid),'actual_mean':statistics.mean(q['actual'][lag-1] for q in valid),'shared_path_mean':statistics.mean(q['shared_path'][lag-1] for q in valid),'source_equal_fraction':statistics.mean(q['source_equal'][lag-1] for q in valid),'plateau_mean':statistics.mean(q['plateau'] for q in valid),'iid_abs_error_mean':statistics.mean(abs(q['curve'][lag-1]-q['plateau']) for q in valid),'iid_abs_error_max':max(abs(q['curve'][lag-1]-q['plateau']) for q in valid)}
summary={'strata':out,'laws':r,'law_pairs':len(rows),'orbit_sizes':dict(collections.Counter(str(q['orbits']) for q in rows)),'mean_naive':statistics.mean(q['naive'] for q in rows),'mean_plateau':statistics.mean(q['plateau'] for q in rows),'actual_shared_path_disagreements':sum(sum(a!=b for a,b in zip(q['actual'],q['shared_path'])) for q in rows),'selected_positions':sum(len(q['actual']) for q in rows),'unequal_source_positions':sum(sum(1-v for v in q['source_equal']) for q in rows)}
(P/'TABLES.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
