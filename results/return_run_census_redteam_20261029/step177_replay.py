import os,json,csv,hashlib,itertools,re,math,time,sys
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
P=Path(__file__).parent; SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/return_run_discriminator_20261029'); names=['TB3','TB6','141','O3','O1','UR','Hb','TC','Q4','TS4']; stats=['Lmax','N4','N8','RF']
def seg(v):
 out=[]; start=None
 for i,x in enumerate(v+[False]):
  if x and start is None: start=i
  if not x and start is not None: out.append((start,i)); start=None
 return out
def direct(v):
 return [(i,j+1) for i in range(len(v)) for j in range(i,len(v)) if v[i] and v[j] and all(v[i:j+1]) and (i==0 or not v[i-1]) and (j+1==len(v) or not v[j+1])]
def calc(S,drop=False,regex=False):
 runs=[]; ret=0; s2=0
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   if drop and (i,j)==(0,1): continue
   a,b=S[i],S[j]; d=0
   while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
   if d==0 or d>=min(len(a),len(b)): continue
   v=[a[t]==b[t] if t<min(len(a),len(b)) else False for t in range(d+1,d+65)]
   ret+=sum(v); s2+=sum(v[:32])
   if regex:
    vstr=''.join('1' if x else '0' for x in v); lens=[len(m.group()) for m in re.finditer('1+',vstr)]
   else: lens=[e-s for s,e in seg(v)]
   runs.extend(lens)
 return [max(runs,default=0),sum(x>=4 for x in runs),sum(x>=8 for x in runs),sum(x for x in runs if x>=2)/ret if ret else None,s2,ret]
def fixtures():
 count=0
 for n in range(11):
  masks=[[True]*n,[i%2==0 for i in range(n)],[i%3!=1 for i in range(n)]]
  for op in masks:
   for bits in itertools.product([False,True],repeat=n):
    v=[a and b for a,b in zip(bits,op)]; assert seg(v)==direct(v); count+=1
 for n in [3,4,7,8,13,64,65]: assert seg([1]*min(n,64))==[(0,min(n,64))]
 assert seg([1,1,0,1,1])==[(0,2),(3,5)] and seg([1,1,0,1,1])!=[(0,5)]
 assert calc([[1,2],[3,2]])[:5]==[0,0,0,None,0]
 assert calc([[1,2],[1,2]])[:5]==[0,0,0,None,0]
 assert calc([[1,2],[1,3]])[:5]==[0,0,0,None,0]
 assert calc([[1,2,4],[1,3,4]])[:5]==[1,0,0,0.,1]
 assert seg([1]*4+[0]+[1]*4)==[(0,4),(5,9)]
 assert sum([1]*4+[0]*4)==sum([1,0]*4) and len(seg([1]*4+[0]*4))!=len(seg([1,0]*4))
 for h in range(8):
  for k in range(8):
   sets=list(itertools.combinations(range(7),k)); good=sum(not(set(x)&set(range(h))) for x in sets)
   assert good==(math.comb(7-h,k) if k<=7-h else 0)
 return count
def selected(c,z):
 if c=='141': return z.get('id')=='TB3' and z.get('stage')=='confirm'
 if c=='Hb': return z.get('w')==1.6
 if c=='TC': return z.get('level')==3
 if c in ('Q4','TS4'): return z.get('id')==c and z.get('control') is False and z.get('stage')==('screen' if c=='Q4' else 'confirm')
 return z.get('id')==c and z.get('stage')=='confirm'
def packets(limit=None):
 cat=json.load(open(SRC/'INPUTS.json')); out={c:[] for c in names}
 for f in cat['files']:
  path=Path(f['path']); data=path.read_bytes(); assert len(data)==f['bytes'] and hashlib.sha256(data).hexdigest()==f['sha256'],str(path)
  cs=[c for c in names if cat['cohorts'][c]['path']==str(path)]
  for line in data.splitlines():
   z=json.loads(line)
   for c in cs:
    if selected(c,z) and (limit is None or len(out[c])<limit): out[c].append(z)
 for c in names: assert len(out[c])==(min(limit,cat['cohorts'][c]['n']) if limit else cat['cohorts'][c]['n']), (c,len(out[c]))
 return out
