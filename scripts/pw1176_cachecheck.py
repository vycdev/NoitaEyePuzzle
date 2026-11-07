"""Verify the bounded public-table cache before the final decoder freeze."""
from pw1176_packets import *
def main():
 clock('stage2_cachecheck_start');cfg=read(R/'W_MODEL1176.json');base=cfg['base'];history=read(R/'W_DEVELOPMENT1176.json')['history'];p=history[-1]['packet'];cp=G/'outputs/w_controls_cachecheck.json';m=child('scripts/pw1176_controls.py',['full',cp],300,'w_controls_cachecheck');assert m['reason']=='EXIT';write(R/'W_CONTROLS_CACHED1176.json',read(cp));a=read(ROOT/p['answer']['path']);probes=[]
 for rung in ('NH24','R'):
  rr=call(dict(name=base,config=cfg,ct=a['ciphertext'],crib=crib_for(rung,a)),300,f'w_cachecheck_{rung}',True);rr['grade']=grade_row(rr,p,True);previous=next(x['result'] for x in history[-1]['probes'] if x['rung']==rung);oo=read(ROOT/previous['output']['path']);nn=read(ROOT/rr['output']['path']);assert all(oo[k]==nn[k] for k in ('status','key','sigma','plaintext'));probes.append(dict(rung=rung,result=rr,identical_selected_key_and_text=True))
 prior=G/'pw1176_wide_before_cache.py'
 write(R/'CACHE_CHANGE1176.json',dict(before=pin(prior) if prior.exists() else None,after=pin(ROOT/'scripts/pw1176_wide.py'),change='Bounded deterministic public-table cache only, before final DECODER_FREEZE1176; model, key order, matching order and selected key/text unchanged. A regeneration using cached code from outset has no uncached snapshot.',controls=pin(R/'W_CONTROLS_CACHED1176.json'),probes=probes,initial_random_calls='Historical development and first4 random calls loaded uncached code; later calls used exact cached public phase tables. Final cached decoder independently controlled and exposed probes repeated before final freeze.'))
 clock('stage2_cachecheck_complete');checkpoint('stage2 deterministic cache controls before final decoder freeze')
if __name__=='__main__':main()
