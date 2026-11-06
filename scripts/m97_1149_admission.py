"""Ordered synthetic-only admission. Failed source contracts stop honestly."""
from m97_1149_source import *
import ctypes
def prepare():
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cy1135_metrics.cpp'),'-o',str(G/'metrics.dylib')],check=True)
    lib=ctypes.CDLL(str(G/'metrics.dylib'));lib.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
    return lib
def measures(lib,ct):
    def arr(v):return (ctypes.c_int*len(v))(*v)
    c=collections.Counter(sum(ct,[]));N=sum(map(len,ct));out=(ctypes.c_int*(8+len(COPIES)))()
    assert lib.cy_metrics(arr(sum(ct,[])),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
    return dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(x,y) in enumerate(zip(ct[i],ct[j])) if x!=y),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=sum((c[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(c.values()),**dict(zip(['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'],map(int,out[:8]))))
defs(ROOT/'scripts/cy1135_measure.py',{'invariant_checks'},globals())
def unary(model,key):
    # A literal pair of full legal source prefixes is an existential witness;
    # no arbitrary large rule-table envelope is treated as sufficient.
    A=83 if model.startswith('N_') else 27
    seen=[]
    for b in range(2):
        ss={}
        for t in range(2):
            for a in range(A):
                p=[[] for _ in range(b)]+[[0]*t+[a]]
                if model.startswith('F'):p[-1]+=[0]*(4 if model=='F_WIDE' else 2)
                y=encode(model,key,p)[b][t];ss.setdefault((t,y),p[-1])
        seen.append(ss)
    for (t,y),p in seen[0].items():
        if t==0 and (1,y) in seen[1]:return dict(status='EXACT_WITNESS',bodies=[0,1],clocks=[0,1],glyph=y,source_prefixes=[p,seen[1][1,y]])
    # Try more clocks under the same supplied legal key. Failure here is
    # merely no witness for this key, not a universal1100refutation.
    for t in range(1,48):
        left={encode(model,key,[[0]*t+[a]+([0]*4 if model.startswith('F') else [])])[0][t]:a for a in range(A)}
        for a in range(A):
            p=[[],[0]*(t+1)+[a]+([0]*4 if model.startswith('F') else [])];y=encode(model,key,p)[1][t+1]
            if y in left:return dict(status='EXACT_WITNESS',bodies=[0,1],clocks=[t,t+1],glyph=y,source_prefixes=[[0]*t+[left[y]],[0]*(t+1)+[a]])
    return dict(status='UNRESOLVED_FOR_ONE_KEY',universal_rejection=False)
def main():
    clock('stage2_before');lib=prepare();rows=[]
    for d in read(R/'PROPOSALS1149.json')['designs']:
        name=d['id'];clock('stage2_design_before',design=name)
        r=dict(id=name,novelty=d['novelty'],order=['83label','F1100','1054','CORESCREEN2','MASKSAT','opening_tree','COUNTGATE'],cases=[])
        bound=53 if name=='D_DIFFERENCE' else 83
        r['output_bound']=dict(maximum=bound,status='PASS' if bound>=83 else 'REFUTED',proof='A27differences lie in[-26,26], exactly53residues. Any fixed sigma preserves support size.' if bound<83 else 'Mechanism has an83site output alphabet; this upper bound alone is not a witness of all83labels.')
        if bound<83:
            r.update(verdict='83_LABEL_BOUND_REJECT',kill=['83distinct impossible']);rows.append(r);continue
        key=draw(name,1149010000);r['F1100']=unary(name,key)
        if r['F1100']['status']!='EXACT_WITNESS':
            r.update(verdict='F_WITNESS_UNRESOLVED',kill=['No exact existential witness established; no universal exclusion.']);rows.append(r);continue
        for case,bid in enumerate((11,84)):
            seed=1149010000+case;key=draw(name,seed);pt,prov=source(name,key,(G/f'books/TRAIN{bid}.txt').read_text()[:12000],seed)
            p=G/f'development/{name}_{case}.json';z=dict(model=name,key=key,seed=seed,provenance=prov)
            if pt is None:
                write(p,z);r['cases'].append(dict(case=case,status=prov['status'],artifact=pin(p),failure={k:prov[k] for k in ('body','clock','length','domain','draws')}));continue
            ct=encode(name,key,pt);assert inverse(name,key,ct)==pt
            ms=measures(lib,ct);checks=invariant_checks(ms);z.update(plaintext=pt,ciphertext=ct,metrics=ms,checks=checks);write(p,z)
            r['cases'].append(dict(case=case,status='WITNESS',metrics=ms,checks=checks,artifact=pin(p)))
        bad=sorted({k for c in r['cases'] for k,v in c.get('checks',{'source_window':False}).items() if not v})
        if bad:r.update(verdict='1054_SOURCE_CONTRACT_REJECT',kill=bad)
        else:
            r.update(verdict='NEEDS_EXACT_CHAIN',kill=[])
            r['CORESCREEN2']=dict(status='PENDING_DESIGN_EXACT_CONSUMER',original_affine_filter_applicable=False,reason='An arbitrary83!sigma or shared round/state key is not the historical6806affine naming menu. Do not apply its key exclusions outside their proved premise.')
        rows.append(r)
        write(R/'KILL_TABLE1149.json',dict(status='IN_PROGRESS',rows=rows,proposed=16,admitted=[]))
        print('ADMISSION',name,r['verdict'],r['kill'],flush=True)
    write(R/'KILL_TABLE1149.json',dict(status='SYNTHETIC_SCREEN_COMPLETE',rows=rows,proposed=16,admitted=[],needs_exact_chain=[r['id'] for r in rows if r['verdict']=='NEEDS_EXACT_CHAIN'],rejection_scope='A1054or finite greedy-window failure rejects only this frozen source/design contract. It is not an83site family exclusion. Later screens after first failure are NOT_REACHED.',Eye_imports=0))
    clock('stage2_source_screen_complete',remaining=[r['id'] for r in rows if r['verdict']=='NEEDS_EXACT_CHAIN'])
if __name__=='__main__':main()
