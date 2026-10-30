import sys,json
from pathlib import Path
from fractions import Fraction
D=Path(__file__).resolve().parent;sys.path[:0]=[str(D),str(D/'dependencies')]
import model
from scorer365 import likelihood
p=model.params(7); rows=[]
for tag in range(365000100,365000108):
 packet,answer=model.plant(p,tag);rows.append({'tag':tag,'input_sha256':model.sha(packet),'text_sha256':model.sha(answer['plaintext']),'score':str(likelihood(p,answer['plaintext']))})
(D/'TINY_SEAL.json').write_text(json.dumps(rows,sort_keys=True,indent=2)+'\n')
from source_probability import probability
for row in rows:
 packet,answer=model.plant(p,row['tag']);assert model.sha(packet)==row['input_sha256'] and model.sha(answer['plaintext'])==row['text_sha256']
 assert Fraction(row['score'])==probability(p,answer['plaintext'])
print(json.dumps({'tiny_cases':len(rows),'exact_agreement':len(rows),'length':sum(p['lengths'])}))
