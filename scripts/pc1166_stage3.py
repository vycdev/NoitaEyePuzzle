"""Fresh gate if pilot-powered; otherwise close the genuine budget wall."""
from pc1166_campaign import *
if __name__=='__main__':
    clock('stage3_before');gate_protocol();routes=read(R/'GATE_PROTOCOL1166.json')['Lstar_by_host']
    if routes:
        generate('gate');run('gate');grade('gate')
    else:
        write(R/'GATE1166.json',dict(status='NOT_RUN_NO_POWERED_RUNG_BELOW_C49',rows=[],fresh_plants_generated=0,fresh_nulls_generated=0,denominator=0,rule='D is supplied-dial component power only. C49 remains historical1160power; no new1166recoverygate claimed.'))
        w=read(R/'WALL_HORIZONS1166.json');outputs=read(R/'PILOT_OUTPUT_SEAL1166.json')['rows']
        for r in w['rows']:
            for p in r['plant_calls']:
                original=next(q for q in outputs if q['host']==r['host'] and q['rung']==r['rung'] and q['kind']=='plant' and q['case']==p['case']);c=original['call'];p['nominal_cap_seconds']=c.get('nominal_cap_seconds');p['requested_cap_seconds']=c.get('requested_cap_seconds');p['stage_truncated']=c.get('stage_truncated',False)
                if 'output' in c:
                    o=read(ROOT/c['output']['path']);p['attempts']=[dict(solver=a['solver'],status=a['status'],seconds=a.get('seconds'),nodes=a.get('nodes')) for a in o.get('attempts',[])]
            r.update(first_death_status='UNKNOWN',proved_SAT_horizon=None,proved_UNSAT_horizon=None,interpretation='Call elapsed times and crib sizes are computational wall receipts, not first-death bounds. No endpoint is inferred from CAPPED or unrun cases.')
        write(R/'WALL_HORIZONS1166.json',w)
        x=read(R/'REQUEST_DRAFT_1166_READY.json');x.update(proposed_awake_seconds=100000,solver_call_budget_seconds=96000,within_10x_step_budget=True,proposal='Prioritize DandC24only:2hosts x2rungs x(2plants+2nulls) x6000seconds=96000single-worker solver seconds;<=4000secondscontrols/overhead;100000<126000(10xstep). New public sources/reservations and fresh seeds; noEyeuntilrecoverygate.',wall_receipt=pin(R/'WALL_HORIZONS1166.json'));write(R/'REQUEST_DRAFT_1166_READY.json',x)
        clock('stage3_no_gate_complete');checkpoint('stage3 no powered shorter crib; wall horizons and bounded unsubmitted draft')
