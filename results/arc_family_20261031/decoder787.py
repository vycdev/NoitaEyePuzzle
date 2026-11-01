"""Inverse label-position decoders. No encoder or pull-deck code imported."""
def decode_observer(cipher,key):
 n=len(key['deck']);A=len(key['read']);d=key['d'];positions=[0]*n
 for site,label in enumerate(key['deck']):positions[label]=site
 inverse=[]
 for permutation in key['actions']+[key['S']]:
  undo=[0]*n
  for dst,src in enumerate(permutation):undo[src]=dst
  inverse.append(undo)
 letter_at={site:j for j,site in enumerate(key['read'])};pending=[None]*d;plain=[]
 for label in cipher:
  rotation=sum(x+1 for x in pending if x is not None)
  site=positions[label];letter=(letter_at[site]-rotation)%A
  plain.append(letter);commit=pending[0]if d else letter;undo=inverse[A if commit is None else commit]
  positions=[undo[p]for p in positions]
  if d:pending=pending[1:]+[letter]
 return plain
def decode_wide(c,k):
 assert k['id']=='Q4_WIDE';return decode_observer(c,k)
def decode_arc(c,k):
 assert k['id']=='I_ARC';return decode_observer(c,k)
def decode_d0(c,k):
 assert k['id']=='Q4_D0'and k['d']==0;return decode_observer(c,k)
