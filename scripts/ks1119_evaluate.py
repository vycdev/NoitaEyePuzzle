"""Evaluate sealed synthetic outputs only; no Eye read in this module."""
from ks1119_pilot import *
def exact_keys(m,ct,result):
    assert len(result['keys'])==result['canonical_leaves']
    factor=math.factorial(m['n']-len(set(sum(ct,[]))));total=0
    for key in result['keys']:
        nn=key['inverse_naming'];deck=[nn.index(s)for s in range(m['n'])];pt=decode(m,ct,deck,key['h']);assert pt is not None
        total+=factor*m['K']**(m['A']-len(set(sum(pt,[]))))
    return total
def evaluate():
    clock('stage2_answer_evaluation_before');seal=read(R/'PILOT_INPUT_SEAL1119.json');outseal=read(R/'PILOT_OUTPUT_SEAL1119.json');rows=outseal['rows'];members={m['uid']:m['model']for m in read(R/'MEMBERS1119.json')}
    frozen=read(R/'PILOT_FREEZE1119.json')
    for key in ['solver','binary','source_law']:assert sha(ROOT/frozen[key]['path'])==frozen[key]['sha256']
    for packet in seal['cases']+seal['nulls']:assert sha(ROOT/packet['packet']['path'])==packet['packet']['sha256']
    for row in rows:
        for key in ['input','output']:assert sha(ROOT/row['result'][key]['path'])==row['result'][key]['sha256']
    answers=[read(ROOT/p['answer']['path'])for p in seal['cases']]
    for row in rows:
        r=read(ROOT/row['result']['output']['path']);assert sha(ROOT/row['result']['output']['path'])==row['result']['output']['sha256']
        ct=read(ROOT/seal['cases'if row['kind']=='plant'else'nulls'][row['case']]['packet']['path'])['ciphertext'];ct=[r[:row['W']]for r in ct]if row['W']else ct
        count=exact_keys(members[row['uid']],ct,r);row['exact_total']=count if r['status']in ['COMPLETE','EMPTY']else None;row['found_key_lower_bound']=count
    plants=[]
    for i,a in enumerate(answers):
        names=inverse(a['naming']);observed=set(sum(a['ciphertext'],[]));used=set(sum(a['plaintext'],[]));uid=a['member_uid'];rr=next(r for r in rows if r['arm']=='K'and r['kind']=='plant'and r['case']==i and r['uid']==uid);result=read(ROOT/rr['result']['output']['path'])
        retained=any(all(k['inverse_naming'][g]==names[g]for g in observed)and all(k['h'][v]==a['h'][v]for v in used)for k in result['keys'])
        witness=run(a['model'],a['ciphertext'],f'truth_witness{i}',naming=names,h=a['h'],allkeys=True);assert witness['status']=='COMPLETE'and witness['complete_key_count']==1
        windows=[dict(W=w,status=next(r['result']['status']for r in rows if r['arm']=='W'and r['W']==w and r['kind']=='plant'and r['case']==i and r['uid']==uid))for w in [24,49,98]]
        plants.append(dict(case=i,seed=a['seed'],true_uid=uid,mask49_matches_frozen=a['source']['mask49_matches_frozen'],K=dict(status=result['status'],complete=result['status']=='COMPLETE',true_key_retained=retained,exact_key_total=rr['exact_total'],nodes=result['nodes']),windows=windows,supplied_key_witness=compact(witness),source=a['source']))
    nulls=[]
    for uid in IDS:
        rr=[r for r in rows if r['arm']=='K'and r['kind']=='null'and r['uid']==uid];zero=sum(r['result']['status']=='EMPTY'for r in rr);readfree=zero;selected=[]
        for r in rr:
            if r['result']['status']=='COMPLETE':
                from ks1119_language import select_complete
                ct=read(ROOT/seal['nulls'][r['case']]['packet']['path'])['ciphertext'];selection=select_complete(members[uid],ct,read(ROOT/r['result']['output']['path']));p=G/f'evaluation/null{r["case"]}_u{uid}.json';write(p,selection);selected.append(dict(case=r['case'],result=pin(p),readable_candidates=selection['readable_candidates']));readfree+=selection['readable_candidates']==0
        nulls.append(dict(uid=uid,K_zero=zero,K_readable_free=readfree,K_capped=sum(r['result']['status']=='CAPPED'for r in rr),W=[dict(W=w,dead=sum(r['result']['status']=='EMPTY'for r in rows if r['arm']=='W'and r['W']==w and r['kind']=='null'and r['uid']==uid),SAT=sum(r['result']['status']=='SAT'for r in rows if r['arm']=='W'and r['W']==w and r['kind']=='null'and r['uid']==uid),capped=sum(r['result']['status']=='CAPPED'for r in rows if r['arm']=='W'and r['W']==w and r['kind']=='null'and r['uid']==uid))for w in [24,49,98]],selected=selected))
    qualify=seal['qualifying49mask'];poweredK=qualify and all(p['K']['complete']and p['K']['true_key_retained']for p in plants)and all(n['K_readable_free']>=3 for n in nulls)
    windowpower=[]
    for w in [24,49,98]:
        alive=all(next(x['status']for x in p['windows']if x['W']==w)=='SAT'for p in plants);good=[n['uid']for n in nulls if next(x['dead']for x in n['W']if x['W']==w)>=3]
        windowpower.append(dict(W=w,true_plants_survive=sum(next(x['status']for x in p['windows']if x['W']==w)=='SAT'for p in plants),members_kill_3of4=good,POWERED=qualify and alive and len(good)>=4))
    bestW=next((x['W']for x in windowpower if x['POWERED']),None)
    prices=[]
    for arm,w in [('K',None)]+[('W',w)for w in [24,49,98]]:
        rr=[r for r in rows if r['arm']==arm and r['W']==w];decisive=all(r['result']['status']!='CAPPED'for r in rr)
        cost=max(r['result']['wall_seconds']for r in rr);forecast=cost*300
        prices.append(dict(arm=arm,W=w,all64decisive=decisive,forecast_seconds=forecast,PRICED=decisive and forecast<=3000,includes='Parent perf_counter wall includes subprocess launch, initial circuit setup, search and probes;1.5 margin additionally applied.'))
    priceK=prices[0]['PRICED'];priceW=next((x['PRICED']for x in prices if x['arm']=='W'and x['W']==bestW),False)
    release=poweredK and priceK or bestW is not None and priceW
    result=dict(status='POWERED_AND_PRICED'if release else'KSHARE2_WALL',plants=plants,nulls=nulls,POWERED_K=poweredK,POWERED_W=windowpower,selected_W=bestW,prices=prices,PRICED_K=priceK,PRICED_W=priceW,qualifying_cohort=qualify,Eye_release=release,calls=rows,Eye_reads=0,owner_gate_credit=0,total_nodes=sum(r['result']['nodes']for r in rows),total_search_seconds=sum(r['result']['seconds']for r in rows),total_probe_seconds=sum(r['result']['probe_seconds']for r in rows))
    write(R/'PILOT1119.json',result)
    anatomy=[]
    for row in rows:
        r=read(ROOT/row['result']['output']['path']);prof=r['profile'];anatomy.append(dict(arm=row['arm'],W=row['W'],kind=row['kind'],case=row['case'],uid=row['uid'],status=r['status'],nodes=r['nodes'],max_consumed_cells=r['max_consumed_cells'],max_depth=max((p['depth']for p in prof),default=0),naming_branches=sum(p['naming_branches']for p in prof),map_branches=sum(p['map_branches']for p in prof),domain_failures=r['domain_failures'],physical_failures=r['physical_failures'],nogoods=r['learned_nogoods'],nogood_hits=r['nogood_hits'],nogood_literals=r['nogood_literals'],maximum_nogood_length=r['max_nogood_length'],knuth_nodes=r['knuth_estimated_nodes'],knuth_SE=r['knuth_standard_error'],knuth_truncated=r['knuth_truncated_paths']))
    if not release:
        write(R/'KSHARE2_WALL1119.json',dict(status='KSHARE2_WALL',anatomy=anatomy,interpretation='Caps are UNKNOWN, not model exclusions. Coarse reason unions can learn long chronological decision conjunctions with low reuse. Window SAT is only a necessary relaxation and cannot release a decoder. No Eye access or gate credit.'))
    kr=[r for r in rows if r['arm']=='K'];reliable=all(r['result']['knuth_truncated_paths']==0 and r['result']['knuth_standard_error']<=.25*r['result']['knuth_estimated_nodes']for r in kr);projected=max(r['result']['knuth_estimated_nodes']*r['result']['seconds']/max(1,r['result']['nodes'])for r in kr)*300
    direct=[p for p in prices if p['all64decisive']and p['forecast_seconds']<=144000]
    # The requested draft is an artifact only. A cheap but powerless window
    # remains forbidden for Eye access under this task's release condition.
    ready=not release and qualify and (bool(direct)or reliable and projected<=144000)
    draft_arm=min(direct,key=lambda p:p['forecast_seconds'])if direct else None
    write(R/'REQUEST_DISPOSITION1119.json',dict(status='REQUEST_DRAFT_1119_READY'if ready else'NO_JUSTIFIED_UNDER40H_REQUEST',knuth_projection_seconds=projected,knuth_reliable=reliable,decisive_arm=draft_arm,poweredK=poweredK,poweredW=bestW,qualification='Draft only, not a release or a job submission. A powerless but affordable window arm cannot access the Eye packet under this task. No queue, external post, other clone write or scheduling action. Static sampled tree means are not completion bounds.'))
    if ready:write(R/'REQUEST_DRAFT_1119_READY.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',selected_arm=draft_arm,forecast_seconds=draft_arm['forecast_seconds']if draft_arm else projected,power_requirement_met=poweredK if draft_arm and draft_arm['arm']=='K'else bestW is not None,Eye_access_authorized=False,protocol=pin(R/'PILOT_FREEZE1119.json'),reason='Orchestrator requested a draft when a measured arm would fit40hours. Lack of synthetic rejection power still prevents this task from running that census.'))
    clock('stage2_complete',verdict=result['status'],POWERED_K=poweredK,selected_W=bestW,PRICED_K=priceK,PRICED_W=priceW);checkpoint('stage2 evaluate sealed power price and shared-map window verdicts')
if __name__=='__main__':evaluate()
