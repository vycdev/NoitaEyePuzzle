from study747 import *
import numpy as np
def build(rows,resample_plan):
 ts=sorted({r['trial'] for r in rows});at={t:i for i,t in enumerate(ts)};by=collections.defaultdict(dict)
 for r in rows:by[r['id']][r['trial']]=r
 langs=np.array([next(r['language'] for r in rows if r['trial']==t) for t in ts]);out={}
 for arm,rr in by.items():
  first=next(iter(rr.values()));zero=f"{first['placement']}_s0__{first['machine']}";k0='PROPORTIONAL_s0__K0'
  for lang in ('all','en','fi'):
   v=[r for r in rr.values() if lang=='all' or r['language']==lang];n=len(v);key=arm+'/'+lang
   keep=np.ones(len(ts),bool) if lang=='all' else langs==lang
   def interval(values,median=True):
    arr=np.array(values,dtype=float);sample=arr[resample_plan].copy();sample[~keep[resample_plan]]=np.nan
    draws=np.nanmedian(sample,axis=1) if median else np.nanmean(sample,axis=1)
    return [float(np.nanquantile(draws,.025)),float(np.nanquantile(draws,.975))]
   stats={}
   fields=['S2','E8','R','J','M','mean_class','classes_above5','share_E1W1','share_E4E5']+['bin'+str(k) for k in range(5)]
   for f in fields:
    def get(r):
     if f=='mean_class':return r['R']/r['J'] if r['J'] else np.nan
     if f=='classes_above5':return sum(s>5 for s in r['component_sizes'])
     if f.startswith('bin'):return r['occupancy'][int(f[-1])]
     return r[f] if r[f] is not None else np.nan
    a=[get(rr[t]) for t in ts];vals=[get(r) for r in v];stats[f]=dict(median=qs([x for x in vals if math.isfinite(x)])['median'],whole_block95=interval(a))
   paired={}
   for f in ('R','J','M'):
    d=[rr[t][f]-by[zero][t][f] for t in ts];paired[f]=dict(**delta(v,[r for r in by[zero].values() if lang=='all' or r['language']==lang],f),whole_block95=interval(d))
   jdiff=[rr[t]['J']-by[k0][t]['J'] for t in ts]
   floors={}
   for f,threshold in FLOORS.items():
    k=sum(r[f]>=threshold and (f!='closures' or r['closure_status']!='UNKNOWN') and (f!='triangle_agreements' or not r['triangle_failures']) for r in v)
    floors[f]=dict(count=k,n=n,rate=k/n,exact95=cp(k,n),values=qs([r[f] for r in v]))
   kr=sum(r['runs13']>0 for r in v)
   out[key]=dict(n=n,stats=stats,paired_recovery_vs_s0=paired,floors=floors,runs13=dict(count=kr,n=n,exact95=cp(kr,n)),J_over111=dict(median=stats['J']['median']/111,whole_block95=[x/111 for x in stats['J']['whole_block95']]),paired_J_vs_K0_s0=dict(**delta(v,[r for r in by[k0].values() if lang=='all' or r['language']==lang],'J'),whole_block95=interval(jdiff)))
 return dict(status='LATE_DESCRIPTIVE',draws=2000,seed=747091000,unit='same whole-block language/book stratified draw plan as frozen SCREEN bootstrap; all descriptive',groups=out)
if __name__=='__main__':
 clock('late_descriptive_details_before');rows=list(stream(G/'screen/rows.jsonl'));plan=np.load(G/'SCREEN_TABLES_BOOTSTRAP_plan.npy');z=build(rows,plan);save('SCREEN_DETAILS.json',z)
 dest=G/'details_empty_rebuild';dest.mkdir(exist_ok=False);zz=build(json.loads(json.dumps(rows)),np.array(plan));save('SCREEN_DETAILS.json',zz,dest);assert objsha(z)==objsha(load(dest/'SCREEN_DETAILS.json'))
 save('SCREEN_DETAILS_REBUILD.json',dict(status='PASS',all_tables_and2000_whole_block_median_resamples_identical=True,canonical_JSON=True,empty_directory=str(dest.relative_to(ROOT))))
 x=load(P/'CONTROL_CHECKLIST.json');x['late_descriptive']+=['SCREEN_DETAILS.json: per-language whole-block intervals, paired recovery, floor and13-run exact intervals, component-shape intervals'];save('CONTROL_CHECKLIST.json',x);clock('late_descriptive_details_checkpoint')
