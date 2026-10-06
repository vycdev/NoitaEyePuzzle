"""Check a compact integer packing witness and exact dual upper certificate."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
LP=ROOT/'results/recency_packing_dual_v1/actual'
DP=ROOT/'results/recency_packing_actual_v1'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path): return json.loads(path.read_bytes())
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2);f.write('\n')


def main():
    save('STARTED.json',{'source_sha256':sha(Path(__file__)),
        'scope':'Saved complete catalog and two completed solver artifacts only. No Eye snapshot access.'})
    lp=read(LP/'result.json'); dp=read(DP/'COMPUTED_RESULT.json')
    lc=read(LP/'COMPLETION.json'); dc=read(DP/'COMPLETION.json')
    assert sha(ROOT/lc['result']['path'])==lc['result']['sha256']
    assert dc['result_sha256']==sha(DP/'COMPUTED_RESULT.json')
    assert dc['source_sha256']==dp['source_sha256']==sha(DP/'run.py')
    ls=read(LP/'STARTED.json'); le=read(LP/'EXECUTION_STARTED.json')
    assert ls['source']==le['source']==lp['source']
    for record in (ls['source'],ls['control'],ls['catalog_review']):
        assert sha(ROOT/record['path'])==record['sha256']
    assert lp['status']==lc['status']=='COMPLETE_EXACT_RATIONAL_CERTIFICATE'
    assert dp['status']=='COMPLETE' and dc['status']=='COMPLETE_EXACT'
    assert lp['catalog']==ls['catalog']
    assert dp['catalog_sha256']==lp['catalog']['sha256']
    catalog_path=ROOT/lp['catalog']['path']
    save('EXECUTION_STARTED.json',{'before_catalog_access':True,'catalog':lp['catalog']})
    assert sha(catalog_path)==lp['catalog']['sha256']
    cat=read(catalog_path)
    assert cat['status']=='COMPLETE' and cat['tested']==95367
    pools=[tuple(s) for k in ('1','2','3') for s in cat['legal_pools'][k]]
    assert pools==[tuple(s) for s in lp['pool_order']] and len(set(pools))==90
    accepted=set(pools)
    dual=list(map(F,lp['dual']))
    assert len(dual)==83 and all(y>=0 for y in dual)
    for s in pools: assert sum((dual[a] for a in s),F())>=4-len(s)
    upper=sum(dual,F())
    occupied=set(); witness_weight=0
    for row in dp['witness_disjoint_packing']:
        s=tuple(row['pool'])
        assert s in accepted and not occupied.intersection(s)
        assert row['weight']==4-len(s)
        occupied.update(s);witness_weight+=row['weight']
    assert upper==witness_weight==dp['max_W']==F(lp['objective'])==18
    # The LP itself also returned an integral packing; check it independently.
    used=set(); lp_weight=0
    for s,x in zip(pools,map(F,lp['primal'])):
        assert x in (0,1)
        if x:
            assert not used.intersection(s)
            used.update(s);lp_weight+=4-len(s)
    assert lp_weight==18
    result={'status':'PASS_MATCHING_INTEGER_WITNESS_AND_DUAL_CERTIFICATE',
        'catalog_sha256':lp['catalog']['sha256'],'candidate_count':90,
        'positive_weights':{str(i):str(y) for i,y in enumerate(dual) if y},
        'dual_sum':str(upper),'packing_weight':witness_weight,'exact_integer_W':18,
        'observed_class_upper_bound':(83+18)//4,
        'proof':'Each legal small pool S receives dual weight at least4-|S|. Disjoint pools cannot reuse a label weight, so every packing has weight<=18. The explicit disjoint packing attains18. For a full legal observed partition, K<=floor((83+W)/4)=25.',
        'all_large_pools_checked':False,'full_25_class_partition_constructed':False,
        'plaintext_or_key':False,
        'provenance':['DP STARTED pins the reference control kernel but not its executed derivative; completion pins that derivative afterward. The root LP trial pins its executed source and controls before catalog access. The checked matching witness and dual inequalities establish the exact optimum independently of either optimizer search history.',
            'DP result records its elapsed time before witness reconstruction; root checks every reconstructed witness pool directly. Invalid/empty marker attempts are preserved.']}
    save('RESULT.json',result)
    save('COMPLETION.json',{'status':'PASS','result_sha256':sha(OUT/'RESULT.json')})
    print(json.dumps({'status':result['status'],'W':18,'class_upper_bound':25}))


if __name__=='__main__':main()
