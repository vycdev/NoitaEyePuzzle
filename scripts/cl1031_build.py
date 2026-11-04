import sys;sys.dont_write_bytecode=True
from cl1031_common import *
s=(ROOT/'scripts/cl1030_anneal.cpp').read_text()
s=s.replace('void dfs(State s,int used=0)',r'''
struct Root {
 State state;array<int,4> key;int id,forced,depth;bool initialized=false;
 vector<int>labels,sites;int q[NN],bestq[NN];Evaluation current,best;
 mt19937_64 random;uint64_t evaluations=0,accepted=0,restarts=0,slices=0;double charged=0;
};
vector<Root> roots;uint64_t initial_seed=0;int portfolio_arm=0;bool collecting=false;
void save_root(const State&s){Root r;r.state=s;copy(w,w+4,r.key.begin());r.id=((w[0]*base+w[1])*base+w[2])*base+w[3];r.forced=0;r.depth=0;for(int y=0;y<N;y++)r.forced+=s.q[y]>=0;for(int b=0;b<B;b++)r.depth+=s.t[b];roots.push_back(r);}
void slice(Root&r,double end){
 double began=seconds();copy(r.key.begin(),r.key.end(),w);
 if(!r.initialized){
  r.random.seed(initial_seed ^ (0x9e3779b97f4a7c15ULL*(uint64_t)(r.id+1)));
  for(int y=0;y<N;y++)if(r.state.q[y]<0)r.labels.push_back(y);
  for(int p=0;p<N;p++)if(r.state.iq[p]<0)r.sites.push_back(p);
  copy(r.state.q,r.state.q+N,r.q);shuffle(r.sites.begin(),r.sites.end(),r.random);
  for(int j=0;j<(int)r.labels.size();j++)r.q[r.labels[j]]=r.sites[j];
  r.current=evaluate(r.state,r.q);r.evaluations++;r.best=r.current;copy(r.q,r.q+N,r.bestq);r.initialized=true;
 }
 uniform_real_distribution<double>unit(0,1);
 while(seconds()<end&&!limited){
  if(r.labels.size()<2)break;
  int x=r.labels[r.random()%r.labels.size()],y=r.labels[r.random()%r.labels.size()];if(x==y)continue;
  swap(r.q[x],r.q[y]);auto proposal=evaluate(r.state,r.q);r.evaluations++;
  double phase=(r.evaluations%20000)/20000.0,temp=8*pow(.05,phase);
  if(proposal.fitness>=r.current.fitness||unit(r.random)<exp((proposal.fitness-r.current.fitness)/temp)){r.current=proposal;r.accepted++;anneal_accepted++;}else swap(r.q[x],r.q[y]);
  if(r.current.fitness>r.best.fitness){r.best=r.current;copy(r.q,r.q+N,r.bestq);}
  if(r.evaluations%100000==0){shuffle(r.sites.begin(),r.sites.end(),r.random);for(int j=0;j<(int)r.labels.size();j++)r.q[r.labels[j]]=r.sites[j];r.current=evaluate(r.state,r.q);r.evaluations++;r.restarts++;anneal_restarts++;}
 }
 r.slices++;r.charged+=seconds()-began;anneal_seconds+=seconds()-began;
 if(r.best.fitness>best_fitness){best_fitness=r.best.fitness;best_depth=r.best.depth;best_logp=r.best.lp;copy(r.bestq,r.bestq+N,preferred);}
}
void dfs(State s,int used=0)''')
s=s.replace('if(done){if(arm!=1', 'if(done){if(collecting){save_root(s);return;}if(arm!=1')
s=s.replace('if(arm==2){anneal(s);return;}','if(collecting){save_root(s);return;}\n if(arm==2){anneal(s);return;}')
pos=s.index('int main(')
s=s[:pos]+r'''
void portfolio(){
 collecting=true;int saved=arm;arm=4;keyword(0);collecting=false;arm=saved;
 if(stopped)return;
 stable_sort(roots.begin(),roots.end(),[](const Root&a,const Root&b){return a.forced>b.forced||(a.forced==b.forced&&a.id<b.id);});
 if(fault==7){auto it=find_if(roots.begin(),roots.end(),[](const Root&r){return r.id==skip;});if(it!=roots.end())roots.erase(it);}
 // Finite P1 controls complete every saved root with exact LDS; no language pruning.
 if(saved==5){
  for(auto&r:roots){copy(r.key.begin(),r.key.end(),w);arm=3;anneal_stop=min(cap,seconds()+.001);anneal(r.state);arm=1;
   for(int d=0;d<=N;d++){discrepancy_budget=d;budget_cut=false;dfs(r.state);if(stopped||limited||!budget_cut)break;}if(stopped||limited)break;}
  arm=saved;return;
 }
 if(roots.size()==1&&fault!=8){auto&r=roots[0];copy(r.key.begin(),r.key.end(),w);arm=2;anneal_stop=cap;anneal(r.state);r.slices=1;r.charged=anneal_seconds;r.evaluations=anneal_evaluations;arm=saved;}
 else for(int round=0;!limited&&!roots.empty()&&seconds()<cap;round++){
  double duration=min(5.0,.05*pow(2.0,min(round,20)));bool any=false;
  for(auto&r:roots){if(seconds()>=cap||limited)break;if(fault==8&&r.id==skip)continue;any=true;slice(r,min(cap,seconds()+duration));}
  if(!any)break;
 }
 if(seconds()>=cap&&!limited)stopped=true;
}
''' +s[pos:]
s=s.replace('rng.seed(argc>3?stoull(argv[3]):1030300000ULL);','initial_seed=argc>3?stoull(argv[3]):1031300000ULL;rng.seed(initial_seed);')
s=s.replace('started=chrono::steady_clock::now();keyword(0);','started=chrono::steady_clock::now();if(arm==4||arm==5)portfolio();else keyword(0);\n cout<<"{\\\"portfolio_roots\\\":[";for(size_t j=0;j<roots.size();j++){auto&r=roots[j];cout<<(j?",":"")<<"{\\\"id\\\":"<<r.id<<",\\\"forced\\\":"<<r.forced<<",\\\"slices\\\":"<<r.slices<<",\\\"evaluations\\\":"<<r.evaluations<<",\\\"seconds\\\":"<<r.charged<<"}";}cout<<"],\\\"root_record\\\":true}\\n";')
(ROOT/'scripts/cl1031_portfolio.cpp').write_text(s)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cl1031_portfolio.cpp'),'-o',str(G/'portfolio')],check=True)
write(R/'PORTFOLIO_BUILD1031.json',dict(status='FROZEN_BEFORE_NEW_CONTROLS',source=pin(ROOT/'scripts/cl1031_portfolio.cpp'),binary=pin(G/'portfolio'),parent=pin(ROOT/'scripts/cl1030_anneal.cpp'),model=pin(H13/'generated/models/A27_order5.bin'),root_order='forced card count descending, keyword id ascending; no answer/language root ranking',schedule='cyclic doubling .05s, .1s, .2s, .4s, .8s,1.6s,3.2s, then5s per root each round; current naming, best naming, local evaluation phase, shuffled sites and RNG preserved; one survivor calls unchanged1030anneal',completion='arm5 P1 finite controls:1ms annealing then exact increasing LDS, all candidates retained',workers=2,language_acceptance_threshold=False))
