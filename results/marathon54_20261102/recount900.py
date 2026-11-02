"""Separately expressed literal counters; does not import production features."""
from runtime900 import *
import runtime900 as R
def independent(S):
 X=[list(s[o:])for s,o in zip(S,OPEN)];lengths=[];distincts=[];successive=[];crossings=nested=arcden=0;C=[[0]*83 for _ in range(9)];B=[[0]*83 for _ in range(9)];edges=[[0]*83 for _ in range(83)];triangles=reversed3=edgeflow=edgeden=0;route=[];discovery=[];patterns={};collision=0;g={d:[0,0]for d in range(13,83)}
 for body,s in enumerate(X):
  n=len(s);arcs=[];last={};previous={}
  for end,face in enumerate(s):
   B[body][face]+=1
   if face in last:
    start=last[face]
    if end-start>=13:
     arcs.append((start,end));lengths.append(end-start);C[body][face]+=1
     distincts.append(sum(any(s[p]==c for p in range(start+1,end))for c in range(83)))
     if face in previous and previous[face][1]==start:successive.append((math.log(start-previous[face][0]),math.log(end-start)))
     previous[face]=(start,end)
    else:previous.pop(face,None)
   last[face]=end
  for i in range(len(arcs)):
   for j in range(i):
    (a,b),(c,d)=sorted([arcs[i],arcs[j]])
    crossings+=int(a<c<b<d);nested+=int(a<c<d<b);arcden+=1
  for a,b in arcs:
   if b+1<n:route.append(int(any(s[p]==s[b]and s[p+1]==s[b+1]for p in range(b-12))))
  for j in range(n):
   for i in range(j-12):
    if j+2<n:
     triangles+=int(all(s[i+k]==s[j+k]for k in range(3)))
     reversed3+=int(all(s[i+k]==s[j+2-k]for k in range(3)))
    if j+1<n:
     edgeflow+=int(s[i]==s[j]and s[i+1]==s[j+1])-int(s[i]==s[j+1]and s[i+1]==s[j]);edgeden+=1
  for p in range(n-1):edges[s[p]][s[p+1]]+=1;edges[s[p+1]][s[p]]+=1
  for m in range(13,n+1):discovery.append(len(collections.Counter(s[:m]))/m)
  for p in range(n-23):
   # Previous-occurrence distances canonically encode equality without labels.
   w=s[p:p+24];pat=tuple(next((k for k in range(i)if w[k]==w[i]),i)for i in range(24))
   if sum(v!=i for i,v in enumerate(pat))>=3:
    if pat not in patterns:patterns[pat]=[]
    collision+=sum(body!=b or abs(p-q)>=24 for b,q in patterns[pat]);patterns[pat].append((body,p))
  for lag in g:
   for p in range(n-lag):g[lag][0]+=int(s[p]==s[p+lag]);g[lag][1]+=1
 def average(v):return sum(v)/len(v)if v else 0.
 def ratio(a,b):return a/b if b else 0.
 def variance(v):return average([(a-average(v))**2 for a in v])
 corr=0.
 if successive:
  a,b=zip(*successive);corr=ratio(average([(x-average(a))*(y-average(b))for x,y in successive]),math.sqrt(variance(a)*variance(b)))
 tr2=sum(v*v for r in edges for v in r);tr3=0
 for a in range(83):
  neigh=[b for b in range(a+1,83)if edges[a][b]]
  for j,b in enumerate(neigh):
   for c in neigh[j+1:]:tr3+=6*edges[a][b]*edges[b][c]*edges[c][a]
 Z=[[count-len(X[b])/83 for count in r]for b,r in enumerate(B)];norm=[sum(x*x for x in r)for r in Z];cos=[]
 for b in range(9):
  for c in range(b):cos.append(ratio(sum(x*y for x,y in zip(Z[b],Z[c])),math.sqrt(norm[b]*norm[c])))
 singular=np.linalg.svd(np.asarray(Z),compute_uv=False);concentration=ratio(float(singular[0]**2),sum(norm))
 shared=sum(min(C[b][a],C[c][a])for b in range(9)for c in range(b)for a in range(83))
 comb={13,14,26,28,39,42,52,56,65,70,78};combval=average([ratio(*g[d])for d in g if d in comb])-average([ratio(*g[d])for d in g if d not in comb])
 return [average(distincts),ratio(variance(lengths),average(lengths)**2),ratio(crossings,arcden),ratio(nested,arcden),corr,float(triangles),float(reversed3),ratio(edgeflow,edgeden),ratio(tr3,max(1,tr2)**1.5),concentration,variance(cos),float(shared),average(route),float(collision),average(discovery),combval]
def run():
 checkpoint('recount_before');setup();comparisons=packets=characters=0;maxerr=0.;counts=collections.Counter();hashes=[]
 for stage in ('controls','pilot','main'):
  for text in ('SB3L','FSL'):
   p=G/stage/(text+'_audit.jsonl')
   if not p.exists():continue
   for q in rows(p):
    r=q['row'];v=independent(r['S']);old=r['features'];err=max(abs(a-b)for a,b in zip(v,old));maxerr=max(maxerr,err)
    assert np.allclose(v,old,rtol=1e-10,atol=1e-12),(r['packet_id'],v,old)
    # Decoder is independent of encoder; a direct physical re-encryption checks saved key binding.
    for plain,ct in zip(q['pt'],r['S']):assert R.DK.decode(ct,q['key'])[0]==plain
    assert cipher(q['pt'],q['key'])[0]==r['S'],'saved physical binding'
    packets+=1;comparisons+=16;characters+=1027;counts[(stage,text,r['machine'],r['split'])]+=1;hashes.append(digest([r['packet_id'],v]))
 out=dict(passed=True,packets=packets,numeric_comparisons=comparisons,characters=characters,max_abs_difference=maxerr,cells={'|'.join(k):v for k,v in counts.items()},recount_digest=digest(hashes),method='independent previous-occurrence arcs, literal endpoints and closed-walk arithmetic; SVD instead of Gram eigensolver; no production feature import',authorship='one executor; separate implementation, not blind independent authorship')
 write(D/'RECOUNT.json',out);checkpoint('recount_complete',packets=packets,comparisons=comparisons);return out
if __name__=='__main__':run()
