import sys;sys.dont_write_bytecode=True
"""Port1013 swap naming annealing into the1027 exact CL subtree."""
from cl1030_common import *
clock("stage3_anneal_build_start")
s=(ROOT/'scripts/cg1027_engine.cpp').read_text().replace('#include <string>','#include <string>\n#include <random>')
s=s.replace('int arm=0,discrepancy_budget=0;', '''set<vector<int>> emitted;mt19937_64 rng; double anneal_stop=0,anneal_seconds=0,lds_seconds=0;
uint64_t anneal_evaluations=0,anneal_accepted=0,anneal_restarts=0;
int preferred[NN];bool have_preferred=false;double best_fitness=-1e100,best_logp=0;int best_depth=0;
int arm=0,discrepancy_budget=0;''')
s=s.replace('hits++;legalwords.insert', 'vector<int> signature(w,w+4);for(int y=0;y<N;y++)signature.push_back(s.q[y]);if(!emitted.insert(signature).second)continue;\n  hits++;legalwords.insert')
start=s.index('void dfs(State s,int used=0)')
anneal=r'''
struct Evaluation {double fitness=0,lp=0;int depth=0;bool full=true;};
Evaluation evaluate(const State&root,const int*q){
 anneal_evaluations++;Evaluation v;State z=root;
 for(int y=0;y<N;y++){z.q[y]=q[y];z.iq[q[y]]=y;}
 for(int b=0;b<B;b++){
  uint64_t ctx=0;int h=0;
  auto observe=[&](int a){int n=min(h+1,5);v.lp+=language.empty()?-log((double)A):language[offsets[n]+ctx*A+a];ctx=(ctx*A+a)%powers[4];h=min(4,h+1);};
  for(int t=0;t<z.t[b];t++)observe(z.text[b][t]);
  while(z.t[b]<(int)ct[b].size()){
   int y=ct[b][z.t[b]],pos=0;while(pos<N&&z.d[b][pos]!=q[y])pos++;
   if(pos>=3*A||pos%3){v.full=false;break;}int a=pos/3;
   if(z.t[b]<(int)crib[b].size()&&crib[b][z.t[b]]!=a){v.full=false;break;}
   observe(a);advance(z,b,a);
  }v.depth+=z.t[b];
 }
 v.fitness=6*v.depth+v.lp;
 // All proposed q are complete physical permutations. Only full physical
 // decodes can be emitted, with a separate destination replay inside emit.
 if(v.full)emit(z);
 return v;
}
void anneal(const State&root){
 double began=seconds();vector<int>labels,sites;
 for(int y=0;y<N;y++)if(root.q[y]<0)labels.push_back(y);
 for(int p=0;p<N;p++)if(root.iq[p]<0)sites.push_back(p);
 int q[NN],bestq[NN];copy(root.q,root.q+N,q);shuffle(sites.begin(),sites.end(),rng);
 for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto current=evaluate(root,q),best=current;copy(q,q+N,bestq);uniform_real_distribution<double>unit(0,1);
 while(seconds()<anneal_stop&&!limited){
  if(labels.size()<2)break;
  int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
  swap(q[x],q[y]);auto proposal=evaluate(root,q);
  double phase=(anneal_evaluations%20000)/20000.0,temp=8*pow(.05,phase);
  if(proposal.fitness>=current.fitness||unit(rng)<exp((proposal.fitness-current.fitness)/temp)){current=proposal;anneal_accepted++;}else swap(q[x],q[y]);
  if(current.fitness>best.fitness){best=current;copy(q,q+N,bestq);}
  if(anneal_evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];current=evaluate(root,q);anneal_restarts++;}
 }
 copy(bestq,bestq+N,preferred);have_preferred=true;best_fitness=best.fitness;best_logp=best.lp;best_depth=best.depth;anneal_seconds+=seconds()-began;
}
'''
s=s[:start]+anneal+s[start:]
s=s.replace('if(arm==1){vector<pair<int,double>> ranked;', 'if(arm==2){anneal(s);return;}\n if(arm==1){vector<pair<int,double>> ranked;')
s=s.replace('for(auto x:ranked)bestsites.push_back(x.first);}', 'for(auto x:ranked)bestsites.push_back(x.first);\n if(have_preferred){auto it=find(bestsites.begin(),bestsites.end(),preferred[besty]);if(it!=bestsites.end())rotate(bestsites.begin(),it,it+1);}}')
s=s.replace('roots_after_prefix++;keyword_named=false;', 'roots_after_prefix++;keyword_named=false;have_preferred=false;\n if(arm==2||arm==3){int saved=arm;arm=2;anneal_stop=saved==3?min(cap,seconds()+max(0.0,cap*.5-anneal_seconds)):cap;dfs(s);arm=saved;if(saved==2){if(seconds()>=cap)stopped=true;return;}if(limited)return;arm=1;double began=seconds();for(int d=0;d<=N;d++){discrepancy_budget=d;budget_cut=false;dfs(s);if(stopped||limited||!budget_cut)break;}lds_seconds+=seconds()-began;arm=saved;return;}')
s=s.replace('arm=stoi(argv[1]);tracing=argc>3;', 'arm=stoi(argv[1]);rng.seed(argc>3?stoull(argv[3]):1030300000ULL);tracing=false;')
s=s.replace('<<discrepancy_budget<<"}\\n"','<<discrepancy_budget<<",\\\"anneal_evaluations\\\":"<<anneal_evaluations<<",\\\"anneal_accepted\\\":"<<anneal_accepted<<",\\\"anneal_restarts\\\":"<<anneal_restarts<<",\\\"anneal_seconds\\\":"<<anneal_seconds<<",\\\"lds_seconds\\\":"<<lds_seconds<<",\\\"best_fitness\\\":"<<best_fitness<<",\\\"best_depth\\\":"<<best_depth<<",\\\"best_logp\\\":"<<best_logp<<",\\\"best_q\\\":[";for(int y=0;y<N;y++)cout<<(y?",":"")<<preferred[y];cout<<"]}\\n"')
(ROOT/'scripts/cl1030_anneal.cpp').write_text(s)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cl1030_anneal.cpp'),'-o',str(G/'anneal_engine')],check=True)
write(R/'ANNEAL_BUILD1030.json',dict(source=pin(ROOT/'scripts/cl1030_anneal.cpp'),binary=pin(G/'anneal_engine'),parent=pin(ROOT/'scripts/cg1027_engine.cpp'),idea=pin(ROOT/'scripts/lg1013_engine.cpp'),arms={'ANNEAL':2,'P1':3},P1='half total native budget for annealing, then complete increasing exact LDS bands using best annealed names first, other legal sites in1027language order',fitness='6*physically decoded depth+sum order5 logp; geometric8*.05^phase reheating every20000evaluations; random restart every100000; no score acceptance gate; only full exact physical completions emit',model=pin(H13/'generated/models/A27_order5.bin')))
