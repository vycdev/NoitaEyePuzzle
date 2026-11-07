"""Complete tiny puzzle answers and independent physical replay controls."""
from rd1155_solver import *
def split(ds,ls):
 out=[];i=0
 for n in ls:out.append(ds[i:i+n]);i+=n
 return out
def tiny(case):
 ls=[[1],[2],[3],[1,1],[1,2],[2,1]][int(case)];H=sum(ls);n=3;A=2;perms=list(itertools.permutations(range(n)));banks=list(itertools.permutations(range(n),A))
 cl=dict(path='FORWARD',rotors=1,stepping='ODOMETER',end='NONE');rng=random.Random(1155000100+int(case));pt=split([rng.randrange(A) for _ in range(H)],ls);B=list(rng.choice(banks));O=list(rng.choice(perms))
 images=[set(),set(),set()];offsets=collections.defaultdict(set)
 for bank in banks:
  for out in perms:
   for w in perms:
    for tail in itertools.product(range(n),repeat=len(ls)-1):
     ds=(0,)+tail;k=dict(bank=list(bank),output=list(out),rotors=[list(w)],initials=[[d] for d in ds],end=list(range(n)),cam=[])
     ct=independent(cl,k,pt,n);assert ct==literal(cl,k,pt,n)
     code=tuple(sum(ct,[]));images[2].add(code)
     if list(bank)==B:
      images[1].add(code)
      if list(out)==O:images[0].add(code);offsets[code].add(ds)
 rows=[]
 for ds in itertools.product(range(n),repeat=H):
  ct=split(list(ds),ls);outs=[k0(ct,pt,B,O,n=n,enumerate_all=True),k1(ct,pt,B,n=n,cap=2),exact(cl,ct,pt=pt,cap=2,n=n,A=A)]
  for rung,(o,image) in enumerate(zip(outs,images)):
   assert o['status']!='UNKNOWN',(case,ds,rung,o)
   assert (o['status']=='SAT')==(ds in image),(case,ds,rung,o)
   if o['status']=='SAT':assert independent(cl,o['key'],o['plaintext'],n)==ct
  assert {tuple(x) for x in outs[0]['offset_solutions']}==offsets[ds]
  rows.append(dict(ciphertext=ct,statuses=[o['status'] for o in outs]))
 write(G/f'outputs/tiny_{case}.json',dict(status='PASS',lengths=ls,plaintext=pt,bank=B,output=O,ciphertext_cases=n**H,expected_SAT=list(map(len,images)),rows=rows,exhaustive_offset_answers=True))
def faults():
 cl=dict(path='FORWARD',rotors=1,stepping='ODOMETER',end='NONE');n=3
 key=dict(bank=[0,1],output=[0,1,2],rotors=[[0,2,1]],initials=[[0]],end=[0,1,2],cam=[]);pt=[[0,0,0]];ct=independent(cl,key,pt,n)
 assert ct==[[0,1,2]]
 disabled_images=set()
 for w in itertools.permutations(range(n)):
  k=key|dict(rotors=[list(w)]);disabled_images.add(tuple(literal(cl,k,pt,n,'disabled_stepping')[0]))
 assert tuple(ct[0]) not in disabled_images
 assert literal(cl,key,pt,n,'omit_exit_shift')!=ct
 # Fault2: change a repeated-domain equality in a supplied-B/O packet.
 bad=[[0,0,1]];o=k0(bad,pt,key['bank'],key['output'],n=n);assert o['status']=='UNSAT'
 good=k0(ct,pt,key['bank'],key['output'],n=n);assert good['status']=='SAT'
 write(R/'FAULTS1155.json',dict(status='PASS',fault1='Omitting physical exit shift differs from the independent contact-list circuit on this supplied key.',fault2='Corrupting the final output to1 requires W[0]=0 and W[2]=0, violating wiring bijectivity under supplied B/O.',bad_packet=bad,bad_status=o['status'],good_packet=ct,good_status=good['status'],disabled_stepping_mutant=dict(status='REJECTS_VALID_PACKET',complete_wiring_images=[list(x) for x in sorted(disabled_images)],valid_ciphertext=ct),qualification='Tiny exact faults validate the implementation, not an Eye exclusion.'))
def fullkey(cid):
 cl=next(c for c in classes() if c['id']==cid);rng=random.Random(1155000200+classes().index(cl));key=draw_key(cl,1155000300+classes().index(cl));pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=independent(cl,key,pt);assert literal(cl,key,pt)==ct
 o=exact(cl,ct,pt=pt,fixed_key=key,cap=40);assert o['status']=='SAT',o
 write(G/f'outputs/fullkey_{cid}.json',dict(status='PASS',class_id=cid,characters=1027,output=o,ciphertext=ct,plaintext=pt,planted_key=key))
def run():
 from rd1155_admin import before,bounded
 before('stage1_validation')
 rows=[]
 for i in range(6):
  if not (G/f'outputs/tiny_{i}.json').exists():
   c=bounded('rd1155_controls.py',['tiny',str(i)]);assert c['status']=='DONE',c
  assert read(G/f'outputs/tiny_{i}.json')['status']=='PASS';rows.append(pin(G/f'outputs/tiny_{i}.json'))
 c=bounded('rd1155_controls.py',['faults']);assert c['status']=='DONE',c
 fs=[]
 for cl in classes():
  c=bounded('rd1155_controls.py',['fullkey',cl['id']]);assert c['status']=='DONE',c;fs.append(pin(G/f'outputs/fullkey_{cl["id"]}.json'))
 write(R/'CONTROLS1155.json',dict(status='PASS',complete_reduced_packets=rows,full_size_supplied_key=fs,faults=pin(R/'FAULTS1155.json'),implementation=pin(ROOT/'scripts/rd1155_solver.py'),scope='Six complete3contact known-plaintext image censuses for K0,K1,K2, including all exact offset answers for K0. Independent physical replay on every return. Seven full1027cell supplied-key witnesses cover all cleared classes; they are stronger controls, not unknown-key power.'))
 with (ROOT/'notes/ROTDEC_20261107.md').open('a') as f:f.write('\nStage 1 implements direct offset/wiring propagation for K0, modular difference propagation plus offset enumeration for K1, and an exact one-worker CP-SAT circuit for unknown banks and the other classes. Six complete reduced packet images and their offset answers, proved fault controls and the disabled-stepping mutant are checked, followed by seven full-size supplied-key physical replay controls.\n')
 before('stage1_complete');checkpoint('stage1 exact offset-first decoder and exhaustive physical controls')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
