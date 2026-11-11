// Synthetic card-puzzle moves-first decoder. A clash always rejects its path.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif
using namespace std;
using Clock=chrono::steady_clock;
using Row=array<uint8_t,32>;
struct State {
 array<Row,9> deck{};
 array<int8_t,32> names{},inverse{};
 array<uint8_t,1100> text{};
 array<int,9> context{};
 double score=0,lm=0;int known=0;
};
struct Eval {State best;int depth=0;double value=0;bool complete=false;long long branches=0;};
struct Candidate {int parent,x;double score,lm;};
int n,a,m,total,width;vector<int>rs,lens,offsets;vector<vector<int>>ct,crib;
vector<pair<int,int>>clocks;vector<double>lp;vector<vector<Row>> catalogue;
mt19937_64 rng;
int ri(int k){return int(rng()%k);}
double uniform01(){return (rng()+.5)/(double(numeric_limits<uint64_t>::max())+1.);}
bool rowlegal(const Row&r,int j){for(int s:rs)if((r[s]+1)%n==rs[j])return false;return true;}
void buildcatalogue(){
 catalogue.resize(a);Row id{};iota(id.begin(),id.end(),0);
 for(int j=0;j<a;++j){
  auto add=[&](vector<int>s,vector<int>v){Row r=id;for(int k=0;k<int(s.size());++k)r[s[k]]=v[k];if(rowlegal(r,j))catalogue[j].push_back(r);};
  add({},{});if(!j)continue;
  for(int x=0;x<n;++x)for(int y=x+1;y<n;++y)for(int z=y+1;z<n;++z){
   add({x,y,z},{y,z,x});add({x,y,z},{z,x,y});
   for(int t=z+1;t<n;++t){add({x,y,z,t},{y,x,t,z});add({x,y,z,t},{z,t,x,y});add({x,y,z,t},{t,z,y,x});}
  }
 }
}
double letterlp(const State&s,int b,int t,int x){
 int order=min(4,t+1),off=0,z=27;for(int k=1;k<order;++k){off+=z;z*=27;}
 return lp[off+s.context[b]*27+x];
}
Eval beam(const vector<Row>&moves){
 State initial;initial.names.fill(-1);initial.inverse.fill(-1);initial.text.fill(255);
 for(int b=0;b<m;++b)iota(initial.deck[b].begin(),initial.deck[b].end(),0);
 vector<State>states{initial},next;vector<Candidate> candidates;Eval out;out.best=initial;
 for(int step=0;step<total;++step){
  auto [b,t]=clocks[step];int y=ct[b][t],known=crib[b][t];candidates.clear();
  for(int i=0;i<int(states.size());++i){const auto&s=states[i];
   for(int x=0;x<a;++x){
    if(known>=0&&x!=known)continue;int card=s.deck[b][rs[x]];
    if((s.names[card]>=0&&s.names[card]!=y)||(s.inverse[y]>=0&&s.inverse[y]!=card))continue;
    double lm=letterlp(s,b,t,x);candidates.push_back({i,x,s.score+64.+(known>=0?20.:0.)+lm,lm});++out.branches;
   }
  }
  if(candidates.empty())break;
  auto cmp=[](const Candidate&x,const Candidate&y){if(x.score!=y.score)return x.score>y.score;if(x.parent!=y.parent)return x.parent<y.parent;return x.x<y.x;};
  if(int(candidates.size())>width){nth_element(candidates.begin(),candidates.begin()+width,candidates.end(),cmp);candidates.resize(width);}
  sort(candidates.begin(),candidates.end(),cmp);next.clear();next.reserve(candidates.size());
  for(const auto&c:candidates){
   State s=states[c.parent];int card=s.deck[b][rs[c.x]];s.names[card]=y;s.inverse[y]=card;
   Row d=s.deck[b];for(int r=0;r<n;++r)s.deck[b][r]=d[(moves[c.x][r]+1)%n];
   s.text[offsets[b]+t]=c.x;s.context[b]=(s.context[b]*27+c.x)%(27*27*27);
   s.lm+=c.lm;s.score=c.score;s.known+=known>=0;next.push_back(std::move(s));
  }
  states.swap(next);out.depth=step+1;out.best=states[0];out.value=out.best.score;
 }
 out.complete=out.depth==total;return out;
}
void save(const string&path,const vector<Row>&moves,const Eval&e,long long proposals,long long accepted,double seconds){
 string tmp=path+".tmp";ofstream f(tmp);f.precision(17);
 f<<"MF1322 1\n"<<n<<' '<<a<<' '<<m<<' '<<e.depth<<' '<<e.complete<<' '<<e.value<<' '<<e.best.lm<<' '<<e.best.known<<' '<<proposals<<' '<<accepted<<' '<<seconds<<' '<<e.branches<<'\n';
 vector<int> names(n),freeglyphs;for(int y=0;y<n;++y)if(e.best.inverse[y]<0)freeglyphs.push_back(y);
 int u=0;for(int r=0;r<n;++r)names[r]=e.best.names[r]<0?freeglyphs[u++]:e.best.names[r];
 for(int x:names)f<<x<<' ';f<<'\n';for(auto&r:moves){for(int k=0;k<n;++k)f<<int(r[k])<<' ';f<<'\n';}
 for(int b=0;b<m;++b){f<<lens[b]<<' ';for(int t=0;t<lens[b];++t)f<<(e.best.text[offsets[b]+t]==255?-1:int(e.best.text[offsets[b]+t]))<<' ';f<<'\n';}
 f.close();rename(tmp.c_str(),path.c_str());
}
vector<Row> mutate(vector<Row>moves){
 int j=1+ri(a-1);Row p=moves[j];
 if(ri(100)<35)p=catalogue[j][ri(catalogue[j].size())];
 else{
  bool ok=false;for(int tr=0;tr<80&&!ok;++tr){p=moves[j];int x=ri(n),y=ri(n-1);if(y>=x)++y;
   swap(p[x],p[y]);for(int k=0;k<n;++k){if(p[k]==x)p[k]=y;else if(p[k]==y)p[k]=x;}
   ok=rowlegal(p,j);
  }if(!ok)p=catalogue[j][ri(catalogue[j].size())];
 }
 moves[j]=p;return moves;
}
int main(int argc,char**argv){
#ifdef __APPLE__
 pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND,0);
