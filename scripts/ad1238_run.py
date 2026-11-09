"""ACTDEC engine controls, pushed ladder, sealed grading and conditional gates."""
from ad1238_model import *
import ast

def readability_prepare():
 for bid in(11,84):shutil.copyfile(ROOT/f'generated/m111_1233/books/TRAIN{bid}.txt',G/f'books/TRAIN{bid}.txt')
 ns=globals();ns['_MODEL']=None
 for path,names in [('scripts/fs1076_readability.py',{'model'}),('scripts/m74g_1014_v3.py',{'features','independent_features'})]:
  nodes=[n for n in ast.parse((ROOT/path).read_text()).body if isinstance(n,ast.FunctionDef)and n.name in names];exec(compile(ast.Module(body=nodes,type_ignores=[]),path,'exec'),ns)
 model();assert pin(G/'lm27.npy')['sha256']==read(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json')['table']['sha256']
 dump('A27V3_1238',dict(reference=pin(ROOT/'results/marathon111_1233_20261109/A27V3_1233.json'),table=pin(G/'lm27.npy'),unchanged=True,report_only=True))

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

def parse(out,ct,law=0,kind='ENDING1',native=False):
 ss=out.read_text().split();n=5 if native else 10;r=dict(status=ss[0],nodes=int(ss[1]),leaves=int(ss[2]),native_seconds=float(ss[3]),max_depth=int(ss[4]),output=pin(out))
 if not native:r.update(restarts=int(ss[5]),transport_checks=int(ss[6]),hall_checks=int(ss[7]),beam_pruned=int(ss[8]),domain_cuts=int(ss[9]))
 if r['status']=='SAT':
  if native:assert int(ss[5])==0;n=6
  sig=list(map(int,ss[n:n+83]));vals=list(map(int,ss[n+83:]));grid,nvar=schema();assert len(vals)==nvar;z=[[vals[c]for c in row]for row in grid];p=render(z,kind);assert sorted(sig)==list(range(83))and legal(z,law)and replay(sig,p,law,kind)==ct;r.update(sigma=sig,latent=z,plaintext=p,exact_reencryption=True,source_legal=True)
 return r

def batch(entries,cap,variant=0,native=False):
 assert len(entries)<=2;clock('batch_before_launch');disk('batch_before_launch');active=[];out=[]
 try:
  for e in entries:
   wd=G/'runs'/e['label'];wd.mkdir(parents=True,exist_ok=True);ip=wd/'input.txt';op=wd/'output.txt';export(e['ct'],ip,cap,e.get('language','EN'),e.get('sigma'),e.get('prefix'),e.get('law',0),variant,native);cmd=[str(ROOT/'generated/m111_1233/bridge_solver'if native else G/'solver'),str(ip),str(op)]
   if not native:cmd.append(str(G/('lm_'+e.get('language','EN')+'.bin')))
   err=(wd/'stderr.txt').open('w');p=subprocess.Popen(cmd,cwd=wd,stdout=subprocess.DEVNULL,stderr=err,env=os.environ.copy());active.append(dict(process=p,err=err,entry=e,ip=ip,op=op,start=time.monotonic()));event('CHILDREN1238',dict(action='launch',pid=p.pid,label=e['label'],workers=len(active),native=native))
  for a in active:
   while a['process'].poll()is None:
    try:a['process'].wait(timeout=15)
    except subprocess.TimeoutExpired:clock('workers_running')
    if time.monotonic()-a['start']>cap+25:
     a['process'].terminate();a['process'].wait(timeout=5);raise RuntimeError('OWNED_CHILD_EXCEEDED_CAP')
   assert a['process'].returncode==0,(a['entry']['label'],a['process'].returncode,a['err'].name)
  for a in active:
   e=a['entry'];rr=parse(a['op'],e['ct'],e.get('law',0),e.get('kind','ENDING1'),native);rr['input']=pin(a['ip']);out.append(rr);event('CHILDREN1238',dict(action='reaped',pid=a['process'].pid,label=e['label'],code=0));a['err'].close()
 finally:
  for a in active:
   if a['process'].poll()is None:a['process'].kill();a['process'].wait();event('CHILDREN1238',dict(action='reaped',pid=a['process'].pid,label=a['entry']['label'],code=a['process'].returncode,reason='OWNED_FINALLY_CLEANUP'))
   a['err'].close()
 return out

def controls():
 pushed('RESERVATIONS1238');clock('stage1_controls_start');prepare_lm();readability_prepare();rows=[];spec=read(ROOT/'results/marathon111_1233_20261109/LATE_NATIVE_CONTROLS1233.json');oldbinary=pin(ROOT/spec['binary']['path']);assert oldbinary==spec['binary'];faults=[]
 for j,c in enumerate(spec['rows']):
  name=c['name'];case=c['case'];tag=name+'_'+str(case);a=read(ROOT/'generated/m111_1233/answers'/(tag+'.json'));ct=read(ROOT/'generated/m111_1233/inputs'/(tag+'.json'))['ct'];law=int(re.search('KLEIN(\d)',name)[1])if re.search('KLEIN(\d)',name)else (1 if name.endswith('DIGRAPH')else 0);kind=name.split('_')[-1]
  e=dict(ct=ct,sigma=a['sigma'],law=law,kind=kind,language='EN');new=batch([dict(e,label='control_new_'+str(j))],30)[0];old=batch([dict(e,label='control_old_'+str(j))],30,native=True)[0];assert new['status']==old['status']=='SAT';assert new['latent']==old['latent']==a['latent']and new['plaintext']==old['plaintext']==a['plaintext']and new['sigma']==old['sigma']==a['sigma'];rows.append(dict(case=j,name=name,characters=1027,new_status=new['status'],old_status=old['status'],exact_agreement=True,new_seconds=new['native_seconds'],old_seconds=old['native_seconds'],new_output=new['output'],old_output=old['output']))
  if j<4:
   bad=[r.copy()for r in ct];bad[1][0]=(bad[0][0]+1)%83;f=dict(e,ct=bad);x=batch([dict(f,label='fault_new_'+str(j))],30)[0];y=batch([dict(f,label='fault_old_'+str(j))],30,native=True)[0];assert x['status']==y['status']=='UNSAT';faults.append(dict(case=j,new='UNSAT',old='UNSAT',new_output=x['output'],old_output=y['output']))
 dump('ENGINE_CONTROLS1238',dict(utc=utc(),known_packets=28,characters=28*1027,rows=rows,faults=faults,solver=pin(G/'solver'),source=pin(ROOT/'scripts/ad1238_solver.cpp'),old_binary=oldbinary,gate_credit=0));clock('stage1_controls_complete');checkpoint('stage1 engine agrees on28 known packets and4 faults')

def freeze():
 pushed('ENGINE_CONTROLS1238');clock('stage1_ladder_freeze');dump('LADDER_FREEZE1238',dict(utc=utc(),model='LATE_S3_KLEIN0_ENDING1',reference=pin(ROOT/'results/marathon111_1233_20261109/LATE_FREEZE1233.json'),source=pin(R/'SOURCES1238.json'),code=[pin(ROOT/'scripts'/p)for p in('ad1238_solver.cpp','ad1238_run.py','ad1238_model.py')],solver=pin(G/'solver'),language=pin(R/'LANGUAGE1238.json'),rungs=['49','20','9','5','0','C12'],case_cap=300,workers=2,seed_plants=[1238001000000+j for j in range(4)],languages=['EN','EN','FI','FI'],null_seeds=[1238001000100,1238001000101],pairing='Four fresh development packets plus two protected-shuffle nulls reused at every rung; source/key substreams separate; C12 supplies body0 only. All36 outputs sealed before grading.',engine='All9frontiers shared domain bijection, singleton/identical-setHall and full matching; capturedS3 transports propagated by domain arc consistency; anchor state transferred early, fixed segments propagated both ways. Language beam widths64/192/512 with15/30/55percent cap restarts and body-order rotations. No source-palindrome constraints supplied.',success='>=3/4at1007/1027, all remaining differences a globalx/y/zKlein permutation, exact independent re-encryption. Nulls0A27v3 readable; bounded/pruned failure UNKNOWN. L*=lowestpoweredrung; C12 reported separately.',pilot='Only if0rung>=2/4:twofreshplants at1800s,POWERED2/2. Gate onlyPOWERED;4heldbackplants+4matchedprotectedshuffles equal1800caps,all8sealed beforegrade;>=3/4qualified,0readablenulls.',Eye='OnlygatePASS:onefrozen3600sEyeR+4parents+4contrasts; no repeat. Alternatively onlyC12>=3/4and0decoyqualifiers licenses frozenBANK1236_SP menu at300cap and45minoverall; parents first4andanySAT. All routes must retain tail and closeout time.',deadline=(START+dt.timedelta(minutes=100)).isoformat(),equivalence=pin(ROOT/'results/marathon111_1233_20261109/RARE_FIBER1233.json'),a27=pin(R/'A27V3_1238.json')));checkpoint('stage1 freeze paired300second ladder before fresh plants')

def make_case(label,seed,lang,role='development',null=False):
 a=plant(seed,lang,role);ct=encode(a['sigma'],a['latent']);cert=None
 if null:ct,cert=shuffle(ct,seed)
 ap=G/'evaluator'/(label+'.json');ip=G/'inputs'/(label+'.json');write(ap,a);write(ip,dict(ct=ct,language=lang));return dict(label=label,seed=seed,language=lang,kind='null'if null else'plant',answer=pin(ap),input=pin(ip),null_certificate=cert)

def run_cases(cases,cap,rung='0',variant=0,deadline=None):
 rows=[]
 for start in range(0,len(cases),2):
  group=cases[start:start+2];clock('case_group_start');disk('case_group_start')
  if deadline and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+60)>deadline:
   results=[dict(status='UNRUN_TIME_LIMIT',reason='Fullcasecappluscheckpointwouldexceeddeclaredstagebudget.')for _ in group]
  else:
   entries=[]
   for c in group:
    ct=read(ROOT/c['input']['path'])['ct'];prefix=[[]for _ in L]
    if rung!='0':
     a=read(ROOT/c['answer']['path']);prefix=[row[:int(rung)]for row in a['latent']]if rung!='C12'else[a['latent'][0][:12]]+[[]for _ in range(8)]
    label=c['label']+'_r'+rung+'_v'+str(variant);entries.append(dict(ct=ct,language=c['language'],prefix=prefix,label=label))
   results=batch(entries,cap,variant)
  for c,r in zip(group,results):
   label=c['label']+'_r'+rung+'_v'+str(variant);op=G/'outputs'/(label+'.json');write(op,r);rows.append(dict(c,rung=rung,variant=variant,output=pin(op),status=r['status']))
  dump('PROGRESS1238',dict(utc=utc(),rung=rung,variant=variant,completed=len(rows),rows=rows));print('GROUP',rung,variant,start,[r['status']for r in results],flush=True)
 return rows

