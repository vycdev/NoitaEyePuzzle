"""Additive delivery controls; chronology and bookkeeping corrections explicit."""
from common import *
import copy,collections,time
import instrument as I
import report as R

def main():
    check('delivery_controls_before');t=time.monotonic()
    expected=dict(chronology='Added after main: scalar threshold tests passed before pilot, but their explicit1024-block serialized report integration was not in the pre-pilot harness. This late coverage addition does not alter any main row, allocation, book, threshold or contrast.',
                  threshold_full_states={'00':252,'01':256,'10':252,'11':264},threshold_allocation='-1/256',threshold_equal_book='-1/258',
                  zero_event_unit='One independent paired source/key block, irrespective of whether one or both arms exhibit the event; zero events in1024 blocks use n1024, not2048 coupled arms')
    with (D/'DELIVERY_CONTROL_EXPECTED.json').open('x') as f:json.dump(expected,f,indent=2);f.write('\n')
    import controls
    plan=get(D/'PROTOCOL.json')['main_allocation'];states=((1,1),(0,1),(1,0),(0,0));rows,identity=controls.fake(plan,lambda j,i,k:states[k%4]);within=collections.Counter()
    good=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=0)
    normal=[2,2,1,1,2,2,2,2,31]+[0]*55;opportunities=[36]*64
    for j in plan:
        case=within[j['book']]%4;within[j['book']]+=1
        for arm in ARMS:
            row=next(r for r in rows if (r['trial'],r['id'])==(j['trial'],arm));h=normal[:]
            if case==0 and arm=='K0' or case==2 and arm=='R_6_3':h[9]=25;h[10]=25
            if case==1 and arm=='R_6_3':h[8]-=1
            if case==2 and arm=='K0':h[9]=25;h[10]=26
            if case==3:
                if arm=='R_6_3':h[0]+=1;h[8]-=1
                else:h[4]-=1;h[8]+=1
            row['J5'],row['C5']=I.classify(good,h,opportunities,0);row['lag_hits']=h;row['S2']=sum(h[:32]);row['E8']=sum(h[:8])/row['S2']
    dest=G/'delivery_threshold_consumer';table,boot,_=R.write(rows,plan,identity,dest)
    assert table['full']['states']==expected['threshold_full_states']
    assert table['full']['allocation_difference']==expected['threshold_allocation'] and table['full']['equal_language_book_difference']==expected['threshold_equal_book']
    # Also chain each exact floor/UNKNOWN/double boundary into full-size table
    # classification, not merely the scalar function tested before pilot.
    chained=[]
    for key in ('passages','extras','closures','noncommuting','triangle_agreements','triangle_failures','closure_status','doubles'):
        g=good.copy();doubles=0
        if key=='triangle_failures':g[key]=1
        elif key=='closure_status':g[key]='UNKNOWN'
        elif key=='doubles':doubles=1
        else:g[key]-=1
        rr,ii=controls.fake(plan,lambda j,i,k:(0,1))
        for r in rr:
            gg=g if r['id']=='R_6_3' else good;dd=doubles if r['id']=='R_6_3' else 0
            r['J5'],r['C5']=I.classify(gg,normal,opportunities,dd)
        z=R.table(rr,plan,ii)
        if key=='closure_status':assert z['full']['n']==0 and z['full']['missing']==1024 and z['full']['equal_language_book_difference'] is None
        else:assert z['full']['states']['01']==1024
        chained.append(key)
    put(D/'DELIVERY_CONTROL_COMPLETION.json',dict(status='PASS_WITH_LATE_COVERAGE_QUALIFICATION',chronology=expected['chronology'],
        pre_pilot_scalar_threshold_control='CONTROLS.json and EXPECTED_CONTROLS.json',full1024_threshold_integration=table['full']['states'],chained=chained,main_rows_changed=0,seconds=time.monotonic()-t))
    actual=get(G/'main/rows.json');pairs=collections.defaultdict(list)
    for r in actual:pairs[r['trial']].append(r)
    allocation=get(D/'ALLOCATION.json');put(G/'ALLOCATION_PRELIMINARY.json',allocation)
    correction={}
    for oldkey,metric in [('zero_adjacent_double_packet_fraction_exact95','doubles'),('unknown_closure_fraction_exact95','closure_status')]:
        nominal=allocation.pop(oldkey)
        count=sum(any((r[metric]>0 if metric=='doubles' else r[metric]=='UNKNOWN') for r in pair) for pair in pairs.values())
        new=R.probability_interval(count,len(pairs));newkey='paired_block_any_arm_'+('adjacent_double' if metric=='doubles' else 'unknown_closure')+'_fraction_exact95'
        allocation[newkey]=new;correction[oldkey]=dict(preliminary_nominal_packet_interval=nominal,corrected_paired_block_interval=new,events=count,independent_units=len(pairs),arms=2*len(pairs))
    allocation['zero_event_interval_unit']='Whole paired blocks; preliminary per-packet nominal intervals corrected after main, without changing counts. See ZERO_EVENT_BOUNDS and DELIVERY_CORRECTIONS.'
    put(D/'ALLOCATION.json',allocation)
    put(D/'DELIVERY_CORRECTIONS.json',dict(status='CORRECTED_ONCE',scope='Zero-event bookkeeping only; point estimates, paired tests, bootstrap, allocation and all canonical main/reference scientific tables unchanged',
                                         reason='Coupled R/K arms are not2048 independent Bernoulli units. Main source/key blocks are1024 units.',fields=correction))
    # Every zero paired-state / arm event in displayed main scopes gets its
    # exact binomial interval using the actual number of whole blocks.
    tab=get(D/'TABLES.json');zero=[]
    scopes={'full':tab['full'],**{'language:'+l:s for l,s in tab['languages'].items()},**{'book:'+b:s for b,s in tab['full']['books'].items()}}
    for name,s in scopes.items():
        for state,count in s['states'].items():
            if count==0:zero.append(dict(scope=name,event='paired_state_'+state,n=s['n'],events=0,exact95=R.probability_interval(0,s['n'])))
        chosen=[pair for pair in pairs.values() if name=='full' or name.startswith('language:') and pair[0]['language']==name.split(':')[1] or name.startswith('book:') and pair[0]['book']==int(name.split(':')[1])]
        for event,predicate in [('any_arm_adjacent_double',lambda r:r['doubles']>0),('any_arm_unknown_closure',lambda r:r['closure_status']=='UNKNOWN'),('any_arm_triangle_conflict',lambda r:r['triangle_failures']>0)]:
            count=sum(any(predicate(r) for r in pair) for pair in chosen)
            if count==0:zero.append(dict(scope=name,event=event,n=len(chosen),events=0,exact95=R.probability_interval(0,len(chosen))))
        for arm in ARMS:
            for event in ('C5','J5'):
                if s['arms'][arm][event]==0:zero.append(dict(scope=name,event=arm+':'+event,n=s['n'],events=0,exact95=R.probability_interval(0,s['n'])))
    for name in ('missing_pairs','source_or_key_caps'):
        count=allocation[name]
        if count==0:zero.append(dict(scope='full_planned',event=name,n=1024,events=0,exact95=R.probability_interval(0,1024)))
    put(D/'ZERO_EVENT_BOUNDS.json',dict(unit='Whole independent source/key block; arm events within a block are retained together. Exact two-sided95% Clopper-Pearson. No independent-character assumption.',rows=zero))
    # Public compact serialization remains semantically identical to the exact
    # independently rebuilt generated canonical artifact and fits the1MiB rule.
    public=json.dumps(tab,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
    (D/'TABLES.json').write_text(public);assert get(D/'TABLES.json')==get(G/'main/TABLES.json')
    put(D/'DELIVERY_CANONICAL.json',dict(status='PASS',public_json_whitespace='compact sorted-key JSON; values exactly equal independently rebuilt generated/main/TABLES.json',
        generated_canonical_sha256=sha(G/'main/TABLES.json'),public_compact_sha256=sha(D/'TABLES.json'),public_bytes=(D/'TABLES.json').stat().st_size,
        main_and_reference_json_and_markdown_independently_rebuilt=True))
    stamp('delivery_controls_checkpoint',seconds=time.monotonic()-t);print('delivery controls PASS; chronology/corrections disclosed',flush=True)

if __name__=='__main__':main()
