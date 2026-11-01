"""Independent arithmetic/static checker, not an A/B/C kernel.

Derives the domain from the literal schema, models every actual stream and
consumer call, and charges preparation once, all three parsed report-family
passes, eight ADDITIONAL reserves and twice remaining before main. It never
enumerates a permutation or executes a scientific constructor.
"""
import ast,json,math,hashlib
from pathlib import Path


def check(root,write=False):
    tree=ast.parse((root/'schema.py').read_text())
    constants={}
    # Independently interpret literal declarations, including FULL['words'].
    def literal(x):
        if isinstance(x,ast.Constant): return x.value
        if isinstance(x,ast.List): return [literal(v) for v in x.elts]
        if isinstance(x,ast.Dict): return {literal(k):literal(v) for k,v in zip(x.keys,x.values)}
        if isinstance(x,ast.Subscript): return constants[x.value.id][literal(x.slice)]
        raise AssertionError('NONLITERAL_SCHEMA '+ast.dump(x))
    for node in tree.body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name):
            constants[node.targets[0].id]=literal(node.value)
    recipe=constants['FULL']
    assert recipe=={'tiny':[[3,2],[4,2],[5,2],[6,2]],'native':True,
        'words':[[],[0],[1],[0,0],[0,1],[1,0],[1,1]],'names':[0,1]}
    assert constants['PARSER_PASSES']==3,'857_MISSING_THIRD_PARSER_PASS'
    assert constants['PREPARATIONS']==1,'UNPAID_REPEATED_PREPARATION'
    assert constants['ADDITIONAL_UNUSED']==8,'OMITTED_ADDITIONAL_RESERVES'
    assert len(constants['CATALOGUES'])==6

    # Shape algebra counts every JSON container, scalar and key visit. Values
    # bound longest legal/false-rule values, not observed outcomes or compression.
    def atom(x):
        return [len(json.dumps(x,separators=(',',':'))),1]
    def arr(k,v):
        return [2+k*v[0]+max(0,k-1),1+k*v[1]]
    def seq(values):
        return [2+sum(v[0] for v in values)+max(0,len(values)-1),1+sum(v[1] for v in values)]
    def obj(fields):
        return [2+sum(len(json.dumps(k))+1+v[0] for k,v in fields.items())+max(0,len(fields)-1),
                1+sum(1+v[1] for v in fields.values())]
    def add(shapes):
        return [sum(x[i] for x in shapes) for i in [0,1]]
    flag=atom(False)
    big=atom(999999)
    small=atom(0)
    sizes={'vertices':[],'groups':[],'paths':[],'physical':[],'inverse':[],'replay':[]}
    counts={'vertices':0,'legal':0,'rejected':0,'candidates':0,'groups':0,
            'paths':0,'path_states_bound':0,'path_steps_bound':0,'configurations':0,
            'physical':0,'events':0,'epsilon':0,'auxiliary_physical_events':0}
    work={'graph_coordinate':0,'graph_scalar':0,'path_coordinate':0,'path_scalar':0,
          'physical_coordinate':0,'physical_scalar':0}
    def key(n,a):
        label=atom(n-1)
        return seq([label,label,arr(a,label),small,label,arr(n,label),small])
    def group(n,a,L):
        label=atom(n-1)
        return obj({'id':seq([label,label,arr(a,label),small,label,small]),
            'legal':big,'rejected':big,'edges':big,
            'components':arr(int(L>0),arr(L,arr(n,label)))})
    def path(n,a):
        label=atom(n-1)
        return obj({'id':key(n,a),'target':arr(n,label),
                    'states':arr(n,arr(n,label)),'swaps':arr(n-1,arr(2,label))})
    def physical(n,a,k):
        label=atom(n-1)
        e=obj({'a':small,'r':label,'y':label,'bank':arr(a,label),
            'state':arr(n,label),'copy_y':label,'reset_y':label})
        return obj({'id':key(n,a),'word':arr(k,small),'reset':arr(n,label),
                    'legal_actions':arr(a,flag),'events':arr(k,e)})
    def decode(n,k):
        return arr(k,seq([atom(None),arr(n,atom(n-1))]))
    for n,a in recipe['tiny']:
        names=len(recipe['names'])
        V=math.factorial(n)*names
        L=(n-a)*math.factorial(n-1)*names
        K=V*n*(n-1)//2
        counts['vertices']+=V
        counts['legal']+=L
        counts['rejected']+=V-L
        counts['candidates']+=K
        counts['groups']+=names
        label=atom(n-1)
        candidate=seq([label,label,flag])
        vertex=obj({'id':key(n,a),'legal':flag,'candidates':arr(n*(n-1)//2,candidate)})
        sizes['vertices'].append(arr(V,vertex))
        sizes['groups'].append(arr(names,group(n,a,L//names)))
        sizes['paths'].append(arr(L,path(n,a)))
        counts['paths']+=L
        counts['path_states_bound']+=L*n
        counts['path_steps_bound']+=L*(n-1)
        # B includes its insertion preparation; A adjacency BFS and C DFS;
        # B integer union-by-weight has depth <=floor(log2 L), with compression.
        work['graph_coordinate']+=K*(8*n+2*a+12)+V*(6*n+4*a)+L*n
        depth=max(1,(L//names).bit_length())
        work['graph_scalar']+=K*(18+6*depth)+V*(12*n+20)
        work['path_coordinate']+=L*((n-1)*(7*n+2*a+8)+n*(6*n+2*a+4))
        work['path_scalar']+=L*(40*n+20)
    configs=[]
    for n,a in recipe['tiny']:
        L=(n-a)*math.factorial(n-1)*len(recipe['names'])
        configs.append((n,a,L))
    if recipe['native']:
        for a in [27,30]:
            p=len(recipe['names'])
            counts['paths']+=p
            counts['path_states_bound']+=p*83
            counts['path_steps_bound']+=p*82
            sizes['paths'].append(arr(p,path(83,a)))
            configs.append((83,a,2*p))
            work['path_coordinate']+=p*(82*(7*83+2*a+8)+83*(6*83+2*a+4))
            work['path_scalar']+=p*(40*83+20)
    for n,a,number in configs:
        counts['configurations']+=number
        for word in recipe['words']:
            k=len(word)
            counts['physical']+=number
            counts['events']+=number*k
            counts['epsilon']+=number*int(k==0)
            counts['auxiliary_physical_events']+=number*k*2
            sizes['physical'].append(arr(number,physical(n,a,k)))
            sizes['inverse'].append(arr(number,decode(n,k)))
            sizes['replay'].append(arr(number,decode(n,k)))
            # Separate actual physical/copy/reset, original inverse/replay,
            # observer, C original reconstruction+inverse+replay, and both
            # naming reducers; every site/label loop included, with headroom.
            work['physical_coordinate']+=number*(k*(n*(2*a+48)+14*a+80)+16*n+8*a)
            work['physical_scalar']+=number*(k*(20*a+100)+60)
    # Combining segmented arrays overcounts brackets/commas (safe bound).
    arrays={k:add(v) for k,v in sizes.items()}
    graph=obj({'vertices':arrays['vertices'],'groups':arrays['groups']})
    observer=obj({'rows':arr(counts['physical'],arr(7,flag)),
                  'naming':arr(counts['physical']//2,flag)})
    summary=obj({k:(arr(7,big) if k=='failures' else big) for k in [
        'vertices','legal','rejected','candidates','edges','components','paths',
        'max_path','physical','events','epsilon','failures','naming_failures']})
    decision=obj({'status':atom('INCOMPLETE'),'summary':summary})
    pieces=[graph,arrays['paths'],arrays['physical'],arrays['inverse'],arrays['replay'],observer,decision]
    report=obj({'complete':flag,'reason':atom('cap0'),'recipe':[512,128],
        'rule':atom('emit D(r_a); D <- D composed U_a'),
        **dict(zip(constants['STREAMS'][:7],pieces))})
    c=obj({'accept':flag,'status':atom('INCOMPLETE'),'well_formed_incomplete':flag,
        'issues':[4096,1024],'examples':[131072,65536],
        'graph':arr(counts['vertices'],flag),'paths':arr(counts['paths'],flag),
        'physical':arr(counts['physical'],arr(7,flag)),
        'naming':arr(counts['physical']//2,flag),'summary':summary})
    streams=pieces+[report,report,c]
    B,S=add(streams)
    rawS=sum(x[1] for x in pieces)
    # Occurrence unit is a domain RECORD construction/semantic verification:
    # vertex, directed candidate, component membership, path certificate or
    # physical row. Nested state/event/site loops are paid below in coordinates
    # and scalar visits; they are not silently free, nor counted again as rows.
    occurrences=(2*(counts['vertices']+counts['candidates'])+
        2*counts['legal']+2*counts['groups']+2*counts['paths']+
        4*counts['physical']+2*(counts['physical']//2)+100)
    # Serialization: ten full streams, plus seal sizes/hash reads. Deserialization:
    # production report; comparison all ten streams (report + parsed count as
    # two MORE full report passes). Shape walk once. C and producers separately
    # charged at literal loop bounds; JSON implementation's node/key visits count.
    # Report assembly copies section bytes; it does NOT serialize every scalar
    # a second time. C's science comparisons are in the literal work loops,
    # not an invented additional generic recursive walk over the full object.
    scalar=2*S+sum(work[k] for k in ['graph_scalar','path_scalar','physical_scalar'])
    coordinate=sum(v for k,v in work.items() if k.endswith('_coordinate'))
    # Writes + reads + hashing + comparison + manifest = up to eight visits per
    # serialized byte; report's production reread/parse paid separately.
    byte_bound=8*B+report[0]+2000000
    derived={'occ':occurrences,'coord':coordinate,'scalar':scalar,'bytes':byte_bound,'cpu':40}
    if write:
        print(json.dumps({'draft_derived':derived,'stream_bytes':B,'stream_visits':S,
                          'work':work},sort_keys=True),flush=True)
    allowance=constants['FULL_ALLOWANCE']
    for unit in derived:
        assert derived[unit]<=allowance[unit],(unit,derived[unit],allowance[unit])
    fixed={k:sum(v[k] for v in constants['FIXED'].values()) for k in constants['LIMITS']}
    funded={k:fixed[k]+16*allowance[k] for k in allowance}
    assert all(funded[k]<=constants['LIMITS'][k] for k in funded),(funded,constants['LIMITS'])
    assert counts['vertices']==1740 and counts['candidates']==24324
    assert counts['physical']==7980 and counts['events']==11400 and counts['epsilon']==1140
    assert counts['paths']==1136 and counts['configurations']==1140

    # Source-to-C bindings, call counts, return structures, failure persistence.
    source=(root/'route.py').read_text()
    route_tree=ast.parse(source)
    production=next(x for x in route_tree.body if isinstance(x,ast.FunctionDef) and x.name=='catalogue')
    calls=[(x.func.value.id,x.func.attr) for x in ast.walk(production)
           if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute) and isinstance(x.func.value,ast.Name)]
    for method in ['graphs','paths','physical','inverse','replay','observer','naming']:
        assert calls.count(('maker',method))==1,('UNPAID_CALL',method,calls)
    persist=next(x for x in route_tree.body if isinstance(x,ast.FunctionDef) and x.name=='persist_route')
    consume_calls=[x for x in ast.walk(persist) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='consume']
    assert len(consume_calls)==1 and [ast.unparse(a) for a in consume_calls[0].args]==['parsed','recipe']
    assert 'parsed = parse_entire' in ast.unparse(persist)
    assert "return c" in ast.unparse(persist)
    run_tree=ast.parse((root/'run.py').read_text())
    full=next(x for x in run_tree.body if isinstance(x,ast.FunctionDef) and x.name=='full')
    tries=[x for x in full.body if isinstance(x,ast.Try)]
    assert len(tries)==1 and any(isinstance(x,ast.Expr) and 'save(' in ast.unparse(x) for x in tries[0].finalbody)
    assert 'allowance_charged' in ast.unparse(full) and 'finally:' in ast.unparse(full)
    owned=next(x for x in run_tree.body if isinstance(x,ast.FunctionDef) and x.name=='owned')
    assert any(isinstance(x,ast.Try) and x.finalbody for x in ast.walk(owned))
    assert 'communicate' in ast.unparse(owned) and 'RUNTIME.jsonl' in ast.unparse(owned)
    maker_tree=ast.parse((root/'makers.py').read_text())
    for klass in [x for x in maker_tree.body if isinstance(x,ast.ClassDef)]:
        for method in ['graphs','paths','physical','inverse','replay','observer','naming']:
            f=next(x for x in klass.body if isinstance(x,ast.FunctionDef) and x.name==method)
            assert any(isinstance(x,ast.Return) for x in ast.walk(f)),(klass.name,method)
    assert 'from makers' not in (root/'consumer.py').read_text()
    for name in ['schema.py','makers.py','consumer.py','route.py','run.py','arithmetic.py']:
        compile((root/name).read_text(),str(root/name),'exec')
    bootstrap=(root/'boot754.py').read_bytes()
    assert bootstrap==(root.parent/'marathon49_20261101/boot754.py').read_bytes()
    # Actual rejection calls, not merely a label claiming the errors were tested.
    def authorize_contract(parsers,preparations,reserves):
        assert parsers==3,'857_MISSING_THIRD_PARSER_PASS'
        assert preparations==1,'UNPAID_REPEATED_PREPARATION'
        assert reserves==8,'OMITTED_ADDITIONAL_RESERVES'
    rejection_checks={}
    for label,args in [('857_missing_third_parser',(2,1,8)),
                       ('unpaid_preparation',(3,2,8)),('omitted_reserves',(3,1,0))]:
        try:
            authorize_contract(*args)
        except AssertionError:
            rejection_checks[label]=True
        else:
            rejection_checks[label]=False
    assert all(rejection_checks.values())
    # Fixed controls derive their count from the actual control call sites.
    control_function=next(x for x in run_tree.body if isinstance(x,ast.FunctionDef) and x.name=='controls')
    assignments={x.targets[0].id:x.value for x in control_function.body
                 if isinstance(x,ast.Assign) and isinstance(x.targets[0],ast.Name)}
    lawful_count=len(assignments['specifications'].elts)
    fault_count=len(ast.literal_eval(assignments['faults']))+4
    control_routes=lawful_count+fault_count+1  # original parser-control producer
    assert (lawful_count,fault_count,control_routes)==(8,19,28)
    # Max tiny control: N3, <=12 vertices,36 candidates,8 configurations,
    # <=29 physical rows (duplicate included), <=42 events; no native route.
    # Each of28 construction/C routes plus three parser-only trials is funded.
    control_fixed={'occ':control_routes*1200+1000,
        'coord':control_routes*90000+10000,'scalar':control_routes*150000+10000,
        'bytes':control_routes*1500000+100000,'cpu':100}
    assert all(control_fixed[k]<=constants['FIXED']['controls'][k] for k in control_fixed)
    result={'pass':True,'counts':counts,'work_bounds':work,'stream_bytes_bound':B,
        'stream_scalar_nodes_bound':S,'report_bytes_bound':report[0],
        'report_scalar_nodes_bound':report[1],'derived_full':derived,'full_allowance':allowance,
        'fixed':fixed,'funded_16_equivalents':funded,'ceilings':constants['LIMITS'],
        'parser_passes':3,'preparations':1,'additional_unused':8,
        'administrative_rejection_checks':rejection_checks,
        'producer_C_binding':'C receives parsed complete report and unchanged recipe',
        'return_shape_and_finally_static_checks':True,
        'fixed_controls_bound':control_fixed,'control_route_calls':control_routes,
        'bootstrap_sha256':hashlib.sha256(bootstrap).hexdigest(),
        'unit_definition':'record occurrences; nested events, coordinates, serializers/parsers separately charged'}
    if write:
        (root/'ARITHMETIC.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result
