"""C: original-rule semantic consumer. Imports neither A nor B nor their helpers.

It reconstructs the full declared domain, checks actual physics AND recomputes
the supplied original inverse/replay on actual outputs, and never stops at the
first bad physical row. Shared recipe, schema and author are disclosed.
"""
import itertools
import math


def consume(report, recipe):
    issues, examples = {}, {}
    def check(ok, kind, witness):
        if not ok:
            issues[kind]=issues.get(kind,0)+1
            if kind not in examples:
                examples[kind]=witness
        return bool(ok)

    def transport(values, shift):
        n=len(values)
        out=[0]*n
        for i in range(n):
            out[(i+shift)%n]=(values[i]+shift)%n
        return out

    def readers(n,a,name):
        original=[0,2] if a==2 and n>=3 else list(range(a))
        if n==83:
            original=[2*b for b in range(a)]
        return [(z+name)%n for z in original]

    if report.get('complete') is False:
        empty = all(report.get(k)==([] if k not in ('graph','observer','decision') else
            {'vertices':[],'groups':[]} if k=='graph' else
            {'rows':[],'naming':[]} if k=='observer' else
            {'status':'INCOMPLETE','summary':{}})
            for k in ['graph','paths','physical','inverse','replay','observer','decision'])
        check(empty and report.get('reason')=='cap0','incomplete_contract',report.get('reason'))
        return {'accept':False,'status':'INCOMPLETE','well_formed_incomplete':not issues,
                'issues':issues,'examples':examples,'graph':[],'paths':[],
                'physical':[],'naming':[],'summary':{}}

    check(report.get('complete') is True,'completion',report.get('complete'))
    check(report.get('reason') is None,'reason',report.get('reason'))
    check(report.get('recipe')==recipe,'recipe',report.get('recipe'))
    check(report.get('rule')=='emit D(r_a); D <- D composed U_a',
          'rule',report.get('rule'))
    actual_graph=report.get('graph',{})
    actual_vertices=actual_graph.get('vertices',[])
    actual_groups=actual_graph.get('groups',[])
    truth_ids, expected_groups, graph_flags = [],[],[]
    vertex_index=0
    for n,a in recipe['tiny']:
        for name in recipe['names']:
            rr=readers(n,a,name)
            legal_vertices=[]
            arcs={}
            for permutation in itertools.permutations(range(n)):
                u=list(permutation)
                inverse=[u.index(z) for z in range(n)]
                lawful=inverse[rr[0]] not in rr
                identity=[n,a,rr,0,rr[0],u,name]
                candidates=[]
                if lawful:
                    legal_vertices.append(u)
                    truth_ids.append(identity)
                    arcs[tuple(u)]=[]
                for left in range(n):
                    for right in range(left+1,n):
                        candidate=[u[right] if k==left else u[left] if k==right else u[k]
                                   for k in range(n)]
                        preimage=candidate.index(rr[0])
                        permitted=lawful and preimage not in rr
                        candidates.append([left,right,permitted])
                        if permitted:
                            arcs[tuple(u)].append(tuple(candidate))
                expected={'id':identity,'legal':lawful,'candidates':candidates}
                actual=actual_vertices[vertex_index] if vertex_index<len(actual_vertices) else None
                ok=check(actual==expected,'graph_vertex_or_candidate',identity)
                graph_flags.append(ok)
                vertex_index+=1
            # Independent DFS reachability; not A's queue or B's matching union.
            unvisited=set(arcs)
            components=[]
            while unvisited:
                stack=[min(unvisited)]
                part=[]
                while stack:
                    v=stack.pop()
                    if v not in unvisited:
                        continue
                    unvisited.remove(v)
                    part.append(list(v))
                    stack.extend(arcs[v])
                components.append(sorted(part))
            components.sort()
            expected={'id':[n,a,rr,0,rr[0],name],
                'legal':len(legal_vertices),'rejected':math.factorial(n)-len(legal_vertices),
                'edges':sum(len(v) for v in arcs.values())//2,'components':components}
            expected_groups.append(expected)
            formula=(n-a)*math.factorial(n-1)
            check(len(legal_vertices)==formula and len(components)==int(a<n),
                  'theorem_vs_graph',[n,a,name])
            check(expected['edges']==formula*(n*(n-1)//2-a)//2,
                  'edge_formula',[n,a,name])
    check(len(actual_vertices)==vertex_index,'vertex_domain_size',len(actual_vertices))
    check(actual_groups==expected_groups,'components',actual_groups)

    expected_path_ids=list(truth_ids)
    native_targets=[]
    if recipe['native']:
        for a in [27,30]:
            for name in recipe['names']:
                rr=readers(83,a,name)
                start=transport([(q+1)%83 for q in range(83)],name)
                goal=transport([(q+3)%83 for q in range(83)],name)
                identity=[83,a,rr,0,rr[0],start,name]
                expected_path_ids.append(identity)
                native_targets.append((identity,goal))
    actual_paths=report.get('paths',[])
    check(len(actual_paths)==len(expected_path_ids),'path_domain_size',len(actual_paths))
    path_flags=[]
    lengths=[]
    for index,identity in enumerate(expected_path_ids):
        n,a,rr,source,dist,start,name=identity
        if n==83:
            goal=next(v for k,v in native_targets if k==identity)
        else:
            goal=list(range(n))
            free=min(x for x in range(n) if x not in rr)
            goal[dist],goal[free]=goal[free],goal[dist]
        path=actual_paths[index] if index<len(actual_paths) and isinstance(actual_paths[index],dict) else {}
        states=path.get('states',[])
        pairs=path.get('swaps',[])
        bound=n-2 if start.index(dist)==goal.index(dist) else n-1
        ok=check(path.get('id')==identity and path.get('target')==goal and
                 len(states)==len(pairs)+1 and bool(states) and
                 states[0]==start and states[-1]==goal and len(pairs)<=bound,
                 'path_endpoints_or_bound',identity)
        for step,state in enumerate(states):
            lawful=(isinstance(state,list) and len(state)==n and
                    all(type(z) is int and 0<=z<n for z in state) and len(set(state))==n and
                    dist not in [state[z] for z in rr])
            ok=check(lawful,'path_state',[identity,step,state]) and ok
        for step,pair in enumerate(pairs):
            valid=(isinstance(pair,list) and len(pair)==2 and
                   all(isinstance(z,int) for z in pair) and 0<=pair[0]<pair[1]<n)
            if valid and step+1<len(states) and len(states[step])==n:
                expected=list(states[step])
                expected[pair[0]],expected[pair[1]]=expected[pair[1]],expected[pair[0]]
                valid=expected==states[step+1]
            else:
                valid=False
            ok=check(valid,'path_transposition',[identity,step,pair]) and ok
        path_flags.append(ok)
        lengths.append(len(pairs))

    physical_ids=list(truth_ids)
    for identity,goal in native_targets:
        physical_ids.extend([identity,identity[:5]+[goal,identity[-1]]])
    physical=report.get('physical',[])
    inv_rows=report.get('inverse',[])
    rep_rows=report.get('replay',[])
    expected_observers=[]
    physical_flags=[]
    expected_keys=[]
    pi_bases={}
    naming=[]
    row_index=0
    epsilon=events_total=0
    for identity in physical_ids:
        n,a,rr,source,dist,u,name=identity
        cycle=transport([(q+1)%n for q in range(n)],name)
        menu=[u]+[cycle]*(a-1)
        seed=transport([n-1-q for q in range(n)],name)
        all_legal=[rr[b] not in {menu[b][z] for z in rr} for b in range(a)]
        check(all(all_legal),'universal_bank_legality',identity)
        for word in recipe['words']:
            if any(b>=a for b in word):
                continue
            expected_keys.append([identity,word])
            epsilon+=int(not word)
            events_total+=len(word)
            row=physical[row_index] if row_index<len(physical) and isinstance(physical[row_index],dict) else {}
            actual_events=row.get('events',[])
            if not isinstance(actual_events,list):
                actual_events=[]
            expected=seed[:]
            inverse_deck=seed[:]
            replay_deck=seed[:]
            decoded=[]
            replayed=[]
            normative=[]
            physics=(row.get('id')==identity and row.get('word')==word and
                     row.get('reset')==seed and row.get('legal_actions')==all_legal and
                     len(actual_events)==len(word) and
                     set(row)=={'id','word','reset','legal_actions','events'})
            bank_ok=copy_ok=reset_ok=True
            outputs=[]
            for tick,b in enumerate(word):
                current_bank=[expected[z] for z in rr]
                y=expected[rr[b]]
                expected=[expected[menu[b][z]] for z in range(n)]
                want={'a':b,'r':rr[b],'y':y,'bank':current_bank,'state':expected[:],
                    'copy_y':(y+1)%n,'reset_y':y}
                normative.append(want)
                actual=actual_events[tick] if tick<len(actual_events) and isinstance(actual_events[tick],dict) else {}
                physics=physics and all(actual.get(k)==want[k] for k in ['a','r','y','bank','state'])
                physics=physics and set(actual)==set(want)
                out=actual.get('y')
                outputs.append(out)
                actual_bank=actual.get('bank',[])
                bank_ok=bank_ok and len(actual_bank)==a and len(set(actual_bank))==a
                state=actual.get('state',[])
                copy_ok=copy_ok and isinstance(out,int) and actual.get('copy_y')==(out+1)%n
                reset_ok=reset_ok and actual.get('reset_y')==out
                # Original supplied inverse, applied to ACTUAL outputs.
                found=[k for k in range(a) if inverse_deck[rr[k]]==out]
                recovered=found[0] if len(found)==1 else None
                if recovered is not None:
                    inverse_deck=[inverse_deck[menu[recovered][z]] for z in range(n)]
                decoded.append([recovered,inverse_deck[:]])
                replay_out=None
                if recovered is not None:
                    replay_out=replay_deck[rr[recovered]]
                    replay_deck=[replay_deck[menu[recovered][z]] for z in range(n)]
                replayed.append([replay_out,replay_deck[:]])
            inverse_ok=[d[0] for d in decoded]==word
            replay_ok=([d[0] for d in replayed]==outputs and
                       [d[1] for d in replayed]==[e.get('state') for e in actual_events])
            no_double=all(outputs[k]!=outputs[k-1] for k in range(1,len(outputs)))
            flags=[bool(physics),inverse_ok,replay_ok,bank_ok,no_double,copy_ok,reset_ok]
            physical_flags.append(flags)
            check(physics,'physical_rule',[identity,word,normative,actual_events])
            check(inverse_ok,'source_law',[identity,word,[d[0] for d in decoded]])
            check(replay_ok,'actual_replay',[identity,word])
            check(bank_ok,'bank_injection',[identity,word])
            check(no_double,'no_doubles',[identity,word])
            check(copy_ok,'copy_covariance',[identity,word])
            check(reset_ok,'common_reset',[identity,word])
            supplied_inv=inv_rows[row_index] if row_index<len(inv_rows) else None
            supplied_rep=rep_rows[row_index] if row_index<len(rep_rows) else None
            check(supplied_inv==decoded,'inverse_implementation',[identity,word,supplied_inv,decoded])
            check(supplied_rep==replayed,'replay_implementation',[identity,word])
            # The observer must describe its ACTUAL supplied inverse and replay.
            supplied_source_ok=isinstance(supplied_inv,list) and [x[0] for x in supplied_inv]==word
            supplied_replay_ok=(isinstance(supplied_rep,list) and
                [x[0] for x in supplied_rep]==outputs and
                [x[1] for x in supplied_rep]==[e.get('state') for e in actual_events])
            expected_observers.append([bool(physics),supplied_source_ok,supplied_replay_ok,
                                       bank_ok,no_double,copy_ok,reset_ok])
            # Explicit full-law covariance on ACTUAL physical rows, including mutants.
            key=(n,a,tuple(transport(u,-name)),tuple(word))
            if name==0:
                pi_bases[key]=row
            else:
                old=pi_bases.get(key,{})
                ok=(len(old.get('events',[]))==len(actual_events) and
                    row.get('reset')==transport(old.get('reset',seed),1))
                for left,right in zip(old.get('events',[]),actual_events):
                    ok=ok and left['a']==right.get('a') and (left['r']+1)%n==right.get('r')
                    for field in ['y','copy_y','reset_y']:
                        ok=ok and (left[field]+1)%n==right.get(field)
                    ok=ok and [(z+1)%n for z in left['bank']]==right.get('bank')
                    for field in ['state']:
                        ok=ok and transport(left[field],1)==right.get(field)
                naming.append(bool(ok))
                check(ok,'whole_rule_naming',[identity,word])
            row_index+=1
    for field in ['physical','inverse','replay']:
        check(len(report.get(field,[]))==row_index,field+'_domain_size',len(report.get(field,[])))
    expected_observer={'rows':expected_observers,'naming':naming}
    check(report.get('observer')==expected_observer,'observer',None)
    summary={'vertices':vertex_index,'legal':len(truth_ids),
        'rejected':vertex_index-len(truth_ids),'candidates':sum(math.factorial(n)*n*(n-1)//2*len(recipe['names']) for n,a in recipe['tiny']),
        'edges':sum(g['edges'] for g in expected_groups),
        'components':sum(len(g['components']) for g in expected_groups),
        'paths':len(expected_path_ids),'max_path':max(lengths,default=0),
        'physical':row_index,'events':events_total,'epsilon':epsilon,
        'failures':[sum(not x[k] for x in expected_observers) for k in range(7)],
        'naming_failures':sum(not x for x in naming)}
    status='PASS' if all(all(x) for x in expected_observers) and all(naming) else 'FAIL'
    check(report.get('decision')=={'status':status,'summary':summary},'decision_or_summary',summary)
    check(set(report)=={'complete','reason','recipe','rule','graph','paths','physical',
                         'inverse','replay','observer','decision'},'report_shape',sorted(report))
    return {'accept':not issues,'status':'PASS' if not issues else 'REJECT',
            'well_formed_incomplete':False,'issues':issues,'examples':examples,
            'graph':graph_flags,'paths':path_flags,'physical':physical_flags,
            'naming':naming,'summary':summary}
