"""Exact controls and prospective pilot/gate campaign for the puzzle designs."""
from m109_1222_decode import *
from m109_1222_readability import score,prepare
defs(ROOT/'scripts/sk1205_stage1.py',{'structural_null'},globals())
def selected():
 names=read(R/'RETENTION_FINAL1222.json')['retained']if(R/'RETENTION_FINAL1222.json').exists()else read(R/'ROOT1222.json')['retained'];return[d for d in designs()if d['name']in names]
def plant(d,lang,seed,role,j,tag):
 pt,prov=source_packet(lang,seed,book=book(lang,role,j));k,sig=draw(seed+123456,d);ct=encode(d,k,sig,pt);assert replay(d,k,sig,pt)==ct
 p=G/f'answers/{tag}.json';write(p,dict(plaintext=pt,key=k,sigma=sig,ciphertext=ct,provenance=prov));return dict(host=d,ct=ct,copies=COPIES),pin(p)
def grade(o,spec,answer,cap):
 if o['status']!='SAT':return dict(status=o['status'],seconds=o['seconds'],success=False,correct=None)
 a=read(ROOT/answer['path']);pt=o['plaintext'];assert encode(spec['host'],o['key'],o['sigma'],pt)==spec['ct'];assert replay(spec['host'],o['key'],o['sigma'],pt)==spec['ct'];assert encode(spec['host'],a['key'],a['sigma'],a['plaintext'])==spec['ct'];correct=sum(x==y for r,s in zip(pt,a['plaintext'])for x,y in zip(r,s))
 return dict(status='SAT',seconds=o['seconds'],correct=correct,total=1027,success=correct>=1007 and o['seconds']<=cap,legal_reencryption=True,residual_equivalence_certified=True,certificate='Both complete legal plaintext/key witnesses re-encrypt all9messages to the identical sealed ciphertext.',features=score(pt))
def controls():
 clock('stage3_start');prepare();dump('DECODER_FREEZE1222',dict(utc=utc(),decoder=pin(ROOT/'scripts/m109_1222_decode.py'),models=pin(ROOT/'scripts/m109_1222_models.py'),solver='OR-ToolsCP-SAT exact integer constraints; enumerate16orientationkeys after necessary root; one searchworker; causal digest equations and complete83-site inverse naming; no language objective',controls='Suppliedkey1027cells; completeplaintextprovedfault; disjointinitialcontextmutant;4designlegalEN/FIcontrasts; anyknownlegalUNSATstopsdesign.'))
 checkpoint('stage3 exact decoder and supplied-key control freeze')
 rows=[]
 for di,d in enumerate(selected()):
  clock('stage3_controls:'+d['name']);rr=[]
  from m109_1222_oracle import controls as oracle_controls
  reduced=oracle_controls(d)
  for j,(label,lang)in enumerate([('supplied','EN'),('contrast0','EN'),('contrast1','FI'),('contrast2','EN'),('contrast3','FI')]):
   spec,a=plant(d,lang,1222320000+di*100+j,'contrast',j,f'control_{d["name"]}_{label}');truth=read(ROOT/a['path']);spec.update(keys=[truth['key']],sigma=truth['sigma']);o=call(f'control_{d["name"]}_{label}',spec,90);assert o['status']!='UNSAT','KNOWN_LEGAL_UNSAT_STOP';assert o['status']=='SAT',o;assert o['plaintext']==truth['plaintext'];rr.append(dict(control=label,language=lang,status=o['status'],correct=1027,seconds=o['seconds']))
   if label=='supplied':
    fixed=copy.deepcopy(spec);fixed['crib']=truth['plaintext'];fixed['ct'][0][0]=(fixed['ct'][0][0]+1)%83;bad=call(f'control_{d["name"]}_fault',fixed,90);assert bad['status']=='UNSAT';rr.append(dict(control='proved_single_cell_fault',status=bad['status'],seconds=bad['seconds'],proof='Completeplaintextandcompletelegalkeyfixed; ciphertextcell0changed.'))
    mutant=copy.deepcopy(spec);mutant['crib']=truth['plaintext'];mutant['root_state']=2;bad=call(f'control_{d["name"]}_state_mutant',mutant,90);assert bad['status']=='UNSAT';rr.append(dict(control='state_mutant',status=bad['status'],seconds=bad['seconds'],root_state=2))
    legal=copy.deepcopy(spec);legal['root_state']=2;legal['ct']=encode_mutant(d,truth['key'],truth['sigma'],truth['plaintext'],2);o=call(f'control_{d["name"]}_legal_state2',legal,90);assert o['status']=='SAT'and o['plaintext']==truth['plaintext'];rr.append(dict(control='legal_state2_companion',status=o['status'],seconds=o['seconds'],correct=1027))
  rows.append(dict(name=d['name'],status='PASS',controls=rr,reduced=reduced));dump('CONTROLS_PROGRESS1222',dict(rows=rows))
 dump('CONTROLS1222',dict(utc=utc(),rows=rows,known_legal_UNSAT=0,scope='Contrastsusecompletelegalkeys; these are correctness controls and do not establish unknown-key recovery power.'));checkpoint('stage3 exact controls and four legal bilingual contrasts per retained design')
