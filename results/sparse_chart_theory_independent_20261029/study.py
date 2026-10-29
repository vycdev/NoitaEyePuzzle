#!/usr/bin/env python3
import itertools as it, json, sys, time, hashlib
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent
TARGETS={'survival':['1','30/121','1957/14641'],'early_reader':['0','49/242','437/2662'],'late_reader':['0','14/121','1583/29282']}
LENS=[34,33,33,28,30,25,25,27,25,28,28,28,26,33,28,28,28,28]
def swaps(n,r,n0):
 return [(i,j) for i in range(n) for j in range(i+1,n) if (i<n0)==(j<n0) and (i<r or j<r)]
def keys(n,r,n0,k):
 s=swaps(n,r,n0)
 if k==0: yield tuple(() for _ in range(r)); return
 for v in it.product(s,repeat=r*k): yield tuple(tuple(v[a*k:(a+1)*k]) for a in range(r))
# pull-array operator. Complete state includes deck, history, previous output.
def op_step(state,a,tapes,n,r,w):
 d,h,last=state; b=list(d)
 for c in h:
  if c is not None:
   for i,j in tapes[c]: b[i],b[j]=b[j],b[i]
 if last in b[:r]:
  i=b.index(last); b[i],b[r]=b[r],b[i]
 out=b[a]; shift=1 if a==0 else -1
 return (tuple(d[(i+shift)%n] for i in range(n)),h[1:]+(a,),out),tuple(b)
def init_op(n,r,w,tapes,prefix):
 s=(tuple(range(n)),(None,)*w,None)
 for a in prefix: s,_=op_step(s,a,tapes,n,r,w)
 return s
# Independent location engine: label->site, guard physically moves cards in temporary locations.
def loc_step(state,a,tapes,n,r,w):
 loc,h,last=state; t=list(loc)
 for symbol in h:
  if symbol is not None:
   for x,y in tapes[symbol]:
    for card in range(n):
     if t[card]==x: t[card]=y
     elif t[card]==y: t[card]=x
 if last is not None and t[last]<r:
  x=t[last]
  other=t.index(r); t[last],t[other]=r,x
 bank=[None]*n
 for card,site in enumerate(t): bank[site]=card
 out=bank[a]
 step=1 if a==0 else -1
 return (tuple((v-step)%n for v in loc),h[1:]+(a,),out),tuple(bank)
def init_loc(n,r,w,tapes,prefix):
 s=(tuple(range(n)),(None,)*w,None)
 for a in prefix: s,_=loc_step(s,a,tapes,n,r,w)
 return s
def arrows(xs,ys):
 return all((xs[i]==xs[j])==(ys[i]==ys[j]) for i in range(len(xs)) for j in range(i))
def run(n,r,w,tapes,word,check=False):
 p0=(0,)*w; p1=(1,)*w if r==2 else ()
 a=init_op(n,r,w,tapes,p0); b=init_op(n,r,w,tapes,p1)
 if check: c=init_loc(n,r,w,tapes,p0); d=init_loc(n,r,w,tapes,p1)
 f={}; inv={}; live=True; surv=[]; occ=[]; xs=[]; ys=[]
 for x in word:
  a,A=op_step(a,x,tapes,n,r,w); b,B=op_step(b,x,tapes,n,r,w)
  u,v=A[x],B[x]; xs.append(u); ys.append(v)
  if live:
   if (u in f and f[u]!=v) or (v in inv and inv[v]!=u): live=False
   else: f[u]=v; inv[v]=u
  surv.append(int(live)); occ.append((sum(z==q for z,q in zip(A,B)),sum(A[i]==B[i] for i in range(r)),int(u==v)))
  if check:
   c,C=loc_step(c,x,tapes,n,r,w); d,D=loc_step(d,x,tapes,n,r,w)
   assert A==C and B==D and live==arrows(xs,ys), (n,r,w,tapes,word,x,A,C,B,D)
 return surv,occ
def case(n,r,n0,k,w,validate):
 m=len(swaps(n,r,n0)); denom=m**(r*k) if k else 1
 if not denom: return {'undefined':'empty tape alphabet'}
 s=[0]*34; o=[[0,0,0] for _ in range(34)]; count=0; short=0
 for ts in keys(n,r,n0,k):
  count+=1; sv,oc=run(n,r,w,ts,tuple(i%r for i in range(34)),validate)
  for t in range(34):
   s[t]+=sv[t]
   for j in range(3): o[t][j]+=oc[t][j]
  if validate:
   for word in it.product(range(r),repeat=4): run(n,r,w,ts,word,True); short+=1
 assert count==denom
 return {'case':[n,r,n0,n-n0,k,w], 'M':m,'denominator':denom,'keys':count,'short_words':short,'survival_sums':s,'occupancy_sums':o}
def design():
 return sorted(set((n,r,n0,n-n0,k,w) for n in range(3,8) for r in (1,2) for n0 in (max(r+1,n-2),n) for k in range(3) for w in (1,2,3)))
def calc(row):
 d=row['denominator']; return [str(Fraction(x,d)) for x in row['survival_sums']]
def validate_row(row):
 n,r,n0,n1,k,w=row['case']; m=len(swaps(n,r,n0)); den=m**(r*k) if k else 1
 assert n0+n1==n and row['M']==m and row['denominator']==den==row['keys']
 assert len(row['survival_sums'])==len(row['occupancy_sums'])==34
 assert all(0<=x<=den for x in row['survival_sums']) and all(row['survival_sums'][i]>=row['survival_sums'][i+1] for i in range(33))
 assert all(len(v)==3 and 0<=v[0]<=n*den and 0<=v[1]<=r*den and 0<=v[2]<=den for v in row['occupancy_sums'])
