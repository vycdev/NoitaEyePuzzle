"""Prospective TC/K0 proposal pilots and conditional recovery gates."""
from tk1231_decoder import *
def safe(name):assert re.fullmatch('[a-z0-9_]+',name);return name

def pilot_freeze(name,ws,V,seedbase,cap,selection):
    safe(name);clock('rung_freeze:'+name,True)
    dump('RUNG_FREEZE_'+name,dict(utc=utc(),name=name,windows=ws,releases=V,seedbase=seedbase,cap_seconds=cap,source=pin(R/'SOURCES1231.json'),code=[pin(ROOT/'scripts/tk1231_rungs.py'),pin(ROOT/'scripts/tk1231_decoder.py')],engines=['joint','baseline'],languages=['EN','EN','FI','FI'],null_seed=seedbase+200,workers=2,selection=selection,POWERED='At least3of4>=98%certified equivalence/exact all-body re-encryption in one arm; its null UNSAT or capped without output. Alltenoutputs sealed before answers read. Same complete key-only selection; no language objective.',gate='IfPOWERED separatelyfreeze4freshplants+4nulls beforegeneration;3600equalcaps matchingEye. One separatelyfrozen EyeR onPASS, then4parents and4legalcontrasts call-by-call fullcap with20minreserve.'))
    checkpoint('stage4d '+name+' selected TC copy-pattern pilot freeze')
