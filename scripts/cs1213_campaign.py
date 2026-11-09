"""Fresh no-hint puzzle pilots,4+4gate, then one frozen Eye comparison."""
from cs1213_clock import *
from cs1213_sources import source_packet
from cs1213_engine import calls
from cs1213_null import parent_null

def remaining():return(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def cfgs():return{d['name']:d for d in read(R/'DESIGNS1213.json')['designs']}
def committed_freeze(title,obj):
 dump(title,dict(obj,utc=utc()));checkpoint(title+' before fresh inputs');c=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',c,'origin/main'],check=True);return c

def codepins():
 names=['common.py','supervise.py','clock.py','models.py','solver.cpp','engine.py','serialize.py','sources.py','campaign.py','null.py','readability.py','contrast.py','separation.py']
 return[pin(ROOT/'scripts'/('cs1213_'+n))for n in names]+[pin(ROOT/'scripts'/n)for n in ['pfx1209_afhost.cpp','rt1065_controls.py','rt1065_screen.py','cm1164_inputs.py','rg1199_null.py','fs1076_readability.py','m74g_1014_v3.py']]+[pin(G/'solver'),pin(G/'independent.dylib'),pin(R/'SOURCES1213.json'),pin(G/'lm27.npy'),pin(R/'READABILITY1213.json')]
def check_code(f):assert all(pin(ROOT/x['path'])==x for x in f['code'])
def books(l,role):return[x['book']for x in read(R/'SOURCES1213.json')['books']if x['language']==l and x['role']==role]

def makeplant(name,lang,book,seed,tag):
 c=cfgs()[name];assert all(pin(ROOT/x['body']['path'])==x['body']for x in read(R/'SOURCES1213.json')['books']);pt,prov=source_packet(lang,seed,book=book);k,sig=draw(seed+9000000,c);ct=encode(c,k,sig,pt);write(G/f'answers/{tag}.json',dict(config=c,key=k,sigma=sig,plaintext=pt,ciphertext=ct,language=lang,book=book,source_seed=seed,key_seed=seed+9000000,provenance=prov));return dict(config=c,ct=ct,frontier=0)

def sealall(title,tags):
 dump(title,dict(utc=utc(),outputs=[pin(G/f'outputs/{t}.json')for t in tags],sealed_before_any_answer_grading=True,procedural_separation='One executor; solver receives only config+ciphertext, no naming/plaintext/corpus. Not OS-enforced or independent evaluator blinding.'))
def pilot():
 clock('stage4_pilot_start');names=read(R/'CONTROLS1213.json')['retained'];assert names
 committed_freeze('PILOT_FREEZE1213',dict(names=names,models={n:cfgs()[n]for n in names},code=codepins(),sources=pin(R/'SOURCES1213.json'),reservations=pin(R/'RESERVATIONS1213.json'),rung='R:no plaintext/no prefix/no naming/no key',cap=1800,aggregate_task_deadline=DEADLINE.isoformat(),global_stop='Owned numerical children stop300seconds beforefourhourtaskdeadline; incompletecallsCAPPED, unlaunchedNOT_RUN_TIME_LIMIT. Per-casecapsremain1800/gateformula/3600asfrozen.',seeds={n:{l:1213400000+100*list(cfgs()).index(n)+i for i,l in enumerate(('EN','FI'))}for n in names},selector='identity only; inherited alphabet reflection fails numeric detent conjugacy atcell1; no unsupported automorphism or language optimization',power='Both pilots >=1007/1027, every residual certified by two full legal exact-reencryption witnesses within cap.'))
 f=read(R/'PILOT_FREEZE1213.json');check_code(f);entries=[]
 for n in names:
  for l in('EN','FI'):
   tag=f'pilot_{n}_{l}';spec=makeplant(n,l,books(l,'pilot')[0],f['seeds'][n][l],tag);entries.append((tag,spec,1800))
 dump('PILOT_INPUT_SEAL1213',dict(utc=utc(),entries=[dict(tag=t,input_sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest(),cap=c)for t,s,c in entries],before_all_search=True));outs=calls(entries,'fresh_bilingual_R_pilots');sealall('PILOT_OUTPUT_SEAL1213',[e[0]for e in entries]);rows=[]
 for e,o in zip(entries,outs):
  tag,spec,cap=e;answer=read(G/f'answers/{tag}.json');g=grade(o,spec['config'],answer,cap);rows.append(dict(tag=tag,name=spec['config']['name'],language=answer['language'],book=answer['book'],**g))
 powered=[n for n in names if all(r['gate_success']for r in rows if r['name']==n)];dump('PILOT1213',dict(utc=utc(),rows=rows,powered=powered));clock('stage4_pilot_complete');checkpoint('stage4 sealed fresh bilingual R pilots')

def gate(name):
 clock('gate_'+name);p=read(R/'PILOT1213.json');assert name in p['powered'];slow=max(r['seconds']for r in p['rows']if r['name']==name);cap=60*math.ceil(8*slow/60);worker_policy('gate_budget_'+name);assert remaining()>360,'TIME_LIMIT_FOR_FROZEN_GATE';c=cfgs()[name];idx=list(cfgs()).index(name)
 committed_freeze('GATE_FREEZE1213_'+name,dict(name=name,model=c,code=codepins(),rung='R',cap=cap,slower_pilot=slow,cap_rule='8times slower pilot, rounded up to60seconds',plant_seeds=[1213500000+100*idx+i for i in range(4)],null_seeds=[1213510000+100*idx+i for i in range(4)],books=books('EN','gate')+books('FI','gate'),rule='At least3/4freshplants2EN2FI >=1007/1027 with every residual certified by two legal complete key reencryptions; exact for a trivial class. All4matchednulls complete UNSAT; any legalSATnull fails stricter1209rule. No tuning/reselection after answers.'))
 f=read(R/('GATE_FREEZE1213_'+name+'.json'));check_code(f);entries=[]
 for i,(l,b)in enumerate([('EN',x)for x in books('EN','gate')]+[('FI',x)for x in books('FI','gate')]):
  tag=f'gate_{name}_{i}';spec=makeplant(name,l,b,f['plant_seeds'][i],tag);entries.append((tag,spec,cap));null=parent_null(spec['ct'],f['null_seeds'][i]);assert null['status']=='PASS';write(G/f'inputs/{tag}_parent.json',null);entries.append((tag+'_null',dict(config=c,ct=null['ciphertext'],frontier=0),cap))
 dump('GATE_INPUT_SEAL1213_'+name,dict(utc=utc(),entries=[dict(tag=t,input_sha256=hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest(),cap=k)for t,s,k in entries],all_before_search=True));outs=calls(entries,'fresh_gate_'+name);sealall('GATE_OUTPUT_SEAL1213_'+name,[e[0]for e in entries]);rows=[]
 for e,o in zip(entries,outs):
  tag,spec,cap=e
  if tag.endswith('_null'):
   if o['status']=='SAT':valid(o,c,spec['ct'])
   row=dict(tag=tag,null=True,status=o['status'],seconds=o['seconds'],complete=o.get('complete',False),gate_success=o['status']=='UNSAT'and o.get('complete',False))
  else:
   a=read(G/f'answers/{tag}.json');row=dict(tag=tag,null=False,book=a['book'],language=a['language'],**grade(o,c,a,cap))
  rows.append(row)
 success=sum(r['gate_success']for r in rows if not r['null']);nulls=all(r['gate_success']for r in rows if r['null']);status='PASS'if success>=3 and nulls else'FAIL';dump('GATE1213_'+name,dict(utc=utc(),name=name,status=status,plant_successes=success,nulls_complete_UNSAT=nulls,cap=cap,rows=rows));checkpoint('stage4 '+name+' fresh4+4 gate '+status)

def freeze_eye(name,mode='GATED_R'):
 clock('freeze_eye_'+name)
 if mode=='GATED_R':assert read(R/('GATE1213_'+name+'.json'))['status']=='PASS'
 cap=3600 if mode=='GATED_R'else 1800;n=4 if mode=='GATED_R'else 2
 f=dict(utc=utc(),name=name,model=cfgs()[name],code=codepins(),mode=mode,rung='R'if mode=='GATED_R'else'EXACT_LEGALITY_ONLY',cap=cap,Eye_calls=1,eye_input='generated/pfx1209/inputs/Eye_PFXWORD7.json',parents=[f'generated/pfx1209/inputs/Eye_PFXWORD7_parent{i}.json'for i in range(n)],contrasts=[f'generated/cs1213/answers/contrast_{name}_{i}.json'for i in range(4)]if mode=='GATED_R'else[],comparison='4sealed1209structural parents+4Stage2design-legal contrast nulls at equal3600caps'if mode=='GATED_R'else'2sealed1209structuralparents at equal1800caps',prior_exposure='All9Eye bytes, published openings/mask/profile/copiedspans, prior1209UNSAT and this step Stage1filter sub-lock relaxations exposed. No EYE_CONTRAST established; calls are scoped family exclusions only. No held-out Eye claim. Designs depend on the diagnosed component, not any fitted new Eye key.',actual_scope='One full1027cell call per design. Exact completed UNSAT excludes only this frozen clock/host/framing. Cap is UNKNOWN. Physically replay every returned full key. A27v3 report-only and literal output inspection.',plaintext_convention='A27abcdefghijklmnopqrstuvwxyzSPACE;9independentreset bodies in E1/W1/E2/W2/E3/W3/E4/W4/E5order, emit before prefixcount update; countfirst24vowelsaeiouy mod7 thenfreeze; post49(t-ALIGN)+offset+2*((count+onepublicswitch)mod7), publicbodychart, one sharedS83naming',stage1_contrast_limitation=read(R/'CONTRAST1213.json')['limitation'])
 dump('FREEZE1213_'+name,f);index=read(R/'FREEZE1213.json')if(R/'FREEZE1213.json').exists()else dict(utc=utc(),per_design={});index['per_design'][name]=pin(R/('FREEZE1213_'+name+'.json'));committed_freeze('FREEZE1213',index)

def eye(name,continue_after_inspection=False):
 clock('Eye_access_'+name);f=read(R/('FREEZE1213_'+name+'.json'));index=read(R/'FREEZE1213.json');assert pin(R/('FREEZE1213_'+name+'.json'))==index['per_design'][name];check_code(f);entries=[];c=f['model'];target=read(ROOT/f['eye_input'])['ct'];entries.append(('Eye_'+name,dict(config=c,ct=target),f['cap']))
 for i,p in enumerate(f['parents']):entries.append((f'Eye_{name}_parent{i}',dict(config=c,ct=read(ROOT/p)['ct']),f['cap']))
 for i,p in enumerate(f['contrasts']):entries.append((f'Eye_{name}_contrast{i}',dict(config=c,ct=read(ROOT/p)['ciphertext']),f['cap']))
 rows=read(R/('EYE1213_'+name+'.json'))['rows']if(R/('EYE1213_'+name+'.json')).exists()else[]
 for group in [entries[:1]]+[entries[j:j+2]for j in range(1,len(entries),2)]:
  todo=[e for e in group if not any(r['tag']==e[0]for r in rows)]
  if not todo:continue
  if remaining()<=360:
   rows.extend(dict(tag=e[0],status='NOT_RUN_TIME_LIMIT',cap=e[2])for e in todo);continue
  outs=calls(todo,'frozen_Eye_comparison_'+name)
  for e,o in zip(todo,outs):
   tag,spec,cap=e;row=dict(tag=tag,status=o['status'],seconds=o.get('seconds'),global_settings=o.get('global_settings'),frozen=o.get('frozen'),cap=cap,readable=False,kind='contrast'if'_contrast'in tag else'parent'if'_parent'in tag else'Eye')
   if tag=='Eye_'+name and o.get('certified_prefix'):
    w=o['certified_prefix'];row['literal_diagnostic_prefix']=[''.join(ABC[a]for a in r)for r in w['plaintext']];row['prefix_scope']='Partial legal prefix only; not a complete plaintext.'
   if o['status']=='SAT':
    valid(o,c,spec['ct']);row['physical_reencryption']=True;row['plaintext']=[''.join(ABC[a]for a in r)for r in o['plaintext']]
    from cs1213_readability import score
    row['readability']=score(o['plaintext']);row['readable']=row['readability']['accepted_v3']
    if tag=='Eye_'+name:print(json.dumps(dict(RETURNED_EYE_PLAINTEXT=row),ensure_ascii=False),flush=True)
   rows.append(row);dump('EYE1213_'+name,dict(utc=utc(),name=name,mode=f['mode'],rows=rows,readable_Eye=any(r['tag']=='Eye_'+name and r.get('readable')for r in rows)))
   if tag=='Eye_'+name and o['status']=='SAT'and(row['readable']or not continue_after_inspection):checkpoint('Eye SAT immediate literal inspection '+name);return 'INSPECT'
  checkpoint('stage4 frozen Eye comparison wave '+name)
 dump('EYE1213_'+name,dict(utc=utc(),name=name,mode=f['mode'],rows=rows,readable_Eye=any(r['tag']=='Eye_'+name and r.get('readable')for r in rows)));return'COMPLETE'

if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='gate':gate(sys.argv[2])
 elif sys.argv[1]=='freeze_eye':freeze_eye(sys.argv[2],sys.argv[3]if len(sys.argv)>3 else'GATED_R')
 elif sys.argv[1]=='eye':print(eye(sys.argv[2],'--continue-after-inspection'in sys.argv),flush=True)
