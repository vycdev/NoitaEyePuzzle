"""Independent physical SWAP_REGISTER83 T1 replay, with no decoder imports.

Build the actual83-card order from32 literal swaps; carry one physical image
per body, rotate at the frozen entrance, and independently construct the
specified deterministic no-double matching on its second cell.
"""
from cw1237_common import *
ENTRANCE=(86,89,92,50,52,54,56,58,60)
def parity_context(state):return sum((state>>j)&1 for j in range(3))%3
def step(state,letter):return ((state*2)+(letter&1))&7
def deck(orientation,local_time):
 cards=list(range(83))
 for turn in range(32):
  left=(13*turn+7*local_time+orientation)%83;right=(turn*turn+3*local_time+11*orientation)%83
  cards[left],cards[right]=cards[right],cards[left]
 return cards

def physical_tables(orientation,body):
 image=list(range(83));tables=[];origin=0
 for cell in range(L[body]):
  if cell in (0,28,36):origin=cell;image=list(range(83))
  order=deck(orientation,cell-origin)
  if cell==ENTRANCE[body]:image=[(v+body+1)%83 for v in image]
  desired=[image[site]for site in order]
  if body<3 and cell==ENTRANCE[body]+1:
   forbidden=[set()for _ in range(83)]
   for state in range(8):
    for letter in range(27):
     previous_card=tables[-1][letter+27*parity_context(state)];following=parity_context(step(state,letter))
     forbidden[previous_card].update(a+27*following for a in range(27))
   assigned={}
   def route(slot,seen):
    for j in range(83):
     card=desired[(slot+j)%83]
     if card in seen or slot in forbidden[card]:continue
     seen.add(card)
     if card not in assigned or route(assigned[card],seen):assigned[card]=slot;return True
    return False
   shift=(1+body)%83
   for j in range(83):assert route((j+shift)%83,set()),'ILLEGAL_PUBLIC_TRANSPORT'
   actual=[None]*83
   for card,slot in assigned.items():actual[slot]=card
   assert sorted(actual)==list(range(83))
   for slot,site in enumerate(order):image[site]=actual[slot]
   desired=actual
  tables.append(desired)
 return tables

def independent_encrypt(key,sigma,plaintext):
 assert type(key)==int and 0<=key<16,'ILLEGAL_ORIENTATION'
 assert len(sigma)==83 and all(type(x)==int for x in sigma)and sorted(sigma)==list(range(83)),'ILLEGAL_NAMING'
 assert list(map(len,plaintext))==L and all(type(a)==int and 0<=a<27 for row in plaintext for a in row),'ILLEGAL_PLAINTEXT'
 ciphertext=[]
 for body,text in enumerate(plaintext):
  tables=physical_tables(key,body);state=0;row=[]
  for cell,letter in enumerate(text):
   if cell in (0,28,36):state=0
   physical=tables[cell][letter+27*parity_context(state)];row.append(sigma[physical]);state=step(state,letter)
  ciphertext.append(row)
 return ciphertext

def verify(o,ct,opening=None):
 assert o['status']=='SAT';assert independent_encrypt(o['key'],o['sigma'],o['plaintext'])==ct,'PHYSICAL_REENCRYPTION_FAILED'
 if opening is not None:assert [''.join(ABC[a]for a in row[:12])for row in o['plaintext']]==opening,'OPENING_FAILED'
 return dict(independent_physical_reencryption=True,legal_complete_key=True,characters=1027,opening_checked=opening is not None)

def gate_checks():
 setup();clock('stage1_independent_gate_replay');lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2');r=ROOT/'results/contgate_1226_20261109';seal=read(r/'GATE_OUTPUT_SEAL1226_SWAP_REGISTER83__V_FREE_TRANSPORT1.json');iseal=read(r/'GATE_INPUT_SEAL1226_SWAP_REGISTER83__V_FREE_TRANSPORT1.json');rows=[];first=None
 for case in range(4):
  tag=f'gate_SWAP_REGISTER83__V_FREE_TRANSPORT1_{case}';op=lane/seal['outputs'][tag]['path'];ip=lane/f'generated/cg1226/inputs/{tag}.json';e=seal['outputs'][tag];assert pin(op)['sha256']==e['sha256']and pin(op)['bytes']==e['bytes'];assert sha(json.dumps(read(ip),sort_keys=True).encode())==next(x['sha256']for x in iseal['inputs']if x['tag']==tag)
  o=read(op);spec=read(ip);rows.append(dict(case=case,output=pin(op),input=pin(ip),**verify(o,spec['ct'])))
  if first is None:first=(o,spec['ct'])
 o,ct=first;faults=[]
 for mode in ('plaintext','naming'):
  bad=json.loads(json.dumps(o))
  if mode=='plaintext':bad['plaintext'][8][-1]=(bad['plaintext'][8][-1]+1)%27
  else:bad['sigma']=bad['sigma'][1:]+bad['sigma'][:1]
  try:verify(bad,ct)
  except AssertionError:faults.append(dict(fault=mode,caught=True))
  else:raise AssertionError('FAULT_NOT_CAUGHT')
 dump('VERIFIER1237',dict(utc=utc(),status='PASS',gate_replays=rows,planted_faults=faults,scientific_decoder_imports=False));print('Verifier PASS:4x1027cells;2/2faults caught',flush=True)
if __name__=='__main__':gate_checks()
