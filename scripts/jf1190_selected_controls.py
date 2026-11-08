"""Both selected context laws, independent complete-key enumeration and boundaries."""
from jf1190_common import *
from jf1190_harness import child

def main():
 clock('selected_controls_start');m=child(['clang++','-std=c++17','-O2','-DNDEBUG','-I',ROOT/'scripts','scripts/jf1190_tiny.cpp','-o',G/'jf1190_tiny'],60,'selected_tiny_build',native=True);assert m['reason']=='EXIT';rows=[];rng=random.Random(1190001913)
 for z in range(12):
  vowel=z%2==1;kind=2 if vowel else 0;r=3 if vowel else 2;P=5 if vowel else 2;cc=[(0,0),(1,0)]if vowel else[(0,0),(0,1),(1,0),(1,1)];ix={p:i for i,p in enumerate(cc)}
  def state(s,a):return (a,0 if a==0 else s[1])if vowel else(a,s[0])
  def enc(pt,c,tau,sig):
   out=[]
   for row in pt:
    s=(-1,-1);rr=[]
    for t,a in enumerate(row):
     ci=ix.get(s);v=tau[ci]if ci is not None else 0;rr.append(sig[(a+(t+v)%P+c)%5]);s=state(s,a)
    out.append(rr)
   return out
  pt=[[rng.randrange(2)for _ in range(3)]for b in range(2)];sig=list(range(5));rng.shuffle(sig);tau=[rng.randrange(r)for _ in cc];ct=enc(pt,rng.randrange(2),tau,sig);cr=[[a if rng.randrange(3)==0 else -1 for a in row]for row in pt]
  if z%3==2:ct[1][-1]=rng.randrange(5)
  def enumerate_keys(data,crib):
   obs=sorted(set(sum(data,[])));sol=set()
   for c in range(2):
    for tau in itertools.product(range(r),repeat=len(cc)):
     for sig in itertools.permutations(range(5)):
      pp=[];ok=True
      for b,row in enumerate(data):
       s=(-1,-1)
       for t,g in enumerate(row):
        ci=ix.get(s);v=tau[ci]if ci is not None else 0;aa=[a for a in range(2)if sig[(a+(t+v)%P+c)%5]==g and (crib[b][t]<0 or a==crib[b][t])]
        if not aa:ok=False;break
        a=aa[0];pp.append(a);s=state(s,a)
       if not ok:break
      if ok:sol.add(str(c)+'|'+''.join(str(v)+','for v in tau)+'|'+''.join(map(str,pp))+'|'+''.join(f'{g}:{sig.index(g)},'for g in obs))
   return sol
  def cut(v,n):
   out=[]
   for row in v:
    if n<=0:break
    out.append(row[:n]);n-=len(row)
   return out
  expected=enumerate_keys(ct,cr);death=next((h for h in range(1,7)if not enumerate_keys(cut(ct,h),cut(cr,h))),7)
  def vec(v):return str(len(v))+' '+' '.join(map(str,v))+'\n'
  def rv(v):return str(len(v))+'\n'+''.join(vec(row)for row in v)
  ip=G/f'inputs/selected_tiny{z}.txt';op=G/f'outputs/selected_tiny{z}.json';ip.write_text(f'{kind} {r} {P}\n'+str(len(cc))+'\n'+''.join(f'{a} {b}\n'for a,b in cc)+rv(ct)+rv(cr));m=child([G/'jf1190_tiny',ip,op],35,f'selected_tiny{z}',native=True);assert m['reason']=='EXIT';o=read(op);assert set(o['solutions'])==expected,(z,len(o['solutions']),len(expected));assert o['first_death']==death;(rows.append(dict(case=z,name='VOWEL3'if vowel else'PAIR2',complete_solutions=len(expected),first_death=death,exact_solution_set=True,exact_boundary=True,input=pin(ip),output=pin(op))))
 write(R/'SELECTED_REDUCED_CONTROLS1190.json',dict(status='PASS',instances=12,per_selected_model=6,scope='Production chronological context DFS, naming Hall, global enumeration and prefix frontier;5cards/2letters. Independent Python enumeration all allowed numeric tables,2source shifts,5!namings; direct decryption of each tuple, complete normalized solution sets and exact boundaries.',rows=rows));clock('selected_controls_complete')
if __name__=='__main__':main()
