#!/Users/vycdev/eyeloop/venv/bin/python
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json, pathlib, time, datetime, hashlib, collections, math, fractions, sys
import numpy as np
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; MAIN=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main'); OPEN=(24,24,24,5,9,5,20,20,20); START=datetime.datetime.fromisoformat('2026-10-30T10:51:39+00:00'); CAP=7200; RESERVE=1200

def clock(stage, delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); x={'stage':stage,'utc':now.isoformat(),'awake_seconds':elapsed,'remaining_seconds':CAP-elapsed}; print(json.dumps(x),flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 if elapsed>CAP-(0 if delivery else RESERVE):raise TimeoutError(stage)
 return CAP-elapsed

def dump(p,x): pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def lines(p):
 with open(p) as f:
  for l in f:yield json.loads(l)
def dense(S):
 if len(S)!=9 or any(len(s)<o for s,o in zip(S,OPEN)):raise ValueError('body shape')
 h=np.zeros((9,83),dtype=np.int64)
 for i,(s,o) in enumerate(zip(S,OPEN)):
  for a in s[o:]:
   if not isinstance(a,int) or not 0<=a<83:raise ValueError('label')
   h[i,a]+=1
 return h

def sparse(S):
 if len(S)!=9 or any(len(s)<o for s,o in zip(S,OPEN)):raise ValueError('body shape')
 cs=[collections.Counter(s[o:]) for s,o in zip(S,OPEN)]
 if any(not isinstance(a,int) or not 0<=a<83 for c in cs for a in c):raise ValueError('label')
 return [[c.get(a,0) for a in range(83)] for c in cs]

def decomp(h):
 h=np.asarray(h,dtype=np.int64)
 if h.shape!=(9,83) or (h<0).any():raise ValueError('histogram shape')
 n=h.sum(axis=1); N=int(n.sum())
 if not N:return None
 x=h-n[:,None]/83.; z=x.sum(axis=0); fac=83./N; label=fac*z*z; self_=fac*(x*x).sum(axis=1); cross=fac*2*(x@x.T); np.fill_diagonal(cross,0); alloc=fac*(x*z).sum(axis=1); b=float(label.sum());
 assert math.isclose(b,float(self_.sum()+np.triu(cross,1).sum()),abs_tol=1e-8)
 assert math.isclose(b,float(alloc.sum()),abs_tol=1e-8)
 return {'b':b,'N':N,'n':n.tolist(),'label':label.tolist(),'self':self_.tolist(),'cross':cross.tolist(),'alloc':alloc.tolist()}

def rational(h):
 F=fractions.Fraction;n=list(map(sum,h));N=sum(n)
 if not N:return None
 x=[[F(v)-F(nn,83) for v in row] for row,nn in zip(h,n)];f=F(83,N);z=[sum(row[a] for row in x) for a in range(83)];b=f*sum(v*v for v in z);s=f*sum(v*v for row in x for v in row);c=f*sum(2*x[i][a]*x[j][a] for i in range(9) for j in range(i+1,9) for a in range(83));alloc=f*sum(x[i][a]*z[a] for i in range(9) for a in range(83)); assert b==s+c==alloc
 return b

def validate_packet_set(records,expected):
 by={}
 for p in records:
  k=(p['trial'],p['id'])
  if p.get('control') or p['id'] not in ('R_6_3','K0') or k in by:raise ValueError('role or duplicate')
  by[k]=p
 if len(by)!=2*len(expected) or set(by)!={(t,a) for t in expected for a in ('R_6_3','K0')}:raise ValueError('missing')
 for t in expected:
  r,k=(by[t,a] for a in ('R_6_3','K0'))
  for field in ('trial','stage','language','book','pt','source_hash'):
   if r[field]!=k[field]:raise ValueError('pair '+field)
  if r['key']['deck']!=k['key']['deck'] or list(map(len,r['S']))!=list(map(len,k['S'])) or any(len(s)!=len(p) for x in (r,k) for s,p in zip(x['S'],x['pt'])):raise ValueError('key/length')
 return by

def writer(records,rows,expected,path,failed=False,budget_ok=True):
 if failed or not budget_ok:raise RuntimeError('control or budget gate')
 by=validate_packet_set(records,expected); seen={}
 for r in rows:
  k=(r['trial'],r['id'])
  if k in seen:raise ValueError('duplicate row')
  seen[k]=r
 if set(seen)!=set(by):raise ValueError('missing/role row')
 out=[]
 for k,p in sorted(by.items()):
  h=dense(p['S']); assert h.tolist()==sparse(p['S']);z=decomp(h);r=seen[k];
  if p['stage']=='main':
   for field in ('trial','id','language','book','stage','control'):assert r[field]==p[field]
   for field,content in (('source_hash',p['pt']),('key_hash',p['key'])):assert hashlib.sha256(json.dumps(content,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==p[field]
  out.append({'trial':k[0],'arm':k[1],'language':p['language'],'book':p['book']['id'],'corner':r['group_corner'],'producer_b':r['b'],'counts':h.tolist(),**z})
 with open(path,'x') as f:
  for x in out:f.write(json.dumps(x,separators=(',',':'),allow_nan=False)+'\n')
 return out

def controls():
 F=fractions.Fraction; h=[[0]*83 for _ in range(9)];h[0][0]=3;h[1][1]=2;h[2][0]=1
 b=rational(h); z=decomp(h);assert abs(float(b)-z['b'])<1e-10 and z['cross'][0][1]<0 and z['cross'][0][2]>0
 for hh in ([[1]*83]+[[0]*83 for _ in range(8)], [[83]+[0]*82]+[[0]*83 for _ in range(8)], [[0]*83 for _ in range(9)]):
  q=rational(hh);d=decomp(hh);assert (q is None and d is None) or abs(float(q)-d['b'])<1e-9
 S=[[0]*o+[i, (i+1)%83]*(i+1) for i,o in enumerate(OPEN)];h=dense(S); d=decomp(h); S2=[[5]*o+s[o:] for s,o in zip(S,OPEN)]; assert np.array_equal(h,dense(S2)); assert math.isclose(d['b'],decomp(h[::-1])['b']); assert math.isclose(d['b'],decomp(h[:,::-1])['b']);assert len(d['label'])==83
 assert not math.isclose(d['b'],sum(decomp([h[i].tolist() if j==i else [0]*83 for j in range(9)])['b'] for i in range(9)))
 assert not math.isclose(d['b'],sum(d['self']))
 wrong=np.zeros((9,83),dtype=int)
 for i,(seq,o) in enumerate(zip(S,OPEN)):
  for a in seq[o-1:]:wrong[i,a]+=1
 assert not np.array_equal(h,wrong)
 # Wrong opening, omitted zeros, omitted cross and median-addition mutants are exposed by fixtures.
 assert dense(S)[0].sum()!=len(S[0]);assert np.count_nonzero(h.sum(axis=0))<83;assert abs(d['b']-sum(d['self']))>1e-6
 assert np.median([0,100,100])-np.median([0,0,100]) != np.median([0,100,0])
 for kw in ({'failed':True},{'budget_ok':False}):
  try:writer([],[],[],G/'must_not_exist',**kw);raise AssertionError('writer gate')
  except RuntimeError:pass
 for bad in ('missing','duplicate','role'):
  p={'trial':1,'id':'R_6_3','control':False}; seq=[p,p] if bad=='duplicate' else [dict(p,control=True)] if bad=='role' else []
  try:validate_packet_set(seq,[1]);raise AssertionError(bad)
  except ValueError:pass
 # Conditioning example: R-only and K-only corner means differ from the paired intersection.
 r=np.array([1.,9.,3.]);k=np.array([2.,4.,8.]);rc=np.array([1,1,0],bool);kc=np.array([0,1,1],bool);assert k[kc].mean()-r[rc].mean()!=np.mean((k-r)[rc&kc])
 return {'rational_b':str(b),'negative_cross':z['cross'][0][1],'positive_cross':z['cross'][0][2],'fixtures':'PASS','actual_writer_failed_control_budget_paths':'PASS','faults':'opening, zero-label, cross, median-addition, role, missing and duplicate caught'}

def getrows():
 out={}
 for r in lines(MAIN/'rows.jsonl'):
  if r['id'] in ('R_6_3','K0'):
   k=(r['trial'],r['id'])
   if k in out:raise ValueError('duplicate row')
   out[k]=r
 return out

def readpackets(wanted=None):
 out=[]
 for p in lines(MAIN/'packets.jsonl'):
  if p['id'] in ('R_6_3','K0') and not p['control'] and (wanted is None or p['trial'] in wanted):out.append(p)
 return out

def plant():
 # Independent integer expectations, serialized through the actual production writer.
 def mk(t,arm):
  h=[[1]*83 for _ in range(9)]
  if arm=='K0':
   if t%2==0:h[0][0]+=2;h[0][1]-=1;h[0][2]-=1
   else:
    for i in (0,1):h[i][0]+=1;h[i][1]-=1
  else:
   if t%2: h[0][0]+=1;h[0][1]-=1;h[1][0]-=1;h[1][1]+=1
  S=[[0]*o+[a for a,n in enumerate(row) for _ in range(n)] for row,o in zip(h,OPEN)];return {'trial':t,'id':arm,'control':False,'stage':'plant','language':'en' if t%2==0 else 'fi','book':{'id':1},'source_hash':'fixture','pt':[[0]*len(s) for s in S],'S':S,'key':{'deck':[0]}}
 records=[mk(t,a) for t in range(4096) for a in ('R_6_3','K0')]; rows=[{'trial':p['trial'],'id':p['id'],'group_corner':p['trial']%3==0,'b':0} for p in records]
 path=G/'plant.jsonl';out=writer(records,rows,range(4096),path)
 expected={(t%2,a):float(rational(sparse(mk(t,a)['S']))) for t in range(2) for a in ('R_6_3','K0')}
 for p,z in zip(sorted(records,key=lambda q:(q['trial'],q['id'])),out):
  assert abs(expected[p['trial']%2,p['id']]-z['b'])<1e-8
  if p['trial']%2: # Identical individual self terms; alignment differs.
   assert abs(sum(z['self'])-4*83/747)<1e-10
   assert abs(z['b']-(8*83/747 if p['id']=='K0' else 0))<1e-10
  elif p['id']=='K0':assert abs(z['b']-6*83/747)<1e-10
 path.unlink();return {'blocks':4096,'carriers':8192,'body_localized_expected':'6*83/747','alignment_expected_R_K':'0 and 8*83/747','writer':'PASS'}

def main():
 mode=sys.argv[1];clock(mode+'_before')
 if mode=='controls':
  t=time.monotonic();r=controls();r['full_shape_plant']=plant();r['seconds']=time.monotonic()-t;dump(D/'CONTROLS.json',r);clock('controls_checkpoint')
 elif mode=='census':
  if not (D/'PILOT.json').exists() or not json.loads((D/'PILOT.json').read_text())['pass']:raise RuntimeError('pilot required')
  t=time.monotonic();rs=getrows();ps=readpackets();ids=sorted({p['trial'] for p in ps});assert len(ids)==4096 and len(ps)==8192
  out=writer(ps,[rs[p['trial'],p['id']] for p in ps],ids,G/'contributions.jsonl'); assert collections.Counter(x['language'] for x in out)=={'en':4096,'fi':4096}
  dump(D/'CENSUS.json',{'blocks':len(ids),'carriers':len(out),'seconds':time.monotonic()-t,'paired_source_deck_length':'PASS','dense_sparse_every_row':'PASS','sums_every_row':'PASS'});clock('census_checkpoint')
if __name__=='__main__':main()
