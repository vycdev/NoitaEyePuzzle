#!/usr/bin/env python3
"""End-to-end synthetic census barrier. No held-out or historical score input."""
import bisect,collections,copy,hashlib,json,math,statistics,time
from pathlib import Path
from scipy.special import ndtri
from redteam import fit,fit_sorted,score,shift,write
P=Path(__file__).resolve().parent

def second_score(model,v):
 if len(v)!=4 or any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in v): return None
 n,ts=model;out=0.
 for x,t,s in zip(v,ts,(1,-1,1,-1)):
  if len(t)==1:continue
  i=bisect.bisect_left([a for a,b in t],x)
  if not i:p=t[0][1]
  elif i==len(t):p=t[-1][1]
  else:
   a,b=t[i-1];c,d=t[i];p=b+(d-b)*(x-a)/(c-a)
  out+=s*float(ndtri(min(1-.5/(n+1),max(.5/(n+1),p))))
 return out

def census(train,cal,arms):
 m=fit(train); cs=[score(m,x) for x in cal]
 if any(x is None for x in cs):raise ValueError('invalid calibration')
 sd=[statistics.stdev(r[i] for r in train) for i in range(4)]
 out={}
 for arm,rs in arms.items():
  out[arm]=[]
  for ident,lang,raw in rs:
   raw=shift(raw,sd) if arm=='shift' and len(raw)==4 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in raw) else raw
   s=score(m,raw);num=None if s is None else 1+sum(x>=s for x in cs)
   out[arm].append({'id':ident,'language':lang,'raw':[x if isinstance(x,(int,float)) and math.isfinite(x) else None for x in raw],'score':s,'num':num,'den':len(cs)+1,'detected':num is not None and num/(len(cs)+1)<=.01})
 return {'calibration':cs,'arms':out}

def read_verify(path,train,cal,arms):
 try:o=json.loads(Path(path).read_text())
 except (OSError,ValueError):return 'MISSING_OR_CORRUPT',{}
 try:
  a=fit_sorted(train);b=fit(train)
  if a!=b:return 'DISCREPANCY',{}
  cs=[second_score(a,x) for x in cal]
  if len(cs)!=len(o['calibration']) or any(abs(v-w)>1e-12 for v,w in zip(cs,o['calibration'])):return 'DISCREPANCY',{}
  # Re-evaluate ranks from the independently fitted tables; no tie tolerance.
  if set(o['arms'])!=set(arms):return 'DISCREPANCY',{}
  stats={};sd=[statistics.stdev(r[i] for r in train) for i in range(4)]
  for name,source in arms.items():
   got=o['arms'][name]
   if len(got)!=len(source):return 'DISCREPANCY',{}
   count=collections.Counter();identities=set()
   for q,(ident,lang,raw) in zip(got,source):
    if (ident,lang) in identities:return 'DISCREPANCY',{}
    identities.add((ident,lang))
    raw=shift(raw,sd) if name=='shift' and len(raw)==4 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in raw) else raw
    safe=[x if isinstance(x,(int,float)) and math.isfinite(x) else None for x in raw]
    s=second_score(a,raw);num=None if s is None else 1+len(cs)-bisect.bisect_left(sorted(cs),s); den=len(cs)+1
    if q['id']!=ident or q['language']!=lang or q['raw']!=safe or q['den']!=den or q['num']!=num or q['detected']!=(num is not None and num/den<=.01):return 'DISCREPANCY',{}
    if (s is None)!=(q['score'] is None) or (s is not None and abs(s-q['score'])>1e-12):return 'DISCREPANCY',{}
    count[(lang,'total')]+=1;count[(lang,'undefined')]+=s is None;count[(lang,'detected')]+=bool(q['detected'])
   stats[name]={f'{x}_{y}':v for (x,y),v in count.items()}
  return 'INCOMPLETE' if any(v.get('en_undefined',0)+v.get('fi_undefined',0)>0 for v in stats.values()) else 'COMPLETE',stats
 except (KeyError,TypeError,ValueError,IndexError):return 'CORRUPT',{}

