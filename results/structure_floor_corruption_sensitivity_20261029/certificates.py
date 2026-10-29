import sys,collections,time
import study as S
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as A

def certify(v):
 H=v['H'];Sx=v['S'];sc=v['score'];maps=[dict(h['arrows']) for h in H];w=[]
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if A.exact_ae(H[i]) and A.exact_ae(H[j]):continue
   for x in sorted(f.keys()&g.keys()):
    a=f.get(g[x]);b=g.get(f[x]);
    if a is not None and b is not None and a!=b:w.append([i,j,x,a,b])
 assert len(w)==sc['noncommuting']
 tri,bad,tc,_=A.triangles(Sx,H);assert (tri,bad)==(sc['triangle_agreements'],sc['triangle_failures'])
 edges=A.directed(H);adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 count=nodes=0;paths=[];capped=False
 def walk(root,at,seen,delta,lo,hi,path):
  nonlocal count,nodes,capped
  nodes+=1
  if nodes>20000000:capped=True;return
  for e in adj[at]:
   a,b,s,t,d,f,code=e
   if code==(path[-1]^1):continue
   l=max(lo,s-delta);r=min(hi,t-delta)
   if l>=r:continue
   if b==root:
    if len(path)+1<=8 and delta+d==0 and path[0]<(code^1):
     count+=1;paths.append({'edges':path+[code],'interval':[l,r]})
     if count>=69:return
   elif len(path)+1<8 and b>root and b not in seen:walk(root,b,seen|{b},delta+d,l,r,path+[code])
   if capped or count>=69:return
 for root in range(len(Sx)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],[e[6]])
   if capped or count>=69:break
  if capped or count>=69:break
 status='UNKNOWN' if capped else 'AT_LEAST' if count>=69 else 'EXACT'
 assert (count,status)==(sc['closures'],sc['closure_status'])
 return {'trial':v['trial'],'quota':v['quota'],'closure_status':status,'closure_count':count,'closure_witnesses':paths,'noncommuting_count':len(w),'noncommuting_witnesses':w[:119],'triangle_witness':tc,'triangle_conflicts':bad}
if __name__=='__main__':
 tag=sys.argv[1];rows=S.rows(S.G/(tag+'_observations.jsonl'));z=[certify(v) for v in rows];S.write(S.G/(tag+'_certificates.jsonl'),z);print('certificates PASS',len(z),flush=True)
