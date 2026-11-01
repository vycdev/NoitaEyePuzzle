print('STEP837_HISTORY_FIRST_STATEMENT',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from route import canonical

# EXACT compact allowlist; no historical code/bulk is opened.
def main():
    for name in ('main_A','rebuild_B'):
        assert (ROOT/'generated'/name/'SEAL.json').exists()
    old=ROOT.parent/'eof_encoder_boundary_contract_20261101'
    historic={name:json.loads((old/name).read_bytes()) for name in
              ('PRECHECK.json','FINAL_VERDICT.json','CONTROLS.json','PILOT_COMPARE.json','MAIN_COMPARE.json','RUNTIME.json')}
    own=json.loads((ROOT/'generated/main_A/CONSUMER.json').read_bytes())
    pre=historic['PRECHECK.json']; verdict=historic['FINAL_VERDICT.json']
    target=dict(rows=238,pairs=4386,blocks=165750)
    owncounts={k:sum(s[k] for s in own['summary'].values()) for k in target}
    comparisons=dict(domain_matches=owncounts==target,
                     prior_per_law_words=pre['per_law_catalogue']['words']==119,
                     prior_per_law_pairs=pre['per_law_catalogue']['pairs']==2193,
                     prior_per_law_blocks=pre['per_law_catalogue']['blocks']==82875,
                     prior_block_labels=pre['per_law_catalogue']['block_labels']==34831,
                     prior_status_preserved=verdict['overall_requested_audit']=='QUALIFIED_PARTIAL',
                     prior_fault_gap_preserved=verdict['cold_full_corpus_pilot_fault_injections']=='NOT_RUN')
    report=dict(comparisons=comparisons,own_per_law=own['summary'],
                old_binding_verdict=verdict,old_other_compact_receipts={k:v for k,v in historic.items() if k not in ('PRECHECK.json','FINAL_VERDICT.json')},
                old_bytes_not_compared='independent schema differs; exact scalar/domain comparison only; historical pilot/main byte equality retained as reported',
                no_retrospective_repair=True,mini_control_credit_preserved=True,step710='FAILED_CONTROL preserved',
                no_historical_executable_or_bulk=True)
    (ROOT/'HISTORICAL_COMPARISON.json').write_bytes(canonical(report))
    assert all(comparisons.values())
if __name__=='__main__': main()