def pilots():
 start=clock('stage4_start');dump('PILOT_FREEZE1222',dict(utc=utc(),designs=selected(),cap_seconds=1800,order=['EN','FI','null'],seeds=[1222400000+j for j in range(100)],powered='Both freshENandFIrecover>=1007/1027withcompletelegalre-encryptioncertificate;nullmustbecompleteUNSATandnoacceptedA27v3output. All3outputssealedbeforeanswers.',decoder=pin(ROOT/'scripts/m109_1222_decode.py'),no_plants_generated=True,stage4_total_cap=3000));checkpoint('stage4 pilot freeze before fresh EN FI and null')
 rows=[]
 for di,d in enumerate(selected()):
  entries=[]
  for j,lang in enumerate(('EN','FI')):
   spec,a=plant(d,lang,1222400000+di*100+j,'pilot',0,f'pilot_{d["name"]}_{lang}');entries.append((lang,spec,a))
  # Preserve the pilotplant's copied blocks, histograms and opening locks.
  null,cert=structural_null(entries[0][1]['ct'],1222490000+di);nspec=dict(host=d,ct=null,copies=COPIES);entries.append(('null',nspec,None))
  dump('PILOT_INPUT1222_'+d['name'],dict(utc=utc(),answers=[a for _,_,a in entries if a],inputs=[hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest()for _,s,_ in entries],null=cert,null_law='Pinned1219/sk1205structuralnullformodel-legalnaturalplants;959NULLS_SOUNDreservedforEyematchedparentsbecausenaturalplantsarenotconditionedonnodoubles.'))
  oo=[]
  for label,spec,a in entries:
   if clock('pilot_call')-start>=3000:oo.append(dict(status='NOT_RUN_STAGE4_TIME_LIMIT',seconds=0));continue
   oo.append(call(f'pilot_{d["name"]}_{label}',spec,1800,START+dt.timedelta(seconds=start+3000)))
  dump('PILOT_OUTPUT_SEAL1222_'+d['name'],dict(utc=utc(),all_outputs_sealed_before_answers=True,outputs=[pin(G/f'outputs/pilot_{d["name"]}_{label}.json')for(label,_,_),o in zip(entries,oo)if o['status']!='NOT_RUN_STAGE4_TIME_LIMIT']))
  gg=[grade(o,s,a,1800)for(label,s,a),o in zip(entries[:2],oo[:2])];nullout=oo[2];readable=nullout['status']=='SAT'and score(nullout['plaintext'])['accepted_v3'];powered=all(x['success']for x in gg)and nullout['status']=='UNSAT'and not readable
  row=dict(name=d['name'],POWERED=powered,plants=gg,null=dict(status=nullout['status'],seconds=nullout['seconds'],readable=readable),nominal_cap=1800);rows.append(row);dump('PILOTS_PROGRESS1222',dict(rows=rows));print('PILOT',d['name'],row,flush=True);checkpoint('stage4 sealed pilot '+d['name'])
 dump('PILOTS1222',dict(utc=utc(),rows=rows,stage4_start_charged_seconds=start,seconds=clock('stage4_pilots_complete')-start));checkpoint('stage4 pilots complete')
