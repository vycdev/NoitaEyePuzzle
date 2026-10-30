import json,sys,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run604 as m
P=Path(__file__).resolve().parent
rr=m.expand(m.load(P/'ROWS.json'));rng=np.random.default_rng(60412346);result={}
for lang in ('en','fi','pooled'):
 aa={r['trial']:r for r in rr if r['family']=='K0' and (lang=='pooled' or r['language']==lang)};bb={r['trial']:r for r in rr if r['family']=='LF4-TC6' and (lang=='pooled' or r['language']==lang)};ids=sorted(aa);assert set(ids)==set(bb);strata=[[i for i,t in enumerate(ids) if aa[t]['language']==l] for l in ('en','fi')];strata=[x for x in strata if x];ix=np.concatenate([rng.choice(x,size=(2000,len(x)),replace=True) for x in strata],axis=1)
 result[lang]={}
 for family,byid in [('K0',aa),('LF4-TC6',bb)]:
  result[lang][family]={}
  for sel in m.SELECT:
   zs=[byid[t]['selectors'][sel] for t in ids];fs=[byid[t]['selectors']['full'] for t in ids];s=np.array([z['S2'] for z in zs]);ns=np.array([sum(z['n'][:32]) for z in zs]);assert (ns>0).all();rate=s/ns;fullrate=np.array([z['S2']/sum(z['n'][:32]) for z in fs]);delta=rate-fullrate;loss=np.array([f['S2']-z['S2'] for z,f in zip(zs,fs)])
   result[lang][family][sel]={'S2_count_quantiles':m.quant(s.tolist()),'S2_opportunities':sorted(set(ns.tolist())),'S2_rate_quantiles':m.quant(rate.tolist()),'rate_cut_minus_full_quantiles':m.quant(delta.tolist()),'mean_rate_change':float(delta.mean()),'mean_rate_change_block_bootstrap95':m.quant(delta[ix].mean(axis=1).tolist()),'count_loss_quantiles':m.quant(loss.tolist())}
 result[lang]['K0_minus_LF4']={}
 for sel in m.SELECT:
  def rate(z):return z['S2']/sum(z['n'][:32])
  dif=np.array([rate(aa[t]['selectors'][sel])-rate(bb[t]['selectors'][sel]) for t in ids]);result[lang]['K0_minus_LF4'][sel]={'group_difference_quantiles':m.quant(dif.tolist()),'mean':float(dif.mean()),'paired_block_bootstrap95':m.quant(dif[ix].mean(axis=1).tolist())}
m.save(P/'S2_NORMALIZED.json',result)
