"""Independent A30 model conformance before its fresh opening-crib gate."""
from tc1177_common import *
from tc1177_named30 import solve_once,physical
from tc1177_decoder import independent_encrypt
from tc1177_controls import key,naming

def main():
 rows=[];rng=random.Random(1177220000);k=key(1177220001);s=naming(1177220002);pt=[[rng.randrange(30)for _ in range(n)]for n in L];ct=independent_encrypt(pt,k,s,30);assert physical('TOFFOLI19',k,s,pt)==ct
 z=solve_once('TOFFOLI19',ct,None,290,supplied_sigma=s,supplied_key=k);assert z['status']=='SAT'and z['plaintext']==pt;rows.append(dict(test='K30',status=z['status'],correct=1027,exact_reencryption=True));write(G/'outputs/K30.json',z);write(G/'inputs/K30.json',dict(ct=ct))
 for i in range(2):
  bad=[r[:]for r in ct];t=i;images={independent_encrypt([[a]*(t+1)],k,s,30)[0][t]for a in range(30)};bad[0][t]=next(g for g in range(83)if g not in images);zz=solve_once('TOFFOLI19',bad,None,290,supplied_sigma=s,supplied_key=k);assert zz['status']=='UNSAT';rows.append(dict(test=f'outside_full_A30_image_{i}',status=zz['status'],independent_premise='enumerated all30source letters at fixed key and naming'))
 write(R/'CONTROLS30_1177.json',dict(status='PASS',ABC='abcdefghijklmnopqrstuvwxyzåäö ',rows=rows,gate_source='Fresh English public-book four-character joins in A30; this supplies no Finnish source-prior power claim.'))
if __name__=='__main__':main()
