"""Sparse positional adaptation of the exact gated1008/1011 puzzle source."""
from wm1021_common import *
def main():
    clock('stage2_gated_build_before')
    source=ROOT/'scripts/jb1008_engine.cpp';src=source.read_text()
    original=read(ROOT/'results/joint_bound_1008_20261104/BUILD1008.json')
    assert sha(source)==original['engine_sha256']
    assert sha(G/'baseline_tolerant')==original['binary_sha256']
    src=src.replace('freeletters[30]','freeletters[31]').replace('ng=0','ng=1')
    src=src.replace('int cost(int x,int y){return cls(x)!=cls(y);}',
                    'int cost(int x,int y){return x>=A?0:cls(x)!=cls(y);}')
    src=src.replace('if(crib[b][t]!=s.text[b][t])','if(crib[b][t]<A&&crib[b][t]!=s.text[b][t])')
    src=src.replace('if(!relaxed[g])trace.set(g);','if(g>0&&!relaxed[g])trace.set(g);')
    src=src.replace('if(!E[g])jtrace.set(g);','if(g>0&&!E[g])jtrace.set(g);')
    src=src.replace('in.support.set(gid[b][u]);','if(gid[b][u]>0)in.support.set(gid[b][u]);')
    needle='freeletters[a].push_back(c);for(int k=0;k<4;k++)'
    assert needle in src
    src=src.replace(needle,'freeletters[a].push_back(c);for(int c=0;c<A;c++)freeletters[A].push_back(c);for(int k=0;k<4;k++)')
    src=src.replace('crib[b].push_back(x);','crib[b].push_back(x<0?A:x);')
    needle='for(int b=0;b<B;b++)for(int t=0;t<(int)crib[b].size();t++){int g=-1;'
    assert needle in src
    src=src.replace(needle,'for(int b=0;b<B;b++)for(int t=0;t<(int)crib[b].size();t++){if(crib[b][t]==A){gid[b][t]=0;continue;}int g=-1;')
    target=ROOT/'scripts/wm1021_gated.cpp';target.write_text(src)
    subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'gated')],check=True)
    write(R/'GATED_BUILD1021.json',dict(source=str(source.relative_to(ROOT)),source_sha256=sha(source),
        historical_binary_sha256=original['binary_sha256'],adapter_sha256=sha(target),binary_sha256=sha(G/'gated'),
        change='Unknown cribs use a31st free-letter set, cost0, dummy group0 with no paid-error body incidence or zero-cost assumption; known groups and their actual per-body budgets unchanged. Same interval/joint proofs, cache scope, prefix and exact suffix engine.',
        paid_groups_upper_bound=189,padded_unknowns_are_not_paid_variables=True,
        older_adapter='wm1021_tolerant.cpp from1001; retained development arm, no1011operational equivalence or gate credit claimed'))
    clock('stage2_gated_build_checkpoint')
if __name__=='__main__':main()
