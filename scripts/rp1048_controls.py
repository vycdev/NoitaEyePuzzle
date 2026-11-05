from rp1048_common import *
import numpy as np
def slow(a,w,model,f,raw=False,fault=None):
 # Independent absorbing-chain matrix, destination scatter rather than C++ pull gather.
 dest=np.array(actions(a,w,model));rs=np.array([3*z for z in range(a)]if a==27 else[83*z//a for z in range(a)])
 if fault=='wrong_action':dest=np.tile(np.arange(83),(a,1))
 f=np.array(f)
 if fault=='wrong_letter_model':f=f[::-1].copy()
 T=np.zeros((83,83));v=np.zeros(83)
 for z in range(a):
  v[dest[z,rs[z]]]+=f[z]
  for s in range(83):
   if s!=rs[z]:T[dest[z,s],s]+=f[z]
 h=np.zeros(135)
 for g in range(135):h[g]=f@v[rs];v=T@v
 if fault=='off_by_one':h=np.r_[h[1:],0.]
 if raw:return h
 opportunity=np.array([sum(max(0,n-o-g)for n,o in zip(L,OPEN))for g in range(1,136)])
 h*=opportunity;h=np.r_[h[:64],h[64:].sum()];h/=h.sum();return np.log(np.maximum(1e-15,h))
def empirical(a,w,model,text):
 # One tracked-origin chart; initial names are arbitrary and never searched.
 dest=actions(a,w,model);rs=[3*z for z in range(a)]if a==27 else[83*z//a for z in range(a)]
 deck=list(range(83));last={};counts=np.zeros(135)
 for i,c in enumerate(text):
  z=ALPH[a].index(c);y=deck[rs[z]]
  if y in last and i-last[y]<=135:counts[i-last[y]-1]+=1
  last[y]=i;new=[0]*83
  for s,x in enumerate(deck):new[dest[z][s]]=x
  deck=new
 return counts/(len(text)-83)
def main():
 from rp1048_markov_repair import grouped_slow
 clock('stage1_controls_start');models=read(R/'LETTER_MODELS1048.json');records=[];faults=[]
 # Six natural-text comparisons, three per alphabet; A4 independently checked below.
 for a in [27,30]:
  book=next(b for b in read(R/'RESERVATIONS1048.json')['selected']if b['A']==a and b['role']=='calibration')
  text=Path(book['normalized']['path']).read_text();text=(text+text)[:200000];f=models[str(a)]['probabilities'];mm=models[str(a)]
  for j in range(3):
   rng=random.Random(1048100000+100*a+j);w=[rng.randrange(a)for _ in range(4)]
   h=grouped_slow(a,w,'CL',mm,raw=True);obs=empirical(a,w,'CL',text)
   # Tail beyond135 included in total variation.
   delta=np.abs(h-obs);tv=(delta.sum()+abs((1-h.sum())-(1-obs.sum())))/2
   rec=dict(A=a,w=w,letters=len(text),max_bin_absolute_error=float(delta.max()),total_variation=float(tv),pass_control=bool(delta.max()<=.015 and tv<=.12));records.append(rec)
   if a==27:
    for fault in ['wrong_action','wrong_letter_model','off_by_one']:
     bad=grouped_slow(a,w,'CL',mm,raw=True,fault=fault);dd=np.abs(bad-obs);btv=(dd.sum()+abs((1-bad.sum())-(1-obs.sum())))/2
     if not any(z['fault']==fault for z in faults)and(dd.max()>.015 or btv>.12):faults.append(dict(fault=fault,w=w,max_error=float(dd.max()),total_variation=float(btv),caught=True))
  pt=[[ALPH[a].index(c)for c in text[:n]]for n in L];w=[1,2,3,4];q=list(range(83));rng.shuffle(q);ct=encrypt(pt,w,q,a);perm=list(range(83));rng.shuffle(perm)
  assert stats(ct)==stats([[perm[y]for y in row]for row in ct])
 assert all(r['pass_control']for r in records),('FAILED_CONTROL_NATURAL',records)
 assert len(faults)==3,('FAILED_CONTROL_FAULTS',faults)
 write(R/'CONTROLS1048.json',dict(status='NATURAL_AND_INVARIANCE_PASS_PENDING_FULL_DOMAIN',natural=records,naming_invariance_exact=True,faults=faults,full_domain_slow_checks='pending'))
 clock('stage1_controls_natural_complete')
if __name__=='__main__':main()
