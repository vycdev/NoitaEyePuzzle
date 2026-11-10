"""Task-local copies of the chronological and amortized puzzle decoders."""
from xt1246_laws import *
import math, concurrent.futures
def schema(law):
 groups=partition(law).groups();where={tuple(x):i for i,row in enumerate(groups)for x in row};return [[where[b,t]for t in range(n)]for b,n in enumerate(L)],len(groups)
def prepare():
 clock('stage3_engine_prepare')
 # The original chronological solver receives diagnostic instrumentation
 # only; timing, branch order, constraints and leaf selection are unchanged.
 s=(ROOT/'scripts/cr1242_search_clock.cpp').read_text();s=s.replace('unique_ptr<State>best;','unique_ptr<State>best;unique_ptr<State>deepest;int deepest_cells=-1;')
 s=s.replace('int total=0;for(int b=0;b<M;b++)total+=len[b];','if(s.processed>deepest_cells){deepest_cells=s.processed;deepest=make_unique<State>(s);}\n int total=0;for(int b=0;b<M;b++)total+=len[b];')
 s=s.replace('o<<"}\\n";','o<<"}\\n";\n if(deepest){ofstream p(string(argv[2])+".partial");for(int b=0;b<M;b++)p<<deepest->pos[b]<<\' \';p<<\'\\n\';for(int k=0;k<nc;k++)p<<int(deepest->val[k])<<\' \';p<<\'\\n\';}')
 (ROOT/'scripts/xt1246_chrono.cpp').write_text(s)
 (ROOT/'scripts/xt1246_amortized.cpp').write_text((ROOT/'scripts/aj1241_tailfast_solver.cpp').read_text())
 for engine in ('chrono','amortized'):
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/f'scripts/xt1246_{engine}.cpp'),'-o',str(G/engine)],check=True,env=os.environ.copy())
 subprocess.run([str(G/'amortized'),'selftest'],check=True)
 import numpy as np
 tables=[];counts=collections.Counter();bi=collections.Counter();tri=collections.Counter()
 for lang in ('EN','FI'):
  ps=[]
  for b in load(R/'SOURCES1246.json')['sources']:
   if b['language']==lang and b['role']=='development':ps+=load(ROOT/b['path'])['paragraphs']
  c1=np.ones(27)*.25;c2=np.zeros((27,27));c3=np.zeros((27,27,27));c4=np.zeros((27,27,27,27))
  for p in ps:
   a=np.fromiter((ABC.index(c)for c in p),dtype=np.int64);np.add.at(c1,a,1)
   for n,cc in ((2,c2),(3,c3),(4,c4)):
    np.add.at(cc,tuple(a[j:len(a)-n+1+j]for j in range(n)),1)
  p1=c1/c1.sum();p2=(c2+15*p1)/(c2.sum(axis=-1,keepdims=True)+15);p3=(c3+15*p2)/(c3.sum(axis=-1,keepdims=True)+15);p4=(c4+15*p3)/(c4.sum(axis=-1,keepdims=True)+15);tables.append([p1,p2,p3,p4])
  un=collections.Counter();bb=collections.Counter();tt=collections.Counter()
  for p in ps:
   vals=[ABC.index(c)for c in p]
   for t,z in enumerate(vals):
    a=vals[t-2]if t>=2 else 27;b=vals[t-1]if t else 27;un[z]+=1;bb[b,z]+=1;tt[a,b,z]+=1
  out=[]
  for a in range(28):
   for b in range(28):
    bt=sum(bb[b,z]for z in range(27));nt=sum(tt[a,b,z]for z in range(27))
    for z in range(27):
     pu=(un[z]+.1)/(sum(un.values())+2.7);pb=(bb[b,z]+10*pu)/(bt+10);pt=(tt[a,b,z]+10*pb)/(nt+10);out.append(.7*pt+.2*pb+.1*pu)
  (G/f'chrono_{lang}.json').write_text(json.dumps(out))
 np.concatenate([np.log(.5*a+.5*b).ravel()for a,b in zip(*tables)]).astype('<f8').tofile(G/'amortized_lm.bin')
 a=load(G/'chrono_EN.json');b=load(G/'chrono_FI.json');(G/'chrono_lm.json').write_text(json.dumps([math.log(.5*x+.5*y)for x,y in zip(a,b)]))
 dump('ENGINES1246',dict(utc=utc(),engines=[dict(engine=e,source=pin(ROOT/f'scripts/xt1246_{e}.cpp'),binary=pin(G/e))for e in ('chrono','amortized')],objectives=[pin(G/'chrono_lm.json'),pin(G/'amortized_lm.bin')],language='Fixed0.5EN/0.5FIconditional mixture. No source language label supplied to either decoder. Only4development books train tables.',instrumentation='Chrono records deepest consistent state only; original chronology/branch/constraints and selection unchanged. Amortized is byte-identical aj1241_tailfast_solver.cpp.',amortized_variant=1))
