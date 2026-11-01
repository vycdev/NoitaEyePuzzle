print('790_ATTRIBUTION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from census790 import *
def equal_runs(pt,w):
 a,b,d,_,_=signature(w);lo=max(0,-d);hi=min(len(pt[a]),len(pt[b])-d);spans=[];start=None
 for p in range(lo,hi+1):
  eq=p<hi and pt[a][p]==pt[b][p+d]
  if eq and start is None:start=p
  if not eq and start is not None:spans.append((start,p));start=None
 return spans
def source_description(q,w,settling):
 pt=q.get('pt')
 if q['control']or not pt:return dict(status='UNAVAILABLE_NULL_HAS_NO_PLANTED_PLAINTEXT')
 spans=equal_runs(pt,w);s,t=w['start'],w['end'];overlap=lambda a,b:max(0,min(t,b)-max(s,a))
 selected=max(spans,key=lambda h:(overlap(*h),-(h[0]),-(h[1])),default=None)
 runs0=[(max(s,a),min(t,b))for a,b in spans if overlap(a,b)]
 out=dict(status='AVAILABLE',declared_settling=settling,equal_characters=sum(b-a for a,b in runs0),equal_core_lengths0=[b-a for a,b in runs0],equal_core_lengths3=[max(0,min(t,b)-max(s,a+3))for a,b in spans if min(t,b)>max(s,a+3)],max_equal_core0=max([b-a for a,b in runs0],default=0),max_equal_core3=max([max(0,min(t,b)-max(s,a+3))for a,b in spans],default=0),selected_true_span=selected)
 out.update(head_overhang=max(0,selected[0]-s)if selected else None,tail_overhang=max(0,t-selected[1])if selected else None)
 return out
def graph_cycle_rank(ws):
 adj=collections.defaultdict(set)
 for w in ws:adj[w['i']].add(w['j']);adj[w['j']].add(w['i'])
 left=set(adj);components=0
 while left:
  components+=1;todo=[left.pop()]
  while todo:
   for b in adj[todo.pop()]:
    if b in left:left.remove(b);todo.append(b)
 return len(ws)-len(adj)+components

def describe(q,r,z):
 ws,m=z['windows'],z['merged'];cu,cm=z['closures_u'],z['closures_m'];settle=0 if r['id'].startswith('K0')else 3
 longest=[];component=[]
 for h in m:
  members=[ws[i]for i in h['members']];chosen=min(members,key=lambda w:(-(w['end']-w['start']),w['start'],w['end']));longest.append(chosen)
  component.append(dict(window=signature(h),raw_indices=h['members'],raw_count=len(members),union_length=h['end']-h['start'],longest_length=chosen['end']-chosen['start'],overrun=h['end']-h['start']-(chosen['end']-chosen['start']),source=source_description(q,h,settle)))
 longgraph=graph(longest);fullgraph=graph(ws);full_edges=fullgraph['distinct_position_edges'];long_edges=longgraph['distinct_position_edges']
 # Purely algebraic resegmentation: one union window per merged component.
 # It preserves EVERY positional edge, unlike taking only the longest window.
 one=merge(ws);assert graph(one)['components']==fullgraph['components']and graph(one)['distinct_position_edges']==full_edges
 cycles=cycle_signatures(ws);owner={i:k for k,h in enumerate(m)for i in h['members']};projected=collections.Counter()
 for seq in cycles:
  mapped=tuple(2*owner[e//2]+(e%2)for e in seq);rev=tuple(e^1 for e in reversed(mapped));projected[min(mapped,rev)]+=1
 degenerate=sum(n for seq,n in projected.items()if len(seq)==2 and seq[0]//2==seq[1]//2)
 # A nondegenerate projection uses different merged edges. Multiplicity of that
 # same merged edge-walk is a separate count from two-window self retracing.
 nondeg={seq:n for seq,n in projected.items()if not(len(seq)==2 and seq[0]//2==seq[1]//2)}
 merged_signatures=cycle_signatures(m)
 assert set(nondeg)<=set(merged_signatures),('projection',r['trial'],r['id'])
 assert cu==sum(projected.values())
 sources=[source_description(q,w,settle)for w in ws]
 p=r['_p'];raw_failure=[k for k,x in p['hits'].items()if not x]
 after=dict(r,passages=len(m),extras=sum(not ((h['i'],h['j'],h['start'],h['start']+h['offset'],h['end']-h['start'])in {(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)})for h in m),closures=cm,closure_status='EXACT')
 # Shared triangle/noncommuting fields are deliberately frozen here: these
 # require partial label maps, which a merged union need not admit.
 frozen_shared=old_hits(after)
 decision_before={k:p['hits'][k]for k in ['passages','extras','closures']};decision_after={k:frozen_shared[k]for k in decision_before}
 return dict(study=r['_study'],id=r['id'],trial=r['trial'],book=r['book'],language=r['language'],control=r['control'],source_hash=r['source_hash'],packet_hash=r['packet_hash'],CM5F=p['CM5F'],CMm5=p['CMm5'],old_new_xor=p['CM5F']!=p['CMm5'],base=p['base'],largest=r['largest'],n5=r['n5'],class_histogram=r['class_histogram'],raw_floor_failures=raw_failure,first_raw_floor_failure=raw_failure[0]if raw_failure else'PASS',raw_predicates=decision_before,resegmented_predicates=decision_after,resegmented_raw_joint_with_shared_fixed=all(frozen_shared.values()),original_raw_joint=p['old'],raw_windows=len(ws),merged_windows=len(m),X=len(ws)-len(m),raw_closures=cu,raw_closure_saved_status=r['closure_status'],merged_closures=cm,closure_excess=cu-cm,parallel_self_retrace_closures=degenerate,nondegenerate_distinct_projected_walks=len(nondeg),nondegenerate_multiplicity_excess=sum(n-1 for n in nondeg.values()),merged_walks_without_raw_cover=len(set(merged_signatures)-set(nondeg)),merged_window_graph_cycle_rank=graph_cycle_rank(m),raw_window_graph_cycle_rank=graph_cycle_rank(ws),graph_hash=z['graph_hash'],position_edges=full_edges,longest_only_position_edges=long_edges,position_edges_in_overrun=full_edges-long_edges,longest_only_graph_hash=digest(longgraph['components']),same_graph_under_union_resegmentation=True,windows=ws,components=component,source_windows=sources)
def summarize_attr(v):
 n=len(v);corners=[x for x in v if x['CMm5']];return dict(n=n,corners=len(corners),discordant=sum(x['old_new_xor']for x in v),independently_recounted=n,old_decision_components=dict(collections.Counter(','.join(x['raw_floor_failures'])or'PASS'for x in v)),old_first_failure=dict(collections.Counter(x['first_raw_floor_failure']for x in v)),old_corners_lost_by_union_resegmentation=sum(x['CM5F']and not x['resegmented_raw_joint_with_shared_fixed']for x in v),all_old_joint_lost_by_union_resegmentation=sum(x['original_raw_joint']and not x['resegmented_raw_joint_with_shared_fixed']for x in v),scalar={f:distribution([x[f]for x in v])for f in ['raw_windows','merged_windows','X','raw_closures','merged_closures','closure_excess','parallel_self_retrace_closures','nondegenerate_distinct_projected_walks','nondegenerate_multiplicity_excess','merged_walks_without_raw_cover','position_edges_in_overrun']},corners_scalar={f:distribution([x[f]for x in corners])for f in ['raw_windows','merged_windows','X','raw_closures','merged_closures','closure_excess','parallel_self_retrace_closures','nondegenerate_multiplicity_excess']},whole_histograms=dict(collections.Counter(canon(x['class_histogram'])for x in v)),source_available=sum(not x['control']for x in v),source_window_stats={f:distribution([h[f]for x in v for h in x['source_windows']if h['status']=='AVAILABLE'and h.get(f)is not None])for f in ['equal_characters','max_equal_core0','max_equal_core3','head_overhang','tail_overhang']})
def main():
 assert read(D/'PILOT.json')['status']=='PASS';assert(D/'CENSUS_CHECKPOINT.json').exists();clock('attribution_before');by=load();selection={};plan={}
 for study,rr in by.items():
  chosen=set();reasons=collections.defaultdict(set)
  for r in rr:
   if r['_p']['CMm5']or r['_p']['CM5F']!=r['_p']['CMm5']:reasons[key(r,study)].add('ALL_MERGED_CORNERS_OR_FINAL_DISCORDANT_CORNERS')
  for a in PRIMARY[study]+NULL[study]:
   non=[r for r in rr if r['id']==a and not r['_p']['CMm5']]
   for r in non[:64]:reasons[key(r,study)].add('FIRST64_NONCORNER_ORIGINAL_ORDER')
   if a in PRIMARY[study]:
    for lang in ['en','fi']:
     for r in [x for x in rr if x['id']==a and x['language']==lang][:8]:reasons[key(r,study)].add('FIRST8_PER_LANGUAGE')
  selection[study]=reasons
  plan[study]=dict(n=len(reasons),by_cell=dict(collections.Counter(k[2]for k in reasons)),keys=[dict(key=k,reasons=sorted(v))for k,v in reasons.items()])
 save('ATTRIBUTION_SELECTION.json',plan,G);result=[];coverage=collections.Counter();start=time.monotonic()
 with(G/'attribution.jsonl').open('w')as f:
  for study,paths in PATHS.items():
   rr={key(r,study):r for r in by[study]};wanted=selection[study];seen=set()
   for folder in paths:
    for q in rows(folder/'packets.jsonl'):
     k=key(q,study)
     if k not in wanted:continue
     assert k not in seen;seen.add(k);r=rr[k];r['_study']=study;z=recount(q,r,True);v=describe(q,r,z);v['selection_reasons']=sorted(wanted[k]);result.append(v);f.write(canon(v)+'\n');coverage[study+'/'+q['id']]+=1
     if len(result)%128==0:f.flush();clock('attribution_progress',packets=len(result),elapsed=time.monotonic()-start)
   assert seen==set(wanted)
 groups={}
 for study,arms in PRIMARY.items():
  for a in arms+NULL[study]:
   vv=[r for r in result if r['study']==study and r['id']==a]
   for tag,v in [('all',vv)]+[(l,[r for r in vv if r['language']==l])for l in ['en','fi']]+[('book/'+str(b),[r for r in vv if r['book']==b])for b in sorted({r['book']for r in vv})]:groups[study+'/'+a+'/'+tag]=summarize_attr(v)
 full=dict(coverage=coverage,n=len(result),elapsed_seconds=time.monotonic()-start,all_selected_independent=True,groups=groups,interpretation='Graph-preserving resegmentation identifies sensitivity, not a matched ciphertext null or causal edit. Incremental predictive information beyond the complete merged graph remains UNIDENTIFIED. Nondegenerate walk multiplicities and within-relation parallel self-retraces are exact algebraic decompositions.')
 save('ATTRIBUTION_ALL.json',full,G)
 compact={k:v for k,v in groups.items()if k.endswith('/all')}
 for v in compact.values():v.pop('whole_histograms',None)
 save('ATTRIBUTION.json',dict(coverage=coverage,n=len(result),elapsed_seconds=full['elapsed_seconds'],groups=compact,interpretation=full['interpretation']));clock('attribution_checkpoint',packets=len(result),all_selected_independent=True)
if __name__=='__main__':main()
