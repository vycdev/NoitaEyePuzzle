import json,sys,collections,hashlib
from pathlib import Path
P=Path('results/be_grid_long_run_census_20261029');G=P/'generated'/'completion'
def load(path,n):
 lines=path.read_text().splitlines();assert len(lines)==n+1; rows=[json.loads(x) for x in lines];assert rows[-1]['footer']==n;rows=rows[:-1];ids=[tuple(x['identity']) for x in rows];assert len(set(ids))==n;return rows

def final(mode):
 n=56 if mode=='pilot' else 544;a=load(G/(mode+'_census.jsonl'),n);b=load(G/(mode+'_detector.jsonl'),n);assert [x['identity'] for x in a]==[x['identity'] for x in b]
 for x,y in zip(a,b):x['max_offsets']=y['max_offsets'];x['offset_hit']=y['max_offsets']>=4
 groups=collections.defaultdict(list)
 for x in a:
  ident=x['identity'];groups[('T0',) if ident[1]=='T0' else (ident[2],ident[3])].append(x)
 out=[]
 for k,rows in sorted(groups.items(),key=lambda z:str(z[0])):
  row={'cell':k,'n':len(rows),'languages':dict(collections.Counter(x['language'] for x in rows)),'books':dict(collections.Counter(str(x['book']['id']) for x in rows))}
  for field in ('any13','whole13','mask','fixed_mask','fixed_d24','offset_hit'):row[field]=sum(x[field] for x in rows)
  row['eligible_pairs']=sum(len(x['pairs']) for x in rows);row['lag_opportunities']=sum(y['lag_opportunities'] for x in rows for y in x['pairs']);row['mask_opportunities']=sum(y['mask_opportunities'] for x in rows for y in x['pairs']);row['clipped_pairs']=sum(y['censored'] for x in rows for y in x['pairs']);out.append(row)
 (P/('COMPLETION_'+mode.upper()+'_SUMMARY.json')).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':final(sys.argv[1])
