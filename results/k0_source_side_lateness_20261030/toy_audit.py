"""Independent exact common-word enumeration and face-to-site physical audit."""
from study import *
class RNG:
 def __init__(self,*tags):self.s=int.from_bytes(hashlib.sha256(json.dumps([398000000,*tags],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  self.s=(self.s+0x6D2B79F5)&0xffffffff;t=((self.s^(self.s>>15))*(1|self.s))&0xffffffff
  t^=(t+(((t^(t>>7))*(61|t))&0xffffffff))&0xffffffff
  return (((t^(t>>14))&0xffffffff)*n)//4294967296
def bank(N,A,g):
 r=RNG('toy-heldout',N,A,g,0);ps=list(itertools.permutations(range(N)));legal=[[p for p in ps if all(p[j]!=a for j in range(A))] for a in range(A)]
 k=dict(deck=list(range(N)),read=list(range(A)),actions=[list(legal[a][r.below(len(legal[a]))]) for a in range(A)])
 left=[0,0];right=[0,1]
 for _ in range(g):
  a=r.below(A);b=r.below(A-1);b+=b>=a;left.append(a);right.append(b)
 return k,left,right
def decks(k,word):
 d=k['deck'][:]
 for a in word:d=[d[p] for p in k['actions'][a]]
 return d
def main():
 clock('Stage1 before independent exact audit');cases=[];words=0
 for N,A,g in [(5,2,0),(5,2,3),(5,4,9),(6,2,17),(6,3,3),(7,2,9),(7,3,0),(7,4,17)]:
  k,left,right=bank(N,A,g);dx=decks(k,left);dy=decks(k,right);f=[int(x==y) for x,y in zip(dx,dy)];pred=[]
  for h in range(6):
   pred.append(sum(f[p] for p in k['read'])/A);f=[sum(f[U[p]] for U in k['actions'])/A for p in range(N)]
  counts=[0]*6;ns=0
  for w in itertools.product(range(A),repeat=6):
   x,_=I.scatter(k,left+list(w),mode='K0');y,_=I.scatter(k,right+list(w),mode='K0');start=len(left)
   for h in range(6):counts[h]+=x[start+h]==y[start+h]
   ns+=1
  actual=[c/ns for c in counts];err=max(abs(a-b) for a,b in zip(actual,pred));assert err<1e-12
  cases.append(dict(N=N,A=A,gap=g,words=ns,prediction=pred,exact=actual,max_error=err));words+=ns
 toy=read(OUT/'TOY.json');w=toy['witness'];stats=[]
 for word in w['words']:
  x,_=I.scatter(w['key'],[0,0]+word,mode='K0');y,_=I.scatter(w['key'],[0,1]+word,mode='K0');v=[int(a==b) for a,b in zip(x[2:],y[2:])];s=sum(v);stats.append(dict(R=v,S2=s,E8=sum(v[:8])/s))
 assert stats==w['stats'];assert w['E8_difference']>.1
 save(OUT/'TOY_AUDIT.json',dict(status='PASS',exact_word_cases=cases,exhaustive_common_words=words,same_Q_witness_independently_replayed=True,scope='Independent inverse-location physics and exact source expectation on eight predetermined supplied-key cells; not a source-only or production-prior forecast.'))
 clock('Stage1 audit checkpoint')
if __name__=='__main__':main()
