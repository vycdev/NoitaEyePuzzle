"""Check the complete row-alignment method on a matched synthetic noise image."""
from qr1382_common import *
from qr1382_noise_align import alignments
import numpy as np
from collections import defaultdict
check('stage3_alignment_control_begin')
noise=np.load(BULK/'control0_noise.npy');base=np.load(BULK/'base.npy');offset=np.load(BULK/'control0_offsets.npy')
neg=np.where(base[:,:,None]==0,noise==0,noise!=0)
rows=np.concatenate([neg[:,:,k] for k in range(3)])
pairs=alignments(rows);covered=set();bad=[];adj=defaultdict(list)
for i,j,shift,*rest in pairs:
    covered.update((i,j));adj[i].append((j,shift));adj[j].append((i,-shift))
    if offset[j]-offset[i]!=shift:bad.append((i,j,shift,int(offset[j]-offset[i])))
seen={};components=[];conflicts=0
for root in range(1404):
    if root in seen:continue
    stack=[root];seen[root]=0;comp=[]
    while stack:
        i=stack.pop();comp.append(i)
        for j,s in adj[i]:
            want=seen[i]+s
            if j in seen:conflicts+=seen[j]!=want
            else:seen[j]=want;stack.append(j)
    components.append(len(comp))
receipt={'control':'Uniform-offset matched image 0, seed 202611171382','verified_pairs':len(pairs),'covered_rows':len(covered),'component_sizes':components,'offset_cycle_conflicts':int(conflicts),'edges_with_wrong_planted_shift':len(bad),'exact_all_relative_offsets':bool(all(seen[i]-seen[0]==int(offset[i]-offset[0]) for i in range(1404)))}
dump('stage3_alignment_control.json',receipt);print(json.dumps(receipt,indent=2));check('stage3_alignment_control_complete')
