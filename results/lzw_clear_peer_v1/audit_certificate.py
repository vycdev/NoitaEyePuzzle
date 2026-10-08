"""Brute-force audit the saved minimum empty-intersection certificates."""
import itertools, json, hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
rp=HERE/'RESULT_v2.json'
result=json.loads(rp.read_text(encoding='utf-8'))
reports={}
for direction, data in result['directions'].items():
    windows=data['window_records']; menu=set(result['menu'])
    saved=data['minimum_empty_intersection_certificate']
    saved_ids={(w['body'],w['pair'][0],w['pair'][1],w['first'],w['repeat']) for w in saved}
    # Match saved certificate members to indices in the complete interval list.
    indices=[]
    for w in saved:
        idx=next(i for i,x in enumerate(windows) if (x['body'],x['pair'][0],x['pair'][1],x['first'],x['repeat']) ==
                 (w['body'],w['pair'][0],w['pair'][1],w['first'],w['repeat']))
        indices.append(idx)
    running=menu.copy(); steps=[]
    for i in indices:
        running &= set(windows[i]['labels'])
        steps.append({'window_index':i,'body':windows[i]['body'],'pair':windows[i]['pair'],
          'first':windows[i]['first'],'repeat':windows[i]['repeat'],'data_window':[windows[i]['lo'],windows[i]['hi']],
          'intersection_after_this_window':sorted(running)})
    assert not running
    minimum=None
    for k in range(1,len(windows)+1):
        found=None
        for combo in itertools.combinations(range(len(windows)),k):
            inter=menu.copy()
            for i in combo: inter &= set(windows[i]['labels'])
            if not inter:
                found=combo; break
        if found is not None:
            minimum={'cardinality':k,'one_minimum_index_set':list(found)}
            break
    assert minimum and minimum['cardinality']==len(saved)
    reports[direction]={'saved_certificate_cardinality':len(saved),'brute_force_minimum':minimum,
      'intersection_trace':steps,'independently_verified_empty':True}
out={'status':'PASS','method':'enumerate all subsets by increasing cardinality of the full interval-window list',
 'peer_result_sha256':hashlib.sha256(rp.read_bytes()).hexdigest(),'directions':reports}
(HERE/'CERTIFICATE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('certificate audit PASS', {d:r['brute_force_minimum']['cardinality'] for d,r in reports.items()})
