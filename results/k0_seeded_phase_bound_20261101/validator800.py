"""Independent finite truth and numeric report validator; no symbolic import."""
from math import gcd
from literal800 import proposal
def direct_tables(w,f):
    B=1<<w;g=gcd(24*5,B);L=B//g
    by_state=[];ends=[]
    for s in range(B):
        end,ok,_=proposal(s,w,f);assert end==(s+120)%B
        by_state.append(ok);ends.append(end)
    truth=[]
    for r in range(g):
        truth.append([[by_state[(r+j*120)%B][a] for j in range(L)] for a in range(len(f['read']))])
    return truth,by_state,ends
def rebuild_rows(w,f,C,by_state,ends):
    # Direct states, retaining their weights; no phase transfer algorithm.
    B=1<<w;out=[]
    for initial in range(B):
        s=initial;bad=None
        for a in range(len(f['read'])):
            for attempt in range(C):
                accepted=by_state[s][a];s=ends[s]
                if accepted:break
            else:bad=a;break
        out.append(dict(start=initial,state=s,out='success' if bad is None else 'fail',failed_letter=bad))
    return out
def validate(q,res,rendered,truth):
    L=q['L'];B=q['B'];C=res['cap'];covered=0;counts=dict(success=0,fail=0,unknown=0)
    # Do not rely on the producer's first-match label or report parser.
    pairs={}
    for line in rendered.splitlines():
        if ': ' in line:
            k,v=line.split(': ',1);assert k not in pairs;pairs[k]=v
    assert pairs['Seeded overall']=='PARTIAL' and pairs['Recovery credit']=='0'
    assert pairs['Label'] in ['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED/INCOMPLETE','INSTRUMENT_WEAK/PILOT_TOO_SLOW','CORRELATED_BOUND','FINITE_ONLY']
    seen=set()
    for z in res['transfers']:
        for j in range(z['lo'],z['hi']):
            key=z['r'],j;assert key not in seen;seen.add(key)
            cur=j;failed=None;out='success'
            for a in range(len(q['frame']['read'])):
                for attempt in range(C):
                    yes=truth[z['r']][a][cur];cur=(cur+1)%L
                    if yes:break
                else:failed=a;out='fail';break
            if z['out']!='unknown':
                assert z['out']==out and z['failed_letter']==failed,('BAD_COMPOSITION',key,z,out,failed)
                predicted=(j+z['value'])%L if z['kind']=='shift' else z['value']
                assert predicted==cur,('BAD_CARRIED_STATE',key,predicted,cur)
            counts[z['out']]+=1;covered+=1
    assert covered==B and len(seen)==B and counts==res['counts']
    assert res['lower_num']==counts['success'] and res['upper_num']==B-counts['fail'] and res['denominator']==B
    for key,n in [('Success',counts['success']),('Failure',counts['fail']),('Unknown',counts['unknown']),('Lower numerator',res['lower_num']),('Upper numerator',res['upper_num']),('Denominator',B)]:assert pairs[key]==str(n),('BAD_RENDER',key)
    actual=sum(all_success(truth[r],j,C) for r in range(q['classes']) for j in range(L))
    assert res['lower_num']<=actual<=res['upper_num']
    return dict(covered=covered,actual_success=actual,unknown=counts['unknown'])
def all_success(rows,j,C):
    L=len(rows[0])
    for row in rows:
        for _ in range(C):
            hit=row[j];j=(j+1)%L
            if hit:break
        else:return False
    return True
def native_trivial_check(q,res,rendered):
    assert q['w']==32 and q['native'] and q['c']==1831565813
    assert q['B']==4294967296 and q['classes']==8 and q['L']==536870912
    assert gcd(43957579512,4294967296)==8 and 43957579512%4294967296==1007906552
    def verify(n,lo,hi):
        assert n['lo']==lo and n['hi']==hi and n['labels']==['?','?']
        if 'children' in n:
            a,b=n['children'];assert lo<a['hi']<hi
            verify(a,lo,a['hi']);verify(b,a['hi'],hi)
    for r in q['roots']:verify(r,0,536870912)
    # Empty lower and universal upper sets need no untrusted symbolic verdict.
    assert res['counts']==dict(success=0,fail=0,unknown=4294967296)
    assert (res['lower_num'],res['upper_num'],res['denominator'])==(0,4294967296,4294967296)
    assert 'Lower numerator: 0\n' in rendered and 'Upper numerator: 4294967296\n' in rendered
    return dict(bound=[0,1],independent_arithmetic=True,all_unknown_sound_without_solver=True)
