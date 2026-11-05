"""Four-plant/four-null per model sealed recovery pilot; no Eye access."""
import sys;sys.dont_write_bytecode=True
from m81_1054_solver import *
from m81_1054_nulls import null
def literal_decode(model,key,cipher):
    k,u,v,q=key;rows=[]
    for c in cipher:
        z=q;previous=0;plain=[]
        for y in c:
            h=(u*previous+v*previous*previous) if model=='QROW' else (u*sum(range(previous+1))+v*(previous%3))
            candidates=[x for x in range(27) if (z+k*((x+h)%82+1))%83==y]
            if len(candidates)!=1:return None
            x=candidates[0];plain.append(x);previous=x;z=y
        rows.append(plain)
    return rows
def grade(model,cipher,answer,output):
    p=answer['plaintext'];key=answer['key'];assert physical(model,key,p)==cipher
    assert key in output['keys'],'PLANTED_KEY_MISSING_FROM_COMPLETE_CENSUS'
    recovered=output['plaintext'];selected=output['selected_key']
    valid=bool(selected) and all(0<=x<27 for row in recovered for x in row) and physical(model,selected,recovered)==cipher
    correct=sum(x==y for a,b in zip(p,recovered) for x,y in zip(a,b));total=sum(map(len,p))
    alternatives=[]
    for candidate in output['keys']:
        text=literal_decode(model,candidate,cipher);assert text is not None and physical(model,candidate,text)==cipher
        alternatives.append(tuple(map(tuple,text)))
    unique=len(set(alternatives));exact=correct==total
    residuals=[dict(body=j,position=t) for j,(a,b) in enumerate(zip(p,recovered)) for t,(x,y) in enumerate(zip(a,b)) if x!=y]
    equivalent=valid and physical(model,key,p)==physical(model,selected,recovered)
    return dict(correct=correct,total=total,accuracy=correct/total,exact=exact,legal_keys=len(output['keys']),distinct_plaintexts=unique,valid_reencryption=valid,reencrypted_characters=total if valid else 0,residuals=residuals,residual_equivalence_certified=equivalent,owner_pass=correct/total>=.98 and equivalent and (unique>1 or exact),planted_key=key,selected_key=selected,certificate='Both legal keys independently re-encrypt all nine complete texts to the identical ciphertext; all complete-census key outputs independently decoded and replayed.')
def main():
    clock('stage3_pilot_start')
    freeze=read(R/'PILOT_FREEZE1054.json');assert sha(G/'engine')==freeze['binary']['sha256']
    write(R/'PILOT_BUILD1054.json',dict(controller=pin(Path(__file__)),solver_wrapper=pin(ROOT/'scripts/m81_1054_solver.py'),freeze=pin(R/'PILOT_FREEZE1054.json'),before_generation=True))
    entries=[]
    for m,model in enumerate(freeze['models']):
        for i in range(4):
            rng=random.Random(1054310000+100*m+i);key=[rng.randrange(1,83),rng.randrange(82),rng.randrange(82),rng.randrange(83)]
            p,source=plant([1095,430][i%2],model,key,1054300000+100*m+i)
            c,collisions=encode(model,key,p,True);assert physical(model,key,p)==c
            name=f'pilot_{model}_{i}';inp=G/f'inputs/{name}.json';ans=G/f'answers/{name}.json'
            write(inp,dict(ciphertext=c));write(ans,dict(plaintext=p,key=key,source=source))
            child,cert=null(c,1054320000+100*m+i);ni=G/f'inputs/{name}_null.json';write(ni,dict(ciphertext=child));write(R/f'PILOT_NULL_{model}_{i}_1054.json',cert)
            entries.append(dict(model=model,case=i,input=pin(inp),answer=pin(ans),null=pin(ni),facts=facts(c,collisions),certificate=pin(R/f'PILOT_NULL_{model}_{i}_1054.json')))
    write(R/'PILOT_INPUT_SEAL1054.json',dict(entries=entries,models=freeze['models'],plants=8,nulls=8,answers_excluded_from_solver=True,procedural_separation=True))
    outputs=[]
    # Search every matched null before the plants. No answer is opened here.
    for kind in ['null','input']:
        for entry in entries:
            cipher=read(ROOT/entry[kind]['path'])['ciphertext'];label=f"pilot_{entry['model']}_{entry['case']}_{kind}"
            out,call=solve(entry['model'],cipher,label,cap=freeze['budget_seconds_per_call'])
            outputs.append(dict(model=entry['model'],case=entry['case'],kind=kind,output=call['output'],call=call))
            print(label,'keys',len(out['keys']),'seconds',round(call['wall_seconds'],3),flush=True)
    write(R/'PILOT_OUTPUT_SEAL1054.json',dict(outputs=outputs,all_outputs_sealed_before_answer_reveal=True,answers_opened_for_grading=False))
    grades=[]
    for entry in entries:
        parent=next(x for x in outputs if (x['model'],x['case'],x['kind'])==(entry['model'],entry['case'],'input'))
        negative=next(x for x in outputs if (x['model'],x['case'],x['kind'])==(entry['model'],entry['case'],'null'))
        answer=read(ROOT/entry['answer']['path']);cipher=read(ROOT/entry['input']['path'])['ciphertext']
        g=grade(entry['model'],cipher,answer,read(ROOT/parent['output']['path']))
        g.update(model=entry['model'],case=entry['case'],null_emissions=len(read(ROOT/negative['output']['path'])['keys']))
        grades.append(g)
    results=[]
    for model in freeze['models']:
        rows=[g for g in grades if g['model']==model];passes=sum(g['owner_pass'] for g in rows);nulls=sum(g['null_emissions'] for g in rows)
        results.append(dict(model=model,owner_passes=passes,exact=sum(g['exact'] for g in rows),null_emissions=nulls,status='PASS_POWER' if passes>=3 and nulls==0 else 'FAIL_POWER'))
    write(R/'PILOT1054.json',dict(models=results,grades=grades,outputs=pin(R/'PILOT_OUTPUT_SEAL1054.json'),planted_characters=8216,selected_reencrypted=sum(g['reencrypted_characters'] for g in grades),eye_access=False,gate_credit=False))
    clock('stage3_complete',results=results)
    checkpoint('stage3 sealed recovery pilots graded without language scores')
if __name__=='__main__':main()
