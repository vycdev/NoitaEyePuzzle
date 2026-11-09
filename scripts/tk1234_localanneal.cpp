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
struct Route{int left,right;V w1,w2;double weight;};
struct Chain{std::vector<Action> actions;V naming;double score=0,local_score=0;V local_flags;int matches=0;uint64_t last=0;};
struct Puzzle{
 J p;std::string output;int n,a,total=0;double cap;VV ct,pt,fullct;std::vector<Route> routes;std::vector<V> affected;J witness;bool solved=false,all_text=true;int fulltotal=0;double local_weight=2;V readers,fixedq;std::vector<Action> fixedT;bool hasT=false,hasQ=false,early=false;
 std::mt19937_64 rng;std::chrono::steady_clock::time_point start;uint64_t proposals=0,accepted=0,exchanges=0;double last=0;Chain best;std::vector<Chain> chains;std::vector<double> temp;std::vector<int> counts;std::vector<int> origin;double bestweight=-1;int bestmatches=0;
 Puzzle(J req,std::string op):p(req),output(op){n=p.value("n",83);a=p.value("a",27);cap=p.at("cap");early=p.value("early_weight",false);ct=p.at("ciphertext").get<VV>();fullct=ct;local_weight=p.value("local_weight",2.0);for(auto&r:ct)total+=r.size();rng.seed(p.value("solver_seed",uint64_t(1234)));start=std::chrono::steady_clock::now();for(int j=0;j<a;j++)readers.push_back(n==83&&a==27?3*j:n*j/a);counts.resize(n*n);}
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

