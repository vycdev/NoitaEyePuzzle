import json,hashlib,pathlib,datetime
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';root=P.parent.parent
old=json.loads((root/'results/inheritance_dose_curve_20261030/INPUTS.json').read_text());checks={};files={}
def meta(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
for rel,info in old['factory'].items():
 p=G/'factory'/rel;v=meta(p);assert v==info,(rel,v,info);files[rel]=v
for rel,info in old['comparison_to_570_pins'].items():
 v=files[rel]['sha256'];assert v==info['actual'];checks[rel]={'actual':v,'expected':info['expected'],'matches':v==info['expected']}
assert sum(not x['matches'] for x in checks.values())==1 and not checks['scripts/fingerprint_catalogue_20261029.cjs']['matches']
paths=[root/'results/inheritance_dose_curve_20261030'/x for x in ('PROTOCOL.json','INPUTS.json','REPRODUCE.md','generate.cjs','encoders.cjs','study.py')]
paths += [pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated/main')/x for x in ('raw.jsonl','scores.json')]
paths += [pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030')/x for x in ('FREEZE.json','REPRODUCE.md','generate.cjs')]
paths += [pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/encoders.cjs')]
paths += [P/x for x in ('PROTOCOL.json','generate.cjs','encoders.cjs','study.py','pin.py')]
assert meta(P/'encoders.cjs')==meta(paths[-6]), 'LF encoder mismatch'
(P/'INPUTS.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'factory':files,'570_comparisons':checks,'dependencies':{str(p):meta(p) for p in paths},'difference':'One fingerprint module differs solely by 569 loadBooks export, as documented in 569 and 592 reproduction.'},indent=2,sort_keys=True)+'\n')
