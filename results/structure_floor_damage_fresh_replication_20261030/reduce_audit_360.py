"""Independent reduction of reloaded records, with no scorer or editor import."""
import json,collections,statistics,sys
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';qs=[(0,1),(1,10),(1,4),(1,2),(3,4)];keys=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','joint']
def load(path):
 with path.open() as f:return [json.loads(line) for line in f if line.strip()]
def calc(obs):
 groups=collections.defaultdict(list)
 for v in obs:
  quota='/'.join(map(str,v['quota']))
  for g in ('pooled',v['language'],'book:'+str(v['book']['id'])):groups[g,quota].append(v)
 base={v['trial']:v for v in obs if v['quota']==[0,1]};out={}
 def value(v,key):return v['score']['joint'] if key=='joint' else v['score']['hits'][key]
 def stats(x):
  x=sorted(y for y in x if y is not None)
  return dict(n=len(x),min=x[0] if x else None,median=statistics.median(x) if x else None,max=x[-1] if x else None)
 for (g,q),rows in groups.items():
  floors={}
  for k in keys:
   vals=[value(v,k) for v in rows];pairs=[(value(base[v['trial']],k),value(v,k)) for v in rows]
   floors[k]={'hit':sum(x is True for x in vals),'valid':sum(x is not None for x in vals),'unknown':sum(x is None for x in vals),'gain':sum(x is False and y is True for x,y in pairs),'loss':sum(x is True and y is False for x,y in pairs)}
  out.setdefault(g,{})[q]={'n':len(rows),'floors':floors,'selected_fraction':stats([v['selected']/v['M'] if v['M'] else None for v in rows]),'selected_broken_fraction':stats([sum(e['final_broken'] for e in v['log'])/v['selected'] if v['selected'] else None for v in rows]),'original_broken_fraction':stats([len(v['broken_original'])/v['M'] if v['M'] else 0 for v in rows]),'edit_fraction':stats([v['edits']/sum(map(len,v['S'])) for v in rows]),'edits':stats([v['edits'] for v in rows]),'restorations':sum(not e['final_broken'] and e['status'] in ('broken','already_broken') for v in rows for e in v['log']),'unbreakable':sum(e['status']=='UNBREAKABLE' for v in rows for e in v['log']),'new_passages':sum(v['new_passages'] for v in rows),'closure_status':dict(collections.Counter(v['score']['closure_status'] for v in rows))}
 return out
for stage,original in [('pilot','pilot_final'),('main','main')]:
 a=calc(load(G/(original+'_observations.jsonl')));b=calc(load(G/'rebuild'/(stage+'_observations.jsonl')));primary=json.loads((G/(original+'_tables.json')).read_text());assert a==b==primary,stage
(O/'REDUCTION_AUDIT_360.json').write_text(json.dumps({'status':'PASS','independent_implementation':'reduce_audit_360.py; reloaded original and rebuilt individual rows','groups':['pooled','en','fi','each book'],'fields':'all floors, valid/unknown, gains/losses, selected and broken fractions, edit fraction, restorations, unbreakable, new passages, closure statuses','pilot_observations':40,'main_observations':320},indent=2,sort_keys=True)+'\n')
print('independent reduction PASS')
