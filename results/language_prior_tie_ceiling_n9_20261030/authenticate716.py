from common import *
from fractions import Fraction as F
import collections,itertools,math

def source_rows():
    s=json.loads((FAST/'STAGE3.json').read_text())['pooled']['rows']
    n7=json.loads((N7/'STAGE1.json').read_text())['samples']['POS']['rows']
    return [(9,OLD if r['stem'].startswith('547') else FAST,r) for r in s]+[(7,N7,r) for r in n7]

def authenticate():
    clock('stage1_before_authentication');records=[];pins={};counts=collections.Counter();sizes=[]
    for root in (FAST,OLD,N7):
        m=root/'GENERATED_MANIFEST.json';pins[str(m.relative_to(REPO))]=digest(m)
    manifests={root:{r['path']:r for r in json.loads((root/'GENERATED_MANIFEST.json').read_text())['files']} for root in (FAST,OLD,N7)}
    for n,root,ref in source_rows():
        stem=ref['stem'];files=[]
        for sub in [f'generated/solver/{stem}.{s}' for s in ('input.json','catalogue.json','output.json','native')]+[f'generated/evaluator/{stem}.answer.json','generated/language_model.json']:
            f=root/sub;m=manifests[root][sub];assert f.stat().st_size==m['bytes'] and digest(f)==m['sha256'],str(f)
            files.append(dict(path=str(f.relative_to(REPO)),**{k:m[k] for k in ('bytes','sha256')}))
        out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());ans=json.loads((root/f'generated/evaluator/{stem}.answer.json').read_text())
        truth=canon(x for b in ans['plaintext'] for x in b);rows=out['rows'];maximum=max(F(r['A_weight']) for r in rows)
        top=[i for i,r in enumerate(rows) if F(r['A_weight'])==maximum];ti=next(i for i,r in enumerate(rows) if r['plaintext']==truth);assert ti in top
        eligible=[i for i in top if any(min(sum(a!=p[b] for a,b in zip(rows[i]['plaintext'],rows[j]['plaintext'])) for p in itertools.permutations(range(3)))>len(truth)/50 for j in top)]
        assert ti in eligible
        chosen=min((i for i,r in enumerate(rows) if r['B2_log2'] is not None),key=lambda i:(-rows[i]['B2_log2'],rows[i]['plaintext']))
        win=chosen==ti;assert win==ref['win'];counts[n]+=win
        distances=[min(sum(a!=p[b] for a,b in zip(truth,rows[i]['plaintext'])) for p in itertools.permutations(range(3))) for i in top]
        record=dict(n=n,stem=stem,root=str(root.relative_to(REPO)),files=files,classes=len(rows),positive=sum(F(r['A_weight'])>0 for r in rows),top_indices=top,eligible_indices=eligible,truth_index=ti,B2_index=chosen,win=win,distances=distances)
        records.append(record);sizes.append(record['positive'])
    assert len(records)==100 and dict(counts)=={9:40,7:26}
    result=dict(status='PASS',records=records,manifest_pins=pins,recounts={'N9':[counts[9],60],'N7':[counts[7],40]},all_top_eligible=all(r['top_indices']==r['eligible_indices'] for r in records),positive_class_counts=dict(collections.Counter(sizes)),checkpoint=clock('stage1_authentication_checkpoint'))
    save('AUTHENTICATION.json',result)
    print({k:result[k] for k in ('status','recounts','all_top_eligible','positive_class_counts')},flush=True)
    return result
if __name__=='__main__':authenticate()
