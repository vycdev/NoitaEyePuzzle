"""C: independent arithmetic offset enumeration and full semantic report consumer.

No A/B physical/grammar/inverse/observer kernel is imported. Shared parser/schema
and literal input recipes are deliberate; every expected and reported row is read.
"""
ATLAS={}
def invnames(q,m):
    key=tuple(q['rho']); N=q['N']
    if key not in ATLAS:
        found={}
        for label in key:
            choices=[p for p in range(N) if key[p]==label]
            assert len(choices)==1; found[label]=choices[0]
        ATLAS[key]=found; m.add(coord=N*N)
    return ATLAS[key]

def step(g,A,state,a):
    if g=='FREE': return 0
    if g=='NOZERO': return int(state==1 or a==0)
    if g=='STARTZERO': return (1 if a==0 else 2) if state==0 else state
    if g=='NOEQUAL': return A+1 if state==A+1 or state==a+1 else a+1
    raise ValueError(g)

def inverse(q,wire,s,m):
    # Direct cumulative source law, independent of the producer recurrence.
    names=invnames(q,m); p=q['p0']; initial=s; total=0; source=[]; states=[[s,p]]
    m.add(occ=1,coord=2)
    for y in wire:
        if y not in names: return dict(source=None,states=states)
        z=names[y]; digit=(z-p-1+q['N'])%q['N']
        if not 0<=digit<q['A']: return dict(source=None,states=states)
        total+=digit; a=(initial+total)%q['A']; source.append(a); states.append([a,z]); p=z
        m.add(coord=8,transitions=1)
    return dict(source=source,states=states)

def forward(q,word,s,m):
    p=q['p0']; states=[[s,p]]; wire=[]; m.add(occ=1,coord=2)
    for a in word:
        difference=a-s
        while difference<0: difference+=q['A']
        digit=difference%q['A']; p=(p+digit+1)%q['N']; s=a
        y=q['rho'][p]
        states.append([s,p]); wire.append(y); m.add(coord=8,transitions=1)
    return dict(wire=wire,states=states)

def consume(report,queries,m,allow_incomplete=False):
    errors=[]; checked=0; physical=0; source_fail=0; all_expected=[]; expected_obs=[]; expected_dec=[]
    def check(condition,kind,ident):
        if not condition: errors.append([kind,ident])
    check(set(report)=={'schema','status','expected','rows','observer','decision','summary'},'report_fields','all')
    check(report.get('schema')=='diff-candidates-856-v1','schema','all')
    status=report.get('status'); check(status in ('COMPLETE','INCOMPLETE'),'status','all')
    check(report.get('expected')==len(queries),'expected','all')
    actual=report.get('rows',[]); check(len(actual)==len(queries),'row_count','all')
    for index,q in enumerate(queries):
        ident=q['id']; row=actual[index] if index<len(actual) else {}; checked+=1
        check(row.get('query')==q,'query',ident)
        check(set(row)=={'query','valid','paths','candidates'},'row_fields',ident)
        names=invnames(q,m); digits=[]; p=q['p0']; valid=True
        for y in q['wire']:
            if y not in names: valid=False; break
            z=names[y]; b=(z-p-1)%q['N']; p=z
            if b>=q['A']: valid=False; break
            digits.append(b)
        check(row.get('valid')==valid,'validity',ident)
        paths=row.get('paths',[]); accepted={}; rejected=0; expected_paths=[]
        limit=len(q['I']) if valid else 0
        if status=='INCOMPLETE' and allow_incomplete:
            check(len(paths)<=limit,'incomplete_bound',ident); limit=len(paths)
        check(len(paths)==limit,'path_count',ident)
        for j,(s,start) in enumerate(q['I'][:limit]):
            # Exactly three C constructions: query inverse/source, expected
            # physical replay, and inverse of ACTUAL reported physical replay.
            recovered=inverse(q,q['wire'],s,m); word=recovered['source']
            grammar=[start]; state=start
            for a in word:
                state=q['dfa'][state][a]; grammar.append(state); m.add(grammar=1,coord=4)
            yes=state in q['F']; rejected+=not yes
            expected_replay=forward(q,word,s,m)
            pa=paths[j] if j<len(paths) else {}
            observed_replay=pa.get('replay',{})
            recovered_actual=inverse(q,observed_replay.get('wire',[]),s,m)
            expected=dict(initial=[s,start],source=word,grammar=grammar,accepted=yes,replay=expected_replay,inverse=recovered_actual)
            check(pa==expected,'path_fields',ident+':'+str(j))
            same=observed_replay==expected_replay
            check(same,'physical_source_law',ident+':'+str(j)); physical+=not same
            source_ok=recovered_actual['source']==word
            check(source_ok,'source_inverse',ident+':'+str(j)); source_fail+=not source_ok
            check(expected_replay['wire']==q['wire'],'expected_replay',ident+':'+str(j))
            if yes: accepted.setdefault(tuple(word),[]).append([s,start])
            expected_paths.append(expected); m.add(incidences=1)
        groups=[dict(source=list(w),initial=sorted(v)) for w,v in sorted(accepted.items())]
        check(row.get('candidates')==groups,'candidate_set',ident)
        k=len(groups); witness=None
        if k>1:
            indices=[]
            for group in groups[:2]:
                indices.append(next(j for j,p in enumerate(expected_paths) if p['accepted'] and p['source']==group['source']))
            witness=indices; m.add(pairs=1)
            # Explicit certificate check: every entry/end/DFA/path already checked.
            check(expected_paths[indices[0]]['source']!=expected_paths[indices[1]]['source'],'certificate_distinct',ident)
            check(all(expected_paths[j]['replay']['wire']==q['wire'] for j in indices),'certificate_wire',ident)
        obs=dict(id=ident,valid=valid,distinct=k,initial_multiplicity=sum(map(len,accepted.values())),rejected=rejected,ambiguity=witness)
        expected_obs.append(obs)
        expected_dec.append(dict(id=ident,verdict='NONE' if k==0 else ('UNIQUE' if k==1 else 'AMBIGUOUS')))
        all_expected.append(dict(id=ident,distinct=k,multiplicity=obs['initial_multiplicity'],rejected=rejected))
    check(report.get('observer')==expected_obs,'observer','all')
    check(report.get('decision')==expected_dec,'decision','all')
    hist={}
    for o in expected_obs: hist[str(o['distinct'])]=hist.get(str(o['distinct']),0)+1
    check(report.get('summary')==dict(rows=len(queries),histogram=hist,initial_multiplicity=sum(o['initial_multiplicity'] for o in expected_obs)),'summary','all')
    if status=='INCOMPLETE': check(allow_incomplete,'incomplete_not_complete','all')
    m.tree(report)
    return dict(ok=not errors,status=status,checked_rows=checked,errors=errors,
                physical_failures=physical,source_failures=source_fail,rows=all_expected)
