"""Complete reduced answer sets and physical witness checks before timing."""
from mo1003_common import *
from mo1003_physical_cl import encrypt,decode
from mo1003_physical_a30 import replay as replay30,encrypt as encrypt30

def signature(rows):return {(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in rows}
def tied(h,pairs):return all(h['text'][b][s:s+n]==h['text'][c][t:t+n]for b,s,c,t,n in pairs)
def extra(anchor,start,n,pairs):return [anchor,start,start+n,len(pairs),*[x for p in pairs for x in p]]
def verify(rows,p,model='CL',pairs=()):
 count=0
 for h in rows:
  if model=='CL':assert encrypt(h['text'],h['w'],h['q'],p['N'],p['A'])==p['ct']
  else:replay30(model,h['w'],h['q'],h['text'],p['ct'],p['A'])
  assert all(t[:len(c)]==c for t,c in zip(h['text'],p['crib']))
  assert tied(h,pairs)
  count+=sum(map(len,h['text']))
 return count
def main():
 clock('stage2_controls_begin');tiny=[];characters=0;witnesses=0;faults=[]
 for i in range(12):
  rng=random.Random(1003020000+i);N=7;A=2;w=[rng.randrange(A)for _ in range(4)];q=list(range(N));rng.shuffle(q)
  pt=[[rng.randrange(A)for _ in range(n)]for n in [8,9,10]];pt[1][3:6]=pt[0][2:5];pairs=[[0,2,1,3,3]]
  ct=encrypt(pt,w,q,N,A)
  p=dict(N=N,A=A,ct=ct,crib=[r[:i%4]for r in pt],domains=[list(range(A))for _ in range(4)],fixed=[-1]*N,cap=30,limit=1000000,enum=1)
  ref,rs=call(f'c3_control{i}_reference',p,G/'reference');assert rs['exhaustive']
  free,fs=call(f'c3_control{i}_middle_free',p,G/'engine','-',extra=extra(0,2,3,[]));assert fs['exhaustive']and signature(free)==signature(ref)
  bound,bs=call(f'c3_control{i}_middle_tied',p,G/'engine','-',extra=extra(0,2,3,pairs));expected=[h for h in ref if tied(h,pairs)]
  assert bs['exhaustive']and signature(bound)==signature(expected)
  for rows in [ref,free,bound]:characters+=verify(rows,p);witnesses+=len(rows)
  tiny.append(dict(case=i,nominal_keys=16*math.factorial(7),reference=len(ref),unconditioned_middle=len(free),copy_conditioned=len(bound),all_unconditioned_and_filtered_sets_agree=True,set_sha256=hashlib.sha256(repr(sorted(signature(bound))).encode()).hexdigest()))
  if i==0:
   assert bound
   drop=bound[0]['w'][0];bad=dict(p,domains=[[x for x in p['domains'][0]if x!=drop],*p['domains'][1:]])
   badhits,ss=call('c3_fault_dropped_keyword',bad,G/'engine','-',extra=extra(0,2,3,pairs))
   assert ss['exhaustive']and signature(badhits)=={h for h in signature(bound)if h[0][0]!=drop}and signature(badhits)!=signature(bound)
   faults.append(dict(name='dropped_nominal_keyword',caught=True))
   h=bound[0];mutant=h['q'][:];mutant[0]=mutant[1]
   try:encrypt(h['text'],h['w'],mutant,N,A)
   except AssertionError:faults.append(dict(name='nonbijective_naming',caught=True))
   else:raise AssertionError('NONBIJECTION_FAULT_ESCAPED')
   # An actual continuous-card trajectory omits resets; compare physical output.
   from mo1003_physical_cl import physical_actions
   pos=q[:];moves=physical_actions(N,A,w);broken=[]
   for text in pt:
    row=[]
    for a in text:row.append(pos.index(3*a));pos=[moves[a][site]for site in pos]
    broken.append(row)
   assert broken!=ct;faults.append(dict(name='omitted_body_reset',caught=True))
 whole=[]
 # Full text controls exercise both charts with free and supplied naming.
 for A in [27,30]:
  for i in range(2):
   rng=random.Random(1003021000+100*A+i);pt=[[rng.randrange(A)for _ in range(n)]for n in [60,67,70]];pt[1][24:34]=pt[0][20:30];w=[rng.randrange(A),rng.randrange(A),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt30('M61_A4',w,q,pt,A)
   p=dict(N=83,A=A,ct=ct,crib=pt,domains=[[v]for v in w],fixed=q if i else[-1]*83,cap=30,limit=100000,enum=0)
   table=(S991 if A==27 else S993)/'generated/tables/M61_A4.actions'
   hs,s=call(f'c3_whole_A{A}_{i}',p,G/'engine',table,extra=extra(0,20,10,[[0,20,1,24,10]]));assert s['exhaustive']and any(h['text']==pt and (not i or h['q']==q) for h in hs)
   characters+=verify(hs,p,'M61_A4',[[0,20,1,24,10]]);witnesses+=len(hs);whole.append(dict(A=A,fixed_naming=bool(i),witnesses=len(hs),exhaustive=True))
 write(R/'CONTROLS1003.json',dict(passed=True,reduced_complete_set_comparisons=len(tiny),unconditioned_exact_981_agreements=12,copy_conditioned_filtered_981_agreements=12,nominal_keys=12*16*math.factorial(7),tiny=tiny,supplied_key_and_whole_replays=whole,faults=faults,physical_witnesses=witnesses,physical_characters=characters,answer_set_scope='Without ties: identical to981/991. With ties: exactly the subset obeying the declared copy equality predicate. Raw isomorph does not prove plaintext equality.'))
 clock('stage2_controls_complete',witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
