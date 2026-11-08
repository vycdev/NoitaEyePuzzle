"""Instrumented replay of exposed frozen1204 inputs; no gate credit."""
from pfx1209_common import *
from pfx1209_engine import calls
from pfx1209_models import draw,encode,replay,valid
def main():
 clock('stage1_start');rows=[]
 for rung in ('R','C12'):
  entries=[]
  for lang in ('EN','FI'):
   spec=read(ROOT/f'generated/m106_1204/inputs/pilot_PFXCOUNT7_{rung}_{lang}_export.json');entries.append((f'profile_{rung}_{lang}',spec,300))
  outs=[read(G/f'outputs/{e[0]}.json')for e in entries]if all((R/f'SEAL_{e[0]}.json').exists()for e in entries)else calls(entries,'profile_'+rung,'baseline')
  for lang,o in zip(('EN','FI'),outs):
   p=o.get('profile',{});t=o['seconds'];spec=entries[0 if lang=='EN'else 1][1]
   if o['status']=='SAT':valid(o,spec['config'],spec['ct']);certified=sum(map(len,o['plaintext']))
   else:
    # Independent one-cell witness: the free naming permutation can always
    # send one chosen physical BOS site to the observed glyph.
    cfg=spec['config'];k,sig=draw(1209000100,cfg);a=spec.get('crib',[[0]])[0][0];pt=[[a]];old=encode(cfg,k,sig,pt)[0][0];new=spec['ct'][0][0];i,j=sig.index(old),sig.index(new);sig[i],sig[j]=sig[j],sig[i];assert replay(cfg,k,sig,pt)==[[new]];certified=1
   rows.append(dict(rung=rung,language=lang,status=o['status'],seconds=t,global_settings=o.get('global_settings'),tuples_per_second=o.get('global_settings',0)/t,branches=o.get('branches'),certified_depth=certified,profile=p,propagate_share=p.get('propagate_seconds',0)/t,frontier_before24_share=p.get('before24_seconds',0)/t))
  dump('PROFILE1209',dict(utc=utc(),rows=rows,exposed_descriptive_only=True,depth_note='deepest_visited counts chronological DFS assignments; a cap is not an exhaustive certified horizon. A certified depth requires an exported physical prefix witness.',timing_note='propagate includes its Hall calls; Hall is separately nested. before24/after24 attributes propagation to the chronological frontier body cell, not all future arc positions.'))
 r=[x for x in rows if x['rung']=='R'];dominant='DFA propagation'if all(x['propagate_share']>=.6 for x in r)else'no category reaches60%on both R inputs'
 data=read(R/'PROFILE1209.json');data.update(dominant=dominant,candidate='Frozen-state suffix necessary domains before chronological DFS; preserve exact full DFA fallback.');dump('PROFILE1209',data)
 clock('stage1_complete');checkpoint('stage1 exposed R and C12 wall profiles')
if __name__=='__main__':main()
