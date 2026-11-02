"""Reserved predictions and independent empty-domain/null recount. No production imports."""
from c1k1_eye_common933 import *
import collections
import ctypes as C
import math
import subprocess
import numpy as np
L=[98,102,117,101,136,123,118,119,113]
OFF=[sum(L[:i]) for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
def pattern(a):
    d={};return [d.setdefault(x,len(d)) for x in a]
class Hit(C.Structure):
    _fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(v):return np.ascontiguousarray(v,dtype=np.int32)
def hits(parent):
    a=arr(sum(parent,[]));lib=C.CDLL(str(G/'eye_null904.dylib'))
    lib.discover881.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int]
    capacity=128
    while True:
        buf=(Hit*capacity)();n=lib.discover881(a.ctypes.data,buf,capacity)
        if n>=0:return list(buf[:n])
        capacity=max(2*capacity,-n)
def independent_null(parent,cert):
    a=sum(parent,[]);mask=[0]*1027;fixed=[0]*1027
    spans=hits(parent)
    for b in range(9):
        for t in range(OPEN[b]+1):fixed[OFF[b]+t]=1
    for q in spans:
        for b,t in [(q.i,q.s-1),(q.i,q.t),(q.j,q.u-1),(q.j,q.v)]:
            if 0<=t<L[b]:fixed[OFF[b]+t]=1
        for t in range(q.n):mask[OFF[q.i]+q.s+t]=mask[OFF[q.j]+q.u+t]=1
    fa,ma,fi,ss,ll=map(arr,[a,mask,fixed,OFF,L])
    output=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
    lib=C.CDLL(str(G/'eye_null904.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    rc=lib.null759(fa.ctypes.data,ma.ctypes.data,fi.ctypes.data,ss.ctypes.data,ll.ctypes.data,cert['seed'],output.ctypes.data,perm.ctypes.data,info.ctypes.data)
    assert rc==0
    null=[output[o:o+n].tolist() for o,n in zip(OFF,L)];p=perm.tolist()
    assert digest(null)==cert['null_sha256'] and p==cert['permutation'] and sorted(p)==list(range(83))
    assert all(not fixed[t] or a[t]==int(output[t]) for t in range(1027))
    assert all(not mask[t] or int(output[t])==p[a[t]] for t in range(1027))
    for b in range(9):
        assert collections.Counter(parent[b])==collections.Counter(null[b])
        assert parent[b][:OPEN[b]+1]==null[b][:OPEN[b]+1]
        assert all(x!=y for x,y in zip(null[b],null[b][1:]))
    for q in spans:
        x=null[q.i][q.s:q.t];y=null[q.j][q.u:q.v]
        assert pattern(x)==pattern(y) and q.n-len(set(x))==q.rich and sum(u==v for u,v in zip(x,y))==q.literal
    changed=sum(x!=y for x,y in zip(a,output.tolist()));assert changed>0
    return null,dict(seed=cert['seed'],replayed_identically=True,independent_invariants=True,changed=changed,protected_spans=len(spans),null_sha256=digest(null))
def metrics(cipher):
    def ioc(a):
        return 83*sum(n*(n-1) for n in collections.Counter(a).values())/(len(a)*(len(a)-1))
    a=sum(cipher,[]);counts=collections.Counter(a)
    return dict(labels=len(counts),doubles=sum(x==y for b in cipher for x,y in zip(b,b[1:])),
        pooled_normalized_ioc=ioc(a),body_normalized_ioc=[ioc(b) for b in cipher],
        entropy=-sum(n/len(a)*math.log2(n/len(a)) for n in counts.values()))
def main():
    checkpoint('stage3_before_reserved_predictions_and_independent_recount');start=time.monotonic()
    folder=G/'later_eye_run';result=read(folder/'RESULT.json');seal=read(folder/'OUTPUT_SEAL.json')
    for row in seal['rows']:assert sha(folder/(row['label']+'.json'))==row['sha256']
    cipher=read(G/'EYE_INPUT.json')['ciphertext']
    assert sha(G/'EYE_INPUT.json')==read(R/'INPUT_RECEIPT.json')['packet_sha256']
    certs=read(folder/'NULL_CERTIFICATES.json')['rows'];nulls=[];null_receipts=[]
    for cert in certs:
        n,r=independent_null(cipher,cert);nulls.append(n);null_receipts.append(r)
    command=['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/c1k1_eye_recount933.cpp'),'-o',str(G/'recount933.dylib')]
    subprocess.run(command,check=True,timeout=60)
    lib=C.CDLL(str(G/'recount933.dylib'));lib.recount933.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_double]
    rows=[];prediction=None
    for i,packet in enumerate([cipher]+nulls):
        label='PARENT' if i==0 else f'NULL{i-1}'
        # Entire C1 domain is empty if every affine slope has an impossible difference.
        slope_rows=[dict(m=m,violations=sum((y-x)%83 not in {(m*d)%83 for d in range(1,28)} for b in packet for x,y in zip(b,b[1:]))) for m in range(1,83)]
        best=min(slope_rows,key=lambda r:(r['violations'],r['m']));assert best['violations']>0
        kstats=np.zeros(6,np.uint64);depth=np.zeros(1028,np.uint64);a=arr(sum(packet,[]));ll=arr(L)
        t=time.monotonic();rc=lib.recount933(a.ctypes.data,ll.ctypes.data,9,kstats.ctypes.data,depth.ctypes.data,120.0)
        assert rc==0 and list(map(int,kstats))==[133962498,int(kstats[1]),int(kstats[2]),int(kstats[3]),0,0]
        assert sum(map(int,kstats[1:4]))==133962498
        native={k:int(v) for k,v in zip(['literal_keys','first_code_81_failures','first_wrong_tag_failures','first_equal_label_failures','complete_legal','cap'],kstats)}
        row=dict(case=label,C1_best_slope=best,C1_full_key_domain=89308332,C1_legal=0,K1=native,
            K1_first_failure_depth_histogram={str(j):int(v) for j,v in enumerate(depth) if v},seconds=time.monotonic()-t)
        for model in ['C1','K1']:
            out=read(folder/f'{model}_{label}.json')
            assert out['status']=='EXHAUSTIVE' and out['stats']['full_legal']==0 and out['candidates']==[] and out['accepted_indices']==[]
            assert out['stats']['named_domain_covered']==(89308332 if model=='C1' else 133962498)
        rows.append(row)
        if i==0:
            prediction=dict(C1=dict(slopes=slope_rows,best=best,difference_support=len({(y-x)%83 for b in cipher for x,y in zip(b,b[1:])}),zero_violation_slopes=[]),K1=native,
                K1_count_scope='One first failure per literal key, scanning bodies in frozen order; no invented global count after a failed source step.',
                metrics=metrics(cipher),detected_nonzero_offset_repeat_rich_spans=sum(h.d!=0 for h in hits(cipher)),
                comparator=read(F/'SCREEN_PROTOCOL.json')['recorded_facts'],comparison_report_only=True)
    for model in ['C1','K1']:assert result['summaries'][model]['label']=='EYE_EMPTY'
    write(R/'PREDICTIONS.json',prediction)
    write(R/'EYE_RECOUNT.json',dict(pass_recount=True,rows=rows,nulls=null_receipts,
        labels={m:'EYE_EMPTY' for m in ['C1','K1']},admitted_key_population=0,
        all_admitted_keys_independently_reencrypted=True,physical_reencryption_scope='Empty Eye/null population; nonempty supplied-key controls passed in the frozen stand-ins.',
        independent_method='No production imports. C1 necessary-condition exhaustion and separately derived K1 inverse code/tag table over every literal key. Null kernel replay is the pinned kernel, invariants independently reconstructed.',
        seconds=time.monotonic()-start))
    write(R/'EYE_RESULT.json',dict(result=result,seal=seal,predictions=prediction,independent_recount_pass=True))
    charge('stage3_predictions_null_replay_independent_domain_recount',time.monotonic()-start)
    checkpoint('stage3_complete',best_C1_slope=prediction['C1']['best'],K1=prediction['K1'])
if __name__=='__main__':main()
