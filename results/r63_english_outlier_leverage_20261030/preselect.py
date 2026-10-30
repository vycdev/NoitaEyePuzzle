import json,pathlib,datetime
D=pathlib.Path(__file__).resolve().parent
J=json.load(open('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/jobs.json'));t=list(dict.fromkeys(q['trial'] for q in J if q['id']=='R_6_3'))
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
def choose(n):
 z=[next(x for x in t if x%9==i) for i in range(9)]
 for lang in ('en','fi'):
  while sum(('en' if v%9<3 else 'fi')==lang for v in z)<n//2:z.append(next(v for v in t if v not in z and ('en' if v%9<3 else 'fi')==lang))
 return z
z={'pilot_18_blocks':choose(18),'audit_16_blocks':choose(16),'seed_8_blocks':[v for lang in ('en','fi') for v in [x for x in t if ('en' if x%9<3 else 'fi')==lang][:4]],'selection':'first trial per book then earliest unused to equal language counts; eight seed trials first four per language; no coordinate values used','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
assert len(set(z['pilot_18_blocks']))==18 and len(set(z['audit_16_blocks']))==16 and len(set(z['seed_8_blocks']))==8
(D/'PRESELECTION.json').write_text(json.dumps(z,indent=2)+'\n')
