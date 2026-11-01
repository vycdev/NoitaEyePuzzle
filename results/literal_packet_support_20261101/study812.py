"""Sealed pilot and finite study. One serial worker; all bulk task-local."""
import signal,faulthandler,time,json,sys,hashlib,resource
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0);faulthandler.enable();print('ENTRY812 study',flush=True)
D=Path(__file__).resolve().parent
from schema812 import validate,key,exact_tree
from observer812 import observe
from validator812 import check,zero_normalizer,validate_decision,lcp_accept
from recipes812 import history
from domain812 import enumerate_histories,mutate
from report812 import digest,canonical,render,parse

def checkpoint(stage,**extra):
    now=datetime.now(timezone.utc)
    assert now.isoformat()<'2026-11-01T11:00:26','science deadline'
    r={'stage':stage,'utc':now.isoformat(),'self_cpu_seconds':time.process_time(),**extra}
    with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(canonical(r)+'\n')
    print(canonical(r),flush=True)

def sealed():
    seal=json.loads((D/'INDEPENDENT_SEAL.json').read_text())
    for name,sha in seal['sha256'].items():assert hashlib.sha256((D/name).read_bytes()).hexdigest()==sha, name
    return seal

def inputs():
    ps=json.loads((D/'PACKETS.json').read_text());fs=json.loads((D/'FIXTURES.json').read_text())
    for p in ps:
        if p['id']!='INVALID':validate(p)
    return ps,fs

def normalizer(p):
    cert=zero_normalizer(p)
    if cert:return {'normalizer':'ZERO','normalizer_certificate':cert,'normalizer_exact':'0/1'}
    h=history(p)
    if p['id'].startswith('B'):h['base'][2]=1
    c=check(p,h)
    if c['ok']:
        return {'normalizer':'POSITIVE','normalizer_witness_mass':c['mass'],
                'normalizer_exact':'1/1' if p['id'].startswith('A') else '1/2'}
    return {'normalizer':'UNKNOWN'}

def fixtures(ps,fs,cache):
    by={p['id']:p for p in ps};rows=[]
    for f in fs:
        p=by[f['packet']];o=observe(p,f['history']);x=mutate(o['output'],f['output_mutation'])
        assert check(p,f['history'],require_accept=False)['ok'],'fixture tape not legal'
        got=cache[p['id']].query(x)
        assert got['decision']==f['expected'],(f['id'],got['decision'])
        row={'id':f['id'],'packet':p['id'],'decision':got['decision'],'expected':f['expected'],
             'feature':f['feature'],'output_sha256':digest(x),'historical_provenance':'UNVERIFIED',**normalizer(p)}
        if got['decision']=='MEMBER':
            c=check(p,got['witness'],x);assert c['ok'] and c['mass']
            recipe=check(p,f['history'],x);assert recipe['ok']
            row.update(witness_valid=True,mass=recipe['mass'])
        elif got['decision']=='ZERO':row['zero_reason']=got['reason']
        validate_decision(row);rows.append(row)
    return rows

def census(p,reverse=False):
    start=time.process_time();table={};histories=accepted=0
    for h in enumerate_histories(p):
        obs=observe(p,h);x=obs['output'];yes=obs['accepted'];k=key(x)
        histories+=1;accepted+=yes
        if k not in table:table[k]={'count':0,'accepted':yes,'history':h}
        assert table[k]['accepted']==yes;table[k]['count']+=1
    return table,{'packet':p['id'],'histories':histories,'accepted_histories':accepted,
                  'distinct_outputs':len(table),'accepted_outputs':sum(r['accepted'] for r in table.values()),
                  'rejected_outputs':sum(not r['accepted'] for r in table.values()),
                  'outputs_sha256':digest([[list(r) for r in k] for k in sorted(table)]),
                  'support_sha256':digest([[list(r) for r in k] for k in sorted(table) if table[k]['accepted']])},time.process_time()-start

