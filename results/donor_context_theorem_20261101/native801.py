from common801 import *
from copy import deepcopy
from observer801 import observe,no_clock_run
from model801 import construct,engine,incidence,orders,unknown_bounds,edge_intervals
from validate801 import compare,reduce_graph,validate_row

LENGTHS=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]

def bases():
    pair=[[1000 if i==j else 0 for j in range(9)] for i in range(9)]
    n=0
    for i in range(9):
        for j in range(i+1,9):pair[i][j]=pair[j][i]=PREFIX[n];n+=1
    b=[list(chr(81+i)*length) for i,length in enumerate(LENGTHS)]
    for t in range(25):
        seen=set()
        for i in range(9):
            if i in seen:continue
            parent=[j for j in range(9) if pair[i][j]>=t];seen.update(parent)
            children=[];done=set()
            for j in parent:
                if j in done:continue
                child=[k for k in parent if pair[j][k]>t];done.update(child);children.append(child)
            for k,child in enumerate(children):
                for j in child:
                    if t<=OPEN[j]:b[j][t]=chr(65+k) if len(children)>1 else 'Z'
    return [''.join(x) for x in b]

def tree(b):
    out=[]
    for i,a in enumerate(b):
        for other in b[i+1:]:out.append(next((t for t,(x,y) in enumerate(zip(a,other)) if x!=y),min(len(a),len(other))))
    return out

def put(b,i,p,text):
    b[i]=b[i][:p]+text+b[i][p+len(text):]

def witnesses():
    base=bases();assert tree(base)==PREFIX
    core='ABC DEF GHI JKL MNO PQR';assert len(core)==23
    W='ABCD EFGH IJKL MNOP QRS TUV';assert len(W)==27
    V=W.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','NOPQRSTUVWXYZABCDEFGHIJKLM'))
    # All names were fixed in THEOREM_FREEZE before constructing witnesses.
    b=base.copy();put(b,0,40,'XY'+core+'ZW');put(b,1,45,'XY'+core+'ZW')
    context=construct(b,[core],[(0,42,0,0,23,'A'),(1,47,0,0,23,'A')])
    yield 'CONTEXT_SHORT',context,'LAWFUL_GEOMETRY'
    broken=deepcopy(context)
    b=base.copy();put(b,0,40,'XY'+core+'ZW');put(b,1,45,'JK'+core+'HI')
    yield 'CONTEXT_BREAK',construct(b,[core],context['plan']),'LAWFUL_GEOMETRY'
    p=[(0,40,0,0,27,'A'),(1,45,0,0,27,'A'),(2,50,0,0,27,'B'),(3,55,0,0,27,'B')]
    yield 'SHARED_TWO',construct(base,[W+' '+V],p),'LAWFUL_GEOMETRY'
    q=[tuple(w[:3])+(28,)+tuple(w[4:]) if w[-1]=='B' else w for w in p]
    yield 'COORDINATE_BREAK',construct(base,[W+' '+V],q),'LAWFUL_GEOMETRY'
    b=base.copy();put(b,0,71,'WXYZ');put(b,1,56,'WXYZ')
    yield 'CLIPPED_CONTEXT',construct(b,[W],[(0,75,0,0,27,'A'),(1,60,0,0,27,'A')]),'LAWFUL_GEOMETRY'
    yield 'OVERWRITE_CONTEXT',construct(base,[W],[(0,40,0,0,27,'A'),(1,45,0,0,27,'A'),
           (0,52,0,12,1,'overwrite')]),'APPEND_ONLY_PRIMITIVE_BOUNDARY'
    yield 'PERIODIC_BOUNDARY',construct(base,['A'*40],[(0,40,0,0,40,'A'),(1,45,0,0,40,'A')]),'NO24_INCOMPATIBLE'
    unknown=deepcopy(context)
    for i,p in ((0,40),(0,41),(0,65),(0,66)):
        unknown['provenance'][i][p]=None
    yield 'UNKNOWN_RESIDUAL',unknown,'UNKNOWN_PROVENANCE'

