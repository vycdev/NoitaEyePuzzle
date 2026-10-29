import collections,json,math,statistics
import numpy as np
from study import ROOT,source
from informed import build

def main():
 data=json.loads((ROOT/'generated'/'informed.json').read_text());books=source();maps,models=build(books); base='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_source_prior_margin_20261029/'
 expected=json.load(open(base+'MAPS.json'))['maps']; tables={};diffs={}
 for A in (4,6):
  assert all(maps[l,A]==expected[l][str(A)] for l in ('en','fi'))
  old=np.load(base+f'generated/lm{A}.npz'); m=models[A]
  tables[str(A)]={}
  for i,key in enumerate(('p1','p2','p3')):
   d=np.abs(m[i]-old[key]); ix=np.unravel_index(np.argmax(d),d.shape);tables[str(A)][key]={'max_abs':float(d[ix]),'context_and_token':list(map(int,ix)),'independent':float(m[i][ix]),'historical':float(old[key][ix])};assert d.max()<1e-9
  for l in ('en','fi'):
   changes={c:[json.loads((ROOT/'generated'/'census.json').read_text())['maps'][f'{l}{A}'][c],maps[l,A][c]] for c in maps[l,A] if json.loads((ROOT/'generated'/'census.json').read_text())['maps'][f'{l}{A}'][c]!=maps[l,A][c]};diffs[l+str(A)]=changes
 totals={}
 for A in range(2,9):
  for l in ('all','en','fi'):
   rr=[r for r in data['rows'] if r['A']==A and (l=='all' or r['language']==l)];
   for key in ('named2','named3','anon2','anon3'):
    x=[r[key] for r in rr];totals[f'{A}_{l}_{key}']={'n':len(x),'wins':sum(v>0 for v in x),'ties':sum(v==0 for v in x),'min':min(x),'median':statistics.median(x),'max':max(x)}
 output={'table_comparison':tables,'map_changes':diffs,'descriptive':totals,'heldout':data['heldout']}
 (ROOT/'COMPARISON.json').write_text(json.dumps(output,indent=2)+'\n')
 print(json.dumps({'model_tables':tables,'map_changes':diffs,'heldout_A4_A6':[r for r in data['heldout'] if r['A'] in (4,6)],'all_anon3':{str(A):totals[f'{A}_all_anon3'] for A in range(2,9)}}))
if __name__=='__main__':main()
