"""Step938 staged campaign; synthetic stages cannot access any Eye packet."""
from m60b_common import *
from m60b_models import encode,draw_key,inverse,tables,STATES,shift_count
from m60b_search import solve
from m60b_nulls import null904
from m60b_frame import map_packet
from m60b_source import fetch
from m60b_screen import passage_details
from m60b_recount import recensus,physical,isomorphic
import subprocess,ctypes as C,numpy as np
OLD=ROOT/'results/marathon60_20261102'
ORDER=['E5','E3','E4','E2','N3','N7','N2','N6','N1']
BOOKS=[35,36,43,55]
NAMES=['named_domain_covered','inverse_trials','full_legal','ngram_rejected','ngram_passed','time_cap','capacity_cap','legal_xor64','legal_sum64','internal_streams','repeated_plaintext_agreement_keys']
def compare(packet,out,pairs=()):
 r=recensus(packet,pairs)
 assert [out['stats'][k] for k in NAMES]==r['stats'][:11],(packet['model'],'counts/fingerprints',out['stats'],r['stats'])
 keyset=lambda cs:sorted((tuple(c['key']),digest(c['plaintext'])) for c in cs)
 assert keyset(out['candidates'])==keyset(r['candidates'])
 assert keyset([out['candidates'][i] for i in out['accepted_indices']])==keyset(r['accepted'])
 chosen=out['candidates'][out['selected']] if out['selected'] is not None else None
 assert (chosen is None)==(r['best'] is None)
 if chosen:assert chosen['key']==r['best']['key'] and chosen['plaintext']==r['best']['plaintext']
 for c in r['accepted']:assert physical(packet['model'],c['key'],c['plaintext'])==packet['ciphertext']
 return r

