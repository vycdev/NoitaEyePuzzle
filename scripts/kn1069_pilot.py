from kn1069_nulls import *
def main():
    clock('stage2_before');assert read(R/'CONTROLS1069.json')['status']=='PASS'
    files=[pin(ROOT/'scripts'/f) for f in ['kn1069_engine.cpp','kn1069_run.py','kn1069_nulls.py','m76_1025_null.cpp','a27_eye947_detect759.cpp']]+[pin(G/'engine'),pin(G/'tables/A27.actions'),pin(G/'tables/A27_order5.bin')]
    if (R/'PILOT_FREEZE1069.json').exists() and not (R/'PILOT_FREEZE_INITIAL1069.json').exists():
        shutil.copyfile(R/'PILOT_FREEZE1069.json',R/'PILOT_FREEZE_INITIAL1069.json')
        old=[pin(p) for p in [G/'inputs/pilot_plant0_packet.json',G/'inputs/pilot_null0_packet.json',G/'inputs/pilot_null0_certificate.json',G/'inputs/pilot_plant1_packet.json'] if p.exists()]
        write(R/'PILOT_PREFLIGHT1069.json',dict(issue='Inherited rejection null constructor returned-2atseed1069220001 before any pilot decoder call; all partial artifacts preserved.',partial_files=old,repair='Construct structural nulls by finite constrained within-body transpositions; retain copy positions and full opening/equality masks. No solver feedback or seed selection.',pilot_calls_before_repair=0))
    write(R/'PILOT_FREEZE1069.json',dict(files=files,cap=300,plants=[1,2,0,3],nulls=4,seed_base=1069200000,null_seed_base=1069220000,root_supplied=True,crib_letters=48,language='Frozen1013order5only',null_law='10000constrainedtranspositions/body; identity copy relabelling; seedfixedbeforeconstruction',selection='First fully legal exact physical witness; no tuning or retries.',success='>=98% plaintext and all residual differences certified by legal key re-encrypting every body exactly; all nulls silent.',constraints='Shared-opening equalities plus all18suppliedcopyblocks; exact card relabellings when both starting decks known.',stage3_admitted='Both wall plants recovered and all4nulls silent.'))
    cases=wall_cases();packets=[]
    for c in cases:
        p=packet(c);path=G/f'inputs/pilot_v2_plant{c["case"]}_packet.json';write(path,p);packets.append(dict(case=c['case'],kind='plant',packet=pin(path),answer=c['answer']))
        ct,cert=make_null(p['ct'],1069220000+c['case']);np=copy.deepcopy(p);np['ct']=ct;np['equalities']=constraints(ct,np['blocks']);np['seed']+=10000
        path=G/f'inputs/pilot_v2_null{c["case"]}_packet.json';cp=G/f'inputs/pilot_v2_null{c["case"]}_certificate.json';write(path,np);write(cp,cert);packets.append(dict(case=c['case'],kind='null',packet=pin(path),certificate=pin(cp)))
    write(R/'PILOT_INPUT_SEAL1069.json',dict(cases=packets,before_any_pilot_call=True,procedural_separation='Historical calibration answers already used for supplied-root and full-key controls. Native pilot inputs exclude true naming and source text.'))
    results=[]
    for kind,order in [('plant',[1,2,0,3]),('null',[0,1,2,3])]:
        for i in order:
            c=next(c for c in packets if c['kind']==kind and c['case']==i);p=read(c['packet']['path']);r,rows=native(f'pilot_{kind}{i}',p,'pilot_'+kind);results.append(dict(case=i,kind=kind,call=r))
            write(R/'PILOT_PROGRESS1069.json',dict(calls=results,not_graded=True))
            clock('stage2_call_checkpoint',kind=kind,case=i)
    write(R/'PILOT_OUTPUT_SEAL1069.json',dict(calls=results,before_grading_and_truth_rank_queries=True))
    grades=[]
    for z in results:
        i=z['case'];c=next(c for c in packets if c['kind']==z['kind'] and c['case']==i);p=read(c['packet']['path']);out=[json.loads(l) for l in Path(z['call']['output']['path']).read_text().splitlines()];hs=[h for h in out if h['type']=='witness'];s=z['call']['summary']
        g=dict(case=i,kind=z['kind'],emissions=len(hs),status=s['status'],root_bound=s['root_bound'],maximum_bound=s['maximum_bound'],seconds=s['seconds'],nodes=s['nodes'],completed_discrepancy_budget=s['completed_discrepancy_budget'],active_discrepancy_budget=s['active_discrepancy_budget'])
        if z['kind']=='plant':
            ans=read(c['answer']['path']);g['maximum_partial_correct_names']=sum(x==y for x,y in zip(s['maximum_q'],ans['q']));g['owner_success']=False;g['correct_characters']=0
            timeline=[]
            for v in out:
                if v['type']=='progress':timeline.append(dict(seconds=v['seconds'],bound=v['bound'],correct_names=sum(x==y for x,y in zip(v['q'],ans['q'])),depth=v['depth'],nodes=v['nodes']))
            tp=G/f'outputs/pilot_plant{i}_timeline.json';write(tp,timeline);g['timeline']=pin(tp)
            if hs:
                pt=verify(hs[0],p);correct=sum(x==y for x,y in zip(sum(pt,[]),sum(ans['text'],[])));residual=[j for j,(x,y) in enumerate(zip(sum(pt,[]),sum(ans['text'],[]))) if x!=y]
                g.update(correct_characters=correct,total_characters=1027,exact_reencryption=True,residual_positions=residual,ciphertext_equivalence_certified=True,owner_success=correct>=.98*1027,seconds_at_emit=hs[0]['seconds_at_emit'])
        else:
            for h in hs:verify(h,p)
            g['silent']=not hs
        grades.append(g)
    passed=all(g['owner_success'] for g in grades if g['kind']=='plant' and g['case'] in [1,2]) and all(g['silent'] for g in grades if g['kind']=='null')
    write(R/'PILOT1069.json',dict(verdict='KR48_PASS' if passed else 'KR_WALL',grades=grades,stage3_admitted=passed,gate_credit=0))
    # Post-seal truth-path diagnostics do not alter the frozen decoder.
    anatomy=[]
    for c in cases:
        p=packet(c,30);ans=read(c['answer']['path']);p['trace']=ans['q'];r,rows=native(f'trace_plant{c["case"]}',p,'postseal_truth_trace');ts=[v for v in rows if v['type']=='trace'];assert r['summary']['keys']==1
        anatomy.append(dict(case=c['case'],root_bound=r['summary']['root_bound'],guessed_names=len(ts),ranked_first=sum(t['rank']==1 for t in ts),nonfirst=sum(t['rank']>1 for t in ts),rank_minus_one_sum=sum(t['rank']-1 for t in ts),maximum_rank=max([t['rank'] for t in ts],default=0),first_wrong=next((t for t in ts if t['rank']>1),None),ranks=ts,output=r['output']))
    write(R/'ANATOMY1069.json',dict(rows=anatomy,meaning='Ranks only for names that remain branching choices after exact propagation; forced names have no language rank.',postseal_only=True))
    clock('stage2_complete',verdict='KR48_PASS' if passed else 'KR_WALL')
    checkpoint('1069 seal supplied-root naming-wall pilot and exact anatomy',['scripts/kn1069_nulls.py','scripts/kn1069_pilot.py',str(R.relative_to(ROOT))])
if __name__=='__main__':main()
