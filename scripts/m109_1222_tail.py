"""Deadline-bounded second proposal round; every packet follows its freeze."""
from m109_1222_tail_decode import *
from m109_1222_tail_models import design
from m109_1222_tail_sources import TREE,MASK,fork
from m109_1222_readability import score
import numpy as np
NAMS,F,E=geometry();CELLS=np.asarray(eligible(9,F,E));AA,BB,TT,DD=CELLS.T
TARGET=np.asarray([50,3,8,12,16,9,2,28,22,4,29,17,18]);ORDER=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','A_B','B_B','isomorphs']
defs(ROOT/'scripts/ac1217_stage2.py',{'feats','mask','physical_metrics','unary','source_geometry','witness'},globals())
def remaining():return(DEADLINE-dt.timedelta(minutes=20)-dt.datetime.now(dt.timezone.utc)).total_seconds()
def core_copies():return[(c['i'],c['start'],c['j'],c['other_start'],c['length'])for c in read(R/'ISOTARGET_RESULT1222.json')['kept']]
def core_source(lang,seed,role,j):
 # Use the same literal source-equality framing for pilot/gate and Eye R.
 # Corpus-derived source is patched only to the frozen union classes; this
 # is a synthetic copied-text prior, not a claim of uninterrupted prose.
 raw,prov=source_packet(lang,seed,book=book(lang,role,j));ns=dict(L=L,TREE=TREE,COPIES=core_copies(),MASK=MASK,itertools=itertools);defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},ns);cc,neq=ns['union_geometry']();adj=collections.defaultdict(set)
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 vals={};rng=random.Random(seed+900000)
 for b,row in enumerate(cc):
  for t,c in enumerate(row):
   if c in vals:continue
   a=raw[b][t]
   if any(vals.get(z)==a for z in adj[c]):a=rng.choice([v for v in range(27)if all(vals.get(z)!=v for z in adj[c])])
   vals[c]=a
 pt=[[vals[c]for c in row]for row in cc];assert all(pt[a][t+i]==pt[b][u+i]for a,t,b,u,n in core_copies()for i in range(n));return pt,prov
def null(ct,seed,copies):
 fixed=[set(range(max(fork(min(b,j),max(b,j))for j in range(9)if j!=b)+1))for b in range(9)]
 for b in(0,1):fixed[b].update(range(49))
 for a,t,b,u,n in copies:
  for c,s in((a,t),(b,u)):fixed[c].update(range(max(0,s-1),min(L[c],s+n+1)))
 rng=random.Random(seed);out=copy.deepcopy(ct)
 for b,row in enumerate(ct):
  t=0
  while t<len(row):
   if t in fixed[b]:t+=1;continue
   end=t+1
   while end<len(row)and end not in fixed[b]:end+=1
   chunks=[row[v:min(v+4,end)]for v in range(t,end,4)];rng.shuffle(chunks);out[b][t:end]=sum(chunks,[]);t=end
 checks=dict(lengths=list(map(len,out))==L,histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,out)),locked=all(ct[b][t]==out[b][t]for b in range(9)for t in fixed[b]));changes=sum(a!=b for r,s in zip(ct,out)for a,b in zip(r,s));assert all(checks.values())and changes>0
 return out,dict(seed=seed,checks=checks,changes=changes,law='1219/sk1205structuralshuffleadaptedonlytothefrozenexactcoreclauses;unconditionalnullnofilteringbyreadability.')
def make_plant(d,lang,seed,role,j,tag,core=True):
 pt,prov=core_source(lang,seed,role,j)if core else source_packet(lang,seed,book=book(lang,role,j));k,sigma=draw(seed+734,d);ct=encode(d,k,sigma,pt);assert replay(d,k,sigma,pt)==ct;p=G/f'answers/{tag}.json';write(p,dict(plaintext=pt,key=k,sigma=sigma,ciphertext=ct,provenance=prov,source='coreunionpatchednatural'if core else'inheritedcontrolledcopyprior'));return dict(host=d,ct=ct,copies=core_copies()if core else COPIES),pin(p)
