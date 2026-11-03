"""Exact sufficient physical-key classes; compress duplicate texts, never prune."""
from dnam961_common import *
from dnam961_layouts import deck,base

def action_class(rule,w):
 if rule=='H2':return tuple(x%12 for x in w)
 if rule=='H3':return tuple(x%(3 if j<3 else 4)for j,x in enumerate(w))
 if rule=='B3':return tuple(x%13 for x in w)
 if rule=='L1':return tuple((x+w[0])%16 for x in w)
 return tuple(w)
def physical_class(rule,name,q,k):
 d=base(k[:6],k[6],k[7])if name=='BASE'else deck(name,k[:6],q,k[6],k[7])
 return tuple(d),action_class(rule,k[:6])
def legal_count(out):return sum(len(h.get('group_keys',[h['key']]))for h in out['hits'])
def verify_groups(out,A,rule,name,ct,ph):
 seen=set();chars=0
 for h in out['hits']:
  k=h['key'];q=h['q'];sig=physical_class(rule,name,q,k)
  for other in h.get('group_keys',[k]):
   assert len(other)==8 and all(0<=x<A for x in other[:6])and 1<=other[6]<83 and 0<=other[7]<83
   assert physical_class(rule,name,q,other)==sig,'BAD_EQUIVALENT_KEY_GROUP'
   full=tuple(q)+tuple(other);assert full not in seen,'DUPLICATE_KEY';seen.add(full)
  assert ph.encrypt(A,rule,h['plaintext'],k,name,q)==ct,'EXACT_REENCRYPTION'
  back,depth=ph.decode(A,rule,ct,k,name,q);assert back==h['plaintext']and depth==L
  chars+=1027
 return dict(keys=len(seen),effect_classes=len(out['hits']),independent_physical_characters=chars,certification='All members have identical independently constructed initial decks and sufficient exact action residues; representative independently decrypts and re-encrypts all nine bodies. Class proof never removes any search branches.')
