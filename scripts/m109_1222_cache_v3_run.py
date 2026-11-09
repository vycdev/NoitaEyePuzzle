"""Full-core replay-cache proposals, correctness controls and frozen pilots."""
from m109_1222_cache_v3_models import *
from m109_1222_readability import score
from m109_1222_root import hall,copy_precheck
import numpy as np
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);COPIES=core_copies()
defs(ROOT/'scripts/ac1217_stage2.py',{'feats','mask','physical_metrics'},globals())
def left():return(DEADLINE-dt.timedelta(minutes=20)-dt.datetime.now(dt.timezone.utc)).total_seconds()
def serial(spec,cap):
 cc=spec.get('classes',frame()[0]);neq=spec.get('neq',frame()[1]);flat=sum(cc,[]);ct=spec['ct'];crib=sum(spec.get('crib',[[-1]*len(r)for r in ct]),[])
 def vec(x):return str(len(x))+' '+' '.join(map(str,x))+'\n'
 return f"{cap} {['RARE','EIGHTH','ODD','SPACE'].index(spec['host']['activity'])} {spec.get('root_shift',0)} {spec['host']['step']} {spec['host']['index']} {0 if spec['host']['context_law']=='BILINEAR'else 1} {int(spec.get('enumerate',False))} {len(ct)}\n"+''.join(vec(r)for r in ct)+vec(flat)+vec(crib)+vec(spec.get('keys',list(range(16))))+vec(spec.get('alphabet',list(range(27))))+vec(spec.get('sigma',[]))+str(len(neq))+'\n'+''.join(f'{a} {b}\n'for a,b in neq)
def call(tag,spec,cap):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';npth=G/f'tmp/{tag}.native';assert not op.exists();write(ip,spec);npth.write_text(serial(spec,cap));r=run([str(G/'cache_v3_solver'),str(npth),str(op)],tag,cap+3);npth.unlink(missing_ok=True)
 if r['code']==0 and op.exists():o=read(op)
 else:o=dict(status='CAPPED'if r['reason']=='TIME_LIMIT'else'ERROR',seconds=r['seconds'],execution=r);write(op,o)
 if o['status']=='SAT':
  assert sorted(o['sigma'])==list(range(83));assert encode(spec['host'],o['key'],o['sigma'],o['plaintext'],spec.get('classes'),spec.get('root_shift',0))==spec['ct'];assert replay(spec['host'],o['key'],o['sigma'],o['plaintext'],spec.get('classes'),spec.get('root_shift',0))==spec['ct']
 dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),cap=cap,execution=r,sealed_before_grading=True));return o
def root(d,ct):
 start=time.monotonic();bad=copy_precheck(ct,COPIES)
 if bad:return dict(status='REJECTS',seconds=time.monotonic()-start,certificate=bad)
 rows=[]
 # The generated entrance group is S83: inactive action S, plus an active
 # transposition times S, generate the prime83cycle and a nontrivial edge.
 # Relax finite source-word reach to this full group. Only BOS naming remains
 # restricted here; all core maps/closures still receive exact bijection checks.
 for k in range(16):
  dom={g:set(range(83))for row in ct for g in row};bank={atlas(d['index'],k,0)[3*a]for a in range(27)}
  for row in ct:dom[row[0]]&=bank
  _,bad=hall(dom);rows.append(dict(key=k,survives=bad is None))
  if bad is None:return dict(status='SURVIVES',seconds=time.monotonic()-start,rows=rows,scope='NecessaryS83entrance-grouprelaxation;notacompletekeywitness.')
 return dict(status='REJECTS',seconds=time.monotonic()-start,rows=rows,certificate='BOS_HALL')
def fullplant(d,lang,seed,role,j,tag):
 pt,prov=core_source(lang,seed,role,j);k,sig=draw(seed+417,d);ct=encode(d,k,sig,pt);assert replay(d,k,sig,pt)==ct;p=G/f'answers/{tag}.json';write(p,dict(plaintext=pt,key=k,sigma=sig,ciphertext=ct,provenance=prov));return dict(host=d,ct=ct),pin(p)
