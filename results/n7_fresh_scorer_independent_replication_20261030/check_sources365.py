import sys,json,itertools
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D),str(D/'dependencies')]
import model
from scorer365 import likelihood
from physical365 import encrypt,decrypt,valid
p=model.params(7);p['lengths']=[n*4 for n in p['lengths']]
packet,answer=model.plant(p,365000008)
text=answer['plaintext'];key=answer['key'];v=likelihood(p,text)
assert v>0 and decrypt(key,packet['ciphertext'])==text and encrypt(key,text)==packet['ciphertext']
for perm in itertools.permutations(range(3)):
 assert likelihood(p,[[perm[x] for x in r] for r in text])==v
bad=[r[:] for r in text];bad[1][0]=(bad[0][0]+1)%3
assert likelihood(p,bad)==0
for field in ('read','deck','S','F'):
 b=json.loads(json.dumps(key));b[field][0]=True;assert not valid(b)
 b=json.loads(json.dumps(key));b[field][0]=7;assert not valid(b)
print(json.dumps({'label_permutations':6,'zero_source':'pass','illegal_key_labels':'rejected','physical_replay':'pass'}))