 void make_routes(){
  int maxgap=p.value("max_local_gap",42);routes.clear();std::vector<std::pair<int,int>> anchor(n,{-1,-1});
  for(size_t b=0;b<ct.size();b++)for(size_t t=0;t<ct[b].size();t++){int y=ct[b][t];if(anchor[y].first<0||int(t)<anchor[y].second)anchor[y]={(int)b,(int)t};}
  for(size_t b=0;b<ct.size();b++){V last(n,-1);for(int t=0;t<int(ct[b].size());t++){
   int y=ct[b][t],u=last[y];if(u>=0&&t-u<=maxgap){Route r{readers[pt[b][t]],readers[pt[b][u]],{},{},1.+40./(t-u+10.)};for(int v=t-1;v>=u;v--)r.w1.push_back(pt[b][v]);routes.push_back(r);}last[y]=t;
   auto [c,v]=anchor[y];if(c<0||c==int(b))continue;int d=0;while(d<std::min(t,v)&&pt[b][d]==pt[c][d])d++;
   if(t+v-2*d>maxgap)continue;Route r{readers[pt[b][t]],readers[pt[c][v]],{},{},1.+40./(t+v-2*d+10.)};for(int k=t-1;k>=d;k--)r.w1.push_back(pt[b][k]);for(int k=v-1;k>=d;k--)r.w2.push_back(pt[c][k]);if(r.left==r.right&&r.w1==r.w2)continue;routes.push_back(r);
  }}
  affected.assign(a,{});for(size_t i=0;i<routes.size();i++){std::vector<bool> used(a);for(int j:routes[i].w1)used[j]=true;for(int j:routes[i].w2)used[j]=true;for(int j=1;j<a;j++)if(used[j])affected[j].push_back(i);}
 }
 bool certify(const Chain&c){
  VV text;V which(n,-1);for(int j=0;j<a;j++)which[readers[j]]=j;
  for(size_t b=0;b<fullct.size();b++){V deck(n),pos(n),row;std::iota(deck.begin(),deck.end(),0);std::iota(pos.begin(),pos.end(),0);int offset=0;
   for(size_t t=0;t<fullct[b].size();t++){int logical=(pos[c.naming[fullct[b][t]]]-offset+n)%n,j=which[logical];if(j<0)return false;if(p.contains("crib")&&b<p["crib"].size()&&t<p["crib"][b].size()&&!p["crib"][b][t].is_null()&&p["crib"][b][t].get<int>()!=j)return false;row.push_back(j);offset=(offset+1)%n;auto&T=c.actions[j];
    for(auto pair:std::vector<std::pair<int,int>>{{T.u,T.v},{T.w,T.z}}){int u=(pair.first+offset)%n,v=(pair.second+offset)%n;std::swap(deck[u],deck[v]);pos[deck[u]]=u;pos[deck[v]]=v;}
   }text.push_back(row);
  }
  for(auto tie:p.value("copies",J::array()))for(int t=0;t<tie[4].get<int>();t++)if(text[tie[0].get<int>()][tie[1].get<int>()+t]!=text[tie[2].get<int>()][tie[3].get<int>()+t])return false;
  witness=J{{"T",table(c)},{"q",c.naming},{"plaintext",text}};solved=true;return true;
 }
 void local_score(Chain&c,int changed){
  if(c.local_flags.size()!=routes.size()){c.local_flags.assign(routes.size(),0);c.local_score=0;changed=-1;}
  auto update=[&](int i){auto&r=routes[i];int u=r.left,v=r.right;for(int j:r.w1)u=(value(c.actions[j],u)+1)%n;for(int j:r.w2)v=(value(c.actions[j],v)+1)%n;int ok=u==v;c.local_score+=r.weight*(ok-c.local_flags[i]);c.local_flags[i]=ok;};
  if(changed<0)for(size_t i=0;i<routes.size();i++)update(i);else for(int i:affected[changed])update(i);
 }
 void score(Chain&c,int changed=-1){
  std::fill(counts.begin(),counts.end(),0);origin.clear();origin.reserve(total);int weight=0;
  for(size_t b=0;b<ct.size();b++){V deck(n);std::iota(deck.begin(),deck.end(),0);int offset=0;
   for(size_t t=0;t<ct[b].size();t++){int letter=pt[b][t],site=(readers[letter]+offset)%n,s=deck[site],y=ct[b][t];origin.push_back(s);int w=early?1+int(4.0/(1+t/8.0)):1;counts[y*n+s]+=w;weight+=w;offset=(offset+1)%n;const auto&T=c.actions[letter];std::swap(deck[(T.u+offset)%n],deck[(T.v+offset)%n]);std::swap(deck[(T.w+offset)%n],deck[(T.z+offset)%n]);}
  }
  c.naming=hasQ?fixedq:matching();c.score=0;for(int y=0;y<n;y++)c.score+=counts[y*n+c.naming[y]];int at=0;c.matches=0;for(auto&row:ct)for(int y:row)c.matches+=c.naming[y]==origin[at++];
  local_score(c,changed);c.score+=local_weight*c.local_score;
  if(c.score>bestweight){best=c;bestweight=c.score;bestmatches=c.matches;}
  if(c.matches==total&&!solved)certify(c);
 }
 void progress(std::string phase){rusage ru{};getrusage(RUSAGE_SELF,&ru);J scores=J::array();for(auto&c:chains)scores.push_back(c.matches);J out={{"phase",phase},{"seconds",elapsed()},{"proposals",proposals},{"accepted",accepted},{"exchanges",exchanges},{"best_exact_emission_matches",bestmatches},{"target_emissions",total},{"full_message_characters",fulltotal},{"local_routes",routes.size()},{"best_local_route_matches",std::accumulate(best.local_flags.begin(),best.local_flags.end(),0)},{"complete_key_witness",solved},{"best_weighted_objective",bestweight},{"chain_exact_emission_matches",scores},{"peak_rss_bytes",ru.ru_maxrss},{"workers",1},{"full_action_domains_enumerated",0},{"scope","Known supplied text only. Approximate key score is not recovered plaintext, re-encryption or an exclusion."}};std::ofstream(output+".progress.json")<<out.dump(2)<<"\n";last=elapsed();}
 bool setup(){
  for(auto&row:ct)for(size_t t=1;t<row.size();t++)if(row[t]==row[t-1])return false;
  J crib=p.value("crib",J::array());if(crib.size()!=ct.size())throw std::runtime_error("NINE_CRIB_ROWS_REQUIRED");fulltotal=total;total=0;
  for(size_t b=0;b<ct.size();b++){if(crib[b].size()!=ct[b].size())throw std::runtime_error("CRIB_LENGTH");V row;for(auto x:crib[b]){if(x.is_null()){all_text=false;break;}int j=x;if(j<0||j>=a)throw std::runtime_error("LETTER_RANGE");row.push_back(j);}ct[b].resize(row.size());total+=row.size();pt.push_back(row);}
  for(auto c:p.value("copies",J::array()))for(int t=0;t<c[4].get<int>();t++){int b=c[0],u=c[1].get<int>()+t,d=c[2],v=c[3].get<int>()+t;if(u<int(pt[b].size())&&v<int(pt[d].size())&&pt[b][u]!=pt[d][v])return false;}
  auto fk=p.value("fixed_key",J::object());J qt=fk.contains("q")?fk["q"]:p.value("fixed_q",J());J T=fk.contains("T")?fk["T"]:p.value("fixed_T",J());hasT=!T.is_null();hasQ=!qt.is_null();if(hasQ){fixedq=qt.get<V>();V s=fixedq;std::sort(s.begin(),s.end());for(int i=0;i<n;i++)if(s.at(i)!=i)return false;}
  if(hasT){try{for(int j=0;j<a;j++){Action t=canonical(T[j].get<V>());if((j==0&&(t.u||t.v||t.w||t.z))||!legal(t,j))return false;fixedT.push_back(t);}}catch(...){return false;}}
  make_routes();int k=hasT?1:p.value("chains",12);for(int i=0;i<k;i++){Chain c;c.actions.resize(a);if(hasT)c.actions=fixedT;else for(int j=1;j<a;j++)if(i||!legal(c.actions[j],j))c.actions[j]=random_action(j);score(c);chains.push_back(c);temp.push_back(i==0?.05:std::pow(24.,double(i-1)/std::max(1,k-2))*.5);}return true;
 }
 void run(){std::string status="CAPPED",reason="ANNEAL_BUDGET";J keys=J::array();bool complete=false;
  try{if(!setup()){status="UNSAT";reason="PROVED_MODEL_PRECHECK";complete=true;}
   else{progress("initialized");if(hasT&&!solved&&(all_text||hasQ)){status="UNSAT";reason="EXACT_FIXED_ACTION_NAMING_MATCHING_CONTRADICTION";complete=true;}
    else{uint64_t epoch=0;while(!hasT&&elapsed()<cap&&!solved){
      int i=proposals%chains.size(),j=1+rng()%(a-1);Chain trial=chains[i];Action old=trial.actions[j],next=old;bool ok=false;
      int move=rng()%100;
      if(move<55&&(old.v||old.z)){int k=rng()%4;int*pos[]={&next.u,&next.v,&next.w,&next.z};*pos[k]=rng()%n;ok=normalize(next)&&legal(next,j);}
      else if(move<80&&(old.v||old.z)){if(rng()%2){next.u=rng()%n;next.v=rng()%n;}else{next.w=rng()%n;next.z=rng()%n;}ok=normalize(next)&&legal(next,j);}
      else if(move<95){next=chains[rng()%chains.size()].actions[j];ok=legal(next,j);}
      else if(rng()%20==0){next={};ok=legal(next,j);}else{next=random_action(j);ok=true;}
      proposals++;if(!ok)continue;trial.actions[j]=next;score(trial,j);double delta=trial.score-chains[i].score;
      if(delta>=0||std::log(std::max(1e-300,std::generate_canonical<double,53>(rng)))<delta/temp[i]){trial.last=proposals;chains[i]=std::move(trial);accepted++;}
      if(proposals%1200==0){epoch++;for(size_t k=epoch%2;k+1<chains.size();k+=2){double logp=(1/temp[k]-1/temp[k+1])*(chains[k+1].score-chains[k].score);if(logp>=0||std::log(std::max(1e-300,std::generate_canonical<double,53>(rng)))<logp){std::swap(chains[k],chains[k+1]);exchanges++;}}}
      if(chains.size()>1&&proposals%25000==0){size_t k=1+rng()%(chains.size()-1);chains[k]=best;for(int r=0;r<3;r++){int c=1+rng()%(a-1);chains[k].actions[c]=random_action(c);}score(chains[k]);}
      if(elapsed()-last>2)progress("annealing");
    }
    if(solved){status="SAT";reason="COMPLETE_KEY_FULL_BODY_DECODE_AND_REPLAY";keys.push_back(witness);}
   }}
  }catch(const std::exception&e){status="ERROR";reason=e.what();}
  progress("finished");J prog;std::ifstream(output+".progress.json")>>prog;J result={{"status",status},{"reason",reason},{"keys",keys},{"complete",complete},{"seconds",elapsed()},{"progress",prog}};std::ofstream(output)<<result.dump(2)<<"\n";std::cout<<status<<" "<<elapsed()<<" proposals="<<proposals<<" best="<<bestmatches<<"/"<<total<<std::endl;
 }
};
int main(int argc,char**argv){if(argc!=3)return 2;J p;std::ifstream(argv[1])>>p;Puzzle z(p,argv[2]);z.run();}
