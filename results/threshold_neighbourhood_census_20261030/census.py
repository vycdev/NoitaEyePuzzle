#!/usr/bin/env python3
import os,sys,json,hashlib,subprocess,time,collections,itertools,datetime
from pathlib import Path
from graph import count,reduce,configs,NAMES,BASE
from instrument import gather
P=Path(__file__).resolve().parent; G=P/'generated'/'frozen_route'; ROOT=P.parents[1]; SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029/generated')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def filehash(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def checkpoint(stage,**kw):
 with (G/'checkpoints.jsonl').open('a') as f:f.write(canon(dict(stage=stage,utc=now(),monotonic=time.monotonic(),**kw))+'\n')
def load():
 seal=json.loads((ROOT/'results/lf4_independent_replication_20261029/CLOSED_SEAL.json').read_text()); study=json.loads((ROOT/'results/lf4_independent_replication_20261029/STUDY_SEAL.json').read_text());ids=study['main_ids']
 for k,n in [('raw','main.jsonl'),('closed','main_closed.jsonl')]:
  p=SRC/n;assert p.stat().st_size==seal[k]['bytes'] and filehash(p)==seal[k]['sha256']
 raw=[json.loads(s) for s in (SRC/'main.jsonl').read_text().splitlines()];assert [r['trial'] for r in raw]==ids and len(ids)==len(set(ids))==64
 rows={}
 for line in (SRC/'main_closed.jsonl').read_text().splitlines():
  r=json.loads(line);q=r['row'];q['metrics']['returns']['run_histogram']={int(k):v for k,v in q['metrics']['returns']['run_histogram'].items()};assert sha(q)==r['sha256'];key=(q['trial'],q['arm'],q['control']);assert key not in rows;rows[key]=q
 assert len(rows)==384
 for g in raw:
  assert g['language']==('en' if g['trial']%9<3 else 'fi')
  for a in ('K0','LF4'):
   assert rows[g['trial'],a,False]['S']==g['arms'][a]['S']
   for c in (False,True): assert rows[g['trial'],a,c]['language']==g['language']
 return raw,rows

def inverse(key,seq,mode,decode):
 # Independently maintained label locations and preimage action, without gather/scatter.
 loc=[0]*83
 for pos,label in enumerate(key['deck']):loc[label]=pos
 read=key['read']; history=[];prev=None;out=[];guards=0; spare=next(x for x in range(83) if x not in read)
 for x in seq:
  bank=[loc.index(p) for p in read]
  if prev in bank:bank[bank.index(prev)]=loc.index(spare);guards+=1
  if decode:
   pos=bank.index(x);a=(sum(history)-pos)%len(read) if mode=='LF4' else pos;c=x;out.append(a)
  else:
   a=x;pos=(sum(history)-a)%len(read) if mode=='LF4' else a;c=bank[pos];out.append(c)
  assert c!=prev;prev=c
  inv=[0]*83
  for i,p in enumerate(key['actions'][a]):inv[p]=i
  loc=[inv[p] for p in loc];history=(history+[a])[-3:]
 return out,guards

def physical(g):
 env=os.environ.copy();env.update(EDIT_NAMESPACE='305000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
 proc=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'factory.cjs'),str(g['trial'])],env=env,check=True,capture_output=True,timeout=180);x=json.loads(proc.stdout)
 with (G/'factory_reads.jsonl').open('a') as f:f.write(canon(dict(trial=g['trial'],reads=json.loads(proc.stderr)['reads']))+'\n')
 assert x['trial']==g['trial'] and x['language']==g['language']
 for arm in ('K0','LF4'):
  key=x['key8']; guards=0
  for pt,s in zip(x['pt'],g['arms'][arm]['S']):
   a,ga=gather(key,pt,arm);b,gb=inverse(key,pt,arm,False);z,gz=inverse(key,s,arm,True)
   assert a==b==s and z==pt and ga==gb==gz;guards+=ga
  assert guards==g['arms'][arm]['guards'] and len(x['pt'])==9
 return x

def audit(a,b):
 S,T,H=a['S'],b['S'],a['H']; perm=b['null_info']['permutation'];assert sorted(perm)==list(range(83))
 for i,(s,t) in enumerate(zip(S,T)):
  assert len(s)==len(t) and collections.Counter(s)==collections.Counter(t) and all(x!=y for x,y in zip(t,t[1:]))
  fixed=set();block=set()
  for j,u in enumerate(S):
   if i!=j:
    d=next((k for k,(x,y) in enumerate(zip(s,u)) if x!=y),min(len(s),len(u)));fixed.update(range(min(len(s),d+1)))
  for h in H:
   if h['i']==i:block.update(range(h['start'],h['end']))
   if h['j']==i:block.update(range(h['other_start'],h['other_end']))
  assert all(s[k]==t[k] for k in fixed) and all(t[k]==perm[s[k]] for k in block)

def detect(rows):
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect.cjs')],input=canon([r['S'] for r in rows]),text=True,capture_output=True,check=True,timeout=1800)
 hs=json.loads(p.stdout);assert len(hs)==len(rows)
 for r,h in zip(rows,hs):assert r['H']==h,('span mismatch',r['trial'],r['arm'],r['control'])

def make_rows(groups,rows,do_physical=True):
 out=[]
 for g in groups:
  if do_physical:physical(g)
  for arm in ('K0','LF4'):
   a,b=[rows[g['trial'],arm,c] for c in (False,True)];audit(a,b)
   for q in (a,b):
    v=count(q['S'],q['H']);h,j=reduce(v,BASE);p=q['metrics']['structure'];assert h==p['hits'] and j==p['joint'],('baseline',q['trial'],arm,q['control'],h,p['hits'])
    out.append(dict(trial=q['trial'],language=q['language'],arm=arm,control=q['control'],S=q['S'],H=q['H'],value=v))
 detect(out);return out

