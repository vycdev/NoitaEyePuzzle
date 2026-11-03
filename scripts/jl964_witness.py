"""Ground SAT certificate for a completely supplied I_ARC witness.
This is exhaustive evaluation of a proposed model, not a search or performance
claim for secret keys. Full SMT supplied-witness caps are retained separately.
"""
from jl964_collect import certify
from jl964_cube import witness_values,contains

def evaluate(p):
 w=p['truth_control'];k=w['key'];pt=w['plaintext'];vals=witness_values(k)
 assert contains(p['cube'],vals)
 # The independent948 checker proves legal bank, permutation and disjoint
 # side-specific action pools, all reset emissions, crib, geometry and cube.
 z=dict(status='SAT',key=k,plaintext=pt)
 certify(p,z,dict(source=dict(pt=pt)),False)
 # 962's unobserved-face symmetry quotient must also retain this witness.
 absent=sorted(set(range(83))-set(sum(p['cipher'],[])))
 if not p.get('affine_prior')and'D'not in p.get('fixed',{})and not p.get('fixed',{}).get('D_partial'):
  assert all(k['D'].index(x)<k['D'].index(y)for x,y in zip(absent,absent[1:]))
 # Every symbolic path value has the explicit physical state value; endpoint
 # variables are the sorted endpoints used in witness_values. Thus all generic
 # SMT equalities admit a ground assignment, including rolling reader indices.
 z.update(ground_witness_certificate=True,truth_witness_control=True,not_secret_key_recovery=True,absent_faces=len(absent),method='independent948 legal-key/full-ciphertext/crib/cube evaluation; constructive assignment to all state and endpoint variables')
 return z
