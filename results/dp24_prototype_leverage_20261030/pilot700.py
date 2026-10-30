import json,time,subprocess,datetime
from pathlib import Path
from instrument700 import lag,decide,structure
from physical700 import verify_original,verify_null
from consumer700 import report,markdown
P=Path('results/dp24_prototype_leverage_20261030');G=P/'generated'; B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/generated')
start=time.monotonic(); rows=json.loads((B/'main_rows.json').read_text()); archived={(r['trial'],r['id']):r for r in rows}
packets=[json.loads(x) for x in (B/'main.jsonl').open()]; groups={}
for q in packets:groups.setdefault(q['trial'],{})[q['id']]=q
pick=[]
for lang in ('en','fi'):
 for rep in range(4):
  candidates=[(t,v['DP24']) for t,v in sorted(groups.items()) if v['DP24']['language']==lang and v['DP24']['replica']==rep]
  first=candidates[0];second=next((x for x in candidates[1:] if x[1]['book']['id']!=first[1]['book']['id']),candidates[1]);pick += [first[0],second[0]]
assert len(set(pick))==16
sample=[groups[t][role] for t in pick for role in ('DICE24','DP24','DP24_NULL','K0')];(G/'pilot_input.json').write_text(json.dumps([{'S':q['S']} for q in sample],separators=(',',':')))
subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1','results/dice_parity_lock_20261030/discover646.cjs',str(G/'pilot_input.json'),str(G/'pilot_discovery.json')],check=True)
discovered=json.loads((G/'pilot_discovery.json').read_text());compact=[];counts={'physical_originals':0,'physical_chars':0,'nulls':0}
for q,d in zip(sample,discovered):
 r=archived[q['trial'],q['id']];assert d['H']==q['H']
 if q['id']=='DP24_NULL':verify_null(groups[q['trial']]['DP24'],q);counts['nulls']+=1
 else:counts['physical_chars']+=verify_original(q);counts['physical_originals']+=1
 L=lag(q['S']);v=structure(q['S'],d['H']);decision=decide(v,L)
 assert L['hits']==r['raw_hits'] and L['opportunities']==r['raw_opportunities'] and L['S2']==r['S2']
 for k in ('passages','extras','noncommuting','triangle_agreements','triangle_failures','max_offsets'):assert v[k]==r[k],(q['trial'],q['id'],k,v[k],r[k])
 assert (v['closures']>=69 and v['closure_status']!='UNKNOWN')==(r['closures']>=69 and r['closure_status']!='UNKNOWN')
 assert all(decision[k]==r[k] for k in decision)
 compact.append({'trial':q['trial'],'role':q['id'],'lag':L,'structure':v,'decisions':decision})
elapsed=time.monotonic()-start
out={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'trials':pick,'books':sorted({q['book']['id'] for q in sample}), 'seconds':elapsed,'packets':len(sample),**counts,'checks':'physical, independent discovery, structure floor certificates and lag/J5/C5','closure_comparison':'floor certificate'}
(P/'PILOT.json').write_text(json.dumps(out,indent=2)+'\n');(G/'pilot_recount.json').write_text(json.dumps(compact,separators=(',',':'))+'\n');print(json.dumps(out))