def export(path,rows):
 with path.open('x') as f:
  for q in rows:f.write(canon({'row':q,'sha256':sha(q)})+'\n')
def read_export(path,reference, artificial=False):
 ref={(q['trial'],q['arm'],q['control']):q for q in reference};seen={}
 for line in path.read_text().splitlines():
  r=json.loads(line);q=r['row'];k=(q['trial'],q['arm'],q['control']);
  if k in seen or k not in ref or sha(q)!=r['sha256'] or q!=ref[k]:raise ValueError('identity, hash or semantic mismatch')
  if not artificial and count(q['S'],q['H'])!=q['value']:raise ValueError('graph mismatch')
  seen[k]=q
 if set(seen)!=set(ref):raise ValueError('missing rows')
 return list(seen.values())

def summary(rows):
 tables={};transition={}
 for arm,ctl,lang in itertools.product(('K0','LF4'),(False,True),('pooled','en','fi')):
  a=[q for q in rows if q['arm']==arm and q['control']==ctl and (lang=='pooled' or q['language']==lang)]
  if not a:continue
  key=f'{arm}/{"null" if ctl else "original"}/{lang}';tables[key]={}
  for name,t in configs():
   vals=[reduce(q['value'],t) for q in a];base=[reduce(q['value'],BASE) for q in a];entry={}
   for label in (*NAMES,'joint'):
    get=lambda z:z[1] if label=='joint' else z[0][label]
    v=[get(z) for z in vals];b=[get(z) for z in base]
    entry[label]={'hits':v.count(True),'unknown':v.count(None),'n':len(v),'gained':[q['trial'] for q,x,y in zip(a,b,v) if x is False and y is True],'lost':[q['trial'] for q,x,y in zip(a,b,v) if x is True and y is False],'unknown_ids':[q['trial'] for q,y in zip(a,v) if y is None]}
   tables[key][name]=entry
  for n in NAMES:
   for label in (*NAMES,'joint'):
    lo=tables[key][n+'_minus'][label];base=tables[key]['base'][label];hi=tables[key][n+'_plus'][label]
    assert not lo['lost'] and not hi['gained'] and lo['hits']>=base['hits']>=hi['hits']
 for name,t in configs():
  transition[name]={}
  for typ in ('original_null','K0_LF4'):
   d=collections.Counter()
   for q in rows:
    if typ=='original_null' and not q['control']:
     other=next((r for r in rows if r['trial']==q['trial'] and r['arm']==q['arm'] and r['control']),None)
    elif typ=='K0_LF4' and q['arm']=='K0':
     other=next((r for r in rows if r['trial']==q['trial'] and r['arm']=='LF4' and r['control']==q['control']),None)
    else:continue
    if other is None:continue
    for label in (*NAMES,'joint'):
     h,j=reduce(q['value'],t);hh,jj=reduce(other['value'],t);x=j if label=='joint' else h[label];y=jj if label=='joint' else hh[label];d[f'{label}:{x}->{y}']+=1
   transition[name][typ]=dict(sorted(d.items()))
 return {'tables':tables,'transitions':transition}

def report(result):
 s=['# Six-floor threshold neighbourhood census','', 'Fixed exposed 305 cohort; shared detector and factory; matched nulls are feasibility-conditioned, with no independent mixing claim. Counts are descriptive; no recovery-gate credit.','']
 movements=[]
 for cell,configs_ in result['tables'].items():
  s += [f'## {cell}','', '| Configuration | P | X | O | C | N | T | Joint |','|---|---:|---:|---:|---:|---:|---:|---:|']
  for name,entry in configs_.items():
   fmt=lambda d:f"{d['hits']}/{d['n']} (unknown {d['unknown']})"
   s.append('| '+name+' | '+' | '.join(fmt(entry[n]) for n in (*NAMES,'joint'))+' |')
   if name!='base':
    for n in (*NAMES,'joint'):
     e=entry[n]; movements.append((len(e['gained'])+len(e['lost']),cell,name,n,e['gained'],e['lost']))
  s.append('')
  for name,entry in configs_.items():
   if name=='base':continue
   for n,e in entry.items():
    if e['gained'] or e['lost'] or e['unknown_ids']:s.append(f"{name} {n}: gained {e['gained']}; lost {e['lost']}; unknown {e['unknown_ids']}.")
  s.append('')
 s+=['## Paired transitions','', 'Original to own null and K0 to LF4; counts pool matching strata and languages. Unknown is explicit.','']
 for name,entry in result['transitions'].items():s.append(f'- {name}: `{canon(entry)}`')
 top=sorted(movements,reverse=True)[:10];s+=['','Largest neighbour movements (absolute group changes): `'+canon(top)+'`.','', 'Closures saturate at 70; AT_LEAST 69 cannot establish 70. UNKNOWN earns no hit; any triangle conflict vetoes each triangle threshold.','']
 return '\n'.join(s)

def build(path,reference,out,artificial=False):
 rows=read_export(path,reference,artificial);
 if not artificial:
  detect(rows)
  lookup={(q['trial'],q['arm'],q['control']):q for q in rows}
  source_rows=load()[1]
  for q in rows:
   if q['control']:
    original=lookup[q['trial'],q['arm'],False]; src=source_rows[q['trial'],q['arm'],True];audit(original,src)
 r=summary(rows);out.mkdir();(out/'tables.json').write_text(canon(r)+'\n');(out/'report.md').write_text(report(r));return r
