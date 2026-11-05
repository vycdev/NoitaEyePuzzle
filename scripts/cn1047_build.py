from cn1047_common import *
def main():
 clock('stage1_build_start');s=(ROOT/'scripts/fcl1041_portfolio.cpp').read_text();pos=s.index('\nstruct Root {');s=s[:pos]+'\n'+(ROOT/'scripts/cn1047_algorithms.inc').read_text()+'\n'+s[pos:]
 # Preserve the original one-root path verbatim when algorithm=0 or when the
 # one-replica/no-exchange reduction explicitly selects it.
 old='if(roots.size()==1&&fault!=8){'
 new='''if(naming_algorithm){
  for(auto&r:roots){if(limited||seconds()>=cap)break;copy(r.key.begin(),r.key.end(),w);anneal_stop=cap;auto t0=seconds();auto e0=anneal_evaluations;stronger_naming(r.state);r.slices=1;r.charged=seconds()-t0;r.evaluations=anneal_evaluations-e0;}
 }else if(roots.size()==1&&fault!=8){'''
 assert old in s;s=s.replace(old,new)
 s=s.replace('for(auto&r:roots){copy(r.key.begin(),r.key.end(),w);arm=3;', 'for(auto&r:roots){copy(r.key.begin(),r.key.end(),w);if(naming_algorithm){anneal_stop=min(cap,seconds()+.002);stronger_naming(r.state);}arm=3;')
 s=s.replace('tracing=false;','tracing=false;',1)
 marker='rng.seed(initial_seed);tracing=false;';assert marker in s
 s=s.replace(marker,marker+'naming_algorithm=argc>4?stoi(argv[4]):0;replica_count=argc>5?stoi(argv[5]):12;exchanges_on=argc>6?stoi(argv[6]):1;if(replica_count<1||replica_count>16)return 12;')
 marker=' cout<<"{\\\"portfolio_roots\\\":[";';assert marker in s
 s=s.replace(marker,''' cout<<"{\\\"naming_diagnostics\\\":true,\\\"algorithm\\\":"<<naming_algorithm<<",\\\"replicas\\\":"<<replica_count<<",\\\"exchange_trials\\\":"<<exchange_trials<<",\\\"exchange_accepts\\\":"<<exchange_accepts<<",\\\"beam_expansions\\\":"<<beam_expansions<<",\\\"beam_pruned\\\":"<<beam_pruned<<",\\\"beam_restarts\\\":"<<beam_restarts<<",\\\"forced_guard_failures\\\":"<<forced_guard_failures<<",\\\"initial_forced\\\":"<<initial_forced<<",\\\"best_named\\\":"<<best_named<<",\\\"last_improvement_seconds\\\":"<<last_improvement_seconds<<",\\\"progress\\\":[";for(size_t i=0;i<progress.size();i++){auto p=progress[i];cout<<(i?",":"")<<"["<<p[0]<<","<<p[1]<<","<<p[2]<<","<<p[3]<<"]";}cout<<"]}\\n";
'''+marker)
 (ROOT/'scripts/cn1047_naming.cpp').write_text(s)
 builds=[]
 for src,out in [('scripts/cn1047_naming.cpp','naming'),('scripts/fcl1041_portfolio.cpp','baseline')]:
  subprocess.run(['clang++','-O3','-std=c++17',src,'-o',str(G/out)],check=True);builds.append(dict(source=pin(ROOT/src),binary=pin(G/out)))
 write(R/'BUILD1047.json',dict(status='BUILT_BEFORE_CONTROLS_AND_PILOT',builds=builds,fitness='unchanged6*depth+order5logP',arm_A='12 serial replicas geometrically spaced .4..12; symmetric uniform free-card swaps; alternating nearest-neighbor exchanges every32sweeps; independent100000evaluations/replica random restarts; temperature travels with slot, naming and score exchange together',arm_B='MRV shared-frontier domains; exact named-card propagation and singleton bindings; beam widths256/1024/4096/4096 cyclic restarts; score6*depth+logP plus Gumbel priority jitter0/.5/1/2; crib-forced names retained; no language acceptance; bounded beam omissions UNKNOWN',reduction='one replica with exchanges off calls unchanged1031one-root anneal including RNG/evaluation path',workers=1,threads=1))
 clock('stage1_build_complete')
if __name__=='__main__':main()