def run_native(out):
    out.mkdir(parents=True,exist_ok=False);rows=[];certs=[];summaries={}
    for name,case,status in witnesses():
        assert list(map(len,case['bodies']))==LENGTHS
        assert tree(case['bodies'])==PREFIX
        bad=no_clock_run(case['bodies'])
        assert bool(bad)==(name=='PERIODIC_BOUNDARY')
        for L,s in ((24,0),(24,3)):
            observed=observe(case['bodies'],L,s);result=engine(case,L,s)
            truth=compare(case,L,s,observed,result)
            assert incidence(case,result['forced'],result['edges']-result['forced'])==truth['literal']['parts']
            label='INPUT_LIMITED/INCOMPLETE' if result['categories']['U'] else 'THEOREM_COMPLETE'
            row=dict(id=f'{name}:s{s}',label=label,**{k:observed[k] for k in ('R','J','M','largest')})
            validate_row(row,truth,label);rows.append(row)
            bound=None
            if name=='UNKNOWN_RESIDUAL':
                low,up=unknown_bounds(case,L,s)
                assert low<=result['edges']<=up
                lm=reduce_graph(low,edge_intervals(low));um=reduce_graph(up,edge_intervals(up))
                bound=dict(lower={k:lm[k] for k in ('R','J','M','largest')},
                           upper={k:um[k] for k in ('R','J','M','largest')},
                           upper_edges=len(up),lower_edges=len(low),
                           monotone_claims=['R','largest'],unresolved_positions=4,
                           no24_not_used_in_upper=True)
            cert=dict(id=name,s=s,L=L,status=status,case=case,row=row,
                      no24_bad=bad,opening_tree=tree(case['bodies']),runs=result['runs'],
                      literal_parts=result['literal']['parts'],forced_parts=result['forced_metrics']['parts'],
                      forced_metrics={k:result['forced_metrics'][k] for k in ('R','J','M','largest')},
                      category_edges={k:sorted(v) for k,v in result['categories'].items()},
                      promotions=result['promotions'],unknown_bounds=bound)
            save(out/f'{name}_s{s}.json',cert);certs.append(cert)
            summaries[row['id']]=dict(row,forced_largest=result['forced_metrics']['largest'],
               categories={k:len(v) for k,v in result['categories'].items()},
               status=status,no24_violations=len(bad),promotions=result['promotions'],unknown_bounds=bound)
    for s in (0,3):
        a=summaries[f'CONTEXT_SHORT:s{s}'];b=summaries[f'CONTEXT_BREAK:s{s}']
        assert a['categories']['C']>b['categories']['C']==0
        a=summaries[f'SHARED_TWO:s{s}'];b=summaries[f'COORDINATE_BREAK:s{s}']
        assert a['largest']>b['largest'] and a['categories']['B']>b['categories']['B']==0
        assert a['forced_largest']==b['forced_largest']==2
    table=render(rows);(out/'TABLE.md').write_text(table);assert parse(table)==rows
    save(out/'SUMMARY.json',dict(certificates=len(certs),witnesses=8,settings=2,
      legal_geometry=5,append_only_boundary=1,no24_incompatible=1,incomplete_provenance=1,
      rows=list(summaries.values()),native_law_population_claim=False,
      failed_lifts=['PERIODIC_BOUNDARY violates no24; not an impossibility theorem for all periodic donors',
                   'OVERWRITE_CONTEXT requires overwrites absent from selected append-only factories'],
      not_found_is_not_impossible=True))
    return out

if __name__=='__main__':
    checkpoint('stage4_native_before')
    assert read(D/'PILOT.json')['decision']=='THEOREM_COMPLETE'
    run_native(G/'native')
    save(D/'NATIVE.json',read(G/'native/SUMMARY.json'))
    checkpoint('stage4_native_after')
