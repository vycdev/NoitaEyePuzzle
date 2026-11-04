"""Freeze and independently replay synthetic natural-crib puzzle calls."""
import argparse
from collections import Counter
from nr1010_common import *
from nr1010_solver import Solver,verify,alphabet

LENGTHS=[98,102,117,101,136,123,118,119,113]

def old_input(path):
    values=list(map(float,Path(path).read_text().split()))
    N,A,B=map(int,values[:3]);assert N==83 and B==9
    size=sum(2+n+p for n,p in zip(LENGTHS,SHAPE));pos=len(values)-size
    assert pos==9+2*(A+1)+4+83,(path,pos)
    assert values[9:10+A]==[A,*range(A)] and values[10+A:11+2*A]==[A,*range(A)]
    assert values[pos-83:pos]==[-1]*83,'historical call supplied a naming oracle'
    assert values[6:9]==[0,0,-1],'historical mode/skip differs from full unknown search'
    C=[];crib=[]
    for n,p in zip(LENGTHS,SHAPE):
        assert values[pos:pos+2]==[n,p],(path,pos,values[pos:pos+2])
        pos+=2;C.append(list(map(int,values[pos:pos+n])));pos+=n
        crib.append(list(map(int,values[pos:pos+p])));pos+=p
    assert pos==len(values)
    return C,crib,A

def freeze():
    clock('STAGE2_REPLAY_FREEZE_BEGIN');tasks=[]
    for step in [1004,1002]:
        plans=read(hist(step,'gate_plans.json'))
        if step==1004:
            groups=[(p['arm'],p['plant'],p['hidden']) for p in plans]
        else:
            # Read only plan fields, never historical witnesses or answers.
            groups=[('A27',p['plant'],p.get('hidden',p.get('hidden_index'))) for p in plans if p.get('A',27)==27]
        for arm,plant,hidden in groups:
            menu=read(hist(step,f'GATE_menu_{arm}_{plant}.json'))
            if hidden is None:
                base=read(hist(step,'menu_A27.json'))
                truths=[i for i,r in enumerate(menu['real']) if r['prefixes']!=base['real'][i]['prefixes']]
                assert len(truths)==1,truths
                hidden=truths[0]
            indexes=[hidden]
            wrong=[i for i in range(len(menu['real'])) if i!=hidden]
            wrong.sort(key=lambda i:hashlib.sha256(f'1010030001:{step}:{arm}:{plant}:{i}'.encode()).hexdigest())
            indexes.extend(wrong[:10])
            for index in indexes:
                name=f'GATE_{arm}_p{plant}_real_{index:0{5 if step==1004 else 4}d}'+('_r1' if step==1004 else '')
                path=hist(step,f'inputs/{name}.in');assert path.exists(),path
                C,crib,A=old_input(path)
                assert crib==[[alphabet(A).index(c) for c in t] for t in menu['real'][index]['prefixes']]
                tasks.append({'step':step,'arm':arm,'plant':plant,'index':index,'truth':index==hidden,'name':name,
                   'path':str(path),'input_sha256':sha(path),'packet_hash':digest(C),'crib_hash':digest(crib),'A':A,
                   'cap':600 if step==1004 else 60})
    assert sum(t['truth'] for t in tasks)==20
    assert sum(not t['truth'] for t in tasks)==200
    write(OUT/'REPLAY_FREEZE1010.json',{'before_solver':True,'seed':1010030001,'calls':tasks,'no_original_witness_read':True})
    clock('STAGE2_REPLAY_FROZEN',truths=20,wrong=200)

def solve():
    clock('STAGE2_SYNTHETIC_REPLAY_BEGIN');tasks=read(OUT/'REPLAY_FREEZE1010.json')['calls'];rows=[]
    with Solver() as solver:
        for i,t in enumerate(tasks):
            assert sha(t['path'])==t['input_sha256']
            C,crib,A=old_input(t['path']);r=solver.solve(C,crib,A,cap=t['cap'])
            path=GEN/'replay_outputs'/f'{i:03d}.json';write(path,r)
            rows.append({'task':i,'name':t['name'],'truth':t['truth'],'step':t['step'],'A':A,
                'status':r['status'],'keys':len(r['witnesses']),'seconds':r['seconds'],'nodes':r['nodes'],
                'output_path':str(path),'output_sha256':sha(path)})
            if t['truth'] or i%20==0:print(i,t['name'],r['status'],len(r['witnesses']),r['seconds'],flush=True)
            write(GEN/'replay_progress.json',rows)
    write(OUT/'CONSUMER_OUTPUT_SEAL1010.json',{'before_comparison':True,'freeze_sha256':sha(OUT/'REPLAY_FREEZE1010.json'),'calls':rows})
    clock('STAGE2_SYNTHETIC_OUTPUTS_SEALED',calls=len(rows))

