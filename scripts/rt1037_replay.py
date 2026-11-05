"""Replay synthetic 1031 inputs only; historical streams opened after new seals."""
from rt1037_run import *
from rt1037_physical import *

clock('stage2 replay admission and twelve root censuses')
assert read(R/'CONTROLS1037.json')['status']=='PASS'
base=ROOT/'results/cl_ladder_1031_20261104'
ladder=read(base/'LADDER_PROTOCOL1031.json')
gate=read(base/'OWNER_GATE_INPUT_SEAL1031.json')
expected={'151':[5,1,1,1,2,1],'16':[27,3,1,3,20,1]}
rootrows=[];summaries=[]
for rung in ('151','16'):
    for row in [x for x in ladder['calls'] if x['rung']==rung]:
        assert sha(row['packet']['path'])==row['packet']['sha256']
        p=normalize(read(row['packet']['path']))
        output,s=solve('replay_roots_'+row['name'],p,mode=0,cap=60,seed=row['seed'])
        summaries.append(s)
        root=next(x for x in output if x['type']=='roots')
        rootrows.append(dict(name=row['name'],rung=rung,plant=row['plant'],
                         expected=expected[rung][row['plant']],actual=root['count'],rows=root['rows'],summary=s))
seal('REPLAY_ROOT_OUTPUT_SEAL1037',summaries)
agree=all(x['expected']==x['actual'] and x['summary']['status']=='CENSUS_COMPLETE' for x in rootrows)
write(R/'REPLAY1037.json',dict(status='ROOTS_AGREE_RECOVERY_PENDING' if agree else 'ROOT_DISAGREEMENT',
      root_counts=rootrows,root_count_agreement=agree,recoveries=[]))
if not agree:
    clock('stage2 stopped root mismatch requires992 diagnosis')
    raise RuntimeError('ROOT_DISAGREEMENT; run permitted992 diagnostic before fresh gate')

clock('stage2 sealed-input recovery replay')
calls=[]
for row in [x for x in ladder['calls'] if x['rung']=='151']:
    p=normalize(read(row['packet']['path']))
    output,s=solve('replay_'+row['name'],p,cap=240,seed=row['seed'])
    calls.append((dict(row,group='ladder151',kind='positive'),p,output,s))
for row in gate['calls']:
    assert sha(row['packet']['path'])==row['packet']['sha256']
    p=normalize(read(row['packet']['path']))
    # Read historical cap from the input packet, under frozen upper300 seconds.
    original=read(row['packet']['path']);cap=original.get('cap',300)
    assert cap<=300
    output,s=solve('replay_'+row['name'],p,cap=cap,seed=row['seed'])
    calls.append((dict(row,group='gate1031'),p,output,s))
seal('REPLAY_OUTPUT_SEAL1037',[x[3] for x in calls])

# Historical output streams and evaluator answers are opened only below this seal.
oldstreams={}
for sealfile in ('LADDER_151_OUTPUT_SEAL1031.json','OWNER_GATE_OUTPUT_SEAL1031.json'):
    for f in read(base/sealfile)['outputs']:
        assert sha(f['path'])==f['sha256']
        path=Path(f['path']);old=[json.loads(line) for line in path.read_text().splitlines()]
        oldstreams[path.stem]=old
grades=[]
for row,p,output,s in calls:
    name=row['name'];witness=next((x for x in output if x['type']=='witness'),None)
    ans=None
    if row['kind']=='positive':
        ans=read(row['answer'])
        ans['text']=ans.get('text',ans.get('source',{}).get('text'))
        assert ans['text'] is not None
    selected=grade(witness,p,ans);selected.pop('text',None)
    matching=[v for k,v in oldstreams.items() if k==name or k.startswith(name+'_')]
    assert len(matching)==1,(name,list(oldstreams))
    oldrows=matching[0]
    oldw=next((dict(x,keyword=x.get('keyword',x.get('w'))) for x in oldrows if 'q' in x and ('w' in x or 'keyword' in x)),None)
    oldgrade=grade(oldw,p,ans);oldgrade.pop('text',None)
    grades.append(dict(name=name,group=row['group'],kind=row['kind'],plant=row['plant'],
        rebuilt=selected,historical=oldgrade,rebuilt_status=s['status'],historical_summary=oldrows[-1],
        same_owner_grade=selected['owner_pass']==oldgrade['owner_pass'],
        same_key=bool(witness and oldw and witness['keyword']==oldw['keyword'] and witness['q']==oldw['q']),
        one_succeeds_other_caps=bool(selected['owner_pass']!=oldgrade['owner_pass']),summary=s))
positive=[x for x in grades if x['group']=='gate1031' and x['kind']=='positive']
negative=[x for x in grades if x['group']=='gate1031' and x['kind']!='positive']
gatepasses=sum(x['rebuilt']['owner_pass'] for x in positive)
write(R/'REPLAY1037.json',dict(status='COMPLETE',root_counts=rootrows,root_count_agreement=agree,
      recoveries=grades,ladder151_passes=sum(x['rebuilt']['owner_pass'] for x in grades if x['group']=='ladder151'),
      historical_ladder151_passes=sum(x['historical']['owner_pass'] for x in grades if x['group']=='ladder151'),
      replay_gate_positive_passes=gatepasses,historical_gate_positive_passes=sum(x['historical']['owner_pass'] for x in positive),
      negative_outputs=sum(x['summary']['keys'] for x in negative),
      replay_gate_pass=gatepasses>=3 and all(x['summary']['keys']==0 for x in negative)))
clock('stage2 replay complete')
checkpoint('stage2 independent synthetic root and sealed recovery replay')
