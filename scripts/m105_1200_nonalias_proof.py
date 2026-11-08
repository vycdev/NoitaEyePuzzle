"""Full A27 encoder-point non-alias proof, allowing arbitrary old AF keys.

Only public clock/function tables are inspected; no ciphertext inputs are read.
"""
from m105_1200_models import *
def main():
 waveform=[]
 for h in range(13):
  row=[]
  for a in range(27):
   z=(a+1+7*h+5)%83;order=(z.bit_count()%(1+h%6),z)
   x=sum((((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83)<order for y in range(83));assert x==rankperm(h)[a+1];row.append(x)
  waveform.append(row)
 assert all(waveform[j]!=waveform[0]for j in range(1,13))
 rows=[]
 for cfg in designs():
  D=max(cfg['steps']);assert 5<D<13
  sequence={t:waveform[(t+(0 if inactive(cfg,t)else D))%13]for t in range(49)}
  periods={str(p):all(sequence[t]==sequence[t+p]for t in range(1,49-p))for p in cfg['periods']}
  if cfg['reset_interval']:assert not any(periods.values());reason='No old allowed period remains on t1..48 for the fixed-predecessor transition vector.'
  else:assert periods=={'13':True,'17':False,'19':False,'23':False};reason='Only oldP13 could match. Its fixed-predecessor detent must equalD by the sharedBOS0 anchor and uniqueness of the candidate phase0 vector; D>5 is outside both old detent menus.'
  rows.append(dict(name=cfg['name'],witness_period=13,witness_rank=0,witness_multiplier=1,witness_power=1,witness_shift=0,witness_tau='Every class selects its largest allowed detent',D=D,old_allowed_period_tests=periods,not_M13=True,not_M16=True,reason=reason))
 dump('NONALIAS_PROOF1200',dict(status='PASS',rows=rows,complete_current_alphabet=27,arbitrary_full_alphabet_and_glyph_renamings_allowed=True,arbitrary_old_AF_keys_allowed=True,phase0_vector_distinct_from_every_other_phase=True,scope='Separation of encoder FUNCTION families, not disjointness of every single ciphertext set or exclusion of any untested cipher family.',proof='For a fixed predecessor, every old encoder before49 is a vector-valued periodic waveform F(t+d) with period among13/17/19/23 and d in0..2 or0..5; global glyph and alphabet bijections preserve vector equality and periods. Use a legal candidate with every tau selectingD>5, P13,k0,u1,e1,c0. Public-reset candidates have no allowed old period on t1..48, directly ruling out every old key. Remaining candidates have only period13 there. If an old key matched, for any fixed predecessor and every current letter its renamed waveform would satisfy G(j)=F(j+D-d) for every j mod13, because t1..48 covers all phases. Both encoders use memory0 at BOS, hence G(0)=F(0), so F(D-d)=F(0). The literal full27-letter phase vectors verify F(j)!=F(0) for every nonzero j, forcing d=D mod13. Since5<D<13 and0<=d<=5, this is impossible. This argument allows arbitrary old AF waveforms/keys and full alphabet/glyph renamings; it does not assume the same numeric AF parameters.',Eye_bytes_opened=False))
 print('All12 encoder families separated from M1-3/M1-6, including old AF-key gauges',flush=True)
if __name__=='__main__':main()
