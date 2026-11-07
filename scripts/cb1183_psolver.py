"""Exact 83-bit glyph domains channelled to complete phase-map tables."""
from cb1183_pmodels import *
import struct

def physical(name,key,sigma,pt):return [[sigma[g] for g in row] for row in encode(name,key,pt)]
def naming_draw(seed):
 s=list(range(83));random.Random(seed^0x11740000).shuffle(s);return s

def prefix(ct,h):
 out=[]
 for row in ct:
  n=min(len(row),h);out.append(row[:n]);h-=n
  if h<=0:break
 return out

def write_binary(path,n,phases,domains=None):
 with Path(path).open('wb') as f:
  f.write(struct.pack('<ii',n,len(phases)))
  for x in (domains if domains is not None else [(1<<n)-1]*n):f.write(int(x).to_bytes(16,'little'))
  for glyphs,ids,support in phases:
   f.write(struct.pack('<ii',len(ids),len(glyphs)));f.write(np.array(glyphs,dtype='<i4').tobytes());f.write(np.array(ids,dtype='<i4').tobytes());f.write(np.asarray(support,dtype='<u8').tobytes())

def prepare(spec,binary):
 name=spec['name'];ct=spec['ct'];crib=spec.get('crib');kk,_,_=catalog(name);fw=np.load((G/f'catalog_{name}').with_suffix('.forward.npy'),mmap_mode='r');P=DESIGNS[name];K=len(kk)
 inv=[list(range(83))]+[[chart(b).index(g) for g in range(83)] for b in range(1,9)]
 mask_by_chart={};forward_by_chart={};ones=np.ones(K,dtype=np.uint64)
 for ctx in range(-1,9):
  if ctx==-1:fc=np.asarray(fw)
  else:fc=np.array(chart(ctx),dtype=np.uint8)[fw]
  forward_by_chart[ctx]=fc;mask=np.zeros((K,2),dtype=np.uint64)
  for a in range(27):
   v=fc[:,a].astype(np.uint64);lo=v<64;mask[lo,0]|=ones[lo] << v[lo];mask[~lo,1]|=ones[~lo] << (v[~lo]-64)
  mask_by_chart[ctx]=mask
 phases=[];sizes=[]
 for p in range(P):
  occurrences=collections.defaultdict(set)
  for b,row in enumerate(ct):
   for t,g in enumerate(row):
    if phase(name,b,t)!=p:continue
    a=crib[b][t] if crib is not None and t<len(crib[b]) else None;occurrences[g].add((-1 if t<49 else b,a))
  glyphs=sorted(occurrences);s=np.empty((K,len(glyphs),2),dtype=np.uint64);s[:,:,0]=2**64-1;s[:,:,1]=2**19-1
  for j,g in enumerate(glyphs):
   for ctx,a in occurrences[g]:
    if a is None:s[:,j]&=mask_by_chart[ctx]
    else:
     v=forward_by_chart[ctx][:,a].astype(np.uint64);known=np.zeros((K,2),dtype=np.uint64);lo=v<64;known[lo,0]=ones[lo]<<v[lo];known[~lo,1]=ones[~lo]<<(v[~lo]-64);s[:,j]&=known
  keep=np.all(np.any(s!=0,axis=2),axis=1)
  if spec.get('supplied_key') is not None:keep &= np.arange(K)==class_id(name,spec['supplied_key'][p])
  ids=np.flatnonzero(keep);sizes.append(len(ids));phases.append((glyphs,ids,s[ids]))
 domains=None
 if spec.get('supplied_sigma') is not None:domains=[1<<spec['supplied_sigma'].index(g) for g in range(83)]
 write_binary(binary,83,phases,domains);return sizes

def native_run(binary,raw,cap,mode='solve'):
 """Sample and reap only this process's direct native child, 6 GiB RSS cap."""
 import ctypes
 lib=ctypes.CDLL('/usr/lib/libproc.dylib',use_errno=True);lib.proc_pidinfo.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.c_void_p,ctypes.c_int];lib.proc_pidinfo.restype=ctypes.c_int
 buf=ctypes.create_string_buffer(96);p=subprocess.Popen([str(G/'cb1183_native'),str(binary),str(raw),str(cap),mode]);start=time.monotonic();peak=0;status=None;reason='EXIT';samples=0;faults=0
 try:
  while True:
   pid,st,ru=os.wait4(p.pid,os.WNOHANG)
   if pid:status=st;break
   got=lib.proc_pidinfo(p.pid,4,0,buf,96)
   if got==96:peak=max(peak,(ctypes.c_uint64*2).from_buffer(buf)[1]);samples+=1;faults=0
   else:faults+=1
   if peak>6*1024**3 or faults>=3 or time.monotonic()-start>cap+2:
    reason='MEMORY' if peak>6*1024**3 else 'MONITOR_FAULT' if faults>=3 else 'TIME';p.kill();_,status,ru=os.wait4(p.pid,0);break
   time.sleep(.25)
 finally:
  if status is None:p.kill();_,status,ru=os.wait4(p.pid,0)
  p.returncode=os.waitstatus_to_exitcode(status)
 peak=max(peak,int(ru.ru_maxrss));receipt=dict(reason=reason,returncode=p.returncode,peak_rss_bytes=peak,samples=samples,reaped=True,seconds=time.monotonic()-start)
 write(Path(raw).with_suffix('.resource.json'),receipt)
 if reason!='EXIT' or p.returncode:write(raw,dict(status='CAPPED',solutions=[],native_resource=receipt))
 return receipt

def solve(spec,output):
 tick=time.monotonic();stem=Path(output).with_suffix('');binary=stem.with_suffix('.bin');raw=stem.with_suffix('.native.json');sizes=prepare(spec,binary);prep=time.monotonic()-tick;seconds=spec.get('seconds',600);remaining=max(.01,seconds-prep-1)
 resources=native_run(binary,raw,remaining,spec.get('mode','solve'))
 out=read(raw);out.update(native_resource=resources,preparation_seconds=prep,total_seconds=time.monotonic()-tick,phase_candidates_initial=sizes,cells=sum(map(len,spec['ct'])),binary=pin(binary))
 if out['status']=='SAT':
  sol=out['solutions'][0];kk,iv,_=catalog(spec['name']);key=[list(map(int,kk[i])) for i in sol['ids']];q=sol['q'];sigma=[q.index(x) for x in range(83)];plain=[]
  for b,row in enumerate(spec['ct']):
   plain.append([int(iv[sol['ids'][phase(spec['name'],b,t)],q[g] if t<49 else chart(b).index(q[g])]) for t,g in enumerate(row)])
  valid=all(0<=a<27 for row in plain for a in row) and physical(spec['name'],key,sigma,plain)==spec['ct']
  out.update(key=key,sigma=sigma,plaintext=plain,exact_reencryption=valid,solved_horizon=sum(map(len,spec['ct'])) if valid else 0)
  if not valid:out['status']='MUTANT_INVALID' if spec.get('mode')=='mutant' else 'IMPLEMENTATION_ERROR'
 write(output,out);return out
if __name__=='__main__':solve(read(sys.argv[1]),sys.argv[2])
