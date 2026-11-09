"""Make an observational copy of the frozen decoder; no model changes."""
from jc1215_common import *
from jc1215_supervisor import run
def main():
    clock('stage2_build_root_instrumentation')
    src=(ROOT/'scripts/bp1206_solver3.cpp').read_text().replace('"bp1206_fast3.h"','"jc1215_fast.h"')
    src=src.replace('int A=27;bool enumerate=false;', 'long maxDepth=0, exactEntries=0, offsetRelaxFail=0, offsetHallFail=0; map<string,long> deaths; int A=27;bool enumerate=false;')
    # map is used above its original include in the frozen source.
    src='#include <map>\n'+src
    src=src.replace('if(!d[ct[b][t]])return false;', 'if(!d[ct[b][t]]){deaths["offset_domain_b"+to_string(b)+"_t"+to_string(t)]++;return false;}')
    src=src.replace('if((++branches&255)==0)check();','maxDepth=max(maxDepth,(long)idx);if((++branches&255)==0)check();')
    src=src.replace('cells.clear();for(int b=0;', 'exactEntries++;cells.clear();for(int b=0;')
    src=src.replace('if(relax(dd,b,49,ct[b].size())&&match(dd,q)&&offsetsDFS(b+1,dd,out))return true;', 'if(!relax(dd,b,49,ct[b].size())){offsetRelaxFail++;continue;}if(!match(dd,q)){offsetHallFail++;continue;}if(offsetsDFS(b+1,dd,out))return true;')
    src=src.replace('out<<"}\\n";return 0;', 'out<<",\\"max_cell_depth\\":"<<en.maxDepth<<",\\"exact_entries\\":"<<en.exactEntries<<",\\"offset_domain_failures\\":"<<en.offsetRelaxFail<<",\\"offset_Hall_failures\\":"<<en.offsetHallFail<<",\\"root_deaths\\":{";bool sep=false;for(auto [label,n]:en.deaths){if(sep)out<<\',\';sep=true;out<<\'"\'<<label<<"\\":"<<n;}out<<"}}\\n";return 0;')
    fast=(ROOT/'scripts/bp1206_fast3.h').read_text()
    fast=fast.replace('if(!m)return false;', 'if(!m){deaths["prefilter_group_b"+to_string(q.b)+"_j"+to_string(q.j)+"_post"+to_string(q.post)+"_bos"+to_string(q.bos)]++;return false;}')
    fast=fast.replace('if(!possible)return false;', 'if(!possible){deaths["prefilter_body_offset_b"+to_string(b)]++;return false;}')
    fast=fast.replace('array<int,83> q;return match(d,q);','array<int,83> q;if(!match(d,q)){deaths["prefilter_Hall"]++;return false;}return true;')
    (ROOT/'scripts/jc1215_root.cpp').write_text(src);(ROOT/'scripts/jc1215_fast.h').write_text(fast)
    m=run(['/usr/bin/clang++','-O3','-std=c++17','scripts/jc1215_root.cpp','-o',str(G/'root')],120,'build_root');assert m['reason']=='EXIT',(G/'logs/build_root.log').read_text()
    dump('ROOT_INSTRUMENTATION1215',dict(utc=utc(),binary=pin(G/'root'),sources=[pin(ROOT/f'scripts/{n}') for n in ['jc1215_root.cpp','jc1215_fast.h','bp1206_afhost.cpp']],frozen_sources=[pin(ROOT/'scripts/bp1206_solver3.cpp'),pin(ROOT/'scripts/bp1206_fast3.h')],changes='Observational counters only; exact same domain/offset/DFS conditions, ordering and site aliases. max_cell_depth counts assigned chronological cells, not first-death position.'))
if __name__=='__main__':main()
