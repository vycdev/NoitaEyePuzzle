"""Independent A30 model conformance before its fresh opening-crib gate."""
from tc1177_common import *
from tc1177_named30 import solve_once,physical,known
from tc1177_decoder import independent_encrypt
from tc1177_controls import key,naming

def main():
 rows=[]
 import ctypes
 from tc1177_reference import boolean_gate
 lib=ctypes.CDLL(str(G/'engine.dylib'));lib.tc1177_map.argtypes=[ctypes.c_int]*3;lib.tc1177_map.restype=ctypes.c_int
 for k0,w,a in itertools.product(range(64),range(83),range(30)):assert lib.tc1177_map(a,k0,w)==(boolean_gate(pow(a+1,5,83),k0)+w)%83
 rows.append(dict(test='A30_complete_independent_phase_census',values=64*83*30,status='PASS'))
 rng=random.Random(1177220000);k=key(1177220001);s=naming(1177220002);pt=[[rng.randrange(30)for _ in range(n)]for n in L];ct=independent_encrypt(pt,k,s,30);assert physical('TOFFOLI19',k,s,pt)==ct
 from tc1177_prefilter30 import Prefilter
 crib=[[a if t<12 else None for t,a in enumerate(body)]for body in pt];pre=Prefilter(ct).run(crib);assert pre['status']=='PASS';rows.append(dict(test='A30prefilter_true_full_witness',status=pre['status']))
 z=known('TOFFOLI19',ct,s,supplied=k,seconds=290);assert z['status']=='SAT'and z['plaintext']==pt;rows.append(dict(test='K30',status=z['status'],correct=1027,exact_reencryption=True));write(G/'outputs/K30.json',z);write(G/'inputs/K30.json',dict(ct=ct))
 for i in range(2):
  bad=[r[:]for r in ct];t=i;images={independent_encrypt([[a]*(t+1)],k,s,30)[0][t]for a in range(30)};bad[0][t]=next(g for g in range(83)if g not in images);zz=solve_once('TOFFOLI19',bad,None,290,supplied_sigma=s,supplied_key=k);assert zz['status']=='UNSAT';rows.append(dict(test=f'outside_full_A30_image_{i}',status=zz['status'],independent_premise='enumerated all30source letters at fixed key and naming'))
 write(R/'CONTROLS30_1177.json',dict(status='PASS',ABC='abcdefghijklmnopqrstuvwxyzåäö ',rows=rows,gate_source='Fresh English public-book four-character joins in A30; this supplies no Finnish source-prior power claim.'))
if __name__=='__main__':main()
