"""Historical framing receipt adapter, including synthetic-schema rehearsal.
It extracts only the framing and physical-support fields, without any key-fit,
language, entropy, unicity, or scaling-theory calculations.
"""
import itertools

def normalize(receipt):
    forks = receipt['forks']
    groups = {int(f['published_depth']): sorted(tuple(sorted(g)) for g in f['groups']) for f in forks}
    published=[]
    for i,j in itertools.combinations(range(9),2):
        found=[d for d,parts in groups.items() if any(i in p for p in parts) and any(j in p for p in parts) and not any(i in p and j in p for p in parts)]
        if len(found)!=1: raise ValueError('receipt forks do not determine a unique LCP')
        published.append(found[0])
    cells={x['A']: (x['global_assignments_checked'],x['global_assignments_legal'],x['independent_product']) for x in receipt['census']}
    witnesses={x['N']: {'actions':x['witness_actions'],'assignments':x['assignments_physically_checked'],'characters':x['exhaustive_characters'],'random_plants':x['fresh_random_plants']} for x in receipt['physical_A3_cells']}
    return {'groups':groups,'original_lcp':published,'scaled_lcp':receipt['scaled_lcp_upper_triangle'],'lengths':receipt['published_lengths'],'scaled_lengths':receipt['scaled_lengths'],'scaled_unique':receipt['scaled_unique_trie_edges'],'cells':cells,'witnesses':witnesses,'extra_binary_forks':receipt['minimal_binary_repair']['extra_branching_vertices'],'binary_unique':receipt['minimal_binary_repair']['unique_trie_edges']}

def verify(receipt, own, g):
    x=normalize(receipt); geom=own['geometry']; nodes,par,ch,forks,edges,fe=g
    assert x['groups']=={f[0]:sorted(tuple(sorted(q[1])) for q in ch[f]) for f in forks}
    assert x['original_lcp']==geom['lcp'] and x['scaled_lcp']==geom['scaled_lcp']
    assert x['lengths']==geom['lengths'] and x['scaled_lengths']==geom['scaled_lengths']
    assert x['scaled_unique']==geom['scaled_unique_edges_length']
    assert x['cells']=={2:(8192,0,0),3:(1594323,7776,7776)}
    assert x['extra_binary_forks']==own['binary_refinement']['minimum_additional_forks']==3
    assert x['binary_unique']==own['binary_refinement']['unique_length']==234
    for item in own['census']:
        old=x['witnesses'][item['n']]
        assert old['actions']==[a['action'] for a in item['fixed_action_factors']]
        assert old['assignments']==item['assignments']
        assert old['characters']==item['assignments']*sum(geom['scaled_lengths'])
        assert old['random_plants']==len(item['random'])
    return {'original_openings':36,'scaled_openings':36,'fork_topology':'PASS','scaled_lengths_and_edges':'PASS','assignment_counts':'PASS','physical_witnesses_and_conventions':'PASS','restricted_binary_bound':'PASS'}

def synthetic_receipt(own,g):
    """Generate a schema-compatible synthetic receipt solely from own model."""
    nodes,par,ch,forks,edges,fe=g; geo=own['geometry']
    return {'forks':[{'published_depth':f[0],'groups':[list(q[1]) for q in ch[f]]} for f in forks],
            'scaled_lcp_upper_triangle':geo['scaled_lcp'],'published_lengths':geo['lengths'],
            'scaled_lengths':geo['scaled_lengths'],'scaled_unique_trie_edges':geo['scaled_unique_edges_length'],
            'census':[{'A':2,'global_assignments_checked':8192,'global_assignments_legal':0,'independent_product':0},{'A':3,'global_assignments_checked':1594323,'global_assignments_legal':7776,'independent_product':7776}],
            'physical_A3_cells':[{'N':x['n'],'witness_actions':[a['action'] for a in x['fixed_action_factors']],'assignments_physically_checked':x['assignments'],'exhaustive_characters':x['assignments']*sum(geo['scaled_lengths']),'fresh_random_plants':len(x['random'])} for x in own['census']],
            'minimal_binary_repair':{'extra_branching_vertices':3,'unique_trie_edges':234}}
