"""Calibration-only repair of the failed unigram natural-prose control."""
from rp1048_controls import *
def grouped_model(a,ng):
 books=read(R/'RESERVATIONS1048.json')['selected'];text=' '.join(Path(b['normalized']['path']).read_text()for b in books if b['A']==a and b['role']=='calibration')
 if ng==2:groups=[0 if c==' 'else 1 for c in ALPH[a]]
 elif ng==3:groups=[0 if c==' 'else 1 if c in 'aeiouyäöå'else 2 for c in ALPH[a]]
 elif ng==4:groups=[0 if c==' 'else 1 if c in 'aeiouyäöå'else 2 if c in 'ntsrhl'else 3 for c in ALPH[a]]
 elif ng==a:groups=list(range(a))
 index={c:i for i,c in enumerate(ALPH[a])};code=np.array([index[c]for c in text]);counts=np.ones((ng,a));np.add.at(counts,(np.array(groups)[code[:-1]],code[1:]),1);B=counts/counts.sum(axis=1)[:,None]
 # Use stationary letter marginal of the row-tied bigram, independently of starts.
 f=np.ones(a)/a
 for _ in range(1000):
  nxt=f@B[np.array(groups)]
  if abs(nxt-f).max()<1e-14:break
  f=nxt
 return dict(groups=groups,B=B.tolist(),probabilities=f.tolist(),classes=ng)
def grouped_slow(a,w,model,mm,raw=False,fault=None):
 dest=np.array(actions(a,w,model));rs=np.array([3*z for z in range(a)]if a==27 else[83*z//a for z in range(a)]);f=np.array(mm['probabilities']);B=np.array(mm['B']);groups=np.array(mm['groups']);v=np.zeros((len(B),83));h=[]
 if fault=='wrong_action':dest=np.tile(np.arange(83),(a,1))
 if fault=='wrong_letter_model':f=f[::-1].copy();B=B[:,::-1].copy()
 for z in range(a):v[groups[z],dest[z,rs[z]]]+=f[z]
 for g in range(135):
  u=B.T@v;h.append(float(sum(u[z,rs[z]]for z in range(a))));nxt=np.zeros_like(v)
  for z in range(a):
   u[z,rs[z]]=0.;nxt[groups[z],dest[z]]+=u[z]
  v=nxt
 h=np.array(h)
 if fault=='off_by_one':h=np.r_[h[1:],0.]
 if raw:return h
 opportunity=np.array([sum(max(0,n-o-g)for n,o in zip(L,OPEN))for g in range(1,136)]);h*=opportunity;h=np.r_[h[:64],h[64:].sum()];h/=h.sum();return np.log(np.maximum(1e-15,h))
if __name__=='__main__':
 clock('stage1_model_repair_start');rows=[];models={}
 for a in [27,30]:
  book=next(b for b in read(R/'RESERVATIONS1048.json')['selected']if b['A']==a and b['role']=='calibration');text=Path(book['normalized']['path']).read_text();text=(text+text)[:200000]
  observations=[]
  for j in range(3):
   rng=random.Random(1048100000+100*a+j);w=[rng.randrange(a)for _ in range(4)];observations.append((w,empirical(a,w,'CL',text)))
  for ng in [2,3,4,a]:
   mm=grouped_model(a,ng);errs=[]
   for w,obs in observations:
    h=grouped_slow(a,w,'CL',mm,True);d=np.abs(h-obs);errs.append(dict(w=w,max_error=float(d.max()),tv=float((d.sum()+abs(h.sum()-obs.sum()))/2)))
   row=dict(A=a,classes=ng,errors=errs,passes=all(x['max_error']<=.015 and x['tv']<=.12 for x in errs));rows.append(row);print(row,flush=True)
   if row['passes']:models[str(a)]=mm;break
  assert str(a)in models,('FAILED_CONTROL_NO_MARKOV_REPAIR',a)
 write(R/'MARKOV_REPAIR1048.json',dict(reason='Unigram fails one of six natural-prose controls atmaxerror.016969883882422557>.015. Tolerance unchanged. Smallest predeclared group-count row-tied bigram passing all three keywords selected using calibration only.',candidates='previous letter classes:2(space/other),3(space/vowel/other),4(space/vowel/ntsrhl/other),full alphabet. First passing model per alphabet. All observed candidate errors retained.',calibration_only=True,rows=rows,models=models,original_failure=pin(G/'controls.log')))
 clock('stage1_model_repair_complete')
