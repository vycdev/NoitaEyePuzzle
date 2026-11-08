"""Complete prefix/key-set comparisons for reduced Noita puzzles."""
from ct1195_common import *
defs(ROOT/'scripts/mf1188_controls.py',{'tiny','brute'},globals())
defs(ROOT/'scripts/nf1192_controls.py',{'crib_for','grade'},globals())
defs(ROOT/'scripts/nf1192_audit.py',{'physical_site','physical'},globals())

def prefix_crib(ct,p):
 return [list(p)+[-1]*(len(row)-len(p)) if b<3 else [-1]*len(row) for b,row in enumerate(ct)]

def decode(m,ct,key):
 s,h=key.split('|');sig=list(map(int,s.rstrip(',').split(',')));h=list(map(int,h));return physical(m,ct,sig,h)

def small_tree(m,ct,depth,tag,reverse=False):
 frontier=[()];survivors={};rows=[]
 for k in range(1,depth+1):
  nextf=[]
  for p in frontier:
   for a in sorted(range(m['A']),reverse=reverse):
    q=p+(a,);r=call(dict(model=m,ct=ct,crib=prefix_crib(ct,q),engine='A',enumerate=True),10,f'{tag}_{k}_{"".join(map(str,q))}');o=read(ROOT/r['output']['path']);assert r['status']=='UNSAT','Enumeration must finish, not cap'
    keys=set(o['keysets']);rows.append(dict(prefix=q,key_count=len(keys),output=r['output']))
    if keys:
     nextf.append(q)
     if k==depth:survivors[q]=keys
  frontier=nextf
 return survivors,rows

def main():
 clock('stage1_start');rows=[]
 for i in range(12):
  seed=1195000000+i;m=tiny(seed);m['reset']=5;rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];opening=[rng.randrange(3) for _ in range(3)];pt=[opening+[rng.randrange(3) for _ in range(n-3)] for n in (9,10,11)];ct=encode(m,pt,sig,h);expected={}
  for key in brute(m,ct):
   pp=decode(m,ct,key);q=tuple(pp[0][:3])
   if all(tuple(p[:3])==q for p in pp):expected.setdefault(q,set()).add(key)
  got,rr=small_tree(m,ct,3,f'control{i}');assert got==expected,(i,got,expected)
  rev=None
  if i<2:
   rev,_=small_tree(m,ct,3,f'reverse{i}',True);assert rev==got
  rows.append(dict(case=i,surviving_prefixes=[list(q) for q in sorted(got)],key_count=sum(map(len,got.values())),independent_bruteforce_equal=True,reversed_order_equal=rev==got if rev is not None else None,calls=rr));write(R/'CONTROLS_PROGRESS1195.json',dict(rows=rows))
 # Contradict the true shared first letter in one body. Both the full key
 # enumerator and tree engine must reject this illegal-prefix fault.
 m=tiny(1195000200);ct=[[0],[0],[0]];cr=[[0],[1],[0]];assert not brute(m,ct,cr)
 fault=call(dict(model=m,ct=ct,crib=cr,engine='A'),10,'illegal_true_prefix');assert fault['status']=='UNSAT'
 pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'][0];a=read(ROOT/pp['packet']['answer']['path']);r=call(dict(model=a['model'],ct=a['ciphertext'],crib=crib_for(a['plaintext'],'G12'),engine='A'),60,'true_G12');g=grade(r,a);assert g['correct']==1027
 o=read(ROOT/r['output']['path']);physical(a['model'],a['ciphertext'],o['sigma'],o['h'],o['plaintext'])
 write(R/'CONTROLS1195.json',dict(status='PASS',reduced=12,complete_prefix_and_keysets_equal=True,reverse_controls=2,rows=rows,illegal_prefix_pruned=fault,true_G12=dict(result=r,grade=g,physical_replay=True)))
 clock('stage1_complete');checkpoint('stage1 twelve complete prefix keysets two reversed orders illegal prefix and full G12 replay pass')
if __name__=='__main__':main()
