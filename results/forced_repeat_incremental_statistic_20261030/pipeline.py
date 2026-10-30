import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import pathlib,json,hashlib,datetime,time,subprocess,sys,math,statistics,itertools,shutil
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent;R=P.parents[1];G=P/'generated';M=G/'mirror'
START=1793341926;END=START+14400
DOSES=[0,5,10,20,30];NAMES=[c['name'] for c in json.loads((P/'PROTOCOL.json').read_text())['candidates']]
LEN=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(enc(x))
def get(p):return json.loads(p.read_text())
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=time.time();z=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),charged_seconds=round(now-START,3),remaining_seconds=round(END-now,3))
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if now>END-600:raise TimeoutError('hard cap delivery reserve')
 return now
def node(script,src,dst,deadline):
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='489000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/script),str(src),str(dst),str(min(deadline,END-600))],env=env,check=True,timeout=max(1,min(deadline,END-600)-time.time()))
def percentile(xs,q):
 a=sorted(xs);return a[max(0,math.ceil(q*len(a))-1)]
def band(xs):return dict(median=statistics.median(xs),central95=[percentile(xs,.025),percentile(xs,.975)])
def power(z,a):
 assert len(z)==len(a)==32
 numerator=sum(k**32+32*k**31*(32-k) for y in a for k in [sum(x<y for x in z)])
 f=Fraction(numerator,32**33)
 return dict(probability=float(f),numerator=str(f.numerator),denominator=str(f.denominator),method='Exact single whole-group vs rank31-of32 empirical bootstrap')
def loo(z):return sum(x>percentile(z[:i]+z[i+1:],.95) for i,x in enumerate(z))/32
def summarize(rs,name,development_zero=None):
 groups={r['trial']:{s['level']:s['scores'][name] for s in rs if s['trial']==r['trial']} for r in rs}
 assert len(groups)==32 and all(set(g)==set(DOSES) for g in groups.values())
 z=[g[0] for g in groups.values()];arms={}
 for d in DOSES:
  a=[g[d] for g in groups.values()];arms[str(d)]={'score':band(a),'paired_increment':band([g[d]-g[0] for g in groups.values()]),'power':power(z,a)}
 mdd=next((d for d in [10,20,30] if arms[str(d)]['power']['probability']>=.8),None)
 return dict(name=name,n=32,arms=arms,MDD=mdd,zero_q95=percentile(z,.95),zero_values=z,FER_loo=loo(z),FER_confirmation=None if development_zero is None else sum(x>percentile(development_zero,.95) for x in z)/32)
def classify(x,b):return 'BELOW_NATURAL' if x<b[0] else 'EXCEEDS_NATURAL' if x>b[1] else 'WITHIN_NATURAL'
CHANGES={'EXCEEDS_NATURAL':{'Heavy':3,'Letter-dependent':-2,'Unknown':-1},'WITHIN_NATURAL':{'Heavy':-2,'Letter-dependent':1,'Context':1},'BELOW_NATURAL':{'Heavy':-3,'Letter-dependent':2,'Context':1}}
def finalize(v,eye=None,bands=None):
 if v in ['FAILED_CONTROL','STATISTIC_INSENSITIVE','SELECTION_NOT_CONFIRMED','TIME_LIMIT']:return dict(verdict=v,scoreboard={},park_through_step=551 if v!='TIME_LIMIT' else None)
 assert v=='MEASURED';k=classify(eye,bands['K0']['central95']);l=classify(eye,bands['LF4-TC6']['central95']);width=sum(b['central95'][1]-b['central95'][0] for b in bands.values());sensitive=abs(bands['K0']['median']-bands['LF4-TC6']['median'])>width or k!=l
 return dict(verdict=k,LF4_verdict=l,KEYLAW_SENSITIVE=sensitive,scoreboard={a:b*(.5 if sensitive else 1) for a,b in CHANGES[k].items()})
def render(doc):
 v=doc['final']['verdict'];lines=['# Power-first incremental repeat statistic — step 541','',f'**{v}. No readable unknown text appeared or was sought.**','', 'Start: 2026-10-30 06:32:06 UTC. Four-hour cap, one serial worker; UTC elapsed is conservatively charged as awake time. No Eye key or plaintext is fitted. The statistic is a structural proxy conditional on the pinned natural source and key laws.','']
 for key in ['controls','development','selection','confirmation','natural_bands','eye','dose','final']:
  if key in doc:lines += [key.replace('_',' ').capitalize()+':','','```json',json.dumps(doc[key],sort_keys=True,indent=2),'```','']
 lines+=['Unreached stages are NOT RUN, not zero-valued results. A failed sensitivity or confirmation branch parks forced-repeat through step 551 inclusive and changes no family weights. Natural bands are finite empirical prediction bands, not universal bounds on prose or cipher families. The owner’s 98% plus proven-equivalence recovery gate remains unchanged; this study earns no recovery credit.','']
 return '\n'.join(lines)
