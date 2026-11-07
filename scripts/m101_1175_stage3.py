"""Freeze first, then two-plant full ladder and one fresh four-case owner gate."""
from m101_1175_pipeline import *
from m101_1175_stage1 import control

def reservation_refresh():
 subprocess.run(['git','fetch','origin','main'],check=True);paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main','results'],text=True).splitlines();ours=set(read(R/'SOURCES1175.json')['books'][i]['book'] for i in range(8));rows=[];collisions=[]
 for p in paths:
  if len(Path(p).parts)!=3 or not re.match('RESERVATIONS.*\\.json$',Path(p).name) or 'marathon101_1175' in p:continue
  raw=subprocess.check_output(['git','show','origin/main:'+p]);x=json.loads(raw);ids=set()
  for field in ('books','book_ids','plant_books','training_books','reserved_ids'):
   for z in x.get(field,[]) if isinstance(x.get(field,[]),list) else []:
    if isinstance(z,int):ids.add(z)
    elif isinstance(z,dict) and isinstance(z.get('book'),int):ids.add(z['book'])
  overlap=sorted(ours&ids);rows.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),own_book_overlap=overlap))
  if overlap:collisions.append(dict(path=p,books=overlap))
 write(R/'RESERVATION_REFRESH1175.json',dict(rows=rows,collisions=collisions,protected_lane_reads='Only explicitly requested pushed reservation administrative files; no solver outputs.'))
 assert not collisions,collisions

def produce(name,case,gate=False):
 seed=(1175400000 if gate else 1175100000)+case;ns=(1175450000 if gate else 1175150000)+case;book=read(R/'SOURCES1175.json')['books'][case+4 if gate else case]['book'];tag=('gate' if gate else 'ladder')+'_'+name+'_'+str(case);ip=G/f'inputs/build_{tag}.json';op=G/f'outputs/build_{tag}.json';write(ip,dict(name=name,seed=seed,book=book,tag=tag))
 m=control('scripts/m101_1175_pipeline.py',['plant',ip,op],'source_'+tag);packet=read(op) if op.exists() and m['reason']=='EXIT' else dict(status='SOURCE_CAP',monitor=m)
 if packet['status']!='PASS':return packet
 a=read(ROOT/packet['answer']['path']);np=G/f'inputs/nullbuild_{tag}.json';no=G/f'outputs/nullbuild_{tag}.json';write(np,dict(parent=a['ciphertext'],seed=ns));nm=control('scripts/m101_1175_inputs.py',[np,no],'nullbuild_'+tag);null=read(no) if no.exists() and nm['reason']=='EXIT' else dict(status='CAPPED')
 return packet|dict(case=case,null_seed=ns,null=pin(no) if no.exists() else None,null_status=null['status'],null_monitor=nm)

def rung_call(name,rung,packet,case,null=False,gate=False):
 if packet.get('status')!='PASS':return dict(status='UNRUN_SOURCE_CAP',solved_horizon=None)
 a=read(ROOT/packet['answer']['path']);ct=a['ciphertext']
 if null:
  if packet['null_status']!='PASS':return dict(status='UNRUN_NULL_CONSTRUCTOR_CAP',solved_horizon=None)
  ct=read(ROOT/packet['null']['path'])['ciphertext']
 spec=dict(name=name,ct=ct,crib=crib_for(rung,a));tag=('gate' if gate else 'ladder')+'_'+name+'_'+rung+'_'+str(case)+('_null' if null else '');cap=900 if rung=='R' else 600;r=call(spec,cap,tag)
 if not gate and not null:
  o=read(ROOT/r['output']['path']) if r['status']=='SAT' else dict(status=r['status']);r['grade']=grade(o,a)
 if null:r['unreadable_certified']=r['status']=='UNSAT'
 return r

