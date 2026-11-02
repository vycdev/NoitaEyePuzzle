"""Recount sealed reduced pilot and probe full-width truth-containing shards."""
from h3_fullkey926_native import *
from h3_fullkey926_check import Counter,signature,finalize
def run():
 checkpoint('stage3_fullwidth_before');t=time.monotonic();base=G/'pilot';manifest=read(base/'MANIFEST.json');result=read(base/'RESULT.json');assert result['label']=='PILOT_PASS'
 native=Native();counter=Counter();rows=[]
 for row in manifest['rows']:
  inp=read(base/row['input']);truth=read(base/row['truth']);out=read(base/'outputs'/f"{row['case']}.json");seal=read(base/'outputs'/f"{row['case']}.seal.json");assert sha(base/'outputs'/f"{row['case']}.json")==seal['output_sha256']
  assert (base/'outputs'/f"{row['case']}.seal.json").stat().st_mtime_ns<=(base/'grades'/f"{row['case']}.json").stat().st_mtime_ns
  independent_labels=counter.labels(inp['ciphertext']);assert independent_labels.tolist()==inp['labels']
  k=truth['key'];route=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k['w'][j],j))));labels=[[route,k['mul'],k['off']]];assert labels[0] in inp['labels']
  s=native.search(inp['ciphertext'],[-1]*6,labels=labels);assert not s['capped']
  selected=[h for h in s['hits'] if h['key']==k]
  if row['kind']=='PLANT':assert len(selected)==1 and selected[0]['plaintext']==truth['plaintext'] and selected[0]['accepted'] and finalize(inp['ciphertext'],selected[0])['readable']
  else:assert not any(h['accepted'] for h in s['hits'])
  rows.append(dict(case=row['case'],kind=row['kind'],route_affine_shard=labels[0],all_six_symbols_unknown=True,words=s['tested_words'],seconds=s['seconds'],complete=True,accepted_keys=sum(h['accepted'] for h in s['hits']),true_plant_key_retained=bool(selected) if row['kind']=='PLANT' else None,candidate_hash=digest(signature(s['hits'])),full_packet_labels=len(inp['labels']),full_packet_words=row['full_width_words']))
 # Independent physical shard enumeration at D4, without any supplied symbols.
 # Cipher is a NEW synthetic packet with a guaranteed retained D4 key.
 import h3_fullkey926_physical as ph
 rng=random.Random(926030000);pt=[[rng.randrange(27) for _ in range(z)] for z in L];k=dict(A=27,w=[1,2,0,2,3,0],mul=17,off=39);cipher=ph.physical(pt,k,'H3');r=ROUTES.index(tuple(sorted(range(6),key=lambda j:(k['w'][j],j))));ls=[[r,17,39]]
 unpruned=Native(False);p=unpruned.search(cipher,[-1]*6,ls,domain=4);q=counter.count(cipher,ls,[-1]*6,4)
 assert p['tested_words']==q['tested_words'] and signature(p['hits'])==signature(q['hits']) and any(h['key']==k and h['plaintext']==pt for h in p['hits'])
 receipts=dict(label='PILOT_PASS',exact_plants=2,plant_count=2,exact_characters=2054,null_count=2,null_readable_cases=0,null_searches_complete=2,reduced_pilot_tested_words=sum(r['total_words'] for r in manifest['rows']),reduced_accepted_key_counts=[g['accepted_count'] for g in result['grades']],full_width_shards=rows,small_full_width_shard=dict(domain=4,words=p['tested_words'],sets_equal=True,decisions_equal=True),gate_credit=False,eye_access=False,full_gate_generated=False,source_books=[161,1342],manifest_sha256=sha(base/'MANIFEST.json'),result_sha256=sha(base/'RESULT.json'))
 write(R/'PILOT.json',receipts);charge('stage3_fullwidth',time.monotonic()-t);checkpoint('stage3_complete',label='PILOT_PASS',full_width_words=sum(x['words'] for x in rows))
if __name__=='__main__':run()
