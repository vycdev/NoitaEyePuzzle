"""Post-seal grading of the crib-conditioned synthetic puzzle ladder."""
from cs1122_pilot import *
from cs1122_language import select_complete

def exact_keys(m,ct,result):
    assert len(result['keys'])==result['canonical_leaves']
    factor=math.factorial(m['n']-len(set(sum(ct,[]))));total=0
    for key in result['keys']:
        nn=key['inverse_naming'];deck=[nn.index(s) for s in range(m['n'])];pt=decode(m,ct,deck,key['h']);assert pt is not None
        total+=factor*m['K']**(m['A']-len(set(sum(pt,[]))))
    return total

def group_select(members,ct,rows,label):
    winners=[];readable=0
    for row in rows:
        result=read(ROOT/row['result']['output']['path'])
        if result['status'] not in ['COMPLETE','EMPTY']:continue
        selected=select_complete(members[row['uid']],ct,result);readable+=selected['readable_candidates']
        if selected['selected']:
            s=selected['selected'];tie=(-s['score'],sum(s['plaintext'],[]),row['uid'],s['key']['inverse_naming'],s['key']['h']);winners.append((tie,dict(uid=row['uid'],**s)))
    winner=min(winners,key=lambda x:x[0])[1] if winners else None
    artifact=G/'evaluation'/f'{label}.json';write(artifact,dict(selected=winner,readable_candidates=readable))
    return winner,readable,pin(artifact)

def retained(a,r):
    names=inverse(a['naming']);observed=set(sum(a['ciphertext'],[]));used=set(sum(a['plaintext'],[]))
    return any(all(k['inverse_naming'][g]==names[g] for g in observed) and all(k['h'][v]==a['h'][v] for v in used) for k in r['keys'])

