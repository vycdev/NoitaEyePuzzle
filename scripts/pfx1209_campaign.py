"""Frozen prospective puzzle pilots/gate; Eye reads occur only in eye()."""
from pfx1209_models import *
from pfx1209_engine import calls
from pfx1209_sources import source_packet
NAMES=['PFXWORD7','PFXCOUNT7'];CFGS={d['name']:d for d in designs(2)}
def remaining():return(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
def corepins():
 names=['common.py','models.py','sources.py','stat.py','solver.cpp','frozen.h','afhost.cpp','engine.py','campaign.py','eye.py','parent.py','nullnative.cpp','readability.py']
 return[pin(ROOT/'scripts'/('pfx1209_'+n))for n in names]+[pin(G/'pfx1209_solver')]+[pin(G/n)for n in ('independent.dylib','lm27.npy')if(G/n).exists()]
def freeze(name,obj):
 dump(name,dict(utc=utc(),pins=corepins(),**obj));checkpoint(name+' prospective freeze');commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();write(G/(name+'_COMMIT.json'),dict(commit=commit,freeze=pin(R/(name+'.json'))))
def verify(name):
 marker=read(G/(name+'_COMMIT.json'));assert pin(R/(name+'.json'))==marker['freeze'];subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',marker['commit'],'origin/main']).returncode==0
 f=read(R/(name+'.json'))
 for p in f['pins']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
 return f
def specplant(cfg,lang,book,seed,tag):
 source=next(x for x in read(R/'SOURCES1209.json')['books']if x['book']==book and x['language']==lang);assert pin(ROOT/source['body']['path'])==source['body']
 pt,provenance=source_packet(lang,seed,book=book);key,sigma=draw(seed+9000000,cfg);ct=encode(cfg,key,sigma,pt);assert replay(cfg,key,sigma,pt)==ct
 ap=G/f'answers/{tag}.json';write(ap,dict(plaintext=pt,key=key,sigma=sigma,ciphertext=ct,language=lang,book=book,source_seed=seed,key_seed=seed+9000000,provenance=provenance));spec=dict(config=cfg,ct=ct);write(G/f'inputs/{tag}_export.json',spec);return spec,ap
def replay_prefix(o,cfg,ct):
 w=o.get('certified_prefix',o.get('prefix_witness'));n=0
 if w:
  sizes=list(map(len,w['plaintext']));valid(w,cfg,[r[:s]for r,s in zip(ct,sizes)]);n=sum(sizes)
 return n
def pilot():
 clock('stage4_start');assert read(R/'MATCHED1209.json')['success'];assert read(R/'CONTROLS1209.json')['status']=='PASS'
 src=read(R/'SOURCES1209.json')['books'];books={l:next(x['book']for x in src if x['language']==l and x['role']=='pilot')for l in ('EN','FI')}
 freeze('PILOT_FREEZE1209',dict(models=[CFGS[n]for n in NAMES],sources=pin(R/'SOURCES1209.json'),reservations=pin(R/'RESERVATIONS1209.json'),freshness=pin(R/'FRESHNESS_REFRESH1209.json'),framing=dict(alphabet=ABC,lengths=L,alignments=ALIGN,body_resets=True,public_context_detents=True),cap=1800,selector='identity only; full-A27 reflection fails at cell1 in pinned1204 controls; no language ranking/search',books=books,seeds={n:[1209400000+100*i,1209400001+100*i]for i,n in enumerate(NAMES)},success='Both EN/FI >=1007/1027; all residuals certified by legal full physical re-encryption; unique classes require exact.',separation='Procedural one-executor separation, separate inputs/answers; no independent evaluator or OS blindness claim.',nulls='Pilots establish power only, not owner gate.',Eye_bytes_read=False))
 f=verify('PILOT_FREEZE1209');rows=[];entries=[];answers={}
 for name in NAMES:
  for l,seed in zip(('EN','FI'),f['seeds'][name]):
   tag=f'pilot_{name}_{l}';spec,ap=specplant(CFGS[name],l,books[l],seed,tag);entries.append((tag,spec,1800));answers[tag]=ap
 dump('PILOT_INPUT_SEAL1209',dict(utc=utc(),inputs=[pin(G/f'inputs/{e[0]}_export.json')for e in entries],answers=[pin(p)for p in answers.values()],all4_before_search=True))
 outs=calls(entries,'fresh_R_pilots');dump('PILOT_OUTPUT_SEAL1209',dict(utc=utc(),outputs=[pin(R/f'SEAL_{e[0]}.json')for e in entries],all4_before_answers=True))
 for i,name in enumerate(NAMES):
  cfg=CFGS[name];grades=[]
  for l,e,o in zip(('EN','FI'),entries[2*i:2*i+2],outs[2*i:2*i+2]):
   assert o['status']!='UNSAT','FAILED_CONTROL: fresh legal plant rejected';depth=replay_prefix(o,cfg,e[1]['ct']);grades.append(grade(o,cfg,read(answers[e[0]]),1800)|dict(language=l,certified_prefix=depth,global_settings=o.get('global_settings')))
  powered=all(g['gate_success']for g in grades);rows.append(dict(name=name,status='POWERED'if powered else'UNPOWERED',grades=grades));dump('PILOT1209',dict(utc=utc(),rows=rows,powered=[r['name']for r in rows if r['status']=='POWERED'],all4_outputs_sealed_before_grading=True));checkpoint('stage4 '+name+' fresh sealed R pilot '+rows[-1]['status'])
 clock('stage4_complete')
def auxiliary():
 from pfx1209_parent import build,selftest
 from pfx1209_readability import prepare
 if not(G/'independent.dylib').exists():build()
 if not(R/'PARENT_PREFLIGHT1209.json').exists():selftest()
 if not(R/'READABILITY1209.json').exists():prepare()
def gate(name):
 clock('stage5_gate_'+name);assert name in read(R/'PILOT1209.json')['powered'];auxiliary()
 from pfx1209_parent import parent_null
 cfg=CFGS[name];src=read(R/'SOURCES1209.json')['books'];books=[x['book']for l in ('EN','FI')for x in src if x['language']==l and x['role']=='gate'];assert len(books)==4
 pilotrow=next(x for x in read(R/'PILOT1209.json')['rows']if x['name']==name);cap=min(1800,max(60,60*math.ceil(1.5*max(g['seconds']for g in pilotrow['grades'])/60)));di=NAMES.index(name)
 f=dict(name=name,model=cfg,rung='R',selector='identity',cap=cap,languages=['EN','EN','FI','FI'],books=books,seeds=[1209500000+100*di+i for i in range(4)],null_seeds=[1209510000+100*di+i for i in range(4)],null_law='1204 strengthened1199 structural parent; all nine first49, opening forks, detected isomorph spans and borders, body histograms, >=30changed cells, strict no new doubles on no-double parent',success='At least3/4 plants >=1007/1027 with all residuals in ciphertext-equivalence class and exact legal key physical replay of every body; trivial plaintext classes need exact. Any full legal SAT null fails (stricter than readable-null rule); cap no-output reported unresolved, not UNSAT. All8 outputs sealed before answers. 3/4 is marginal.',controls=pin(R/'CONTROLS1209.json'),reservations=pin(R/'RESERVATIONS1209.json'),source=pin(R/'SOURCES1209.json'))
 dump('DECODER_FREEZE1209_'+name,dict(utc=utc(),pins=corepins(),**f));freeze('GATE_FREEZE1209_'+name,f);verify('GATE_FREEZE1209_'+name)
 entries=[];answers=[]
 for i,(l,b,seed)in enumerate(zip(f['languages'],books,f['seeds'])):
  tag=f'gate_{name}_{i}';spec,ap=specplant(cfg,l,b,seed,tag);answers.append(ap);parent=parent_null(spec['ct'],f['null_seeds'][i]);assert parent['status']=='PASS';write(G/f'inputs/{tag}_parent.json',parent);entries += [(tag,spec,cap),(tag+'_null',dict(config=cfg,ct=parent['ciphertext']),cap)]
 dump('GATE_INPUT_SEAL_'+name,dict(utc=utc(),answers=[pin(p)for p in answers],input_digests=[hashlib.sha256(json.dumps(e[1],sort_keys=True).encode()).hexdigest()for e in entries],all_before_search=True))
 if remaining()<4*(cap+6)+1200:dump('GATE1209_'+name,dict(status='NOT_RUN_TIME_LIMIT',reason='All8frozen calls plus20minute reserve cannot fit worst-case budget; no answers opened.'));checkpoint('stage5 gate time limit '+name);return False
 outs=calls(entries,'gate_'+name);dump('GATE_OUTPUT_SEAL_'+name,dict(utc=utc(),outputs=[pin(R/f'SEAL_{e[0]}.json')for e in entries],all8before_answers=True));plants=[];nulls=[]
 for i in range(4):
  o=outs[2*i];assert o['status']!='UNSAT','FAILED_CONTROL: gate legal plant rejected';plants.append(grade(o,cfg,read(answers[i]),cap)|dict(language=f['languages'][i],book=books[i]));q=outs[2*i+1]
  if q['status']=='SAT':valid(q,cfg,entries[2*i+1][1]['ct'])
  nulls.append(dict(status=q['status'],seconds=q['seconds'],success=q['status']in ('UNSAT','CAPPED'),no_output=q['status']!='SAT',not_UNSAT=q['status']=='CAPPED'))
 passed=sum(g['gate_success']for g in plants);ok=passed>=3 and all(n['success']for n in nulls);dump('GATE1209_'+name,dict(utc=utc(),status='PASS'if ok else'FAIL',passed=passed,total=4,marginal=passed==3,plants=plants,nulls=nulls,all8sealed_before_answers=True));checkpoint('stage5 '+name+' owner gate '+('PASS'if ok else'FAIL'));return ok
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
 elif sys.argv[1]=='gate':gate(sys.argv[2])