def compare():
    clock('STAGE2_COMPARISON_BEGIN')
    tasks=read(OUT/'REPLAY_FREEZE1010.json')['calls'];sealed=read(OUT/'CONSUMER_OUTPUT_SEAL1010.json')['calls']
    old4=read(hist(1004,'GATE_logical.json'));old2=read(hist(1002,'GATE_calls.json'))
    lookup4={r['name']:r for r in old4};lookup2={r['name']:r for r in old2}
    rows=[]
    for t,s in zip(tasks,sealed):
        assert sha(s['output_path'])==s['output_sha256'];r=read(s['output_path'])
        old=(lookup4 if t['step']==1004 else lookup2)[t['name'].removesuffix('_r1')]
        C,crib,A=old_input(t['path'])
        if t['truth']:
            # Answer access is confined to explicit historical synthetic controls,
            # after every independent replay output has been sealed.
            ans=read(hist(t['step'],f"answers/GATE_{t['arm']}_{t['plant']}.json"))
            write(GEN/f"answer_fields_{t['step']}_{t['arm']}_{t['plant']}.json",list(ans))
            texts=ans.get('texts',ans.get('text',ans.get('plaintext',ans.get('plain'))))
            if texts is None:raise ValueError(list(ans))
            if isinstance(texts[0],str):texts=[[alphabet(A).index(c) for c in p] for p in texts]
            selected=min(r['witnesses'],key=lambda w:(w['word'],w['q'])) if r['witnesses'] else None
            exact=selected is not None and selected['text']==texts
            assert selected is None or verify(C,crib,selected,A)
            oldw=old.get('witnesses',[])
            # Some records store witnesses only in their separate output file.
            oldout=hist(t['step'],f"outputs/{t['name']}.jsonl")
            if not oldw:
                oldw=[v for line in oldout.read_text().splitlines() if '"summary"' not in line for v in [json.loads(line)] if 'q' in v]
            original_selected=min(oldw,key=lambda w:(w.get('w',w.get('word')),w['q'])) if oldw else None
            witness_matches=(selected is not None and original_selected is not None and
                selected['word']==original_selected.get('w',original_selected.get('word'))[:2] and
                selected['q']==original_selected['q'] and selected['text']==original_selected['text'])
            verdict=('UNRESOLVED_CAP' if 'CAP' in r['status'] else
               'REPLAY_AGREES' if exact and witness_matches else 'REPLAY_DISAGREES')
            rows.append({**s,'verdict':verdict,'selected_exact_match':exact,'original_complete_witness_matches':witness_matches,
               'exact_characters':1027 if exact else None,'independent_reencryption':selected is not None,
               'original_hits':old['hits'],'original_exhaustive':old['exhaustive'],'original_witnesses':len(oldw),
               'answer_sha256':sha(hist(t['step'],f"answers/GATE_{t['arm']}_{t['plant']}.json"))})
        else:
            verdict='UNRESOLVED_CAP' if 'CAP' in r['status'] or not old['exhaustive'] else ('REPLAY_AGREES' if not r['witnesses'] and not old['hits'] else 'REPLAY_DISAGREES')
            rows.append({**s,'verdict':verdict,'original_hits':old['hits'],'original_exhaustive':old['exhaustive']})
    write(OUT/'CONSUMER_REPLAY1010.json',{'calls':rows,'verdict_counts':dict(Counter(r['verdict'] for r in rows)),
       'truths':sum(r['truth'] for r in rows),'wrong':sum(not r['truth'] for r in rows)})
    clock('STAGE2_COMPARISON_SEALED',verdicts=dict(Counter(r['verdict'] for r in rows)))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','solve','compare']);args=ap.parse_args()
    globals()[args.stage]()