def grade_plants(seal,rows,members,rung,phase='pilot'):
    out=[]
    for i,packet in enumerate(seal['cases']):
        a=read(ROOT/packet['answer']['path']);ct=a['ciphertext'];rr=[r for r in rows if r['kind']=='true' and r['case']==i and r['rung']==rung]
        choice=next(v for v in read(R/f'{phase.upper()}_SELECTION_SEAL1122.json')['plants'] if v['rung']==rung and v['case']==i);artifact=choice['selection'];assert sha(ROOT/artifact['path'])==artifact['sha256'];selected_data=read(ROOT/artifact['path']);selected=selected_data['selected'];readable=selected_data['readable_candidates'];true=next((r for r in rr if r['uid']==a['member_uid']),None);tr=read(ROOT/true['result']['output']['path']) if true else None
        complete=len(rr)==len(members) and all(r['result']['status'] in ['COMPLETE','EMPTY'] for r in rr)
        kept=bool(tr and retained(a,tr));correct=sum(x==y for row,other in zip(a['plaintext'],selected['plaintext']) for x,y in zip(row,other)) if selected else 0
        valid=False;residuals=[]
        if selected:
            key=selected['key'];m=members[selected['uid']];deck=[key['inverse_naming'].index(s) for s in range(m['n'])];valid=encrypt(m,selected['plaintext'],deck,key['h'])==ct
            residuals=[dict(body=b,clock=t,planted=x,selected=y) for b,(r,s) in enumerate(zip(a['plaintext'],selected['plaintext'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y]
        assert encrypt(a['model'],a['plaintext'],a['naming'],a['h'])==ct
        # The hidden member is a finite parameter of the frozen puzzle model.
        # Both the planted and selected legal keys reencrypt all nine rows to
        # exactly the same ciphertext; this is the requested witness certificate.
        equiv=bool(valid and selected and selected['uid'] in members)
        out.append(dict(case=i,true_uid=a['member_uid'],true_member_status=tr['status'] if tr else 'NOT_RUN',all_members_decisive=complete,true_key_retained=kept,selected_uid=selected['uid'] if selected else None,correct=correct,total=sum(L),accuracy=correct/sum(L),exact=correct==sum(L),reencrypts=valid,equivalence_certified=equiv,residuals=residuals,selected=artifact,readable_candidates=readable,parent_qualifies=packet.get('parent_qualifies',True),pilot_success=complete and kept and correct>=math.ceil(.98*sum(L)) and valid,gate_success=complete and kept and correct>=math.ceil(.98*sum(L)) and valid and equiv))
    return out

def evaluate():
    clock('stage2_answer_evaluation_before');seal=read(R/'PILOT_INPUT_SEAL1122.json');outputs=output_seal('COMPLETION_OUTPUT_SEAL1122.json' if (R/'COMPLETION_OUTPUT_SEAL1122.json').exists() else 'PILOT_OUTPUT_SEAL1122.json');rows=outputs['rows'];members={m['uid']:m['model'] for m in read(R/'MEMBERS1122.json') if m['uid'] in IDS};freeze=read(R/'PILOT_FREEZE1122.json')
    # The source, native solver and selector commitments cannot change after the
    # input freeze. The administrative sampler amendment is separately preserved.
    for k in ['solver','binary','source_law','selector','scorer','menus']:assert sha(ROOT/freeze[k]['path'])==freeze[k]['sha256'],k
    for packet in seal['cases']+seal['nulls']:assert sha(ROOT/packet['packet']['path'])==packet['packet']['sha256']
    recount=[];anatomy=[]
    for row in rows:
        for k in ['input','output']:assert sha(ROOT/row['result'][k]['path'])==row['result'][k]['sha256']
        r=read(ROOT/row['result']['output']['path']);ct=read(ROOT/seal['nulls' if row['kind']=='null' else 'cases'][row['case']]['packet']['path'])['ciphertext'];count=exact_keys(members[row['uid']],ct,r)
        recount.append(dict(rung=row['rung'],kind=row['kind'],case=row['case'],crib_index=row['crib_index'],uid=row['uid'],status=r['status'],complete_key_count=count if r['status'] in ['COMPLETE','EMPTY'] else None,found_key_lower_bound=count))
        prof=r['profile'];anatomy.append(dict(rung=row['rung'],kind=row['kind'],case=row['case'],crib_index=row['crib_index'],uid=row['uid'],status=r['status'],nodes=r['nodes'],max_consumed=r['max_consumed_cells'],max_depth=max((p['depth'] for p in prof),default=0),naming_branches=sum(p['naming_branches'] for p in prof),map_branches=sum(p['map_branches'] for p in prof),domain_failures=r['domain_failures'],physical_failures=r['physical_failures'],nogoods=r['learned_nogoods'],nogood_hits=r['nogood_hits'],nogood_literals=r['nogood_literals'],maximum_nogood_length=r['max_nogood_length']))
    write(R/'RECOUNT1122.json',dict(status='PASS',calls=recount,method='Exact Python integer unused-naming factorial times3^unused-source-letters per canonical leaf; capped totals remain lower bounds.'))
    ladder=[];prices=[];menu=read(R/'MENUS1122.json')
    for ri,rung in enumerate(RUNGS):
        rr=[r for r in rows if r['rung']==rung];plants=grade_plants(seal,rr,members,rung);wrong=[r for r in rr if r['kind']=='wrong'];nulls=[]
        for uid in IDS:
            parents=[]
            for i in range(4):
                calls=[r for r in rr if r['kind']=='null' and r['uid']==uid and r['case']==i]
                parents.append(dict(case=i,empty=len(calls)==4 and all(r['result']['status']=='EMPTY' for r in calls),calls=len(calls),empty_calls=sum(r['result']['status']=='EMPTY' for r in calls),capped_calls=sum(r['result']['status']=='CAPPED' for r in calls)))
            nulls.append(dict(uid=uid,zero_key_parents=sum(p['empty'] for p in parents),parents=parents))
        empty=sum(r['result']['status']=='EMPTY' for r in wrong);wrong_power=len(wrong)==512 and empty/512>=.9;powered=sum(p['pilot_success'] for p in plants)>=3 and wrong_power and all(n['zero_key_parents']>=3 for n in nulls) and seal['qualifying49mask']
        def timing(kind):
            vals=[r['result']['wall_seconds'] for r in rr if r['kind']==kind];return dict(calls=len(vals),total=sum(vals),median=sorted(vals)[len(vals)//2] if vals else None,maximum=max(vals,default=0))
        distinct_nodes=sum(not any(t<min(SHAPES[ri][j],fork(j,b)) for j in range(b)) for b,n in enumerate(SHAPES[ri]) for t in range(n))
        assert distinct_nodes==[42,9,2][ri]
        row=dict(rung=rung,shape=SHAPES[ri],distinct_opening_positions=distinct_nodes,plants=plants,recovered=sum(p['pilot_success'] for p in plants),exact=sum(p['exact'] for p in plants),wrong_calls=len(wrong),wrong_empty=empty,wrong_empty_fraction=empty/512,wrong_capped=sum(r['result']['status']=='CAPPED' for r in wrong),nulls=nulls,powered=powered,skips=sum(r['rung']==rung for r in outputs['skips']),timing={k:timing(k) for k in ['true','wrong','null']},calls=len(rr),total_nodes=sum(r['result']['nodes'] for r in rr));ladder.append(row)
        maxwall=max((r['result']['wall_seconds'] for r in rr),default=60);decisive=len(rr)==672 and all(r['result']['status'] in ['COMPLETE','EMPTY'] for r in rr);entries=menu['rows'][ri]['entries'];perentry=1.5*maxwall*40*2*5;fit=min(entries,math.floor(3600/perentry)) if perentry else 0
        prices.append(dict(rung=rung,full_real_entries=entries,full_equal_decoy_entries=entries,parents=5,all_trial_members=40,forecast_seconds=entries*perentry,largest_ranked_subset_each=fit,subset_forecast_seconds=fit*perentry,remaining_each=entries-fit,all672calls_decisive=decisive,complete_price_certificate=decisive and fit>=1,PRICED=decisive and fit>=1,cost_rule='1.5*maximum measured wall per call *40members*2menus*5parents. Every frozen crib is run on Eye and4nulls. Includes launch/circuit setup. Caps cannot price complete key census.'))
    eligible=[p['rung'] for p in ladder if p['powered'] and next(v['PRICED'] for v in prices if v['rung']==p['rung'])];selected=min(eligible) if eligible else None
    verdict='POWERED_AND_PRICED' if selected else 'CRIBSHARE_WALL' if not any(p['powered'] for p in ladder) else 'POWERED_UNPRICED'
    write(R/'PILOT1122.json',dict(status=verdict,rungs=ladder,prices=prices,selected_rung=selected,Eye_reads=0,owner_gate_credit=0,scheduling_completion=pin(R/'COMPLETION_OUTPUT_SEAL1122.json') if (R/'COMPLETION_OUTPUT_SEAL1122.json').exists() else None,gate_authorized=selected is not None,total_calls=len(rows),total_skips=len(outputs['skips']),total_nodes=sum(r['result']['nodes'] for r in rows),total_search_seconds=sum(r['result']['seconds'] for r in rows),total_wall_seconds=sum(r['result']['wall_seconds'] for r in rows)))
    write(G/'anatomy.json',dict(status=verdict,calls=anatomy,interpretation='Caps remain UNKNOWN. Full crib constraints fix shared map/naming jointly; short cribs may leave many letter actions and glyph origins free. Prefix depth and consumed cells are visited profiles, not complete tree counts.'))
    write(R/'CRIBSHARE_ANATOMY1122.json',dict(status=verdict,output=pin(G/'anatomy.json'),calls=len(anatomy),capped_calls=sum(r['status']=='CAPPED' for r in anatomy),qualification='Full per-call profiles remain in ignored bulk, bound by exact SHA256/size; capsUNKNOWN.'))
    remainder=[p for p in prices if p['remaining_each']]
    write(R/'REQUEST_DRAFT_1122_READY.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED' if remainder else 'NO_REMAINDER',remainder=remainder,requires='New owner/orchestrator direction; this artifact does not schedule work, authorize Eye access or promise completion. Only the powered/priced subset can proceed to a fresh gate.',menu=pin(R/'MENUS1122.json'),pilot=pin(R/'PILOT1122.json')))
    clock('stage2_complete',verdict=verdict,selected_rung=selected);checkpoint('stage2 grade sealed crib ladder recovery wrong-crib power nulls and price')
if __name__=='__main__':evaluate()