def stage0():
 checkpoint('stage0_before_pins_replay');start=time.monotonic()
 pkg=read(OLD/'EYE_PACKAGE_FREEZE.json')
 for p,h in pkg['pins'].items():assert sha(ROOT/p)==h
 for filename,field in [('census60.dylib','census_binary_sha256'),('null904.dylib','null_binary_sha256'),('eye_audit60.dylib','audit_binary_sha256'),('lm27.npy','lm_sha256')]:assert sha(G/filename)==pkg[field]
 for bid,h in pkg['training_texts'].items():assert sha(G/'books'/f'text{bid}.txt')==h
 source=map_packet(64317,934200000);key=draw_key('E1',random.Random(934210000));ct=encode('E1',key,source['plaintext']);packet=dict(model='E1',ciphertext=ct)
 path=G/'controls/replay_input.json';write(path,dict(label='GATE_R2_E1_0_PLANT',**packet));assert sha(path)==read(OLD/'GATE_INPUT_COMMITMENT.json')['inputs'][0]['input_sha256']
 out=solve(packet,report_pairs=source['pairs']);write(G/'controls/replay_output.json',out);write(R/'REPLAY_SEAL.json',dict(output_sha256=sha(G/'controls/replay_output.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 old=read(OLD/'generated/outputs/GATE_R2_E1_0_PLANT.json');assert out['stats']==old['stats']
 assert out['candidates']==old['candidates'] and out['accepted_indices']==old['accepted_indices'] and out['selected']==old['selected']
 best=out['candidates'][out['selected']];assert best['plaintext']==source['plaintext'] and physical('E1',best['key'],best['plaintext'])==ct
 write(R/'REPLAY.json',dict(pass_replay=True,correct=1027,legal=out['stats']['full_legal'],admitted=len(out['accepted_indices']),exact_candidate_key_text_features=True,no_eye_array_read=True))
 charge('stage0_pins_replay',time.monotonic()-start);checkpoint('stage0_complete')

def controls():
 checkpoint('stage1_before_independent_controls');start=time.monotonic()
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m60b_recount_native.cpp'),'-o',str(G/'recount60.dylib')],check=True,timeout=60)
 lib=C.CDLL(str(G/'recount60.dylib'));lib.independent_tables938.argtypes=[C.c_int,C.c_int,C.c_void_p];rows=[]
 for mi,m in enumerate(['E1']+ORDER):
  ns=len(STATES[m]);a=np.empty((ns,83,2),np.int32);lib.independent_tables938(int(m[1])+(10 if m[0]=='N' else 0),ns,a.ctypes.data)
  em,nx,iv=tables(m);assert np.array_equal(a[:,:,0],iv),(m,'inverse')
  for s in range(ns):
   for b in range(27):assert a[s,int(em[s,b]),1]==nx[s,b],(m,s,b)
  rng=random.Random(938010000+mi);pt=random_packet(rng);key=draw_key(m,rng);ct=encode(m,key,pt);assert physical(m,key,pt)==ct
  packet=dict(model=m,ciphertext=ct);out=solve(packet);r=compare(packet,out)
  assert out['stats']['full_legal']>0
  write(G/'controls'/f'{m}_full_control.json',dict(packet=packet,out=out,key=key,plaintext=pt))
  rows.append(dict(model=m,states=ns,independent_inverse_cells=ns*83,independent_transition_cells=ns*27,full_legal=out['stats']['full_legal'],all_counts_fingerprints_and_ngram_key_text_sets_agree=True))
 write(R/'CONTROLS.json',dict(pass_controls=True,rows=rows,binary_sha256=sha(G/'recount60.dylib'),no_production_imports_in_independent_decode_loop=True))
 charge('stage1_independent_build_controls',time.monotonic()-start);checkpoint('stage1_controls_complete')

def random_packet(rng):
 # Assign each position by the exact reset-prefix equivalence relation.
 out=[[rng.randrange(27) for _ in range(n)] for n in L]
 for t in range(max(OPEN)+1):
  used={};groups=[]
  for b in range(9):
   group=next((gr for gr in groups if any((i==c and j==b and t<f) or (j==c and i==b and t<f) for c in gr for i,j,f in TREE)),None)
   if group is None:groups.append([b])
   else:group.append(b)
  for gr,val in zip(groups,rng.sample(range(27),len(groups))):
   for b in gr:out[b][t]=val
 validate_framing(out);return out

def equivalence():
 checkpoint('stage1_before_equivalence');start=time.monotonic();models=['E1']+ORDER;rows=[]
 for m in models:
  control=read(G/'controls'/f'{m}_full_control.json');ct=control['packet']['ciphertext'];exclusions={}
  for other in models:
   if other==m:continue
   packet=dict(model=other,ciphertext=ct);out=solve(packet);r=compare(packet,out)
   assert out['status']=='EXHAUSTIVE';exclusions[other]=out['stats']['full_legal']
  rows.append(dict(model=m,witness_path=str((G/'controls'/f'{m}_full_control.json').relative_to(ROOT)),witness_sha256=sha(G/'controls'/f'{m}_full_control.json'),witness_key=control['key'],ciphertext_sha256=digest(ct),other_machine_full_legal_counts=exclusions))
 pairs=[]
 for i,m in enumerate(models):
  for other in models[i+1:]:
   witnesses=[r['model'] for r in rows if (r['model']==m and r['other_machine_full_legal_counts'][other]==0) or (r['model']==other and r['other_machine_full_legal_counts'][m]==0)]
   assert witnesses,(m,other,'no exact non-equivalence witness')
   pairs.append(dict(models=[m,other],label='PROVABLY_NOT_CIPHERTEXT_EQUIVALENT',witnesses=witnesses))
 write(R/'EQUIVALENCE.json',dict(rows=rows,pairs=pairs,all_45_pairs_refuted=True,proof='A legal framed A27 ciphertext in one machine has zero legal preimages in the other over its ENTIRE finite domain. Independent scalar and production counts agree; no language predicate used for membership.',E1_E3='Synchronizing two copied suffixes WITHIN a machine after one letter is not equivalence BETWEEN machines. H_E3(r)-H_E1(r)=4*floor(r/3), not a fixed offset; repeated state changes accumulate nonconstant step differences.'))
 charge('stage1_equivalence',time.monotonic()-start);checkpoint('stage1_equivalence_complete',pairs=len(pairs))

def sources():
 checkpoint('stage1_before_public_sources');rows=[fetch(b) for b in BOOKS];write(R/'SOURCES.json',dict(rows=rows,disjoint_from_927_930_933_934=True,excluded=[11,84,98,161,105,60,62,209,421,120,514,64317,67138,67969,68449]))

def freeze_gate(m,mi):
 doc=(OLD/'GATE_M60_A27.md').read_text()
 binding=f'''# Step938 GATE_M60B_{m} binding\n\nThis is the unchanged934 gate template below with model={m}, public books PG35/36/43/55, source seeds938200000+100*{mi}+i, key seeds938210000+100*{mi}+i, null seeds938220000+100*{mi}+i (i=0..3). Map frame, full finite domain, A27v3, T-only ranking,120s/call,10000 buffer, zero crib,98%+proven equivalence and output seal rules are unchanged. Four904/759 nulls on synthetic parents; failure blocks without reseeding or fallback. One numerical worker,45 total machine minutes and3h awake from20:30:08UTC; stop new gates below90 awake minutes remaining. No Eye array access before committed Stage3 freeze. The inherited934/930 model/book/seed/deadline bindings below are historical and superseded ONLY by these task-required bindings.\n\n'''
 path=R/f'GATE_M60B_{m}.md';path.write_text(binding+doc)
 fr=dict(model=m,index=mi,books=BOOKS,source_seed=938200000+100*mi,key_seed=938210000+100*mi,null_seed=938220000+100*mi,gate_document_sha256=sha(path),before_generation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m60b_*'))},census_sha256=sha(G/'census60.dylib'),independent_sha256=sha(G/'recount60.dylib'),null_sha256=sha(G/'null904.dylib'),lm_sha256=sha(G/'lm27.npy'),sources_sha256=sha(R/'SOURCES.json'))
 write(R/f'GATE_{m}_FREEZE.json',fr);return fr

def gates():
 checkpoint('stage1_before_gates');start=time.monotonic();results=[];costs=[]
 for mi,m in enumerate(ORDER):
  if (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>5400:results.append(dict(model=m,label='QUEUED',reason='less than90 awake minutes remain'));continue
  checkpoint('stage1_before_model',model=m)
  ctl=read(G/'controls'/f'{m}_full_control.json');calls=[]
  for j in range(16):
   out=solve(ctl['packet'],naming=(6806*j//16,6806*(j+1)//16));calls.append(dict(shard=j,seconds=out['seconds'],status=out['status'],stats=out['stats']))
  seconds=sum(c['seconds'] for c in calls);cost=dict(model=m,whole_domain_seconds=seconds,shards=calls,domain=len(STATES[m])*shift_count(m)*6806);costs.append(cost);write(R/'COST.json',dict(rows=costs))
  if seconds>120 or any(c['status']!='EXHAUSTIVE' for c in calls):results.append(dict(model=m,label='GATE_TOO_BIG',whole_domain_seconds=seconds));continue
  fr=freeze_gate(m,mi);manifest=[];certs=[];parents=[]
  for i,bid in enumerate(BOOKS):
   label=f'{m}_{i}';source=map_packet(bid,fr['source_seed']+i);key=draw_key(m,random.Random(fr['key_seed']+i));ct=encode(m,key,source['plaintext']);assert inverse(m,key,ct)==source['plaintext'] and physical(m,key,source['plaintext'])==ct;validate_framing(ct)
   details=passage_details(ct,source['pairs']);null,cert=null904(ct,fr['null_seed']+i)
   assert null is not None,('NULL_BUILD_BLOCKED',m,i,cert)
   cert.update(label=label,certified_before_any_search=True);certs.append(cert)
   for old,new in zip(details,passage_details(null,source['pairs'])):
    a={(x['length'],x['within_passage_start'],x['strength'],x['literal_fraction']) for x in old['matches'] if x['strong']};b={(x['length'],x['within_passage_start'],x['strength'],x['literal_fraction']) for x in new['matches']};assert a<=b
   write(G/'answers'/f'{label}.json',dict(key=key,**source))
   for kind,cipher in [('PLANT',ct),('NULL',null)]:
    name=f'{label}_{kind}';path=G/'inputs'/f'{name}.json';write(path,dict(model=m,ciphertext=cipher));manifest.append(dict(label=name,input_sha256=sha(path),report_pairs=source['pairs']))
   parents.append(dict(label=label,book=bid,source_seed=fr['source_seed']+i,key_seed=fr['key_seed']+i,answer_sha256=sha(G/'answers'/f'{label}.json'),cipher_rich_pairs=sum(d['strong_isomorph'] for d in details),cipher_isomorph_pairs=sum(d['equality_isomorph'] for d in details),pair_trials=18,source_class_sizes=source['source_class_sizes']))
  write(R/f'GATE_{m}_NULL_CERTIFICATES.json',dict(rows=certs));write(R/f'GATE_{m}_INPUT_COMMITMENT.json',dict(inputs=manifest,parents=parents,before_search=True))
  seals=[]
  for row in manifest:
   packet=read(G/'inputs'/f"{row['label']}.json");out=solve(packet,report_pairs=row['report_pairs']);op=G/'outputs'/f"{row['label']}.json";write(op,out);seals.append(dict(label=row['label'],sha256=sha(op),status=out['status']))
  write(R/f'GATE_{m}_OUTPUT_SEAL.json',dict(rows=seals,before_any_answer_reveal=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  results.append(dict(model=m,label='SEALED_UNGRADED'));write(R/'GATE_RESULTS.json',dict(rows=results));checkpoint('stage1_model_sealed',model=m)
 write(R/'ALL_GATE_OUTPUTS_SEAL.json',dict(models=[x['model'] for x in results if x['label']=='SEALED_UNGRADED'],seals={x['model']:sha(R/f"GATE_{x['model']}_OUTPUT_SEAL.json") for x in results if x['label']=='SEALED_UNGRADED'},utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_gate_answer_reveal=True))
 grade_all(results)
 charge('stage1_cost_generation_gates',time.monotonic()-start);checkpoint('stage1_complete',models=len(results))

def grade_all(results):
 assert read(R/'ALL_GATE_OUTPUTS_SEAL.json')['before_any_gate_answer_reveal'];final=[]
 for status in results:
  if status['label']!='SEALED_UNGRADED':final.append(status);continue
  m=status['model']
  rows=[]
  for i in range(4):
   answer=read(G/'answers'/f'{m}_{i}.json');row=dict(index=i)
   for kind in ['PLANT','NULL']:
    out=read(G/'outputs'/f'{m}_{i}_{kind}.json');row[kind.lower()]=dict(status=out['status'],legal=out['stats']['full_legal'],admitted=len(out['accepted_indices']))
    if kind=='PLANT':
     c=out['candidates'][out['selected']] if out['selected'] is not None else None;correct=sum(x==y for b,z in zip(answer['plaintext'],c['plaintext']) for x,y in zip(b,z)) if c else 0;ct=read(G/'inputs'/f'{m}_{i}_PLANT.json')['ciphertext'];equiv=physical(m,c['key'],c['plaintext'])==ct if c else False
     row.update(correct=correct,total=1027,accuracy=correct/1027,exact_reencryption=equiv,qualifies=correct/1027>=.98 and equiv and out['status']=='EXHAUSTIVE',selected_key=c['key'] if c else None)
   rows.append(row)
  passes=sum(r['qualifies'] for r in rows);nulls=[r['null']['admitted'] for r in rows];caps=sum(r[k]['status']!='EXHAUSTIVE' for r in rows for k in ['plant','null']);label='INCOMPLETE' if caps else 'GATE_PASSES' if passes>=3 and not any(nulls) else 'GATE_FAILS'
  result=dict(model=m,label=label,qualifying=passes,correct=[r['correct'] for r in rows],null_admitted=nulls,caps=caps,rows=rows,independent_recount_pending=True);write(R/f'GATE_{m}_RESULT.json',result);final.append(result);write(R/'GATE_RESULTS.json',dict(rows=final));checkpoint('stage1_model_complete',model=m,label=label,correct=result['correct'],null_admitted=nulls)
 write(R/'GATE_RESULTS.json',dict(rows=final))

def recount():
 checkpoint('stage2_before_recount');start=time.monotonic();results=read(R/'GATE_RESULTS.json');allrows=[]
 for result in results['rows']:
  m=result['model']
  if result['label'] not in ['GATE_PASSES','GATE_FAILS']:continue
  rows=[]
  try:
   manifest=read(R/f'GATE_{m}_INPUT_COMMITMENT.json');seal=read(R/f'GATE_{m}_OUTPUT_SEAL.json')
   for row in manifest['inputs']:
    ip=G/'inputs'/f"{row['label']}.json";op=G/'outputs'/f"{row['label']}.json";assert sha(ip)==row['input_sha256'] and sha(op)==next(s['sha256'] for s in seal['rows'] if s['label']==row['label']);packet=read(ip);out=read(op);r=compare(packet,out,row['report_pairs']);rr=dict(label=row['label'],full_legal=r['stats'][2],admitted=len(r['accepted']),all_counts_two_fingerprints_and_key_text_sets_agree=True,all_admitted_independently_reencrypted=True)
    if row['label'].endswith('PLANT'):
     answer=read(G/'answers'/f"{row['label'][:-6]}.json");assert physical(m,answer['key'],answer['plaintext'])==packet['ciphertext'];rr['correct']=sum(x==y for b,z in zip(answer['plaintext'],r['best']['plaintext']) for x,y in zip(b,z)) if r['best'] else 0;assert rr['correct']==result['correct'][int(row['label'].split('_')[1])]
    rows.append(rr)
   for cert in read(R/f'GATE_{m}_NULL_CERTIFICATES.json')['rows']:certify_again(cert,read(G/'inputs'/f"{cert['label']}_PLANT.json")['ciphertext'],read(G/'inputs'/f"{cert['label']}_NULL.json")['ciphertext'])
   result['independent_recount_pending']=False;result['independent_recount_passes']=True
  except Exception as e:result['label']='FAILED_CONTROL';result['independent_recount_passes']=False;result['fault']=repr(e)
  write(R/f'GATE_{m}_RECOUNT.json',dict(model=m,pass_recount=result['independent_recount_passes'],rows=rows));write(R/f'GATE_{m}_RESULT.json',result);allrows.extend(rows);checkpoint('stage2_model_complete',model=m,label=result['label'])
 write(R/'GATE_RESULTS.json',results);write(R/'RECOUNT.json',dict(rows=allrows,all_agree=all(r.get('independent_recount_passes',True) for r in results['rows']),production_imports_in_decode_loop=False))
 charge('stage2_recount',time.monotonic()-start);checkpoint('stage2_complete')

def certify_again(cert,parent,child):
 validate_framing(parent);validate_framing(child);assert parent!=child
 perm=cert['permutation'];assert sorted(perm)==list(range(83))
 for b in range(9):assert collections.Counter(parent[b])==collections.Counter(child[b]) and parent[b][:OPEN[b]+1]==child[b][:OPEN[b]+1] and all(x!=y for x,y in zip(child[b],child[b][1:]))
 for h in cert['witnesses']:
  i,j=h['body_pair'];s,t=h['starts'];n=h['length'];a=child[i][s:s+n];b=child[j][t:t+n];assert isomorphic(a,b) and n-len(set(a))==h['repeat_strength'] and sum(x==y for x,y in zip(a,b))==h['literal']
  for body,start in [(i,s),(j,t)]:assert child[body][start:start+n]==[perm[x] for x in parent[body][start:start+n]]
  for body,pos in [(i,s-1),(i,s+n),(j,t-1),(j,t+n)]:
   if 0<=pos<L[body]:assert child[body][pos]==parent[body][pos]

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['stage0','controls','equivalence','sources','gates','recount']);a=p.parse_args();globals()[a.stage]()
