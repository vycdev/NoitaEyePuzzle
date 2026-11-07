"""Fresh paired ladder and every required owner gate; outputs sealed first."""
from m102_1181_models import *
from m102_1181_a4 import grade
from m102_1181_readability import score

def call(name,ct,crib,cap,tag):
 sp=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';spec=dict(name=name,ct=ct,crib=crib,seconds=cap);write(sp,spec);row=child('scripts/m102_1181_decode.py',[sp,op],cap+10,tag)
 if not op.exists():write(op,dict(status='CAPPED',reason=row['reason']))
 return dict(spec=spec,input=pin(sp),output=pin(op),outer_reason=row['reason'],cap=cap)

def fresh(name,seed,tag):
 sp=G/f'inputs/{tag}_source.json';op=G/f'outputs/{tag}_source.json';answer=G/f'answers/{tag}_plant.json';spec=dict(name=name,seed=seed,seconds=40,output=str(answer));write(sp,spec)
 script='scripts/m102_1181_port_source.py' if name in PORT else 'scripts/m102_1181_admission_v3.py';args=[sp,op] if name in PORT else ['one',sp,op];row=child(script,args,48,tag+'_source');rr=read(op) if op.exists() else dict(verdict='CAP',reason=row['reason'])
 if rr['verdict']!='WITNESS':return dict(status='SOURCE_CAP',seed=seed,result=rr)
 parent=read(answer);nullpath=G/f'answers/{tag}_null.json';nullct=encode(name,parent['key'],parent['plaintext'],commuting=True);null=parent|dict(ciphertext=nullct,is_null=True,commuting_forward=True)
 if name in PORT:null['key']=parent['key']|dict(charts=[[(x+7*b)%83 for x in range(83)] for b in range(9)]);null['commuting_forward']=False
 write(nullpath,null);return dict(status='READY',seed=seed,plant=pin(answer),null=pin(nullpath))

def graded(name,case,answer):
 result=grade(case['spec'],ROOT/case['output']['path'],answer);rr=read(ROOT/case['output']['path'])
 result['readable_v3']=False
 if rr['status']=='SAT':result['readability']=score(rr['plaintext']);result['readable_v3']=result['readability']['accepted_v3']
 return result

def gate(names,ladder):
 rows=[]
 protocol=dict(designs=names,rungs={n:ladder[n]['Lstar'] for n in names},plants={n:[1181400000+100*DESIGNS.index(n)+i for i in range(4)] for n in names},nulls={n:[1181450000+100*DESIGNS.index(n)+i for i in range(4)] for n in names},caps={n:900 if ladder[n]['Lstar']=='R' else 600 for n in names},source_cap=40,rule='>=3of4 >=1007of1027; exact reencryption of all messages; all remaining differences certified by both complete legal keys; all4matched nulls not readable by frozen A27v3. Seal all8 before any grade.',files=[pin(p) for p in sorted((ROOT/'scripts').glob('m102_1181_*.py'))])
 write(R/'GATE_FREEZE1181.json',protocol);checkpoint('stage3 gate freeze for every powered design')
 for name in names:
  pending=[];rung=ladder[name]['Lstar'];cap=protocol['caps'][name];k=0 if rung=='R' else int(rung[1:])
  for i,seed in enumerate(protocol['plants'][name]):
   pair=fresh(name,seed,f'gate_{name}_{i}')
   if pair['status']!='READY':pending.append(dict(index=i,status='SOURCE_CAP',pair=pair));continue
   for kind in ('plant','null'):
    answer=ROOT/pair[kind]['path'];obj=read(answer);crib=None if not k else [x[:k] for x in obj['plaintext']];cc=call(name,obj['ciphertext'],crib,cap,f'gate_{name}_{i}_{kind}');pending.append(dict(index=i,kind=kind,answer=pair[kind],call=cc,status='SEALED'))
  seal=[dict(index=x['index'],kind=x.get('kind'),output=x.get('call',{}).get('output'),input=x.get('call',{}).get('input')) for x in pending];write(R/f'GATE_SEAL_{name}_1181.json',dict(outputs=seal,sealed_before_grading=True))
  results=[]
  for x in pending:
   if x['status']=='SEALED':results.append(dict(index=x['index'],kind=x['kind'],**graded(name,x['call'],ROOT/x['answer']['path'])))
   else:results.append(x)
  plants=[x for x in results if x.get('kind')=='plant'];nulls=[x for x in results if x.get('kind')=='null'];success=sum(x['correct']>=1007 and x['exact_reencryption'] and x['all_residuals_equivalent'] for x in plants);passed=len(plants)==4 and len(nulls)==4 and success>=3 and not any(x['readable_v3'] for x in nulls)
  rows.append(dict(name=name,rung=rung,status='PASS' if passed else 'FAIL',successes=success,results=results,seal=pin(R/f'GATE_SEAL_{name}_1181.json')));write(R/'OWNER_GATE1181.json',dict(rows=rows,gated=[x['name'] for x in rows if x['status']=='PASS']))
 if not names:write(R/'OWNER_GATE1181.json',dict(rows=[],gated=[],status='NOT_REACHED_NO_LSTAR',reason='No fresh ladder rung recovered both plants to the owner threshold. No actual-input authorization is released.'))

def main():
 clock('stage3_start');freeze=read(R/'DECODER_FREEZE1181.json');names=freeze['designs'];rows={}
 for name in names:
  pairs=[fresh(name,seed,f'ladder_{name}_{i}') for i,seed in enumerate(freeze['plants'][name])];rungs=[]
  for rung in freeze['rungs']:
   k=0 if rung=='R' else int(rung[1:]);cap=freeze['caps']['R' if rung=='R' else 'crib'];pending=[]
   for i,pair in enumerate(pairs):
    if pair['status']!='READY':pending.append(dict(index=i,status='SOURCE_CAP',pair=pair));continue
    for kind in ('plant','null'):
     ap=ROOT/pair[kind]['path'];obj=read(ap);crib=None if not k else [x[:k] for x in obj['plaintext']];cc=call(name,obj['ciphertext'],crib,cap,f'ladder_{name}_{rung}_{i}_{kind}');pending.append(dict(index=i,kind=kind,answer=pair[kind],call=cc,status='SEALED'))
   write(R/f'LADDER_SEAL_{name}_{rung}_1181.json',dict(cases=[dict(index=x['index'],kind=x.get('kind'),output=x.get('call',{}).get('output')) for x in pending],sealed_before_grading=True))
   results=[]
   for x in pending:
    if x['status']=='SEALED':results.append(dict(index=x['index'],kind=x['kind'],**graded(name,x['call'],ROOT/x['answer']['path'])))
    else:results.append(x)
   plants=[x for x in results if x.get('kind')=='plant'];nulls=[x for x in results if x.get('kind')=='null'];powered=len(plants)==len(nulls)==2 and all(x['correct']>=1007 and x['exact_reencryption'] and x['all_residuals_equivalent'] for x in plants) and not any(x['readable_v3'] for x in nulls);rungs.append(dict(rung=rung,results=results,powered=powered,cap=cap));rows[name]=dict(rungs=rungs,Lstar=next((x['rung'] for x in reversed(rungs) if x['powered']),None));write(R/'LADDER1181.json',rows)
 gate([n for n in names if rows[n]['Lstar']],rows);clock('stage3_complete');checkpoint('stage3 complete paired ladders and every required owner gate')
if __name__=='__main__':main()
