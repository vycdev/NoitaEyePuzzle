"""Saved-output independent recensus only; no new production Eye call."""
from alph971_ops import *
from alph971_nullcheck import certcheck
from alph971_null959 import independent_blocks,certificate
def recount():
 clock('stage5_before');assert not(R/'CANDIDATE_STOP.json').exists(),'Candidate stops all remaining scientific work'
 fr=read(R/'EYE_FREEZE971.json');results=read(R/'EYE_RESULTS.json');seals=read(R/'EYE_OUTPUT_SEAL.json')['rows'];rows=[]
 for seal in seals:
  p=ROOT/seal['path'];assert sha(p)==seal['sha256'];name=p.stem;inp=read(G/'inputs'/f'{name}.json');out=read(p);audit=compare(inp,out);rows.append(dict(name=name,output_sha256=seal['sha256'],status=out['status'],**audit));clock('recount_packet_checkpoint',name=name,legal=audit['legal'])
 parent=read(G/'EYE_INPUT.json')['ciphertext'];blocks=independent_blocks(parent);certs=[]
 for r in read(R/'EYE_NULL_CERTIFICATES.json')['rows']:
  cell=next(c for c in fr['cells']if c['cell']==r['cell']);seed=cell['null_seeds'][r['index']];assert r['certificate']['seed']==seed;null=read(G/'inputs'/f'EYE_{r["cell"]}_N{r["index"]}.json')['ciphertext'];certcheck(parent,null,r['certificate']);c=certificate(parent,null,r['certificate']['permutation'],blocks);assert c==r['independent959'];assert c['label']=='NULL_CERTIFIED';certs.append(dict(cell=r['cell'],index=r['index'],seed=seed,changed_positions=c['changed_positions'],free_positions=c['free_positions'],changed_free=c['changed_free'],protected_spans=c['protected_spans'],label=c['label'],certificate_sha256=digest(c)))
 gates=read(R/'K1A29_GATE.json');gs=read(R/'K1A29_OUTPUT_SEAL.json');assert sha(R/'K1A29_OUTPUT_SEAL.json')==gates['seal_sha256']
 for s in gs['rows']:assert sha(ROOT/s['path'])==s['sha256']
 depths=read(R/'DEPTH.json')['rows'];summary=dict(Eye_min=min(v for r in depths for v in r['Eye']['depths']),Eye_max=max(v for r in depths for v in r['Eye']['depths']),null_min=min(v for r in depths for v in r['null_min']),null_max=max(v for r in depths for v in r['null_max']),exact_comparisons=sum(sum(r['comparison_exact'])for r in depths),comparisons=9*len(depths),Eye_above_null_max=sum(x>y for r in depths for x,y in zip(r['Eye']['depths'],r['null_max'])),W3_range=[min(r['W3']['eye']for r in depths),max(r['W3']['eye']for r in depths)],W3_null_range=[min(r['W3']['null_min']for r in depths),max(r['W3']['null_max']for r in depths)])
 label_counts=dict(collections.Counter(r['label']for r in results['rows']));replays=[r for r in results['rows']if r['group']=='A30P_REPLAY'];replaypass=len(replays)==6 and all(r['label']=='EYE_EMPTY'for r in replays)
 receipt=dict(label='PASS',saved_censuses=len(rows),rows=rows,null_certificates=len(certs),certificates=certs,independent_parent_blocks=blocks,Eye_runs=sum(r['eye_calls']for r in results['rows']),labels=label_counts,A30P_replay_agrees_with_954_948=replaypass,depth_summary=summary,gate_seals_unchanged=True,production_Eye_reruns=0)
 write(R/'RECOUNT.json',receipt);clock('stage5_recount_checkpoint',censuses=len(rows),certificates=len(certs),replays_agree=replaypass)
if __name__=='__main__':stage('independent_recount',recount)
