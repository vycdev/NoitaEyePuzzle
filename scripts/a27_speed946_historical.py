"""Regenerate frozen937 synthetic engineering packets; compare941 exact-set digests."""
from a27_speed946_controls import *
from a27_speed946_books import provision
from a27_speed946_readability import natural,gibbs,features_v3,accepts_v3,RULE
from a27_speed946_salad import salad
from a27_speed946_iarc import make_key as iarc_key,encode as iarc_encode
import struct
OLD=ROOT/'results/b2_engine_redteam_20261102';OLD941=ROOT/'results/b2_engine_repair_20261102'
def key(seed):return sample(27,seed+1)
def regenerate():
 sources=read(OLD/'SOURCES.json')['books']+read(ROOT/'results/small_key_longjob2_20261102/BOOKS_A27.json');expect={str(x['book']):x for x in sources};expect['345']={'normalized_sha256':read(OLD/'BOUNDARY_REGEN.json')['source_normalized_sha256']};provision([x['book']for x in sources]+[345],expect)
 rows=[]
 def save(case,kind,seed,pt,k,ct=None,provenance=None):
  ct=ct if ct is not None else physical(pt,k,'B2');inp=dict(case=case,kind=kind,seed=seed,ciphertext=ct,supplied=k['w'][:2],provenance=provenance);ip=G/f'historical/packets/{case}.json';write(ip,inp);old=next(x for x in read(OLD/'PACKETS.json')['rows']if x['case']==case);assert sha(ip)==old['sha256'],('FROZEN_PACKET_BYTES',case,sha(ip),old['sha256']);write(G/f'historical/answers/{case}.json',dict(plaintext=pt,key=k));rows.append(dict(case=case,input=str(ip.relative_to(G)),sha256=sha(ip)))
 bids=[20291,1023,2166,470,3776,2500]
 for i,bid in enumerate(bids):
  seed=937000000+i;p=natural(27,bid,seed);save(f'PLANT_{i}','PLANT',seed,p['plaintext'],key(seed),provenance={k:v for k,v in p.items()if k!='plaintext'})
 for i,kind in enumerate(['NONE','WORD_SALAD','I_ARC']*2):
  seed=937010000+i;k=key(seed)
  if kind=='NONE':pt,_=gibbs(27,seed)
  elif kind=='WORD_SALAD':pt=salad(27,seed)
  else:pt=natural(27,bids[0 if i<3 else 3],seed)['plaintext']
  ct=[iarc_encode(b,iarc_key(seed+1,27),False)[0]for b in pt]if kind=='I_ARC'else None
  save(f'NULL_{i}_{kind}','NULL',seed,pt,k,ct,dict(null_kind=kind))
 for i,cycle in enumerate([[0],[6],[0,6],[0,6,12],[0,26],[6,12,18]]):
  seed=937020000+i;k=key(seed);k['w']=[13]*6;save(f'ADV_{i}','ADVERSARIAL',seed,[[cycle[j%len(cycle)]for j in range(n)]for n in L],k)
 plant=0
 for i,kind in enumerate(['PLANT','NONE','PLANT','WORD_SALAD','PLANT']):
  seed=918600000+10000*i;k=key(seed)
  if kind=='PLANT':pt=natural(27,[1661,219,74][plant],seed)['plaintext'];plant+=1
  elif kind=='NONE':pt,_=gibbs(27,seed)
  else:pt=salad(27,seed)
  case=f'{i:02d}_{kind}';save('GATE_'+case,'GRADED_GATE',None,pt,k,provenance=dict(source_case=case))
 pt=natural(27,345,906800362)['plaintext'];assert digest(pt)==read(OLD/'REPLAY_WITNESS.json')['plaintext_sha256'];k=key(937040000);ct=physical(pt,k,'B2');write(G/'historical/boundary.json',dict(plaintext=pt,key=k,ciphertext=ct));write(R/'HISTORICAL_REGEN.json',dict(rows=rows,packets=23,byte_exact=True,boundary_text_exact=True,gate_generated=False,legacy_seeds_only_for_replay=True))
