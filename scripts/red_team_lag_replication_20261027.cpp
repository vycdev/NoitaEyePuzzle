// Independent lag replication, implemented only from mathematical definitions.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
using Body=vector<int>;
using Packet=vector<Body>;
using Rng=mt19937_64;
const array<int,9> CUT={24,24,24,5,9,5,20,20,20};
using Spectrum=array<int,271>;
using Adj=array<int,41>;
void require(bool x, const string& message) { if(!x) throw runtime_error(message); }
int pick(Rng& rng,int n) { require(n>0,"empty choice"); return uniform_int_distribution<int>(0,n-1)(rng); }
template<class T> void array_json(ostream& out,const T& v) {
  out << '[';bool first=true;for(auto x:v){if(!first)out<<',';first=false;out<<x;}out<<']';
}
map<pair<int,int>,int> bigrams(const Body& b) {
  map<pair<int,int>,int> m;for(size_t j=1;j<b.size();j++)m[{b[j-1],b[j]}]++;return m;
}

// Wilson walks on outgoing edge occurrences generate a weighted rooted
// arborescence. Its edges are reserved as last exits. Randomize all other
// exits and traverse once. BEST/last-exit correspondence makes trails uniform;
// forgetting parallel edge identities multiplies each vertex path equally.
Body euler(const Body& input,int cut,Rng& rng) {
  array<Body,83> exits;
  array<bool,83> present{},tree{};
  array<int,83> next; next.fill(-1);
  const int root=input.back();
  for(size_t i=cut;i+1<input.size();i++)exits[input[i]].push_back(input[i+1]);
  for(size_t i=cut;i<input.size();i++)present[input[i]]=true;
  tree[root]=true;
  for(int start=0;start<83;start++)if(present[start]&&!tree[start]) {
    Body path; array<int,83> at;at.fill(-1);int v=start;
    while(!tree[v]) {
      if(at[v]>=0) {
        const int keep=at[v];
        while(int(path.size())>keep+1){at[path.back()]=-1;path.pop_back();}
      } else {at[v]=int(path.size());path.push_back(v);}
      require(!exits[v].empty(),"Wilson walk stuck before root");
      next[v]=exits[v][pick(rng,int(exits[v].size()))];v=next[v];
    }
    for(int x:path)tree[x]=true;
  }
  for(int v=0;v<83;v++)if(present[v]) {
    if(v!=root) {
      auto it=find(exits[v].begin(),exits[v].end(),next[v]);
      require(it!=exits[v].end(),"missing tree exit");exits[v].erase(it);
    }
    shuffle(exits[v].begin(),exits[v].end(),rng);
    if(v!=root)exits[v].push_back(next[v]);
  }
  array<int,83> used{};Body result(input.begin(),input.begin()+cut+1);
  while(result.size()<input.size()) {
    int v=result.back();require(used[v]<int(exits[v].size()),"Euler traversal stuck");
    result.push_back(exits[v][used[v]++]);
  }
  require(result.back()==input.back()&&bigrams(result)==bigrams(input),"Euler invariants failed");
  return result;
}

Body suffix_shuffle(const Body& input,int cut,Rng& rng) {
  Body b=input;
  for(int attempt=0;attempt<1000000;attempt++) {
    shuffle(b.begin()+cut+1,b.end()-1,rng);
    bool good=true;
    for(size_t t=cut;t+1<b.size();t++)if(b[t]==b[t+1]){good=false;break;}
    if(good)return b;
  }
  throw runtime_error("simple no-double permutation rejection cap");
}

// A separate exact construction: randomize every exit list and reject unless
// the deterministic walk consumes all edges. Each valid unlabelled trail has
// the same number of exit-order representations. This uses no spanning tree.
Body rejection_euler(const Body& input,int cut,Rng& rng) {
  array<Body,83> exits;
  for(size_t t=cut;t+1<input.size();t++)exits[input[t]].push_back(input[t+1]);
  for(int attempt=0;attempt<1000000;attempt++) {
    for(auto& list:exits)if(list.size()>1)shuffle(list.begin(),list.end(),rng);
    array<int,83> used{};Body path(input.begin(),input.begin()+cut+1);
    while(path.size()<input.size()) {
      int v=path.back();if(used[v]==int(exits[v].size()))break;
      path.push_back(exits[v][used[v]++]);
    }
    if(path.size()==input.size()) {
      require(path.back()==input.back()&&bigrams(path)==bigrams(input),"rejection Euler invariants");
      return path;
    }
  }
  throw runtime_error("independent Euler rejection cap");
}

