"""Independent scalar key replay and frozen A27 v3 report."""
from m103_1187_models import *
from m103_1187_readability import score
from m103_1187_independent import encrypt as independent_encrypt

def certify(name,ct,result):
 out=dict(status=result.get('status'),keys=0,characters=0,readable=False)
 for w in result.get('witnesses',[]) or []:
  if sum(map(len,w['plaintext']))!=1027:continue
  assert independent_encrypt(name,w['key'],w['plaintext'])==ct;out['keys']+=1;out['characters']+=1027;out['readability']=score(w['plaintext']);out['readable']=bool(out['readability']['accepted_v3'])
 return out
