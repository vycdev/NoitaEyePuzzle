"""Post-outcome bookkeeping only; never imports or runs scientific engines."""
print('M47_DELIVERY_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent; ROOT=BASE.parents[1]
for k in ('TMPDIR','TEMP','TMP'): os.environ[k]=str(BASE/'generated/tmp')
os.environ['XDG_CACHE_HOME']=str(BASE/'generated/cache')
import json,hashlib,datetime,subprocess
def load(p): return json.loads(p.read_text())
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def main():
    utc=datetime.datetime.now(datetime.timezone.utc).isoformat()
    if sys.argv[1]=='prepare':
        frozen=load(BASE/'FROZEN_PINS.json')
        for f,p in frozen['sources'].items(): assert pin(BASE/f)=={k:p[k] for k in ('bytes','sha256')},f
        stages={}
        for tag in ('cold_A','cold_B','mutant_1','mutant_2'):
            root=BASE/'generated'/tag; result=load(root/'RESULT.json'); m=load(root/'METERS.json')
            stages[tag]=dict(meters=m,screens={s:dict(summary=v['summary'],checked_rows=v['consumer']['checked_rows'],
                semantic_checks=v['consumer']['checks'],mismatched_rows=v['consumer']['mismatched_rows'],
                unchanged_rows=v['consumer']['checked_rows']-v['consumer']['mismatched_rows'],
                parser_complete=v['consumer']['parser_complete'],verdict=v['consumer']['verdict']) for s,v in result.items()})
        controls=load(BASE/'generated/controls/CONTROL_SUMMARY.json')
        dump(BASE/'CONTROLS.json',dict(routes=controls,fault_rejections=sum(x['expected']=='REJECT' and x['pass_'] for x in controls),
             lawful_passes=sum(x['expected']!='REJECT' and x['pass_'] for x in controls),all_pass=all(x['pass_'] for x in controls)))
        dump(BASE/'PILOT_AND_MUTANTS.json',stages)
        assert all(x['meters']['pairs']==738 for x in stages.values())
        original=load(BASE/'MAIN_FORECAST.json'); corrected=dict(original['twice_remaining_plus_delivery'])
        corrected['pairs']=original['spent']['pairs']+2*(2*738)
        audit=dict(status='REQUIRED_COMPONENT_BOUND_STOP',utc=utc,original_freeze=frozen['original_freeze'],
             original_nominal_gate_pin=pin(BASE/'MAIN_FORECAST.json'),original_nominal_status=original['status'],
             original_nominal_gate_authorizes_main=False,frozen_pair_visits_per_catalogue=500,
             actual_pair_visits_per_catalogue=738,underestimate_per_catalogue=238,
             reason='Each matched source pair is visited by production summary and twice by final consumer; the frozen bound failed to include all three visits.',
             corrected_counterfactual_forecast=corrected,corrected_counterfactual_within_global_caps=True,
             rule='BUDGET_PROOF.md: Fail closed on any required ... meter envelope ...; no repair after pilot.',
             main_A='NOT_RUN_RULE_STOP',main_B='NOT_RUN_RULE_STOP',main_rebuild='NOT_RUN_RULE_STOP',
             constructive_screen_complete=False,cadence_renewal=False,science_changed_after_freeze=False)
        dump(BASE/'FORECAST_AUDIT_STOP.json',audit)
        a=load(BASE/'ACCOUNTING.json')
        dump(BASE/'FINAL_DISPOSITION.json',dict(status='USEFUL_PARTIAL_REQUIRED_COMPONENT_BOUND_STOP',utc=utc,
             scientific_controls_and_cold_rebuild_pass=True,main_and_main_rebuild_not_run=True,
             accounting_component_failure=True,hard_caps_pass=True,accounting=a,
             delivery_bounds=dict(extra_scientific_observations=0,coordinate_reserve=200000,bytes_reserve=20000000,cpu_included_in_admin300=True),
             frozen_sources_unchanged=True,original_freeze=frozen['original_freeze'],cadence_completed=837,cadence_next_due=842,
             readable_eye_text=False,eye_access=False,gate_used=False))
    elif sys.argv[1]=='map_history':
        p=ROOT/'data/research-map.json'; data=load(p)
        summary=(ROOT/'results/marathon47_20261101/MAP_HISTORY.txt').read_text().strip()
        assert not any('Step845 Marathon47' in x['summary'] for x in data['history'])
        data['history'].insert(0,dict(date='2026-11-01',summary=summary))
        p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    elif sys.argv[1]=='check_frozen':
        p=load(BASE/'FROZEN_PINS.json')
        for f,v in p['sources'].items(): assert pin(BASE/f)=={k:v[k] for k in ('bytes','sha256')},f
        assert not (BASE/'generated/main_A').exists() and not (BASE/'generated/main_B').exists()
        print('PASS unchanged original frozen sources; both main directories absent')
    elif sys.argv[1]=='build_map':
        import runpy
        sys.argv=[str(ROOT/'scripts/build_research_map.py')]
        runpy.run_path(sys.argv[0],run_name='__main__')
    else: raise ValueError(sys.argv[1])
    print(utc,flush=True)
if __name__=='__main__': main()
