"""Post-seal development failure classification, with no rule or solver change."""
from rb1388_grade import *
assert (R/'GRADES.json').exists()
rows=[]
for tag in ('EN_b','FI_c'):
 p=read(G/'inputs'/(tag+'.json'));a=answer(tag);truth=np.array([sum(a['plaintext'],[])],dtype=np.uint8);rec=[json.loads(v) for v in (G/'outputs'/('DECODE_'+tag+'_top1000.jsonl')).read_text().splitlines()];texts=np.array([sum(v['witness']['plaintext'],[]) for v in rec],dtype=np.uint8);scores=np.array([v['witness']['S_unknown_mean'] for v in rec]);order=np.argsort(-scores,kind='stable');k=order[:20];sub=texts[k];consensus=np.empty(1027,dtype=np.uint8)
 for j in range(1027):
  counts=np.bincount(sub[:,j],minlength=27);m=counts.max();consensus[j]=next(x for x in sub[:,j] if counts[x]==m)
 dist=np.count_nonzero(sub!=consensus,axis=1);chosen=int(k[int(np.argmin(dist))]);r2dist=np.count_nonzero(sub!=texts[chosen],axis=1);true4=float(scoring(truth,p,4)[0]);true5=float(scoring(truth,p,5)[0]);native=compact_native(G/'outputs'/('DECODE_'+tag+'.json'))
 rows.append(dict(tag=tag,true_score4=true4,true_score5=true5,true_passes_readability_floor=true4>=FLOOR,best_certificate_score5=float(scores.max()),true_score5_above_every_certificate=true5>float(scores.max())+1e-10,top20_readability_passing=int(np.count_nonzero(scoring(sub,p,4)>=FLOOR)),R2_max_distance_to_medoid=int(r2dist.max()),R2_allowed_distance=1027*.02,R2_medoid_correct=int(np.count_nonzero(texts[chosen]==truth[0])),R2_medoid_score4=float(scoring(texts[chosen:chosen+1],p,4)[0]),beam_pruned=native['beam_pruned'],native_status=native['status'],scope='Post-answer diagnosis only; selected rule and outputs unchanged'))
write(Path(sys.argv[1]),dict(status='PASS',rows=rows,solver_calls=0))
