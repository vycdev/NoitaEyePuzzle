"""Authorized frozen replays, independent census and certificate comparison."""
from er1087_certificates import *
DIRS={1079:'marathon85_1079_20261105',1081:'steptable_1081_20261105',1084:'marathon86_1084_20261105',1083:'starprop_1083_20261105'}
def pinned(p):
    path=locate(p['path']);assert sha(path)==p['sha256'],p['path'];return path
def calls(z):
    if isinstance(z,dict):
        if 'input' in z and 'output' in z:yield z
        else:
            for v in z.values():yield from calls(v)
    elif isinstance(z,list):
        for v in z:yield from calls(v)
def seal_for(d,name,kind):
    if kind=='eye':suffixes=['_EYE_CLASS_SEAL','_EYE_KEY_SEAL']
    elif kind=='null':suffixes=['_EYE_NULL_OUTPUT_SEAL','_EYE_NULL_SEAL']
    else:suffixes=['_'+kind+'_OUTPUT_SEAL']
    paths=[p for p in d.glob(name+'*.json') if any(s in p.name for s in suffixes)]
    assert len(paths)==1,(name,kind,paths)
    return paths[0]
def decode_input(call,step,model):
    p=pinned(call['input']);n=call.get('n',83);A=call.get('A',27)
    if p.suffix=='.json':return read(p)['ciphertext'],n,A
    v=list(map(int,p.read_text().split()));off=0
    if step!=1079:
        expected=sum(table(model,n,A),[])
        assert v[:n*A]==expected,('TABLE_DIFFERENCE',model)
        off=n*A
    B=v[off];off+=1;ct=[]
    for _ in range(B):
        size=v[off];off+=1;ct.append(v[off:off+size]);off+=size
    assert off==len(v)
    return ct,n,A
def old_classes(obj):return {tuple(sum(w['text'],[])) for w in obj['witnesses']}
def get_cohort(d,name,phase,step):
    if step==1081 and name in ['TERNARY','LENSREV']:
        o=d/f'FIXED_{phase}_OUTPUT_SEAL1081.json';i=d/f'FIXED_{phase}_INPUT_SEAL1081.json'
        source=next(z for z in read(i)['cohorts'] if z.get('machine',z.get('model'))==name)
        cc=[z for z in calls(read(o)) if z.get('machine')==name]
    else:
        pattern=name+('*_free_' if False else '*')+phase+'_OUTPUT_SEAL*.json'
        ps=list(d.glob(pattern));assert len(ps)==1,(name,ps)
        o=ps[0];i=Path(str(o).replace('OUTPUT_SEAL','INPUT_SEAL'))
        source=read(i);cc=list(calls(read(o)))
    return cc,source,[pin(o),pin(i)]
def freeze():
    rows=[]
    for item in read(R/'REPLAY_FREEZE1087.json')['items']:
        name,step=item['model'],item['step'];d=ROOT/'results'/DIRS[step]
        eye=seal_for(d,name,'eye');null=seal_for(d,name,'null')
        cc,cohort,pins=get_cohort(d,name,item['gate'],step)
        relevant=list(calls(read(eye)))+list(calls(read(null)))+cc
        rows.append(dict(**item,seals=[pin(eye),pin(null),*pins],calls=relevant,cohort=cohort))
    write(R/'REPLAY_INPUT_FREEZE1087.json',dict(before_any_Eye_replay=True,items=rows,controls=pin(R/'CONTROLS1087.json')))
    checkpoint('freeze exact historical replay inputs and reference complete class sets')
def check_certificates(row,cts):
    name,step=row['model'],row['step'];base=name.split('_')[0];cohort=row['cohort'];out=[]
    for case in cohort['cases']:
        truth=read(pinned(case['answer']))['plaintext'];parent=read(pinned(case['plant']))['ciphertext']
        if 'nulls' in case:nul=case['nulls']
        else:nul=[dict(input=case['null'],certificate=case.get('certificate',case.get('null_certificate')))]
        answer=read(pinned(case['answer']))
        A=29 if name.endswith('FI29') else 32 if name.endswith('EN32') else 27
        model=base
        if base=='P':model='K'+str(answer['witness']['parameter_k'])
        T=table(model,83,A)
        for null in nul:
            child=read(pinned(null['input']))['ciphertext'];cert=read(pinned(null['certificate']))
            out.append(dict(kind='gate_null',i=case['i'],certificate=null['certificate'],**check(parent,child,cert,T,truth)))
    # The parent and child ciphertexts are the same already authorized replay
    # inputs. No second solver or extra Eye experiment is performed here.
    parent=next(ct for label,ct in cts if 'parent' in label)
    d=ROOT/'results'/DIRS[step]
    for j in range(4):
        child=next(ct for label,ct in cts if 'eye' in label.lower() and f'null{j}' in label)
        paths=list(d.glob(name+f'*EYE_NULLCERT{j}_*.json'));assert len(paths)==1,(name,j,paths)
        cert=read(paths[0]);out.append(dict(kind='Eye_parent_null',i=j,certificate=pin(paths[0]),**check(parent,child,cert)))
    return out
