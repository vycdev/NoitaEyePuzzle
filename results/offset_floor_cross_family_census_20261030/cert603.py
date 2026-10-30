import json
from census603 import P,G,load,identity,clock,save
clock('before_closure_certificates');qs=load();rs={identity(x):x for x in json.loads((G/'rows.json').read_text())};all_certs=[]
for q in qs:
 r=rs[identity(q)]
 if r['hits']['closures'] is not True:continue
 adj=[[] for _ in range(9)]
 for k,h in enumerate(q['H']):
  for u,v,start,delta,e in ((h['i'],h['j'],h['start'],h['other_start']-h['start'],2*k),(h['j'],h['i'],h['other_start'],h['start']-h['other_start'],2*k+1)):
   adj[u].append((v,start,start+h['length'],delta,e))
 cert=[]
 def search(root,node,used,shift,lo,hi,seq):
  for dest,a,b,d,e in adj[node]:
   if e==(seq[-1]^1):continue
   l=max(lo,a-shift);h=min(hi,b-shift)
   if l>=h:continue
   if dest==root:
    if len(seq)+1<=8 and shift+d==0 and seq[0]<(e^1):cert.append(seq+[e])
   elif len(seq)+1<8 and dest>root and dest not in used:search(root,dest,used|{dest},shift+d,l,h,seq+[e])
   if len(cert)>=69:return
 for root in range(9):
  for dest,a,b,d,e in adj[root]:
   if dest>root:search(root,dest,{root,dest},d,a,b,[e])
   if len(cert)>=69:break
  if len(cert)>=69:break
 assert len(cert)==69 and len({tuple(c) for c in cert})==69,identity(q)
 # Check each serialized path independently from raw H, including common overlap.
 for path in cert:
  def edge(e):
   h=q['H'][e//2];return (h['j'],h['i'],h['other_start'],h['start']-h['other_start'],h['length']) if e%2 else (h['i'],h['j'],h['start'],h['other_start']-h['start'],h['length'])
  es=[edge(e) for e in path];root=es[0][0];assert len(es)<=8 and es[-1][1]==root and all(es[i][1]==es[i+1][0] for i in range(len(es)-1));assert len({e[0] for e in es})==len(es) and root==min(e[0] for e in es);assert path[0]<(path[-1]^1)
  shift=0;low=0;high=10**9
  for _,_,a,d,l in es:low=max(low,a-shift);high=min(high,a+l-shift);shift+=d
  assert low<high and shift==0
 all_certs.append({'identity':list(identity(q)),'paths':cert})
save(G/'closure_certificates.json',all_certs);save(P/'CLOSURE_AUDIT.json',{'status':'PASS','carriers_with_floor_pass':len(all_certs),'certificates':len(all_certs)*69,'scope':'69 distinct simple zero-shift overlapping cycles validated for each passing row; capped lower bounds never interpreted as exact counts'})
clock('closure_certificates_checkpoint')
