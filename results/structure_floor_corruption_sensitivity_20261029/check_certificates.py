import study as S
import sys
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as A
obs=S.rows(S.G/'main_observations.jsonl');cs=S.rows(S.G/'main_certificates.jsonl');assert len(obs)==len(cs)==320
for v,c in zip(obs,cs):
 assert (v['trial'],v['quota'])==(c['trial'],c['quota']);H=v['H'];edges=A.directed(H);s=v['score'];seen=set()
 for w in c['closure_witnesses']:
  codes=w['edges'];es=[edges[x] for x in codes];root=es[0][0];at=root;delta=0;lo=-10000;hi=10000;visited={root}
  for i,e in enumerate(es):
   a,b,start,end,d,_,code=e;assert a==at and (i==0 or code!=(codes[i-1]^1));lo=max(lo,start-delta);hi=min(hi,end-delta);delta+=d;at=b
   if i<len(es)-1:assert b>root and b not in visited;visited.add(b)
  assert at==root and delta==0 and 2<=len(codes)<=8 and codes[0]<(codes[-1]^1) and lo<hi and [lo,hi]==w['interval'];assert tuple(codes) not in seen;seen.add(tuple(codes))
 assert len(seen)==c['closure_count']==s['closures'] and c['closure_status']==s['closure_status']
 for i,j,x,a,b in c['noncommuting_witnesses']:
  f=dict(H[i]['arrows']);g=dict(H[j]['arrows']);assert i>j and not(A.exact_ae(H[i]) and A.exact_ae(H[j])) and f[g[x]]==a and g[f[x]]==b and a!=b
 assert len(c['noncommuting_witnesses'])==min(119,s['noncommuting'])
 t=c['triangle_witness']
 if t:
  e,z,q=[edges[x] for x in t['codes']];lo,hi=t['overlap'];assert e[1]==z[0] and z[1]==q[0] and q[1]==e[0] and e[4]+z[4]+q[4]==0
  assert lo==max(e[2],z[2]-e[4],q[2]-e[4]-z[4]) and hi==min(e[3],z[3]-e[4],q[3]-e[4]-z[4]) and lo<hi
  arrows=[(x,q[5][z[5][e[5][x]]]) for x in set(v['S'][e[0]][lo:hi])];assert sum(x==y for x,y in arrows)==t['agree']==s['triangle_agreements'] and all(x==y for x,y in arrows)
S.dump(S.O/'CERTIFICATE_AUDIT.json',{'status':'PASS','rows':len(obs),'closure_paths':'all checked against edges, intervals and offsets','noncommuting':'all exported threshold witnesses checked','triangles':'all exported witnesses checked','ordering':'supplemental after main; certificate corruption rehearsal was not completed before main'})
print('independent certificate validation PASS',len(obs))