def main():
 clock('stage3_start');survivors=read(R/'DECODE_PROBES1175.json')['survivors'];reservation_refresh()
 protocol=dict(survivors=survivors,rungs=['C24','C12','M24','R'],caps=dict(control=120,control_rerun=600,ladder=600,R=900),C24='First24plaintextletters of every body (216cells), naming hidden.',C12='First12plaintextletters of every body (108cells), naming hidden.',M24='At t<24only, plaintext supplied where all9bodyciphertexts agree; all other cells blank.',R='Ciphertext only; no glyph names, cribs, source windows, copies or LM.',decoder='Enumerate all16mechanical schedules; exact coordinate-domain intersections and perfect matching, lexicographically first schedule and deterministic augmenting-path matching. Every witness literally re-encrypts.',Lstar_order=['R','M24','C12','C24'],FULL_POWERED='Both freshplants>=1007/1027, every residual certified by two legal keys yielding identical ciphertext, full exactreencryption; both pairednulls UNSAT (conservative unreadability).',gate_selection='Choose one design at the mostciphertext-onlypoweredrung; tie by preregistered probe rank. Run4newplants and4nulls once; seal all8outputs before grading. At least3/4owner-success and all4nulls UNSAT; no fresh gate for otherdesigns.',gate_rule='98percentplusprovedciphertext-equivalence, >=3/4, exactreencryption; exacttextrequiredifmodelplaintextclassistrivial.',seeds=read(R/'RESERVATIONS1175.json'),source='Unchanged SOURCESAT1151 finite4-characterpublicbookwindows; held uniformfour-bitmechanicalkey, independentuniformS83naming; exactopening/mask/copyunions, no-double/all83/flatconditioning only. Sourceconstructor never sees decodergrades or core score. Positive sourcecaps never reject a family.',sealing='Single-executor procedural separation of answer/input/outputfiles; no OS-enforced or independentevaluatorblinding claim.',code=[pin(p) for p in sorted((ROOT/'scripts').glob('m101_1175_*.py'))])
 write(R/'DECODER_FREEZE1175.json',protocol);checkpoint('DECODER_FREEZE1175 before fresh ladder plants')
 if not survivors:
  write(R/'LADDER1175.json',dict(rows=[],Lstar={},status='NO_NH24_SURVIVOR'));write(R/'OWNER_GATE1175.json',dict(status='NOT_POWERED',fresh_cases=0));clock('stage3_no_survivor');checkpoint('stage3 no powered naming-hidden rung');return
 packets={n:[produce(n,i) for i in range(2)] for n in survivors};write(R/'LADDER_INPUT_SEAL1175.json',dict(packets=packets,before_any_decode=True));rows=[]
 for name in survivors:
  for rung in ('C24','C12','M24','R'):
   plants=[rung_call(name,rung,packets[name][i],i) for i in range(2)];nulls=[rung_call(name,rung,packets[name][i],i,null=True) for i in range(2)];powered=all(p.get('grade',{}).get('success',False) for p in plants) and all(p.get('unreadable_certified',False) for p in nulls);rows.append(dict(id=name,rung=rung,status='FULL_POWERED' if powered else 'WALL',plants=plants,nulls=nulls));write(R/'LADDER1175.json',dict(rows=rows,Lstar={n:next((h for h in ('R','M24','C12','C24') if any(r['id']==n and r['rung']==h and r['status']=='FULL_POWERED' for r in rows)),None) for n in survivors}))
 Lstar={n:next((h for h in ('R','M24','C12','C24') if any(r['id']==n and r['rung']==h and r['status']=='FULL_POWERED' for r in rows)),None) for n in survivors};powered=[n for n in survivors if Lstar[n] is not None]
 if not powered:gate=dict(status='NOT_POWERED',fresh_cases=0)
 else:
  name=min(powered,key=lambda n:(['R','M24','C12','C24'].index(Lstar[n]),survivors.index(n)));rung=Lstar[name];write(R/'GATE_FREEZE1175.json',protocol|dict(selected=name,rung=rung));checkpoint('stage3 gate freeze '+name+' '+rung)
  gp=[produce(name,i,gate=True) for i in range(4)];write(R/'GATE_INPUT_SEAL1175.json',dict(packets=gp,before_any_decode=True));outputs=[rung_call(name,rung,gp[i],i,null=null,gate=True) for null in (False,True) for i in range(4)];write(R/'GATE_OUTPUT_SEAL1175.json',dict(outputs=[o.get('output') for o in outputs],before_any_grade=True))
  for i,r in enumerate(outputs[:4]):
   a=read(ROOT/gp[i]['answer']['path']) if gp[i].get('status')=='PASS' else None;o=read(ROOT/r['output']['path']) if r.get('status')=='SAT' else dict(status=r['status']);r['grade']=grade(o,a) if a else dict(success=False,correct=None)
  good=sum(o.get('grade',{}).get('success',False) for o in outputs[:4]);passed=good>=3 and all(o.get('unreadable_certified',False) for o in outputs[4:]);gate=dict(status='PASS' if passed else 'FAIL',selected=name,rung=rung,correct=[o['grade']['correct'] for o in outputs[:4]],successes=good,outputs=outputs,packets=gp,fresh_cases=4,all8sealed_before_grade=True)
 write(R/'OWNER_GATE1175.json',gate);write(R/'LADDER1175.json',dict(rows=rows,Lstar=Lstar));clock('stage3_complete',Lstar=Lstar,gate=gate['status']);checkpoint('stage3 complete fresh ladder and owner gate')
if __name__=='__main__':main()
