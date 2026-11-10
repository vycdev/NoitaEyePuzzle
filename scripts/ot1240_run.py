"""ACTDEC engine controls, pushed ladder, sealed grading and conditional gates."""
from ot1240_model import *
import ast

def readability_prepare():
 for bid in(11,84):shutil.copyfile(ROOT/f'generated/m111_1233/books/TRAIN{bid}.txt',G/f'books/TRAIN{bid}.txt')
 ns=globals();ns['_MODEL']=None
 for path,names in [('scripts/fs1076_readability.py',{'model'}),('scripts/m74g_1014_v3.py',{'features','independent_features'})]:
  nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
 model();assert pin(G/'lm27.npy')['sha256']==read(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json')['table']['sha256']
 dump('A27V3_1240',dict(reference=pin(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json'),table=pin(G/'lm27.npy'),unchanged=True,report_only=True))

def export(ct,path,cap,lang='EN',sigma=None,prefix=None,law=0,variant=0,native=False):
 grid,nvar=schema();initial=[-1]*nvar
 for b,row in enumerate(prefix or [[]for _ in L]):
  for t,v in enumerate(row):
   cl=grid[b][t];assert initial[cl]in(-1,v);initial[cl]=v
 sig=sigma if sigma is not None else[-1]*83
 if native:nums=[1233,*L,nvar,1,cap,int(sigma is not None),0,0,*sig,*initial,0]
 else:nums=[1238,*L,nvar,cap,int(sigma is not None),variant,*sig,*initial]
 nums+=sum(grid,[])+sum(ct,[])
 for site,p,_ in actions(law):nums+=[site,*p]
 if not native:
  nums+=[len(windows())]
  for w in windows():nums += [w['i'],w['start'],w['j'],w['other_start'],w['length']]
 path.write_text(' '.join(map(str,nums))+'\n')

def parse(out,ct,law=0,kind='ENDING1',native=False,single=False):
 ss=out.read_text().split();n=5 if native else 10;r=dict(status=ss[0],nodes=int(ss[1]),leaves=int(ss[2]),native_seconds=float(ss[3]),max_depth=int(ss[4]),output=pin(out))
 if not native:r.update(restarts=int(ss[5]),transport_checks=int(ss[6]),hall_checks=int(ss[7]),beam_pruned=int(ss[8]),domain_cuts=int(ss[9]))
 if r['status']=='SAT':
  if native:assert int(ss[5])==0;n=6
  sig=list(map(int,ss[n:n+83]));vals=list(map(int,ss[n+83:]));grid,nvar=schema();assert len(vals)==nvar;z=[[vals[c]for c in row]for row in grid];p=render(z,kind);assert sorted(sig)==list(range(83))and legal(z,law,bridge='single'if single else'full')and replay(sig,p,law,kind)==ct;r.update(sigma=sig,latent=z,plaintext=p,exact_reencryption=True,source_legal=True)
 return r


def batch(entries,cap,variant=0):
 assert len(entries)<=2;clock('batch_before_launch');disk('batch_before_launch');active=[];out=[];lastdisk=time.monotonic()
 try:
  for e in entries:
   wd=G/'runs'/e['label'];wd.mkdir(parents=True,exist_ok=True);ip=wd/'input.txt';op=wd/'output.txt';export(e['ct'],ip,cap,e.get('language','EN'),e.get('sigma'),e.get('prefix'),e.get('law',0),variant);binary=G/e.get('solver','solver');cmd=[str(binary),str(ip),str(op),str(G/('lm_'+e.get('language','EN')+'.bin'))];err=(wd/'stderr.txt').open('w');p=subprocess.Popen(cmd,cwd=wd,stdout=subprocess.DEVNULL,stderr=err,env=os.environ.copy());active.append(dict(process=p,err=err,entry=e,ip=ip,op=op,start=time.monotonic(),killed=False));event('CHILDREN1240',dict(action='launch',pid=p.pid,label=e['label'],workers=len(active),binary=pin(binary)))
  while any(a['process'].poll()is None for a in active):
   for a in active:
    p=a['process'];remaining=cap-(time.monotonic()-a['start'])
    if p.poll()is None:
     if remaining<=0:p.terminate();p.wait(timeout=5);a['killed']=True
     else:
      try:p.wait(timeout=min(5,remaining))
      except subprocess.TimeoutExpired:pass
   clock('workers_running')
   if time.monotonic()-lastdisk>=590:disk('10minute_children');lastdisk=time.monotonic()
  for a in active:
   e=a['entry'];elapsed=time.monotonic()-a['start']
   if a['killed']:rr=dict(status='CAPPED',native_seconds=cap,wall_seconds=elapsed,nodes=0,leaves=0,max_depth=0,watchdog=True)
   else:
    assert a['process'].returncode==0,(e['label'],a['process'].returncode,a['err'].name);rr=parse(a['op'],e['ct'],e.get('law',0),e.get('kind','ENDING1'),single=e.get('single',False));rr['wall_seconds']=elapsed
   rr['input']=pin(a['ip']);out.append(rr);event('CHILDREN1240',dict(action='reaped',pid=a['process'].pid,label=e['label'],code=a['process'].returncode,watchdog=a['killed']));a['err'].close()
 finally:
  for a in active:
   if a['process'].poll()is None:a['process'].kill();a['process'].wait();event('CHILDREN1240',dict(action='reaped',pid=a['process'].pid,label=a['entry']['label'],code=a['process'].returncode,reason='OWN_FINALLY'))
   a['err'].close()
 return out

def controls(solver='solver'):
 clock('controls_'+solver);rows=[];faults=[]
 spec=read(ROOT/'results/marathon111_1233_20261109/LATE_NATIVE_CONTROLS1233.json')
 for j,c in enumerate(spec['rows']):
  name=c['name'];case=c['case'];tag=name+'_'+str(case);a=read(ROOT/'generated/m111_1233/answers'/(tag+'.json'));ct=read(ROOT/'generated/m111_1233/inputs'/(tag+'.json'))['ct'];m=re.search('KLEIN(\d)',name);law=int(m[1])if m else(1 if name.endswith('DIGRAPH')else 0);kind=name.split('_')[-1];e=dict(ct=ct,sigma=a['sigma'],law=law,kind=kind,language='EN',solver=solver,label=solver+'_control'+str(j),single='single'in solver);r=batch([e],30)[0];assert r['status']=='SAT'and r['latent']==a['latent']and r['plaintext']==a['plaintext']and r['sigma']==a['sigma'];rows.append(dict(case=j,name=name,exact_agreement=True,seconds=r['native_seconds'],output=r['output']))
  if j<4:
   bad=[row.copy()for row in ct];bad[1][0]=(bad[0][0]+1)%83;r=batch([dict(e,ct=bad,label=solver+'_fault'+str(j))],30)[0];assert r['status']=='UNSAT';faults.append(dict(case=j,status='UNSAT',output=r['output']))
 dump('CONTROLS1240_'+solver,dict(utc=utc(),known_packets=28,characters=28756,rows=rows,faults=faults,source=pin(ROOT/'scripts'/('ot1240_'+solver+'.cpp')),binary=pin(G/solver)));checkpoint('28 packet replay and4 faults '+solver)

def make_case(label,seed,lang,index=0,role='development',null=False,single=False):
 a=None
 for attempt in range(32):
  a=plant(seed+attempt,lang,role,single_card=single,book_index=index)
  if a is not None:break
 assert a is not None,('SOURCE_DRAW_CAP',label)
 ct=encode(a['sigma'],a['latent']);cert=None
 if null:ct,cert=shuffle(ct,seed)
 ap=G/'evaluator'/(label+'.json');ip=G/'inputs'/(label+'.json');write(ap,a);write(ip,dict(ct=ct,language=lang,opening=a['opening']));return dict(label=label,seed=seed,draw_seed=a['seed'],attempts=attempt+1,language=lang,kind='null'if null else'plant',single=single,answer=pin(ap),input=pin(ip),null_certificate=cert)

def matched_null(c,label,seed):
 x=read(ROOT/c['input']['path']);ct,cert=shuffle(x['ct'],seed);ip=G/'inputs'/(label+'.json');write(ip,dict(x,ct=ct));return dict(c,label=label,kind='null',input=pin(ip),null_seed=seed,paired_with=c['label'],null_certificate=cert)

def run_cases(cases,cap,rung,solver='solver',variant=0):
 rows=[]
 for start in range(0,len(cases),2):
  group=cases[start:start+2];entries=[]
  for c in group:
   x=read(ROOT/c['input']['path']);prefix=[]
   if rung!='0':
    a=read(ROOT/c['answer']['path']);n=int(rung[2:])if rung.startswith('OT')else int(rung);prefix=[row[:n]for row in a['latent']]
   entries.append(dict(ct=x['ct'],language=c['language'],prefix=prefix,solver=solver,single=c['single'],label=c['label']+'_'+rung+'_'+solver))
  results=batch(entries,cap,variant)
  for c,r in zip(group,results):
   op=G/'outputs'/(c['label']+'_'+rung+'_'+solver+'.json');write(op,r);rows.append(dict(c,rung=rung,solver=solver,variant=variant,output=pin(op),status=r['status']))
  dump('PROGRESS1240',dict(utc=utc(),rung=rung,solver=solver,rows=rows));print('GROUP',rung,solver,start,[r['status']for r in results],flush=True)
 return rows

def grade(c):
 rr=read(ROOT/c['output']['path']);g={k:rr.get(k)for k in('status','native_seconds','nodes','max_depth','leaves','restarts','transport_checks','hall_checks','watchdog')};g.update(case=c['label'],rung=c['rung'],kind=c['kind'],language=c['language'],correct=0,owner=False,strict=False,readable=False,klein=False,exact=False)
 if rr['status']=='SAT':
  ct=read(ROOT/c['input']['path'])['ct'];bridge='single'if c['single']else'full';assert legal(rr['latent'],bridge=bridge)and replay(rr['sigma'],rr['plaintext'])==ct;f=features(rr['plaintext']);g.update(valid=True,features=f,readable=f['accepted_v3'])
  if c['kind']=='plant':
   a=read(ROOT/c['answer']['path']);assert legal(a['latent'],bridge=bridge)and replay(a['sigma'],a['plaintext'])==ct;diff=[dict(body=b,position=t,planted=x,candidate=y)for b,(p,q)in enumerate(zip(a['plaintext'],rr['plaintext']))for t,(x,y)in enumerate(zip(p,q))if x!=y];correct=1027-len(diff);pi=None
   for perm in itertools.permutations((23,24,25)):
    m=list(range(27))
    for x,y in zip((23,24,25),perm):m[x]=y
    if all(m[x]==y for p,q in zip(a['latent'],rr['latent'])for x,y in zip(p,q)):pi=list(perm);break
   certificate=dict(case=c['label'],rung=c['rung'],both_source_legal=True,candidate_key=rr['sigma'],planted_key=a['sigma'],ciphertext_SHA=hashlib.sha256(json.dumps(ct).encode()).hexdigest(),candidate_replay_exact_1027=True,planted_replay_exact_1027=True,differences=diff,rule='The whole alternative plaintext with the explicit legal key exactly re-encrypts every cell of the same ciphertext. This certifies each listed difference as jointly in the model ciphertext-equivalence class; no claim each is separately editable.')
   cp=G/'evaluator'/(c['label']+'_'+c['rung']+'_'+c['solver']+'_equivalence.json');write(cp,certificate);g.update(correct=correct,exact=correct==1027,klein=pi is not None,klein_permutation=pi,owner=correct>=1007,strict=correct>=1007 and pi is not None,differences=len(diff),differences_certified=True,certificate=pin(cp))
 return g

def summarize(rows):
 out=[]
 for rung in dict.fromkeys(r['rung']for r in rows):
  ss=[r for r in rows if r['rung']==rung];pp=[r for r in ss if r['kind']=='plant'];nn=[r for r in ss if r['kind']=='null'];owner=sum(r['owner']for r in pp);out.append(dict(rung=rung,owner=owner,strict=sum(r['strict']for r in pp),exact=sum(r['exact']for r in pp),plants=len(pp),readable_nulls=sum(r['readable']for r in nn),nulls=len(nn),correct=[r['correct']for r in pp],statuses=dict(collections.Counter(r['status']for r in ss)),powered=owner>=3 and len(nn)>0 and not any(r['readable']for r in nn)))
 return out

def freeze_stage(name,seed,solver='solver',rungs=('OT12','OT9'),role='development',single=False,cap=300):
 clock(name+'_freeze');disk(name+'_freeze');dump(name+'_FREEZE1240',dict(utc=utc(),name=name,model='LATE_S3_KLEIN0_ENDING1_'+('single_matching_card'if single else'full_prefix_product'),reference=pin(ROOT/'results/actdec_1238_20261109'/('TAIL_FREEZE1238.json'if single else'LADDER_FREEZE1238.json')),source=pin(R/'SOURCES1240.json'),code=[pin(ROOT/'scripts'/p)for p in('ot1240_model.py','ot1240_run.py','ot1240_'+solver+'.cpp')],binary=pin(G/solver),language=pin(R/'LANGUAGE1240.json'),rungs=rungs,role=role,seed=seed,languages=['EN','EN','FI','FI'],book_indices=[0,1,0,1],nulls=4 if name=='GATE'else 2,cap=cap,workers=2,single=single,success='Owner:>=1007/1027 correct and entire candidate plus legal key independently re-encrypts all1027cells to exactly the planted ciphertext; both source legality checks. Report stricter single globalxyzKlein permutation separately. POWERED/PASS>=3/4and0A27v3readablenulls.3/4marginal. All outputs sealed/pushed before grading.',opening='12natural paragraph characters perbody joined within each own book by corrected1236five-branch rule, no engineering opening. Unknown suffix follows disclosed1238editedcopy/neutralword prior. OT9 truncates same natural opening.',source_draw_limit=32,solver_answers='Only ciphertext/model/knownprefix in solver working directory; full answers evaluator separate. This is serialization audit, not OS isolation. Caps/pruned failures UNKNOWN.',A27=pin(R/'A27V3_1240.json'),Eye='No Eye fit before GATEPASS; only prospective frozenBANK1236_SPpaireddecoys+4parents menu afterward.'))
 checkpoint(name+' freeze before fresh plants')

def stage(name,solver='solver'):
 pushed(name+'_FREEZE1240');clock(name+'_start');readability_prepare();sp=read(R/(name+'_FREEZE1240.json'));cases=[]
 for j,(lang,index)in enumerate(zip(sp['languages'],sp['book_indices'])):cases.append(make_case(name.lower()+str(j),sp['seed']+j*100,lang,index,sp['role'],single=sp['single']))
 for j in range(sp['nulls']):
  if name=='GATE':cases.append(matched_null(cases[j],name.lower()+'null'+str(j),sp['seed']+10000+j*100))
  else:cases.append(make_case(name.lower()+'null'+str(j),sp['seed']+10000+j*100,('EN','FI')[j%2],j//2,sp['role'],null=True,single=sp['single']))
 write(G/(name+'_cases.json'),cases);outputs=[]
 for rung in sp['rungs']:outputs+=run_cases(cases,sp['cap'],rung,solver)
 dump(name+'_SEAL1240',dict(utc=utc(),outputs=outputs,all_sealed_before_grading=True));checkpoint(name+' seal all outputs before grading');rows=[grade(c)for c in outputs];summary=summarize(rows);dump(name+'1240',dict(utc=utc(),rows=rows,summary=summary,elapsed=clock(name+'_complete')));checkpoint(name+' grades and stage checkpoint');print(name,json.dumps(summary),flush=True)

def setup():
 pushed('RESERVATIONS1240');clock('setup');prepare_lm();readability_prepare();assert hashlib.sha256((G/'pins/ad1238_solver.cpp').read_bytes()).hexdigest()==pin(ROOT/'scripts/ot1240_solver.cpp')['sha256'];subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ot1240_solver.cpp'),'-o',str(G/'solver')],env=os.environ.copy(),check=True);controls()

if __name__=='__main__':
 if sys.argv[1]=='setup':setup()
 elif sys.argv[1]=='freeze':freeze_stage(sys.argv[2],int(sys.argv[3]),sys.argv[4]if len(sys.argv)>4 else'solver',tuple(sys.argv[5].split(','))if len(sys.argv)>5 else('OT12','OT9'),role='held_back_gate'if sys.argv[2]=='GATE'else'development')
 elif sys.argv[1]=='stage':stage(sys.argv[2],sys.argv[3]if len(sys.argv)>3 else'solver')
