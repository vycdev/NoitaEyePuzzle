"""Independent arithmetic replay and complete call census for step999."""
from osf999_common import *
import array,struct
WEIGHT_CACHE={}
def independent_weight_max(ct,A,weights):
 key=(digest(ct),A,digest(weights))
 if key in WEIGHT_CACHE:return WEIGHT_CACHE[key]
 suc=[0]*83
 for body in ct:
  previous=0
  for c in body:suc[previous]|=1<<c;previous=c
 active=[i for i,w in enumerate(weights)if w>0];best=0;visits=0
 def dfs(at,union,weight):
  nonlocal best,visits
  visits+=1;best=max(best,weight)
  for j in range(at,len(active)):
   i=active[j];nxt=union|suc[i]
   if nxt.bit_count()<=A:dfs(j+1,nxt,weight+weights[i])
 dfs(0,0,0);WEIGHT_CACHE[key]=(best,visits);return best,visits
def own_states(ct,m):
 h=[0,0];out=[]
 for body in ct:
  if m['reset']:h=[0,0]
  row=[]
  for t,c in enumerate(body):
   x=h[-1];kind=m['kind']
   if kind=='mod':s=x%m['r']
   elif kind=='band':s=x*m['r']//83
   elif kind=='digit':s=(x//(5**m['digit']))%5
   elif kind=='pair':s=(x//5**m['pair'][0]%5)+5*(x//5**m['pair'][1]%5)
   elif kind=='sum2':s=((h[-2]//5**m['digit'])%5+(x//5**m['digit'])%5)%5
   elif kind=='free':s=m['map'][x]
   elif kind=='clock':s=t%m['r']
   else:raise AssertionError(kind)
   row.append(s);h=[h[-1],c]
  out.append(row)
 return out
def replay(inp,result):
 A=inp['A'];h=inp['h'];m=result.get('recovered_map',inp['map']);D=result['D'];pt=result['plaintext'];ct=inp['ciphertext'];ss=own_states(ct,m);assert len(D)==83*m['r']
 for s in range(m['r']):
  slots=[q for q in D[s*83:(s+1)*83]if q>=0];assert len(set(slots))==len(slots)and all(0<=q<A*h for q in slots)
 count=0
 for row,p,z in zip(ct,pt,ss):
  assert len(row)==len(p)==len(z)
  for c,a,s in zip(row,p,z):assert D[s*83+c]>=0 and D[s*83+c]//h==a;count+=1
 # Disjoint slots fill to A*h labels because A*h<=83; thus a full legal
 # codebook completion exists and every observed symbol re-encrypts exactly.
 lm=array.array('f');lm.frombytes((G/f'models/A{A}.bin').read_bytes());offsets={1:0,2:A,3:A+A*A,4:A+A*A+A*A*A};total=0
 for row in pt:
  for e in range(len(row)):
   start=max(0,e-3);n=e-start+1;ix=0
   for c in row[start:e+1]:ix=ix*A+c
   total+=lm[offsets[n]+ix]
 sc=total/count;assert abs(sc-result['score'])<1e-7
 return count,sc
def main():
 rows=[];characters=0;native_calls=0;proposals=0;seals=[];original_characters=0;partition_attempts=[]
 for prefix in['PILOT','PILOT_SUPP','GATE']:
  sealpath=R/(prefix+'_SEAL999.json');inputpath=R/(prefix+'_INPUTS999.json')
  if not sealpath.exists():continue
  seal=read(sealpath);seals.append(prefix)
  for name in read(inputpath)['jobs']:
   inp=read(G/'inputs'/(name+'.json'));path=G/'outputs'/(name+'.json');assert sha(path)==seal['outputs'][name];out=read(path)
   ans=read(G/'answers'/(name+'.json'));origstates=own_states(inp['ciphertext'],ans['true_map'])
   for crow,prow,srow in zip(inp['ciphertext'],ans['plaintext'],origstates):
    for c,p,s in zip(crow,prow,srow):assert c in ans['encoding'][s][p];original_characters+=1
   if inp['route']=='free':assert 'map'not in inp['map']
   partition_attempts.extend(dict(name=name,**{k:v for k,v in z.items()if k!='partition'})for z in out.get('partition_attempts',[]))
   for k,result in enumerate(out['runs']):
    native_calls+=1;proposals+=result.get('proposals',0)
    if result['status']=='LEGAL':n,sc=replay(inp,result);characters+=n;rows.append(dict(name=name,run=k,characters=n,score=sc,valid=True))
    else:rows.append(dict(name=name,run=k,status=result['status'],valid=True))
 eye=read(G/'EYE_INPUT.json')['ciphertext'];laws=read(R/'EYE_LAWS999.json');from osf999_laws import menu
 maps={m['id']:m for m in menu()};capacity_cells=0
 for row in laws['rows']:
  m=maps[row['map']];seen=[set()for _ in range(m['r'])]
  for body,ss in zip(eye,own_states(eye,m)):
   for c,s in zip(body,ss):seen[s].add(c)
  counts=list(map(len,seen));assert counts==row['capacity']['counts']==row['fallback_capacity']['counts'];assert (max(counts)<=row['A'])==(row['capacity']['label']=='CAPACITY_HOLDS');capacity_cells+=len(counts)
 fr=read(R/'FREE_R999.json');partitions=[];duals=[];transfer_proofs=[];fixed_weights=read(R/'DUAL_TRANSFER_PLAN999.json')['weights']
 cohorts=[(f'null{z["index"]}',read(G/'inputs'/f'law_null_{z["index"]}.json')['ciphertext'],z['free'])for z in fr['nulls']]
 cohorts +=[(f'eyeparent{z["index"]}',read(ROOT/z['input_path'])['ciphertext'],z['free'])for z in fr.get('eye_parent_nulls',[])]
 for tag,ct,free in [('eye',eye,fr['eye'])]+cohorts:
  for a,z in free.items():
   if 'partition'not in z:continue
   m=dict(kind='free',map=z['partition'],r=z['upper_bound'],k=1,reset=True);ss=own_states(ct,m);seen=[set()for _ in range(m['r'])]
   for body,srow in zip(ct,ss):
    for c,s in zip(body,srow):seen[s].add(c)
   assert max(map(len,seen))<=int(a);assert z['lower_bound']<=z['upper_bound'];partitions.append(dict(tag=tag,A=int(a),lower=z['lower_bound'],upper=z['upper_bound'],valid=True))
   proof=z.get('exact_census',{});dual=proof.get('dual_certificate')
   if dual:
    path=G/'inputs'/f'classes_{tag}_{a}.bin';assert sha(path)==proof['census_sha256'];maximum=0;count=0
    for lo,hi in struct.iter_unpack('<QQ',path.read_bytes()):
     mask=lo|(hi<<64);weight=0
     while mask:low=mask&-mask;weight+=dual['weights'][low.bit_length()-1];mask-=low
     maximum=max(maximum,weight);count+=1
    assert maximum<=dual['denominator']and sum(dual['weights'])==dual['numerator'];assert(dual['numerator']+dual['denominator']-1)//dual['denominator']<=z['lower_bound']
    # Independently enumerate ALL feasible positive-weight predecessor subsets.
    # Zero-weight nodes cannot increase the maximum; this bypasses the native
    # dominance/maximal-class implementation entirely and proves the dual bound.
    best,visits=independent_weight_max(ct,int(a),dual['weights']);assert best<=dual['denominator']
    duals.append(dict(tag=tag,A=int(a),columns=count,integer_maximum=maximum,independent_all_subset_maximum=best,independent_subset_visits=visits,valid=True))
   transfer=z.get('transferred_integer_certificate')
   if transfer:
    assert digest(fixed_weights)==transfer['weights_sha256'];best,visits=independent_weight_max(ct,int(a),fixed_weights);assert best==transfer['maximum'];assert sum(fixed_weights)==transfer['numerator'];assert(transfer['numerator']+best-1)//best<=z['lower_bound'];transfer_proofs.append(dict(tag=tag,A=int(a),independent_maximum=best,subset_visits=visits,valid=True));clock('recount_integer_bound',tag=tag,A=int(a))
 verdict=read(R/'EYE999_RESULT.json');assert verdict['eye_calls']==0 or read(R/'GATE_RESULT999.json')['label']=='COMPLETE'
 clocks=[json.loads(s)for s in(R/'CLOCK999.jsonl').read_text().splitlines()];statuses=[json.loads(s)for s in(R/'LONGJOB_STATUS999.jsonl').read_text().splitlines()]
 calllog=[json.loads(line)for line in(R/'SOLVER_CALLS999.jsonl').read_text().splitlines()];begins=collections.Counter(z['call_id']for z in calllog if z['event']=='begin');ends=collections.Counter(z['call_id']for z in calllog if z['event']=='end');assert begins==ends and sum(begins.values())==native_calls;assert sum(z['proposals']for z in calllog if z['event']=='end')==proposals
 write(R/'RECOUNT999.json',dict(label='PASS',native_calls=native_calls,control_native_calls=24,all_native_calls_including_controls=native_calls+24,call_log_balanced=True,scored_key_proposals=proposals,independent_reencrypted_characters=characters,original_key_reencrypted_characters=original_characters,free_partition_attempts=partition_attempts,outputs=rows,sealed_cohorts=seals,capacity_cells=capacity_cells,capacity_rows=len(laws['rows']),partitions=partitions,integer_dual_certificates=duals,transferred_integer_certificates=transfer_proofs,raw_eye_law_reads=laws['raw_reads'],eye_decode_calls=verdict['eye_calls'],eye_parent_null_decode_calls=verdict['null_calls'],law_eye_parent_nulls=len(fr.get('eye_parent_nulls',[])),longjob_status_queries=len(statuses),boundary_checks=sum(z['stage'].endswith(('_before','_checkpoint'))for z in clocks),source_sha256=sha(Path(__file__)),method='Separately written state arithmetic and slot decoding; independent Python LM summation, every saved selected/nonselected restart-group output replayed. All original keys also replayed after seal; hidden free maps absent from solver inputs. Native begin/end log reconciles with seals. Every transferred bound independently checks ALL feasible positive-weight subsets in Python. Cached Eye packet used only for identical frozen-count recount; no new map or language fit.'))
 print(canon(dict(calls=native_calls,characters=characters,partitions=len(partitions),duals=len(duals))))
if __name__=='__main__':stage('stage5_independent_recount',main)
