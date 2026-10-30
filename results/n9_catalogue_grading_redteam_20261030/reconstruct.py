#!/usr/bin/env python3
import hashlib,json,math,itertools,datetime
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parent
root=Path(__file__).resolve().parents[2]
lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def canon(a):
 d={};return tuple(d.setdefault(v,len(d)) for v in a)
def dist(a,b): return min(sum(x!=p[y] for x,y in zip(a,b)) for p in itertools.permutations(range(3)))
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def checkpoint(s):
 with (R/'generated/checkpoints.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
checkpoint('begin_reconstruction')
eq=read(root/'results/language_prior_n9_calibration_fast_20261030/EQUALITY.json')
raw=read(root/'results/language_prior_n9_calibration_fast_20261030/INDEPENDENT_RAW_GRADING.json')
stems=[r['stem'] for r in eq['rows'] if not r['stem'].startswith('oracle')]
expected=raw['historical_rows']+[r for r in raw['rows'] if r['reason']=='material_tie']
assert len(stems)==16 and len(expected)==60
# Construct path allowlist entirely from the frozen receipts before opening bulk files.
allowed=[]
for r in expected:
 d='language_prior_n9_calibration_20261030' if r['stem'].startswith('547') else 'language_prior_n9_calibration_fast_20261030'
 for sub in ['solver/'+r['stem']+'.output.json','evaluator/'+r['stem']+'.answer.json']:
  allowed.append((d,'generated/'+sub))
for stem in stems:
 for suffix in ['native','input.json','catalogue.json','tsv']:
  allowed.append(('language_prior_n9_calibration_20261030','generated/solver/'+stem+'.'+suffix))
for stem in [r['stem'] for r in eq['rows'] if r['stem'].startswith('oracle')]:
 for suffix in ['native','input.json','catalogue.json','tsv']:
  allowed.append(('language_prior_n9_calibration_20261030','generated/solver/'+stem+'.'+suffix))
allowed += [('language_prior_n9_calibration_fast_20261030','generated/language_model.json')]
allowed=sorted(set(allowed)); manifests={}
for d in set(x[0] for x in allowed):manifests[d]={f['path']:f for f in read(root/'results'/d/'GENERATED_MANIFEST.json')['files']}
pins=[]
for d,p in allowed:
 assert p in manifests[d],(d,p)
 m=manifests[d][p];f=lane/d/p
 assert f.stat().st_size==m['bytes'] and sha(f)==m['sha256'],str(f)
 pins.append({'directory':d,**m})
save(R/'INPUT_MANIFEST.json',{'allowed':pins,'catalogues':stems,'oracle_packets':[r['stem'] for r in eq['rows'] if r['stem'].startswith('oracle')],'pooled_identities':[r['stem'] for r in expected]})
checkpoint('inputs_pinned')
rows=[]
for e in expected:
 stem=e['stem'];d='language_prior_n9_calibration_20261030' if stem.startswith('547') else 'language_prior_n9_calibration_fast_20261030';base=lane/d/'generated'
 o=read(base/'solver'/f'{stem}.output.json'); a=read(base/'evaluator'/f'{stem}.answer.json'); truth=canon(sum(a['plaintext'],[]))
 rs=o['rows']; assert len(rs)==o['classes'] and not o['stats']['capped']
 classes={canon(r['plaintext']):r for r in rs};assert len(classes)==len(rs)
 mx=max(Fraction(r['A_weight']) for r in rs); tie=sorted(k for k,r in classes.items() if Fraction(r['A_weight'])==mx and mx>0)
 assert truth in tie and any(50*dist(truth,k)>125 for k in tie)
 finite=[(r['B2_log2'],k) for k,r in classes.items() if r['B2_log2'] is not None];best=max(v for v,k in finite);winner=min(k for v,k in finite if v==best)
 z=math.fsum(2**(v-best) for v,k in finite);posterior={k:2**(v-best)/z for v,k in finite}
 asum=sum(Fraction(r['A_weight']) for r in rs);ap=mx/asum
 margin=classes[truth]['B2_log2']-max(classes[k]['B2_log2'] for k in tie if k!=truth)
 gain=math.log2(posterior[truth]/float(ap))
 result={'stem':stem,'width':len(tie),'win':winner==truth,'margin_bits':margin,'posterior_gain_bits':gain,'global_winner_in_A_tie':winner in tie}
 assert result['width']==e['width'] and result['win']==e['win'] and abs(margin-e['margin_bits'])<1e-10 and abs(gain-e['posterior_gain_bits'])<1e-10,(stem,result,e)
 rows.append(result)
q=[Fraction(1)]
for r in rows:
 p=Fraction(1,r['width']);q=[(q[i] if i<len(q) else 0)*(1-p)+(q[i-1] if i else 0)*p for i in range(len(q)+1)]
wins=sum(r['win'] for r in rows);chance=sum(Fraction(1,r['width']) for r in rows);tail=sum(q[wins:]);assert wins==40 and chance==Fraction(88,3)
physical=[]
for stem in stems:
 base=lane/'language_prior_n9_calibration_20261030/generated/solver'; packet=read(base/f'{stem}.input.json');cat=read(base/f'{stem}.catalogue.json'); count=0
 for row in cat['classes']:
  k=row['key'];pt=row['plaintext'];i=0;out=[]
  for cipher in packet['ciphertext']:
   deck=k['deck'][:]; c=[]
   for _ in cipher:
    a=pt[i];i+=1;c.append(deck[k['read'][a]]);deck=[deck[j] for j in k['actions'][a]]
   out.append(c)
  assert out==packet['ciphertext'] and i==len(pt),(stem,count)
  count+=1
 physical.append({'stem':stem,'representatives':count})
result={'status':'partial_reconstruction_pass','rows':rows,'wins':wins,'widths':{str(w):sum(r['width']==w for r in rows) for w in [2,3]},'chance':str(chance),'inclusive_tail':str(tail),'physical':physical,'scope':'Saved A weights and B2 log scores used as inputs; no independent rescoring or enumeration.'}
save(R/'GRADING_RECONSTRUCTION.json',result);checkpoint('grading_and_physical_finished')
print(json.dumps({k:result[k] for k in ['wins','widths','chance','inclusive_tail','physical']}))
