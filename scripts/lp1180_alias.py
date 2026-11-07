"""Exact affine parameter alias accounting, independent of puzzle measurements."""
from lp1180_model import *
def aliases():
 # F_r(z) ranks the full83residue set by (popcount(z)modr,z).
 # rank_h(x)=F_(1+hmod6)(x+7h+5mod83). Therefore freec absorbs
 # all multiples of6 in k. Since all fourP coprime6, keep k=0..5.
 cfg=config_af();cfg['ranks']=list(range(6));cfg['mechanical_schedules']=len(cfg['periods'])*6*len(cfg['multipliers'])*len(cfg['powers'])*83*math.prod(map(len,cfg['body_offsets']));cfg['mechanical_paid_bits']=math.log2(cfg['mechanical_schedules']);cfg['total_paid_bits']=cfg['mechanical_paid_bits']+cfg['naming_paid_bits'];cfg['first_moment_crossover']=cfg['total_paid_bits']/math.log2(83/27)
 seen={};dup=[]
 for u in range(1,83):
  for e in cfg['powers']:
   bank=tuple(u*pow(a+1,e,83)%83 for a in range(27))
   # Translation normalized ordered source tuple; c then contributes83 distinct orderedmaps.
   shape=tuple((x-bank[0])%83 for x in bank)
   if shape in seen:dup.append([seen[shape],[u,e]])
   else:seen[shape]=[u,e]
 assert not dup
 checks=0
 for P in cfg['periods']:
  for k in range(16):
   kk=k%6
   for c in (0,17,82):
    cc=(c+7*P*(k-kk))%83
    for j in range(P):
     r1=permutation('PROUHET13',(j+P*k)%13,(j+P*k)//13);r2=permutation('PROUHET13',(j+P*kk)%13,(j+P*kk)//13)
     assert all(r1[(x+c)%83]==r2[(x+cc)%83] for x in range(83));checks+=83
 # Family alias audit: canonicalize all83-symbol relabelings for named text over all
 # phase/bodies. Different temporal periods/offsets are NOT declared distinct on faith.
 # Count only the explicit alias quotient; further aliases get no paid-bit credit.
 return dict(model=cfg,status='PASS',raw_tuples=214958080*83,quotient_tuples=cfg['mechanical_schedules'],raw_bits=math.log2(214958080*83)+cfg['naming_paid_bits'],removed_bits=math.log2(16/6),alias='(P,k,u,e,c,o) -> (P,k%6,u,e,(c+7P*(k-k%6))mod83,o). Identical coordinate maps for every sourceletter,body,time, so identical named ciphertextfamilies under the same sigma.',tuple_class_multiplicities='For eachP,u,e,o, canonicalrank0..3 has3 originalk values and ranks4..5 have2, each with the correspondingly shiftedc.',ordered_affine_map_classes=len(seen)*83,source_map_aliases=dup,independent_coordinate_checks=checks,remaining_alias_scope='Count is exact after removing this proved coordinate-identical alias, not an unsupported claim that no arbitrary-S83 family gauges remain. Such gauges are audited separately before final freeze.')
if __name__=='__main__':write(sys.argv[1],aliases())