def pilot():
    sealed();checkpoint('pilot_before_rehearsal');ps,fs=inputs()
    from member812 import Member
    from controls812 import rehearse,roundtrip
    t=time.process_time();cache={p['id']:Member(p) for p in ps if p['id']!='INVALID'}
    fr=fixtures(ps,fs,cache);controls=rehearse(ps,fs,fr,cache)
    preflight=roundtrip({'fixtures':fr,'controls':controls,'actual_fixture_counts':{
        'total':len(fr),'MEMBER':sum(r['decision']=='MEMBER' for r in fr),'ZERO':sum(r['decision']=='ZERO' for r in fr)}})
    (D/'PREFLIGHT.json').write_text(json.dumps(preflight,indent=2)+'\n')
    checkpoint('integrated_controls_complete',fixtures=len(fr),controls=len(controls))
    fixed_cpu=time.process_time();timings=[];raw=[]
    for p in ps[:2]:
        tab,row,cpu=census(p);assert row['histories']==(324 if p['id']=='A' else 17496)
        targets=[k for k in sorted(tab) if tab[k]['accepted']][:64];assert len(targets)==64
        begin=time.process_time()
        for k in targets:
            x=[list(r) for r in k];r=cache[p['id']].query(x);assert r['decision']=='MEMBER'
            assert check(p,r['witness'],x)['ok']
        query_cpu=time.process_time()-begin
        timings.append({'packet':p['id'],'census_cpu_seconds':cpu,'query_cpu_seconds':query_cpu,'queries':len(targets)})
        raw.append(row)
    runtimes=[json.loads(l) for l in (D/'RUNTIME.jsonl').read_text().splitlines()]
    prior=sum(r['inclusive_cpu_seconds'] for r in runtimes)
    # Bound both complete passes by the slower observed per-query rate, and use
    # 17,820 queries per pass, even though distinct outputs can only be fewer.
    worst=max(t['query_cpu_seconds']/t['queries'] for t in timings)
    whole_census=sum(t['census_cpu_seconds'] for t in timings)
    forecast=prior+time.process_time()+2*(2*(whole_census+17820*worst)+fixed_cpu+20)
    status='PASS' if forecast<=600 else 'INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    receipt={'status':status,'forecast_inclusive_cpu_seconds':forecast,'factor':2,
             'prior_inclusive_cpu_seconds':prior,'pilot_self_cpu_seconds':time.process_time(),
             'cold_import_controller_margin_seconds':2,'timings':timings,'fixed_cpu_seconds':fixed_cpu,
             'complete_domain_counts_observed_in_pilot':raw,'fixtures':12,'controls':len(controls),
             'planned_histories':17820,'queries_per_pass_upper_bound':17820,'complete_passes':2,
             'delivery_cpu_reserve_before_factor':20,'no_domain_change':True}
    # Add the two-second controller/cold-launch margin to the prospective total.
    receipt['forecast_inclusive_cpu_seconds']+=2
    if receipt['forecast_inclusive_cpu_seconds']>600:receipt['status']='INSTRUMENT_WEAK/PILOT_TOO_SLOW'
    (D/'PILOT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    checkpoint('pilot_complete',status=receipt['status'],forecast=receipt['forecast_inclusive_cpu_seconds'])
    assert receipt['status']=='PASS',receipt

def full():
    sealed();checkpoint('full_before');assert json.loads((D/'PILOT.json').read_text())['status']=='PASS'
    ps,fs=inputs();from member812 import Member
    from controls812 import roundtrip,validate_labels
    cache={p['id']:Member(p) for p in ps if p['id']!='INVALID'}
    rows=[];fault=None;all_queries=all_validated=zeroes=0
    for p in ps[:2]:
        tab,row,cpu=census(p);fn=D/'generated'/('full_'+p['id']+'.jsonl')
        faulty=set()
        if p['id']=='B':
            for h in enumerate_histories(p):
                if h['base'][2]==0:
                    o=observe(p,h)
                    if o['accepted']:faulty.add(key(o['output']))
        with fn.open('w') as f:
            for k in sorted(tab):
                rec=tab[k];x=[list(r) for r in k];r=cache[p['id']].query(x);all_queries+=1
                assert r['decision']==('MEMBER' if rec['accepted'] else 'ZERO'),(p['id'],k,r)
                saved={'output':x,'multiplicity':rec['count'],'accepted':rec['accepted'],'member':r}
                if rec['accepted']:
                    c=check(p,r['witness'],x);assert c['ok'];all_validated+=1;saved['mass']=c['mass']
                else:
                    assert r['reason']=='exact_lcp' and not lcp_accept(p,x);zeroes+=1
                f.write(canonical(saved)+'\n')
        if p['id']=='B':
            support={k for k in tab if tab[k]['accepted']}
            fault={'label':'DETECTED_AT_FROZEN_DOMAIN','packet':'B','fault':'base[2]=0',
                   'correct_support_outputs':len(support),'faulty_support_outputs':len(faulty),
                   'lost_outputs':len(support-faulty),'extra_outputs':len(faulty-support),
                   'planned_witness':'B-legal'}
            assert fault['lost_outputs']>0 and fault['extra_outputs']==0
        rows.append(row);checkpoint('full_packet_complete',**row)
    fr=fixtures(ps,fs,cache);pre=json.loads((D/'PREFLIGHT.json').read_text());assert fr==pre['fixtures']
    plan=json.loads((D/'CONTROLS_PLAN.json').read_text());validate_labels(pre['controls'],plan)
    report={'label':'PARAMETRIC_SUPPORT_COMPLETE','relation_scope':'full existential ideal-tape relation for WELL_FORMED LPS812-v1/-ORDER packets',
            'reduction_scope':'only frozen geometries A/B; no general minimum-motif reduction',
            'historical_provenance':'UNVERIFIED','seed_reachability':'OUT_OF_SCOPE','normalized_weight_equality':'OUT_OF_SCOPE',
            'domain':rows,'fixtures':fr,'invalid_packet':'INVALID','controls':pre['controls'],'support_fault':fault,
            'membership_queries':all_queries,'positive_witnesses_validated':all_validated,'zero_output_certificates':zeroes,
            'normalizers':{'A':'1/1','B':'1/2','A-reverse':'1/1','B-reverse':'1/2','B-zero':'0/1','unassessed_reporting_control':'UNKNOWN'},
            'eye_access':False,'readable_eye_text':False}
    report=roundtrip(report)
    (D/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    (D/'RESULT.txt').write_text(render(report));assert parse((D/'RESULT.txt').read_text())==report
    checkpoint('full_complete',queries=all_queries,positive=all_validated,zero=zeroes,report_sha256=digest(report))

if __name__=='__main__':
    if sys.argv[1]=='pilot':pilot()
    elif sys.argv[1]=='full':full()
    else:raise ValueError('pilot/full required')
