"""Four supplied-keyword historical synthetic controls, sealed before grades."""
from rt1037_run import *
from rt1037_physical import *

clock('stage1 supplied-keyword exposed truths')
protocol=read(ROOT/'results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json')
chosen=[x for x in protocol['calls'] if x['rung']=='151' and x['plant']>=2]
calls=[]
for i,row in enumerate(chosen):
    p=normalize(read(row['packet']['path']))
    p['domains']=[[x] for x in read(row['answer'])['w']]
    write(G/f'exposed{i}_packet.json',p)
    rows,s=solve(f'exposed{i}',p,cap=300,seed=1037120000+i)
    calls.append((row,p,rows,s))
seal('EXPOSED_OUTPUT_SEAL1037',[x[3] for x in calls])
grades=[]
for row,p,rows,s in calls:
    ans=read(row['answer']);ans['text']=ans['source']['text']
    witnesses=[x for x in rows if x['type']=='witness']
    result=grade(witnesses[0] if witnesses else None,p,ans)
    result.pop('text',None)
    grades.append(dict(plant=row['plant'],grade=result,summary=s,input_source=row['packet'],answer=pin(row['answer'])))
receipt=read(R/'CONTROLS1037.json');receipt['exposed']=grades
passed=all(x['grade'].get('exact') and x['grade']['owner_pass'] for x in grades)
receipt['status']='PASS' if passed else 'FAILED_CONTROL'
if not passed:receipt['first_divergence']=next(x for x in grades if not x['grade'].get('exact'))
write(R/'CONTROLS1037.json',receipt)
clock('stage1 complete '+receipt['status'])
checkpoint('stage1 independent controls '+receipt['status'].lower())
if not passed:raise RuntimeError('FAILED_CONTROL exposed supplied-keyword truth')
