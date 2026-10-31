print('769_VALIDATION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,copy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from cohort769 import *
import consume769 as V

def bfs(hits):
 adj=collections.defaultdict(set)
 for i,j,a,b,u,v in hits:
  for k in range(b-a):x=OFF[i]+a+k;y=OFF[j]+u+k;adj[x].add(y);adj[y].add(x)
 seen=set();ss=[]
 for p in adj:
  if p in seen:continue
  todo=[p];seen.add(p);n=0
  while todo:
   x=todo.pop();n+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  ss.append(n)
 ss.sort();return dict(R=sum(ss),J=len(ss),M=sum(ss)-len(ss),largest=max(ss,default=0),n5=ss.count(5),component_sizes=ss)

def run():
 clock('validation_start');B.native();s0=state();assert s0['eligible']is False
 for name,h in read(P766/'PINS.json')['native'].items():assert sha(G/name)==h
 rs=list(rows(G/'menu/rows.jsonl'));expected={a:64 for a in BUILT};V.validate(rs,'menu',expected);by={(r['trial'],r['id']):r for r in rs};assert len(by)==192
 dll=C.CDLL(str(G/'slow769.dylib'));dll.slow769.argtypes=[C.c_void_p,C.c_void_p,C.c_int];physical=0;slow=[];counts=collections.Counter();obj=[];seen=set()
 for source in rows(G/'menu/sources.jsonl'):S.hard_check(source['pt'],S.plan(2))
 regen_trials={769030000+i for i in range(8)};regkeys=keys([dict(trial=769030000+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(8)],G/'validation_replay_keys');regsource={t:B.make_source(t,t-769030000,'W2')for t in regen_trials}
 for q in rows(G/'menu/packets.jsonl'):
  k=q['trial'],q['id'];assert k not in seen;seen.add(k);r=by[k];fresh=measured(q);assert canon(fresh)==canon(r),('recount',k)
  for pt,ct in zip(q['pt'],q['S']):assert codec(q['key'],ct,True)==pt and codec(q['key'],pt)==ct;physical+=independent(q['key'],pt,ct)
  if q['index']<16:
   output=(C.c_int*(4096*6))();n=dll.slow769(R.ints(sum(q['S'],[])),output,4096);assert n>=0;hh=sorted([list(output)[j*6:j*6+6]for j in range(n)]);_,fast,nfast=R.detect(q['S']);fh=sorted([[h.i,h.j,h.s,h.t,h.u,h.v]for h in fast[:nfast]]);assert hh==fh,('detector',q['trial'],q['id'],hh,fh);bb=bfs(hh)
   for f,v in bb.items():assert r[f]==v,(k,f)
   ev,op=Q759.distinct_slow(q['S']);assert ev==r['event_bins']and op==[50,62,148,514,1152]
   slow.append(dict(trial=q['trial'],id=q['id'],language=q['language'],passages=n,**{f:bb[f]for f in['R','J','M','largest','n5']}));counts[q['id']+'/'+q['language']]+=1
  if q['trial']in regen_trials:
   sk=make_key(q['id'],regkeys[q['trial']]['keys']['R_6_3'],q['trial']);new=packet(regsource[q['trial']],sk,q['id'],'menu');assert canon(new)==canon(q);obj.append(dict(trial=q['trial'],id=q['id'],packet_hash=digest(q),source_hash=digest(regsource[q['trial']]),key_hash=digest(sk)))
 assert seen==set(by);assert len(slow)==48 and all(v==8 for v in counts.values());assert len(obj)==24
 save('PHYSICAL_AND_SLOW.json',dict(originals=len(seen),physical_characters=physical,all_originals_reencrypt_and_decode=True,independent_inverse_location_characters=physical,nulls_status='NOT_RUN: no eligible arm',slow_blocks_per_cell=16,slow_packets=slow,balanced_counts=dict(counts),separate_detector_source='slow769.cpp;24-seed bidirectional maximal extension independent of core751',BFS='separate adjacency traversal, singletons excluded'))
 save('SEED_REPLAY.json',dict(trials=8,packets=24,all_object_hashes_identical=True,objects=obj))
 # Build every measured VERDICT table from serialized rows in a new empty directory.
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);first=V.tables(rs,'menu');p=empty/'rows.jsonl';p.write_text(''.join(canon(r)+'\n'for r in rs));second_rows=list(rows(p));assert dict(collections.Counter(r['id']for r in second_rows))==expected;second=V.tables(second_rows,'menu');assert canon(first)==canon(second);verdict=V.finalizer([],[]);assert verdict==read(D/'VERDICT.json');one=V.render(first,verdict);two=V.render(second,V.finalizer([],[]));assert one==two
 save('MENU_TABLES.json',first);(D/'MENU_TABLES.md').write_text(one);save('EMPTY_REBUILD.json',dict(input_counts_asserted_first=expected,table_sha256=digest(first),rebuild_table_sha256=digest(second),verdict=verdict,canonical_equal=True,renderer_equal=True,empty_path=str(empty.relative_to(ROOT)),checks_all_VERDICT_tables=True))
 # Recompute the real menu rule from the rebuilt table, not the saved eligibility flag.
 menu=read(D/'MENU.json');eligible=[];newc=[]
 for a in BUILT:
  g=second['groups'][a+'/all'];s2=g['scalar']['S2']['median'];early=g['raw_bins'][0]['median']<=6;run=g['events']['RUN5']['count']/64>=.1;tier=1 if 45<=s2<=95 and early and run else 2 if 45<=s2<=95 and(early!=run)else None;newc.append(dict(arm=a,tier=tier,S2=s2,bin1=g['raw_bins'][0]['median'],RUN5=g['events']['RUN5']['count']))
  if tier is not None:eligible.append(a)
 assert eligible==menu['selected']==[];save('MENU_RULE_REBUILD.json',dict(status='PASS',selected=eligible,census=newc,no_maps_or_doubles_failure=True))
 save('VALIDATION.json',dict(status='PASS',originals=192,physical_characters=physical,balanced_slow=48,seed_trials=8,regenerated_packets=24,empty_rebuild=True,all_pinned_natives_authenticated=True,no_null_experiment=True,completion_scope='Explicit no-eligible menu stop; pilot and main are NOT_RUN, not zero',verdict='NO_ELIGIBLE_ARM'));clock('validation_complete',originals=192,physical_characters=physical,slow_packets=48)
if __name__=='__main__':run()
