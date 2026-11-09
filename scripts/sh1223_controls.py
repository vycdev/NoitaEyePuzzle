"""Literal reduced-key puzzle oracles, physical controls and pilot freezes."""
from sh1223_transport_solver import *
from sh1223_transport_campaign import metrics
from sh1223_sources import source_packet
import copy
def independent(d,key,sigma,pt):
 data=f'{d["index"]} {len(pt)}\n'+' '.join(map(str,sigma))+'\n'
 for b,row in enumerate(pt):
  data+=str(len(row))+' '+' '.join(map(str,row))+'\n'
  data+=''.join(' '.join(map(str,atlas_for(d,key,b,t)))+'\n'for t in range(len(row)))
 disk('independent_replay:'+d['name']);tick=time.monotonic();cmd=[str(G/'transport_replay')]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);event('CHILDREN1223',dict(action='launch',label='cpp_replay',pid=p.pid,cmd=cmd,cap=30))
 try:out,err=p.communicate(data,timeout=30)
 except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();raise
 finally:event('CHILDREN1223',dict(action='reaped',label='cpp_replay',pid=p.pid,code=p.returncode,seconds=time.monotonic()-tick))
 assert p.returncode==0,err;return [list(map(int,row.split()))for row in out.splitlines()]
def call(spec,cap=30):
 clock('control_solver');disk('control_solver');assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+1500,'CONTROL_FULL_CAP_CANNOT_FIT';return solve(spec,cap)
def controls(d):
 rows=[];rng=random.Random(1223360000+d['transport_round']*100+d['index'])
 for j in range(12):
  n=[3,4,6,50,51,52][j%6];pt=[[rng.randrange(27)for _ in range(n)]for _ in range(2)];pt[1][-2:]=[rng.randrange(2),rng.randrange(2)];keys=[j%16,(j+1)%16];sigma=rng.sample(range(83),83);ct=encode(d,keys[0],sigma,pt);crib=copy.deepcopy(pt);crib[1][-2:]=[-1,-1];literal=set()
  for k in keys:
   for values in itertools.product(range(2),repeat=2):
    p=copy.deepcopy(pt);p[1][-2:]=values;z=independent(d,k,list(range(83)),p)
    if pattern(sum(z,[]))==pattern(sum(ct,[])):literal.add((k,*values))
  found=set();attempts=[]
  for k in keys:
   blocked=[]
   while True:
    out=call(dict(host=d,ct=ct,keys=[k],crib=crib,alphabet=[0,1],block_plaintexts=blocked),25);attempts.append(dict(key=k,status=out['status'],seconds=out['seconds']));assert out['status']in ['SAT','UNSAT'],(d['name'],j,out)
    if out['status']=='UNSAT':break
    value=(k,*out['plaintext'][1][-2:]);assert value not in found;found.add(value);blocked.append(out['plaintext'])
  assert found==literal;(rows.append(dict(case=j,cells=2*n,literal=sorted(literal),solver=sorted(found),unused_naming_completions_quotiented=True,attempts=attempts)))
 pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sigma=draw(1223370000+d['transport_round']*100+d['index'],d);ct=encode(d,key,sigma,pt);assert independent(d,key,sigma,pt)==ct;out=call(dict(host=d,ct=ct,keys=[key],sigma=sigma),60);assert out['status']=='SAT'and out['plaintext']==pt;full=dict(status='SAT',correct=1027,seconds=out['seconds'])
 faults=[]
 for spec in [dict(host=d,ct=[[17],[17]],crib=[[0],[4]]),dict(host=d,ct=[[17],[18]],crib=[[0],[0]])]:
  out=call(spec,30);assert out['status']=='UNSAT';faults.append(dict(status='UNSAT',seconds=out['seconds']))
 mutant=[]
 for mode in ['extra_copy_reset','state_frozen']:
  z=[]
  for b,row in enumerate(pt):
   rr=[];state=0
   for t,a in enumerate(row):
    if t in [0,28,36]or(mode=='extra_copy_reset'and t==ENTRANCES[b])or mode=='state_frozen':state=0
    rr.append(sigma[emit(d,key,b,t,state,a)]);state=advance(d['index'],state,a)
   z.append(rr)
  assert z!=ct,(mode,'INEFFECTIVE_MUTANT');out=call(dict(host=d,ct=z,keys=[key],sigma=sigma,crib=pt),30);assert out['status']=='UNSAT';mutant.append(dict(kind=mode,status='UNSAT',seconds=out['seconds']))
 # Design-legal contrasts: source change after every protected passage.
 admission=read(R/('ROUND1223_'+str(d['transport_round'])+'.json'));rec=next(x for x in admission['rows']if x['name']==d['name']);base=read(ROOT/rec['physical']['artifact']['path']);contrasts=[]
 for j in range(4):
  for attempt in range(1000):
   p=copy.deepcopy(base['plaintext']);b=rng.randrange(9);t=rng.randrange(ENTRANCES[b]+3,L[b]);p[b][t]=(p[b][t]+1+rng.randrange(26))%27;c=encode(d,base['key'],base['sigma'],p);m=metrics(c)
   if m['labels']==83 and m['no_doubles']and m['forks']and m['mask']and m['isomorphs']==18 and m['nonliteral']and c!=base['ciphertext']:break
  else:raise RuntimeError('CONTRAST_CONSTRUCTION_LIMIT')
  assert all(a[:49]==b[:49]for a,b in zip(c,base['ciphertext']));assert independent(d,base['key'],base['sigma'],p)==c;out=call(dict(host=d,ct=c,keys=[base['key']],sigma=base['sigma']),60);assert out['status']=='SAT'and out['plaintext']==p;path=G/'answers'/('contrast_'+d['name']+'_'+str(j)+'.json');write(path,dict(host=d,key=base['key'],sigma=base['sigma'],plaintext=p,ciphertext=c));contrasts.append(dict(case=j,status='SAT',correct=1027,seconds=out['seconds'],metrics=m,artifact=pin(path)))
 result=dict(name=d['name'],status='PASS',reduced=rows,supplied_key=full,proved_faults=faults,mutants=mutant,contrasts=contrasts);dump('CONTROLS1223_'+d['name'],result);print('CONTROLS_PASS',d['name'],flush=True);return result