def witness(d,cap=40):
 cc,neq=frame();roots=sorted(set(sum(cc,[])));adj={c:set()for c in roots}
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 rng=random.Random(1254250000+d['order']);k,sig=draw(1254251000+d['order'],d);v={}
 for c in roots:v[c]=rng.choice([a for a in range(27)if all(v.get(x)!=a for x in adj[c])])
 def calc():
  pt=[[v[c]for c in row]for row in cc];ct=encode(d,k,sig,pt);bad=[]
  for b,row in enumerate(ct):
   for t in range(1,len(row)):
    if row[t]==row[t-1]:bad.extend([cc[b][t-1],cc[b][t]])
  for(a,b),f in F.items():
   if ct[a][f]==ct[b][f]:bad.extend([cc[a][f],cc[b][f]])
  for t,z in enumerate(MASK):
   if(ct[0][t]==ct[1][t])!=z:bad.extend([cc[0][t],cc[1][t]])
  count=collections.Counter(sum(ct,[]));return len(bad)+4*(83-len(count))+sum(max(0,n-35)for n in count.values()),bad,pt,ct
 cur=calc();tick=time.monotonic();steps=0
 while time.monotonic()-tick<cap and left()>0:
  if cur[0]==0:
   metrics=physical_metrics(cur[3]);assert metrics['labels']==83 and metrics['no_doubles']and metrics['forks']and metrics['mask']and metrics['isomorphs']==18;p=G/f'answers/cache_witness_{d["order"]}.json';write(p,dict(key=k,sigma=sig,plaintext=cur[2],ct=cur[3]));return dict(status='WITNESS',seconds=time.monotonic()-tick,metrics=metrics,artifact=pin(p))
  c=rng.choice(cur[1]or roots);old=v[c];v[c]=rng.choice([a for a in range(27)if a!=old and all(v[x]!=a for x in adj[c])]);nxt=calc();temp=.3+.6*(1-steps%200/200)
  if nxt[0]<=cur[0]or rng.random()<math.exp(max(-100,(cur[0]-nxt[0])/temp)):cur=nxt
  else:v[c]=old
  steps+=1
 return dict(status='UNKNOWN_CONSTRUCTION_CAP',seconds=time.monotonic()-tick,remaining=cur[0])
def admission(d,j):
 rec=dict(name=d['name'],languages={});proof_iso=proof_diff=0;horiz=[]
 for i in range(200):
  if i%20==0:disk('cache_proof');clock('cache_proof')
  if left()<=0:return None
  lang=('EN','FI')[i%2];pt,_=core_source(lang,1254100000+j*10000000+i,'panel',i//2);k,sig=draw(1254110000+j*10000000+i,d);ct=encode(d,k,sig,pt)
  for a,t,b,u,n in COPIES:proof_iso+=pattern(ct[a][t:t+n])==pattern(ct[b][u:u+n]);proof_diff+=ct[a][t:t+n]!=ct[b][u:u+n]
 assert proof_iso==3600
 rec['proof']=dict(plants=200,core_isomorphic_pairs=proof_iso,core_nonidentical_pairs=proof_diff,all_core_clauses=True)
 # Conditional-product counting: first source-class visits have <=27outputs;
 # replays have one, with no paid cache entries. First49 are independent.
 flat=sum(frame()[0],[]);U=len(set(flat));assert len(set(flat[:49]))==49;N=16*math.factorial(83)
 for i in range(64):
  rng=random.Random(1254120000+j*10000000+i);k,sig=draw(1254120000+j*10000000+i,d);pt=[];s=0;D=list(range(83));death=None
  for t in range(49):
   if t in boundaries(0):s=0
   choices={sig[D[atlas(d['index'],k,local(0,t))[3*a+cache_context(d,s)]]]:a for a in range(27)};g=rng.randrange(83)
   if g not in choices:death=t+1;break
   a=choices[g];pt.append(a);D=[D[p]for p in action(d['activity'],k,a,d['step'])];s=advance(d,s,a)
  horiz.append(dict(seed=1254120000+j*10000000+i,unconditioned=death,conditioned=death))
 rec['counting']=dict(mechanical=16,naming=math.factorial(83),bits=math.log2(N),source_classes=U,first49_reach=27,replay_reach=1,log10_E49=math.log10(N)+49*math.log10(27/83),log10_Efull_upper=math.log10(N)+U*math.log10(27/83)+(1027-U)*math.log10(1/83),horizons=horiz,no_paid_cache_entries=True)
 for li,lang in enumerate(('EN','FI')):
  vv=[];mm=[]
  for i in range(200):
   if i%20==0:disk('cache_admission');clock('cache_admission')
   if left()<=0:return None
   pt,_=core_source(lang,1254200000+j*10000000+li*1000+i,'panel',i);k,sig=draw(1254210000+j*10000000+li*1000+i,d);ct=encode(d,k,sig,pt);vv.append(feats(ct));mm.append(mask(ct))
  a=np.asarray(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);rec['languages'][lang]=dict(n=200,joint_pass=int(np.sum(inside&mm))if ok else 0,mask_pass=sum(mm),target_misses=[z for z in range(13)if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))))
 rec['physical']=witness(d,min(40,max(.001,left())));rec['unary']=dict(status='WITNESS'if rec['physical']['status']=='WITNESS'else'UNKNOWN',scope='Acompletelegalphysicalwitnessischeckedforcross-bodyneighbour-clockFequalitybelow49.')
 if rec['physical']['status']=='WITNESS':
  ct=read(ROOT/rec['physical']['artifact']['path'])['ct'];pairs=[(a,t,b,t+1)for a in range(9)for b in range(9)if a!=b for t in range(48)if ct[a][t]==ct[b][t+1]];assert pairs;rec['unary']['cell_pair']=pairs[0]
 rec['admitted']=proof_diff==3600 and rec['physical']['status']=='WITNESS'and all(x['joint_pass']>=10 for x in rec['languages'].values());dump('TAIL_ADMISSION1222_'+str(300+j),rec);checkpoint('stage5 full-core cache proof and admission '+d['name']);return rec
