"""Independent consumer. Imports neither engine nor observer/decision code."""
from fractions import Fraction as Q
from bisect import bisect_left
from collections import Counter

def name(q,n,m): return q if m==0 else (q**3+7)%n

def probs(a,kind):
    if kind=='uniform': return [Q(1,a) for _ in range(a)]
    if kind=='tied': return [Q(2,a*(a+1)//2-2) if b==0 else Q(1,a*(a+1)//2-2) if b<3 else Q(b+1,a*(a+1)//2-2) for b in range(a)]
    return [Q(2*(a-b),a*(a+1)) for b in range(a)]

def text(v): return '%d/%d'%(v.numerator,v.denominator)

def expected_tables(ss):
    result=[]
    for n,a,l in sorted({(s[0],s[1],s[3]) for s in ss}):
        t=[]
        for q in range(n):
            targets=[]
            for b in range(a):
                j=(3-b) if l=='SWAP' and q==4 and b in [1,2] else b
                targets.append((q+(11*j+3)%(n-1)+1)%n)
            assert len(set(targets))==a and q not in targets
            t.append(targets)
        result.append([n,a,l,t])
    return result

def expected_rows(ss,tables):
    look={(n,a,l):t for n,a,l,t in tables}; out=[]
    for s in ss:
        n,a,m,l,p,source=s; t=look[n,a,l]; q=0; path=[q]; wire=[]; mass=Q(1)
        for b in source:
            q=t[q][b]; path.append(q); wire.append(name(q,n,m)); mass*=probs(a,p)[b]
        ident='|'.join(str(x) for x in s[:5])+'|'+','.join(str(x) for x in source)
        # Expected identity fields follow the source contract. The ACTUAL inverse
        # and replay are independently executed below, once each, on reported wire.
        out.append(dict(id=ident,spec=s,wire=wire,path=path,inverse=list(source),replay=list(wire),weight=text(mass)))
    return out

def expected_masses(rows):
    # Independent inverse evaluation of each support atom, rather than row aggregation.
    fulltiny=sum(r['spec'][0]==5 for r in rows)==480
    grouped={}
    for r in rows:
        n,a,m,l,p,w=r['spec']; key=(n,a,m,p,len(w)); grouped.setdefault(key,{'ADD':{},'SWAP':{}})[l][tuple(r['wire'])]=tuple(w)
    out=[]
    for (n,a,m,p,k),bylaw in sorted(grouped.items()):
        union=set(bylaw['ADD'])|set(bylaw['SWAP'])
        if k: union.add((name(0,n,m),)*k)
        cells=[]; totals=[Q(0),Q(0)]
        for wire in sorted(union):
            vals=[]
            for i,l in enumerate(('ADD','SWAP')):
                source=bylaw[l].get(wire)
                v=Q(0) if source is None else Q(1)
                if source is not None:
                    for b in source: v*=probs(a,p)[b]
                vals.append(text(v)); totals[i]+=v
            cells.append([list(wire)]+vals)
        out.append(dict(key=[n,a,m,p,k],scope='exhaustive' if n==5 and fulltiny else 'literal_witnesses',cells=cells,totals=[text(v) for v in totals]))
    return out

def expected_kernels(tables,ss):
    lookup={(n,a,l):t for n,a,l,t in tables}; out=[]
    for n,a,m,p in sorted({(s[0],s[1],s[2],s[4]) for s in ss}):
        probabilities=probs(a,p)
        rows=[]; same=0; zeros=0
        for q in range(n):
            vectors=[]
            for l in ('ADD','SWAP'):
                v={y:Q(0) for y in range(n)}
                for b,z in enumerate(lookup[n,a,l][q]): v[name(z,n,m)]+=probabilities[b]
                assert sum(v.values())==1
                zeros+=sum(x==0 for x in v.values()); vectors.append(v)
            left,right=vectors; same+=left==right
            cells=[[y,text(left[y]),text(right[y])] for y in range(n) if left[y] or right[y]]
            rows.append([q,cells])
        out.append(dict(key=[n,a,m,p],rows=rows,equal_states=same,zero_entries=zeros))
    return out

def consume(report,ss,allow_incomplete=False):
    errors=Counter(); details=[]
    def bad(code,detail=None):
        errors[code]+=1
        if len(details)<12: details.append([code,detail])
    if set(report)!={'schema','status','physical','law','kernel','decision'}: bad('REPORT_FIELDS')
    if report.get('schema')!='passive-membership-v1': bad('SCHEMA')
    if report.get('status')=='INCOMPLETE':
        if not allow_incomplete: bad('INCOMPLETE')
        if report.get('decision')!={'status':'INCOMPLETE'}: bad('FALSE_COMPLETE')
        if report.get('physical')!={'rows':[],'tables':[]} or report.get('law')!=[] or report.get('kernel')!=[]: bad('CAP_CONTENT')
        return dict(accepted=not errors,complete=False,errors=dict(errors),details=details,rows=0)
    if report.get('status')!='COMPLETE': bad('STATUS')
    if len(ss)==624:
        independent=[]
        for n,a in [(5,3),(83,27),(83,30)]:
            words=[]
            if n==5:
                for length in range(4):
                    for integer in range(3**length):
                        digits=[0]*length; value=integer
                        for pos in range(length-1,-1,-1): digits[pos]=value%3; value//=3
                        words.append(digits)
            else: words=[[],[0],[1],[2],[0,1],[0,2]]
            for m in range(2):
                for l in ['ADD','SWAP']:
                    for p in ['uniform','tied','distinct']:
                        independent.extend([[n,a,m,l,p,w] for w in words])
        if ss!=independent: bad('INDEPENDENT_SOURCE_CATALOGUE')
    tables=expected_tables(ss); rows=expected_rows(ss,tables)
    got=report.get('physical',{}); actual=got.get('rows',[])
    if set(got)!={'rows','tables'}: bad('PHYSICAL_FIELDS')
    if len(actual)!=len(rows): bad('ROW_COUNT',len(actual))
    expected_ids=[r['id'] for r in rows]
    if [r.get('id') for r in actual]!=expected_ids: bad('ROW_ORDER_OR_OMISSION')
    for index,r in enumerate(actual):
        if index>=len(rows): bad('EXTRA_ROW'); continue
        e=rows[index]
        if set(r)!=set(e): bad('ROW_FIELDS',index)
        for field in ('id','spec','wire','path','inverse','replay','weight'):
            if r.get(field)!=e[field]: bad('PHYSICAL_'+field.upper(),index)
        # Check every ACTUAL physical wire with original independent inverse.
        n,a,m,l,p,w=e['spec']; q=0; inv=[]; legal={(nn,aa,ll):t for nn,aa,ll,t in tables}[n,a,l]
        invname={name(z,n,m):z for z in range(n)}
        for y in r.get('wire',[]):
            target=invname.get(y,-1)
            candidates=sorted((z,b) for b,z in enumerate(legal[q]))
            index2=bisect_left(candidates,(target,-1))
            b=candidates[index2][1] if index2<len(candidates) and candidates[index2][0]==target else -1
            inv.append(b)
            if target<0: break
            q=target
        if inv!=w: bad('ACTUAL_SOURCE_INVERSE',index)
        q=0; replay=[]
        for b in inv:
            if b<0 or b>=a: replay.append(-1); continue
            q=legal[q][b]; replay.append(name(q,n,m))
        if replay!=r.get('wire'): bad('ACTUAL_REPLAY',index)
        if r.get('inverse')!=w: bad('REPORTED_SOURCE_INVERSE',index)
        if len(r.get('wire',[]))!=len(w): bad('LENGTH',index)
        # Injection is tested on the actual per-model catalogue, including epsilon.
    for l in ('ADD','SWAP'):
        seen=set()
        for r in actual:
            s=r.get('spec',[])
            if len(s)!=6 or s[3]!=l: continue
            key=tuple(s[:3])+tuple(s[4:5])+(tuple(r.get('wire',[])),)
            if key in seen: bad('NONINJECTION')
            seen.add(key)
    at=got.get('tables',[])
    if len(at)!=len(tables): bad('KERNEL_TABLE_COUNT')
    for k,t in enumerate(at):
        if k>=len(tables): bad('EXTRA_KERNEL_TABLE'); continue
        exp=tables[k]
        if t[:3]!=exp[:3]: bad('KERNEL_TABLE_ID')
        for q,targets in enumerate(t[3]):
            if q>=len(exp[3]): bad('EXTRA_STATE'); continue
            if targets!=exp[3][q]: bad('PHYSICAL_KERNEL',q)
            if len(set(targets))!=exp[1] or q in targets: bad('KERNEL_INJECTION_OR_DOUBLE',q)
        if len(t[3])!=len(exp[3]): bad('KERNEL_STATE_COUNT')
    laws=expected_masses(rows); kernels=expected_kernels(tables,ss)
    gl=report.get('law',[])
    if len(gl)!=len(laws): bad('LAW_TABLE_COUNT')
    for i,law in enumerate(gl):
        if i>=len(laws): bad('EXTRA_LAW'); continue
        exp=laws[i]
        if law.get('key')!=exp['key'] or law.get('scope')!=exp['scope']: bad('LAW_ID_SCOPE')
        if law.get('cells')!=exp['cells']:
            # Count actual atom-mass differences, as well as omitted zero/support cells.
            actualcells={tuple(x[0]):x[1:] for x in law.get('cells',[])}
            wanted={tuple(x[0]):x[1:] for x in exp['cells']}
            for atom in set(actualcells)|set(wanted):
                if actualcells.get(atom)!=wanted.get(atom): bad('ATOM_MASS_OR_SUPPORT')
        if law.get('totals')!=exp['totals']: bad('MASS_TOTAL')
    gk=report.get('kernel',[])
    if len(gk)!=len(kernels): bad('KERNEL_LAW_COUNT')
    for i,k in enumerate(gk):
        if i>=len(kernels): bad('EXTRA_KERNEL_LAW'); continue
        e=kernels[i]
        if k!=e:
            bad('KERNEL_MASS_OR_CRITERION',k.get('key'))
            for q,(gotrow,erow) in enumerate(zip(k.get('rows',[]),e['rows'])):
                if gotrow!=erow: bad('KERNEL_MASS_ROW',q)
    expected_decision={'status':'COMPLETE','kernel_equal':[[k['key'],k['equal_states']==k['key'][0]] for k in kernels],
                       'finite_equal':[[l['key'],all(x[1]==x[2] for x in l['cells'])] for l in laws],
                       'function_equal':True,'active_calibration_certifies':False,'law_equality_implies_function':False}
    pairs={}
    for r in rows:
        n,a,m,l,p,w=r['spec']; pairs.setdefault((n,a,m,p,tuple(w)),{})[l]=r['wire']
    expected_decision['function_equal']=all(v.get('ADD')==v.get('SWAP') for v in pairs.values())
    if report.get('decision')!=expected_decision: bad('DECISION')
    return dict(accepted=not errors,complete=True,errors=dict(errors),details=details,rows=len(actual),
                epsilon=sum(not r['spec'][5] for r in actual),law_tables=len(laws),kernel_states=sum(len(k['rows']) for k in kernels),
                full_kernel_entries=sum(2*k['key'][0]**2 for k in kernels),kernel_action_checks=sum(n*a for n,a,l,t in tables),
                atom_cells=sum(len(l['cells']) for l in laws))
