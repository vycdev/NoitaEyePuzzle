"""B: compiled local forward/product relation; independent replay and inverse."""
_CACHE={}
def solve(q,law='DIFF',fault=None,cap=None):
    modulus=q['A']; size=q['N']; table=q['dfa']
    tag=(modulus,tuple(map(tuple,table)))
    if tag not in _CACHE:
        product={}
        for state in range(modulus):
            for letter in range(modulus):
                difference=(letter-state)%modulus
                for grammar_state,edges in enumerate(table):
                    product[state,grammar_state,difference]=(letter,edges[letter])
        _CACHE[tag]=product
    product=_CACHE[tag]
    # Invert names by independently sorting label/coordinate pairs.
    lookup=dict(sorted((label,coord) for coord,label in enumerate(q['rho'])))
    coords=[q['p0']]
    for label in q['wire']:
        if label not in lookup: return []
        coords.append(lookup[label])
    ds=[(right-left-1)%size for left,right in zip(coords,coords[1:])]
    if any(d>=modulus for d in ds): return []
    paths=[]
    for start,grammar_start in q['I']:
        if cap==0: break
        state,gs=start,grammar_start; source=[]; grammar=[gs]
        for d in ds:
            state,gs=product[state,gs,d]; source.append(state); grammar.append(gs)
        # Separate forward construction from the local relation.
        register,coord=start,q['p0']; physical_states=[[register,coord]]; emitted=[]; differences=[]
        for symbol in source:
            shift=(symbol-register)%modulus
            coord=(coord+shift+1)%size; register=symbol
            emitted.append(q['rho'][coord]); differences.append(shift); physical_states.append([register,coord])
        recovered=[]; register=start; predecessor=q['p0']; good=True
        for label in emitted:
            coordinate=lookup[label]; shift=(coordinate-predecessor-1)%size
            if not 0<=shift<modulus: good=False; break
            register=(register+shift)%modulus; recovered.append(register); predecessor=coordinate
        paths.append(dict(entry=[start,grammar_start],source=source,grammar=grammar,accept=gs in q['F'],physical=dict(states=physical_states,wire=emitted,digits=differences),inverse=dict(valid=good,source=recovered,final=[register,predecessor])))
    return paths

def physical(q,source,start,law='DIFF'):
    assert law=='DIFF'
    coord=q['p0']; reg=start; state_log=[[reg,coord]]; labels=[]; digits=[]
    for symbol in source:
        difference=(symbol-reg)%q['A']; coord=(coord+difference+1)%q['N']; reg=symbol
        labels.append(q['rho'][coord]); digits.append(difference); state_log.append([reg,coord])
    return dict(states=state_log,wire=labels,digits=digits)
def inverse(q,physical,start):
    labels_to_coords={label:coord for coord,label in enumerate(q['rho'])}
    reg=start; coord=physical['states'][0][1]; out=[]; ok=True
    for label in physical['wire']:
        if label not in labels_to_coords: ok=False; break
        new=labels_to_coords[label]; difference=(new-coord-1)%q['N']
        if difference>=q['A']: ok=False; break
        reg=(reg+difference)%q['A']; out.append(reg); coord=new
    return dict(valid=ok,source=out,final=[reg,coord])
