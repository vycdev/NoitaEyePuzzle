"""Descriptive aggregation; no selection, p-values or promotion rule."""
import collections,json,math,statistics,sys
from pathlib import Path

def dist(xs):
 a=sorted(x for x in xs if x is not None);n=len(a)
 return {'n':n,'missing':len(xs)-n,'mean':statistics.mean(a) if n else None,'median':statistics.median(a) if n else None,'interval':[a[math.ceil(.025*n)-1],a[math.ceil(.975*n)-1]] if n else None}
def summarize(rows):
 index={(r['trial'],r['model'],r['control']):r for r in rows};assert len(index)==len(rows)
 groups=sorted({r['trial'] for r in rows});out={'packets':len(rows),'groups':len(groups),'tables':{},'paired_E8':{}}
 for lang in ('all','en','fi'):
  for model in ('TB3','AC3','DC3'):
   for ctl in (False,True):
    a=[r for r in rows if r['model']==model and r['control']==ctl and (lang=='all' or r['language']==lang)]
    key=f'{lang}/{model}/{int(ctl)}';floor={}
    for name in ('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'):
     vals=[x['structure']['hits'][name] for x in a];floor[name]={'hits':sum(v is True for v in vals),'unknown':sum(v is None for v in vals),'total':len(vals)}
    out['tables'][key]={'scalars':{field:dist([x['scalars'][field] for x in a]) for field in ('b','C6','S2','early','opportunities','early_opportunities','E8')},'floors':floor,'triangle_vetoes':sum(x['structure']['triangle_failures']>0 for x in a)}
  for model in ('AC3','DC3'):
   for ctl in (False,True):
    values=[]
    for t in groups:
     x=index[t,model,ctl];ref=index[t,'TB3',ctl]
     if lang!='all' and x['language']!=lang:continue
     a=x['scalars']['E8'];b=ref['scalars']['E8'];values.append(None if a is None or b is None else b-a)
    good=[x for x in values if x is not None];d=dist(values);d.update(positive=sum(x>1e-12 for x in good),negative=sum(x< -1e-12 for x in good),ties=sum(abs(x)<=1e-12 for x in good));out['paired_E8'][f'{lang}/{model}/{int(ctl)}']=d
 return out
if __name__=='__main__':
 d=Path(sys.argv[1]);rows=[json.loads(x) for x in (d/'scores.jsonl').read_text().splitlines()];(d/'summary.json').write_text(json.dumps(summarize(rows),indent=2)+'\n');print('aggregated',len(rows))
