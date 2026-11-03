"""Exact structural aliases; no packet generation or cipher search."""
from deck960_layouts import *

def affine(h):
    m=(h[1]-h[0])%83
    return (m,h[0]) if m and all(h[p]==(m*p+h[0])%83 for p in range(83)) else None

def run():
    clock('stage1_exact_alias_supplement_before')
    started=time.monotonic()
    r7=route('COL7_ASC',[0]*6)
    assert r7==[7*p%83 for p in range(83)]
    cyclic=[]
    for columns in itertools.permutations(range(6)):
        w=[columns.index(j) for j in range(6)]
        h=base(w)
        fit=affine(h)
        if fit:
            assert fit==(6,columns[0])
            cyclic.append(dict(columns=list(columns),multiplier=fit[0],offset=fit[1]))
    expected={tuple((c+j)%6 for j in range(6)) for c in range(6)}
    assert {tuple(x['columns']) for x in cyclic}==expected
    literal={}
    for name in IDS:
        groups={}
        for q in parameters(name):
            h=route(name,[0,1,2,3,4,5],q)
            groups.setdefault(tuple(h),[]).append(list(q))
        literal[name]=dict(nominal_parameters=len(parameters(name)),distinct_routes_at_identity_word=len(groups),parameter_alias_class_sizes=sorted(len(q) for q in groups.values()))
    assert literal['KEYCOL6']['parameter_alias_class_sizes']==[6,15,15]
    write(R/'LAYOUT_ALIASES.json',dict(row_and_col7=dict(equivalence='exact same full affine key family, same rule word and actions',proof='83=7*12-1; column7 readout is7*p mod83',forward_key_map='m_row=7*m_col7 mod83; o_row=o_col7; w unchanged',inverse_multiplier=pow(7,-1,83),all83_positions_checked=True),base_cyclic_six_column_routes=cyclic,base_affine_route_count=len(cyclic),base_route_count=720,base_overlap_scope='Row-major can already be represented at the same word when its sorted6-column order is cyclic; this does not cover arbitrary row-major words.',literal_parameter_aliases=literal,nominal_prices_preserved=True,unrestricted_renaming_class='all8 layouts; unrestricted here describes the theorem only, never an83! fitted search'))
    charge('stage1_exact_structural_alias_supplement',time.monotonic()-started)
    clock('stage1_exact_alias_supplement_checkpoint',label='PASS')

if __name__=='__main__':run()
