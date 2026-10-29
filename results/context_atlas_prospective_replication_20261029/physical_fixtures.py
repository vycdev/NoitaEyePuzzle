"""Legal-key relabelling and joint reader/action renaming fixtures."""
import copy,json,hashlib
from pathlib import Path
from study import tb,packet
from metrics import scalar
from structures import passages
P=Path(__file__).parent;rows=[json.loads(x) for x in (P/'generated/saved8.jsonl').read_text().splitlines()];result=[]
for q in rows:
 k=q['key'];S=[tb(k,s) for s in q['pt']];assert S==q['S']
 # Relabel deck outputs bijectively; same legal site actions and readers.
 rel=copy.deepcopy(k);rel['deck']=[(x+1)%83 for x in k['deck']];R=[tb(rel,s) for s in q['pt']]
 assert R==[[(v+1)%83 for v in row] for row in S] and all(tb(rel,c,True)==p for c,p in zip(R,q['pt']))
 assert scalar(R)==scalar(S)
 # Joint reader/action naming permutation is legal, retains source but alters physical ciphertext.
 C=packet(q,'TB3',True);assert C['S']!=S and all(tb(C['key'],c,True)==p for c,p in zip(C['S'],q['pt']))
 assert all(x!=y for row in C['S'] for x,y in zip(row,row[1:]))
 result.append({'trial':q['trial'],'output_relabel_preserves_scalar':True,'renamed_legal_key_changes_ciphertext':True,'original_cipher_sha256':hashlib.sha256(json.dumps(S,separators=(',',':')).encode()).hexdigest()})
(P/'PHYSICAL_FIXTURES.json').write_text(json.dumps({'status':'PASS','cases':result},indent=2)+'\n');print('PASS',len(result),'legal-key preserving/breaking cases')