def pilot(name):
    safe(name);pushed('RUNG_FREEZE_'+name);clock('rung_pilot:'+name,True);f=read(R/('RUNG_FREEZE_'+name+'.json'));ws=f['windows'];V=list(map(tuple,f['releases']));cs=source_windows(ws,V)+extra_windows();packets=[]
    for i,lang in enumerate(f['languages']):
        ct,a,_=decoder_plant(lang,f['seedbase']+i,ws,V);write(G/f'answers/{name}_{i}.json',a);packets.append(dict(ciphertext=ct))
    nc,cert=make_null(packets[0]['ciphertext'],cs,f['null_seed']);packets.append(dict(ciphertext=nc));dump('RUNG_INPUT_'+name,dict(null_certificate=cert));outputs=[]
    for i,p in enumerate(packets):
      with ThreadPoolExecutor(max_workers=2) as ex:outputs.extend(x.result() for x in [ex.submit(call,name+'_'+str(i)+'_'+eng,p,cs,eng,f['cap_seconds']) for eng in f['engines']])
    dump('RUNG_SEAL_'+name,dict(rows=[r for o,r in outputs],before_answer_reveal=True));checkpoint('stage4d '+name+' all outputs sealed')
    rows=[]
    for o,r in outputs:
        idx=int(r['tag'].rsplit('_',2)[1])
        if idx<4:
            a=read(G/f'answers/{name}_{idx}.json');correct=sum(x==y for rr,ss in zip(o['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss)) if o['keys'] else None;rows.append(r|dict(correct=correct,total=1027,success=correct is not None and correct>=1007))
        else:rows.append(r|dict(null=True,no_output=not o['keys']))
    powers=[]
    for eng in f['engines']:
        rr=[r for r in rows if r['engine']==eng];nu=next(r for r in rr if r.get('null'));powers.append(dict(engine=eng,solved=sum(r.get('success',False) for r in rr),POWERED=sum(r.get('success',False) for r in rr)>=3 and nu['no_output'] and nu['status'] in ['UNSAT','CAPPED']))
    out=dict(rows=rows,powers=powers,POWERED=any(p['POWERED'] for p in powers));dump('RUNG_'+name,out);checkpoint('stage4d '+name+' pilot graded');return out

def gate(name,ws,V,seedbase,engine,pilot_evidence):
    safe(name);clock('rung_gate_freeze:'+name,True);spec=dict(utc=utc(),name=name,windows=ws,releases=V,source=pin(R/'SOURCES1231.json'),code=[pin(ROOT/'scripts/tk1231_rungs.py'),pin(ROOT/'scripts/tk1231_decoder.py')],engine=engine,cap_seconds=3600,seedbase=seedbase,pilot=pilot_evidence,plants=['EN','EN','FI','FI'],nulls=4,success='>=3/4>=98%correct plus legal exact all-body re-encryption certifying every residual as ciphertext-equivalent; unique plaintext models require exact. Nulls require no complete output and UNSATorCAPPED. Alloutputs sealed before reveal.',schedule='Call-by-call fullcap gate admission requires3600next+3600Eye+1200closeout+90bookkeeping; missingcall preventsPASS.')
    dump('RUNG_GATE_FREEZE_'+name,spec);checkpoint('stage4 '+name+' owner gate freeze');pushed('RUNG_GATE_FREEZE_'+name);cs=source_windows(ws,V)+extra_windows();packets=[]
    for i,lang in enumerate(spec['plants']):
        ct,a,_=decoder_plant(lang,seedbase+i,ws,V);write(G/f'answers/{name}_gate{i}.json',a);packets.append(dict(ciphertext=ct))
    for i in range(4):
        nc,cert=make_null(packets[i]['ciphertext'],cs,seedbase+200+i);packets.append(dict(ciphertext=nc));write(G/f'inputs/{name}_gate_null{i}_certificate.json',cert)
    outputs=[]
    for i,p in enumerate(packets):
        left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
        if left<8490:outputs.append((dict(status='NOT_RUN_TIME_LIMIT',keys=[]),dict(tag=name+'_gate'+str(i),status='NOT_RUN_TIME_LIMIT',seconds=0,remaining_seconds=left,needed_seconds=8490)))
        else:outputs.append(call(name+'_gate'+str(i),p,cs,engine,3600))
    dump('RUNG_GATE_SEAL_'+name,dict(rows=[r for o,r in outputs],before_answer_reveal=True));checkpoint('stage4 '+name+' gate outputs sealed');rows=[]
    for i,(o,r) in enumerate(outputs):
        if i<4:
            a=read(G/f'answers/{name}_gate{i}.json');correct=sum(x==y for rr,ss in zip(o['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(rr,ss)) if o['keys'] else None;rows.append(r|dict(correct=correct,total=1027,success=correct is not None and correct>=1007))
        else:rows.append(r|dict(null=True,success=not o['keys'] and o['status'] in ['UNSAT','CAPPED']))
    passed=sum(r['success'] for r in rows[:4])>=3 and all(r['success'] for r in rows[4:]);dump('RUNG_GATE_'+name,dict(rows=rows,PASS=passed));checkpoint('stage4 '+name+' gate graded');return passed

def eye(name):
    safe(name);assert read(R/('RUNG_GATE_'+name+'.json'))['PASS'];spec=read(R/('RUNG_GATE_FREEZE_'+name+'.json'));clock('rung_Eye_freeze:'+name,True)
    dump('RUNG_EYE_FREEZE_'+name,dict(utc=utc(),gate=pin(R/('RUNG_GATE_'+name+'.json')),spec=spec,inputs=read(R/'PINS1231.json'),cap_seconds=3600,calls='OneEyeR then4parents then4design-legal contrasts, fullcaps call-by-call with20minreserve. EverySAT independently re-encrypted, scoredA27v3; emit allplaintext includingreleases. ReadableEye stops otherwork.'))
    checkpoint('stage4 '+name+' one Eye recovery freeze');pushed('RUNG_EYE_FREEZE_'+name);cs=source_windows(spec['windows'],spec['releases'])+extra_windows();pins=read(R/'PINS1231.json');metas=[('Eye',pins['Eye_metadata_only'])]+[(f'parent{i}',p) for i,p in enumerate(pins['parents_metadata_only'][:4])];rows=[]
    for tag,meta in metas+[(f'contrast{i}',None) for i in range(4)]:
        if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<4890:rows.append(dict(tag=tag,status='NOT_RUN_TIME_LIMIT'));continue
        if meta:
            p=Path(meta['path']);p=p if p.is_absolute() else ROOT/p;assert pin(p)==meta;x=read(p);ct=x.get('ciphertext',x.get('ct'))
        else:ct,a,_=decoder_plant(['EN','FI'][int(tag[-1])%2],spec['seedbase']+1000+int(tag[-1]),spec['windows'],list(map(tuple,spec['releases'])))
        o,r=call(name+'_recovery_'+tag,dict(ciphertext=ct),cs,spec['engine'],3600)
        if o['keys']:
            pt=o['keys'][0]['plaintext'];r['plaintext']=[''.join(ABC[x] for x in rr) for rr in pt];r['released_plaintext']=[dict(body=b,cell=t,character=ABC[pt[b][t]]) for b,t in spec['releases']];r['A27_v3']=a27(pt)
        rows.append(r);readable=tag=='Eye' and r.get('A27_v3',{}).get('primary',{}).get('accepted_v3',False);dump('RUNG_RECOVERY_'+name,dict(rows=rows,readable=readable));checkpoint('stage4 '+name+' recovery call '+tag)
        if readable:return True
    return False