def export(path,truth,law,rung,engine,cap,key=None,firstsat=False):
 grid,nc=schema(law);initial=[-1]*nc
 for b,row in enumerate(truth['plain']):
  for t,v in enumerate(row[:rung]):
   k=grid[b][t];assert initial[k]in(-1,v);initial[k]=v
 m=model();ww=[[*w['left'],*w['right'],w['length']]for w in laws()[law]['windows']]
 if engine=='chrono':
  nums=[1242,nc,cap,len(ww),int(key is not None),0,int(firstsat),*L]
  for z in range(27):nums+=[m['sites'][z],*m['actions'][z]]
  nums+=initial+sum(grid,[])+sum(truth['ct'],[])+sum(ww,[])
  if key is not None:nums+=key
  path.write_text(' '.join(map(str,nums))+'\n'+' '.join(format(v,'.17g')for v in load(G/'chrono_lm.json'))+'\n')
 else:
  nums=[1238,*L,nc,cap,int(key is not None),1,*(key if key is not None else[-1]*83),*initial]+sum(grid,[])+sum(truth['ct'],[])
  for z in range(27):nums+=[m['sites'][z],*m['actions'][z]]
  nums+=[len(ww)]+sum(ww,[]);path.write_text(' '.join(map(str,nums))+'\n')
def parse(path,engine,law):
 if engine=='chrono':o=load(path)
 else:
  ss=path.read_text().split();o=dict(status=ss[0],nodes=int(ss[1]),leaves=int(ss[2]),seconds=float(ss[3]),max_cells=int(ss[4]),restarts=int(ss[5]),transport_checks=int(ss[6]),matching_calls=int(ss[7]),pruned=int(ss[8]),domain_cuts=int(ss[9]))
  if o['status']=='SAT':o.update(key=list(map(int,ss[10:93])),class_values=list(map(int,ss[93:])))
 p=Path(str(path)+'.partial')
 if p.exists():
  vals=list(map(int,p.read_text().split()));o.update(partial_positions=vals[:9],partial_values=vals[9:])
 return o
def runone(e):
 clock('solver_launch',label=e['label'],engine=e['engine'],cap=e['cap']);op=G/'outputs'/(e['label']+'.json'if e['engine']=='chrono'else e['label']+'.txt');assert not op.exists()
 cmd=[str(G/e.get('binary',e['engine'])),str(ROOT/e['input']),str(op)]
 if e['engine']=='amortized':cmd.append(str(G/'amortized_lm.bin'))
 st=time.monotonic();start=utc();p=None
 try:
  with (G/'outputs'/(e['label']+'.stderr')).open('w')as err:
   p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=err,stderr=err)
   try:p.wait(timeout=e['cap']+8)
   except subprocess.TimeoutExpired:
    p.terminate()
    try:p.wait(timeout=2)
    except subprocess.TimeoutExpired:p.kill();p.wait()
    raise RuntimeError('owned child exceeded cap')
  assert p.returncode==0,(e['label'],p.returncode)
  o=parse(op,e['engine'],e['law']);ret=dict(e,start=start,end=utc(),wall_seconds=time.monotonic()-st,pid=p.pid,reaped=True,output=pin(op),status=o['status'],seconds=o['seconds'],nodes=o['nodes'],leaves=o['leaves'],max_cells=o['max_cells'])
  print('SEALED_OUTPUT',e['label'],o['status'],o['seconds'],o['max_cells'],flush=True);return ret
 finally:
  if p is not None and p.poll()is None:p.terminate();p.wait()
def batch(entries):
 assert len(entries)<=2
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:return list(ex.map(runone,entries))
def control():
 clock('native_controls_start');rows=[]
 for law in load(R/'TIELAWS1246.json')['admissible']:
  for i in range(28):
   a=load(G/'evaluator'/f'known_{law}_{i}.json');entries=[]
   for engine in ('chrono','amortized'):
    label=f'control_{law}_{i}_{engine}';ip=G/'inputs'/(label+'.txt');export(ip,a,law,0,engine,20,key=a['key'],firstsat=True);entries.append(dict(label=label,input=str(ip.relative_to(ROOT)),law=law,engine=engine,cap=20))
   for e in batch(entries):
    o=parse(ROOT/e['output']['path'],e['engine'],law);grid,nc=schema(law);z=[[o['class_values'][c]for c in row]for row in grid];assert o['status']=='SAT'and z==a['plain']and o['key']==a['key'];rows.append(dict(case=i,law=law,engine=e['engine'],exact=True,seconds=o['seconds'],output=e['output']))
  for i in range(4):
   a=load(G/'evaluator'/f'known_{law}_{i}.json');m=model();a['ct'][0][0]=next(c for c in range(83)if c not in {a['key'][s]for s in m['sites']});entries=[]
   for engine in ('chrono','amortized'):
    label=f'fault_{law}_{i}_{engine}';ip=G/'inputs'/(label+'.txt');export(ip,a,law,0,engine,20,key=a['key'],firstsat=True);entries.append(dict(label=label,input=str(ip.relative_to(ROOT)),law=law,engine=engine,cap=20))
   for e in batch(entries):assert e['status']=='UNSAT';rows.append(dict(case=i,law=law,engine=e['engine'],fault=True,rejected=True,output=e['output']))
 dump('NATIVE_CONTROLS1246',dict(utc=utc(),rows=rows,gate_credit=0));clock('native_controls_complete')
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
