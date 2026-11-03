"""Independent final replay of saved reduced-control returned keys only."""
from naming951_common import *
from naming951_model import physical

def encode(pt,w,h,rule):
 canonical,depth=physical(27,rule,pt,w+[1,0]);return [[h[x]for x in b]for b in canonical]
def main():
 keys=0;chars=0;rows=[]
 for rule in RULES:
  p=read(G/f'reduced/{rule}.json');got=p['result'];w=got['word'];q=got['q'];route=[v for j in sorted(range(6),key=lambda j:(w[j],j))for v in range(j,83,6)];h=[-1]*83
  for c,site in enumerate(q):h[route[site]]=c
  assert encode(got['plaintext'],w,h,rule)==p['ciphertext'];keys+=1;chars+=1027
  for family in FAMILIES:
   p=read(G/f'exactness/{rule}_{family}.json');nk=0
   for packet in p['results']:
    h=packet['map']
    for hit in packet['engine']['hits']:
     assert encode(hit['plaintext'],hit['word'],h,rule)==p['ciphertext'];keys+=1;nk+=1;chars+=1027
   rows.append(dict(rule=rule,family=family,returned_keys=nk))
 write(R/'CONTROL_RECOUNT.json',dict(label='PASS',returned_control_keys=keys,reencrypted_characters=chars,rows=rows,independent_python_deck_pulls=True,scope='All saved solver keys in reduced arbitrary-naming and fixed-family controls. Faults deliberately produce invalid outputs and are not claimed legal keys.'))
if __name__=='__main__':stage('stage5_independent_control_recount',main)
