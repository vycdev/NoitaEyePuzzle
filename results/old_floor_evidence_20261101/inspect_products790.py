print('790_PRODUCT_INSPECTION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
a=read(D/'ATTRIBUTION.json');print('ATTRIBUTION',a['n'])
for study,arms in PRIMARY.items():
 for arm in arms:
  x=a['groups'][study+'/'+arm+'/all'];print(study,arm,'n/corners',x['n'],x['corners'],'corner med raw/merged/excess/self/repeat',*[x['corners_scalar'][f]['median']for f in ['raw_windows','merged_windows','raw_closures','merged_closures','closure_excess','parallel_self_retrace_closures','nondegenerate_multiplicity_excess']],'oldlose',x['old_corners_lost_by_union_resegmentation'],'alloldlose',x['all_old_joint_lost_by_union_resegmentation'])
for study in PRIMARY:
 c=read(D/('CENSUS_'+study+'.json'))
 for arm in PRIMARY[study]:
  g=c['groups'][study+'/'+arm+'/all'];print('NEWONLY',study,arm,g['new_only_decomposition'],'base5F',g['floor_conditions']['base5F']['n'],g['floor_conditions']['base5F']['old']['k'],g['floor_conditions']['base5F']['merged']['k'])
for name,v in read(D/'NULLS.json').items():
 print('NULL',name,v['n'],'B',v['parent']['events']['base']['k'],v['null']['events']['base']['k'],'floor unconditional',v['parent']['events']['old']['k'],v['null']['events']['old']['k'],v['parent']['events']['merged']['k'],v['null']['events']['merged']['k'],'bands', {k:(x['n'],x['parent_base']['k'],x['null_base']['k'])for k,x in v['S2_band_2x2'].items()})
