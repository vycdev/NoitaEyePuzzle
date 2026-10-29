import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import sys,json,hashlib,csv,math,datetime,time,subprocess,itertools
from pathlib import Path
from collections import Counter
from functools import lru_cache
import numpy as np
from scipy.stats import binom, beta
import physical
P=Path(__file__).resolve().parent; G=P/'generated'; ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle'); OLD=ROOT/'results/joint_corner_encoder_20261029'; START=datetime.datetime.fromisoformat('2026-10-29T18:19:38+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); seconds=(now-START).total_seconds(); assert seconds<10800
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),charged_seconds=seconds))+'\n')
def pin(p):
 b=Path(p).read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(name,obj): (P/name).write_text(json.dumps(obj,indent=2)+'\n')
def rows(p):
 with open(p) as f:return [json.loads(x) for x in f]
def scalar(S):
 opens=[24,24,24,5,9,5,20,20,20]; c=[Counter(s[o:]) for s,o in zip(S,opens)]; n=[sum(x.values()) for x in c]; N=sum(n); total=sum(c,Counter()); bnum=83*sum(v*v for v in total.values())-N*N
 cross=sum(2*(83*sum(c[i][a]*c[j][a] for a in c[i])-n[i]*n[j]) for i in range(9) for j in range(i+1,9))
 lag=[0]*32
 for i,j in itertools.combinations(range(9),2):
  a,z=S[i],S[j]; end=min(len(a),len(z));d=next((k for k in range(end) if a[k]!=z[k]),end)
  if 0<d<end:
   for k in range(1,33):
    if d+k<end and a[d+k]==z[d+k]:lag[k-1]+=1
 s=sum(lag);early=sum(lag[:8]);flag=bnum*1000>=110904*N and cross*10000000>=325091324*N and s<=66 and s>0 and early*1000<=227*s
 return dict(bnum=bnum,c6num=cross,den=N,S2=s,early8=early,onset=flag)
def mc(w,l):
 assert type(w)==int and type(l)==int and w>=0 and l>=0
 d=w+l; num=sum(math.comb(d,k) for k in range(w,d+1));return num,2**d
@lru_cache(None)
def cutoff(d):
 den=2**d; tail=0
 for w in range(d,-1,-1):
  tail+=math.comb(d,w)
  if tail*100>=den:return w+1
 return 0
def power(t,n):
 assert len(t)==4 and all(isinstance(x,(int,float)) and x>=0 for x in t) and abs(sum(t)-1)<1e-10
 d=t[1]+t[2]
 if d==0:return 0.
 return min(1.,max(0.,sum(binom.pmf(k,n,d)*binom.sf(cutoff(k)-1,k,t[2]/d) for k in range(7,n+1))))
def table(ref,cand):
 assert len(ref)==len(cand) and set(ref)==set(cand) and len(ref)>0
 a=[0]*4
 for k in ref:a[2*int(ref[k])+int(cand[k])]+=1
 return [a[0],a[2],a[1],a[3]]
def readmap(qs,cell):
 z={}
 for q in qs:
  if q['id']==cell and not q['control']:
   t=q['trial'];assert t not in z;z[t]=scalar(q['S'])['onset']
 return z
def csvout(name,rr):
 with (P/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def jobs(base,n,stage):return [dict(id=x+'-S0',mechanism=x,source_level='S0',trial=t,control=False,stage=stage) for t in balanced(base,n) for x in ['TB3','DP2']]
def draw(name,js):
 src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(js)+'\n'); env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
 with (G/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),'draw',str(src),str(dst),str(time.time()+7000)],stdout=f,stderr=f,env=env,check=True,timeout=7000)
 return rows(dst)