def grading(o,spec,ap,cap):
 if o['status']!='SAT':return dict(status=o['status'],seconds=o['seconds'],success=False,correct=None)
 a=read(ROOT/ap['path']);assert encode(spec['host'],o['key'],o['sigma'],o['plaintext'])==spec['ct'];assert replay(spec['host'],o['key'],o['sigma'],o['plaintext'])==spec['ct'];assert encode(spec['host'],a['key'],a['sigma'],a['plaintext'])==spec['ct'];correct=sum(x==y for r,s in zip(o['plaintext'],a['plaintext'])for x,y in zip(r,s));return dict(status='SAT',seconds=o['seconds'],correct=correct,total=1027,success=correct>=1007 and o['seconds']<=cap,equivalence_certified=True,certificate='Bothcompletelegalplaintext/keywitnessesre-encryptall9messagestoidenticalciphertext.',features=score(o['plaintext']))
def freeze(d,j):
 dump('TAIL_PROPOSAL1222_'+str(j),dict(utc=utc(),design=d,repair_of=pin(R/'DEATH_CERTIFICATES1222.json'),source_reservation=pin(R/'RESERVATIONS_REFRESH1222.json'),sources=pin(R/'SOURCES_REFRESH1222.json'),model=pin(ROOT/'scripts/m109_1222_tail_models.py'),root=pin(ROOT/'scripts/m109_1222_tail_root.py'),decoder=pin(ROOT/'scripts/m109_1222_tail_decode.py'),controller=pin(Path(__file__)),proof_n=200,admission_n_each=200,root_positive_n=200,count_horizons=64,seeds=dict(proof=1222700000+j*10000,admission=1222800000+j*10000,root=1222900000+j*10000,pilot=1223000000+j*10000,gate=1223100000+j*10000),pilot=dict(n_EN=1,n_FI=1,n_null=1,cap=1800,framing='exactISOTARGETliteralplaintextties;sourceunionpatchedcorpus'),gate='Fresh4+4onlyifpilotPOWERED;cap=max(60,8*slowerplantpilot);samecoreframinganddecoderasEyeR;alloutputssealedbeforereveal;owner98percentplusprovenequivalence>=3of4andallnullscompleteUNSATwithnoreadabletext.',Eye='DisclosedStage2miniEye+8sealed959parentsonlyafterthisfreezepushed. IfPASS, separateFREEZEbeforeone3600sEyeRwith4parentsand4legalcontrastsequalcap.',counting='N=16*83!;exactcausalreach27;Nupperboundsaliasclasses;E49>=1andEfull<=1e-6.',selection='Root-rejecteddesignsarenotretainedforrecovery. Rootsurvivalnecessaryonly;noEyecontrastrequirementadded.',cutoff=(DEADLINE-dt.timedelta(minutes=20)).isoformat()))
 checkpoint('stage5 second-round proposal freeze '+d['name']);pushed('TAIL_PROPOSAL1222_'+str(j))