def controls(d,j):
 rows=[]
 for i,lang in enumerate(('EN','FI','EN','FI')):
  tag=f'cachev2_{j}_control{i}';s,a=fullplant(d,lang,1254300000+j*10000000+i,'contrast',i,tag);truth=read(ROOT/a['path']);s.update(keys=[truth['key']],sigma=truth['sigma']);o=call(tag,s,30);assert o['status']=='SAT'and o['plaintext']==truth['plaintext'];rows.append(dict(language=lang,status='SAT',correct=1027,seconds=o['seconds']))
  if i==0:
   bad=copy.deepcopy(s);bad['crib']=truth['plaintext'];bad['ct'][0][0]=(bad['ct'][0][0]+1)%83;q=call(f'cachev2_{j}_fault',bad,30);assert q['status']=='UNSAT';bad=copy.deepcopy(s);bad.update(crib=truth['plaintext'],root_shift=1);q=call(f'cachev2_{j}_state_mutant',bad,30);assert q['status']=='UNSAT'
 dump('TAIL_CONTROLS1222_'+str(300+j),dict(rows=rows,known_legal_UNSAT=0));checkpoint('stage5 cache native full-key and fault controls '+d['name'])
def pilot(d,j):
 ix=300+j;dump('TAIL_PILOT_FREEZE1222_'+str(ix),dict(utc=utc(),host=d,cap=1800,source=pin(R/'SOURCES_REFRESH1222.json'),decoder=pin(ROOT/'scripts/m109_1222_cache_v3.cpp'),binary=pin(G/'cache_v3_solver'),serializer=pin(Path(__file__)),plant_seeds=[1254400000+j*10000000+i for i in range(2)],null_seed=1254490000+j*10000000,framing='FullISOTARGETsourceclasscache;sameframingasprospectiveEyeR.',rule='Bothplants>=1007withlegalequivalentreencryption;nullcompleteUNSATandnoreadabletext;all3outputssealedbeforeanswers.',plants_generated=0));checkpoint('stage5 cache pilot freeze '+d['name']);pushed('TAIL_PILOT_FREEZE1222_'+str(ix));entries=[]
 for i,lang in enumerate(('EN','FI')):
  tag=f'cachev2_{j}_pilot_{lang}';s,a=fullplant(d,lang,1254400000+j*10000000+i,'pilot',0,tag);entries.append((tag,s,a))
 ct,cert=null(entries[0][1]['ct'],1254490000+j*10000000,COPIES);entries.append((f'cachev2_{j}_pilot_null',dict(host=d,ct=ct),None));dump('CACHE_PILOT_INPUT1222_'+str(j),dict(answers=[a for _,_,a in entries if a],null=cert));outs=[]
 for tag,s,a in entries:outs.append(call(tag,s,1800)if left()>0 else dict(status='NOT_RUN_TIME_LIMIT',seconds=0))
 dump('TAIL_PILOT_SEAL1222_'+str(ix),dict(utc=utc(),all3outputs_before_answers=True,outputs=[pin(G/f'outputs/{tag}.json')for(tag,_,_),o in zip(entries,outs)if o['status']!='NOT_RUN_TIME_LIMIT']));plants=[]
 for(tag,s,a),o in zip(entries[:2],outs[:2]):
  g=dict(status=o['status'],seconds=o['seconds'],correct=None,success=False)
  if o['status']=='SAT':
   truth=read(ROOT/a['path']);n=sum(x==y for r,v in zip(truth['plaintext'],o['plaintext'])for x,y in zip(r,v));g.update(correct=n,success=n>=1007 and o['seconds']<=1800,equivalence_certified=True)
  plants.append(g)
 no=outs[2];readable=no['status']=='SAT'and score(no['plaintext'])['accepted_v3'];powered=all(x['success']for x in plants)and no['status']=='UNSAT'and not readable;rec=dict(name=d['name'],POWERED=powered,plants=plants,null=dict(status=no['status'],seconds=no['seconds'],readable=bool(readable)));dump('TAIL_PILOT1222_'+str(ix),rec);checkpoint('stage5 cache sealed pilot '+d['name']);return rec
