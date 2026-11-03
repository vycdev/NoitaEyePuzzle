"""Saved-output independent recensus only; no new production Eye call."""
from alph971_ops import *
from alph971_nullcheck import certcheck
from alph971_null959 import independent_blocks,certificate
def supplemental_freshness():
 from alph971_freshness import body,overlaps
 old=ROOT/'results/alphabet2_969_20261103';own=read(old/'SOURCES.json');m66=read(ROOT/'results/marathon66_20261103/SOURCES.json');rows=[]
 # Stage1 used a declared A29 letters-only view. Independently add the A26
 # and literal A30P views; do not call one200-character threshold stricter
 # than another after removing spaces or retaining different letters.
 for alpha in ['A26','A30P']:
  right={r['book']:strip(body((G/'books'/f'm66_pg{r["book"]}.txt').read_text(encoding='utf-8-sig')),alpha)for r in m66['books']}
  for r in own['books']:
   if 'normalized'not in r:continue
   left=(old/'generated/books'/f'{alpha}_{r["book"]}.txt').read_text()
   for bid,text in right.items():rows.append(dict(alphabet=alpha,own_book=r['book'],M66_book=bid,window200_overlap=overlaps(left,text)))
   clock('supplemental_freshness_checkpoint',alphabet=alpha,book=r['book'])
 hits=[r for r in rows if r['window200_overlap']]
 write(R/'FRESHNESS_WINDOW_RECOUNT.json',dict(label='PASS'if not hits else'OVERLAP_FOUND',Stage1_view='A29 letters-only,96 pairs',additional_views=['A26','A30P'],additional_pairs=len(rows),rows=rows,affected_books=sorted({r['own_book']for r in hits}),scope='Post-run verification of additional normalization views; no earlier gate regrade or Eye rerun. Original Stage1 threshold/view remain explicit.'))
 assert not hits,'Supplemental normalization overlap: flag affected prior freshness claims'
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
 depths=read(R/'DEPTH.json')['rows'];summary=dict(Eye_min=min(v for r in depths for v in r['Eye']['depths']),Eye_max=max(v for r in depths for v in r['Eye']['depths']),null_min=min(v for r in depths for v in r['null_min']),null_max=max(v for r in depths for v in r['null_max']),exact_comparisons=sum(sum(r['comparison_exact'])for r in depths),comparisons=9*len(depths),Eye_above_null_max_exact=sum(x>y and exact for r in depths for x,y,exact in zip(r['Eye']['depths'],r['null_max'],r['comparison_exact'])),reported_depth_above_reported_null_bound=sum(x>y for r in depths for x,y in zip(r['Eye']['depths'],r['null_max'])),W3_range=[min(r['W3']['eye']for r in depths),max(r['W3']['eye']for r in depths)],W3_null_range=[min(r['W3']['null_min']for r in depths),max(r['W3']['null_max']for r in depths)])
 label_counts=dict(collections.Counter(r['label']for r in results['rows']));replays=[r for r in results['rows']if r['group']=='A30P_REPLAY'];replaypass=len(replays)==6 and all(r['label']=='EYE_EMPTY'for r in replays)
 receipt=dict(label='PASS',saved_censuses=len(rows),rows=rows,null_certificates=len(certs),certificates=certs,independent_parent_blocks=blocks,Eye_runs=sum(r['eye_calls']for r in results['rows']),labels=label_counts,A30P_replay_agrees_with_954_948=replaypass,depth_summary=summary,gate_seals_unchanged=True,production_Eye_reruns=0)
 write(R/'RECOUNT.json',receipt);clock('stage5_recount_checkpoint',censuses=len(rows),certificates=len(certs),replays_agree=replaypass)
if __name__=='__main__':stage('supplemental_freshness',supplemental_freshness)if len(sys.argv)>1 and sys.argv[1]=='freshness'else stage('independent_recount',recount)
