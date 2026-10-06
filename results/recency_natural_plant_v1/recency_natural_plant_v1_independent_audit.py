import hashlib, json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
PUB=OUT/'recency_natural_plant_v1_PUBLIC_CIPHERTEXT_ONLY.json'
TRU=OUT/'recency_natural_plant_v1_TRUTH_SEPARATE_DO_NOT_SUPPLY.json'
sha=lambda b: hashlib.sha256(b).hexdigest()
pub=json.loads(PUB.read_text(encoding='utf-8'))
tru=json.loads(TRU.read_text(encoding='utf-8'))
assert pub['status']=='FIXED_REPLAY_PASS' and tru['status']=='PRIVATE_TRUTH_SEPARATE'
assert len(pub['cases'])==len(tru['cases'])==2
checks=[]
for p,t in zip(pub['cases'],tru['cases']):
    assert p['language']==t['language']
    cipher=p['ciphertext']['bodies']; key=t['key_label_to_plain_character']; plain=t['plain_bodies']
    assert len(key)==83 and len(set(x for x in key if x is not None))>=1
    assert [len(x) for x in cipher]==[x['length'] for x in p['target']['bodies']] and [len(x) for x in plain]==[x['length'] for x in p['target']['bodies']]
    decoded=[[key[x] for x in body] for body in cipher]
    assert decoded==[list(x) for x in plain]
    target=''.join(plain)
    assert len(target)==914 and sha(target.encode('utf-8'))==p['target']['sha256_utf8']
    assert sha(json.dumps(cipher,separators=(',',':')).encode('ascii'))==p['ciphertext']['sha256_canonical_json']
    labels=set(x for body in cipher for x in body)
    assert labels==set(range(83)) and len(labels)==p['allocation']['label_coverage_count']==83
    for body in cipher:
        last={}
        for label in body:
            ch=key[label]
            assert last.get(ch)!=label
            last[ch]=label
    assert p['allocation']['pool_sizes']=={ch:sum(1 for x in key if x==ch) for ch in p['allocation']['present_characters']}
    checks.append({'language':p['language'],'literal_key_replay':'PASS','target_sha256':p['target']['sha256_utf8'],
       'cipher_sha256':p['ciphertext']['sha256_canonical_json'],'observed_labels':len(labels),'target_characters':len(target)})
error_log={
 'disclosed_generation_errors':[
  {'attempt':1,'error':'Local marker regex was over-escaped, so no Gutenberg envelope matched.','impact':'No fixture outputs were written; source hash pins remained unchanged.'},
  {'attempt':2,'error':'The first regex correction retained double escaping and again matched no Gutenberg envelope.','impact':'No fixture outputs were written; source hash pins remained unchanged.'}],
 'resolution':'Corrected marker regex to match literal asterisk lines and reran the fixed target construction successfully.'}
with (OUT/'recency_natural_plant_v1_EXECUTION_ERRORS.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(error_log,f,indent=2); f.write('\n')
script=OUT/'recency_natural_plant_v1.py'
receipt={'status':'INDEPENDENT_AUDIT_PASS','checks':checks,
 'pinned_sources':[
  {'path':'data/reference_texts/kalevala_english_pg5186.txt','expected_sha256':'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','actual_sha256':sha((ROOT/'data/reference_texts/kalevala_english_pg5186.txt').read_bytes())},
  {'path':'data/reference_texts/kalevala_finnish_pg7000.txt','expected_sha256':'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','actual_sha256':sha((ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt').read_bytes())}],
 'artifact_sha256':{'builder_script':sha(script.read_bytes()),'public_ciphertext_only':sha(PUB.read_bytes()),
   'truth_separate_do_not_supply':sha(TRU.read_bytes()),'started_receipt':sha((OUT/'recency_natural_plant_v1_STARTED.json').read_bytes())},
 'interpretation':'Full known-text scoring can validate every observed label mapping and the complete fixed target text. Any codebook entries absent from a target remain unidentifiable; this target happens to expose all 83 labels.',
 'source_window_policy':'Normalized NFC-uppercase alphabet-filtered Gutenberg inner text; take exactly 914 codepoints from floor(0.8*N), split by fixed lengths; no resampling.',
 'errors_record':'recency_natural_plant_v1_EXECUTION_ERRORS.json'}
with (OUT/'recency_natural_plant_v1_INDEPENDENT_AUDIT.json').open('x',encoding='utf-8',newline='\n') as f: json.dump(receipt,f,ensure_ascii=False,indent=2); f.write('\n')
assert all(x['actual_sha256']==x['expected_sha256'] for x in receipt['pinned_sources'])
print(json.dumps(receipt,ensure_ascii=False,indent=2))

