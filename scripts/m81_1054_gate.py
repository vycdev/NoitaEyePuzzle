"""Fresh owner gates for the two power-qualified arithmetic puzzles."""
import sys;sys.dont_write_bytecode=True
from m81_1054_solver import *
from m81_1054_nulls import null
from m81_1054_pilot import grade
clock('stage4_gate_start')
freeze=read(R/'GATE_FREEZE1054.json')
for field,path in [('model',ROOT/'scripts/m81_1054_model.py'),('solver',ROOT/'scripts/m81_1054_engine.cpp'),('binary',G/'engine'),('null',ROOT/'scripts/m81_1054_nulls.py'),('grader',ROOT/'scripts/m81_1054_pilot.py')]:assert sha(path)==freeze[field]['sha256']
write(R/'GATE_BUILD1054.json',dict(controller=pin(Path(__file__)),freeze=pin(R/'GATE_FREEZE1054.json'),before_generation=True))
entries=[]
for m,model in enumerate(freeze['models']):
    for i,book in enumerate(freeze['books']):
        rng=random.Random(1054410000+100*m+i);key=[rng.randrange(1,83),rng.randrange(82),rng.randrange(82),rng.randrange(83)]
        text,source=plant(book,model,key,1054400000+100*m+i);cipher,collisions=encode(model,key,text,True)
        assert physical(model,key,text)==cipher
        name=f'gate_{model}_{i}';inp=G/f'inputs/{name}.json';ans=G/f'answers/{name}.json'
        write(inp,dict(ciphertext=cipher));write(ans,dict(plaintext=text,key=key,source=source))
        child,cert=null(cipher,1054420000+100*m+i);ni=G/f'inputs/{name}_null.json';write(ni,dict(ciphertext=child));write(R/f'GATE_NULL_{model}_{i}_1054.json',cert)
        entries.append(dict(model=model,case=i,book=book,input=pin(inp),answer=pin(ans),null=pin(ni),facts=facts(cipher,collisions),certificate=pin(R/f'GATE_NULL_{model}_{i}_1054.json')))
write(R/'GATE_INPUT_SEAL1054.json',dict(entries=entries,plants=len(entries),nulls=len(entries),answers_excluded_from_solver=True))
outputs=[]
for kind in ['null','input']:
    for entry in entries:
        cipher=read(ROOT/entry[kind]['path'])['ciphertext'];label=f"gate_{entry['model']}_{entry['case']}_{kind}"
        out,call=solve(entry['model'],cipher,label,cap=freeze['budget_seconds_per_call'])
        outputs.append(dict(model=entry['model'],case=entry['case'],kind=kind,output=call['output'],call=call))
        print(label,'keys',len(out['keys']),'seconds',round(call['wall_seconds'],3),flush=True)
write(R/'GATE_OUTPUT_SEAL1054.json',dict(outputs=outputs,all_outputs_sealed_before_answer_reveal=True,answers_opened_for_grading=False))
grades=[]
for e in entries:
    pos=next(x for x in outputs if (x['model'],x['case'],x['kind'])==(e['model'],e['case'],'input'))
    neg=next(x for x in outputs if (x['model'],x['case'],x['kind'])==(e['model'],e['case'],'null'))
    g=grade(e['model'],read(ROOT/e['input']['path'])['ciphertext'],read(ROOT/e['answer']['path']),read(ROOT/pos['output']['path']))
    g.update(model=e['model'],case=e['case'],null_emissions=len(read(ROOT/neg['output']['path'])['keys']));grades.append(g)
models=[]
for model in freeze['models']:
    gs=[g for g in grades if g['model']==model];passes=sum(g['owner_pass'] for g in gs);neg=sum(g['null_emissions'] for g in gs)
    models.append(dict(model=model,owner_passes=passes,exact=sum(g['exact'] for g in gs),null_emissions=neg,status='GATE_PASS' if passes>=3 and neg==0 else 'GATE_FAIL'))
write(R/'GATE1054.json',dict(models=models,grades=grades,planted_characters=1027*len(entries),selected_reencrypted=sum(g['reencrypted_characters'] for g in grades),outputs=pin(R/'GATE_OUTPUT_SEAL1054.json'),procedural_separation='Same executor created source/answer packets; all production calls receive only ciphertext, all16 output files sealed before grading. No OS-enforced or independent-human blindness claimed.'))
clock('stage4_gate_complete',results=models)
checkpoint('stage4 fresh owner gates graded and equivalent texts certified')
