"""Independent receipt verifier: physical card locations and direct certificates.

Does not import the criterion or finalizer.
"""
print('794_VALIDATOR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
from observer794 import observe

def validate(x,row,rendered):
    R=x['read'];W=x['WF']+x['WN'];WS=set(W)
    assert row['id']==str(rendered['id'])==x['id']
    assert len(row['letters'])==len(R)
    for a,v in enumerate(row['letters']):
        assert v['letter']==a and v['target']==R[a]
        t=x['S'].index(R[a])
        assert t==v['preimage']
        if v['possible']:
            assert len(v['tape'])==8
            for p,q in v['tape']:
                assert p!=q and p in WS and q in WS
                # Both region branches have nonzero probability, never self.
                assert (p in x['WF']) != (p in x['WN'])
                assert (q in x['WF']) != (q in x['WN'])
            phys=observe(x['S'],v['tape'])
            assert v['action']==phys['action']
            assert v['inverse']==phys['inverse']
            assert all(phys['action'][p]!=R[a] for p in R)
            assert phys['inverse'][R[a]] not in R
            assert phys['inverse'][R[a]]==v['escape_site']
        else:
            assert v['tape'] is None
            why=v['certificate']
            if why=='EMPTY_PAIR_LANGUAGE':assert len(W)<2
            elif why=='FIXED_READ_PREIMAGE':assert t in R and t not in WS
            elif why=='NO_SUPPORTED_ESCAPE_SITE':assert t in R and not WS-set(R)
            elif why=='EIGHT_STEP_EVEN_PARITY':assert len(W)==2 and t in R and t in WS
            else:raise AssertionError('unrecognized obstruction')
    assert row['proposal_language_possible']==all(v['possible'] for v in row['letters'])
    for k in ('proposal_language_possible','seeded_generator_verdict',
              'acceptance_probability','cap_success_probability'):
        assert row[k]==rendered[k]
    assert rendered['seeded_generator_verdict']=='NOT_DECIDED'
    assert rendered['acceptance_probability']=='NOT_MEASURED'
    assert rendered['cap_success_probability']=='NOT_MEASURED'
    assert not rendered['cap_is_impossibility_proof']
    assert not rendered['existence_is_likelihood']
    for k in ('family_points','actual_key_bits','recovery_credit'):assert rendered[k]==0
    return True
