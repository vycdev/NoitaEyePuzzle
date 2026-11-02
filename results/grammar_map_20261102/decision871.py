"""One reducer/final-label/report consumer for controls and all real stages."""
from common871 import *
from scipy.stats import binomtest,fisher_exact,beta
import statistics
def event(rs,f):
 k=sum(bool(r[f])for r in rs);n=len(rs)
 return dict(k=k,n=n,rate=k/n if n else 0,exact95=[float(beta.ppf(.025,k,n-k+1))if k else 0,float(beta.ppf(.975,k+1,n-k))if k<n else 1])
def paired(a,b,f):
 assert len(a)==len(b)
 w=sum(bool(x[f])and not y[f]for x,y in zip(a,b));l=sum(bool(y[f])and not x[f]for x,y in zip(a,b))
 return dict(wins=w,losses=l,ties=len(a)-w-l,p=float(binomtest(w,w+l,.5,alternative='greater').pvalue)if w+l else 1.)
def summarize(rs):
 fields=['R','J','M','largest','passages','closures','closures_m','S2','E8','Omega','noncommuting','triangle_agreements','triangle_failures','n5','confinement']
 out=dict(n=len(rs),events={f:event(rs,f)for f in ['MAPX','M12_small','MF','CMm','CMm5','CM5F','LATE4','LATE5']if rs and f in rs[0]},median={},mean={})
 for f in fields:
  vs=[r[f]for r in rs if r.get(f)is not None]
  if vs:out['median'][f]=statistics.median(vs);out['mean'][f]=statistics.mean(vs)
 for f in ['bins','gap_counts']:
  if rs and f in rs[0]:out['mean_'+f]=[statistics.mean(r[f][j]for r in rs)for j in range(len(rs[0][f]))];out['median_'+f]=[statistics.median(r[f][j]for r in rs)for j in range(len(rs[0][f]))]
 if rs:
  out.update(histograms=dict(collections.Counter(canon(r.get('class_histogram',{}))for r in rs)),no_class_bodies=dict(collections.Counter(canon(r.get('bodies_in_no_class',[]))for r in rs)),length_range=[min((r['length_range'][0]for r in rs if r.get('length_range')),default=None),max((r['length_range'][1]for r in rs if r.get('length_range')),default=None)],offsets=sorted({d for r in rs for d in r.get('offsets',[])}))
  vs=[r['Omega']for r in rs if r.get('Omega')is not None]
  if vs:
   target=60/132;mid=(sum(x<target for x in vs)+.5*sum(x==target for x in vs))/len(vs);out['Omega_placement']=dict(midrank=mid,two_sided=2*min(mid,1-mid),target=target)
 return out
def choose(rows):
 assert all(r['half']=='selection'for r in rows),'confirmation used for selection'
 ids=sorted({r['setting']for r in rows});return max(ids,key=lambda a:(sum(r['MAPX']for r in rows if r['setting']==a),sum(r['MF']for r in rows if r['setting']==a),-ids.index(a)))
def row_faults(packets):
 faults=[]
 for p in packets:
  r=p['row']
  if any('eye' in s.lower()for s in r.get('generator_inputs',[])if 'anchor'not in s.lower()):faults.append('EYE_GENERATOR_LEAK')
  if r.get('null_law')is not None and r['null_law']!=r['law']:faults.append('WRONG_NULL_LAW')
 return faults
def verdict(census,machine,selected,state):
 if state.get('failed_control'):return 'FAILED_CONTROL'
 if not state.get('complete',True):return 'INCOMPLETE'
 if not state.get('powered',True):return 'UNPOWERED'
 for law in ['C1','G3L']:
  c=census.get(selected[law],{});mp=c.get('map_part',False)
  if mp and any(v.get('machine_part',False)for a,v in machine.items()if a.startswith(law+'__')):return 'GRAMMAR_JOINS'
 if any(census.get(selected[l],{}).get('map_part',False)for l in ['C1','G3L']):return 'MAP_ONLY'
 laws=[v for k,v in census.items()if k.startswith(('C1_','G3L_'))]
 if laws and all(v.get('NO_TEXT',False)or v['confirmation']['events']['MAPX']['rate']<=.01 for v in laws):return 'GRAMMAR_CANNOT'
 return 'GRAMMAR_MIXED'
def reduce_packets(packets,census,selected,state):
 faults=row_faults(packets);state=dict(state,failed_control=state.get('failed_control',False)or bool(faults));groups={}
 for cell in sorted({p['row']['cell']for p in packets}):
  rs=[p['row']for p in packets if p['row']['cell']==cell];groups[cell]=summarize(rs)
 machine={}
 for law in ['C1','G3L']:
  for m in ['I_ARC','K0P']:
   cell=law+'__'+m;a=sorted([p['row']for p in packets if p['row']['cell']==cell],key=lambda r:r['index']);b=[p['row']for p in packets if p['row']['cell']=='SB3L__'+m];ns=sorted([p['row']for p in packets if p['row']['cell']==cell+'_NULL'],key=lambda r:r['index'])
   if not a or not b:continue
   pairedparents=[r for r in a if r['index']in {n['index']for n in ns}]
   if ns:assert all(n['parent_hash']==p['packet_hash']and n['law']==p['law']for n,p in zip(ns,pairedparents))
   pp={f:paired(pairedparents,ns,f)for f in ['CMm5','LATE5']}if ns else {}
   ratios={f:sum(r[f]for r in a)/len(a)/(sum(r[f]for r in b)/len(b))if sum(r[f]for r in b)else None for f in ['CMm5','LATE5']}
   ok=all(ratios[f]is not None and ratios[f]>=.5 for f in ratios)and pp.get('LATE5',{}).get('p',1)<.002
   machine[cell]=dict(ratios=ratios,null_comparisons=pp,machine_part=ok)
 label=verdict(census,machine,selected,state)
 return dict(label=label,state=state,faults=faults,groups=groups,machine=machine)
def render(z):
 lines=['Label: '+z['label'],'','|Cell|n|CMm5|LATE5|gap2|gap4|','|---|---:|---:|---:|---:|---:|']
 for a,g in z['groups'].items():
  if 'CMm5'not in g['events']:continue
  lines.append(f"|{a}|{g['n']}|{g['events']['CMm5']['k']}|{g['events']['LATE5']['k']}|{g['mean_gap_counts'][0]:.3f}|{g['mean_gap_counts'][2]:.3f}|")
 return '\n'.join(lines)+'\n'