def write_report(doc,directory=P):
 put(directory/'REPORT_INPUT.json',doc);(directory/'REPORT.md').write_text(render(doc))
def route(ps,d,deadline):
 d.mkdir(exist_ok=False);exports=[dict(id=p['id'],S=p['S']) for p in ps];put(d/'exporter_input.json',exports)
 node('statistic.cjs',d/'exporter_input.json',d/'statistics.jsonl',deadline)
 out=[json.loads(l) for l in (d/'statistics.jsonl').read_text().splitlines()];assert len(out)==len(ps)
 for a,b in zip(ps,out):
  assert a['id']==b['id'];b.update({k:a[k] for k in ['trial','level','law','book','language','physical'] if k in a})
 put(d/'rows.json',out);return out
def generate(stage,base,laws,levels,deadline):
 d=G/stage;d.mkdir(exist_ok=False);js=[dict(id=f'{law}-{t}-{l}',trial=t,law=law,level=l) for t in range(base,base+32) for law in laws for l in levels]
 put(d/'jobs.json',js);node('worker.cjs',d/'jobs.json',d/'packets.jsonl',deadline)
 ps=[json.loads(l) for l in (d/'packets.jsonl').read_text().splitlines()];assert len(ps)==len(js)
 for t in range(base,base+32):
  for law in laws:
   gs=[p for p in ps if p['trial']==t and p['law']==law];assert len({json.dumps(p['key'],sort_keys=True) for p in gs})==1;assert len({json.dumps(p['base']) for p in gs})==1
 rs=route(ps,G/(stage+'_route'),deadline);return ps,rs
def independent(exports,primary,d):
 # Recreate exactly the seeded shuffle packets with the JS shuffle-only exporter.
 d.mkdir(exist_ok=False);put(d/'inputs.json',exports)
 cmd="const fs=require('fs'),D=require(process.argv[1]);const ps=JSON.parse(fs.readFileSync(process.argv[2]));let a=[];for(const p of ps){D.exportPacket(p);a.push(p.S);for(let i=0;i<16;i++)a.push(D.shuffle(p.S,p.id,i));}fs.writeFileSync(process.argv[3],a.map(S=>['9',...S.map(s=>s.length+' '+s.join(' '))].join('\\n')).join('\\n')+'\\n');"
 subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',cmd,str(P/'statistic.cjs'),str(d/'inputs.json'),str(d/'inputs.txt')],check=True)
 with (d/'inputs.txt').open() as inp,(d/'independent.txt').open('w') as out:subprocess.run([str(G/'independent')],stdin=inp,stdout=out,check=True,timeout=max(1,END-time.time()-600))
 vals=[[float(x) for x in l.split()] for l in (d/'independent.txt').read_text().splitlines()];assert len(vals)==17*len(exports)
 errors=[]
 for i,row in enumerate(primary):
  for a,b in zip([row['base']]+row['shuffle_bases'],vals[i*17:i*17+17]):
   assert len(a)==len(b)==8
   for j,(x,y) in enumerate(zip(a,b)):
    if abs(x-y)>1e-9*max(1,abs(x)):errors.append([row['id'],j,x,y])
 if errors:raise AssertionError(errors[:4])
 return dict(packets=len(exports),base_and_shuffle_evaluations=len(vals),components=8,mismatches=0,implementation='C++ restart-at-every-left maps versus JavaScript sliding maps; all eight raw components agree; same deterministic shuffle exports')
