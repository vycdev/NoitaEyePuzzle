"""Audit both sides of positive equivalence witnesses after output sealing."""
from cr1242_run import *

if __name__=='__main__':
    name=sys.argv[1];seal=load(OUT/f'SEAL_{name}1242.json','certificate audit requires completed output seal')
    cohort=load(GEN/f'cohort_{name}.json');s=spec();rows=[]
    sealed={row['output']:row['sha256'] for row in seal['rows']}
    for r in cohort:
        path=GEN/'outputs'/f"{r['label']}.json"
        raw=read(path,'sealed selected leaf certificate audit')
        assert hashlib.sha256(raw).hexdigest()==sealed[str(path.relative_to(ROOT))]
        o=json.loads(raw)
        if o['status']!='SAT':continue
        truth=load(r['answer'],'post-seal evaluator certificate audit')
        assert hashlib.sha256((ROOT/r['answer']).read_bytes()).hexdigest()==r['answer_sha256']
        pt=[[o['class_values'][k] for k in row] for row in s['classes']]
        assert sorted(o['key'])==list(range(83)) and legal(pt,s['classes'],s['actions'])
        assert encrypt(pt,o['key'],s['sites'],s['actions'])==truth['ct']
        assert inverse_encrypt(pt,o['key'],s['sites'],s['actions'])==truth['ct']
        if not r['null']:
            assert sorted(truth['key'])==list(range(83)) and legal(truth['plain'],s['classes'],s['actions'])
            assert encrypt(truth['plain'],truth['key'],s['sites'],s['actions'])==truth['ct']
            assert inverse_encrypt(truth['plain'],truth['key'],s['sites'],s['actions'])==truth['ct']
            surf=surface(pt);diffs=[dict(body=b,cell=t,planted=x,recovered=y) for b,(a,c) in enumerate(zip(truth['surface'],surf)) for t,(x,y) in enumerate(zip(a,c)) if x!=y]
            rows.append(dict(label=r['label'],positive=True,correct=1027-len(diffs),both_legal_keys=True,both_full_ciphertexts_exact=True,differences=diffs))
        else:
            rows.append(dict(label=r['label'],positive=False,selected_key_legal=True,selected_reencryption_exact=True,reference_equivalence_claim=False))
            print('NULL DIRECT READING',r['label'])
            for b in surface(pt):print(''.join(ABC[z] for z in b))
    dump(f'EQUIVALENCE_{name}_1242.json',dict(utc=utc(),rows=rows,qualification='Positive certificates check both full legal witnesses independently. A protected null has no planted full-text witness; only its selected leaf, if any, is physically certified.'))
