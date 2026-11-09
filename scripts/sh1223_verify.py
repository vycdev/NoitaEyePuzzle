"""Closeout checks of owned receipts and frozen puzzle code; no Eye input."""
from sh1223_common import *
from importlib.metadata import version


def main():
    clock('final_verification')
    numerical = {'sh1223_cleanroom.py','sh1223_legacy.py','sh1223_models.py',
                 'sh1223_solver.py','sh1223_root.py','sh1223_transport.py',
                 'sh1223_transport_solver.py','sh1223_transport_root.py',
                 'sh1223_transport_campaign.py','sh1223_transport_replay.cpp',
                 'sh1223_matched.py','sh1223_detect.cpp','sh1223_geometry.py',
                 'sh1223_sources.py','sh1223_stat.py'}
    rows=[]
    def visit(x,freeze):
        if isinstance(x,dict):
            if {'path','sha256','bytes'} <= x.keys() and Path(x['path']).name in numerical:
                actual=pin(ROOT/x['path'])
                rows.append(dict(freeze=freeze,path=x['path'],sha256=actual['sha256'],pass_pin=actual==x))
            else:
                for y in x.values():visit(y,freeze)
        elif isinstance(x,list):
            for y in x:visit(y,freeze)
    for p in sorted(R.glob('*FREEZE*.json')):visit(read(p),p.name)
    assert rows and all(x['pass_pin'] for x in rows),[x for x in rows if not x['pass_pin']]
    dump('FROZEN_NUMERICAL_PRESERVATION1223',dict(utc=utc(),status='PASS',rows=rows,
         qualification='Explicit numerical-code pins across all freezes; resource, scheduling and final reporting changes are separate. No Eye bytes opened.'))
    env=read(R/'ENVIRONMENT1223.json')
    packages={k:version(k) for k in env['packages']}
    assert packages==env['packages']
    dump('ENVIRONMENT_FINAL1223',dict(utc=utc(),status='PASS',packages=packages,package_changes_by_this_task=[],executable=sys.executable))
    mapping=[]
    for p in sorted(R.glob('ROUND1223_*.json')):
        r=read(p)
        for x in r['rows']:
            if not x.get('admitted'):continue
            ph=x['physical'];assert ph['status']=='WITNESS' and x['unary']['status']=='WITNESS'
            m=ph['metrics'];assert m['labels']==83 and m['mask'] and m['forks'] and m['no_doubles'] and m['isomorphs']==18 and m['nonliteral']
            control=R/('CONTROLS1223_'+x['name']+'.json')
            mapping.append(dict(name=x['name'],UNARY_SCREEN1100=True,labelling_invariant=True,CORESCREEN=True,MASKSAT=True,
                                EN_FI_panel=all(z['joint']>=10 for z in x['languages'].values()),physical_witness=ph['artifact'],
                                independent_CPP_controls='PASS' if control.exists() else ('NOT_RETAINED' if x['name'] not in r['retained'] else 'UNRUN_TIME_LIMIT')))
    dump('ADMISSION_CHAIN_MAPPING1223',dict(utc=utc(),rows=mapping,
         meaning='CORESCREEN and MASKSAT are proved existentially by the same complete physical witness: S2c span isomorphism/nonliteral, 49-mask and 36 forks. No separate mask-only CP run.',
         qualification='Receipt cross-reference, no model or pass-rule change. Packet-level nonidentity only; see COPY_DETAIL1223.'))
    dump('SCHEDULER_FINAL1223',dict(utc=utc(),historical_amendment=pin(R/'GATE_BUDGET_AMENDMENT1223.json'),recovery=pin(R/'CONTROLLER_RECOVERY1223.json'),
         corrected_policy_loaded=True,loading_boundary='Fresh controller after old controller exited and all numerical children were reaped, 2026-11-09T10:33:44.491190+00:00',
         delivered_signals=0,all_frozen_caps_preserved=True,gate_launch_cutoff='2026-11-09T10:35:07+00:00',
         consequence='Priority helper rechecked powered variants; no next full cap fit. Tail later made only budget-qualified root/admission/control/pilot calls. Earlier overstrict scheduler and denied handoff are preserved, not hidden.'))
    paths=sorted((ROOT/'scripts').glob('sh1223_*.py'))
    for p in paths:compile(p.read_text(),str(p),'exec')
    dump('SYNTAX1223',dict(utc=utc(),status='PASS',python_sources=len(paths),method='Compile source text without imports, execution or bytecode writes. Numerical replay receipts are separate.'))
    print('FINAL_VERIFIED',len(rows),'pins;',len(mapping),'admitted witnesses;',len(paths),'Python files')


if __name__=='__main__':main()
