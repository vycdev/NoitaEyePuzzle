"""Two bounded native workers, sealed outputs before evaluator comparisons."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_search import call
from concurrent.futures import ThreadPoolExecutor

def batch(jobs):
    # Identical finite calls; group quick front/wrong checks separately so two
    # long adapted/null calls can use the two permitted numerical workers.
    jobs=sorted(jobs,key=lambda j:(not j.get('baseline',False),j['tag'].endswith('_masknull'),j['tag']))
    out=[]
    for start in range(0,len(jobs),2):
        pair=jobs[start:start+2]
        guard(2*max(j['cap']for j in pair),deadline=6600)
        with ThreadPoolExecutor(max_workers=2)as ex:
            futures=[ex.submit(call,**j)for j in pair]
            got=[f.result()for f in futures]
        overlaps=read(G/'overlap.json')if(G/'overlap.json').exists()else[]
        fresh=[x for x in got if not x[0].get('reused_after_queue_restart')]
        if len(fresh)==2:overlaps.append(min(x[0]['wall_seconds']for x in fresh))
        write(G/'overlap.json',overlaps)
        out.extend([dict(summary=s,hits=h)for s,h in got])
        clock('stage2_batch_checkpoint',completed=len(out),jobs=len(jobs))
    return out

def cribs(p,consumer,aware):
    if consumer in ['tolerant','gated']:return p['mapped_crib'if aware else'front_crib']
    original=[row[:]for row in p['exact_front151']]
    if consumer in ['LDS','ANNEAL']:return p['exact_mapped151'if aware else'exact_front151']
    # Relation forms: full188 geometry,14original free positions, as1017.
    original=[]
    for row,n in zip(p['exact_original188'],SHAPE):original.append(row[:n])
    for b,positions in [(0,range(24,28)),(1,range(24,28)),(2,range(24,30))]:
        for t in positions:original[b][t]=-1
    if not aware:return original
    return [transform(row+[-1]*(n-len(row)),p['spec'])for row,n in zip(original,L)]

def run():
    clock('stage2_pilot_before')
    seal=read(R/'PILOT_INPUT_SEAL1021.json');plans=seal['plants'];amended=[]
    for item in plans:
        pth=G/'inputs'/(item['tag']+'.json');p=read(pth)
        if 'exact_original188'in p:continue
        # Preparation was already executing when this missing serialization
        # field was noticed. Add a predetermined generated field before calls;
        # source windows, texts, keys and all existing fields stay identical.
        old=pth.read_bytes();(G/'inputs'/(item['tag']+'.v1.json')).write_bytes(old)
        answer=read(G/'answers'/(item['tag']+'.json'))
        p['exact_original188']=[r[:n]for r,n in zip(answer['original'],SHAPE)];write(pth,p)
        np=G/'inputs'/(item['tag']+'_null.json');null=read(np);null['exact_original188']=p['exact_original188'];write(np,null)
        amended.append(dict(tag=item['tag'],old_sha256=item['packet_sha256'],new_sha256=sha(pth)))
        item['packet_sha256']=sha(pth)
    if amended:
        write(G/'pilot_input_seal_v1.json',read(R/'PILOT_INPUT_SEAL1021.json'))
        seal.update(schema_version=2,plants=plans);write(R/'PILOT_INPUT_SEAL1021.json',seal)
        write(R/'INPUT_SCHEMA_CORRECTION1021.json',dict(before_any_pilot_call=True,changed_only='serialize exact_original188 already present in generated answer',packets=amended,
              existing_scientific_values_unchanged=True))
    allrows=[]
    for sid in read(R/'DESIGNS1021.json')['selected_pilots']:
        group=[z for z in plans if z['design']==sid]
        for consumer in ['gated','relation','LDS','ANNEAL']:
            jobs=[]
            for item in group:
                p=read(G/'inputs'/(item['tag']+'.json'))
                for aware in [False,True]:
                    label='tolerant'if consumer=='gated'and not aware else consumer
                    jobs.append(dict(tag=item['tag']+'_'+label+('_aware'if aware else'_front'),consumer=consumer,
                        ct=p['ciphertext'],crib=cribs(p,consumer,aware),A=p['A'],cap=60,limit=1,
                        e=1 if consumer in ['tolerant','gated']else 0,orth=consumer in ['tolerant','gated'],spec=p['spec']if aware else None,baseline=not aware))
            rows=batch(jobs);allrows+=rows
            # Run all primary negatives. Additional arms get the same negatives
            # when at least2complete witnesses make a power pass possible.
            hits=sum(bool(z['hits'])for z in rows if z['summary']['tag'].endswith('_aware'))
            if consumer in ['tolerant','gated']or hits>=2:
                neg=[]
                for item in group:
                    p=read(G/'inputs'/(item['tag']+'.json'));n=read(G/'inputs'/(item['tag']+'_null.json'))
                    for kind,ct in [('wrong',p['ciphertext']),('masknull',n['ciphertext'])]:
                        if kind=='wrong':
                            cr=p['wrong_parameter_crib']if consumer in ['tolerant','gated']else [r[:]for r in cribs(p,consumer,True)]
                            if consumer not in ['tolerant','gated']:
                                # Same exact sparse crib moved with the declared
                                # wrong permutation, never answer-derived tuning.
                                badid={'REV':'BLK4_reverse','COL3_forward':'COL5_forward','RAIL2':'RAIL3','BLK4_reverse':'BLK8_reverse'}[sid]
                                bad=next(x for x in menu()if x['id']==badid)
                                orig=[invert(r+[-1]*(n-len(r)),p['spec'])for r,n in zip(cr,L)]
                                cr=[transform(r,bad)for r in orig]
                        else:cr=cribs(p,consumer,True)
                        neg.append(dict(tag=item['tag']+'_'+consumer+'_'+kind,consumer=consumer,ct=ct,crib=cr,A=p['A'],
                            cap=60,limit=1,e=1 if consumer in ['tolerant','gated']else 0,orth=consumer in ['tolerant','gated'],spec=p['spec']))
                allrows+=batch(neg)
            write(G/'pilot_progress.json',allrows)
    write(G/'pilot_results_sealed.json',allrows)
    write(R/'PILOT_OUTPUT_SEAL1021.json',dict(before_answers=True,results_sha256=sha(G/'pilot_results_sealed.json'),
        outputs=[dict(tag=r['summary']['tag'],sha256=r['summary']['output_sha256'])for r in allrows]))
    clock('stage2_outputs_sealed',calls=len(allrows))

def grade():
    from wm1021_physical import decode,encrypt,physical_key
    import types
    checker=types.ModuleType('wm_checker')
    src=(ROOT/'scripts/tq1011_certificate.py').read_text().replace('from tq1011_common import *','from wm1021_common import *').replace('from tol1001_physical import','from wm1021_physical import')
    exec(src,checker.__dict__)
    rows=read(G/'pilot_results_sealed.json');out=[];depths=[];plans=read(R/'PILOT_INPUT_SEAL1021.json')['plants']
    for item in plans:
        p=read(G/'inputs'/(item['tag']+'.json'));ans=read(G/'answers'/(item['tag']+'.json'));A=p['A']
        decoded=decode('M61_A4',ans['w'],ans['q'],p['ciphertext'],A)
        assert decoded==ans['text'];assert encrypt('M61_A4',ans['w'],ans['q'],decoded,A)==p['ciphertext']
        for consumer in ['gated','relation','LDS','ANNEAL']:
            for aware in [False,True]:
                label='tolerant'if consumer=='gated'and not aware else consumer
                tag=item['tag']+'_'+label+('_aware'if aware else'_front');r=next(z for z in rows if z['summary']['tag']==tag)
                selected=None;cert=None
                if r['hits']:
                    h=r['hits'][0];w=h.get('w',h.get('keyword'));text=decode('M61_A4',w,h['q'],p['ciphertext'],A)
                    assert text is not None and encrypt('M61_A4',w,h['q'],text,A)==p['ciphertext']
                    given=cribs(p,consumer,aware)
                    errors=[]
                    groups=['vw','ck']+(['aäå','oö']if A==30 else[])
                    for row,cr in zip(text,given):
                        error=0
                        for t,a in enumerate(cr):
                            if a<0:continue
                            z=row[t]
                            free=consumer in ['gated','tolerant']and any(ABC[A][a]in g and ABC[A][z]in g for g in groups)
                            error+=int(a!=z and not free)
                        errors.append(error)
                    assert max(errors)<=(1 if consumer in ['gated','tolerant']else 0)
                    selected=dict(w=w,q=h['q'],text=text);cert=checker.certificate(selected,ans,p['ciphertext'],A)
                out.append(dict(tag=tag,design=item['design'],consumer=consumer,aware=aware,A=A,
                    passed=bool(cert and checker.passes(cert)),correct=cert['correct']if cert else 0,
                    exact=bool(cert and not cert['residual']),certificate=cert,status=r['summary']['status']))
            for aware in [False,True]:
                cr=cribs(p,consumer,aware);bodydepth=[]
                def cost(a,b):
                    if a<0:return 0
                    if consumer not in ['tolerant','gated']:return int(a!=b)
                    groups=['vw','ck']+(['aäå','oö']if A==30 else[])
                    return int(a!=b and not any(ABC[A][a]in g and ABC[A][b]in g for g in groups))
                for row,c in zip(decoded,cr):
                    errors=0;first=None
                    for t,(a,b)in enumerate(zip(c,row)):
                        errors+=cost(a,b)
                        if errors>(1 if consumer in ['tolerant','gated']else 0):first=t+1;break
                    bodydepth.append(first)
                depths.append(dict(tag=item['tag'],consumer=consumer,aware=aware,physical_first_contradiction=[None]*9,
                    crib_first_contradiction_one_based=bodydepth,original_chars_preserved=ans['original_chars_preserved']))
    cells=[]
    for sid in read(R/'DESIGNS1021.json')['selected_pilots']:
        for c in ['gated','relation','LDS','ANNEAL']:
            pos=[z for z in out if z['design']==sid and z['consumer']==c and z['aware']]
            negative=[r['summary']for r in rows if r['summary']['tag'].startswith(sid+'_')and'_'+c+'_'in r['summary']['tag']and r['summary']['tag'].endswith(('_wrong','_masknull'))]
            cells.append(dict(design=sid,consumer=c,aware_passes=sum(z['passed']for z in pos),plants=4,
                unchanged_passes=sum(z['passed']for z in out if z['design']==sid and z['consumer']==c and not z['aware']),
                negatives_called=len(negative),negative_keys=sum(z['witnesses']for z in negative),negative_caps=sum(z['status']=='UNKNOWN'for z in negative),
                qualified=sum(z['passed']for z in pos)>=2 and len(negative)==8 and all(z['status']=='EMPTY'for z in negative)))
    write(R/'PILOT1021.json',dict(cells=cells,grades=out,depths=depths,calls=len(rows),
        selection='first complete witness, after all outputs sealed',
        depth_qualification='Supplied planted key and wrong/front versus transported crib. Historical~18 is a fitted-domain physical prefix statistic, not this crib mismatch. No physical contradiction exists for any correctly framed true key.'))
    clock('stage2_pilot_checkpoint',qualified=[(z['design'],z['consumer'])for z in cells if z['qualified']])
if __name__=='__main__':
    if sys.argv[1]=='run':run()
    else:grade()