def validate(qs):
 for q in qs:
  m=physical.Machine(q['key'])
  for ct,pt in zip(q['S'],q['pt']):assert m.codec(ct)[0]==pt and m.codec(pt,False)[0]==ct
  s=scalar(q['S']);assert abs(s['bnum']/s['den']-q['values']['b'])<1e-8 and abs(s['c6num']/s['den']-q['values']['C6'])<1e-8 and s['S2']==q['values']['S2']
 for t in {q['trial'] for q in qs}:
  group=[q for q in qs if q['trial']==t];assert len(group)==2 and len({q['id'] for q in group})==2 and len({q['source_hash'] for q in group})==1 and len({q['base_key_hash'] for q in group})==1

def main():
 clock('revised preproduction freeze')
 tabs=json.loads((P/'RECONSTRUCTION_CHECK.json').read_text())['tables']; pred=json.loads((P/'PREDICTIONS.json').read_text())['per_cohort']
 rng=np.random.default_rng(240000001)
 def sim(t,n,rep=4096):
  z=rng.multinomial(n,t,size=rep);wins=z[:,2];ds=z[:,1]+wins;cut=np.array([cutoff(int(d)) for d in ds]);return float(np.mean(wins>=cut))
 freeze=json.loads((P/'PROTOCOL_v1.json').read_text());freeze.update(revision='Clamp power within [0,1] for roundoff; first map attempt halted before CSV or physical draws. Original retained.',revision_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),code=[pin(P/x) for x in ['study.py','resume.py','worker.cjs','physical.py','physical214.py']]);save('PROTOCOL.json',freeze);(P/'protocol.sha256').write_text(pin(P/'PROTOCOL.json')['sha256']+'\n')
 rr=[]
 for candidate in (6,8,10):
  for overlap in (0,1,2):
   counts=[32-2-candidate+overlap,2-overlap,candidate-overlap,overlap];t=np.array(counts)/32
   for n in range(64,513,16):
    p=power(t,n);v=sim(t,n);assert abs(v-p)<=4*math.sqrt(p*(1-p)/4096)+.005
    rr.append(dict(table='/'.join(map(str,counts)),candidate=candidate,overlap=overlap,n=n,exact=p,simulation=v,replicates=4096,unconditional_floor=2.**-n,conditional_floor='2^-D'))
 for label,counts in tabs.items():
  t=np.array(counts)/32
  for n in range(64,513,16):
   p=power(t,n);v=sim(t,n);assert abs(v-p)<=4*math.sqrt(p*(1-p)/4096)+.005
   rr.append(dict(table=label+':'+ '/'.join(map(str,counts)),candidate='',overlap='',n=n,exact=p,simulation=v,replicates=4096,unconditional_floor=2.**-n,conditional_floor='2^-D'))
 csvout('POWER.csv',rr);clock('power map complete')
 out=[]
 for i,base in enumerate([240100000,240200000],1):
  clock('physical cohort '+str(i)+' start'); group=draw('cohort'+str(i),jobs(base,64,'cohort'+str(i)));validate(group)
  tab=table(readmap(group,'TB3-S0'),readmap(group,'DP2-S0')); totals=dict(reference=tab[1]+tab[3],candidate=tab[2]+tab[3],discordance=tab[1]+tab[2]);
  data=[dict(id=q['id'],trial=q['trial'],language=q['language'],**scalar(q['S'])) for q in group];csvout('COHORT'+str(i)+'.csv',data)
  out.append(dict(cohort=i,table=tab,totals=totals,predictive_ranges=pred,physical_and_scalar='PASS',languages=dict(Counter(q['language'] for q in group))))
  save('PHYSICAL.json',out);clock('physical cohort '+str(i)+' complete')
 re=[]
 for i in (1,2):
  orig=rows(G/('cohort'+str(i)+'_packets.jsonl')); selected=orig[:8]; x=draw('audit'+str(i),[{k:q[k] for k in ['id','mechanism','source_level','trial','control','stage']} for q in selected]); assert x==selected;re+=x
 save('VALIDATION.json',dict(physical_packets=256,scalar_packets=256,seed_replay_packets=len(re),seed_replay_pairs=8,status='PASS',manifest=[pin(p) for p in sorted(G.glob('*')) if p.is_file()]))
 clock('validation complete')
if __name__=='__main__':main()
