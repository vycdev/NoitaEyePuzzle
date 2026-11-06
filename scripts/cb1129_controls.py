"""Fresh exact finite puzzle controls, shuffled reuse and supplied keys."""
from cb1129_runner import *

def exhaustive(m,ct,crib):
 out=set()
 for deck in itertools.permutations(range(m['n'])):
  for h in itertools.product(range(m['K']),repeat=m['A']):
   pt=decode(m,ct,deck,h)
   if pt is not None and all(all(a<0 or a==p for a,p in zip(c,row)) for c,row in zip(crib,pt)):out.add((tuple(inverse(deck)),h))
 return out

def plant(seed,m,lengths):
 rng=random.Random(seed);deck=list(range(m['n']));rng.shuffle(deck);h=[rng.randrange(m['K']) for _ in range(m['A'])];pt=[[rng.randrange(m['A']) for _ in range(n)] for n in lengths]
 return dict(seed=seed,model=m,plaintext=pt,ciphertext=encrypt(m,pt,deck,h),naming=deck,h=h)

def controls():
 clock('stage1_controls_before');build();write(R/'CONTROL_FREEZE1129.json',dict(soundness=pin(R/'SOUNDNESS1129.md'),source=pin(ROOT/'scripts/cb1129_native.cpp'),binary=pin(G/'batch'),controller=pin(Path(__file__)),reduced_seeds=list(range(1129110000,1129110012)),supplied_seeds=list(range(1129100000,1129100004)),Eye_reads=0))
 blocks=[];expected={};cases=[]
 for i in range(12):
  m=model(n=5,A=3,m=1,edges=((1,3),));a=plant(1129110000+i,m,[8,9,10]);ct=a['ciphertext'];base=[r[:4] for r in a['plaintext']];wrong=copy.deepcopy(base);wrong[0][0]=(wrong[0][0]+1)%3;cribs=[base,[[] for _ in ct],wrong];jobs=[]
  for j,c in enumerate(cribs):
   label=f'tiny{i}_{j}';expected[label]=exhaustive(m,ct,c);jobs.append(dict(label=label,crib=c,seconds=30,cap=1000000))
  order=jobs[:];random.Random(1129120000+i).shuffle(order);blocks.append((m,ct,jobs+[dict(j,label=j['label']+'_again') for j in order]));cases.append(dict(case=i,seed=a['seed'],model=m,packet=ct,cribs=cribs,expected_counts=[len(expected[j['label']]) for j in jobs]))
 rows,rec=run_blocks(blocks,'controls_reduced')
 for m,ct,jobs in blocks:
  index={r['label']:r for r in rows}
  for j in jobs:
   r=index[j['label']];assert r['status']!='CAPPED';assert expand(m,ct,r)==expected[j['label'].removesuffix('_again')],j['label']
 faults=[dict(kind='same_reset_letter_different_glyph',model=m,packet=[[0],[1]],crib=[[0],[0]]),dict(kind='wrong_crib_same_reset_glyph',model=m,packet=[[0],[0]],crib=[[0],[1]]),dict(kind='reset_bank_pigeonhole',model=m,packet=[[0],[1],[2],[3]],crib=[[],[],[],[]])]
 a=plant(1129130000,m,[12,13,14]);c=copy.deepcopy(a['plaintext']);c[0][4]=(c[0][4]+1)%3;assert not exhaustive(m,a['ciphertext'],c);faults.append(dict(kind='wrong_interior_crib',model=m,packet=a['ciphertext'],crib=c))
 for f in faults:assert not exhaustive(f['model'],f['packet'],f['crib'])
 write(R/'FAULT_PREMISES1129.json',dict(independently_exhausted_before_calls=True,faults=faults));fr,fre=run_blocks([(f['model'],f['packet'],[dict(label=f'fault{i}',crib=f['crib'])]) for i,f in enumerate(faults)],'faults');assert all(r['status']=='EMPTY' for r in fr)
 members=read(R/'MEMBERS1129.json');supplied=[];sb=[]
 for i,seed in enumerate(range(1129100000,1129100004)):
  m=members[random.Random(seed).randrange(40)]['model'];a=plant(seed,m,L);p=G/f'controls/supplied{i}.json';write(p,a);sb.append((m,a['ciphertext'],[dict(label=f'supplied{i}',crib=[r[:n] for r,n in zip(a['plaintext'],SHAPE)],naming=inverse(a['naming']),h=a['h'],seconds=60)]));supplied.append(dict(case=i,fixture=pin(p),seed=seed))
 sr,sre=run_blocks(sb,'supplied');assert all(r['status']=='COMPLETE' and r['complete_key_count']==1 for r in sr)
 write(R/'CONTROLS1129.json',dict(status='PASS',reduced_packets=12,exhaustive_calls=36,shuffled_repeats=36,supplied_key_exact=4,faults_rejected=4,failed_controls=0,reduced=cases,supplied=supplied,receipts=[rec,fre,sre]));clock('stage1_controls_complete',exhaustive=36,shuffled=36,plants=4,faults=4)
if __name__=='__main__':controls()
