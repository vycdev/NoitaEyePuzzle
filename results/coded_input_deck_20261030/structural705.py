from common705 import *
clock('structural_before')
# The only new Eye computation; never read bodies or arrow labels.
p=ROOT/'results/passage_map_group_structure_20261029/MAPS.json'
raw=load(p);fields=('i','j','start','end','other_start','other_end','offset','length');H=[{f:h[f] for f in fields} for h in raw]
assert len(H)==18 and collections.Counter(h['length'] for h in H)=={25:3,26:1,27:1,28:8,30:1,33:3,34:1}
save('PASSAGE_POSITIONS.json',dict(source=pin(p),indexing='zero based c1, ends exclusive',passages=H,raw_Eye_reads=0,raw_Eye_hashes=0))
save('PHASE_COUNTS.json',{str(w):dict(off_phase=sum(h['offset']%w!=0 for h in H),residues=[h['offset']%w for h in H],offsets=[h['offset'] for h in H]) for w in range(2,7)})
jobs=[dict(id=a,trial=t,stage='structural64',null=False) for t in balanced(705010000,64) for a in ('F2','F3','F5','F6')]
save('generated/structural_jobs.json',jobs)
node('coded705.cjs',G/'structural_jobs.json',G/'structural_packets.jsonl',timeout=clock('structural_calibration_generate'))
node('structure_receipt705.cjs',timeout=60)
arity=load(D/'OPENING_ARITY.json')['max'];out={}
for a,A,w in [('F2',2,5),('F3',3,4),('F5',5,3),('F6',6,2)]:
    packets=[p for p in rows(G/'structural_packets.jsonl') if p['id']==a];valid=[p for p in packets if p.get('legal',True)]
    counts=[sum(h['offset']%w!=0 for h in p['H']) for p in valid];eye=load(D/'PHASE_COUNTS.json')[str(w)]['off_phase'];q=quant(counts,.995)
    kill='ALPHABET_BARRED' if A<arity else 'ILLEGAL_SOURCE' if len(valid)<64 else 'FIXED_WIDTH_KILL' if eye>q else None
    out[a]=dict(A=A,width=w,n=len(valid),illegal=len(packets)-len(valid),counts=counts,q995=q,Eye_off_phase=eye,kill=kill,phase_exceeds=bool(q is not None and eye>q))
save('STRUCTURAL_RESULT.json',dict(arms=out,largest_fork=arity,percentile='nearest rank ceil(.995*64)=64, i.e. sample maximum; no population99.5% confidence claimed',all_finite=True))
clock('stage1_structural_checkpoint')
