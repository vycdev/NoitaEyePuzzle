"""Input-only adapters. Answer files are never opened by these functions."""
from common916 import *
def crib_matrix(p,values,mask):
 out=[[-1]*len(b) for b in p['cipher']]
 for b,ts in enumerate(mask):
  for t in ts:out[b][t]=values[b][t]
 return out

def labels(p,supplied,crib,op,cap=600,all_actions=False,known_letters=None,enumerate=False):
 n=p['N'];a=p['A'];r=supplied['read'];X=sorted(r)[:min(14,a)];Y=[x for x in range(n) if x not in r][:min(13,n-a)]
 T=[-1 if x in X+Y else x for j in range(a) for x in range(n)]
 if all_actions:T=maps(supplied)
 elif known_letters:
  m=maps(supplied)
  for j in known_letters:T[j*n:(j+1)*n]=m[j*n:(j+1)*n]
 lines=[f'{n} {a} {len(p["cipher"])} {cap} {p["solver_seed"]}',' '.join(map(str,r)),' '.join(map(str,supplied['D'])),' '.join(map(str,T))]+[str(len(b))+' '+' '.join(map(str,b)) for b in p['cipher']]+[f'0 0 0 {int(enumerate)} 0']+[' '.join(map(str,b)) for b in crib]
 ip=op.with_suffix('.txt');ip.parent.mkdir(parents=True,exist_ok=True);ip.write_text('\n'.join(lines)+'\n');tic=time.monotonic()
 child=subprocess.run([str(G/'solver916'),str(ip),str(op)],capture_output=True,text=True,timeout=cap+30)
 if child.returncode:raise RuntimeError(('solver exit',child.returncode,child.stderr))
 wall=time.monotonic()-tic;charge('KP_LABELS',wall,id=p.get('id'),output=str(op.relative_to(G)))
 z=read(op);z['input_sha256']=pin(ip)['sha256'];z['launch_seconds']=wall;return z

def result_key(p,supplied,z):
 n=p['N'];r=supplied['read'];X=sorted(r)[:min(14,p['A'])];Y=[x for x in range(n) if x not in r][:min(13,n-p['A'])];rows=[]
 for a in range(p['A']):
  t=z['T'][a*n:(a+1)*n];pairs=[[x,t[x]] for x in range(n) if t[x]>x];rows.append([p for p in pairs if p[0] in X]+[p for p in pairs if p[0] in Y])
 k=dict(N=n,A=p['A'],D=supplied['D'],read=r,X=X,Y=Y,swaps=rows);PH.legal(k);return k

def grade(p,z,truth,supplied,crib):
 r={k:v for k,v in z.items() if k not in ('T','plaintext','all_T')};r.update(id=p['id'],language=p['language'],exact_plaintext=False,correct_characters=None,exact_original_key=False,exact_reencryption=False,crib_satisfied=False,legal_witness=False)
 if z['status']=='SAT':
  k=result_key(p,supplied,z);pt=z['plaintext'];r.update(exact_plaintext=pt==truth['source']['pt'],correct_characters=sum(x==y for b,c in zip(pt,truth['source']['pt']) for x,y in zip(b,c)),exact_original_key=z['T']==maps(truth['key']),exact_reencryption=all(PH.encrypt(k,b)==c for b,c in zip(pt,p['cipher'])),crib_satisfied=all(v<0 or pt[b][t]==v for b,body in enumerate(crib) for t,v in enumerate(body)))
  r['legal_witness']=r['exact_reencryption'] and r['crib_satisfied'];assert r['legal_witness']
  write(G/'recovered'/(p['id']+'.json'),dict(key=k,plaintext=pt))
 return r