def prepare(round_number):
 clock('stage4_controls:'+str(round_number));root=read(R/('ROUND1223_'+str(round_number)+'.json'));freeze=read(R/('ROUND_FREEZE1223_'+str(round_number)+'.json'));ds=[d for d in freeze['hosts']if d['name']in root['retained']]
 if not ds:return
 for name,src,args in [('transport_replay','sh1223_transport_replay.cpp',[]),('independent.dylib','sh1223_detect.cpp',['-dynamiclib'])]:
  rec=run(['/usr/bin/clang++','-O2','-std=c++17',*args,'scripts/'+src,'-o',str(G/name)],'build_'+name,120);assert rec['code']==0
 recs=[]
 for d in ds:clock('controls:'+d['name']);recs.append(controls(d))
 from sh1223_matched import matched
 for d,rec in zip(ds,recs):
  a=read(ROOT/rec['contrasts'][0]['artifact']['path']);z=matched(a['ciphertext'],1223390000+d['index']);assert z['status']=='PASS';assert matched(a['ciphertext'],1223390000+d['index'])==z
 dump('PILOT_FREEZE1223_'+str(round_number),dict(utc=utc(),hosts=ds,controls=[pin(R/('CONTROLS1223_'+d['name']+'.json'))for d in ds],cap_seconds=1800,seeds={d['name']:dict(EN=1224400000+round_number*10000+d['index']*100,FI=1224400001+round_number*10000+d['index']*100,null=1224410000+round_number*10000+d['index'])for d in ds},rung='R ciphertext-only, no source language, naming or crib.',POWERED='BothEN/FI>=1007/1027; fullindependentreencryption by recovered and planted keys certifies every residual equivalent. Null runs atsamecap; gate requires4freshnullsUNSAT.',null_rule='1216matched4-cellblockshuffle, allfirst49, allmaximalrichisomorphs/borders includingliteral, S2cvalues/borders fixed; samebodyhistograms, no increase overparentdoublecount allowance, >=30changes; no scoring/solver-conditioned selection.',solver=pin(ROOT/'scripts/sh1223_transport_solver.py'),model=pin(ROOT/'scripts/sh1223_transport.py'),independent=pin(ROOT/'scripts/sh1223_transport_replay.cpp'),null=pin(ROOT/'scripts/sh1223_matched.py'),sealing='Input-onlysolver separatefiles; alloutputshashedbeforeopeninganswers. Procedural singleexecutor separation, no independent evaluator or OS-blinding claim.',remaining='No gate unless full equalcaps plus3600sEye+1500scloseout fit. EachPASS needsitsownpushedFREEZE1223variant beforeoneEyeRcall and4parents/4contrasts at3600.'))
 checkpoint('stage4 round'+str(round_number)+' controls and bilingual pilot freeze')