def gate(status,stats):
 if status!='COMPLETE':return status
 if set(stats)!={'tb3','shift','q4','o3'}:return 'COMPLETE'
 for a in stats.values():
  if a.get('en_total',0)!=32 or a.get('fi_total',0)!=32:return 'INCOMPLETE'
 count=lambda k:stats[k].get('en_detected',0)+stats[k].get('fi_detected',0)
 return 'PASS' if count('tb3')==0 and count('shift')>=52 and count('q4')>=52 else 'CAPABILITY_STOP'

def run():
 t=time.monotonic();train=[[i,255-i,i,1-i/255] for i in range(256)];base=[128,127,128,.5];cal=[base[:] for _ in range(256)]
 def rows(value):return [(f'{l}{i}',l,value[:] ) for l in ('en','fi') for i in range(32)]
 arms={'tb3':rows(base),'shift':rows(base),'q4':rows([999,-999,999,-999]),'o3':rows(base)}
 path=P/'generated'/'full_census_fixture.json';out=census(train,cal,arms);write(path,out);st,stats=read_verify(path,train,cal,arms)
 checks={'all_pass':gate(st,stats)=='PASS','strata_denominators':all(stats[a][l+'_total']==32 for a in stats for l in ('en','fi')),'tables_independent':fit(train)==fit_sorted(train)}
 stopped=copy.deepcopy(arms);stopped['q4']=rows(base);write(path,census(train,cal,stopped));st,stats=read_verify(path,train,cal,stopped);checks['stop']=gate(st,stats)=='CAPABILITY_STOP'
 missing=copy.deepcopy(arms);missing['q4'][0]=(missing['q4'][0][0],'en',[None,1,2,3]);write(path,census(train,cal,missing));st,stats=read_verify(path,train,cal,missing);checks['invalid_finalizer']=gate(st,stats)=='INCOMPLETE' and stats['q4']['en_undefined']==1
 checks['missing_file']=read_verify(P/'generated'/'missing_export.json',train,cal,arms)[0]=='MISSING_OR_CORRUPT'
 path.write_text('{');checks['malformed_export']=read_verify(path,train,cal,arms)[0]=='MISSING_OR_CORRUPT'
 for name,value in [('id','wrong'),('num',0),('den',999),('language','fi'),('score',123456),('raw',[0,0,0,0])]:
  bad=copy.deepcopy(out);bad['arms']['tb3'][0][name]=value;write(path,bad);checks['corrupt_'+name]=read_verify(path,train,cal,arms)[0]=='DISCREPANCY'
 # Leakage changes the fitted tables and is detected against fixed training.
 bad=census(train+[[10000,10000,10000,10000]],cal,arms);write(path,bad);checks['leakage_detected']=read_verify(path,train,cal,arms)[0]=='DISCREPANCY'
 # Frozen score has four signed components. Reversing any one term is detectable.
 v=[200,50,190,.1];sv=score(fit(train),v)
 for j in range(4):
  table=fit(train)[1][j];i=bisect.bisect_left([x for x,p in table],v[j]);i=min(i,len(table)-1);prob=table[i][1];term=(1,-1,1,-1)[j]*ndtri(prob);checks['sign_corrupt_'+str(j)]=abs(sv-(sv-2*term))>1e-12
 # Construct independently known rank decisions, using the actual exporter.
 controls={'large':[(str(i),'en',[1e9,-1e9,1e9,-1e9]) for i in range(32)],'same':[(str(i),'fi',base[:]) for i in range(32)]};q=census(train,cal,controls);checks['large_32']=sum(x['detected'] for x in q['arms']['large'])==32;checks['same_32']=sum(x['detected'] for x in q['arms']['same'])==0
 pilot={'eight':controls['large'][:8]};start=time.monotonic();write(path,census(train,cal,pilot));checks['eight_writer']=read_verify(path,train,cal,pilot)[0]=='COMPLETE';runtime=time.monotonic()-start
 checks={k:bool(v) for k,v in checks.items()}
 receipt={'checks':checks,'all_pass':all(checks.values()),'seconds':time.monotonic()-t,'writer_eight_seconds':runtime,'scope':'synthetic fixture; no historical pilot identities or score outputs'};write(P/'FULL_REHEARSAL.json',receipt);print(json.dumps(receipt,indent=2));assert receipt['all_pass']
if __name__=='__main__':run()
