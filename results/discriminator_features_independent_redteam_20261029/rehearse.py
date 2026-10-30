"""Exercise the production finalizer and semantic corruption checks."""
import copy,json
from pathlib import Path
from pipeline import ROOT,NAMES,finalize,aggregate,verify_rows,digest,build
from random import Random
from partial import extract_card
from detector import prefixes
L=(98,102,117,101,136,123,118,119,113)
def fixture(seed):
 r=Random(seed);b=[[r.randrange(83) for _ in range(n)] for n in L]
 b[1][:24]=b[0][:24]
 if b[1][24]==b[0][24]:b[1][24]=(b[1][24]+1)%83
 b[0][35:65]=[i%3 for i in range(30)];b[1][40:70]=[3+i%3 for i in range(30)]
 b[1][32]=b[0][32]
 if b[1][33]==b[0][33]:b[1][33]=(b[1][33]+1)%83
 return b
S=fixture(325000000)
p={'id':'control-0','S':S,'seed':325000000};path=ROOT/'generated'/'rehearsal.jsonl'
result=finalize(path,[p],['control-0']);assert result['status']=='SUCCESS',result
rows=[json.loads(s) for s in path.read_text().splitlines()];truth=[build(p['id'],p['S'],p['seed'])]
assert verify_rows(rows,truth,['control-0']) is None
assert aggregate(path)['views']==10
assert json.loads(path.with_suffix('.report.json').read_text())==result
mutations={}
def check(label,fn):
 r=copy.deepcopy(rows);fn(r)
 for x in r:x['sha256']=digest(x['payload'])
 reason=verify_rows(r,truth,['control-0']);assert reason,(label,'undetected');mutations[label]=reason
check('swapped names',lambda r:r[0]['payload']['names'].__setitem__(slice(0,2),list(reversed(r[0]['payload']['names'][:2]))))
check('dropped feature',lambda r:r[0]['payload']['original']['views'][0]['values'].pop())
def flip(r):
 v=r[0]['payload']['original']['views'][0]['values'];i=NAMES.index('C.R_ratio_defined');v[i]=1-v[i]
check('changed zero indicator',flip)
def move_bin(r):
 hits=r[0]['payload']['original']['views'][0]['sufficient']['P']['lag_hits'];assert hits[7]>0;hits[7]-=1;hits[8]+=1
check('count across bin boundary',move_bin)
check('wrong omitted triple',lambda r:r[0]['payload']['original']['views'][1]['sufficient']['T']['triples'].__setitem__(0,copy.deepcopy(r[0]['payload']['original']['views'][0]['sufficient']['T']['triples'][0])))
check('recomputed cuts after omission',lambda r:r[0]['payload']['original']['cuts'].__setitem__(1,0))
def wrong_mask(r):
 o=r[0]['payload']['original']; H=[w for w in o['windows'] if 0 not in w[:2]]
 wrong,_=extract_card(S,0,(o['cuts'],H)); val=wrong['C.bc']; v=[val.numerator,val.denominator] if hasattr(val,'denominator') else val
 assert v!=o['views'][1]['values'][NAMES.index('C.bc')]
 o['views'][1]['values'][NAMES.index('C.bc')]=v
check('incorrect card mask',wrong_mask)
check('duplicate packet',lambda r:r.append(copy.deepcopy(r[0])))
check('missing packet',lambda r:r.clear())
check('altered value with recomputed hash',lambda r:r[0]['payload']['original']['views'][0]['values'].__setitem__(0,[999,1]))
assert fixture(325000000)==S and fixture(325000001)!=S
assert verify_rows(rows,truth,['control-0'],fixture(325000001)==S)=='seed replay';mutations['broken seed replay']='seed replay'
assert finalize(path,[],['control-0'])['status']=='DISCREPANCY'
assert finalize(path,[],[],cap=True)['status']=='CAPPED'
assert result['undefined_ratios']>0
assert finalize(path,[p],['control-0'])['status']=='SUCCESS'  # Restore success report after negative branches.
receipt={'production_finalizer':result,'aggregate':aggregate(path),'mutation_rejections':mutations,'undefined_route':'reported in successful output','capped_route':'CAPPED','discrepancy_route':'DISCREPANCY','clean_rebuild':'fresh independent build matched after serialized reload'}
(ROOT/'REHEARSAL.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