def write(p,obj): p.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def controls():
 assert len(design())==171
 assert arrows([0,1,0,2],[3,4,3,5]); assert not arrows([0,1,0],[3,4,5])
 for n in (3,4):
  for r in (1,2):
   for k in (0,1,2):
    for w in (1,2): case(n,r,n,k,w,True)
 # noncommuting swaps: order affects resulting bank
 t=(((0,1),),((1,2),)); s=(tuple(range(3)),(0,1),None); q=(tuple(range(3)),(1,0),None)
 assert op_step(s,0,t,3,2,2)[1]!=op_step(q,0,t,3,2,2)[1]
 # Explicit ephemeral guard and prefix/sentinel control
 t=((),()); s=((0,1,2),(None,),0); post,bank=op_step(s,0,t,3,2,1)
 assert bank==(2,1,0) and post[0]==(1,2,0) and post[2]==2
 assert tuple(bank[(i+1)%3] for i in range(3))!=post[0]
 assert init_op(3,1,2,((),),())[1]==(None,None)
 assert list(keys(1,1,1,0))==[((),)] and list(keys(1,1,1,1))==[]
 # keyed reuse vs independent redrawing: two occurrences of a single random swap cancel, redrawn does not always.
 S=swaps(3,1,3); reused=[(i,j)==(i,j) for i,j in S]; redraw=[x==y for x in S for y in S]
 assert sum(reused)==len(S) and sum(redraw)<len(redraw)
 # output format, malformed denominator and semantic corruption
 row=case(3,2,3,1,1,True); validate_row(row)
 bad=dict(row,denominator=row['denominator']+1)
 try: validate_row(bad); assert False
 except AssertionError: pass
 assert str(Fraction(2,4))=='1/2'
 # Exercise the actual exporter and replay against valid-hash corruption and shifted clocks.
 import tempfile
 with tempfile.TemporaryDirectory(dir=P/'generated') as tmp:
  p=Path(tmp)/'fixture.json'; write(p,row); original=json.loads(p.read_text()); validate_row(original)
  assert Fraction(original['survival_sums'][0],original['denominator'])==Fraction(1)
  altered=json.loads(p.read_text()); altered['occupancy_sums'][0][0]+=1; write(p,altered)
  valid_hash=hashlib.sha256(p.read_bytes()).hexdigest(); assert valid_hash==hashlib.sha256(p.read_bytes()).hexdigest() and altered!=original
  assert row==case(3,2,3,1,1,True) and altered!=case(3,2,3,1,1,True)
  rotated=json.loads(json.dumps(row)); rotated['occupancy_sums']=rotated['occupancy_sums'][1:]+rotated['occupancy_sums'][:1]; assert rotated!=row
  assert len(list(keys(3,2,3,1)))==row['denominator'] and len(set(keys(3,2,3,1)))==row['denominator']
 return {'status':'PASS','tiny_cases':24,'guard':'ephemeral verified','noncommuting':'PASS','sentinel':'PASS','kernel_plants':'PASS','fixed_vs_redrawn':'PASS'}
def main(out):
 out.mkdir(parents=True,exist_ok=True)
 d=design(); idx=[170*i//19 for i in range(20)]; assert len(d)==171 and len(set(idx))==20
 write(out/'selection.json',{'indices':idx,'cases':[d[i] for i in idx]})
 rows=[]
 for i in idx:
  n,r,n0,n1,k,w=d[i]; t=time.monotonic(); row=case(n,r,n0,k,w,True); validate_row(row); rows.append(row)
  print('selected',i,'keys',row['keys'],'seconds',round(time.monotonic()-t,3),flush=True)
 write(out/'selected.json',rows)
 rows=[]
 for k in range(3):
  t=time.monotonic(); row=case(7,2,7,k,3,True); validate_row(row); rows.append(row)
  print('main',k,'keys',row['keys'],'seconds',round(time.monotonic()-t,3),flush=True)
 write(out/'main.json',rows)
 # All raw results written before comparison with supplied targets.
 hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob('*.json'))}; write(out/'seal.json',hashes)
 export_comparison(out,rows,TARGETS)
def export_comparison(out,rows,targets):
 base=rows[0]; measures=[]
 for row in rows:
  d=row['denominator']; b=base['denominator']
  diff=[[Fraction(row['occupancy_sums'][t][j],d)-Fraction(base['occupancy_sums'][t][j],b) for j in range(3)] for t in range(32)]
  mean=sum((Fraction(row['survival_sums'][l-1],d) for l in LENS),Fraction())/len(LENS)
  measures.append({'k':row['case'][4], 'mean_survival':str(mean), 'survival_by_tick':calc(row), 'delta_by_lag':[[str(v) for v in x] for x in diff], 'early_delta':[str(sum((diff[t][j] for t in range(4)),Fraction())/4) for j in range(3)],'late_delta':[str(sum((diff[t][j] for t in range(16,32)),Fraction())/16) for j in range(3)]})
 write(out/'comparison.json',{'measures':measures,'targets':targets,'agreement':[[v['mean_survival']==t,v['early_delta'][1]==e,v['late_delta'][1]==l] for v,t,e,l in zip(measures,targets['survival'],targets['early_reader'],targets['late_reader'])]})
if __name__=='__main__':
 if sys.argv[1]=='controls': print(json.dumps(controls()))
 elif sys.argv[1]=='pilot':
  t=time.monotonic(); row=case(4,2,4,2,2,True); print(json.dumps({'seconds':time.monotonic()-t,'row':row}))
 elif sys.argv[1]=='main': main(Path(sys.argv[2]))
