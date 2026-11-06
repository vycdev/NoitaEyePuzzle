"""Stage aggregation and priced, unsubmitted follow-up draft."""
from pb1147_common import *
def count_finish():
    clock('stage1_aggregate_before');rows=[]
    for host in ['P_ECHO','P_PAIR']:
        p=R/f'COUNT_{host}_1147.json';data=read(p);assert len(data['rows'])==3
        for c in data['rows']:
            assert len(c['measured'])==64 and c['admitted'];rung=c['label'].split('_')[-1];counts=collections.Counter(m['calls'][0]['status'] for m in c['measured']);fullSat=counts.get('SAT',0);fullWall=sum(v for k,v in counts.items() if k not in ['SAT','UNSAT']);rows.append(dict(host=host,rung=rung,N=c['N'],mechanical_bits=c['mechanical_bits'],bank_bits=c['naming_bits'],total_bits=math.log2(c['N']),alias_bits=math.log2(c['alias_classes']),alias_classes=c['alias_classes'],aliases_per_class=c['aliases_per_class'],reach=c['exact_reach'],E49_log10=c['expected_random_survivors49']['log10'],Eclasses1027_log10=c['expected_random_alias_classes1027']['log10'],admitted=c['admitted'],death_summary=c['random_unconditioned'],status_counts=c['status_counts'],full1027_status_counts=dict(counts),full1027_SAT_rate_bounds=[fullSat/64,(fullSat+fullWall)/64],detail=pin(p)))
    write(R/'COUNT1147.json',dict(status='ALL_SIX_ADMITTED_COUNT_ONLY',rows=rows,source=pin(ROOT/'scripts/m96_1141_countgate.py'),functions='summary,expectation,admission_reportASTloadedunchanged;pairedemptyconditioningcached;randomcallbackpartitionsto933framing.',random_complete=True,WALLs_separate=True));clock('stage1_complete',rungs=len(rows));checkpoint('stage1 six paid COUNTGATE rows and framed random death measurements')
    clock('stage2_complete',controls='36exhaustive4faults1injectivitymutant6fullkey240nativefinitechecks');checkpoint('stage2 joint-bank solver and exhaustive controls complete')

def gate_or_draft():
    clock('stage4_route_before');power=read(R/'POWER1147.json')['rows'];full=[r for r in power if r['verdict']=='FULL_POWERED']
    if not full:
        write(R/'OWNER_GATE1147.json',dict(status='NOT_RUN_NO_FULL_POWERED_RUNG',rows=[],reason='PilotWALLsdo not authorizefreshownerrecoverygates;1143known-bankgatesremainhistoricalpassedreplaysonly.'))
        clock('stage4_complete',gates=0);checkpoint('stage4 no unknown-bank rung earned an owner gate')
    walls=[r for r in power if r['verdict']=='WALL']
    if walls:
        write(R/'REQUEST_DRAFT_1147_READY.json',dict(status='READY_NOT_SUBMITTED',submitted=False,items=[dict(reason='Unknown-bankpilotfirstsolverWALL',host=r['host'],rung=r['rung'],Hstar=r['Hstar'],actual_calls=[dict(case=p['case'],status=p['status']) for p in r['plants']],model_count=next(x for x in read(R/'COUNT1147.json')['rows'] if x['host']==r['host'] and x['rung']==r['rung']),proposal='Developasupplied-dialsbank-orderconstraintcomponentonfreshsyntheticplantsbeforeincreasingthefulljointsearchbudget.',priced_development_budget_seconds=600,priced_fresh_repilot_solver_seconds=600,priced_fresh_repilot_calls=6,priced_fresh_repilot_core_seconds=3600,unrun=True) for r in walls],price_note='Fourhost/rungrepilotswouldcost24*600=14400single-workerCPU-seconds(4core-hours,about2hoursat2workers),plusmodelconstructionandcontrols. Thisisadraftonly,nolargersearchrun,Eyeauthorizationorgatecredit.'))
        checkpoint('priced unsubmitted request draft for unknown-bank solver walls')
    return bool(full)
if __name__=='__main__':globals()[sys.argv[1]]()
