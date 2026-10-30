"""Untimed pre-freeze oracle, circuit faults and serialized adversarial routes."""
import copy
import itertools
from physical_audit import audit, legal_actions, replay
from certificate_checker import complete_check
from variant_485 import add_selectors, transition


def run(E):
    controls = {}; circuit_rows = 0; supplied_alternatives = 0
    root = E.G / 'extended_controls'; root.mkdir(exist_ok=True)
    # Exhaust each legal complete action and every current site, independently
    # of language, a planted key, or a larger trajectory's other constraints.
    for n in (4, 5, 6):
        readers = [0, 2]
        lists = [legal_actions(n, readers, a) for a in range(2)]
        for a, actions in enumerate(lists):
            for j, action in enumerate(actions):
                for x in range(n):
                    pool = E.B.IDPool(); clauses = []
                    def var(*name): return pool.id(name)
                    def exactly(xs):
                        clauses.extend(E.B.CardEnc.equals(xs, bound=1, vpool=pool,
                                                         encoding=E.B.EncType.seqcounter).clauses)
                    for letter, rows in enumerate(lists):
                        exactly([var('a', letter, k) for k in range(len(rows))])
                    add_selectors(var, exactly, clauses, lists, n)
                    clauses.append([var('a', a, j)])
                    p = [var('prev', q) for q in range(n)]
                    q = [var('next', z) for z in range(n)]
                    exactly(p); exactly(q); clauses.append([p[x]])
                    transition(var, clauses, p, q, a, (0, 0, 1), n)
                    target = action.index((x - 1) % n)
                    sol = E.B.Cadical195(bootstrap_with=clauses)
                    assert sol.solve(); yes = set(sol.get_model())
                    assert [z for z in range(n) if q[z] in yes] == [target]
                    moved = [z for z in range(n) if action[z] != z]
                    sites = [min(moved)] if moved else [n]
                    sites += [action[sites[0]], action[action[sites[0]]]] if moved else [n, n]
                    bits = [(z < n and (z + 1) % n == x) for z in sites]
                    assert [(var('h', 0, 0, 1, role) in yes) for role in range(3)] == bits
                    # Block the complete semantic next position AND all hit bits.
                    block = [-q[target]] + [(-var('h', 0, 0, 1, r) if bit else
                                             var('h', 0, 0, 1, r)) for r, bit in enumerate(bits)]
                    sol.add_clause(block); assert not sol.solve(); sol.delete()
                    circuit_rows += 1
    controls['exhaustive_local_transport_and_hit_truth_tables'] = True

    # Missing positive and negative implications are faults of the one frozen
    # circuit, not candidate encodings. Missing negatives can be redundant under
    # exactly-one: reject their canonical bytes even without a projection error.
    p = E.read(E.G/'development'/'solver'/'packet_485900000.json')
    k = E.read(E.G/'development'/'evaluator'/'answer_485900000.json')
    built = E.engine(p, 'variant', build_only=True)
    def is_hit(lit):
        obj = built['pool'].obj(abs(lit))
        return isinstance(obj, tuple) and obj[0] == 'h'
    def is_selector(lit):
        obj = built['pool'].obj(abs(lit))
        return isinstance(obj, tuple) and obj[0] == 's'
    positive = next(i for i,c in enumerate(built['clauses']) if len(c)==3 and
                    c[0]<0 and is_selector(c[0]) and c[1]<0 and c[2]>0 and is_hit(c[2]))
    negative = next(i for i,c in enumerate(built['clauses']) if len(c)==3 and
                    c[0]<0 and is_selector(c[0]) and c[1]>0 and c[2]<0 and is_hit(c[2]))
    f = E.G/'development'; specs=[(485900000,8,3,'free')]
    op=f/'solver'/'output_485900000_variant.json'; cp=op.with_suffix('.cnf')
    original_output=E.read(op); original_cnf=cp.read_bytes()
    for name, index in [('missing_positive_implication',positive),('missing_negative_implication',negative)]:
        damaged = built['clauses'][:index] + built['clauses'][index+1:]
        E.write_cnf(cp,built['pool'].top,damaged)
        out=copy.deepcopy(original_output);out['cnf']=E.digest(cp);E.dump(op,out)
        resealed=E.seal(f,[485900000])
        controls['rehashed_'+name]=E.reject(lambda:E.validate(f,specs,resealed))
    cp.write_bytes(original_cnf); E.dump(op,original_output)

    for name in ('selector','hit','full_model','malformed_oriented_action'):
        out=copy.deepcopy(original_output)
        if name=='selector':out['auxiliary']['selectors'][0][0]=[p['n']]
        elif name=='hit':out['auxiliary']['hits'][0]['true_roles']=[0,1]
        elif name=='full_model':out['full_model'].append(len(out['full_model'])+1)
        else:
            out['key']['actions'][0]=list(range(8))
            out['key']['actions'][0][0],out['key']['actions'][0][1]=1,0
        E.dump(op,out); resealed=E.seal(f,[485900000])
        controls['rehashed_'+name]=E.reject(lambda:E.validate(f,specs,resealed))
    E.dump(op,original_output)

    # A genuine auxiliary-only alternative: append an unconstrained Boolean to
    # the supplied formula. Two SAT assignments must remain one physical key.
    extra=E.SOURCES['variant'].replace(' build=time.monotonic()-t0',
        " free=var('fault_aux');clauses.append([free,-free])\n build=time.monotonic()-t0")
    b=E.engine(p,'variant',key=k,build_only=True,source=extra)
    sol=E.B.Cadical195(bootstrap_with=b['clauses']); assert sol.solve()
    model=sol.get_model(); positive_model={v for v in model if v>0}
    free=b['var']('fault_aux'); truth=free in positive_model
    sol.add_clause([-free if truth else free]);assert sol.solve()
    out={'key':k,'arm':'variant','auxiliary':E.extract_aux(b['pool'],set(v for v in sol.get_model() if v>0),8,3),'full_model':sol.get_model()}
    complete_check(p,out,b)
    positions=[k['deck'].index(c) for c in range(8)]
    choices=[b['ls'][a].index(t) for a,t in enumerate(k['actions'])]
    sol.add_clause([-b['initial'][c][x] for c,x in enumerate(positions)]+
                   [-b['var']('a',a,j) for a,j in enumerate(choices)])
    assert not sol.solve();sol.delete()
    controls['auxiliary_only_alternatives_blocked_by_complete_keys']=True

    fixtures=[]
    for n in (5,6):
        readers=[0,2]; lists=[legal_actions(n,readers,a) for a in range(2)]
        t0,t1=next((x,y) for x in lists[0] for y in lists[1] if
                   [x[y[z]] for z in range(n)] != [y[x[z]] for z in range(n)])
        key={'deck':list(range(n)),'actions':[t0,t1]}
        for name,words in [('noncommuting_repeat_reset',[[0,1,0,1,1,0],[1,0,1,0]]),
                           ('unused_action_card_suffix',[[0],[0]])]:
            packet={'n':n,'reads':readers,'shuffle':list(range(1,n))+[0],'words':words}
            packet['cipher']=replay(packet,key,observed=False)[2]
            assert audit(packet,key)['valid']
            for arm in E.ARMS:
                out=E.engine(packet,arm,key);assert out['status']=='SAT' and out['key']==key
            if name=='unused_action_card_suffix':
                alternative=copy.deepcopy(key)
                alternative['deck'][1],alternative['deck'][2]=alternative['deck'][2],alternative['deck'][1]
                alternative['actions'][1]=next(t for t in lists[1] if t!=t1)
                assert alternative!=key and audit(packet,alternative)['valid']
                # Both keys agree on observations yet have explicitly represented
                # different complete, unused components and post-emission updates.
                for arm in E.ARMS:
                    out=E.engine(packet,arm,alternative)
                    assert out['status']=='SAT' and out['key']==alternative
                    supplied_alternatives+=1
                assert replay(packet,key)[3] != replay(packet,alternative)[3]
            else:
                wrong_packet=copy.deepcopy(packet); wrong_packet['cipher']=[]
                for word in packet['words']:
                    deck=key['deck'][:]; ciphertext=[]
                    for a in word:
                        ciphertext.append(deck[readers[a]])
                        inverse=[key['actions'][a].index(x) for x in range(n)]
                        deck=[deck[(inverse[x]+1)%n] for x in range(n)]
                    wrong_packet['cipher'].append(ciphertext)
                assert not audit(wrong_packet,key)['valid']
                for arm in E.ARMS:
                    assert E.engine(wrong_packet,arm,key)['status']=='UNSAT_UNCERTIFIED'
            fixtures.append({'n':n,'name':name})
        for name,bad in [('transposition',[1,0]+list(range(2,n))),
                         ('nonpermutation',[0]*n)]:
            malformed=copy.deepcopy(key);malformed['actions'][0]=bad
            controls[f'N{n}_{name}_rejected']=not audit(packet,malformed)['valid']
    controls['noncommuting_wrong_orientation_rejected_by_both_arms']=True
    controls['nonplanted_unused_complete_keys_and_suffix_audited']=True

    # An empty-fibre packet through the same actual serialized writer, solver,
    # extractor/status adapter, validator, paired table and empty reconstruction.
    ef=root/'empty_route';seed=485900099
    packet={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],
            'words':[[0,1],[1,0]],'cipher':[[0,0],[0,0]]}
    E.dump(ef/'solver'/f'packet_{seed}.json',packet)
    for arm in E.ARMS:
        assert E.solve_file(ef/'solver'/f'packet_{seed}.json',arm,
                            ef/'solver'/f'output_{seed}_{arm}.json')['status']=='UNSAT_UNCERTIFIED'
    ss=E.seal(ef,[seed]); checked=E.validate(ef,[(seed,4,2,'free')],ss)
    assert all(r['status']=='UNSAT_UNCERTIFIED' for r in checked)
    # Independent finite certificate for this empty fibre.
    total=0; matches=0
    for deck in itertools.permutations(range(4)):
        for actions in itertools.product(*(legal_actions(4,[0,2],a) for a in range(2))):
            total+=1;matches+=audit(packet,{'deck':list(deck),'actions':list(actions)})['valid']
    assert total==600 and matches==0
    empty=root/'empty_reconstruction';assert not empty.exists()
    E.dump(empty/'solver'/f'packet_{seed}.json',packet)
    for arm in E.ARMS:
        E.shutil.copyfile(ef/'solver'/f'output_{seed}_{arm}.json',empty/'solver'/f'output_{seed}_{arm}.json')
    rechecked=E.validate(empty,[(seed,4,2,'free')],ss,cnf_dest=empty/'encodings')
    assert rechecked==checked
    # The production formatter must preserve both unsolved arms at cap cost.
    fixture_row=copy.deepcopy(E.read(f/'PAIRED.json')['rows'][0]);fixture_row['seed']=seed
    for arm in E.ARMS:
        raw=E.read(ef/'solver'/f'output_{seed}_{arm}.json')
        fixture_row['arms'][arm].update({field:raw.get(field) for field in
             ('status','end_to_end_s','build_s','serialization_s','load_s','solver_s','audit_s','variables','clauses','stats')})
        fixture_row['arms'][arm].update(valid=False,exact_key=False,capped_s=300)
    fixture_row.update(both_solved=False,capped_ratio=1.0)
    b=fixture_row['arms']['baseline'];v=fixture_row['arms']['variant']
    fixture_row.update(variable_reduction=1-v['variables']/b['variables'],
                       clause_reduction=1-v['clauses']/b['clauses'],changed_cnf=True)
    report=copy.deepcopy(E.read(f/'PAIRED.json'));report['rows']=[fixture_row]
    report['summary'].update(both_solved=0,solved_pair_geomean=None,solved_pair_ratios=[],all_case_capped_ratio=1.0)
    for arm in E.ARMS:
        report['summary']['arms'][arm].update(valid=0,exact_keys=0,total_capped_s=300,
            total_e2e_s=fixture_row['arms'][arm]['end_to_end_s'],
            statuses={'SAT':0,'UNKNOWN':0,'UNSAT_UNCERTIFIED':1,'INTERRUPTED':0})
    rendered=E.table(report); assert 'UNSAT_UNCERTIFIED' in rendered and 'over 0/1 pairs' in rendered
    E.dump(empty/'PAIRED.json',report);(empty/'TABLE.md').write_text(rendered)
    controls['empty_fibre_full_serialized_reconstruction_and_report']=True
    return {'controls':controls,'local_transition_truth_table_rows':circuit_rows,
            'nonplanted_supplied_larger_controls':supplied_alternatives,
            'fixtures':fixtures,'empty_route_legal_keys_exhausted':total,
            'auxiliary_only_assignments':2,'auxiliary_only_physical_keys':1}
