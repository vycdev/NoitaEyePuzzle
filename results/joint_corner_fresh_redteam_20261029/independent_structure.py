"""Independent six-structure recount for a fixed prefix of synthetic groups."""
import json,sys,collections,time
A={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def is_ae(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in A
def structure(S,H):
 offsets=collections.defaultdict(set);maps=[];edges=[]
 for i,h in enumerate(H):
  offsets[h['i'],h['j']].add(h['offset']);m=dict(h['arrows']);maps.append(m)
  edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],m,2*i))
  edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()},2*i+1))
 nc=0
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if is_ae(H[i]) and is_ae(H[j]):continue
   for x in f.keys() & g.keys():
    left=g.get(f[x]);right=f.get(g[x]);nc+=left is not None and right is not None and left!=right
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 tri=bad=0
 for e in edges:
  a,b,l,r,d,f,_=e
  for z in adj[b]:
   if z[1]==a:continue
   for w in adj[z[1]]:
    if w[1]!=a or d+z[4]+w[4]!=0:continue
    lo=max(l,z[2]-d,w[2]-d-z[4]);hi=min(r,z[3]-d,w[3]-d-z[4])
    if lo>=hi:continue
    good=wrong=0
    for x in set(S[a][lo:hi]):
     out=w[5][z[5][f[x]]];good+=out==x;wrong+=out!=x
    bad+=wrong
    if not wrong:tri=max(tri,good)
 count=0
 def visit(root,cur,seen,off,lo,hi,first,last,depth):
  nonlocal count
  for e in adj[cur]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-off);h=min(hi,e[3]-off)
   if l>=h:continue
   length=depth+1;shift=off+e[4]
   if e[1]==root:
    if 2<=length<=8 and shift==0 and first<(e[6]^1):count+=1
   elif length<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},shift,l,h,first,e[6],length)
   if count>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]<=root:continue
   visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if count>=69:break
  if count>=69:break
 return {'passages':len(H),'extras':sum(not is_ae(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'noncommuting':nc,'triangle_agreements':tri,'triangle_failures':bad}
def main():
 packets,det,analysis,limit,out=sys.argv[1:];limit=int(limit);rows=json.load(open(analysis))['rows'];t=time.monotonic();n=0
 with open(packets) as f,open(det) as h:
  for raw,draw in zip(f,h):
   if n==limit:break
   p=json.loads(raw);d=json.loads(draw);q=structure(p['S'],d['H']);r=rows[n]
   for k,v in q.items():assert v==r[k],(n,k,v,r[k])
   n+=1
 assert n==limit
 with open(out,'x') as f:json.dump({'status':'PASS','packets':n,'full_structure_components':7,'elapsed_seconds':time.monotonic()-t},f,indent=2)
if __name__=='__main__':main()