def grade(c):
 rr=read(ROOT/c['output']['path']);g={k:rr.get(k)for k in('status','native_seconds','nodes','max_depth','leaves','restarts','transport_checks','hall_checks')};g.update(case=c['label'],rung=c['rung'],kind=c['kind'],language=c['language'],correct=0,success=False,readable=False,klein=False,exact=False)
 if rr['status']=='SAT':
  ct=read(ROOT/c['input']['path'])['ct'];assert legal(rr['latent'])and replay(rr['sigma'],rr['plaintext'])==ct;f=features(rr['plaintext']);g.update(valid=True,features=f,readable=f['accepted_v3'])
  if c['kind']=='plant':
   a=read(ROOT/c['answer']['path']);correct=sum(x==y for p,q in zip(rr['plaintext'],a['plaintext'])for x,y in zip(p,q));pi=None
   for perm in itertools.permutations((23,24,25)):
    m=list(range(27))
    for x,y in zip((23,24,25),perm):m[x]=y
    if all(m[x]==y for p,q in zip(a['latent'],rr['latent'])for x,y in zip(p,q)):pi=list(perm);break
   g.update(correct=correct,exact=correct==1027,klein=pi is not None,klein_permutation=pi,success=correct>=1007 and pi is not None,differences=1027-correct,differences_certified=pi is not None)
 return g

