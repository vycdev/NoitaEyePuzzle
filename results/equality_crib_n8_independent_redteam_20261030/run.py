#!/usr/bin/env python3
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import json,hashlib,time,datetime,sys,itertools,shutil
from pathlib import Path
import oracle as o,adapter
R=Path(__file__).resolve().parent; G=R/'generated'; START=datetime.datetime.fromisoformat('2026-10-30T00:43:04+00:00')
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':now.isoformat(),'awake_s':elapsed})+'\n')
 if elapsed>9600:raise TimeoutError('delivery reserve')
def dump(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def packet(n,A,l,seed,mode,kind):
 base,key,nb,nk=adapter.make(n,A,l,seed); bb,kk=(base,key) if kind=='plant' else (nb,nk)
 c,g=o.forward(n,kk['deck'],kk['actions'],bb['words'],mode)
 assert o.scatter(n,kk['deck'],kk['actions'],bb['words'],mode)==c
 assert o.inverse(n,kk['deck'],kk['actions'],c,mode)[0]==bb['words']
 assert mode!='K0' or g==0
 return {'n':n,'A':A,'l':l,'seed':seed,'mode':mode,'kind':kind,'cipher':c,'reference':base['words'],'generating_key':kk,'generating_words':bb['words'],'guard':g}
def semantic(p,lev,s):
 n=p['n'];A=p['A'];obs=sorted(set(sum(p['cipher'],[])));m=len(obs);l=p['l']
 if len(s)!=m+A*n+3*l:return False
 ip=s[:m];acts=[tuple(s[m+a*n:m+(a+1)*n]) for a in range(A)];w=[list(s[m+A*n+i*l:m+A*n+(i+1)*l]) for i in range(3)]
 if len(set(ip))!=m or any(x not in range(n) for x in ip) or any(acts[a] not in o.actions(n,a,A) for a in range(A)) or any(x not in range(A) for row in w for x in row) or not o.admitted(w,lev,p['reference']):return False
 d=[None]*n
 for c,x in zip(obs,ip):d[x]=c
 unused=iter(c for c in range(n) if c not in obs);d=[next(unused) if x is None else x for x in d]
 got=o.inverse(n,d,acts,p['cipher'],p['mode'])
 return got is not None and got[0]==w and o.scatter(n,d,acts,w,p['mode'])==p['cipher'] and o.forward(n,d,acts,w,p['mode'])[0]==p['cipher']
def solve(p,lev,seconds=120,cap=256):
 sets,status,sec=o.sat(p['n'],p['cipher'],p['mode'],lev,p['reference'],seconds,cap,p['A'])
 sets=sorted(sets);assert len(sets)==len(set(sets)) and all(semantic(p,lev,s) for s in sets)
 return {'status':status,'classes':[list(s) for s in sets],'count':len(sets),'seconds':sec}
def route(root,p,lev,seconds=120,cap=256):
 root.mkdir(parents=True,exist_ok=True);dump(root/'packet.json',p);p=json.loads((root/'packet.json').read_text());out=solve(p,lev,seconds,cap);dump(root/'output.json',out)
 dump(root/'seal.json',{'packet':digest(root/'packet.json'),'output':digest(root/'output.json')})
 check=json.loads((root/'output.json').read_text()); assert all(semantic(p,lev,s) for s in check['classes'])
 return out
def controls():
 clock('controls start');out=[]
 for n,A,l,seed in [(4,2,4,392000001),(5,2,4,392000002),(6,3,12,392000003)]:
  for mode in ('K0','LF4'):
   p=packet(n,A,l,seed,mode,'plant'); start=time.monotonic();physical,raw,total=o.physical(n,p['cipher'],mode,p['reference'],A)
   row={'n':n,'A':A,'reader':mode,'keys':total,'physical_s':time.monotonic()-start,'counts':{}}
   for lev in ('C1','C2'):
    x=route(G/f'control_{n}_{mode}_{lev}',p,lev,120,4096);assert x['status']=='EXHAUSTED' and {tuple(z) for z in x['classes']}==physical[lev]
    row['counts'][lev]=x['count']
   out.append(row);print(row,flush=True)
 # Active LF4 witness from 331, and guard-zero on all generated control bodies.
 d=[0,1,2,3];a=[[0,1,2,3],[3,0,2,1]];w=[[0,1,1,0]];assert o.forward(4,d,a,w,'LF4')[1]>0;assert o.forward(4,d,a,w,'K0')[1]==0
 p=packet(4,2,4,392000001,'K0','plant');cap=solve(p,'C0',120,1);timeout=solve(p,'C0',0.000001,256);assert cap['status']=='CAP' and timeout['status']=='TIMEOUT'
 # Contradiction by a C2 reference and identical reset output mismatch produces empty set.
 q=dict(p);q['cipher']=[row[:] for row in p['cipher']];q['cipher'][1][0]=(q['cipher'][0][0]+1)%4
 empty=route(G/'empty',q,'C1',120,4096);assert empty['status']=='EXHAUSTED' and empty['count']==0
 sample=solve(p,'C2');assert sample['classes'];bad=sample['classes'][0][:];bad[len(set(sum(p['cipher'],[])))]=99;assert not semantic(p,'C2',bad)
 dump(R/'CONTROLS.json',{'physical':out,'active_LF4':True,'K0_guard_zero':True,'real_timeout':timeout['status'],'class_cap':cap['status'],'empty':empty['count'],'illegal_key_rejected':True});clock('controls checkpoint')
def pilot():
 clock('pilot start');rows=[]
 for lev in ('C1','C2'):
  for mode in ('K0','LF4'):
   for kind in ('plant','null'):
    p=packet(8,3,24,392010000,mode,kind);x=route(G/f'pilot_{mode}_{lev}_{kind}',p,lev, (180 if lev=='C1' else 60) if kind=='plant' else 15)
    row={'level':lev,'mode':mode,'kind':kind,'status':x['status'],'count':x['count'],'seconds':x['seconds']};rows.append(row);print(row,flush=True)
 dump(R/'PILOT.json',rows);clock('pilot checkpoint')
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='pilot':pilot()
