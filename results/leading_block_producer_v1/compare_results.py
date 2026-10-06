"""Compare the producer and root's frozen leading-block full-menu results."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'results/leading_block_producer_v1'
OUT=BASE/'comparison_v1'
OURS=BASE/'attempt_03/actual/RESULT.json'
ROOT_RESULT=ROOT/'results/leading_block_root_actual_v1/result.json'
PRODUCER=BASE/'producer.py'
ROOT_SOURCE=ROOT/'scripts/leading_block_framing_audit.py'
BODY_NAMES=('east1','west1','east2','west2','east3','west3','east4','west4')

def sha(b): return hashlib.sha256(b).hexdigest()
def filehash(p): return sha(Path(p).read_bytes())
def read(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with Path(p).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(x,f,indent=2); f.write('\n')

def main():
    OUT.mkdir(exist_ok=False)
    pins={'comparator_source_sha256':filehash(__file__),'producer_source_sha256':filehash(PRODUCER),
      'root_source_sha256':filehash(ROOT_SOURCE),'producer_result_path':str(OURS.relative_to(ROOT)),
      'producer_result_sha256':filehash(OURS),'root_result_path':str(ROOT_RESULT.relative_to(ROOT)),
      'root_result_sha256':filehash(ROOT_RESULT)}
    save(OUT/'STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),**pins,
      'scope':'Read-only comparison of two completed scanners; no input file read.',
      'comparison_fields':['input digest','body order','settings count','full-vector stream digest','minimum support','first argmin','full minimum vector','support<=30 count']})
    ours=read(OURS); other=read(ROOT_RESULT)
    checks=[]
    for i,name in enumerate(BODY_NAMES):
        a=ours['body_results'][i]; b=other['bodies'][i]
        fa=a['first_argmin']; fb=b['first_argmin']
        row={'name':name,'body_order_equal':a['name']==b['name']==name,
          'settings_equal':a['settings_completed']==b['settings']==6*a['n']*(a['n']+1),
          'full_vector_stream_digest_equal':a['vectors_digest_sha256']==b['vector_stream_sha256'],
          'minimum_support_equal':a['minimum_support']==b['minimum_support'],
          'first_argmin_equal':(fa['permutation']==fb['permutation'] and fa['reverse']==fb['reverse'] and
             fa['period']==fb['period'] and fa['q']==fb['phase']),
          'full_minimum_vector_equal':a['minimum_vector']==fb['vector'],
          'support_le30_equal':a['support_le30_count']==b['support_le30_count']}
        checks.append(row)
    result={'status':'PASS_EXACT_CROSS_IMPLEMENTATION_MATCH' if all(all(v for k,v in x.items() if k!='name') for x in checks) else 'MISMATCH',
      'producer_status':ours['status'],'root_status':other['status'],
      'producer_input_sha256':ours['input_sha256'],'root_input_sha256':other['input_sha256'],
      'input_digest_equal':ours['input_sha256']==other['input_sha256'],
      'producer_total_settings':sum(x['settings_completed'] for x in ours['body_results']),
      'root_total_settings':other['settings_checked'],'per_body':checks,
      'all_eight_full_stream_digests_match':all(x['full_vector_stream_digest_equal'] for x in checks),
      'all_eight_minima_and_first_vectors_match':all(x['minimum_support_equal'] and x['first_argmin_equal'] and x['full_minimum_vector_equal'] for x in checks),
      'scope':'Exact agreement under declared q-leading-short-block model; no decoder or plaintext recovered.'}
    save(OUT/'RESULT.json',result)
    save(OUT/'COMPLETION.json',{'status':result['status'],'result_sha256':filehash(OUT/'RESULT.json'),
      'producer_result_sha256':pins['producer_result_sha256'],'root_result_sha256':pins['root_result_sha256']})
    print(json.dumps(result))

if __name__=='__main__': main()
