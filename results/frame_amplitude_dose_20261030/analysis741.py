"""Pinned complete nine-body739 scorer plus task741 pre-close anatomy."""
from common741 import *
import analysis739 as A
A.ARMS=ARMS;A.ORDER=ORDER
from analysis739 import *
oldscore=A.score

def score(p):
 r=oldscore(p);r['preclose_categories']=p['anatomy']['categories'];r['delimiter_share']=p['anatomy']['share'];r['precloseS2']=sum(r['preclose_categories']['neither_closed'][:32]);r['postclose_mergedS2']=sum(r['preclose_categories']['both_closed_merged'][:32]);assert r['lag_counts']==[sum(r['preclose_categories'][c][i] for c in r['preclose_categories']) for i in range(64)];return r

def compact_table(rs,arms):
 out=['|Arm|n|S2|E8|J|Omega|Corners (exact95%)|E (exact95%)|','|---|---:|---:|---:|---:|---:|---|---|']
 for a in arms:
  v=[r for r in rs if r['id']==a];n=len(v)
  if not v:continue
  med=lambda k:statistics.median(r[k] for r in v if r[k] is not None);co=sum(r['group_corner'] for r in v);e=sum(r['E'] for r in v)
  out.append('|'+ '|'.join(map(str,[a,n,med('S2'),med('E8'),med('J'),med('Omega'),str(co)+' '+str(cp(co,n)),str(e)+' '+str(cp(e,n))]))+'|')
 return '\n'.join(out)+'\n'

def details(rs):
 z=aggregate(rs)
 for scope in z:
  for a,x in z[scope].items():
   v=[r for r in rs if r['id']==a and (scope=='all' or r['language']==scope)];tot=sum(r['S2'] for r in v)
   x['ordinary_medians']={k:statistics.median(r[k] for r in v if r[k] is not None) if any(r[k] is not None for r in v) else None for k in ('S2','E8','J','Omega','gap_total','occupancy_1_4','occupancy_5_8')};x['Eye_bin_ratios']={b:x['occupancy_pooled'][b]/e for b,e in zip(T.BINS,EYE)};x['preclose']={c:dict(countS2=sum(sum(r['preclose_categories'][c][:32]) for r in v),shareS2=sum(sum(r['preclose_categories'][c][:32]) for r in v)/tot if tot else None,bins=[sum(sum(r['preclose_categories'][c][lo:hi]) for r in v) for lo,hi in BINS]) for c in v[0]['preclose_categories']};x['delimiter_source_share']=qs([r['delimiter_share'] for r in v])
 return z

def curve(screen):
 band=[r for r in screen if 45<=r['medianS2']<=95]
 if any(r['passer'] and r['medianE8']<=.30 and r['occupancy5_8']>r['occupancy1_4'] for r in screen):return 'SHAPE_HOLDS_AT_BAND'
 return 'TRADE_HOLDS' if band else 'NO_BAND_ARM'

def render_details(z):
 out=['|Scope|Arm|O+V|Five pooled occupancy ratios to Eye|13-run groups / runs|H|Pre-close / post-close merged / rest S2 share|Exact mask|','|---|---|---:|---|---|---|---|---|']
 for scope in ('all','en','fi'):
  for a in ORDER:
   if a not in z[scope]:continue
   x=z[scope][a];p=x['preclose'];pre=p['neither_closed']['shareS2'];mer=p['both_closed_merged']['shareS2'];out.append('|'+ '|'.join(map(str,[scope,a,x['ordinary_medians']['gap_total'],' / '.join(f'{v:.5f}' for v in x['Eye_bin_ratios'].values()),str(x['run13']['count'])+' / '+str(x['run13_total']),x['H'],f'{pre} / {mer} / {1-pre-mer if pre is not None else None}',x['exact_mask']['count']]))+'|')
 return '\n'.join(out)+'\n'

def bundle(rs,arms,base=D,prefix='',status=None,kills=None,instrument=False,filter_only=False):
 z,v=write_tables(rs,arms,base,prefix,status,kills,instrument)
 if filter_only:
  v=dict(status='FILTER_ONLY',placement_inference=False,arms=arms);save(prefix+'VERDICT.json',v,base);(base/(prefix+'VERDICT.md')).write_text('Screen filter only; no placement or scientific primary verdict.\n')
 return z,v