def grade(out,d,answer,cap):
 if out['status']!='SAT':return dict(status=out['status'],seconds=out['seconds'],correct=None,success=False)
 pt=out['plaintext'];ct=answer['ciphertext'];assert independent(d,out['key'],out['sigma'],pt)==ct and independent(d,answer['key'],answer['sigma'],answer['plaintext'])==ct;correct=sum(x==y for a,b in zip(pt,answer['plaintext'])for x,y in zip(a,b));return dict(status='SAT',seconds=out['seconds'],correct=correct,total=1027,success=correct>=1007 and out['seconds']<=cap,residual_equivalence_certified=True,full_reencryption=True)
def pilots(round_number):
 from sh1223_matched import matched
 clock('stage4_pilots:'+str(round_number));freeze=read(R/('PILOT_FREEZE1223_'+str(round_number)+'.json'));entries=[];answers={}
 for d in freeze['hosts']:
  for lang in ['EN','FI']:
   seed=freeze['seeds'][d['name']][lang];book=next(x['book']for x in read(R/'SOURCES1223.json')['books']if x['language']==lang and x['role']=='pilot');pt,prov=source_packet(lang,seed,book=book);k,s=draw(seed+9000000,d);ct=encode(d,k,s,pt);tag='pilot_'+d['name']+'_'+lang;ap=G/'answers'/(tag+'.json');write(ap,dict(host=d,key=k,sigma=s,plaintext=pt,ciphertext=ct,provenance=prov));answers[tag]=pin(ap);entries.append((tag,dict(host=d,ct=ct),1800))
   if lang=='EN':
    null=matched(ct,freeze['seeds'][d['name']]['null']);assert null['status']=='PASS';nt='pilot_'+d['name']+'_null';np=G/'answers'/(nt+'_cert.json');write(np,null['certificate']);null_entry=(nt,dict(host=d,ct=null['ciphertext']),1800)
  entries.append(null_entry)
 dump('PILOT_INPUT_SEAL1223_'+str(round_number),dict(utc=utc(),answers=answers,inputs=[dict(tag=t,sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest())for t,s,c in entries],no_answers_to_solver=True));outs=wave(entries,'pilot1223_round'+str(round_number),'sh1223_transport_solver.py');dump('PILOT_OUTPUT_SEAL1223_'+str(round_number),dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));rows=[]
 for d in freeze['hosts']:
  grades=[]
  for lang in ['EN','FI']:
   tag='pilot_'+d['name']+'_'+lang;grades.append(dict(language=lang,**grade(outs[tag],d,read(ROOT/answers[tag]['path']),1800)))
  row=dict(name=d['name'],plants=grades,null=outs['pilot_'+d['name']+'_null']['status'],POWERED=all(x['success']for x in grades));rows.append(row);print('PILOT',row,flush=True)
 result=dict(utc=utc(),rows=rows,POWERED=[r['name']for r in rows if r['POWERED']]);dump('PILOT1223_'+str(round_number),result);checkpoint('stage4 round'+str(round_number)+' sealed bilingual pilot verdicts');return result
if __name__=='__main__':prepare(int(sys.argv[2]))if sys.argv[1]=='prepare'else pilots(int(sys.argv[2]))
