"""Independent replay of positive and infinite final plant certificates."""
from cr1257_sat import *
from cr1257_exact import canonical,abelian_propagate,extends,commuting

def run():
 clock('plant_validation_before');rows=read(G/'pilot_rows.json');assert len(rows)==240;ws,c=geometry();positive=0;infinite=0;matches=0;late_H=0;seen=set()
 for row in rows:
  tag,lang,case,kind,noise=[row[k]for k in ('tag','lang','case','kind','noise')];stem=f'{tag}_{lang}_{case}_{kind}_{noise}';packet=read(G/f'packet_{stem}.json');inst=Instance(packet['ciphertext'],ws[:18 if tag=='S3'else 29],c[tag]['background'])
  pre=row.get('pair_prepass',{})
  for flags in [[w]for w in pre.get('forced_windows',[])]+pre.get('matching',[]):
   cl=closed_maps(inst.ct,[w for w in inst.ws if w['id']in flags],inst.base);assert not cl['survives']or squares(cl['classes'])['failed'];matches+=1
  for drops in (True,False):
   fit=read(G/f'fit_{stem}_{drops}.json');ext=fit.get('extensions',{})
   if fit.get('infinite'):
    assert kind=='free';key=stem
    if key not in seen:
     cl=closed_maps(inst.ct,[],inst.base);assert not cl['survives']or squares(cl['classes'])['failed']or abelian_propagate(canonical(cl['classes']),83)['status']=='INFEASIBLE';seen.add(key);infinite+=1
    continue
   if fit['status']=='EXACT':assert fit['lower']==fit['upper']==fit['cost']
   if ext.get('b',{}).get('status')=='FEASIBLE'or ext.get('c',{}).get('status')=='FEASIBLE':
    cl=closed_maps(inst.ct,inst.runs(fit['removed']),inst.base);assert cl['survives'];fs=canonical(cl['classes'])
    if ext['b']['status']=='FEASIBLE':assert extends(ext['b']['permutations'],fs,83)and commuting(ext['b']['permutations']);positive+=1
    if ext['c']['status']=='FEASIBLE':
     ps=[power(ext['c']['H'],e)for e in ext['c']['exponents']];assert extends(ps,fs,83)and commuting(ps)
     if ext['b']['status']!='FEASIBLE':late_H+=1
 dump('PLANT_VALIDATION',dict(packets=len(rows),independent_positive_commuting_extensions=positive,independent_infinite_background_packets=infinite,independent_forced_window_or_disjoint_pair_certificates=matches,late_H_also_certifies_b=late_H,all_passed=True));clock('plant_validation_complete',positive=positive,infinite=infinite,pair_certificates=matches)
if __name__=='__main__':run()
