from __future__ import annotations
import hashlib, itertools, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
INPUT=ROOT/'scratch/luna_first_eight_input_v1.json'
EXPECTED='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
OUT=Path(__file__).resolve().parent

def digest(raw): return hashlib.sha256(raw).hexdigest()

def first_repeat(rows,a,b):
    # Return first adjacent equal labels after projection to this pair.
    for body_index,row in enumerate(rows):
        previous_label=None
        previous_position=None
        for position,label in enumerate(row):
            if label!=a and label!=b: continue
            if label==previous_label:
                return {'body_index':body_index,'left_position':previous_position,
                        'right_position':position,'repeated_label':label,
                        'other_pair_label':b if label==a else a}
            previous_label=label
            previous_position=position
    return None

def analyze(rows):
    labels=list(range(83))
    compatible={label:set() for label in labels}
    conflicts=[]
    for a,b in itertools.combinations(labels,2):
        witness=first_repeat(rows,a,b)
        if witness is None:
            compatible[a].add(b); compatible[b].add(a)
        else:
            conflicts.append({'pair':[a,b],**witness})
    # Independent set in compatibility graph, greedily favoring labels with
    # most incompatibilities; this is independent of root's forced-start scan.
    chosen=[]
    order=sorted(labels,key=lambda x:(len(compatible[x]),x))
    for x in order:
        if all(y not in compatible[x] for y in chosen):
            chosen.append(x)
    chosen=sorted(chosen)
    selected_witnesses=[w for w in conflicts if w['pair'][0] in chosen and w['pair'][1] in chosen]
    if len(selected_witnesses)!=len(chosen)*(len(chosen)-1)//2:
        raise AssertionError('selected witness is not pairwise incompatible')
    for w in selected_witnesses:
        body=rows[w['body_index']]
        i,j=w['left_position'],w['right_position']
        if not (i<j and body[i]==body[j]==w['repeated_label']):
            raise AssertionError('bad pair witness endpoint')
        if w['other_pair_label'] in body[i+1:j]:
            raise AssertionError('pair witness has intervening counterpart')
    return {'labels':labels,'compatible_edges':sum(map(len,compatible.values()))//2,
            'adjacency':{str(x):sorted(compatible[x]) for x in labels},
            'incompatible_pairs':conflicts,'independent_set':chosen,
            'required_pools_at_least':len(chosen),
            'selected_pair_witnesses':selected_witnesses,'optimality_claimed':False}

def main():
    started=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8-sig'))
    if digest(Path(__file__).read_bytes())!=started['independent_driver_sha256']:
        raise ValueError('independent driver hash changed after freeze')
    raw=INPUT.read_bytes()
    observed_hash=digest(raw)
    if observed_hash!=EXPECTED or observed_hash!=started['input_sha256_from_brief']:
        raise ValueError('input digest mismatch')
    obj=json.loads(raw.decode('utf-8-sig'))
    rows0=obj['body_rows']
    names=[name for name,_ in rows0]
    lengths=[len(row) for _,row in rows0]
    if names!=NAMES or lengths!=LENGTHS: raise ValueError('body menu mismatch')
    rows=[row for _,row in rows0]
    if any(type(v) is not int or v<0 or v>=83 for row in rows for v in row):
        raise ValueError('invalid label')
    observed={v for row in rows for v in row}
    if observed!=set(range(83)): raise ValueError('not all 83 labels observed')
    result=analyze(rows)
    result.update(status='COMPLETE_NECESSARY_BOUND',input_sha256=observed_hash,
                  body_names=names,body_lengths=lengths,event_count=sum(lengths),
                  labels_observed=len(observed),
                  rule='Pair can share a pool only if its per-body projection has no equal adjacent labels; count difference<=1 follows from this alternation.')
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    completion={'status':'COMPLETE_INDEPENDENT','input_sha256':observed_hash,
                'result_sha256':digest((OUT/'result.json').read_bytes()),
                'required_pools_at_least':result['required_pools_at_least'],
                'compatible_edges':result['compatible_edges'],
                'independent_set':result['independent_set'],
                'body_lengths':lengths,'event_count':sum(lengths),
                'optimality_claimed':False}
    (OUT/'COMPLETION.json').write_text(json.dumps(completion,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:completion[k] for k in ('status','required_pools_at_least','compatible_edges','independent_set')}))
if __name__=='__main__':main()