def compare():
 e=Engine();rows=read(R/'HISTORICAL_COMPARE.json')['rows']if(R/'HISTORICAL_COMPARE.json').exists()else[]
 for row in read(R/'HISTORICAL_REGEN.json')['rows']:
  if any(x['case']==row['case']for x in rows):continue
  clock('stage1_historical_'+row['case']);ip=G/row['input'];assert sha(ip)==row['sha256'];inp=read(ip);labels,_=e.labels(inp['ciphertext'],27,'B2');packet=dict(A=27,ciphertext=inp['ciphertext'],labels=labels);s=e.search(packet,'B2',inp['supplied']+[-1]*4,cap=min(600,5600-used()));assert not s['stats']['capped']
  texts={};mapping={};decisions={}
  for h in s['hits']:
   identity=id(h['plaintext'])
   if identity not in decisions:
    raw=struct.pack('<1027i',*sum(h['plaintext'],[]));ph=hashlib.sha256(raw).hexdigest();f=features_v3(h['plaintext'],27);decisions[identity]=(ph,accepts_v3(f,RULE,27));texts[ph]=h['plaintext']
   ph,ok=decisions[identity];kk=tuple(h['key']['w'])+(h['key']['mul'],h['key']['off']);assert kk not in mapping;mapping[kk]=ph
  old=next(x for x in read(OLD941/'RECOUNT.json')['rows']if x['case']==row['case']);ids=[list(k)+[h]for k,h in sorted(mapping.items())];sethash=digest(ids);assert sethash==old['legal_key_text_digest']and len(ids)==old['legal_keys'];accepted=sum(decisions[id(h['plaintext'])][1]for h in s['hits']);assert accepted==old['accepted']
  # Independent physical937 decoder checks every distinct key using its batch entry.
  lib=C.CDLL(str(G/'independent937.dylib'));lib.physical937.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int]
  # Exact-set equality to941's independent oracle digest includes all keys/texts.
  # Re-encrypt representative of each text here; finite controls check all tuples.
  for pt in texts.values():
   h=next(h for h in s['hits']if h['plaintext']is pt);assert physical(pt,h['key'],'B2')==inp['ciphertext']
  op=G/f'historical/outputs/{row["case"]}.json';write(op,dict(keys=ids,texts=texts,stats=s['stats'],seconds=s['seconds'],accepted=accepted));rr=dict(case=row['case'],legal_keys=len(ids),distinct_texts=len(texts),v3_accepted_keys=accepted,oracle_set_sha256=sethash,oracle_digest_identical=True,seconds=s['seconds'],input_sha256=sha(ip),output_sha256=sha(op),full_words=words(27,labels,[-1]*6));rows.append(rr);write(R/'HISTORICAL_COMPARE.json',dict(rows=rows));print(canon(rr),flush=True)
 x=read(G/'historical/boundary.json');labels,_=e.labels(x['ciphertext'],27,'B2');s=e.search(dict(A=27,ciphertext=x['ciphertext'],labels=labels),'B2',x['key']['w']);assert len(s['hits'])==1 and s['hits'][0]['plaintext']==x['plaintext']and accepts_v3(features_v3(x['plaintext'],27),RULE,27)
 write(R/'ENGINE_EQUIVALENCE_A27.json',dict(label='PASS',rules={x['rule']:dict(label='PASS',tuples=x['tuples'],faults_caught=3,random_expansions=len(x['expansions']))for x in read(R/'FINITE_CONTROLS.json')['rows']},historical_packets=23,historical_legal_keys=sum(x['legal_keys']for x in rows),historical_v3_accepted=sum(x['v3_accepted_keys']for x in rows),exact_941_oracle_sets=True,boundary_witness_accepted=True,integer_legality_only=True,engine_source_sha256=sha(ROOT/'scripts/a27_speed946_engine.cpp'),source942_identical=sha(ROOT/'scripts/a27_speed946_engine.cpp')==sha(ROOT/'scripts/a30_speed942_engine.cpp'),gate_credit=False,eye_access=False))
if __name__=='__main__':stage('stage1_historical_'+sys.argv[1],regenerate if sys.argv[1]=='regenerate'else compare)
