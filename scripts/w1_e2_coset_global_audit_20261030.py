"""Independent inverse face-location replay of the synthetic K0 pilot."""
import importlib.util,json,os,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
    s=module('step483',ROOT/'scripts/w1_e2_coset_global_completion_20261030.py')
    assert (s.OUT/'PILOT.json').exists(),'wait until the single solver worker finishes'
    s.clock('audit before independent physical replay')
    audit=s.GEN/'AUDIT_K0.json'
    subprocess.run(['node','--v8-pool-size=1',str(ROOT/'scripts/w1_e2_coset_global_generators_20261030.cjs'),'k0','483000100','32',str(audit)],
      env={**os.environ,'NOITA483_AUDIT':'1','UV_THREADPOOL_SIZE':'1','TMPDIR':str(s.GEN)},check=True)
    physical=module('physical419',ROOT/'results/wf_corner_confirmation_v3_20261030/physical419.py')
    original=json.loads((s.GEN/'PILOT_INPUT.json').read_text());baseline=[p for p in original if p['arm']=='K0']
    replay=json.loads(audit.read_text());chars=0
    for got,want in zip(replay,baseline):
        q=got.pop('physical_audit');assert got==want
        chars+=physical.verify(q)
    assert len(replay)==len(baseline)==32
    positives=0
    for want in original:
        if want['arm'] in ('POS83','POSGEN'):
            got=s.positive(want['seed'],want['arm'])
            assert json.loads(json.dumps(got))==want
            positives+=1
    closure={}
    for packet in original:
        ms=s.normalize_maps(packet);inv0={z:x for x,z in ms[0].items()}
        valid=all(ms[1].get(x) in inv0 and ms[2].get(inv0[ms[1][x]])==z for x,z in ms[3].items())
        out=closure.setdefault(packet['arm'],{'cases':0,'necessary_core_closure':0})
        out['cases']+=1;out['necessary_core_closure']+=int(valid)
    assert all(closure[k]['necessary_core_closure']==32 for k in ('K0','POS83','POSGEN'))
    fixture=[{}, {0:0,1:1}, {0:1,2:2}, {}]
    local=s.finite_module().checked(fixture,3)
    packed=s.cycle_packed(fixture,3,10);direct=s.cycle_direct(fixture,3,10);general=s.general_direct(fixture,3,10)
    assert not local['cycle_reject'] and packed['status']==direct['status']=='UNSAT' and general['status']=='SAT'
    assert s.finalizer(target={'G83':packed['status'],'GEN':general['status']})=='EYE_REFUTED_G83'
    strict={'N':3,'maps':fixture,'all_components_admit_3':True,'packed':'UNSAT','independent_direct':'UNSAT','GEN':'SAT','GEN_witness_verified':True,
      'timing':'post-pilot supplementary audit; no pilot regrading or target release'}
    s.save('INDEPENDENT_AUDIT.json',{'K0_byte_equal_packet_replays':32,'inverse_face_location_physical_characters':chars,
      'raw_action_tapes_reconstructed':True,'positive_exact_regenerations':positives,'solver_results_regraded':False,
      'post_pilot_geometric_core_closure_audit':closure,
      'strict_global_obstruction_fixture':strict,
      'audit_sha256':s.sha(audit),'physical_code_sha256':s.sha(ROOT/'results/wf_corner_confirmation_v3_20261030/physical419.py')})
    s.clock('independent replay checkpoint')
    print(json.dumps({'K0_replays':32,'characters':chars,'positive_replays':positives}))
if __name__=='__main__':main()
