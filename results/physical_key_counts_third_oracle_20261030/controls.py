import itertools as it, random, json, time
from check import factors, forward, count

def inverse(k,c,lf):
 d,r,s,u=k; d=list(d); h=[];prev=None;out=[];n=len(d);a=len(r);q=next(x for x in range(n) if x not in r)
 for face in c:
  z=d.copy()
  if lf and prev is not None:
   j=z.index(prev)
   if j in r:z[j],z[q]=z[q],z[j]
  hits=[x for x in range(a) if z[r[(sum(h)-x)%a] if lf else r[x]]==face]
  if len(hits)!=1:return None
  x=hits[0];out.append(x);prev=face;d=[d[u[x][j]] for j in range(n)];h=(h+[x])[-3:]
 return tuple(out)
def main():
 t=time.monotonic();keys=list(factors(4,2));words=list(it.product(range(2),repeat=4));guard=0
 for k in keys:
  for w in words:
   for lf in (0,1):
    c=forward(k,w,lf);assert inverse(k,c,lf)==w
    if lf and any(c[i]==c[i-1] for i in range(1,len(c))):raise AssertionError('guard')
  if forward(k,(0,1,1,0),0)!=forward(k,(0,1,1,0),1):guard+=1
 assert guard
 for n in (5,6):
  k=next(factors(n,2,False));w=(0,1,1,0,1,0,0,1)
  assert any(k[2][k[3][0][i]]!=k[3][0][k[2][i]] for i in range(n))
  for lf in (0,1):assert inverse(k,forward(k,w,lf),lf)==w
 c=[[0,1,0],[1,1,2]];e=[(0,0,1,0,3)]
 for lf in (0,1):
  x=count(4,2,lf,c,e);assert x[4]==0 and x[3]==0
  absent=count(4,2,lf,[[4]],[]);assert absent[1:4]==[0,0,0]
  reset=count(4,2,lf,[[0,1],[0,1]],[(0,0,1,0,2)]);assert reset[1]==reset[2]>0
 print(json.dumps({'exhaustive_keys':len(keys),'words_per_key':len(words),'forward_inverse_checks':len(keys)*len(words)*2,'different_reader_examples':guard,'noncommuting_n5_n6':True,'reset_absent_arrow':True,'seconds':time.monotonic()-t},indent=2))
if __name__=='__main__':main()
