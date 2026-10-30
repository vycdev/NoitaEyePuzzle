#!/usr/bin/env python3
"""Supplementary per-body and body-pair counts from the sealed output."""
import itertools,json
import study
R=study.R;G=study.G
assert (R/'OUTPUT_SEAL.json').exists()
rows=json.loads((G/'main_output.json').read_text());out={};arms=('00','01','10','11');contrasts=list(itertools.combinations(arms,2))
def blank():return {'by_body':[0]*9,'by_pair':{f'{i}-{j}':0 for i in range(9) for j in range(i+1,9)}}
def add(cell,z):
 i,j=z[:2];cell['by_body'][i]+=1;cell['by_body'][j]+=1;cell['by_pair'][f'{i}-{j}']+=1
for r in rows:
 bucket=f"{r['language']}/{r['arm']}/{'null' if r['control'] else 'original'}";d=out.setdefault(bucket,{'records':0,'arms':{a:blank() for a in arms},'contrasts':{a+'-'+b:{'removed':blank(),'added':blank()} for a,b in contrasts}});d['records']+=1
 for arm,spans in r['sets'].items():
  for z in spans:add(d['arms'][arm],z)
 for a,b in contrasts:
  left={json.dumps(z,separators=(',',':')) for z in r['sets'][a]};right={json.dumps(z,separators=(',',':')) for z in r['sets'][b]}
  for z in left-right:add(d['contrasts'][a+'-'+b]['removed'],json.loads(z))
  for z in right-left:add(d['contrasts'][a+'-'+b]['added'],json.loads(z))
study.dump(R/'READER_COUNTS.json',out)
