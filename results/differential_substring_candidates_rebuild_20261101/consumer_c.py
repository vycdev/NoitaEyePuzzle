"""C: cumulative-source/set engine; imports neither producer physics nor observer."""
from collections import Counter

def expected(q):
    A,N=q['A'],q['N']; coordinate={}
    for index in range(N): coordinate[q['rho'][index]]=index
    previous=q['p0']; sums=[]; total=0
    for label in q['wire']:
        if label not in coordinate: return []
        now=coordinate[label]; digit=(now-previous-1)%N
        if digit>=A: return []
        total=(total+digit)%A; sums.append(total); previous=now
    paths=[]
    for s,st in q['I']:
        word=[(s+c)%A for c in sums]; chain=[st]
        for a in word: chain.append(q['dfa'][chain[-1]][a])
        paths.append(dict(entry=[s,st],source=word,grammar=chain,accept=chain[-1] in q['F']))
    return paths

def check(report,queries,constructs):
    errors=Counter(); samples=[]; visited=0; path_visits=0; expected_paths=0
    def bad(kind,where):
        errors[kind]+=1
        if len(samples)<30: samples.append([kind,where])
    def same(a,b,k,w):
        if a!=b: bad(k,w)
    same(report.get('protocol'),'859-DIFF-v1','report','protocol')
    complete=report.get('complete'); cap=report.get('cap')
    if not complete and cap!=0: bad('completion','unknown incomplete')
    if complete and cap==0: bad('completion','cap0 claimed complete')
    rows=report.get('rows',[])
    same(len(rows),len(queries),'rows','count')
    for index,q in enumerate(queries):
        visited+=1; identity=q['id']; row=rows[index] if index<len(rows) else None
        want=expected(q); expected_paths+=len(want)
        # Actual query construction gets the same full independent physics checks.
        def inspect(word,entry,phys,inv,where):
            A,N=q['A'],q['N']; states=phys.get('states',[]); ys=phys.get('wire',[]); ds=phys.get('digits',[])
            same(len(states),len(word)+1,'physical_shape',where)
            same(len(ys),len(word),'physical_shape',where); same(len(ds),len(word),'physical_shape',where)
            same(states[0] if states else None,[entry[0],q['p0']],'physical_entry',where)
            for t,a in enumerate(word):
                if t+1>=len(states) or t>=len(ys) or t>=len(ds): continue
                s,p=states[t]; ss,pp=states[t+1]; lawful=(a-s)%A
                if ds[t]!=lawful or ss!=a or pp!=(p+1+lawful)%N: bad('physical_source_law',where)
                if not 0<=pp<N or (0<=pp<N and ys[t]!=q['rho'][pp]): bad('physical_label',where)
            # Original DIFF inverse of ACTUAL wire, from ACTUAL predecessor/register.
            recovered=[]; valid=True
            if states:
                reg,pos=states[0]
                for label in ys:
                    choices=[k for k in range(N) if q['rho'][k]==label]
                    if len(choices)!=1: valid=False; break
                    nxt=choices[0]; d=(nxt-pos-1)%N
                    if d>=A: valid=False; break
                    reg=(reg+d)%A; recovered.append(reg); pos=nxt
                actual=dict(valid=valid,source=recovered,final=[reg,pos])
                same(inv,actual,'inverse_field',where)
                if not valid or recovered!=word: bad('source_inverse',where)
            else: bad('inverse_shape',where)
        seed=constructs[index]
        if not seed.get('input_edit'): same(seed['physical']['wire'],q['wire'],'query_construction',identity)
        inspect(seed['source'],[0,0],seed['physical'],seed['inverse'],identity+'/construction')
        if row is None: bad('missing_row',identity); path_visits+=len(want); continue
        same(row.get('query'),q,'query',identity)
        same(row.get('construction'),seed,'construction',identity)
        actual=row.get('paths',[])
        target=want if complete else []
        same(len(actual),len(target),'path_count',identity)
        for j in range(max(len(want),len(actual))):
            path_visits+=1
            if j>=len(actual):
                if complete: bad('missing_path',identity)
                continue
            p=actual[j]
            if j>=len(target): bad('extra_path',identity)
            else:
                for field in ('entry','source','grammar','accept'): same(p.get(field),target[j][field],'candidate_'+field,identity)
            inspect(p.get('source',[]),p.get('entry',[0,0]),p.get('physical',{}),p.get('inverse'),identity+'/'+str(j))
            same(p.get('physical',{}).get('wire'),q['wire'],'replay_wire',identity)
        # Independently group EXPECTED sources. Separately validate actual group joins.
        groups={}
        for j,p in enumerate(target):
            if p['accept']: groups.setdefault(tuple(p['source']),[]).append(j)
        canonical=[dict(word=list(w),paths=groups[w]) for w in sorted(groups)]
        supplied=row.get('groups',[]); same(supplied,canonical,'groups',identity)
        diagnostics=[]; certificate=[]; covered=set()
        for gi,g in enumerate(supplied):
            found=[]
            for pi in g.get('paths',[]):
                if not isinstance(pi,int) or not 0<=pi<len(actual): diagnostics.append(['missing_path',gi,pi]); continue
                if actual[pi].get('source')!=g.get('word') or not actual[pi].get('accept'): diagnostics.append(['inconsistent_join',gi,pi])
                else: found.append(pi); covered.add(pi)
            if not found: diagnostics.append(['empty_join',gi])
            certificate.append(found[0] if found else None)
        for pi,p in enumerate(actual):
            if p.get('accept') and pi not in covered: diagnostics.append(['ungrouped_path',pi])
        kind='NONE' if not supplied else 'UNIQUE' if len(supplied)==1 else 'AMBIGUOUS'
        obs=dict(kind=kind,distinct_sources=len(supplied),state_multiplicity=sum(len(g.get('paths',[])) for g in supplied),diagnostics=diagnostics,certificate=certificate[:2])
        same(row.get('observer'),obs,'observer',identity)
        if kind=='AMBIGUOUS' and len(certificate)>=2 and all(isinstance(i,int) for i in certificate[:2]):
            if actual[certificate[0]]['source']==actual[certificate[1]]['source']: bad('certificate_distinctness',identity)
        decision='INCOMPLETE' if not complete else 'INVALID_REPORT' if diagnostics else kind
        same(row.get('decision'),decision,'verdict',identity)
        # The source certificate refers to complete, checked paths; distinct words are essential.
        if len(canonical)>1 and canonical[0]['word']==canonical[1]['word']: bad('certificate',identity)
    same(report.get('summary'),dict(rows=len(rows),distinct_sources=sum(len(r.get('groups',[])) for r in rows)),'summary','all')
    # Independent carried relation from actual accepted prefix endpoints.
    byid={q['id']:q for q in queries}
    if 'suffix' in byid:
        prefix=byid['prefix']; suffix=byid['suffix']; ends=set()
        for p in expected(prefix):
            if p['accept']: ends.add((p['source'][-1],p['grammar'][-1]))
        same(sorted(map(list,ends)),sorted(suffix['I']),'carried_I','suffix')
        boundary=prefix['rho'].index(prefix['wire'][-1])
        same(suffix['p0'],boundary,'carried_p','suffix')
    return dict(pass_gate=not errors,rows_visited=visited,paths_visited=path_visits,expected_paths=expected_paths,errors=dict(sorted(errors.items())),samples=samples)

