"""Synthetic-only independent replay; no target or historical output writes."""
import os,sys
sys.dont_write_bytecode=True
import importlib.util,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
    s=module('step510',ROOT/'scripts/w1_e2_coset_packed_gen_decision_20261030.py');s.check_frozen();s.clock('synthetic audit start')
    physical=module('physical419',ROOT/'results/wf_corner_confirmation_v3_20261030/physical419.py')
    original=json.loads((s.GEN/'PILOT_INPUT.json').read_text());main_packets=json.loads((s.GEN/'MAIN_INPUT.json').read_text())
    jobs=[('PILOT',510000000,32,3),('MAIN_SAMPLE',510100000,2,3),('SENSITIVITY_SAMPLE',510200000,2,2)]
    chars=0;replays=0
    for name,seed,count,level in jobs:
        dst=s.GEN/('AUDIT_'+name+'.json')
        subprocess.run(['node','--v8-pool-size=1',str(ROOT/'scripts/w1_e2_coset_packed_generators_20261030.cjs'),str(seed),str(count),str(level),str(dst)],
          check=True,env={**os.environ,'NOITA483_AUDIT':'1','UV_THREADPOOL_SIZE':'1','TMPDIR':str(s.GEN)})
        for got in json.loads(dst.read_text()):
            q=got.pop('physical_audit');want=next(p for p in original+main_packets if p['seed']==got['seed'])
            got['arm']=want['arm'];assert got==want
            chars+=physical.verify(q);replays+=1
    positives=0
    for want in original:
        if want['arm'] in ('POS83','POSGEN'):
            got=s.b.positive(want['seed'],want['arm']);assert json.loads(json.dumps(got))==want;positives+=1
    # Fresh direct GEN cross-check, with UNKNOWN explicitly retained.
    comparisons=[]
    pilot_rows=[json.loads(l) for l in (s.GEN/'PILOT_ROWS.jsonl').read_text().splitlines()]
    for p,w in zip(original,pilot_rows):
        ms=s.b.normalize_maps(p);d=s.b.general_direct(ms,83,.1)
        if d['status']=='SAT':s.b.verify(ms,83,*d['witness'])
        if d['status']!='UNKNOWN':assert d['status']==w['GEN']
        comparisons.append({'arm':p['arm'],'seed':p['seed'],'direct':d['status'],'packed':w['GEN'],'seconds':d['seconds']})
    (s.GEN/'DIRECT_FRESH_COMPARISONS.json').write_text(json.dumps(comparisons)+'\n')
    s.save('INDEPENDENT_AUDIT.json',{'passed':True,'K0_exact_packet_replays':replays,'physical_characters':chars,
      'raw_eight_swap_action_tapes_rebuilt':True,'positive_exact_regenerations':positives,
      'direct_fresh':{arm:{st:sum(r['arm']==arm and r['direct']==st for r in comparisons) for st in ('SAT','UNSAT','UNKNOWN')} for arm in ('K0','POS83','POSGEN')},
      'fresh_direct_cap_seconds':.1,'all_finished_direct_agree':True,'target_access':False,
      'physical_code_sha256':s.sha(ROOT/'results/wf_corner_confirmation_v3_20261030/physical419.py')})
    s.clock('synthetic audit checkpoint');print(json.dumps(s.read('INDEPENDENT_AUDIT.json')),flush=True)
if __name__=='__main__':main()
