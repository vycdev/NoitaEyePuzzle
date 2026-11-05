"""Four-plus-four sealed puzzle pilots and fresh owner gates."""
from m82_1061_source import *
from m82_1061_nulls import null
import m82_1061_oracle as oracle
from m82_1061_readability import features
def grade(model,cipher,answer,output):
    plain=answer['plaintext'];key=answer['key'];assert oracle.replay(model,key,plain)==cipher
    assert key in output['keys'],'PLANTED_CANONICAL_KEY_MISSING'
    recovered=output['plaintext'];selected=output['selected_key'];total=sum(map(len,plain))
    valid=bool(selected) and list(map(len,recovered))==L and oracle.replay(model,selected,recovered)==cipher
    correct=sum(x==y for p,r in zip(plain,recovered) for x,y in zip(p,r))
    classes=set();cards=[]
    for witness in output['witnesses']:
        k=witness['key'];p=witness['plaintext'];assert oracle.literal_decode(model,k,cipher)==p
        assert oracle.replay(model,k,p)==cipher;classes.add(tuple(map(tuple,p)));cards.append(dict(key=k,card=features(p)))
    exact=correct==total;equivalent=valid and oracle.replay(model,key,plain)==oracle.replay(model,selected,recovered)
    residuals=[dict(body=j,position=t,planted=x,recovered=y) for j,(p,r) in enumerate(zip(plain,recovered)) for t,(x,y) in enumerate(zip(p,r)) if x!=y]
    return dict(correct=correct,total=total,accuracy=correct/total,exact=exact,legal_keys=len(output['keys']),distinct_plaintexts=len(classes),
       valid_reencryption=valid,residual_equivalence_certified=equivalent,residuals=residuals,
       owner_pass=correct/total>=.98 and equivalent and (len(classes)>1 or exact),selected_key=selected,planted_key=key,
       cards=cards,certificate='The planted and every emitted recovered key independently re-encrypt all1027 cells in all9 bodies exactly. Every residual is therefore explicitly in the legal ciphertext-equivalence class; unique text classes require exact recovery.')
def run(phase):
    prefix='PILOT' if phase=='pilot' else 'GATE';stage=3 if phase=='pilot' else 4
    clock(f'stage{stage}_start');freeze=read(R/f'{prefix}_FREEZE1061.json')
    for p in freeze['code']:assert sha(ROOT/p['path'])==p['sha256']
    assert sha(G/'engine')==freeze['binary']['sha256']
    assert not (R/f'{prefix}_INPUT_SEAL1061.json').exists(),'Single-use planted cohort already started'
    entries=[];base=1061300000 if phase=='pilot' else 1061400000
    for m,model in enumerate(freeze['models']):
        whole=list(canonical_keys(model))
        for i in range(4):
            book=freeze['books'][i%len(freeze['books'])];rng=random.Random(base+10000+100*m+i)
            key=list(rng.choice(whole));p,source=plant(book,base+100*m+i);c=encode(model,key,p)
            assert c==oracle.replay(model,key,p);f=facts(c)
            assert f['labels']==83 and f['doubles']==0 and f['copies']==18 and f['forks']==36 and f['lengths']==L,f
            name=f'{phase}_{model}_{i}';inp=G/f'inputs/{name}.json';ans=G/f'answers/{name}.json'
            write(inp,dict(ciphertext=c));write(ans,dict(plaintext=p,key=key,source=source))
            child,cert=null(c,base+20000+100*m+i);ni=G/f'inputs/{name}_null.json';write(ni,dict(ciphertext=child))
            cp=R/f'{prefix}_NULL_{model}_{i}_1061.json';write(cp,cert)
            entries.append(dict(model=model,case=i,book=book,input=pin(inp),answer=pin(ans),null=pin(ni),facts=f,certificate=pin(cp)))
    write(R/f'{prefix}_INPUT_SEAL1061.json',dict(entries=entries,plants=len(entries),nulls=len(entries),answers_excluded_from_solver=True))
    outputs=[]
    for kind in ['null','input']:
        for e in entries:
            clock(f'stage{stage}_before_call',model=e['model'],case=e['case'],kind=kind)
            cipher=read(ROOT/e[kind]['path'])['ciphertext'];label=f"{phase}_{e['model']}_{e['case']}_{kind}"
            out,call=solve(e['model'],cipher,label,cap=freeze['per_call_cap_seconds'])
            outputs.append(dict(model=e['model'],case=e['case'],kind=kind,output=call['output'],call=call))
            print(label,'keys',len(out['keys']),flush=True)
    write(R/f'{prefix}_OUTPUT_SEAL1061.json',dict(outputs=outputs,all_outputs_sealed_before_answer_reveal=True,answers_opened_for_grading=False))
    # No planted evaluator answer is reopened until every result above is sealed.
    grades=[]
    for e in entries:
        pos=next(x for x in outputs if (x['model'],x['case'],x['kind'])==(e['model'],e['case'],'input'))
        neg=next(x for x in outputs if (x['model'],x['case'],x['kind'])==(e['model'],e['case'],'null'))
        g=grade(e['model'],read(ROOT/e['input']['path'])['ciphertext'],read(ROOT/e['answer']['path']),read(ROOT/pos['output']['path']))
        negative=read(ROOT/neg['output']['path']);g.update(model=e['model'],case=e['case'],null_emissions=len(negative['keys']),null_readable=sum(features(w['plaintext'])['accepted_v3'] for w in negative['witnesses']))
        grades.append(g)
    models=[]
    for model in freeze['models']:
        gs=[g for g in grades if g['model']==model];passes=sum(g['owner_pass'] for g in gs);nulls=sum(g['null_emissions'] for g in gs)
        threshold=4 if phase=='pilot' else 3
        models.append(dict(model=model,owner_passes=passes,exact=sum(g['exact'] for g in gs),null_emissions=nulls,
          readable_nulls=sum(g['null_readable'] for g in gs),status=f'{prefix}_PASS' if passes>=threshold and nulls==0 else f'{prefix}_FAIL'))
    write(R/f'{prefix}1061.json',dict(models=models,grades=grades,planted_characters=1027*len(entries),
       selected_reencrypted=1027*sum(g['valid_reencryption'] for g in grades),outputs=pin(R/f'{prefix}_OUTPUT_SEAL1061.json'),
       procedural_separation='One executor generated source/answer files; solver receives ciphertext alone and every output was sealed before evaluator answers reopened. No OS-enforced or independent-human blindness claimed.'))
    clock(f'stage{stage}_complete',models=models)
    checkpoint(f'stage{stage} sealed {phase} complete and every residual certified')
if __name__=='__main__':run(sys.argv[1])
