#!/usr/bin/env python3
"""Shared canonical detector/scorer; separately written support and lag checks."""
import collections, importlib.util, json, pathlib, statistics, sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('canonical',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
OPEN=[24,24,24,5,9,5,20,20,20]; ARMS=['K0','LF4','AS8','EQ8']
def validate(rows,trials):
    expected={(t,a,k) for t in trials for a in ARMS for k in ('original','null')}
    seen={(r['trial'],r['id'],r['kind']) for r in rows}
    assert len(rows)==len(expected) and seen==expected,'missing/duplicate rows'
    lookup={(r['trial'],r['id'],r['kind']):r for r in rows}
    for t in trials:
        core=lookup[t,'K0','original']
        for a in ARMS:
            p=lookup[t,a,'original'];n=lookup[t,a,'null']
            assert p['pt']==core['pt'] and p['key']==core['key'] and p['source_hash']==core['source_hash'],'shared group'
            assert n['pt']==p['pt'] and n['key']==p['key'] and n['source_hash']==p['source_hash'],'null parent'
            P=n['receipt']['P'];assert sorted(P)==list(range(83))
            for i,(s,q) in enumerate(zip(p['S'],n['S'])):
                assert collections.Counter(s)==collections.Counter(q),'null histogram'
                assert s[:OPEN[i]+1]==q[:OPEN[i]+1],'null opening/fork'
                assert all(x!=y for x,y in zip(q,q[1:])),'null double'
            for h in p['H']:
                for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
                    for pos in range(start,start+h['length']):assert n['S'][i][pos]==P[p['S'][i][pos]],'block mapping'
    scored=[]
    for r in rows:
        S,H=r['S'],r['H'];score=C.packet_score({'S':S},H);lag=r['returns'];sup=r['support']
        assert score['lag_counts']==lag['hits'] and score['opportunities']==lag['opp'],'lag discrepancy'
        assert score['E8']==lag['E8'] and score['S2']==sum(lag['hits'][:32]),'E8/S2'
        assert score['triangle_agreements']==sup['best'] and bool(score['triangle_failures'])==bool(sup['conflicts']),'support disagreement'
        assert score['hits']['triangle_agreements']==sup['flag'] and score['doubles']==0,'floor/double'
        scored.append({k:r[k] for k in ('trial','id','kind','language')}|{'S2':score['S2'],'E8':score['E8'],'lag_counts':score['lag_counts'],'opportunities':score['opportunities'],'support':sup,'floors':score['hits'],'joint':score['joint'],'doubles':score['doubles']})
    return scored
def table(scores):
    out={}
    for a in ARMS:
        for k in ('original','null'):
            p=[v for v in scores if v['id']==a and v['kind']==k]
            out[a+'_'+k]={'n':len(p),'S2':statistics.median(v['S2'] for v in p),'E8':statistics.median(v['E8'] for v in p),'support':statistics.median(v['support']['best'] for v in p),'joint':sum(v['joint'] for v in p),'floors':{f:sum(v['floors'][f] for v in p) for f in C.FLOORS}}
    return out
if __name__=='__main__':
    inp,out=sys.argv[1:];rows=json.loads(pathlib.Path(inp).read_text());trials=sorted({r['trial'] for r in rows});scores=validate(rows,trials);pathlib.Path(out).write_text(json.dumps({'scores':scores,'table':table(scores)},sort_keys=True,indent=2)+'\n')