def run():
    assert read(R/'CONTROLS1087.json')['status']=='PASS'
    done=[]
    for row in read(R/'REPLAY_INPUT_FREEZE1087.json')['items']:
        name,step=row['model'],row['step'];base=name.split('_')[0]
        clock('before_replay_item',item=name)
        records=[];cts=[];characters=0;verdict='REPLAY_AGREES'
        for call in row['calls']:
            ct,n,A=decode_input(call,step,'K5' if base=='P' else base)
            cts.append((call['label'],ct));expected=read(pinned(call['output']));refcomplete=expected['status']=='COMPLETE'
            if not refcomplete:verdict='REPLAY_CAPPED'
            models=['K'+str(k) for k in range(5,13)] if base=='P' else [base]
            actual=set();components=[];start=time.monotonic()
            for m in models:
                remain=300-(time.monotonic()-start)
                if remain<=0:verdict='REPLAY_CAPPED';break
                obj,own=solve(table(m,n,A),ct,f'replay_{name}_{call["label"]}_{m}',min(300,remain))
                components.append(own);characters+=recount(table(m,n,A),ct,obj)
                actual.update(tuple(w['flat']) for w in obj['witnesses'])
                if obj['status']!='COMPLETE':verdict='REPLAY_CAPPED';break
            reference=old_classes(expected)
            newcomplete=all(c['status']=='COMPLETE' for c in components) and len(components)==len(models)
            rec=dict(label=call['label'],reference_input=call['input'],reference_output=call['output'],reference_status=expected['status'],reference_complete=refcomplete,expected_classes=len(reference),actual_classes=len(actual),components=components,complete=newcomplete and refcomplete,new_exhausted=newcomplete)
            if (refcomplete and actual-reference) or (newcomplete and reference-actual):
                verdict='REPLAY_DISAGREES';write(R/'EXACT_DIFFERENCE1087.json',dict(item=name,label=call['label'],missing=[list(x) for x in sorted(reference-actual)] if newcomplete else [],unresolved_reference_classes=0 if newcomplete else len(reference-actual),extra=[list(x) for x in sorted(actual-reference)] if refcomplete else [],reference_output=call['output'],components=components))
            records.append(rec)
            if verdict=='REPLAY_DISAGREES':break
        certificates=[]
        if verdict!='REPLAY_DISAGREES':
            try:
                with slot():certificates=check_certificates(row,cts)
            except AssertionError as e:
                verdict='REPLAY_DISAGREES';write(R/'EXACT_DIFFERENCE1087.json',dict(item=name,certificate_error=str(e)))
        result=dict(item=name,step=step,verdict=verdict,calls=records,certificates=certificates,forward_characters=characters)
        write(R/f'REPLAY_{name}1087.json',result);done.append(result)
        write(R/'REPLAY_SUMMARY1087.json',dict(items=[{k:r[k] for k in ['item','step','verdict','forward_characters']} for r in done]))
        print('ITEM',name,verdict,flush=True)
        if verdict=='REPLAY_DISAGREES':
            clock('stage1_disagreement_stop',item=name);checkpoint('record independent replay disagreement; stop subsequent experiments');return
        if clock('after_replay_item',item=name)>5400:break
    clock('stage1_replays_complete');checkpoint('independent frozen Eye and gate class-set replay results')
def final_compare():
    rows=[];disagrees=[]
    for item in read(R/'REPLAY_SUMMARY1087.json')['items']:
        result=read(R/f'REPLAY_{item["item"]}1087.json')
        for c in result['calls']:
            reference=old_classes(read(pinned(c['reference_output'])));actual=set()
            for component in c['components']:
                actual.update(tuple(w['flat']) for w in read(ROOT/component['output']['path'])['witnesses'])
            extra=actual-reference
            refcomplete=c.get('reference_complete',True)
            newcomplete=c.get('new_exhausted',c['complete'])
            bad=(refcomplete and bool(extra)) or (newcomplete and bool(reference-actual))
            if bad:
                disagrees.append(dict(item=item['item'],label=c['label'],extra=[list(x) for x in sorted(extra)],missing=[list(x) for x in sorted(reference-actual)] if c['complete'] else [],complete=c['complete']))
            rows.append(dict(item=item['item'],label=c['label'],complete=c['complete'],reference_complete=refcomplete,new_complete=newcomplete,saved_classes=len(actual),reference_classes=len(reference),legal_extras=len(extra) if refcomplete else None,exact_set_agrees=c['complete'] and actual==reference))
    write(R/'REPLAY_FINAL_COMPARISON1087.json',dict(status='REPLAY_DISAGREES' if disagrees else 'PASS',rows=rows,disagreements=disagrees,rule='A constructive legal extra contradicts a complete reference even if the new search caps; missing classes count as disagreement only after new exhaustion. Caps never agreement.'))
    assert not disagrees,disagrees
    print('Every comparable complete set agrees; no saved prefix contradicts an exhausted set.',flush=True)
    checkpoint('audit every complete set and capped prefix before interval controls')
if __name__=='__main__':
    if '--freeze' in sys.argv:freeze()
    elif '--final-compare' in sys.argv:final_compare()
    else:run()
