"""Evaluate only the sealed synthetic pilot; never open any Eye packet."""
from ks1116_pilot import *
def exact_keys(m,ct,result):
    """Authoritative arbitrary-precision recount of canonical leaf completions.

    Native long-double totals are previews. Leaf counts are exact; full unused
    naming/map multiplicities are reconstructed as Python integers, without
    trusting floating-point factorials or rounded serialized previews.
    """
    assert len(result['keys'])==result['canonical_leaves']
    factor=math.factorial(m['n']-len(set(sum(ct,[]))));total=0
    for key in result['keys']:
        nn=key['inverse_naming'];deck=[nn.index(s)for s in range(m['n'])];pt=decode(m,ct,deck,key['h']);assert pt is not None
        total+=factor*m['K']**(m['A']-len(set(sum(pt,[]))))
    return total
def evaluate():
    clock('stage2_answer_evaluation_before');seal=read(R/'PILOT_INPUT_SEAL1116.json');outputs=read(R/'PILOT_OUTPUT_SEAL1116.json');members={m['uid']:m for m in read(R/'MEMBERS1116.json')};rows=outputs['rows'];plants=[];nulls=[];allcomplete=True
    for row in rows:
        result=read(ROOT/row['result']['output']['path']);assert sha(ROOT/row['result']['output']['path'])==row['result']['output']['sha256']
        ct=read(ROOT/seal['cases'if row['kind']=='plant'else'nulls'][row['case']]['packet']['path'])['ciphertext'];count=exact_keys(members[row['uid']]['model'],ct,result)
        allcomplete&=result['status']in ['COMPLETE','EMPTY'];row['exact_total']=count if result['status']!='CAPPED'else None;row['found_key_lower_bound']=count
    for i,packet in enumerate(seal['cases']):
        answer=read(ROOT/packet['answer']['path']);m=answer['model'];uid=answer['member_uid'];target=next(r for r in rows if r['kind']=='plant'and r['case']==i and r['uid']==uid);result=read(ROOT/target['result']['output']['path']);names=inverse(answer['naming']);observed=set(sum(answer['ciphertext'],[]));used=set(sum(answer['plaintext'],[]));retained=any(all(k['inverse_naming'][g]==names[g]for g in observed)and all(k['h'][a]==answer['h'][a]for a in used)for k in result['keys'])
        # The supplied-key witness is diagnostic and not a substitute for search.
        full=run(m,answer['ciphertext'],f'pilot_truth_witness{i}',naming=names,h=answer['h'],seconds=30,allkeys=True);assert full['status']=='COMPLETE'and full['complete_key_count']==1
        plants.append(dict(case=i,seed=answer['seed'],true_uid=uid,search_status=result['status'],true_key_retained_in_enumerated_set=retained,exact_key_total=target['exact_total'],found_key_lower_bound=target['found_key_lower_bound'],canonical_leaves=result['canonical_leaves'],nodes=result['nodes'],knuth_estimated_nodes=result['knuth_estimated_nodes'],knuth_standard_error=result['knuth_standard_error'],knuth_truncated_paths=result['knuth_truncated_paths'],seconds=result['seconds'],source=answer['source'],supplied_key_witness=compact(full)))
    for uid in [read(R/'MEMBERS1116.json')[i]['uid']for i in PILOT_INDEX]:
        rr=[r for r in rows if r['kind']=='null'and r['uid']==uid];deaths=sum(r['result']['status']=='EMPTY'for r in rr);readablefree=0;graded=[]
        for r in rr:
            result=read(ROOT/r['result']['output']['path'])
            if result['status']=='EMPTY':readablefree+=1;graded.append(dict(case=r['case'],status='EMPTY',readable_candidates=0))
            elif result['status']=='COMPLETE':
                from ks1116_language import select_complete
                ct=read(ROOT/seal['nulls'][r['case']]['packet']['path'])['ciphertext'];selection=select_complete(members[uid]['model'],ct,result);p=G/f'evaluation/null{r["case"]}_u{uid}.json';write(p,selection);readablefree+=selection['readable_candidates']==0;graded.append(dict(case=r['case'],status='COMPLETE',readable_candidates=selection['readable_candidates'],selection=pin(p)))
            else:graded.append(dict(case=r['case'],status='UNRESOLVED_CAPPED',readable_candidates=None))
        nulls.append(dict(uid=uid,zero_key_nulls=deaths,readable_free_complete_nulls=readablefree,passes=readablefree>=3,cases=graded))
    diagnostic_power=all(p['search_status']=='COMPLETE'and p['true_key_retained_in_enumerated_set']for p in plants)and all(n['passes']for n in nulls)
    qualifying=seal['qualifying49mask']and not(R/'SOURCE_START_AMENDMENT1116.json').exists();powered=diagnostic_power and qualifying
    times=[r['result']['seconds']for r in rows];complete_times=[r['result']['seconds']for r in rows if r['result']['status']!='CAPPED'];forecast=1.5*max(complete_times)*40*5 if complete_times else None;priced=allcomplete and forecast is not None and forecast<=3000
    profiles=[]
    for row in rows:
        r=read(ROOT/row['result']['output']['path']);prof=r['profile'];profiles.append(dict(kind=row['kind'],case=row['case'],uid=row['uid'],status=r['status'],max_consumed_cells=r['max_consumed_cells'],maximum_branch_depth=max((p['depth']for p in prof),default=0),naming_branch_nodes=sum(p['naming_branches']for p in prof),map_branch_nodes=sum(p['map_branches']for p in prof),domain_failures=r['domain_failures'],physical_failures=r['physical_failures'],nodes=r['nodes'],tree_estimate=r['knuth_estimated_nodes'],tree_standard_error=r['knuth_standard_error'],truncated_paths=r['knuth_truncated_paths']))
    write(R/'PILOT1116.json',dict(status='POWERED_AND_PRICED'if powered and priced else'KSHARE_WALL',plants=plants,nulls=nulls,calls=rows,diagnostic_powered=diagnostic_power,qualifying_cohort=qualifying,POWERED=powered,PRICED=priced,all64calls_complete=allcomplete,price=dict(eye_plus_four_parent_null_calls=200,forecast_seconds=forecast,formula='Frozen rule:1.5*maximum observed COMPLETE call seconds*200; any cap disqualifies. Completion costs of capped calls remain unknown.',all_call_timing_projection_seconds=1.5*max(times)*200,complete_count_price_certified=allcomplete,limit_seconds=3000),total_nodes=sum(r['result']['nodes']for r in rows),total_search_seconds=sum(times),total_probe_seconds=sum(r['result']['probe_seconds']for r in rows),Eye_reads=0,owner_gate_credit=0))
    write(R/'KSHARE_WALL1116.json',dict(status='KSHARE_WALL',anatomy=profiles,qualification='Incomplete key counts and noisy Knuth estimates cannot certify null unreadability or a complete40member census. Source-start/mask departures independently prevent Eye release.',complete_calls=sum(r['result']['status']!='CAPPED'for r in rows),capped_calls=sum(r['result']['status']=='CAPPED'for r in rows)))
    estimates=[r['result']['knuth_estimated_nodes']*r['result']['seconds']/max(1,r['result']['nodes'])for r in rows];projected=1.5*max(estimates)*200
    # No request can be justified by truncated paths, huge uncertainty, or a
    # nonqualifying source cohort even when a mean happens to be small.
    reliable=all(r['result']['knuth_truncated_paths']==0 and r['result']['knuth_standard_error']<=r['result']['knuth_estimated_nodes']*.25 for r in rows)
    request_ready=qualifying and reliable and projected<=40*3600 and not priced
    write(R/'REQUEST_DISPOSITION1116.json',dict(status='REQUEST_DRAFT_1116_READY'if request_ready else'NO_JUSTIFIED_UNDER40H_REQUEST',estimate_seconds=projected,reliable= reliable,qualifying=qualifying,reason='A diagnostic source cohort cannot justify Eye scheduling. Four-path Knuth means are diagnostic, not worst-case or completion guarantees. No job queue or other clone written.'))
    if request_ready:write(R/'REQUEST_DRAFT_1116_READY.json',dict(status='DRAFT_ONLY_NOT_SUBMITTED',estimate_seconds=projected,engine=pin(G/'kshare'),protocol=pin(R/'PILOT_FREEZE1116.json')))
    clock('stage2_complete',POWERED=powered,PRICED=priced,diagnostic_power=diagnostic_power,complete=allcomplete,forecast_seconds=forecast);checkpoint('stage2 evaluate sealed pilot power price and shared-map tree wall')
if __name__=='__main__':evaluate()
