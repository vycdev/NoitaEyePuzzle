"""Create three fixed variants of the unchanged relation consumer before controls."""
from fr1022_common import *
def main():
 clock('stage1_build_start');src=(ROOT/'scripts/rf1017_relation.cpp').read_text();inc=(ROOT/'scripts/fr1022_prune.inc').read_text();s=src.replace('void dfs(State s){',inc+'\nvoid dfs(State s){')
 s=s.replace('bool done=true;for(int b=0;b<B;b++)', 'if(fault==4)return; // injected unsound prune, finite controls only\n if(PRUNE_R&&!reader_bound(s))return;\n if(PRUNE_J&&!joint_bound(s))return;\n bool done=true;for(int b=0;b<B;b++)')
 s=s.replace('State s{};fill(s.q,s.q+N,-1);','jcache.clear();\n State s{};fill(s.q,s.q+N,-1);')
 # Counts only; unchanged DFS and output order among surviving complete leaves.
 s=s.replace('<<relation_rejects<<"}\\n";', '<<relation_rejects<<",\\\"reader_checks\\\":"<<rchecks<<",\\\"reader_prunes\\\":"<<rprunes<<",\\\"joint_checks\\\":"<<jchecks<<",\\\"joint_prunes\\\":"<<jprunes<<",\\\"joint_states\\\":"<<jstates<<",\\\"joint_unknown\\\":"<<junknown<<",\\\"joint_reuses\\\":"<<jreuses<<",\\\"joint_stored\\\":"<<jstored<<"}\\n";')
 p=ROOT/'scripts/fr1022_relation.cpp';assert not p.exists();p.write_text(s);rows=[]
 for v,r,j in [('R',1,0),('J',0,1),('RJ',1,1)]:
  subprocess.run(['clang++','-O3','-std=c++17',f'-DPRUNE_R={r}',f'-DPRUNE_J={j}',str(p),'-o',str(G/f'engine_{v}')],check=True)
  rows.append(dict(variant=v,reader=bool(r),joint=bool(j),binary_sha256=sha(G/f'engine_{v}')))
 write(R/'BUILD1022.json',dict(source_sha256=sha(p),generator_sha256=sha(ROOT/'scripts/fr1022_build.py'),prune_sha256=sha(ROOT/'scripts/fr1022_prune.inc'),variants=rows,joint_query_node_cap=4096,cache_per_keyword=256,base_source_sha256=sha(ROOT/'scripts/rf1017_relation.cpp')));clock('stage1_build_done')
if __name__=='__main__':main()
