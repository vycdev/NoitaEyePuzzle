// Exact finite TOFFOLI19 puzzle CSP. No language scores or plaintext hints.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <functional>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;using Mask=__uint128_t;
static int count(Mask x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
static int low(Mask x){return (uint64_t)x?__builtin_ctzll((uint64_t)x):64+__builtin_ctzll((uint64_t)(x>>64));}
static Mask bit(int q){return Mask(1)<<q;}
struct Edge{int g;vector<Mask> support;};
struct State{array<vector<int>,19> kd;array<Mask,83> q;vector<int> names;};
struct Engine{
 int alphabet=27;double cap;bool matching=true,candidate_hall=true;long nodes=0,prunes=0,halls=0,rounds=0,leaves=0;bool timeout=false;array<vector<Edge>,19> edges;array<array<int,83>,10> chart;array<array<int,30>,5312> forward;vector<array<int,83>> name_options;array<int,19> answer_key;array<int,83> answer_q;chrono::steady_clock::time_point tick;
 double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-tick).count();}
 bool expired(){if(seconds()>cap){timeout=true;return true;}return false;}
 int gate(int x,int k){if(x>=64)return x;int y=x;for(int j=0;j<6;j++)if((k>>j&1)&&(x&((1<<j)-1))==((1<<j)-1))y^=1<<j;return y;}
 int bank(int a){int x=a+1,z=1;for(int j=0;j<5;j++)z=z*x%83;return z;}
 bool match_domains(const vector<Mask>&dom,vector<int>*assignment=nullptr){
  vector<int> m(83,-1),order(dom.size());iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return count(dom[a])<count(dom[b]);});
  function<bool(int,Mask&)> aug=[&](int g,Mask&seen){Mask d=dom[g]&~seen;while(d){int q=low(d);d&=d-1;if(seen&bit(q))continue;seen|=bit(q);if(m[q]<0||aug(m[q],seen)){m[q]=g;return true;}}return false;};
  for(int g:order){Mask seen=0;if(!aug(g,seen))return false;}
  if(assignment){assignment->assign(dom.size(),-1);for(int q=0;q<83;q++)if(m[q]>=0)(*assignment)[m[q]]=q;}
  return true;
 }
 bool global_hall(State&s,bool&changed){
  if(!matching)return true;halls++;vector<Mask> dom(s.q.begin(),s.q.end());vector<int> match;if(!match_domains(dom,&match))return false;
  // Perfect matching on equal-sized sides: an unmatched edge has support
  // iff its endpoints are in the same alternating directed SCC.
  array<vector<int>,166> adj;for(int g=0;g<83;g++){Mask d=s.q[g];while(d){int q=low(d);d&=d-1;if(match[g]==q)adj[83+q].push_back(g);else adj[g].push_back(83+q);}}
  array<int,166> idx,lo,comp;idx.fill(-1);comp.fill(-1);array<bool,166> on{};vector<int> stack;int seq=0,nc=0;
  function<void(int)> visit=[&](int v){idx[v]=lo[v]=seq++;stack.push_back(v);on[v]=true;for(int w:adj[v]){if(idx[w]<0){visit(w);lo[v]=min(lo[v],lo[w]);}else if(on[w])lo[v]=min(lo[v],idx[w]);}if(lo[v]==idx[v]){while(true){int w=stack.back();stack.pop_back();on[w]=false;comp[w]=nc;if(w==v)break;}nc++;}};
  for(int v=0;v<166;v++)if(idx[v]<0)visit(v);
  for(int g=0;g<83;g++){Mask nd=bit(match[g]),d=s.q[g]&~nd;while(d){int q=low(d);d&=d-1;if(comp[g]==comp[83+q])nd|=bit(q);}if(nd!=s.q[g]){s.q[g]=nd;changed=true;prunes++;}}
  return true;
 }
 bool propagate(State&s){
  bool changed=true;while(changed){if(expired())return false;changed=false;rounds++;
   if(!name_options.empty()){
    vector<int> nn;array<Mask,83> u{};for(int i:s.names){bool ok=true;for(int g=0;g<83;g++)if(!(s.q[g]&bit(name_options[i][g]))){ok=false;break;}if(ok){nn.push_back(i);for(int g=0;g<83;g++)u[g]|=bit(name_options[i][g]);}}
    if(nn.empty())return false;if(nn.size()!=s.names.size()){s.names=move(nn);changed=true;}
    for(int g=0;g<83;g++){Mask nd=s.q[g]&u[g];if(nd!=s.q[g]){s.q[g]=nd;changed=true;}}
   }
   for(int p=0;p<19;p++){
    auto&ee=edges[p];vector<int> keep;vector<Mask> unions(ee.size(),0);vector<Mask> local(ee.size());int scans=0;
    for(int k:s.kd[p]){
     if((++scans&255)==0&&expired())return false;
     bool ok=true;for(size_t j=0;j<ee.size();j++){local[j]=s.q[ee[j].g]&ee[j].support[k];if(!local[j]){ok=false;break;}}
     if(ok&&candidate_hall&&matching&&ee.size()>1){halls++;ok=match_domains(local);}
     if(ok){keep.push_back(k);for(size_t j=0;j<ee.size();j++)unions[j]|=local[j];}
    }
    if(keep.empty())return false;if(keep.size()!=s.kd[p].size()){prunes+=s.kd[p].size()-keep.size();s.kd[p]=move(keep);changed=true;}
    for(size_t j=0;j<ee.size();j++){int g=ee[j].g;Mask nd=s.q[g]&unions[j];if(!nd)return false;if(nd!=s.q[g]){s.q[g]=nd;changed=true;prunes++;}}
   }
   if(!global_hall(s,changed))return false;
  }return true;
 }
 bool leaf(State&s){
  leaves++;array<Mask,83> domain=s.q;for(int p=0;p<19;p++)for(auto&e:edges[p])domain[e.g]&=e.support[s.kd[p][0]];
  vector<Mask> d(domain.begin(),domain.end());vector<int> q;
  if(matching){if(!match_domains(d,&q))return false;}else{q.resize(83);for(int g=0;g<83;g++){if(!d[g])return false;q[g]=low(d[g]);}}
  if(!name_options.empty()){
   bool found=false;for(int i:s.names){bool ok=true;for(int g=0;g<83;g++)if(!(d[g]&bit(name_options[i][g]))){ok=false;break;}if(ok){q.assign(name_options[i].begin(),name_options[i].end());found=true;break;}}if(!found)return false;
  }
  // Every leaf is exactly checked against every phase/glyph/context relation;
  // wrapper independently recovers letters and physically re-encrypts every cell.
  for(int p=0;p<19;p++){answer_key[p]=s.kd[p][0];for(auto&e:edges[p])if(!(e.support[answer_key[p]]&bit(q[e.g])))throw runtime_error("leaf_relation_failure");}
  copy(q.begin(),q.end(),answer_q.begin());return true;
 }
 bool search(State s){
  nodes++;if(!propagate(s))return false;
  int choice=-1;double score=-1;for(int p=0;p<19;p++)if(s.kd[p].size()>1){double v=double(edges[p].size())/double(s.kd[p].size());if(v>score){score=v;choice=p;}}
  if(choice<0)return leaf(s);
  // Exact binary partition, lower nominal phase-map indices first.
  auto values=s.kd[choice];size_t mid=values.size()/2;s.kd[choice].assign(values.begin(),values.begin()+mid);
  if(search(s))return true;if(timeout)return false;s.kd[choice].assign(values.begin()+mid,values.end());return search(move(s));
 }
 void run(const char*ip,const char*op){
  tick=chrono::steady_clock::now();ifstream f(ip);int supplied_count;f>>alphabet>>cap>>matching>>candidate_hall;for(auto&c:chart)for(int&q:c)f>>q;
  State s;for(int p=0;p<19;p++){int n;f>>n;s.kd[p].resize(n);for(int&k:s.kd[p])f>>k;}
  for(Mask&q:s.q)q=(bit(83)-1);
  for(int g=0;g<83;g++){int n;f>>n;if(n>=0){s.q[g]=0;for(int j=0;j<n;j++){int q;f>>q;s.q[g]|=bit(q);}}}
  f>>supplied_count;name_options.resize(supplied_count);for(auto&row:name_options)for(int&q:row)f>>q;s.names.resize(supplied_count);iota(s.names.begin(),s.names.end(),0);
  for(int k=0;k<5312;k++)for(int a=0;a<alphabet;a++)forward[k][a]=(gate(bank(a),k/83)+k%83)%83;
  array<array<Mask,5312>,10> images;for(int c=0;c<10;c++)for(int k=0;k<5312;k++){Mask mask=0;for(int a=0;a<alphabet;a++)mask|=bit(chart[c][forward[k][a]]);images[c][k]=mask;}
  int n;f>>n;for(int i=0;i<n;i++){int p,g,m;f>>p>>g>>m;Edge e;e.g=g;e.support.assign(5312,bit(83)-1);for(int j=0;j<m;j++){int c,a;f>>c>>a;for(int k=0;k<5312;k++)e.support[k]&=a<0?images[c][k]:bit(chart[c][forward[k][a]]);}edges[p].push_back(move(e));}
  if(!f)throw runtime_error("bad_engine_input");for(int p=0;p<19;p++)if(edges[p].empty()&&s.kd[p].size()>1)s.kd[p].resize(1);bool ok=search(move(s));ofstream out(op);out<<"{\"status\":\""<<(ok?(matching?"SAT":"RELAXED_ACCEPT"):timeout?"CAPPED":"UNSAT")<<"\",\"seconds\":"<<seconds()<<",\"nodes\":"<<nodes<<",\"prunes\":"<<prunes<<",\"matching_calls\":"<<halls<<",\"rounds\":"<<rounds<<",\"leaves\":"<<leaves;
  if(ok){out<<",\"key\":[";for(int p=0;p<19;p++){if(p)out<<',';out<<'['<<answer_key[p]/83<<','<<answer_key[p]%83<<']';}out<<"],\"q\":[";for(int g=0;g<83;g++){if(g)out<<',';out<<answer_q[g];}out<<']';}out<<"}\n";
 }
};
extern "C" int tc1177_solve(const char*ip,const char*op){try{Engine e;e.run(ip,op);return 0;}catch(...){return 1;}}
// Exposed purely mechanical Hall primitive for independent finite validation.
extern "C" int tc1177_hall(uint64_t*lo,uint64_t*hi){
 try{Engine e;e.tick=chrono::steady_clock::now();e.cap=10;State s;for(int g=0;g<83;g++)s.q[g]=Mask(lo[g])|(Mask(hi[g])<<64);bool changed=false;if(!e.global_hall(s,changed))return 0;for(int g=0;g<83;g++){lo[g]=(uint64_t)s.q[g];hi[g]=(uint64_t)(s.q[g]>>64);}return 1;}catch(...){return -1;}
}
extern "C" int tc1177_map(int a,int k,int w){int x=1;for(int i=0;i<5;i++)x=x*(a+1)%83;int y=x;if(x<64)for(int j=0;j<6;j++)if((k>>j&1)&&(x&((1<<j)-1))==((1<<j)-1))y^=1<<j;return (y+w)%83;}
