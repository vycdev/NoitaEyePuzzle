import hashlib,sys,math,json
from pathlib import Path
from source import likelihood
root=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results');target=root/'soft_prior_crib_solver_20261029';p=target/'objective.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='7b6ddf5dd7f4c1df2a9c5efefae937ba4843ec326c31f0213fc7a3c975892730'
sys.path.insert(0,str(target));import objective
params=objective.old.params(7);params['lengths']=[4*x for x in params['lengths']]
prior=objective.SourcePrior(params);here=Path(__file__).parent
classes=json.loads((here/'generated/pilot.json').read_text())['classes'];diff=[]
for text in classes:
 rows=tuple(tuple(int(c) for c in text[i:i+52]) for i in range(0,468,52)); exact,_=likelihood(rows); vector=prior.score_text(rows)
 delta=abs(math.log(exact.numerator)-math.log(exact.denominator)-math.log(6)-vector);diff.append(delta)
 assert delta<1e-9,(delta,vector)
print('pilot positive classes',len(diff),'max log difference',max(diff))
