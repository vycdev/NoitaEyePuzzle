// TC/K0 known-text puzzle comparison. One worker, complete legal keys only.
// Approximate scores are diagnostics; a cap never proves puzzle impossibility.
#include "json.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <sys/resource.h>
using J=nlohmann::json;using V=std::vector<int>;using VV=std::vector<V>;
struct Action{int u=0,v=0,w=0,z=0;};
struct Chain{std::vector<Action> actions;V naming;double score=0;int matches=0;uint64_t last=0;};
struct Puzzle{
 J p;std::string output;int n,a,total=0;double cap;VV ct,pt;V readers,fixedq;std::vector<Action> fixedT;bool hasT=false,hasQ=false,early=false;
 std::mt19937_64 rng;std::chrono::steady_clock::time_point start;uint64_t proposals=0,accepted=0,exchanges=0;double last=0;Chain best;std::vector<Chain> chains;std::vector<double> temp;std::vector<int> counts;std::vector<int> origin;double bestweight=-1;int bestmatches=0;
 Puzzle(J req,std::string op):p(req),output(op){n=p.value("n",83);a=p.value("a",27);cap=p.at("cap");early=p.value("early_weight",false);ct=p.at("ciphertext").get<VV>();for(auto&r:ct)total+=r.size();rng.seed(p.value("solver_seed",uint64_t(1234)));start=std::chrono::steady_clock::now();for(int j=0;j<a;j++)readers.push_back(n==83&&a==27?3*j:n*j/a);counts.resize(n*n);}
 double elapsed(){return std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();}
 int value(const Action&t,int x)const{if(x==t.w)x=t.z;else if(x==t.z)x=t.w;if(x==t.u)x=t.v;else if(x==t.v)x=t.u;return x;}
 VV table(const Chain&c)const{VV T(a,V(n));for(int j=0;j<a;j++)for(int x=0;x<n;x++)T[j][x]=value(c.actions[j],x);return T;}
 bool legal(const Action&t,int j)const{for(int r:readers)if((value(t,r)+1)%n==readers[j])return false;return true;}
 Action canonical(V per){std::vector<std::pair<int,int>> tape;for(int v=n-1;v>0;v--)if(per[v]!=v){int u=std::find(per.begin(),per.end(),v)-per.begin();if(u>=v)throw std::runtime_error("BAD_ENDPOINT");std::swap(per[u],per[v]);tape.push_back({u,v});}std::reverse(tape.begin(),tape.end());if(tape.empty())return {};if(tape.size()!=2)throw std::runtime_error("NOT_TC2_EVEN");return {tape[0].first,tape[0].second,tape[1].first,tape[1].second};}
 bool normalize(Action&t){if(t.u>t.v)std::swap(t.u,t.v);if(t.w>t.z)std::swap(t.w,t.z);if(t.v>t.z){std::swap(t.u,t.w);std::swap(t.v,t.z);}return t.u<t.v&&t.w<t.z&&t.v<t.z;}
 Action random_action(int j){for(;;){Action t{int(rng()%n),int(rng()%n),int(rng()%n),int(rng()%n)};if(normalize(t)&&legal(t,j))return t;}}
 V matching(){
  // Exact maximum-weight bijection between observed glyphs and reset sites.
  V u(n+1),v(n+1),owner(n+1),way(n+1);const int INF=1000000000;
  for(int i=1;i<=n;i++){owner[0]=i;int j0=0;V minv(n+1,INF);std::vector<bool>used(n+1);
   do{used[j0]=true;int i0=owner[j0],delta=INF,j1=0;for(int j=1;j<=n;j++)if(!used[j]){int cur=-counts[(i0-1)*n+j-1]-u[i0]-v[j];if(cur<minv[j]){minv[j]=cur;way[j]=j0;}if(minv[j]<delta){delta=minv[j];j1=j;}}
    for(int j=0;j<=n;j++)if(used[j]){u[owner[j]]+=delta;v[j]-=delta;}else minv[j]-=delta;j0=j1;
   }while(owner[j0]);
   do{int j1=way[j0];owner[j0]=owner[j1];j0=j1;}while(j0);
  }V q(n);for(int j=1;j<=n;j++)q[owner[j]-1]=j-1;return q;
 }
 void score(Chain&c){
  std::fill(counts.begin(),counts.end(),0);origin.clear();origin.reserve(total);int weight=0;
  for(size_t b=0;b<ct.size();b++){V deck(n);std::iota(deck.begin(),deck.end(),0);int offset=0;
   for(size_t t=0;t<ct[b].size();t++){int letter=pt[b][t],site=(readers[letter]+offset)%n,s=deck[site],y=ct[b][t];origin.push_back(s);int w=early?1+int(4.0/(1+t/8.0)):1;counts[y*n+s]+=w;weight+=w;offset=(offset+1)%n;const auto&T=c.actions[letter];std::swap(deck[(T.u+offset)%n],deck[(T.v+offset)%n]);std::swap(deck[(T.w+offset)%n],deck[(T.z+offset)%n]);}
  }
  c.naming=hasQ?fixedq:matching();c.score=0;for(int y=0;y<n;y++)c.score+=counts[y*n+c.naming[y]];int at=0;c.matches=0;for(auto&row:ct)for(int y:row)c.matches+=c.naming[y]==origin[at++];
  if(c.score>bestweight){best=c;bestweight=c.score;bestmatches=c.matches;}
 }
 void progress(std::string phase){rusage ru{};getrusage(RUSAGE_SELF,&ru);J scores=J::array();for(auto&c:chains)scores.push_back(c.matches);J out={{"phase",phase},{"seconds",elapsed()},{"proposals",proposals},{"accepted",accepted},{"exchanges",exchanges},{"best_exact_emission_matches",bestmatches},{"target_emissions",total},{"best_weighted_objective",bestweight},{"chain_exact_emission_matches",scores},{"peak_rss_bytes",ru.ru_maxrss},{"workers",1},{"full_action_domains_enumerated",0},{"scope","Known supplied text only. Approximate key score is not recovered plaintext, re-encryption or an exclusion."}};std::ofstream(output+".progress.json")<<out.dump(2)<<"\n";last=elapsed();}
 bool setup(){
  for(auto&row:ct)for(size_t t=1;t<row.size();t++)if(row[t]==row[t-1])return false;
  J crib=p.value("crib",J::array());if(crib.size()!=ct.size())throw std::runtime_error("FULL_TEXT_REQUIRED");for(size_t b=0;b<ct.size();b++){if(crib[b].size()!=ct[b].size())throw std::runtime_error("FULL_TEXT_REQUIRED");V row;for(auto x:crib[b]){if(x.is_null())throw std::runtime_error("FULL_TEXT_REQUIRED");int j=x;if(j<0||j>=a)throw std::runtime_error("LETTER_RANGE");row.push_back(j);}pt.push_back(row);}
  for(auto c:p.value("copies",J::array()))for(int t=0;t<c[4].get<int>();t++)if(pt[c[0].get<int>()][c[1].get<int>()+t]!=pt[c[2].get<int>()][c[3].get<int>()+t])return false;
  auto fk=p.value("fixed_key",J::object());J qt=fk.contains("q")?fk["q"]:p.value("fixed_q",J());J T=fk.contains("T")?fk["T"]:p.value("fixed_T",J());hasT=!T.is_null();hasQ=!qt.is_null();if(hasQ){fixedq=qt.get<V>();V s=fixedq;std::sort(s.begin(),s.end());for(int i=0;i<n;i++)if(s.at(i)!=i)return false;}
  if(hasT){try{for(int j=0;j<a;j++){Action t=canonical(T[j].get<V>());if((j==0&&(t.u||t.v||t.w||t.z))||!legal(t,j))return false;fixedT.push_back(t);}}catch(...){return false;}}
  int k=hasT?1:p.value("chains",12);for(int i=0;i<k;i++){Chain c;c.actions.resize(a);if(hasT)c.actions=fixedT;else for(int j=1;j<a;j++)if(i||!legal(c.actions[j],j))c.actions[j]=random_action(j);score(c);chains.push_back(c);temp.push_back(i==0?.05:std::pow(24.,double(i-1)/std::max(1,k-2))*.5);}return true;
 }
 void run(){std::string status="CAPPED",reason="ANNEAL_BUDGET";J keys=J::array();bool complete=false;
  try{if(!setup()){status="UNSAT";reason="PROVED_MODEL_PRECHECK";complete=true;}
   else{progress("initialized");if(hasT&&bestmatches!=total){status="UNSAT";reason="EXACT_FIXED_ACTION_NAMING_MATCHING_CONTRADICTION";complete=true;}
    else{uint64_t epoch=0;while(elapsed()<cap&&bestmatches!=total){
      int i=proposals%chains.size(),j=1+rng()%(a-1);Chain trial=chains[i];Action old=trial.actions[j],next=old;bool ok=false;
      if(rng()%100<80&&(old.v||old.z)){int k=rng()%4;int*pos[]={&next.u,&next.v,&next.w,&next.z};*pos[k]=rng()%n;ok=normalize(next)&&legal(next,j);}
      else if(rng()%100==0){next={};ok=legal(next,j);}else{next=random_action(j);ok=true;}
      proposals++;if(!ok)continue;trial.actions[j]=next;score(trial);double delta=trial.score-chains[i].score;
      if(delta>=0||std::log(std::max(1e-300,std::generate_canonical<double,53>(rng)))<delta/temp[i]){trial.last=proposals;chains[i]=std::move(trial);accepted++;}
      if(proposals%1200==0){epoch++;for(size_t k=epoch%2;k+1<chains.size();k+=2){double logp=(1/temp[k]-1/temp[k+1])*(chains[k+1].score-chains[k].score);if(logp>=0||std::log(std::max(1e-300,std::generate_canonical<double,53>(rng)))<logp){std::swap(chains[k],chains[k+1]);exchanges++;}}}
      if(chains.size()>1&&proposals%25000==0){size_t k=1+rng()%(chains.size()-1);chains[k]=best;for(int r=0;r<3;r++){int c=1+rng()%(a-1);chains[k].actions[c]=random_action(c);}score(chains[k]);}
      if(elapsed()-last>2)progress("annealing");
    }
    if(bestmatches==total){status="SAT";reason="COMPLETE_LEGAL_KEY_AND_EMISSION_REPLAY";keys.push_back(J{{"T",table(best)},{"q",best.naming},{"plaintext",pt}});}
   }}
  }catch(const std::exception&e){status="ERROR";reason=e.what();}
  progress("finished");J prog;std::ifstream(output+".progress.json")>>prog;J result={{"status",status},{"reason",reason},{"keys",keys},{"complete",complete},{"seconds",elapsed()},{"progress",prog}};std::ofstream(output)<<result.dump(2)<<"\n";std::cout<<status<<" "<<elapsed()<<" proposals="<<proposals<<" best="<<bestmatches<<"/"<<total<<std::endl;
 }
};
int main(int argc,char**argv){if(argc!=3)return 2;J p;std::ifstream(argv[1])>>p;Puzzle z(p,argv[2]);z.run();}
