"""Final synthetic-only wrapper checks, run serially after gate pricing."""
from clrt992_common import *
from clrt992_nulls import null904
from clrt992_recount import serialized

def main():
    assert read(R/'GATE_RESULT992.json')['passed']
    checkpoint('stage2_synthetic_preflight')
    # Inject an actual input-domain fault and compare the resulting solver set
    # against the already certified full-domain tiny oracle result.
    n,a,domains,q,cipher,crib=serialized(G/'tiny00.in')
    baseline=[json.loads(s) for s in (G/'tiny00.jsonl').read_text().splitlines()][:-1]
    value=baseline[0]['keyword'][0]
    domains[0]=[v for v in domains[0] if v!=value]
    wrong,s=solve('fault_dropped_keyword',cipher,crib,n,a,domains,q,cap=30,enum=1)
    assert s['status'] in ['EMPTY','EXHAUSTIVE']
    assert keyset(wrong)!=keyset(baseline)
    # Test the unchanged parent-null wrapper on a synthetic full-size packet.
    # No Eye values are used, and no new null seed is tried after observing it.
    parent=read(S981/'inputs/whole0.json')['ciphertext']
    null,cert=null904(parent,992290000)
    write(G/'preflight_null992.json',dict(ciphertext=null))
    write(R/'PREFLIGHT992.json',dict(passed=True,actual_dropped_keyword_fault_caught=True,baseline_keys=len(baseline),faulty_keys=len(wrong),call=s,synthetic_null_certificate=cert,eye_values_read=False))
    checkpoint('stage2_preflight_complete')

if __name__=='__main__':main()
