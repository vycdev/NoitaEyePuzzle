"""Regenerate pilot inputs without solving, answers, or changing old receipts."""
from model import *
import hashlib
pins=json.loads(ROOT.joinpath('N11_INPUT_SEALS.json').read_text())['manifest'];p=params(11);checks=[]
for i in range(4):
 ident=142100000+i;packet,answer=plant(p,ident)
 group={'plant':packet};r=rng('null_keys',11,i);ct=[encode(make_key(p,r),[row])[0] for row in answer['plaintext']]
 group['independent_keys']={**packet,'id':str(ident)+'_independent_keys','ciphertext':ct,'returns':observations(ct)}
 null=json.loads(json.dumps(packet));null['id']=str(ident)+'_shuffled';r=rng('null_alignment',11,i)
 opens=[max(lcp(packet['ciphertext'][j],row) for j in range(9) if j!=body) for body,row in enumerate(packet['ciphertext'])]
 for body,row in enumerate(null['ciphertext']):
  at=opens[body]+1;tail=row[at:];d=r.randrange(1,len(tail));row[at:]=tail[d:]+tail[:d]
 null['returns']=observations(null['ciphertext']);group['shuffled']=null
 for pin in [x for x in pins if x['case']==i]:
  raw=(json.dumps(group[pin['kind']],indent=2,sort_keys=True)+'\n').encode();digest=hashlib.sha256(raw).hexdigest();assert digest==pin['sha256']
  dst=ROOT/'generated'/'input_replay'/Path(pin['input']).name;dst.parent.mkdir(exist_ok=True);dst.write_bytes(raw);checks.append({'input':pin['input'],'sha256':digest,'exact':True})
ROOT.joinpath('generated/input_replay/REPLAY.json').write_text(json.dumps({'verdict':'PASS','checks':checks},indent=2)+'\n');print(json.dumps({'verdict':'PASS','exact_regenerated_packets':len(checks)}))
