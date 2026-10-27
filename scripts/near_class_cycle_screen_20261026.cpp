// Exact-uniform conditional Euler surrogates and one max-over-cycle-lags test.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
double awake(){
#ifdef _WIN32
 ULONGLONG t;if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("clock");return t/1e7;
#else
 return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();
#endif
}
struct Wake{Wake(){
#ifdef _WIN32
 if(!SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED))throw runtime_error("wake");
#endif
}~Wake(){
#ifdef _WIN32
 SetThreadExecutionState(ES_CONTINUOUS);
#endif
}};
struct Euler{
 vector<int>s,verts;vector<vector<int>>adj;int root,start,n;
 Euler(vector<int>x,int nn):s(x),adj(nn),n(nn){start=s.front();root=s.back();set<int>v(s.begin(),s.end());verts.assign(v.begin(),v.end());for(int i=0;i+1<(int)s.size();i++)adj[s[i]].push_back(s[i+1]);}
 vector<int>draw(mt19937_64&r){
  vector<int>last(n,-1),done(n),where(n,-1);done[root]=1;long long steps=0;
  for(int u:verts){if(done[u])continue;vector<int>path;int v=u;while(!done[v]){
   if(++steps>2000000)throw runtime_error("Wilson cap, no sample returned");
   if(where[v]>=0){int k=where[v];for(int j=k;j<(int)path.size();j++)where[path[j]]=-1;path.resize(k);}
   where[v]=path.size();path.push_back(v);auto&z=adj[v];if(z.empty())throw runtime_error("sink");last[v]=z[uniform_int_distribution<int>(0,z.size()-1)(r)];v=last[v];
  }for(int v:path){done[v]=1;where[v]=-1;}}
  auto order=adj;for(int v:verts){auto&z=order[v];if(v!=root){auto at=find(z.begin(),z.end(),last[v]);if(at==z.end())throw runtime_error("tree edge");z.erase(at);shuffle(z.begin(),z.end(),r);z.insert(z.begin(),last[v]);}else shuffle(z.begin(),z.end(),r);}
  vector<int>out{start};int v=start;while(!order[v].empty()){int w=order[v].back();order[v].pop_back();out.push_back(w);v=w;}
  if(out.size()!=s.size()||out.back()!=root)throw runtime_error("Euler length");
  // Exact bigrams also imply exact frequencies with the fixed start/end.
  vector<int>cnt(n*n);for(int i=1;i<(int)s.size();i++){cnt[s[i-1]*n+s[i]]++;cnt[out[i-1]*n+out[i]]--;}
  for(int x:cnt)if(x)throw runtime_error("Euler bigrams");return out;
 }
};
struct Spectrum{array<int,167>w{},c{};};
Spectrum spectrum(const vector<vector<int>>&ct,const vector<int>&cut,int n){
 vector<vector<pair<int,int>>>ev(n);for(int m=0;m<(int)ct.size();m++)for(int t=cut[m];t<(int)ct[m].size();t++)ev[ct[m][t]].push_back({m,t});Spectrum s;
 for(auto&v:ev)for(int i=0;i<(int)v.size();i++)for(int j=0;j<i;j++){int d=abs(v[i].second-v[j].second);if(d>0&&d<167)(v[i].first==v[j].first?s.w:s.c)[d]++;}return s;
}
template<class T>void arr(ostream&f,const T&v){f<<"[";bool first=true;for(auto x:v){if(!first)f<<",";first=false;f<<x;}f<<"]";}
int main(int argc,char**argv){try{
 if(argc!=5)throw runtime_error("input output draws seed");Wake wake;double begin=awake();ifstream f(argv[1]);int n,m;f>>n>>m;if(n<2||n>83||m<1||m>9)throw runtime_error("header");vector<vector<int>>ct;vector<int>cut;vector<Euler>sam;
 for(int j=0;j<m;j++){int l,k;f>>l>>k;if(l<3||l>136||k<1||k>=l)throw runtime_error("geometry");cut.push_back(k-1);vector<int>x(l);for(int&v:x){f>>v;if(v<0||v>=n)throw runtime_error("label");}ct.push_back(x);sam.emplace_back(vector<int>(x.begin()+k-1,x.end()),n);}if(!f)throw runtime_error("packet");
 int B=stoi(argv[3]);if(B<1||B>50000)throw runtime_error("draws");mt19937_64 rng(stoull(argv[4]));vector<array<int,82>>score;auto observed=spectrum(ct,cut,n);auto scoreof=[](const Spectrum&s){array<int,82>x;for(int L=2;L<=83;L++)x[L-2]=s.w[L]+s.c[L]+s.w[2*L]+s.c[2*L];return x;};score.push_back(scoreof(observed));set<vector<int>>unique;long long changed=0,den=0;map<vector<int>,int>tinyhist;int total=0;for(auto&x:ct)total+=x.size();
 for(int b=0;b<B;b++){auto out=ct;vector<int>flat;for(int j=0;j<m;j++){auto z=sam[j].draw(rng);copy(z.begin(),z.end(),out[j].begin()+cut[j]);if(b<256)for(int t=cut[j]+1;t+1<(int)out[j].size();t++){changed+=out[j][t]!=ct[j][t];den++;}flat.insert(flat.end(),out[j].begin(),out[j].end());}if(b<256)unique.insert(flat);if(total<=20)tinyhist[flat]++;score.push_back(scoreof(spectrum(out,cut,n)));if(awake()-begin>1200)throw runtime_error("20min per packet bound");}
 array<double,82>mu{},sd{},z{};for(auto&v:score)for(int i=0;i<82;i++)mu[i]+=v[i];for(auto&x:mu)x/=score.size();for(auto&v:score)for(int i=0;i<82;i++)sd[i]+=(v[i]-mu[i])*(v[i]-mu[i]);for(auto&x:sd)x=sqrt(x/score.size());vector<double>mx;
 for(auto&v:score){double best=-1e100;for(int i=0;i<82;i++)best=max(best,sd[i]>0?(v[i]-mu[i])/sd[i]:0.);mx.push_back(best);}for(int i=0;i<82;i++)z[i]=sd[i]>0?(score[0][i]-mu[i])/sd[i]:0.;int ge=0;for(int i=1;i<=B;i++)ge+=mx[i]>=mx[0]-1e-12;int top=max_element(z.begin(),z.end())-z.begin()+2;
 ofstream o(argv[2]);o<<setprecision(12)<<"{\"draws\":"<<B<<",\"top_lag\":"<<top<<",\"max_z\":"<<mx[0]<<",\"tail_ge\":"<<ge<<",\"p_corrected\":"<<double(ge+1)/(B+1)<<",\"awake_seconds\":"<<awake()-begin<<",\"distinct_first\":"<<unique.size()<<",\"diversity_draws\":"<<min(B,256)<<",\"interior_hamming\":"<<(den?double(changed)/den:0)<<",\"within\":";arr(o,observed.w);o<<",\"cross\":";arr(o,observed.c);o<<",\"counts\":";arr(o,score[0]);o<<",\"pooled_mean\":";arr(o,mu);o<<",\"pooled_sd\":";arr(o,sd);o<<",\"z\":";arr(o,z);o<<",\"tiny_hist\":[";bool first=true;for(auto&[x,k]:tinyhist){if(!first)o<<",";first=false;o<<"[";arr(o,x);o<<","<<k<<"]";}o<<"]}\n";
 return 0;
 }catch(exception&e){cerr<<e.what()<<"\n";return 2;}}
