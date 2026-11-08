"""Count gate with a prospective cap margin for the full AF tuple range."""
from pfx1209_campaign import *
def gate_extended(name):
 clock('stage5_gate_'+name);assert name in read(R/'PILOT1209.json')['powered'];auxiliary()
 from pfx1209_parent import parent_null
 cfg=CFGS[name];src=read(R/'SOURCES1209.json')['books'];books=[x['book']for l in ('EN','FI')for x in src if x['language']==l and x['role']=='gate'];assert len(books)==4
 pilotrow=next(x for x in read(R/'PILOT1209.json')['rows']if x['name']==name);cap=min(1800,max(60,60*math.ceil(8*max(g['seconds']for g in pilotrow['grades'])/60)));di=NAMES.index(name)
 f=dict(target_controller=pin(Path(__file__)),cap_policy='8timesmaximum pilot rounded up to60s, atmost1800s; margin for the wider AF tuple range than the two pilot positions; selected before any Eye access.',name=name,model=cfg,rung='R',selector='identity',cap=cap,languages=['EN','EN','FI','FI'],books=books,seeds=[1209500000+100*di+i for i in range(4)],null_seeds=[1209510000+100*di+i for i in range(4)],null_law='1204 strengthened1199 structural parent; all nine first49, opening forks, detected isomorph spans and borders, body histograms, >=30changed cells, strict no new doubles on no-double parent',success='At least3/4 plants >=1007/1027 with all residuals in ciphertext-equivalence class and exact legal key physical replay of every body; trivial plaintext classes need exact. Any full legal SAT null fails (stricter than readable-null rule); cap no-output reported unresolved, not UNSAT. All8 outputs sealed before answers. 3/4 is marginal.',controls=pin(R/'CONTROLS1209.json'),reservations=pin(R/'RESERVATIONS1209.json'),source=pin(R/'SOURCES1209.json'))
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
if __name__=='__main__':gate_extended(sys.argv[1])
