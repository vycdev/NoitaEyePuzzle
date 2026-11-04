"""Corrected owner gate on fresh replacement cases; returned physical witnesses count even when a census caps. The corrected witness rule applies from the first fresh993gate."""
from a30fn993_common import *
from a30fn993_search import batch,call,hits
from a30fn993_menu import menus,crib
from a30fn993_generate import make,PAIRS
from a30fn993_nulls import null904
from a30fn993_physical import replay
from a30fn993_models import replay as replay_adapter
from a30fn993_ladder import ORDER

def grid(stage,model,rung,jobs,deadline):
    real,decoy=menus(rung);pending=[]
    for tag,packet,kind in jobs:
        for i in packet['menu_indices']:
            pending.append(dict(name=f'{stage}_{model}_{tag}_m{i:04d}',model=model,ct=packet['ciphertext'],crib=crib((real if kind=='real'else decoy)[i],rung),tag=tag,kind=kind,index=i))
    rows=[];remaining=[]
    for off in range(0,len(pending),2):
        if elapsed()+61>=deadline or elapsed()+361>=14400 or used()+422>=18000:
            remaining=[{k:p[k]for k in ['name','tag','kind','index']}for p in pending[off:]];break
        pp=pending[off:off+2]
        ss=batch([{k:p[k]for k in ['name','model','ct','crib']}for p in pp])
        for p,s in zip(pp,ss):rows.append(dict(tag=p['tag'],kind=p['kind'],index=p['index'],**s))
        if stage=='EYE'and any(s['hits']for s in ss):
            remaining=[{k:p[k]for k in ['name','tag','kind','index']}for p in pending[off+len(pp):]];break
        if len(rows)%100==0:
            write(R/f'{stage}_{model}_PROGRESS.json',dict(completed=len(rows),total=len(pending),last=rows[-1]['name']))
            clock(stage+'_progress',model=model,completed=len(rows),total=len(pending))
    seal=G/f'{stage}_{model}_OUTPUT_SEAL.json'
    write(seal,dict(outputs={s['name']:s['output_sha256']for s in rows},sealed_before_grading=True,planned=len(pending),completed=len(rows)))
    write(R/seal.name,dict(inventory_path=str(seal.relative_to(ROOT)),sha256=sha(seal),bytes=seal.stat().st_size,outputs_count=len(rows),sealed_before_grading=True,planned=len(pending),completed=len(rows)))
    index=G/f'{stage}_{model}_CALL_INDEX.json'
    write(index,[dict(name=s['name'],tag=s['tag'],kind=s['kind'],index=s['index'])for s in rows])
    write(R/index.name,dict(inventory_path=str(index.relative_to(ROOT)),sha256=sha(index),bytes=index.stat().st_size,calls=len(rows)))
    if remaining:write(R/f'REQUEST_DRAFT_993_{stage}_{model}.json',dict(submitted=False,model=model,stage=stage,rung=rung,covered=len(rows),planned=len(pending),remaining=remaining,reason='Frozen stage/awake/machine deadline cannot cover next full60s call; no cap extension or restart'))
    clock(stage+'_sealed_checkpoint',model=model,calls=len(rows),remaining=len(remaining))
    return rows,not remaining

def generate_gate(model,rung,j):
    assert (R/'FREEZE_PUSHED993.json').exists()
    real,_=menus(rung);jobs=[];seals=[];certs=[]
    for i,book in enumerate(read(R/'FRESHNESS993.json')['gate_books']):
        hidden=random.Random(993400000+1000*j+i).randrange(len(real))
        ans,ct=make(model,book['book'],real[hidden],rung,993410000+1000*j+i);ans['hidden_index']=hidden
        indices=sorted(random.Random(993420000+1000*j+i).sample([x for x in range(len(real))if x!=hidden],499)+[hidden])
        ap=G/'answers'/f'gate_{model}_{i}.json';ip=G/'inputs'/f'gate_{model}_{i}.json'
        write(ap,ans);packet=dict(ciphertext=ct,menu_indices=indices);write(ip,packet)
        jobs.append((f'p{i}',packet,'real'));seals.append(dict(name=ip.name,sha256=sha(ip),answer_sha256=sha(ap)))
        for k in range(2):
            nul,cert=null904(ct,993500000+1000*j+4*i+k,PAIRS);assert nul is not None,cert
            certs.append(dict(model=model,plant=i,null=k,**cert))
            sample=sorted(random.Random(993510000+1000*j+4*i+k).sample([x for x in range(len(real))if x!=hidden],250)+[hidden])
            packet=dict(ciphertext=nul,menu_indices=sample);ip=G/'inputs'/f'gate_null_{model}_{i}_{k}.json';write(ip,packet)
            jobs.append((f'n{i}_{k}',packet,'real'));seals.append(dict(name=ip.name,sha256=sha(ip)))
    write(R/f'GATE_INPUT_SEAL_{model}.json',dict(records=seals,before_solver=True))
    write(R/f'GATE_NULL_CERTIFICATES_{model}.json',certs)
    return jobs