struct Counts {
  Spectrum within{},cross{};
  Adj adj{};
  int raw83=0,merged83=0,full83=0;
};
Counts count(const Packet& p) {
  Counts c;array<vector<pair<int,int>>,83> labels;
  for(int b=0;b<9;b++)for(int t=0;t<int(p[b].size());t++)labels[p[b][t]].push_back({b,t});
  set<tuple<int,int,int>> aliases;
  for(int label=0;label<83;label++) {
    const auto& events=labels[label];
    for(size_t i=0;i<events.size();i++)for(size_t j=i+1;j<events.size();j++) {
      auto [b,t]=events[i];auto [a,u]=events[j];int d=abs(t-u);
      if(d==83)c.full83++;
      if(t<CUT[b]||u<CUT[a])continue;
      if(d>0)(b==a?c.within:c.cross)[d]++;
      if(b!=a&&d<=40)c.adj[d]++;
      if(d==83){c.raw83++;aliases.insert({min(t,u),max(t,u),label});}
    }
  }
  c.merged83=int(aliases.size());return c;
}
Adj opportunities(const Packet& p) {
  Adj a{};
  for(int b=0;b<9;b++)for(int c=b+1;c<9;c++)
    for(int t=CUT[b];t<int(p[b].size());t++)for(int u=CUT[c];u<int(p[c].size());u++)
      if(abs(t-u)<=40)a[abs(t-u)]++;
  return a;
}
double ratio(const Counts& c,const Adj& opp) {
  return (double(c.adj[1])/opp[1])/(double(accumulate(c.adj.begin()+2,c.adj.end(),0))/accumulate(opp.begin()+2,opp.end(),0));
}
array<double,82> scores(const Counts& c) {
  array<double,82>s{};for(int L=2;L<=83;L++)s[L-2]=c.within[L]+c.cross[L]+c.within[2*L]+c.cross[2*L];return s;
}

void screen(const string& input,const string& output,int B,uint64_t seed,bool rejection=false) {
  ifstream in(input);Packet p;string line;
  while(getline(in,line)){istringstream stream(line);Body b;int x;while(stream>>x)b.push_back(x);if(!b.empty())p.push_back(b);}
  require(p.size()==9,"need nine bodies");Counts observed=count(p);Adj opp=opportunities(p);
  ofstream out(output);out<<setprecision(14)<<"{\"within\":";array_json(out,observed.within);
  out<<",\"cross\":";array_json(out,observed.cross);out<<",\"adjacency\":";array_json(out,observed.adj);
  out<<",\"opportunities\":";array_json(out,opp);out<<",\"D\":"<<ratio(observed,opp)<<",\"nulls\":[";
  for(int kind=0;kind<2;kind++) {
    Rng rng(seed+uint64_t(kind)*1000000007ULL);vector<Counts> rows;rows.reserve(B+1);rows.push_back(observed);
    for(int k=0;k<B;k++) {
      Packet surrogate;
      for(int b=0;b<9;b++)surrogate.push_back(kind==1?(rejection?rejection_euler(p[b],CUT[b],rng):euler(p[b],CUT[b],rng)):suffix_shuffle(p[b],CUT[b],rng));
      rows.push_back(count(surrogate));
    }
    array<double,82> means{},sd{};
    vector<array<double,82>> vals;for(const auto& r:rows){vals.push_back(scores(r));for(int l=0;l<82;l++)means[l]+=vals.back()[l]/rows.size();}
    for(auto& v:vals)for(int l=0;l<82;l++)sd[l]+=(v[l]-means[l])*(v[l]-means[l])/rows.size();
    for(double& x:sd)x=sqrt(x);
    vector<double> maxima;
    for(auto& v:vals){double z=-1e100;for(int l=0;l<82;l++){v[l]=sd[l]>0?(v[l]-means[l])/sd[l]:0;z=max(z,v[l]);}maxima.push_back(z);}
    int max_tail=0,raw_tail=0,merge_tail=0,full_tail=0,d_tail=0;
    vector<double> ds;double raw_mean=0,merged_mean=0,full_mean=0;
    for(int k=1;k<=B;k++) {
      max_tail+=maxima[k]>=maxima[0]-1e-12;raw_tail+=rows[k].raw83>=observed.raw83;
      merge_tail+=rows[k].merged83>=observed.merged83;full_tail+=rows[k].full83>=observed.full83;
      double d=ratio(rows[k],opp);ds.push_back(d);d_tail+=d<=ratio(observed,opp)+1e-12;
      raw_mean+=double(rows[k].raw83)/B;merged_mean+=double(rows[k].merged83)/B;full_mean+=double(rows[k].full83)/B;
    }
    sort(ds.begin(),ds.end());vector<int> order(82);iota(order.begin(),order.end(),0);
    stable_sort(order.begin(),order.end(),[&](int a,int b){return vals[0][a]>vals[0][b];});
    if(kind)out<<',';
    out<<"{\"name\":\""<<(kind?"euler":"permutation_no_double")<<"\",\"draws\":"<<B<<",\"seed\":"<<(seed+uint64_t(kind)*1000000007ULL)
       <<",\"max_tail\":"<<max_tail<<",\"corrected_p\":"<<double(max_tail+1)/(B+1)<<",\"max_z\":"<<maxima[0]
       <<",\"raw83_tail\":"<<raw_tail<<",\"raw83_p\":"<<double(raw_tail+1)/(B+1)<<",\"raw83_mean\":"<<raw_mean
       <<",\"merged83_tail\":"<<merge_tail<<",\"merged83_p\":"<<double(merge_tail+1)/(B+1)<<",\"merged83_mean\":"<<merged_mean
       <<",\"full83_tail\":"<<full_tail<<",\"full83_p\":"<<double(full_tail+1)/(B+1)<<",\"full83_mean\":"<<full_mean
       <<",\"D_lower_p\":"<<double(d_tail+1)/(B+1)<<",\"D_null_mean\":"<<accumulate(ds.begin(),ds.end(),0.)/B
       <<",\"D_null_interval\":["<<ds[size_t(.025*(B-1))]<<','<<ds[size_t(.975*(B-1))]<<"],\"top_lags\":[";
    for(int j=0;j<8;j++){int l=order[j];if(j)out<<',';out<<"{\"L\":"<<l+2<<",\"z\":"<<vals[0][l]<<",\"score\":"<<scores(observed)[l]<<",\"mean\":"<<means[l]<<",\"sd\":"<<sd[l]<<'}';}
    out<<"]}";
  }
  out<<"]}\n";
}