def main():
 clock('cache_round_start');assert (G/'cache_v3_solver').exists()and (R/'CACHE_ORACLE1222.json').exists();old=read(R/'TAIL_SECOND_ROUND1222.json')['rows'];rows=list(old);j=0
 while left()>0:
  d=design(j);ix=300+j;dump('TAIL_PROPOSAL1222_'+str(ix),dict(utc=utc(),design=d,model=pin(ROOT/'scripts/m109_1222_cache_v3_models.py'),decoder=pin(ROOT/'scripts/m109_1222_cache_v3.cpp'),controller=pin(Path(__file__)),source=pin(R/'SOURCES_REFRESH1222.json'),target=pin(R/'ISOTARGET_RESULT1222.json'),proof_n=200,root_positives=200,admission_n_each=200,admission='Same1216numeric13targets/bands/jointthreshold;thecopyfeatureusesfrozenISOTARGETcoreclauses,notdisprovedS2windows.Sourceframingcorrectionisprospective.',pilot_cap=1800,gate='IfPOWERED,fresh4+4equalcapsmax(60,8*slowerpilot),owner98percentplusprovenequivalence;separateEyefreezeonlyafterPASS.',no_Eye_access_before_push=True));checkpoint('stage5 replay-cache proposal freeze '+d['name']);pushed('TAIL_PROPOSAL1222_'+str(ix));ad=admission(d,j)
  if ad is None:rows.append(dict(name=d['name'],status='TIME_LIMIT_ADMISSION'));break
  row=dict(name=d['name'],admitted=ad['admitted'],core_copy_contract=True)
  if ad['admitted']:
   positive=[]
   for i in range(200):
    if left()<=0:break
    if i%20==0:disk('cache_positive_root');clock('cache_positive_root')
    pt,_=core_source(('EN','FI')[i%2],1254500000+j*10000000+i,'panel',i//2);k,sig=draw(1254510000+j*10000000+i,d);ct=encode(d,k,sig,pt);r=root(d,ct);assert r['status']=='SURVIVES';positive.append(r['status'])
   if len(positive)<200:row['status']='TIME_LIMIT_ROOT';rows.append(row);break
   p=read(R/'PINS1222.json')['Eye_inherited_pin'];x=read(Path(p['path']));eye=x.get('ct',x.get('ciphertext'));packets=[eye]+[read(G/f'inputs/parent{i}.json')['ct']for i in range(8)];rr=[root(d,ct)for ct in packets];pc=dict(collections.Counter(r['status']for r in rr[1:]));row.update(Eye=rr[0]['status'],parents=pc,EYE_CONTRAST1222=(rr[0]['status']=='SURVIVES'and pc.get('REJECTS',0)>=6));dump('TAIL_ROOT1222_'+str(ix),dict(name=d['name'],Eye=row['Eye'],parents=pc,positive_controls=200,rows=rr,EYE_CONTRAST1222=row['EYE_CONTRAST1222']));checkpoint('stage5 replay-cache disclosed root '+d['name'])
   if row['Eye']=='SURVIVES'and left()>0:
    controls(d,j);pil=pilot(d,j);row['POWERED']=pil['POWERED']
    if pil['POWERED']:
     g=gated(d,300+j,pil);row['gate']=g['status']
     if g['status']=='PASS'and left()>0:eye(d,300+j,g)
  rows.append(row);dump('TAIL_SECOND_ROUND1222',dict(utc=utc(),rows=rows,continuing=left()>0));checkpoint('stage5 cache disposition '+d['name']);j+=1
 dump('TAIL_SECOND_ROUND1222',dict(utc=utc(),rows=rows,continuing=False,stopped='20minutecloseoutthreshold'));checkpoint('stage5 cache proposal loop reaches closeout')

# Reuse the owned prospective gate/actual-call controller with this exact
# native backend and full-core source adapter; no historical module initializer.
make_plant=fullplant
def grading(o,spec,ap,cap):
 if o['status']!='SAT':return dict(status=o['status'],seconds=o['seconds'],success=False,correct=None)
 a=read(ROOT/ap['path']);assert encode(spec['host'],o['key'],o['sigma'],o['plaintext'])==spec['ct'];n=sum(x==y for r,v in zip(a['plaintext'],o['plaintext'])for x,y in zip(r,v));return dict(status='SAT',seconds=o['seconds'],correct=n,total=1027,success=n>=1007 and o['seconds']<=cap,equivalence_certified=True)
text=(ROOT/'scripts/m109_1222_tail.py').read_text().replace('scripts/m109_1222_tail_decode.py','scripts/m109_1222_cache_v3.cpp')
nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name in{'gated','eye'}]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'cache_v3_gate_actual','exec'),globals())
if __name__=='__main__':main()
