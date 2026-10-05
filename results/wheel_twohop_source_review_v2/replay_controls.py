import hashlib, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'scripts/wheel_twohop_support.py'
CONTROL=ROOT/'results/wheel_twohop_controls_v1/result.json'
EXPECTED_SOURCE_SHA256='cc2e2fdeddc9f81a4153b42602aa71a0f96d17bc15eea5912b70d3d79977011c'


def graph_from_rows(rows):
    out={v:set() for _,body in rows for v in body}
    for _,body in rows:
        for a,b in zip(body,body[1:]):
            if a!=b: out[a].add(b)
    return out


def count_twohop(out):
    return {u:{z for v in out[u] for z in out.get(v,set())} for u in out}


def main():
    source_sha=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert source_sha==EXPECTED_SOURCE_SHA256
    raw=CONTROL.read_bytes(); ctl=json.loads(raw)
    assert ctl['status']=='PASS' and ctl['source_sha256']==source_sha
    report={}

    boundary=[['first',[0,1]],['second',[1,2]],['third',[8,9]]]
    out=graph_from_rows(boundary); counts=count_twohop(out)
    assert sum(len(v) for v in out.values())==3
    assert counts[0]=={2}
    assert ctl['body_boundary_control']['loop_free_edges']==3
    assert ctl['body_boundary_control']['max_twohop_targets']==1
    report['body_boundary']={'pooled_edge_count':3,'R2_of_0':[2],'result_matches':True}

    diamond=[['a',[0,1,3]],['b',[0,2,3]],['loop',[0,0,0]]]
    out=graph_from_rows(diamond); counts=count_twohop(out)
    assert sum(len(v) for v in out.values())==4 and counts[0]=={3}
    assert ctl['duplicate_and_loop_control']['loop_free_edges']==4
    assert ctl['duplicate_and_loop_control']['max_twohop_targets']==1
    report['duplicate_endpoint_and_loop']={'loop_free_edge_count':4,'R2_of_0':[3],'result_matches':True}

    negative=[['a',[0,1,3]],['b',[0,1,4]],['c',[0,2,5]],['d',[0,2,0]]]
    out=graph_from_rows(negative); counts=count_twohop(out)
    maxr=max(map(len,counts.values()))
    maxout=max(map(len,out.values())); maxin=max(sum(v in nbrs for nbrs in out.values()) for v in out)
    assert maxr==4 and counts[0]=={0,3,4,5} and maxout<=2 and maxin<=2
    assert ctl['width_two_negative']['max_twohop_targets']==4
    assert ctl['width_two_negative']['required_interval_width']==3
    report['width_two_degree_passing_negative']={'max_outdegree':maxout,'max_indegree':maxin,
        'R2_of_0':sorted(counts[0]),'width2_bound':3,'result_matches':True}

    expected=[]
    for m in range(3,12):
        for k in range(1,m+1):
            for offset in range(m):
                P={(offset+j)%m for j in range(k)}-{0}
                if not P: continue
                sums={(a+b)%m for a in P for b in P}
                graph={(u,(u+d)%m) for u in range(m) for d in P}
                out2={u:{w for v in out for w in ()} for u in []}
                neighbors={u:set() for u in range(m)}
                for u,v in graph: neighbors[u].add(v)
                r2={u:{w for v in neighbors[u] for w in neighbors[v]} for u in range(m)}
                observed=max(map(len,r2.values()))
                assert observed==len(sums)
                assert observed<=min(m,2*k-1)
                expected.append((m,k,offset,observed))
    assert len(expected)==492
    actual=ctl['interval_cases']
    actual_tuples=[(x['modulus'],x['width'],x['offset'],x['twohop']) for x in actual]
    assert actual_tuples==expected
    report['interval_cayley_cases']={'count':len(expected),'all_explicitly_replayed':True,
        'max_bound_verified':True,'cases_per_modulus':{str(m):sum(1 for a in expected if a[0]==m) for m in range(3,12)}}
    result={'status':'PASS','producer_source_sha256':source_sha,
        'controls_sha256':hashlib.sha256(raw).hexdigest(),
        'scope':'Synthetic control source/replay only. No actual input was read or tested.',
        'checks':report,
        'scope_notes':'The count-based bound is sound for loop-free edges under one shared static injective map. Optional zero is irrelevant because distinct labels cannot share a coordinate. Scalar multiples are normalized by rescaling coordinates. The result does not cover arbitrary noninterval Q.'}
    (Path(__file__).parent/'review.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','interval_cases':len(expected),'source_sha256':source_sha}))

if __name__=='__main__': main()

