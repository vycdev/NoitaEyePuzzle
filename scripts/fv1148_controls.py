"""Full-size synthetic decoder controls and independent physical replay."""
from fv1148_screen import *

def main():
 clock('stage2_full_controls_before');rows=[]
 for model in ['QTRIFID125','HILL5','HILL83']:
  for i in range(6):
   k=2+i%2 if model=='HILL5' else 2;st=dict(period=[3,5,7,11,20,0][i],orientation=list(ORIENTATIONS[i]),k=k,mode=MODES[i%2]);seed=1148060000+i;rng=random.Random(seed);key=draw_key(model,seed,st);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encrypt(model,key,pt,st)
   assert independent_encrypt(model,key,pt,st)==ct
   o=qtrifid_solve(ct) if model=='QTRIFID125' else hill_solve(ct,k,5 if model=='HILL5' else 83,cap=60)
   assert o['status']=='SAT',(model,i,o)
   returned=o['candidates'] if model=='QTRIFID125' else [o]
   for w in returned:assert independent_encrypt(model,w['key'],w['plaintext'],w if model=='QTRIFID125' else st)==ct
   p=G/f'controls/full_{model}_{i}.json';write(p,dict(seed=seed,setting=st,key=key,plaintext=pt,ciphertext=ct,solver=o));rows.append(dict(model=model,case=i,seed=seed,k=k if model!='QTRIFID125' else None,status=o['status'],returned_keys=len(returned),reencrypts=True,artifact=pin(p)))
   print('FULL_CONTROL',model,i,len(returned),flush=True)
 # Complete stage1 cells via constructive legal identity Hill members.
 screen=read(R/'FAMILY_SCREEN1148.json')
 for r in screen['rows']:
  if r['model'].startswith('HILL') and 'cells' in r:
   st=dict(k=r['k']);w=identity_opening_witness(r['model'],st,1148070000+r['k']);r['opening_witness_random_key_attempt']=r['opening_witness'];r['opening_witness']=w
   for f in ['OPENING_TREE_AND_MASK','F1100']:r['cells'][f]=dict(status='WITNESS',receipt=w['artifact'])
 write(R/'FAMILY_SCREEN1148.json',screen)
 write(R/'CONTROLS1148.json',dict(status='PASS',reduced=pin(R/'EXHAUSTIVE1148.json'),faults=pin(R/'FAULTS1148.json'),full_size_packets=len(rows),full_size_characters=len(rows)*1027,rows=rows,scope='Fresh controls establish actual full-size unknown-key SAT decoding and every returned-key forward replay. No supplied key is passed to the decoder. This is not an owner gate or a prose-recovery score.'))
 clock('stage2_full_controls_complete',full_packets=len(rows));checkpoint('stage2 full-size unknown-key controls and complete per-fact class witnesses')

if __name__=='__main__':main()
