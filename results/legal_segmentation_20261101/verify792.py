print('792_VERIFY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from study792 import *
C=ctypes
class Hit(C.Structure):_fields_=[(k,C.c_int)for k in ('i','j','s','t','u','v','d','n','rich','literal')]+[('f',C.c_int*83)]
LIB=C.CDLL(str(G/'independent792.dylib'));IP=C.POINTER(C.c_int);LIB.scan792.argtypes=[IP,C.c_int,IP,C.c_int,C.c_int,C.c_int,C.POINTER(Hit),C.c_int]
def independent_scan(S,cfg):
 a,b=S;out=(Hit*16384)();aa=(C.c_int*len(a))(*a);bb=(C.c_int*len(b))(*b);n=LIB.scan792(aa,len(a),bb,len(b),cfg['min_length'],cfg['min_repeats'],out,len(out));assert n>=0
 return [dict(i=h.i,j=h.j,offset=h.d,start=h.s,end=h.t,valid=True,map=[[x,y]for x,y in enumerate(h.f)if y>=0],forward_conflicts=[],inverse_conflicts=[],rich=h.rich,literal=h.literal)for h in out[:n]]
def independent_graph(S,ws):
 # Components of positive-overlap relation among windows, independently by BFS.
 todo=set(range(len(ws)));unions=[]
 while todo:
  k=todo.pop();group=[k];queue=[k]
  while queue:
   a=ws[queue.pop()]
   for q in list(todo):
    b=ws[q]
    if (a['i'],a['j'],a['offset'])==(b['i'],b['j'],b['offset'])and max(a['start'],b['start'])<min(a['end'],b['end']):todo.remove(q);queue.append(q);group.append(q)
  a=ws[k];unions.append(dict(i=a['i'],j=a['j'],offset=a['offset'],start=min(ws[q]['start']for q in group),end=max(ws[q]['end']for q in group)))
 unions.sort(key=sig);edges=sorted(set((h['i'],p,h['j'],p+h['offset'])for h in ws for p in range(h['start'],h['end'])))
 parent={}
 def find(x):
  parent.setdefault(x,x)
  while parent[x]!=x:x=parent[x]
  return x
 for i,p,j,q in edges:
  a,b=find((i,p)),find((j,q));parent[b]=a
 cc=collections.defaultdict(list)
 for x in parent:cc[find(x)].append(x)
 return json.loads(canon(dict(lengths=list(map(len,S)),unions=unions,position_edges=edges,components=sorted(sorted(v)for v in cc.values()))))
def independent_closure(ws):
 assert all(h['i']==0 and h['j']==1 for h in ws)
 return sum(a['offset']==b['offset']and max(a['start'],b['start'])<min(a['end'],b['end'])for a,b in itertools.combinations(ws,2))
def independent_nc(ws):
 answer=0
 for a,b in itertools.combinations(ws,2):
  f,h=dict(a['map']),dict(b['map'])
  for x in range(83):
   if x in f and x in h and f[x]in h and h[x]in f:answer+=h[f[x]]!=f[h[x]]
 return answer

def reconstruct_richer(r,cfg):
 out=[]
 for z in r['labelled_guarded_unions']:
  w=z['union'];i,j,d,s,t=sig(w);start=z['guard_start'];pairs=z['pairs'];lo=z['scan_begin'];hi=z['scan_end']
  def part(a,b):
   v=pairs[a-start:b-start];return [p[0]for p in v],[p[1]for p in v]
  for a in range(s,t):
   for b in range(a+cfg['min_length'],t+1):
    x,y=part(a,b);m=map_info(x,y)
    if not m['valid']or len(x)-len(set(x))<cfg['min_repeats']or 4*sum(p==q for p,q in zip(x,y))>len(x):continue
    if a>lo:
     xx,yy=part(a-1,b)
     if map_info(xx,yy)['valid']:continue
    if b<hi:
     xx,yy=part(a,b+1)
     if map_info(xx,yy)['valid']:continue
    out.append(dict(i=i,j=j,offset=d,start=a,end=b,**m))
 return sorted(out,key=sig)

def late_controls():
 # Added after enumeration: explicit count69 graph-cap rehearsal is late.
 clock('late_cap_control_before');base=G/'late_control';base.mkdir(exist_ok=True)
 windows=[dict(i=0,j=1,offset=0,start=0,end=6)for _ in range(12)]+[dict(i=2,j=3,offset=0,start=0,end=6)for _ in range(3)]
 packet=dict(id=792003000,windows=windows,semantics='ALGEBRAIC_GRAPH_ONLY; never a legal-string witness')
 save(base/'input.json',packet);p=read(base/'input.json');exact=len(closures(p['windows']));assert exact==69
 summary=dict(graph_hash=digest(merge(p['windows'])),raw_windows=15,merged_windows=2,raw_exact=exact,raw_exact_status='EXACT',native_capped_value=69,native_capped_status='AT_LEAST',merged_closures=len(closures(merge(p['windows']))))
 def render_cap(x):return f"{x['graph_hash']} raw={x['raw_windows']} merged={x['merged_windows']} exact={x['raw_exact']}/{x['raw_exact_status']} cap={x['native_capped_value']}/{x['native_capped_status']} merged_closures={x['merged_closures']}\n"
 def validate_cap(x,text):
  assert x==summary;assert x['raw_exact']==math.comb(12,2)+math.comb(3,2);assert text==render_cap(summary)
 save(base/'summary.json',summary);s=read(base/'summary.json');(base/'render.md').write_text(render_cap(s));validate_cap(s,(base/'render.md').read_text())
 faulty=dict(s,native_capped_status='EXACT')
 try:validate_cap(faulty,render_cap(faulty));raise RuntimeError('faulty cap consumer accepted')
 except AssertionError:pass
 save(D/'LATE_CONTROL.json',dict(status='PASS',order_label='CONTROL_ORDER_MISSED',reason='The initial pilot distinguished status fields and rejected a mutated status, but its actual production chain did not carry a count69 graph. Complete count69 serialized graph/consumer/render/validator rehearsal was added after enumeration; no pre-enumeration credit is claimed for it.',summary=summary,faulty_cap_consumer_rejected=True))

def verify():
 clock('stage4_before');late_controls();main=read(G/'main/ENUMERATION.json');total=0;independent_brute=0;sha=hashlib.sha256();fibre=[];minimal=None;allgraphs=0;varying=0
 for n in range(3,7):
  groups={};seen=set();counts=collections.Counter();state_count=0
  with(G/f'main/rows{n}.jsonl').open()as f:
   for idx,(line,S)in enumerate(zip(f,canonical(n),strict=True)):
    r=json.loads(line);assert r['index']==idx and r['strings']==S
    ws=independent_scan(S,CFG);bw=independent_detect(S);assert canon(ws)==canon(bw);independent_brute+=1
    g=independent_graph(S,ws);assert digest(g)==r['graph_hash'];cy=independent_closure(ws);assert r['vector']==[len(ws),len(ws),cy];assert r['counts']['merged_closures']==0;assert r['counts']['noncommuting']==independent_nc(ws);assert r['counts']['triangle_agreements']==r['counts']['triangle_failures']==0
    rich=richer(S,g);assert canon(reconstruct_richer(rich,CFG))==canon(ws);assert digest(rich)==r['richer_hash']
    conflicts=[]
    for w in g['unions']:
     i,j,d,s,t=sig(w);x=S[i][s:t];y=S[j][s+d:t+d];valid=all((x[a]==x[b])==(y[a]==y[b])for a in range(len(x))for b in range(a))
     conflicts.append(valid)
    assert conflicts==r['union_map_valid']
    q=groups.setdefault(r['graph_hash'],dict(first=idx,first_strings=S,vector=r['vector'],vectors=set(),n=0));q['vectors'].add(tuple(r['vector']));q['n']+=1
    if r['vector']!=q['vector']:
     candidate=(n,q['first'],idx)
     if minimal is None or candidate<minimal:minimal=candidate
    state_count+=1;counts[tuple(r['vector'])]+=1;sha.update(line.encode())
    if main.get('fibre')and r['graph_hash']==main['fibre']['graph_hash']and n==main['minimal_order_witness'][0]:fibre.append(dict(index=idx,strings=S,vector=r['vector']))
  expected=(16*3**(2*n-2)+24)//24;assert state_count==expected
  summary=read(G/f'main/summary{n}.json');assert state_count==summary['states']and len(groups)==summary['graphs'];assert sum(len(q['vectors'])>1 for q in groups.values())==summary['varying_raw_floor_fibres'];assert [dict(vector=list(k),n=v)for k,v in sorted(counts.items())]==summary['raw_floor_histogram']
  total+=state_count;allgraphs+=len(groups);varying+=sum(len(q['vectors'])>1 for q in groups.values());clock('stage4_length_checkpoint',length=n,independently_checked=state_count)
 assert total==main['total_states']and allgraphs==main['total_graphs'];assert list(minimal)==main['minimal_order_witness'];assert fibre==main['fibre']['members'];assert len(fibre)+main['fibre']['zero_support_states']==4375
 # Recount every frozen native candidate using the independently sliding C++.
 native_data=read(G/'native/NATIVE.json');native_checked=0
 for row in native_data['attempts']:
  if row.get('status')=='OUTSIDE_83_ALPHABET':continue
  cfg=dict(CFG,min_length=24,min_repeats=3);w=main['witness'];graphs=[];counts0=[]
  for side in ['a','b']:
   S=lift_symbol(w[side]['strings'],row['factor'],row['phase']);ws=independent_scan(S,cfg);assert canon(ws)==canon(detect(S,cfg));g=independent_graph(S,ws);graphs.append(digest(g));counts0.append([len(ws),len(ws),independent_closure(ws)]);native_checked+=1
   assert all(a!=b for s in S for a,b in zip(s,s[1:]));assert canon(reconstruct_richer(richer(S,g),cfg))==canon(ws)
  assert graphs==row['graphs'];assert counts0==[[z['raw_windows'],z['extras_synthetic'],z['raw_closures']]for z in row['counts']];assert graphs[0]!=graphs[1]or counts0[0]==counts0[1]
 # Entire small scientific output regenerated in fresh storage, counts asserted first.
 empty=G/'empty_rebuild';assert not empty.exists();rebuilt=enumerate_domain(empty);assert canon(rebuilt)==canon(main)
 empty_native=G/'empty_native';assert not empty_native.exists();nn=native(empty_native,rebuilt);assert canon(nn)==canon(native_data)
 for n in range(3,7):assert (empty/f'rows{n}.jsonl').read_bytes()==(G/f'main/rows{n}.jsonl').read_bytes()
 assert (empty/'witness.md').read_bytes()==(G/'main/witness.md').read_bytes()
 # Original actual full pilot packet chain replayed in new empty task storage.
 chain_count=0
 for k in range(5):
  p=read(G/f'pilot/fixture{k}.input.json');run_chain(p,G/'empty_pilot',f'fixture{k}');assert (G/f'empty_pilot/fixture{k}.output.json').read_bytes()==(G/f'pilot/fixture{k}.output.json').read_bytes();chain_count+=1
 for v in read(D/'INPUT_PINS.json'):
  blob=(ROOT/v['path']).read_bytes();assert len(blob)==v['bytes']and hashlib.sha256(blob).hexdigest()==v['sha256']
 # Channel properties are measured, not inferred from having a graph pair.
 props=[]
 for i,a in enumerate(fibre):
  b=fibre[(i+1)%len(fibre)];A=a['strings'];B=b['strings'];props.append(dict(from_index=a['index'],to_index=b['index'],histograms=[dict(collections.Counter(s))for s in A]==[dict(collections.Counter(s))for s in B],first_symbol=[s[0]for s in A]==[s[0]for s in B],no_double=all(x!=y for S in [A,B]for s in S for x,y in zip(s,s[1:])),cuts_equal=cuts(A)==cuts(B)))
 save(D/'CHANNEL.json',dict(domain='exact selected n5 canonical fibre only',fibre=main['fibre'],transitions=props,graph_preserved=True,no_double_preserved=True,histograms_preserved=all(x['histograms']for x in props),first_symbol_preserved=all(x['first_symbol']for x in props),cuts_preserved=all(x['cuts_equal']for x in props),longer_openings='NOT_ASSERTED',base_mask='NOT_ASSERTED; no S2/bin/native B admission tested; toy R=10 J=2 cannot meet published native bands',positivity='Exactly the listed fibre states have support under a declared uniform-on-this-fibre law, if one chooses that artificial law. All other canonical n5 states have zero support. This is not support or positivity for any cipher/source law.',permutation_invertible=True,reversible='No stochastic target distribution specified; deterministic cyclic map is not claimed to satisfy detailed balance',uniformity='No sampling performed; a uniform artificial fibre law would be invariant under the cycle, not justified as a cipher conditional law',mixing='NOT_CLAIMED'))
 save(D/'VALIDATION.json',dict(status='PASS_DESCRIPTIVE',first_match='CONTROL_ORDER_MISSED',states=total,graphs=allgraphs,varying_fibres=varying,independent_interval_observer=independent_brute,native_strings_checked=native_checked,empty_canonical_rebuild=True,initial_pilot_chains_replayed=chain_count,historical_hashes_unchanged=len(read(D/'INPUT_PINS.json')),value_changing_logic_repairs=0,setup_repairs=['Demo used exit absent under -S; corrected to sys.exit before pilot. A second demo used a non-triggering tag and hit its own 10s cap; collected before numerical work.'],startup_stalls=0,minimal_witness=minimal,raw_row_sha256=sha.hexdigest(),rich_guard_reconstruction_checks=total+native_checked,credit=dict(family_points=0,key_bits=0,recovery_gate=0)))
 clock('stage4_checkpoint',checked=total,native_strings=native_checked,empty_rebuild='PASS')
if __name__=='__main__':verify()