def holm(ps):
 inds=sorted(range(len(ps)),key=lambda i:ps[i]); out=[None]*len(ps); last=0
 for rank,i in enumerate(inds): last=max(last,min(1.,(len(ps)-rank)*ps[i])); out[i]=last
 return out
def pilot(data):
 rng=np.random.default_rng(164000001); result=[]
 for stat in range(4):
  a=[calc(z['S'])[stat] for z in data['TB3'][:32]]; b=[calc(z['S'])[stat] for z in data['Q4'][:32]]; a=[v for v in a if v is not None]; b=[v for v in b if v is not None]
  r=rankdata(a+b); n=len(a); center=n*(len(r)+1)/2; observed=abs(sum(r[:n])-center); ge=0
  for _ in range(99999): ge+=abs(sum(r[rng.permutation(len(r))[:n]])-center)>=observed-1e-12
  result.append(dict(statistic=stats[stat],n1=len(a),n2=len(b),observed=observed,ge=int(ge),p=(ge+1)/100000))
 return result
def main():
 stage=sys.argv[1]; t=time.monotonic()
 if stage=='fixture':
  n=fixtures(); p=packets(2)
  for c in names:
   for z in p[c]:
    for drop in (False,True): assert calc(z['S'],drop)==calc(z['S'],drop,True)
  print(json.dumps({'exhaustive_masks':n,'rehearsal_per_cohort':2,'seconds':time.monotonic()-t}))
 elif stage=='pilot':
  p=packets(32); r=pilot(p); print(json.dumps({'tests':r,'pass':any(x['p']<.01 for x in r),'seconds':time.monotonic()-t}))
 elif stage=='census':
  p=packets(); rows=[]; values=[]; rates=[]
  for c in names:
   records=[]
   for z in p[c]:
    for drop in (False,True):
     a=calc(z['S'],drop); b=calc(z['S'],drop,True); assert a==b
     records.append((z.get('trial'),drop,a))
   for drop in (False,True):
    for mode in ('all','S2_40_100'):
     group=[a for _,d,a in records if d==drop and (mode=='all' or 40<=a[4]<=100)]
     rates.append(dict(cohort=c,mode=mode,reading='without_E1W1' if drop else 'full',n=len(group),some_pair_run13=sum(x[0]>=13 for x in group),rate=sum(x[0]>=13 for x in group)/len(group) if group else None))
     eye=[3,0,0,9/64] if drop else [13,2,1,26/83]
     group_rows=[]
     for i,stat in enumerate(stats):
      v=[x[i] for x in group if x[i] is not None]; lo=(1+sum(x<=eye[i] for x in v)) if v else None; hi=(1+sum(x>=eye[i] for x in v)) if v else None; den=len(v)+1; pp=min(1.,2*min(lo,hi)/den) if v else 1.
      group_rows.append(dict(cohort=c,mode=mode,reading='without_E1W1' if drop else 'full',statistic=stat,eye=eye[i],n=len(v),undefined=len(group)-len(v),lower_num=lo,upper_num=hi,den=den,p_two=pp))
     for x,h in zip(group_rows,holm([r['p_two'] for r in group_rows])): x['p_holm4']=h; rows.append(x)
   values.extend(dict(cohort=c,trial=trial,reading='without_E1W1' if drop else 'full',values=a) for trial,drop,a in records)
  for x,h in zip(rows,holm([r['p_two'] for r in rows])): x['p_holm_global160']=h
  for filename,arr in [('replay_rank_tables.csv',rows),('replay_run13_rates.csv',rates)]:
   with open(P/filename,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=arr[0].keys());w.writeheader();w.writerows(arr)
  with open(P/'generated'/'replay_packet_statistics.jsonl','w') as f:
   for x in values:f.write(json.dumps(x,separators=(',',':'))+'\n')
  print(json.dumps({'n_packets':sum(map(len,p.values())),'rows':len(rows),'seconds':time.monotonic()-t,'smallest_group':min(x['n'] for x in rates)}))
if __name__=='__main__': main()
