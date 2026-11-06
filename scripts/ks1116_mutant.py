"""Supplement: remove global-map propagation from the new lookahead itself.

The original adapter control invokes literal1110directly. This separate mutant
checks the shared propagator's implementation, rather than comparing two calls
to the same inherited function. Production search bytes remain unchanged.
"""
from ks1116_common import *
from ks1116_solver import packet_text
def main():
    clock('stage2_mutant_supplement_before')
    src=(ROOT/'scripts/ks1116_native.cpp').read_text();needle='for(auto&o:d.obs){uint32_t keep=0;int acts=0;';assert src.count(needle)==1
    start=src.index(needle);brace=src.index('{',start);depth=1;end=brace+1
    while depth:
        depth+=(src[end]=='{')-(src[end]=='}');end+=1
    removed=src[start:end];assert 'h[a]'in removed and 'gate'not in removed
    # The removed loop is exactly action=h[source] arc propagation; all endpoint,
    # observation, naming and matching propagation in Shared remains unchanged.
    mutant=src[:start]+src[end:]
    tail='''
#undef main
int main(int argc,char**argv){std::ifstream f(argv[1]);Model m;int E;f>>m.n>>m.A>>m.m>>m.s>>E;for(int i=0;i<E;i++){int a,b;f>>a>>b;m.edges.push_back({a,b});}m.init();auto p=load(f);auto c=tierA(m,p);if(c.tier){std::cout<<0;return 0;}Shared r(m,p);std::cout<<(r.propagate()?1:0)<<"\\n";}
'''
    assert mutant.count('int main(int argc,char**argv)')==1
    path=G/'unshared_new_lookahead.cpp';path.write_text(mutant.replace('int main(int argc,char**argv)','int ks_production_main(int argc,char**argv)')+tail)
    subprocess.run(['clang++','-O3','-std=c++20','-I',str(ROOT/'scripts'),str(path),'-o',str(G/'unshared_new_lookahead')],check=True)
    controls=read(R/'CONTROLS1116.json');faults=read(R/'FAULT_PREMISES1116.json')['faults'];rows=[]
    cases=[dict(case=i,model=r['model'],packet=r['packet'],kind='original_reduced')for i,r in enumerate(controls['reduced'])]+[dict(case=i,model=r['model'],packet=r['packet'],kind=r['kind'])for i,r in enumerate(faults)]
    for j,r in enumerate(cases):
        m=r['model'];p=G/f'controls/unshared_new{j}.txt';p.write_text(' '.join(map(str,[m['n'],m['A'],m['m'],m['s'],len(m['edges'])]))+'\n'+'\n'.join(' '.join(map(str,e))for e in m['edges'])+'\n'+packet_text(r['packet']))
        ref=int(subprocess.check_output([str(G/'unshared_reduced'),str(p)],text=True));actual=bool(int(subprocess.check_output([str(G/'unshared_new_lookahead'),str(p)],text=True)));assert actual==(ref==0),(r,ref,actual)
        rows.append(dict(kind=r['kind'],case=r['case'],reference_OPEN=ref==0,new_unshared_OPEN=actual,exact=True))
    write(R/'MAP_UNSHARED_SUPPLEMENT1116.json',dict(status='PASS',production_source=pin(ROOT/'scripts/ks1116_native.cpp'),mutant_source=pin(path),mutant_binary=pin(G/'unshared_new_lookahead'),removed_loop=removed,rows=rows,comparisons=16,original_control_limitation='The12originalmutant comparisons call the literal1110circuit and primarily verify the reduced adapter. This16case supplement actually removes the global map loop from Shared.propagate; no production search or frozen verdict changes. No repair or new source/solver selection.',different_body_map_fault_unshared_OPEN=next(r['new_unshared_OPEN']for r in rows if r['kind']=='different_body_maps_only'),scope='Per-body different maps need not satisfy the1110prefix-trie shared-node actions. Only identical OPEN/DEAD verdicts with the frozen1110Urelaxation are asserted.'))
    clock('stage2_mutant_supplement_complete',comparisons=16)
if __name__=='__main__':main()