set<Body> enumerate_trails(const Body& input,int cut) {
  auto edges=bigrams(Body(input.begin()+cut,input.end()));set<Body> result;
  Body path={input[cut]};
  function<void()> dfs=[&]() {
    if(path.size()==input.size()-cut){if(path.back()==input.back())result.insert(path);return;}
    int v=path.back();
    for(auto& [edge,n]:edges)if(edge.first==v&&n>0){n--;path.push_back(edge.second);dfs();path.pop_back();n++;}
  };dfs();return result;
}

void selftest(const string& output) {
  Rng rng(20261027202234ULL);ofstream out(output);out<<"{\"euler_spaces\":[";
  vector<Body> examples={{0,1,0,2,0,1,2,1,0},{0,1,2,0,2,1,0},{0,1,0,1,2,0},{0,1,2,0},
                         {0,1,0,2,0,1,2,1,0,3},{0,1,0,1,2,0,2,1}};
  for(size_t j=0;j<examples.size();j++) {
    auto space=enumerate_trails(examples[j],0);map<Body,int> freq;const int draws=60000;
    for(int k=0;k<draws;k++){auto b=(k%2?euler(examples[j],0,rng):rejection_euler(examples[j],0,rng));require(space.count(b),"Euler result outside finite space");freq[b]++;}
    double tv=0,chi=0;for(auto& b:space){double delta=double(freq[b])/draws-1./space.size();tv+=abs(delta)/2;chi+=pow(freq[b]-double(draws)/space.size(),2)/(double(draws)/space.size());}
    require(tv<.04,"Euler finite uniformity check failed");
    if(j)out<<',';out<<"{\"trails\":"<<space.size()<<",\"draws\":"<<draws<<",\"total_variation\":"<<tv<<",\"chi_square\":"<<chi<<'}';
  }
  // Cross-check event buckets against direct body/time pair comparisons.
  for(int trial=0;trial<64;trial++) {
    Packet p;for(int b=0;b<9;b++){Body x;for(int t=0;t<100+b;t++)x.push_back(pick(rng,83));p.push_back(x);}
    auto c=count(p);Spectrum within{},cross{};Adj adj{};
    for(int b=0;b<9;b++)for(int a=b;a<9;a++)for(int t=CUT[b];t<int(p[b].size());t++)
      for(int u=(a==b?t+1:CUT[a]);u<int(p[a].size());u++)if(p[b][t]==p[a][u]) {
        int d=abs(t-u);if(d)(a==b?within:cross)[d]++;if(a!=b&&d<=40)adj[d]++;
      }
    require(c.within==within&&c.cross==cross&&c.adj==adj,"independent count check failed");
  }
  out<<"],\"direct_pair_count_controls\":64,\"status\":\"PASS\"}\n";
}

int main(int argc,char**argv) {
#ifdef _WIN32
  struct Wake {Wake(){SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED);}~Wake(){SetThreadExecutionState(ES_CONTINUOUS);}} wake;
#endif
  try {
    require(argc>=3,"usage: selftest output | screen input output draws seed");
    if(string(argv[1])=="selftest")selftest(argv[2]);
    else {require(argc==6,"screen arguments");screen(argv[2],argv[3],stoi(argv[4]),stoull(argv[5]),string(argv[1])=="rejection");}
    return 0;
  }catch(const exception&e){cerr<<e.what()<<'\n';return 1;}
}
