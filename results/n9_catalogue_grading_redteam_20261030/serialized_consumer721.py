#!/usr/bin/env python3
import collections,datetime,hashlib,json
from fractions import Fraction
from pathlib import Path
R=Path(__file__).resolve().parent;G=R/'generated';base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
def rd(p):return json.loads(p.read_text())
def mapping(path):
 result={}
 for line in path.read_text().splitlines():
  v=line.split('\t');k=(v[1],int(v[0]));assert k not in result;result[k]=int(v[2])
 return result
seals=rd(R/'PILOT_SEAL.json')['outputs'];equal=[]
for row in seals:
 f=G/f"own_{row['stem']}.tsv";assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256'];a=mapping(f);b=mapping(base/'language_prior_n9_calibration_20261030/generated/solver'/f"{row['stem']}.tsv");c=mapping(base/'language_prior_n9_calibration_fast_20261030/generated/equality'/f"{row['stem']}.tsv");equal.append({'stem':row['stem'],'match':a==b==c,'classes':len({key[0] for key in a}),'cells':len(a)})
g=rd(R/'GRADING_RECONSTRUCTION.json');rows=g['rows'];assert len(rows)==60 and len(set(x['stem'] for x in rows))==60 and sum(x['stem'].startswith('547') for x in rows)==8
wins=sum(x['win'] for x in rows);counts=collections.Counter(x['width'] for x in rows);p=[Fraction(1)]
for x in rows:
 w=Fraction(1,x['width']);p=[(p[i] if i<len(p) else 0)*(1-w)+(p[i-1] if i else 0)*w for i in range(len(p)+1)]
chance=sum(Fraction(1,x['width']) for x in rows);tail=sum(p[wins:]);assert wins==40 and counts=={2:56,3:4} and chance==Fraction(88,3) and str(tail)=='7786150010478383/1945555039024054272'
assert all(x['match'] for x in equal)
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'independent_complete_saved_catalogues':1,'oracles':2,'comparisons':equal,'pooled_rows':60,'wins':wins,'widths':dict(counts),'chance':str(chance),'inclusive_tail':str(tail),'scope':'Serialized grading rows are outputs from reconstruct.py; saved A/B2 score inputs are not independently rescored.'}
(R/'SERIALIZED_REBUILD.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
(R/'SERIALIZED_REBUILD.md').write_text(f"Independent saved pilot 1/1, oracles 2/2 exact; pooled grading {wins}/60, widths {counts[2]}/{counts[3]}, chance {chance}, inclusive tail {tail}. Saved A/B2 scores were not independently recomputed.\n")
print(json.dumps(out))