def codepins():return {n:pin(P/n) for n in ['PROTOCOL.json','statistic.cjs','independent.cpp','pipeline.py','worker.cjs','lf4_tc6.cjs']}
def rehearsal():
 before=clock('stage1_before');deadline=min(START+40*60,END-600)
 subprocess.run(['clang++','-O2','-std=c++17',str(P/'independent.cpp'),'-o',str(G/'independent')],check=True)
 # Synthetic fixtures only; no natural factory invoked before this control passes.
 cmd="const fs=require('fs'),D=require(process.argv[1]);const r=D.rng('fixture-zero');const S=D.LEN.map(n=>{let a=[];for(let t=0;t<n;t++){let x=r(83);while(t&&x===a[t-1])x=r(83);a.push(x);}return a;});const A=S.map(s=>s.slice());let used=new Set([A[0][24],A[1][24]]);let q=Array.from({length:83},(_,x)=>x).filter(x=>!used.has(x)).slice(0,4);for(let i=0;i<2;i++)for(let t=25;t<A[i].length;t++)A[i][t]=q[2*i+(t-25)%2];fs.writeFileSync(process.argv[2],JSON.stringify([{id:'fixture-zero',S},{id:'fixture-positive',S:A}]));"
 subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',cmd,str(P/'statistic.cjs'),str(G/'fixtures.json')],check=True)
 fixtures=get(G/'fixtures.json');rs=route(fixtures,G/'fixture_route',deadline)
 check=independent(fixtures,rs,G/'fixture_independent');witness=73*71
 assert rs[0]['scores']['top1']<witness<=rs[1]['scores']['top1']
 certificate=dict(witness={'bodies':[0,1],'starts':[25,25],'length':73,'distinct':2,'strength':71,'literal_equalities':0,'score_lower_bound':witness},zero_top1_exact_upper_bound=rs[0]['scores']['top1'],positive_top1=rs[1]['scores']['top1'],proof='All baseline windows exhaustively enumerated independently. Positive tails alternate two disjoint labels; length73 maps bijectively with2 distinct symbols, zero literal equalities and strength71. A maximal superwindow has L>=73 and strength>=71; some emitted window therefore scores>=5183. Both exceed the certified baseline bound. No source/key inference is used.',independent=check)
 put(P/'GUARANTEED_POSITIVE.json',certificate)
 # Fault routes through the same strict exporter, not a mocked scalar reader.
 bad=json.loads(json.dumps(fixtures[0]));bad['id']='fixture-fault';bad['S'][0][40]=83;put(G/'fault.json',[bad])
 try:node('statistic.cjs',G/'fault.json',G/'fault_rows.jsonl',deadline)
 except subprocess.CalledProcessError:rejected=True
 else:rejected=False
 assert rejected
 # Tiny exact oracle: n4, rank3, two empirical values. All32 choices enumerated.
 zero=[0,2];positive=[1,3];count=0
 for z in itertools.product(zero,repeat=4):
  for y in positive:count+=y>sorted(z)[2]
 formula=sum(sum(math.comb(4,j)*(sum(x<y for x in zero)/2)**j*(1-sum(x<y for x in zero)/2)**(4-j) for j in [3,4]) for y in positive)/2
 assert formula==count/32
 pwr=power([rs[0]['scores']['top1']]*32,[rs[1]['scores']['top1']]*32);assert pwr['probability']==1
 branches=[]
 for x,v in [(-1,'BELOW_NATURAL'),(.5,'WITHIN_NATURAL'),(2,'EXCEEDS_NATURAL')]:
  f=finalize('MEASURED',x,{'K0':dict(median=.5,central95=[0,1]),'LF4-TC6':dict(median=.5,central95=[0,1])});assert f['verdict']==v and not f['KEYLAW_SENSITIVE'];branches.append(f)
 for v in ['FAILED_CONTROL','STATISTIC_INSENSITIVE','SELECTION_NOT_CONFIRMED','TIME_LIMIT']:branches.append(finalize(v))
 f=finalize('MEASURED',2,{'K0':dict(median=.5,central95=[0,1]),'LF4-TC6':dict(median=2,central95=[1,3])});assert f['KEYLAW_SENSITIVE'];branches.append(f)
 doc=dict(controls={'fixture_rows':rs,'positive_certificate':certificate,'fault_rejected':True,'power':pwr,'tiny_oracle':dict(samples=32,passes=count,probability=formula),'branches':branches},final=finalize('STATISTIC_INSENSITIVE'))
 write_report(doc,G/'fixture_route');reb=G/'fixture_rebuild';reb.mkdir();loaded=get(G/'fixture_route/REPORT_INPUT.json');write_report(loaded,reb)
 assert (reb/'REPORT.md').read_bytes()==(G/'fixture_route/REPORT.md').read_bytes()
 # Re-run the actual statistic and bootstrap from serialized fixtures in empty dirs.
 rs2=route(get(G/'fixture_route/exporter_input.json'),G/'fixture_stat_rebuild',deadline);assert rs2==rs
 assert power([rs2[0]['scores']['top1']]*32,[rs2[1]['scores']['top1']]*32)==pwr
 put(P/'CONTROLS.json',dict(verdict='PASS',guaranteed_positive=certificate,fixture_scores={r['id']:r['scores'] for r in rs},fault_rejected=True,oracle=dict(samples=32,passes=count,probability=formula),finalizer_branches=branches,empty_rebuild=True))
 put(P/'IMPLEMENTATION_FREEZE.json',codepins());clock('stage1_checkpoint');assert time.time()<=deadline