def summarize(rows):
 out=[]
 for rung in dict.fromkeys(r['rung']for r in rows):
  ss=[r for r in rows if r['rung']==rung];pp=[r for r in ss if r['kind']=='plant'];nn=[r for r in ss if r['kind']=='null'];out.append(dict(rung=rung,plants_at98=sum(r['success']for r in pp),exact=sum(r['exact']for r in pp),plants=len(pp),readable_nulls=sum(r['readable']for r in nn),nulls=len(nn),correct=[r['correct']for r in pp],statuses=dict(collections.Counter(r['status']for r in ss)),powered=sum(r['success']for r in pp)>=3 and all(r['status']!='UNRUN_TIME_LIMIT'and not r['readable']for r in nn)))
 return out

def ladder():
 pushed('LADDER_FREEZE1238');clock('stage1_ladder_start');readability_prepare();sp=read(R/'LADDER_FREEZE1238.json');cases=[make_case('dev'+str(j),s,lang)for j,(s,lang)in enumerate(zip(sp['seed_plants'],sp['languages']))]+[make_case('null'+str(j),s,('EN','FI')[j],null=True)for j,s in enumerate(sp['null_seeds'])];write(G/'cases.json',cases);outputs=[];deadline=START+dt.timedelta(minutes=85)
 for rung in sp['rungs']:outputs+=run_cases(cases,300,rung,deadline=deadline)
 dump('LADDER_SEAL1238',dict(utc=utc(),outputs=outputs,answer_reveal_after_this_checkpoint=True));checkpoint('stage1 seal all36 ladder outputs before grading');rows=[grade(c)for c in outputs];summary=summarize(rows);dump('LADDER1238',dict(utc=utc(),rows=rows,summary=summary,gate_credit=0));checkpoint('stage1 paired ladder grades');print('LADDER',summary,flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
