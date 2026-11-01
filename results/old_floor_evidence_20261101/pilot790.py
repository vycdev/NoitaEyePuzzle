print('790_PILOT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from observe790 import *
def must_reject(fn):
 try:fn()
 except (AssertionError,ValueError,KeyError):return True
 raise AssertionError('wrong consumer accepted')
def win(i,j,s=0,t=30,d=0):return dict(i=i,j=j,start=s,end=t,offset=d)
def same_graph(a,b):assert graph(a)['components']==graph(b)['components']
def rows_valid(v):assert len({(r['trial'],r['id'])for r in v})==len(v);assert all(r['stage']=='fixture'for r in v)
def fixture_summary(v):
 rows_valid(v);c=[0]*4
 for r in v:
  z=predicates(r);c[2*z['CM5F']+z['CMm5']]+=1
 return dict(n=len(v),table00_01_10_11=c)
def render(z):return '|n|00|01|10|11|\n|---:|---:|---:|---:|---:|\n|'+ '|'.join(map(str,[z['n']]+z['table00_01_10_11']))+'|\n'
def fixture_chain():
 p=G/'fixture.jsonl';base=dict(stage='fixture',id='A',trial=1,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=45,bins=[6,8,10,21,0],R=363,J=111,merged_windows=12,closures_m=7,component_sizes=[2]*41+[3]*17+[4]*35+[5]*18)
 # Four endpoint combinations, including genuine non-nesting.
 v=[base,dict(base,trial=2,closures=68,closure_status='EXACT'),dict(base,trial=3,merged_windows=11),dict(base,trial=4,passages=17,merged_windows=11)]
 p.write_text(''.join(canon(r)+'\n'for r in v));rr=list(rows(p));by={r['trial']:r for r in rr};assert sorted(by)==[1,2,3,4]
 z=fixture_summary([by[t]for t in sorted(by)]);assert z==dict(n=4,table00_01_10_11=[1,1,1,1]);text=render(z);assert text.splitlines()[-1]=='|4|1|1|1|1|'
 (G/'fixture.md').write_text(text);save('FIXTURE_CHAIN.json',z)
 assert must_reject(lambda:fixture_summary(rr+[rr[0]]))
 assert predicates(dict(base,closure_status='UNKNOWN'))['old']is False
 assert predicates(dict(base,closure_status='EXACT'))['old']is True
 assert predicates(dict(base,closure_status='AT_LEAST'))['old']is True
 assert must_reject(lambda:dict(zip([1],[by[2]]))[2])
 return z
def main():
 clock('pilot_before');checks={};checks['serialized_chain']=fixture_chain()
 one=[win(0,1)];parallel=[win(0,1),win(0,1),win(0,1)]
 same_graph(one,parallel);assert len(merge(one))==len(merge(parallel))==1;assert cycles_native(one)==0 and cycles_native(parallel)==3
 overlap=[win(0,1,0,30),win(0,1,10,40),win(0,1,20,50)];union=[win(0,1,0,50)]
 same_graph(overlap,union);assert cycles_native(overlap)==3 and cycles_native(merge(overlap))==0
 triangle=[win(0,1),win(1,2),win(0,2)];extra=triangle+[win(2,3),win(0,3)]
 assert cycles_native(triangle)==1 and cycles_native(extra)==3
 # Cycle space rank gains one (triangle also creates a dependent third simple walk).
 assert len(triangle)-3+1==1 and len(extra)-4+1==2
 assert must_reject(lambda: same_graph(extra,triangle))
 exact69=[win(0,1)for _ in range(12)]+[win(3,4)for _ in range(3)]
 assert cycles_native(exact69)==69 and len(cycle_signatures(exact69))==69
 cases=[[],one,parallel,overlap,union,triangle,extra,exact69,exact69+[win(3,4)],[win(0,1,0,10),win(0,1,10,20)],[win(0,1,0,30,1),win(1,2,1,31,-1),win(0,2)]]
 # Finite exhaustive menu of labelled multigraph edge subsets; no ciphertext/key draws.
 menu=[win(0,1),win(0,1,1,29),win(1,2),win(0,2),win(2,3),win(0,3),win(1,3)]
 for mask in range(1<<len(menu)):cases.append([w for j,w in enumerate(menu)if mask>>j&1])
 for w in cases:
  assert cycles_native(w)==len(cycle_signatures(w));a,b=merge(w),merge_bfs(w);assert sorted(map(signature,a))==sorted(map(signature,b));assert graph(w)==graph(w,True);same_graph(w,a)
 checks['finite_graphs']=len(cases);checks['same_graph_parallel']=dict(raw_windows=[1,3],merged_windows=[1,1],raw_closures=[0,3],merged_closures=[0,0]);checks['added_relation']=dict(cycle_rank=[1,2],simple_closures=[1,3]);checks['exact69_and_censored_lower_bound_distinct']=True
 # Count / identity preflight before pilot packet selection or census reductions.
 index={};all_rows={};seen=set()
 for study,paths in PATHS.items():
  count=collections.Counter();excluded=collections.Counter();rr={};order=[]
  for folder in paths:
   for r in rows(folder/'rows.jsonl'):
    if not allowed(r,study):excluded[r['id']]+=1;continue
    k=key(r,study);assert k not in seen;seen.add(k);count[r['id']]+=1;rr[k]=r;order.append(k)
  expected=read(P782/'COHORT_COUNTS.json')['actual']if study=='782'else read(P787/'MAIN_COMPACT_TABLES.json')['input_counts'];expected={k:v for k,v in expected.items()if k in PRIMARY[study]+NULL[study]};assert count==expected
  index[study]=dict(counts=dict(count),excluded_report_only=dict(excluded),rows=len(rr),row_order_hash=digest(order));all_rows[study]=rr
 save('ROW_INDEX.json',index)
 coverage=collections.Counter();seconds=time.monotonic();selected=set()
 for study,rr in all_rows.items():
  for a in PRIMARY[study]:selected.update(k for k in list(rr)if k[2]==a and rr[k]['index']<16)
 for study,paths in PATHS.items():
  rr=all_rows[study]
  for folder in paths:
   for q in rows(folder/'packets.jsonl'):
    k=key(q,study)
    if k not in selected:continue
    r=rr[k];evaluate(r);recount(q,r,True);coverage[study+'/'+q['id']]+=1;selected.remove(k)
 assert not selected and all(v==16 for v in coverage.values())and len(coverage)==12
 checks['saved_actual_chain']=dict(coverage=coverage,n=sum(coverage.values()),seconds=time.monotonic()-seconds,locator='committed manifest -> exact authorized main files; pinned core751.cpp/walk770.cpp -> new task-local dylibs -> ctypes; independent observer790.cpp')
 save('PILOT.json',dict(status='PASS',checks=checks));clock('pilot_checkpoint',packets=sum(coverage.values()),finite_graphs=len(cases))
if __name__=='__main__':main()
