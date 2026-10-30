#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,sys,json
def compare(old,new,n,A):
 def translate(v):
  vals=[]
  for _ in range(A+n*A):vals.append(v&7);v>>=3
  z=0
  for x in vals:z=z*n+x
  return z
 prior={}
 with pathlib.Path(old).open() as f:
  for line in f:
   x,c=map(int,line.split());k=translate(x);assert k not in prior;prior[k]=c
 forward={};reverse={};seen=set()
 with pathlib.Path(new).open() as f:
  for line in f:
   k,c=map(int,line.split());assert k in prior and k not in seen;seen.add(k);p=prior[k]
   assert forward.setdefault(p,c)==c and reverse.setdefault(c,p)==p
 assert len(seen)==len(prior)
 return {'N':n,'A':A,'keys':len(seen),'identical_exact_partition':True}
if __name__=='__main__':print(json.dumps(compare(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))))
