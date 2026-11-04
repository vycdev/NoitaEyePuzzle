"""Additional fresh power controls with the exact safe delayed reader of944.

Initial POWER997's generic shared-shuffle controls remain unchanged. These
supplement them with a concrete no-double leading-family member and its actual
public key prior. No Eye packet or historical synthetic answers are accessed.
"""
from rsync997_common import *
from rsync997_laws import root_law,copy_law,burst_report
from rsync997_power import source
from rsync997_leading944 import physical

def freeze():
 write(R/'LEADING_POWER_FREEZE997.json',dict(before_plants=True,source_sha256=sha(ROOT/'scripts/rsync997_legacy_source.py'),encoder_sha256=sha(ROOT/'scripts/rsync997_leading944.py'),original_encoder_sha256=sha(ROOT/'scripts/form944_physical.py'),law_sha256=sha(ROOT/'scripts/rsync997_laws.py'),cohort=64,source_seeds='997060000+i',key_seeds='997095000+i',alphabets='Balanced A27/A30',rules='Even i:T1; odd i:H2, public944 expansion. Six-letter word uniform A, affine naming multiplier1..82/offset0..82; supplied synthetic keys. Delayed3 update, read-bank history sum, S83cycle and swaps contained in bank/complement. No Eye fitting or gate credit.',reason='Original generic sharedS control did not condition S(bank) disjoint bank. This supplement uses the exact944 physical encoder and checks no doubles, keeping prior controls historical.'))
def run():
 assert not(R/'LEADING_POWER997.json').exists(),'NO_POWER_RETRY';rows=[]
 for i in range(64):
  A=27 if i%2==0 else 30;alpha='A'+str(A);src=source(alpha,4980 if A==27 else 11940,997060000+i);rng=random.Random(997095000+i);key=dict(A=A,w=[rng.randrange(A)for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83));rule='T1'if i%2==0 else'H2';ct=physical(src['plaintext'],key,rule)
  doubles=sum(a==b for row in ct for a,b in zip(row,row[1:]));assert doubles==0
  rows.append(dict(index=i,alphabet=A,rule=rule,key=key,source_seed=src['seed'],input_sha256=digest(ct),labels=len(set(flatten(ct))),doubles=doubles,burst=burst_report(ct)['label'],clockless_copy=copy_law(ct,src['pairs'])['label'],progressive_copy=root_law(ct,src['pairs'])['label']))
  if i%8==7:clock('leading_exact944_power_checkpoint',cases=i+1)
 write(R/'LEADING_POWER997.json',dict(rows=rows,summary={n:dict(collections.Counter(z[n]for z in rows))for n in['burst','clockless_copy','progressive_copy','labels']},all_no_doubles=True,supplies_no_recovery_or_gate_credit=True,actual_packet_access=False))
 print(canon(read(R/'LEADING_POWER997.json')['summary']))
if __name__=='__main__':stage('stage1_leading_supplement_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