def gate():
    clock('stage3_gate_before');f=read(R/'FREEZE993.json');out=[]
    assert (R/'FREEZE_PUSHED993.json').exists()
    for item in f['priors']:
        model=item['model'];rung=item['rung'];j=ORDER.index(model)
        if elapsed()+max(180,item['gate_forecast_machine_seconds']/2)+120>=10200 or used()+item['gate_forecast_machine_seconds']+300>=18000:
            out.append(dict(model=model,label='NOT_RUN_TIME_LIMIT',passed=False,calls=0,blocker='Frozen gate forecast plus closeout reserve does not fit remaining Stage3/machine deadline'));continue
        clock('stage3_prior_before',model=model,rung=rung)
        jobs=generate_gate(model,rung,j);rows,complete=grid('GATE',model,rung,jobs,10200)
        # The preceding seal covers all completed plants and nulls before any
        # evaluator file is opened. A partial grid receives no owner gate credit.
        grades=[]
        for i in range(4):
            ans=read(G/'answers'/f'gate_{model}_{i}.json');plant=[s for s in rows if s['tag']==f'p{i}'];null=[s for s in rows if s['tag'].startswith(f'n{i}_')]
            wrong=[s for s in plant if s['index']!=ans['hidden_index']]
            right=next((s for s in plant if s['index']==ans['hidden_index']),None)
            hh=sorted([h for s in plant for h in hits(s['name'])],key=lambda h:(h['w'],h['q']))
            ct=read(G/'inputs'/f'gate_{model}_{i}.json')['ciphertext'];correct=[]
            for h in hh:
                replay(model,h['w'],h['q'],h['text'],ct);replay_adapter(model,h['w'],h['q'],h['text'],ct)
                correct.append(sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y)))
            unique=bool(right)and right['exhaustive']and len(hh)==1 and hh[0]['unseen']==0
            clean=len(plant)==500 and len(null)==502 and all(s['status']=='EMPTY'for s in wrong+null)
            recovered=bool(hh)and correct[0]>=1007 and(not unique or correct[0]==1027)
            residuals=[dict(body=b,position=t,planted=a,recovered=z)for b,(x,y)in enumerate(zip(ans['text'],hh[0]['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]if hh else[]
            if hh:
                replay(model,ans['w'],ans['q'],ans['text'],ct)
                write(R/f'GATE_EQUIVALENCE_{model}_{i}.json',dict(plant=i,model=model,ciphertext_sha256=digest(ct),planted_key_sha256=digest([ans['w'],ans['q']]),selected_key_sha256=digest([hh[0]['w'],hh[0]['q']]),selected_correct=correct[0],residuals=residuals,both_legal_keys_reencrypt_all1027=True,stage1_physical_encrypter='a30fn993_physical.py',second_replay='a30fn993_models.py (independent deck-array direction)'))
            grades.append(dict(plant=i,book=ans['book'],hidden_index=ans['hidden_index'],plant_entries=len(plant),null_entries=len(null),correct=correct,unique_key=unique,recovery=bool(recovered and clean),equivalence_certified=bool(hh),residual_count=len(residuals),wrong_keys=sum(s['hits']for s in wrong),null_keys=sum(s['hits']for s in null),caps=sum(not s['exhaustive']for s in plant+null),control_caps=sum(not s['exhaustive']for s in wrong+null),right_status=right['status']if right else'NOT_COVERED'))
        passed=complete and sum(g['recovery']for g in grades)>=3 and all(g['wrong_keys']==g['null_keys']==g['control_caps']==0 for g in grades)
        result=dict(model=model,rung=rung,label='GATE_PASS'if passed else'GATE_FAIL'if complete else'GATE_PARTIAL',passed=passed,calls=len(rows),complete=complete,recoveries=sum(g['recovery']for g in grades),rows=grades)
        out.append(result);write(R/f'GATE_{model}_RESULT.json',result);write(R/'GATE993_RESULT.json',dict(rows=out,eye_authorized=[r['model']for r in out if r['passed']]))
        clock('stage3_prior_checkpoint',model=model,passed=passed)
    write(R/'GATE993_RESULT.json',dict(rows=out,eye_authorized=[r['model']for r in out if r['passed']]))
    clock('stage3_checkpoint')

def eye():
    clock('stage4_before');f=read(R/'FREEZE993.json');gate=read(R/'GATE993_RESULT.json');authorized=set(gate['eye_authorized']);out=[]
    if read(R/'FRESHNESS_CLOSE993.json')['collision_books']:
        write(R/'EYE993_RESULT.json',dict(rows=[],authorized=[],eye_values_read=False,reason='Freshness collision removes owner-gate credit; no replacement or regrading'))
        clock('stage4_freshness_uncredited');return
    items=sorted([x for x in f['priors']if x['model']in authorized],key=lambda x:(['1X','1_25X','SW'].index(x['rung']),ORDER.index(x['model'])))
    for item in items:
        model=item['model'];rung=item['rung'];j=ORDER.index(model);real,decoy=menus(rung)
        if elapsed()+max(180,item['eye_forecast_machine_seconds']/2)+300>=12900 or used()+item['eye_forecast_machine_seconds']+300>=18000:
            result=dict(model=model,label='EYE_PARTIAL',real_entries=0,decoy_entries=0,null_entries=0,readable=False,reason='Remaining frozen stage/awake/machine deadline cannot cover forecast plus reserve')
            write(R/f'REQUEST_DRAFT_993_EYE_{model}.json',dict(submitted=False,**result,remaining_real=list(range(len(real))),remaining_decoy=list(range(len(decoy))),remaining_null_samples=4))
            out.append(result);continue
        clock('stage4_prior_before',model=model,rung=rung)
        p=Path(f['packet']['path']);assert sha(p)==f['packet']['sha256'];ct=read(p)['ciphertext'];validate_framing(ct)
        write(R/f'EYE_ACCESS_{model}.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_passed=True,packet_sha256=sha(p),freeze_push=read(R/'FREEZE_PUSHED993.json')))
        jobs=[];certs=[]
        for i in range(4):
            nul,cert=null904(ct,993900000+4*j+i);assert nul is not None,cert;certs.append(dict(model=model,**cert))
            packet=dict(ciphertext=nul,menu_indices=sorted(random.Random(993910000+1000*j+i).sample(range(len(real)),500)))
            write(G/'inputs'/f'eye_null_{model}_{i}.json',packet);jobs.append((f'n{i}',packet,'real'))
        write(R/f'EYE_NULL_CERTIFICATES_{model}.json',certs)
        nullrows,nullcomplete=grid('EYE_NULL',model,rung,jobs,12900)
        nullcaps=sum(not s['exhaustive']for s in nullrows)
        if not nullcomplete or nullcaps or any(s['hits']for s in nullrows):
            result=dict(model=model,label='EYE_LOOSE'if any(s['hits']for s in nullrows)else'EYE_PARTIAL',real_entries=0,decoy_entries=0,null_entries=len(nullrows),null_keys=sum(s['hits']for s in nullrows),caps=nullcaps,readable=False)
            write(R/f'REQUEST_DRAFT_993_EYE_PARENT_{model}.json',dict(submitted=False,reason='Null precondition incomplete or loose',remaining_real=list(range(len(real))),remaining_decoy=list(range(len(decoy)))))
            out.append(result);continue
        write(G/'inputs'/f'eye_parent_{model}.json',dict(ciphertext=ct))
        rows,complete=grid('EYE',model,rung,[('real',dict(ciphertext=ct,menu_indices=list(range(len(real)))),'real'),('decoy',dict(ciphertext=ct,menu_indices=list(range(len(decoy)))),'decoy')],12900)
        realkeys=sum(s['hits']for s in rows if s['kind']=='real');decoykeys=sum(s['hits']for s in rows if s['kind']=='decoy');caps=sum(not s['exhaustive']for s in rows+nullrows);witnesses=[]
        for s in rows:
            for k,h in enumerate(hits(s['name'])):
                replay(model,h['w'],h['q'],h['text'],ct);replay_adapter(model,h['w'],h['q'],h['text'],ct)
                check=call(f'witness_{model}_{s["index"]}_{s["kind"]}_{k}',model,ct,h['text'],60,fixedq=h['q'],domains=[[a]for a in h['w']])
                assert check['exhaustive'] and check['hits']>=1
                witnesses.append(dict(call=s['name'],text=[''.join(ABC[a]for a in b)for b in h['text']]))
        if witnesses:write(R/f'EYE_WITNESSES_{model}.json',witnesses)
        label='EYE_LOOSE'if decoykeys else'EYE_PARTIAL'if caps or not complete else'EYE_CANDIDATE'if realkeys else'EYE_EMPTY'
        result=dict(model=model,rung=rung,label=label,real_entries=sum(s['kind']=='real'for s in rows),decoy_entries=sum(s['kind']=='decoy'for s in rows),null_entries=len(nullrows),real_keys=realkeys,decoy_keys=decoykeys,caps=caps,readable='REQUIRES_IMMEDIATE_TEXT_REVIEW'if witnesses else False)
        out.append(result);write(R/f'EYE_{model}_RESULT.json',result);write(R/'EYE993_RESULT.json',dict(rows=out,authorized=sorted(authorized)))
        clock('stage4_prior_checkpoint',model=model,label=label)
        if witnesses:break  # Root executor reviews immediately before any other prior.
    write(R/'EYE993_RESULT.json',dict(rows=out,authorized=sorted(authorized),eye_values_read=any((R/f'EYE_ACCESS_{x}.json').exists()for x in authorized)))
    clock('stage4_checkpoint')

if __name__=='__main__':eye()if'--eye'in sys.argv else gate()
