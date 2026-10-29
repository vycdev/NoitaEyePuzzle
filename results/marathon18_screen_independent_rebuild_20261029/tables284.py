#!/usr/bin/env python3
"""Rebuild step271 schema from sealed own exports and compare all cells."""
import csv,json,math,statistics
from fractions import Fraction
from pathlib import Path
from pipeline284 import compare,ARMS,REFS,MREF
from compare284 import R,O

TH={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
SC={k:REFS[k] for k in ('flatness','b','bc','T_b','T_bc','EW_b')};MN=('F_early','F_late','log_rate_slope','R_early_over_R_flat')
def dist(xs,eye):
 a=sorted(float('inf') if x=='+inf' else x for x in xs if x is not None);n=len(a)
 if not n:return {'n':0,'missing':len(xs),'inside':False}
 lo=math.ceil(.025*n);hi=math.ceil(.975*n)
 return {'n':n,'missing':len(xs)-n,'infinite':sum(math.isinf(x) for x in a),'median':statistics.median(a),'central95':[a[lo-1],a[hi-1]],'ranks':[lo,hi],'eye':eye,'inside':a[lo-1]<=eye<=a[hi-1]}
def card(a):
 n=len(a);out={'n':n,'scalars':{},'structure':{},'joint':[sum(x['joint'] is True for x in a),sum(x['joint'] is not False for x in a)],'doubles':sum(x['doubles'] for x in a)}
 for k,ref in SC.items():
  xs=sorted(x[k] for x in a);lo=xs[math.ceil(.025*n)-1];hi=xs[math.ceil(.975*n)-1];out['scalars'][k]={'central95':[lo,hi],'central50':[xs[math.ceil(.25*n)-1],xs[math.ceil(.75*n)-1]],'median':xs[math.ceil(.5*n)-1],'eye':ref,'pass':lo<=ref<=hi,'le':sum(x<=ref for x in xs),'ge':sum(x>=ref for x in xs)}
 for k in TH:
  low=sum(x['hits'][k] is True for x in a);high=sum(x['hits'][k] is not False for x in a);need=math.ceil(.1*n);out['structure'][k]={'hits':[low,high],'required':need,'pass':True if low>=need else False if high<need else None}
 out['failed']=[k for k,v in out['scalars'].items() if not v['pass']]+[k for k,v in out['structure'].items() if v['pass'] is False]+(['doubles'] if out['doubles'] else [])
 out['pass']=not out['failed'] and all(z['pass'] is True for z in out['structure'].values());return out

def cell(a):
 n=len(a);c=card(a);s=dist([x['S2'] for x in a],66);e=dist([x['E8'] for x in a],.227);ex=dist([x['E8'] for x in a],15/66);m={k:dist([x[k] for x in a],v) for k,v in zip(MN,MREF)}
 counts={k:sum(x[k] for x in a) for k in ('corner','triple','onset_corner','onset_exact')};bins=[sum(x['bins'][i] for x in a) for i in range(5)];opp=[sum(x['bin_opportunities'][i] for x in a) for i in range(5)];structure=all(x['pass'] is True for x in c['structure'].values()) and c['doubles']==0;joint=c['pass'] and s['inside'];primary=joint and e['inside']
 runs={}
 for label,eyes in [('full',(13,2,1,26/83)),('without_E1_W1',(3,0,0,9/64))]:
  arr=a if label=='full' else [x['dropped'] for x in a];runs[label]={'statistics':{k:dist([x[k] for x in arr],v) for k,v in zip(('Lmax','N4','N8','RF'),eyes)},'run13':sum(x['run13'] for x in arr)}
 return {'n':n,'maximum_run':max(x['Lmax'] for x in a),'counts':counts,'card':c,'S2':s,'E8':e,'E8_exact':ex,'C6':dist([x['C6'] for x in a],32.5091324),'marginals155':m,'structure_pass':structure,'JOINT':joint,'card_v3':joint and ex['inside'],'current_card_primary':primary,'provisional_cohort_v5':primary and all(z['inside'] for z in m.values()),'pooled_counts':bins,'pooled_opportunities':opp,'pooled_rates':[x/y for x,y in zip(bins,opp)],'runs64':runs,'D66':dist([x['D66'] for x in a],.568639415451),'onset_D66':sum(x['onset_corner'] and x['D66']<=7.814727903251179 for x in a)}
def pair(a,base):
 by={x['trial']:x for x in base};ds=[Fraction(*by[x['trial']]['E8_fraction'])-Fraction(*x['E8_fraction']) for x in a];pos=sum(x>0 for x in ds);neg=sum(x<0 for x in ds);n=pos+neg;num=sum(math.comb(n,i) for i in range(pos,n+1));return {'n':len(ds),'positive':pos,'negative':neg,'ties':len(ds)-n,'nonzero':n,'numerator':num,'denominator':2**n,'p':num/2**n,'raw_floor':2.**(-n),'Holm2_floor':min(1,2.**(1-n)),'mean_decrease':float(sum(ds)/len(ds)),'median_decrease':float(statistics.median(ds))}

def screen(rows):
 groups={arm:[x for x in rows if x['id']==arm] for arm in ARMS};cells={}
 for arm,a in groups.items():
  c=cell(a);c['per_language']={lang:cell([x for x in a if x['language']==lang]) for lang in ('en','fi')};cells[arm]=c
 flags={};pairs={}
 for arm in ARMS[1:]:
  c=cells[arm];flags[arm]={'zero_doubles':c['card']['doubles']==0,**{k:v['pass'] is True for k,v in c['card']['structure'].items()},'b':c['card']['scalars']['b']['pass'],'C6':c['C6']['inside'],'S2':c['S2']['inside'],'E8':c['E8']['n']==c['n'] and c['E8']['median']<cells['TB3']['E8']['median']};pairs[arm]=pair(groups[arm],groups['TB3'])
 passed=[a for a in ARMS[1:] if all(flags[a].values())];advanced=sorted(passed,key=lambda a:(-pairs[a]['median_decrease'],ARMS.index(a)))[:2]
 return {'stage':'screen','cells':cells,'flags':flags,'paired_descriptive':pairs,'passed':passed,'advanced':advanced,'verdict':'ADVANCE' if advanced else 'NONE'}
def lag_table(rows):
 d={}
 for a in ARMS:
  z=[x for x in rows if x['id']==a];c=[sum(x['lag_counts'][i] for x in z) for i in range(64)];o=[sum(x['opportunities'][i] for x in z) for i in range(64)];b=[sum(x['bins'][i] for x in z) for i in range(5)];p=[sum(x['bin_opportunities'][i] for x in z) for i in range(5)]
  d[a]={'n':len(z),'counts64':c,'opportunities64':o,'rates64':[x/y if y else None for x,y in zip(c,o)],'bin_counts':b,'bin_opportunities':p,'bin_rates':[x/y if y else None for x,y in zip(b,p)]}
 return d

def csvrow(x):
 a={k:x[k] for k in ('stage','id','trial','language','b','C6','S2','E8','F_early','F_late','log_rate_slope','R_early_over_R_flat','Lmax','run13','onset_corner','passages','extras','max_offsets','closures','noncommuting','triangle_agreements')}
 for i in range(5):a[f'bin{i+1}']=x['bins'][i];a[f'opp{i+1}']=x['bin_opportunities'][i]
 return {k:str(v) for k,v in a.items()}
def run():
 rows=[json.loads(s) for s in (O/'generated/postseal_rebuilt_scores.jsonl').open()];ref=json.loads((R/'SCREEN.json').read_text());our=screen(rows);d=compare(our,ref,'SCREEN')
 reference=json.loads((R/'LAG_PROFILE.json').read_text())['arms'];d.extend(compare(lag_table(rows),reference,'LAG_PROFILE.arms'))
 with (R/'CASES.csv').open() as f:old=list(csv.DictReader(f))
 for a,b in zip(rows,old):
  x=csvrow(a)
  for k in b:
   # Numeric CSV fields compare numerically; retain original literals for identities.
   if k in ('stage','id','language','run13','onset_corner'):d.extend(compare(x[k],b[k],f'CASES/{a["id"]}/{a["trial"]}.{k}'))
   elif b[k] in ('None','+inf','-inf'):d.extend(compare(x[k],b[k],f'CASES/{a["id"]}/{a["trial"]}.{k}'))
   else:
    try:
     l=float(x[k]);r=float(b[k]);d.extend(compare(int(l) if k in ('trial','S2','Lmax','passages','extras','max_offsets','closures','noncommuting','triangle_agreements') or k.startswith(('bin','opp')) else l,int(r) if k in ('trial','S2','Lmax','passages','extras','max_offsets','closures','noncommuting','triangle_agreements') or k.startswith(('bin','opp')) else r,f'CASES/{a["id"]}/{a["trial"]}.{k}'))
    except ValueError:d.append({'path':f'CASES/{a["id"]}/{a["trial"]}.{k}','failure':'unparseable'})
 (O/'generated/SCREEN_rebuilt.json').write_text(json.dumps(our,indent=2,allow_nan=True)+'\n');(O/'generated/LAG_rebuilt.json').write_text(json.dumps(lag_table(rows),indent=2)+'\n');(O/'generated/table_differences.json').write_text(json.dumps(d,indent=2,allow_nan=True)+'\n')
 print('table nonzero differences',len(d),'failures',sum(bool(x.get('failure')) for x in d))
if __name__=='__main__':run()
