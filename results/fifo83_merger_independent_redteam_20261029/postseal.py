#!/usr/bin/env python3
"""Post-seal timing supplement; cannot repair the pre-main rehearsal chronology."""
import sys
sys.dont_write_bytecode=True
import audit,collections,json
p=audit.P; rows=audit.load(audit.G/'main_physical.jsonl.gz'); out={}
for r in rows:
 phase,li,g,k,reg,model=r['id']; key=f'L{audit.Ls[li]}|k{k}|{reg}|{model}'; t=out.setdefault(key,{'groups':0,'eligible':0,'first_equal_offset_histogram':{},'never_equal':0,'groups_diverging_after_equality':0,'divergence_ticks_same_input':0,'divergence_ticks_changed_input':0})
 t['groups']+=1; m=r['measure']
 if not m['eligible']: continue
 t['eligible']+=1; d=m['d']; l=r['left']; rr=r['right']; first=next((i for i in range(d+1,len(l)) if audit.state(l[i],model=='persistent')==audit.state(rr[i],model=='persistent')),None)
 if first is None: t['never_equal']+=1; continue
 z=str(first-d); t['first_equal_offset_histogram'][z]=t['first_equal_offset_histogram'].get(z,0)+1
 div=[i for i in range(first+1,len(l)) if audit.state(l[i],model=='persistent')!=audit.state(rr[i],model=='persistent')]
 t['groups_diverging_after_equality']+=bool(div)
 for i in div: t['divergence_ticks_same_input' if l[i][0]==rr[i][0] else 'divergence_ticks_changed_input']+=1
assert not any(v['groups_diverging_after_equality'] for key,v in out.items() if '|same|' in key)
audit.write(p/'POSTSEAL_TIMING.json',out)