def development():
 assert get(P/'CONTROLS.json')['verdict']=='PASS';before=clock('stage2_before');deadline=before+3600
 ps,rs=generate('development',541100000,['K0'],DOSES,deadline)
 summaries=[summarize(rs,n) for n in NAMES];eligible=[s for s in summaries if s['MDD'] is not None]
 selected=min(eligible,key=lambda s:(s['MDD'],s['FER_loo'],-s['arms'][str(s['MDD'])]['power']['probability'],NAMES.index(s['name']))) if eligible else None
 selection=dict(selected=None if selected is None else selected['name'],development_MDD=None if selected is None else selected['MDD'],development_FER=None if selected is None else selected['FER_loo'],verdict='STATISTIC_INSENSITIVE' if selected is None else 'DEVELOPMENT_PASS',implementation=codepins())
 put(P/'DEVELOPMENT.json',dict(candidates=summaries,physical_packets=len(ps),physical_characters=sum(p['physical']['chars'] for p in ps)))
 put(P/'SELECTION.json',selection);put(P/'DEVELOPMENT_ROWS.json',rs)
 write_report(dict(controls=get(P/'CONTROLS.json'),development=summaries,selection=selection,final=finalize('STATISTIC_INSENSITIVE') if selected is None else {'verdict':'DEVELOPMENT_PASS','scoreboard':{}}))
 clock('stage2_checkpoint');assert time.time()<=deadline
 print(json.dumps({k:selection[k] for k in ['selected','development_MDD','verdict']}),flush=True)
def confirmation():
 sel=get(P/'SELECTION.json');assert sel['verdict']=='DEVELOPMENT_PASS';before=clock('stage3_before');deadline=before+2400
 assert sel['implementation']==codepins(),'post-selection code drift'
 ps,rs=generate('confirmation',541200000,['K0'],DOSES,deadline)
 checks=independent([dict(id=p['id'],S=p['S']) for p in ps],rs,G/'confirmation_independent')
 dev=next(s for s in get(P/'DEVELOPMENT.json')['candidates'] if s['name']==sel['selected']);summary=summarize(rs,sel['selected'],dev['zero_values'])
 passed=summary['MDD'] is not None and summary['FER_confirmation']<=.10
 data=dict(summary=summary,independent=checks,physical_packets=len(ps),physical_characters=sum(p['physical']['chars'] for p in ps),MDD_shrink=None if summary['MDD'] is None else dev['MDD']-summary['MDD'],verdict='CONFIRMATION_PASS' if passed else 'SELECTION_NOT_CONFIRMED')
 put(P/'CONFIRMATION.json',data);put(P/'CONFIRMATION_ROWS.json',rs)
 doc=get(P/'REPORT_INPUT.json');doc['confirmation']=data;doc['final']=finalize('SELECTION_NOT_CONFIRMED') if not passed else dict(verdict='CONFIRMATION_PASS',scoreboard={});write_report(doc)
 clock('stage3_checkpoint');assert time.time()<=deadline
def natural():
 assert get(P/'CONFIRMATION.json')['verdict']=='CONFIRMATION_PASS';before=clock('stage4_before');deadline=before+3000
 ps,rs=generate('natural',541300000,['K0','LF4-TC6'],[0],deadline);name=get(P/'SELECTION.json')['selected']
 bands={law:band([r['scores'][name] for r in rs if r['law']==law]) for law in ['K0','LF4-TC6']};width=sum(b['central95'][1]-b['central95'][0] for b in bands.values());sep=abs(bands['K0']['median']-bands['LF4-TC6']['median'])
 data=dict(bands=bands,median_separation=sep,joint95_width=width,separation_over_joint_width=sep/width if width else None,KEYLAW_SENSITIVE=sep>width,physical_packets=len(ps),physical_characters=sum(p['physical']['chars'] for p in ps))
 put(P/'NATURAL_BANDS.json',data);put(P/'NATURAL_ROWS.json',rs);doc=get(P/'REPORT_INPUT.json');doc['natural_bands']=data;doc['final']=dict(verdict='NATURAL_BANDS_SEALED',scoreboard={});write_report(doc)
 put(P/'PRE_EYE_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),Eye_reads=0,files={n:pin(P/n) for n in ['NATURAL_BANDS.json','CONFIRMATION.json','CONFIRMATION_ROWS.json','SELECTION.json','PROTOCOL.json','pipeline.py','statistic.cjs']},finalizer_branches=get(P/'CONTROLS.json')['finalizer_branches']))
 clock('stage4_checkpoint');assert time.time()<=deadline
if __name__=='__main__':{'rehearsal':rehearsal,'development':development,'confirmation':confirmation,'natural':natural}[sys.argv[1]]()