#endif
 if(argc!=9)return 1;
 auto start=Clock::now();ifstream f(argv[1]);f>>n>>a>>m;assert(n<=32&&a<=27&&m<=9);rs.resize(a);for(int&x:rs)f>>x;
 ct.resize(m);crib.resize(m);lens.resize(m);offsets.resize(m);total=0;
 for(int b=0;b<m;++b){f>>lens[b];offsets[b]=total;total+=lens[b];ct[b].resize(lens[b]);crib[b].resize(lens[b]);for(int&x:ct[b])f>>x;for(int&x:crib[b])f>>x;}
 assert(total<=1100);for(int t=0;t<*max_element(lens.begin(),lens.end());++t)for(int b=0;b<m;++b)if(t<lens[b])clocks.emplace_back(b,t);
 lp.resize(27+27*27+27*27*27+27*27*27*27);ifstream lm(argv[2],ios::binary);lm.read((char*)lp.data(),lp.size()*sizeof(double));if(!lm)return 4;
 width=stoi(argv[5]);rng.seed(stoull(argv[6]));double cap=stod(argv[4]),temp0=stod(argv[8]);
 vector<Row>moves(a);ifstream warm(argv[7]);int ignored;for(int r=0;r<n;++r)warm>>ignored;for(auto&r:moves)for(int k=0;k<n;++k){int x;warm>>x;r[k]=x;}assert(warm);
 auto elapsed=[&](){return chrono::duration<double>(Clock::now()-start).count();};
 Eval current=beam(moves),best=current;auto bestmoves=moves;long long proposals=0,accepted=0;
 save(argv[3],bestmoves,best,proposals,accepted,elapsed());
 if(cap>0){buildcatalogue();double lastlog=0;int restarts=0;
  while(elapsed()<cap){
   double phase=fmod(elapsed(),30.)/30.;double temperature=temp0*pow(.025,phase);
   if(int(elapsed()/30.)>restarts){++restarts;moves=bestmoves;current=best;}
   auto candidate=mutate(moves);Eval ne=beam(candidate);++proposals;double delta=ne.value-current.value;
   // Retain an oracle basin's unqueried moves on a flat prefix score.
   if(delta>0||(delta<0&&uniform01()<exp(max(-700.,delta/temperature)))){moves=std::move(candidate);current=std::move(ne);++accepted;}
   if(current.value>best.value){best=current;bestmoves=moves;}
   if(elapsed()-lastlog>=30.){save(argv[3],bestmoves,best,proposals,accepted,elapsed());cerr<<"PROGRESS "<<elapsed()<<" depth "<<best.depth<<" proposals "<<proposals<<" value "<<best.value<<endl;lastlog=elapsed();}
  }
 }
 save(argv[3],bestmoves,best,proposals,accepted,elapsed());return 0;
}
