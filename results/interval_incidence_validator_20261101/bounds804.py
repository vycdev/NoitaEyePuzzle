"""Separate masked-letter graph product. Never an exact-graph certificate."""
from common804 import *
from verifier804 import DSU,reconstruct,offsets,require
from reference804 import masked_bounds as independent_bounds

def calculate(case,L,s):
    reconstruct(case);require(L>=1 and s>=0,'threshold');T=L+s
    bodies=case['bodies'];tags=case['provenance'];off=offsets(bodies);P=off[-1]
    result={};comparisons=0
    for name in ('lower','upper'):
        graph=DSU(P);E=0
        for i,a in enumerate(bodies):
            for j in range(i+1,len(bodies)):
                b=bodies[j]
                if not a or not b:continue
                for d in range(1-len(a),len(b)):
                    if d==0:continue
                    lo=max(0,-d);hi=min(len(a),len(b)-d);begin=None
                    for t in range(lo,hi+1):
                        valid=False
                        if t<hi:
                            x,y=tags[i][t],tags[j][t+d];comparisons+=1
                            valid=((x is None or y is None or a[t]==b[t+d]) if name=='upper'
                                   else (x is not None and y is not None and a[t]==b[t+d]))
                        if valid and begin is None:begin=t
                        if not valid and begin is not None:
                            if t-begin>=T:
                                for p in range(begin+s,t):graph.join(off[i]+p,off[j]+p+d);E+=1
                            begin=None
        parts=graph.parts();sizes=[len(g) for g in parts if len(g)>1]
        result[name]=dict(R=sum(sizes),largest=max(sizes,default=0),edges=E)
    result['diagonal_pair_checks']=comparisons;result['monotone_claims']=['R','largest']
    return result

def build_bounds(case,L,s,identity):
    data=calculate(case,L,s)
    return dict(schema='masked-letter-bounds-v1',id=identity,input_sha256=sha(case),L=L,s=s,
        mode='COMPLETION_BOUNDS',graph_complete=False,metadata_complete=False,
        bound_kind='LOWER_UPPER_R_LARGEST_ONLY',label='INPUT_LIMITED/INCOMPLETE',**data)

def consume_bounds(input_path,pin,path):
    payload=read(path);state=passing()
    try:
        require(digest(input_path)==pin,'bound input authentication')
        case=read(input_path);expected=build_bounds(case,payload['L'],payload['s'],payload['id'])
        require(canonical(payload)==canonical(expected),'invalid or promoted completion bounds')
        state['complete']=False
    except (ValueError,KeyError,TypeError,IndexError):state['controls']=False
    label=finalizer(state)
    save(path.with_suffix('.decision.json'),dict(label=label,state=state))
    # Render only monotone bounds; J and M are not silently shown as zero.
    fields=('id','lower_R','upper_R','lower_largest','upper_largest','label')
    row=[payload['id'],payload['lower']['R'],payload['upper']['R'],
         payload['lower']['largest'],payload['upper']['largest'],label]
    table='|'+'|'.join(fields)+'|\n|---|---:|---:|---:|---:|---|\n|'+'|'.join(map(str,row))+'|\n'
    path.with_suffix('.md').write_text(table)
    parsed=path.with_suffix('.md').read_text().splitlines()[2].strip('|').split('|')
    assert parsed[0]==row[0] and list(map(int,parsed[1:5]))==row[1:5] and parsed[5]==label
    if label!='FAILED_CONTROL':
        truth=independent_bounds(case,payload['L'],payload['s'])
        for key in ('lower','upper','monotone_claims'):assert truth[key]==payload[key]
    return label