def proof_admission(d,j):
 base=1222700000+j*10000;different=0;minimum=34
 for i in range(200):
  if i%25==0:disk('tail_copy_proof');clock('tail_copy_proof')
  if remaining()<=0:return None
  lang=('EN','FI')[i%2];pt,_=source_packet(lang,base+i,book=book(lang,'panel',i//2));k,sigma=draw(base+1000+i,d);ct=encode(d,k,sigma,pt);assert replay(d,k,sigma,pt)==ct
  for a,t,b,u,n in COPIES:
   x,y=ct[a][t:t+n],ct[b][u:u+n];assert pattern(x)==pattern(y)and x!=y;different+=1;minimum=min(minimum,sum(v!=w for v,w in zip(x,y)))
 N=16*math.factorial(83);horiz=[]
 for i in range(64):
  rng=random.Random(base+2000+i);k=rng.randrange(16);sigma=rng.sample(range(83),83);off=0;death=None
  for b,n in enumerate(L):
   pp=[];s=0;h=0
   for t in range(n):
    off+=1
    if t in boundaries(b):s=0
    if t==49:h=digest(d['digest'],pp)
    choices={sigma[emit(d,k,b,t,s,a,h)]:a for a in range(27)};assert len(choices)==27;g=rng.randrange(83)
    if g not in choices:death=off;break
    a=choices[g];pp.append(a);s=advance(d,s,a)
   if death is not None:break
  horiz.append(dict(seed=base+2000+i,unconditioned=death,conditioned=death))
 rec=dict(name=d['name'],proof=dict(plants=200,isomorphic_pairs=3600,nonidentical_pairs=different,min_differences=minimum),counting=dict(paid_bits=math.log2(N),mechanical=16,naming=math.factorial(83),alias_upper=N,exact_reach=27,log10_E49=math.log10(N)+49*math.log10(27/83),log10_Efull=math.log10(N)+1027*math.log10(27/83),horizons=horiz),languages={})
 for li,lang in enumerate(('EN','FI')):
  vals=[];masks=[]
  for i in range(200):
   if i%40==0:disk('tail_admission');clock('tail_admission')
   if remaining()<=0:return None
   seed=1222800000+j*10000+li*1000+i;pt,_=source_packet(lang,seed,book=book(lang,'panel',i));k,sigma=draw(seed+9000,d);ct=encode(d,k,sigma,pt);vals.append(feats(ct));masks.append(mask(ct))
  a=np.asarray(vals);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);rec['languages'][lang]=dict(n=200,joint_pass=int(np.sum(inside&masks))if ok else 0,target_misses=[ORDER[z]for z in range(13)if not lo[z]<=TARGET[z]<=hi[z]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))))
 rec['unary']=unary(d);rec['physical']=witness(d,cap=min(45,max(.001,remaining())));rec['admitted']=rec['unary']['status']=='WITNESS'and rec['physical']['status']=='WITNESS'and all(v['joint_pass']>=10 for v in rec['languages'].values());dump('TAIL_ADMISSION1222_'+str(j),rec);checkpoint('stage5 second-round copy proof and admission '+d['name']);return rec