def verify_declared_mutant(report,law):
    """Independent named-rule audit, separate from detecting lawful-DIFF failure."""
    faults=[]; events=0; traces=0; unchanged=0
    for row in report['rows']:
        q=row['query']; A,N=q['A'],q['N']; row_changed=False
        collection=[row['construction']]+row['paths']
        for item in collection:
            word=item['source']; physical=item['physical']; traces+=1
            if len(physical['states'])!=len(word)+1: faults.append([q['id'],'shape']); continue
            for t,letter in enumerate(word):
                events+=1; state,pos=physical['states'][t]; next_state,next_pos=physical['states'][t+1]
                shift=(letter+state)%A if law=='PLUS' else (letter-state)%A
                end_register=shift if law=='STATE_B' else letter
                end_coordinate=(pos+1+shift)%N
                if physical['digits'][t]!=shift or next_state!=end_register or next_pos!=end_coordinate or physical['wire'][t]!=q['rho'][end_coordinate]: faults.append([q['id'],t])
                if shift!=(letter-state)%A or end_register!=letter: row_changed=True
        if not row_changed: unchanged+=1
    return dict(pass_gate=not faults,law=law,rows_visited=len(report['rows']),traces=traces,events=events,unchanged_rows=unchanged,errors=faults[:30],error_count=len(faults))