def gates():
 # A gate is intentionally generated only after its independent freeze.
 rows=[]
 for d in selected():
  pilot=next(x for x in read(R/'PILOTS1222.json')['rows']if x['name']==d['name'])
  if not pilot['POWERED']:continue
  cap=max(60,8*max(x['seconds']for x in pilot['plants']));gf=dict(utc=utc(),host=d,cap=cap,languages=['EN','FI','EN','FI'],plant_seeds=[1222500000+d['order']*100+j for j in range(4)],null_seeds=[1222590000+d['order']*100+j for j in range(4)],rule='Owner>=3of4>=98percentpluscompletelegalequivalence;all4matchednullscompleteUNSATandnoreadabletext;all8outputssealedbeforeanswers.',decoder=pin(ROOT/'scripts/m109_1222_decode.py'),fresh_plants_generated=0)
  dump('GATE_FREEZE1222_'+d['name'],gf);checkpoint('stage4 fresh4plus4 gate freeze '+d['name']);pushed('GATE_FREEZE1222_'+d['name'])
  # Nulls for the gate are generated from fresh model-legal physical plants,
  # never substituted from historical/different-law parents. A source plant
  # without the959preconditions is an input-factfailure, not silently redrawn.
  specs=[];answers=[];nulls=[];certs=[]
  for j,lang in enumerate(gf['languages']):
   spec,a=plant(d,lang,gf['plant_seeds'][j],'gate',j,f'gate_{d["name"]}_{j}');specs.append(spec);answers.append(a)
   ct,cert=structural_null(spec['ct'],gf['null_seeds'][j]);nulls.append(dict(host=d,ct=ct,copies=COPIES));certs.append(cert)
  dump('GATE_INPUT1222_'+d['name'],dict(utc=utc(),answers=answers,null_certificates=certs))
  outputs=[]
  for j,(spec,nspec)in enumerate(zip(specs,nulls)):
   outputs.append(call(f'gate_{d["name"]}_{j}',spec,cap));outputs.append(call(f'gate_{d["name"]}_{j}_null',nspec,cap))
  dump('GATE_OUTPUT_SEAL1222_'+d['name'],dict(utc=utc(),all8outputssealedbeforeanswers=True,outputs=[pin(G/f'outputs/gate_{d["name"]}_{j}{suffix}.json')for j in range(4)for suffix in('','_null')]))
  plants=[grade(outputs[2*j],specs[j],answers[j],cap)for j in range(4)];nn=[]
  for j in range(4):
   o=outputs[2*j+1];features=score(o['plaintext'])if o['status']=='SAT'else None;nn.append(dict(status=o['status'],seconds=o['seconds'],readable=bool(features and features['accepted_v3']),features=features))
  passed=sum(p['success']for p in plants)>=3 and all(x['status']=='UNSAT'and not x['readable']for x in nn);row=dict(name=d['name'],status='PASS'if passed else'FAIL',cap=cap,plants=plants,nulls=nn,owner_gate_credit=passed);rows.append(row);dump('GATE1222_'+d['name'],row);checkpoint('stage4 owner4plus4 gate '+d['name']+' '+row['status'])
 dump('GATES1222',dict(utc=utc(),rows=rows,passes=sum(x.get('status')=='PASS'for x in rows)));checkpoint('stage4 gates complete no unfrozen Eye recovery call')
if __name__=='__main__':globals()[sys.argv[1]]()