def screen(d,j):
 controls=[]
 for i in range(200):
  if i%10==0:disk('tail_root_positive');clock('tail_root_positive')
  if remaining()<=0:return None
  lang=('EN','FI')[i%2];seed=1222900000+j*10000+i;pt,_=source_packet(lang,seed,book=book(lang,'panel',i//2));k,sigma=draw(seed+5000,d);ct=encode(d,k,sigma,pt);r,dom=keyroot(d,k,ct,COPIES);inv={g:z for z,g in enumerate(sigma)};assert r['status']=='SURVIVES'and all(inv[g]in v for g,v in dom.items());r=root(d,ct,COPIES,True);assert r['status']=='SURVIVES';controls.append(r['seconds'])
 # Authorized disclosed mini-Stage2cohort, under the already pushed proposal.
 p=read(R/'PINS1222.json')['Eye_inherited_pin'];x=read(Path(p['path']));ct=x.get('ct',x.get('ciphertext'));parents=[read(G/f'inputs/parent{i}.json')['ct']for i in range(8)];rows=[]
 for name,packet in[('Eye',ct)]+[(f'parent{i}',v)for i,v in enumerate(parents)]:
  disk('tail_root:'+name);r=root(d,packet,core_copies(),True);op=G/f'outputs/tailmini_{j}_{name}_root.json';write(op,r);rows.append(dict(packet=name,status=r['status'],seconds=r['seconds'],certificate=next((x for x in r['rows']if x.get('constraint')),None),artifact=pin(op)))
 eye=rows[0]['status'];pc=collections.Counter(r['status']for r in rows[1:]);contrast=(eye=='SURVIVES'and pc['REJECTS']>=6)or(eye=='REJECTS'and pc['SURVIVES']>=6);rec=dict(name=d['name'],Eye=eye,parents=dict(pc),EYE_CONTRAST1222=contrast,positive_controls=200,rows=rows,positive_seconds=sum(controls));dump('TAIL_ROOT1222_'+str(j),rec);checkpoint('stage5 second-round root screen '+d['name']);return rec
def controlled(d,j):
 rows=[]
 for i,lang in enumerate(('EN','FI','EN','FI')):
  if remaining()<=0:return False
  tag=f'tailmini_{j}_control{i}';spec,ap=make_plant(d,lang,1222950000+j*10000+i,'contrast',i,tag);a=read(ROOT/ap['path']);spec.update(keys=[a['key']],sigma=a['sigma']);o=call(tag,spec,90);assert o['status']!='UNSAT','KNOWN_LEGAL_UNSAT_STOP';assert o['status']=='SAT'and o['plaintext']==a['plaintext'];rows.append(dict(language=lang,status='SAT',correct=1027,seconds=o['seconds']))
  if i==0:
   bad=copy.deepcopy(spec);bad['crib']=a['plaintext'];bad['ct'][0][0]=(bad['ct'][0][0]+1)%83;o=call(f'tailmini_{j}_fault',bad,90);assert o['status']=='UNSAT';rows.append(dict(control='fault',status=o['status'],seconds=o['seconds']))
   bad=copy.deepcopy(spec);bad['crib']=a['plaintext'];bad['root_state']=2;o=call(f'tailmini_{j}_state_mutant',bad,90);assert o['status']=='UNSAT';rows.append(dict(control='state_mutant',status=o['status'],seconds=o['seconds']))
 dump('TAIL_CONTROLS1222_'+str(j),dict(name=d['name'],rows=rows,known_legal_UNSAT=0));checkpoint('stage5 second-round exact decoder controls '+d['name']);return True
def pilot(d,j):
 dump('TAIL_PILOT_FREEZE1222_'+str(j),dict(utc=utc(),host=d,cap=1800,plant_seeds=[1223000000+j*10000+i for i in range(2)],null_seed=1223090000+j*10000,decoder=pin(ROOT/'scripts/m109_1222_tail_decode.py'),framing='sameexactcoreliteralplaintexttiesasEyeR;corpus-derivedunionpatchedsynthetictext',success='Bothplants>=1007withcompletelegalre-encryption;nullcompleteUNSATnoreadabletext;all3outputssealedbeforeanswers.',fresh_plants_generated=0));checkpoint('stage5 second-round pilot freeze '+d['name']);pushed('TAIL_PILOT_FREEZE1222_'+str(j));entries=[]
 for i,lang in enumerate(('EN','FI')):
  tag=f'tailmini_{j}_pilot_{lang}';s,ap=make_plant(d,lang,1223000000+j*10000+i,'pilot',0,tag);entries.append((tag,s,ap))
 nu,cert=null(entries[0][1]['ct'],1223090000+j*10000,core_copies());entries.append((f'tailmini_{j}_pilot_null',dict(host=d,ct=nu,copies=core_copies()),None));dump('TAIL_PILOT_INPUT1222_'+str(j),dict(answers=[a for _,_,a in entries if a],null=cert));outs=[]
 for tag,spec,ap in entries:
  if remaining()<=0:outs.append(dict(status='NOT_RUN_TIME_LIMIT',seconds=0));continue
  outs.append(call(tag,spec,1800))
 dump('TAIL_PILOT_SEAL1222_'+str(j),dict(utc=utc(),all3beforeanswers=True,outputs=[pin(G/f'outputs/{t}.json')for(t,_,_),o in zip(entries,outs)if o['status']!='NOT_RUN_TIME_LIMIT']))
 gg=[grading(o,s,a,1800)for(_,s,a),o in zip(entries[:2],outs[:2])];no=outs[2];readable=no['status']=='SAT'and score(no['plaintext'])['accepted_v3'];powered=all(g['success']for g in gg)and no['status']=='UNSAT'and not readable;rec=dict(name=d['name'],POWERED=powered,plants=gg,null=dict(status=no['status'],seconds=no['seconds'],readable=bool(readable)),cap=1800);dump('TAIL_PILOT1222_'+str(j),rec);checkpoint('stage5 second-round pilot '+d['name']);return rec
def gated(d,j,p):
 cap=max(60,8*max(x['seconds']for x in p['plants']));dump('TAIL_GATE_FREEZE1222_'+str(j),dict(utc=utc(),host=d,cap=cap,languages=['EN','FI','EN','FI'],plant_seeds=[1223100000+j*10000+i for i in range(4)],null_seeds=[1223190000+j*10000+i for i in range(4)],same_decoder_and_framing_as_Eye=True,rule='>=3of4>=1007/1027;everyresidualdifferencecertifiedbycompletelegalidenticalreencryption;all4nullscompleteUNSATandnoreadabletext;all8outputssealedbeforereveal.',fresh_plants_generated=0));checkpoint('stage5 second-round owner gate freeze '+d['name']);pushed('TAIL_GATE_FREEZE1222_'+str(j));entries=[]
 for i,lang in enumerate(('EN','FI','EN','FI')):
  tag=f'tailmini_{j}_gate{i}';s,a=make_plant(d,lang,1223100000+j*10000+i,'gate',i,tag);entries.append((tag,s,a));nu,cert=null(s['ct'],1223190000+j*10000+i,core_copies());entries.append((tag+'_null',dict(host=d,ct=nu,copies=core_copies()),None))
 outs=[call(tag,s,cap)if remaining()>0 else dict(status='NOT_RUN_TIME_LIMIT',seconds=0)for tag,s,_ in entries];dump('TAIL_GATE_SEAL1222_'+str(j),dict(utc=utc(),all8beforeanswers=True,outputs=[pin(G/f'outputs/{tag}.json')for(tag,_,_),o in zip(entries,outs)if o['status']!='NOT_RUN_TIME_LIMIT']));plants=[grading(outs[2*i],entries[2*i][1],entries[2*i][2],cap)for i in range(4)];nn=[dict(status=o['status'],seconds=o['seconds'],readable=bool(o['status']=='SAT'and score(o['plaintext'])['accepted_v3']))for o in outs[1::2]];passed=sum(x['success']for x in plants)>=3 and all(x['status']=='UNSAT'and not x['readable']for x in nn);rec=dict(name=d['name'],status='PASS'if passed else'FAIL',plants=plants,nulls=nn,cap=cap,owner_gate_credit=passed);dump('TAIL_GATE1222_'+str(j),rec);checkpoint('stage5 second-round owner gate '+d['name']);return rec
def eye(d,j,gate):
 dump('TAIL_EYE_FREEZE1222_'+str(j),dict(utc=utc(),host=d,gate=pin(R/f'TAIL_GATE1222_{j}.json'),cap=3600,parents=4,legal_contrasts=4,decoder=pin(ROOT/'scripts/m109_1222_tail_decode.py'),target=pin(R/'ISOTARGET_RESULT1222.json'),one_Eye_R=True));checkpoint('stage5 second-round gated Eye freeze '+d['name']);pushed('TAIL_EYE_FREEZE1222_'+str(j));p=read(R/'PINS1222.json')['Eye_inherited_pin'];x=read(Path(p['path']));ct=x.get('ct',x.get('ciphertext'));tag=f'tailmini_{j}_EyeR';o=call(tag,dict(host=d,ct=ct,copies=core_copies()),3600);readable=False
 if o['status']=='SAT':
  assert encode(d,o['key'],o['sigma'],o['plaintext'])==ct;assert replay(d,o['key'],o['sigma'],o['plaintext'])==ct;f=score(o['plaintext']);readable=bool(f['accepted_v3']);text='\n'.join(''.join(ABC[a]for a in row)for row in o['plaintext']);dump('ALERT1222_'+tag,dict(text=text,features=f,reencryption=True,readable=readable))
  if readable:
   note=ROOT/'notes/MARATHON109_20261109.md';old=note.read_text()if note.exists()else'';note.write_text('READABLE EYE CANDIDATE\n\n'+text+'\n\n'+old);checkpoint('readable Eye candidate stop');raise SystemExit('READABLE_EYE_STOP')
 if o['status']=='CAPPED':dump('REQUEST_DRAFT_1222',dict(utc=utc(),submitted=False,host=d,Eye_output=pin(G/f'outputs/{tag}.json'),proposed_seconds=14400,reason='FrozenEyeRcapped;nextlane3slotrequestdraftonly.Nojobslotreadorsubmission.'))
 parents=[];contrasts=[]
 for i in range(4):
  if remaining()<=0:parents.append(dict(status='NOT_RUN_TIME_LIMIT',seconds=0));continue
  ct=read(G/f'inputs/parent{i}.json')['ct'];q=call(f'tailmini_{j}_Eyeparent{i}',dict(host=d,ct=ct,copies=core_copies()),3600);parents.append(dict(status=q['status'],seconds=q['seconds']))
 for i,lang in enumerate(('EN','FI','EN','FI')):
  if remaining()<=0:contrasts.append(dict(status='NOT_RUN_TIME_LIMIT',seconds=0));continue
  tag=f'tailmini_{j}_Eyecontrast{i}';s,a=make_plant(d,lang,1223200000+j*10000+i,'contrast',i,tag);q=call(tag,s,3600);assert q['status']!='UNSAT','KNOWN_LEGAL_UNSAT_STOP';contrasts.append(grading(q,s,a,3600))
 dump('TAIL_EYE1222_'+str(j),dict(name=d['name'],Eye=dict(status=o['status'],seconds=o['seconds']),parents=parents,contrasts=contrasts,readable=readable));checkpoint('stage5 second-round gated Eye result '+d['name'])
def main():
 clock('stage5_second_round_start');rows=[];j=0
 while remaining()>0:
  d=design(j);freeze(d,j);ad=proof_admission(d,j)
  if ad is None:rows.append(dict(name=d['name'],stage='PROOF_OR_ADMISSION',status='TIME_LIMIT'));break
  row=dict(name=d['name'],admitted=ad['admitted'])
  if ad['admitted']:
   rr=screen(d,j)
   if rr is None:row.update(stage='ROOT_CONTROLS',status='TIME_LIMIT');rows.append(row);break
   row.update(Eye=rr['Eye'],parents=rr['parents'],EYE_CONTRAST1222=rr['EYE_CONTRAST1222'])
   if rr['Eye']=='SURVIVES'and controlled(d,j):
    p=pilot(d,j);row['POWERED']=p['POWERED']
    if p['POWERED']and remaining()>0:
     g=gated(d,j,p);row['gate']=g['status']
     if g['status']=='PASS'and remaining()>0:eye(d,j,g)
  rows.append(row);dump('TAIL_SECOND_ROUND1222',dict(utc=utc(),rows=rows,continuing=remaining()>0));checkpoint('stage5 second-round disposition '+d['name']);j+=1
  sites.cache_clear();occupied.cache_clear();relation.cache_clear()
 dump('TAIL_SECOND_ROUND1222',dict(utc=utc(),rows=rows,continuing=False,stopped='20minutecloseoutthreshold',seconds_remaining_total=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()));checkpoint('stage5 second proposal loop reaches closeout threshold')
if __name__=='__main__':main()
