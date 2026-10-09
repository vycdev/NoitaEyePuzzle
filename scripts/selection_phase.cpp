// Frozen randomization maximum for selection_phase.py packets. C++17, stdlib.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
struct Term { int a,b,c; };
struct Feature { int kind; vector<Term> terms; };
struct Group { int level,xx,pair; vector<int> ids; bool paired; };
struct Engine {
 int n, maxn=0, limit=127;
 vector<Feature> features;
 array<vector<Group>,2> groups;
 vector<int> markers;
 vector<vector<int>> divisors;
 array<bool,258> prime{};
 vector<double> cache;
 double target;
 Engine(const string& path) {
  ifstream in(path); if(!in) throw runtime_error("No packet");
  int nf,ng; in>>n>>nf>>ng; features.resize(nf);
  for(auto& f:features) {
   int nt; in>>f.kind>>nt; int bound=0;
   for(int j=0;j<nt;j++) {
    Term t{}; if(f.kind==2) in>>t.a>>t.b>>t.c;
    else {in>>t.a>>t.c; t.b=0;}
    f.terms.push_back(t); bound+=(n-1)*abs(t.c);
   }
   limit=max(limit,bound);
  }
  array<vector<int>,2> constants;
  for(auto& v:constants) { v.resize(nf); for(int& x:v) in>>x; }
  int nm; in>>nm; markers.resize(nm); for(int& x:markers) in>>x;
  for(int i=0;i<ng;i++) {
   Group g{}; int ni; in>>g.level>>g.xx>>g.pair>>ni;
   vector<int> ids(ni); for(int& x:ids) in>>x;
   for(int policy=0;policy<2;policy++) {
    Group h=g;
    for(int x:ids) if(!constants[policy][x]) h.ids.push_back(x);
    h.paired=!constants[policy][g.pair] &&
      find(h.ids.begin(),h.ids.end(),g.pair)==h.ids.end();
    maxn=max(maxn,(int)h.ids.size()); groups[policy].push_back(move(h));
   }
  }
  if(!in) throw runtime_error("Malformed packet");
  divisors.resize(limit+1);
  for(int m=2;m<=257;m++) {
   prime[m]=true; for(int d=2;d*d<=m;d++) if(m%d==0) prime[m]=false;
   for(int v=0;v<=limit;v+=m) divisors[v].push_back(m);
  }
  cache.assign(2*(maxn+1)*258*(maxn+1),-1.0);
  target=information(9,3,1.0/101)+log(101.0);
 }
 static double information(int n,int k,double q) {
  if(k==0) return 0;
  // Sum the upper tail in log space; no underflow at large k/small q.
  double logterm=lgamma(n+1.0)-lgamma(k+1.0)-lgamma(n-k+1.0)
     +k*log(q)+(n-k)*log1p(-q), peak=logterm, sum=1;
  for(int j=k;j<n;j++) {
   logterm+=log(double(n-j)/(j+1))+log(q)-log1p(-q);
   if(logterm>peak) {sum=sum*exp(peak-logterm)+1; peak=logterm;}
   else sum+=exp(logterm-peak);
  }
  return max(0.0,-peak-log(sum));
 }
 double info(int nn,int k,int m,int xx) {
  size_t ix=(((size_t)xx*(maxn+1)+nn)*258+m)*(maxn+1)+k;
  if(cache[ix]<0) cache[ix]=information(nn,k,xx?(127/m+1)/128.0:1.0/m);
  return cache[ix];
 }
 array<double,9> evaluate(const vector<int>& p,int policy,bool full) {
  vector<int> values; values.reserve(features.size());
  for(const auto& f:features) {
   int v=0;
   for(const auto& t:f.terms) {
    if(f.kind==0) v+=p[t.a]*t.c;
    else if(f.kind==1) v^=p[t.a];
    else v+=t.c*abs((t.a<0?0:p[t.a])-p[t.b]);
   }
   if(abs(v)>limit) throw runtime_error("Bound error");
   values.push_back(v);
  }
  array<double,9> out{};
  for(const auto& g:groups[policy]) {
   int f=g.level, nn=g.ids.size(); if(!nn) continue;
   if(!full && out[f*3]>=target && out[f*3+1]>=target && out[f*3+2]>=target) continue;
   array<int,258> count{};
   for(int id:g.ids) for(int m:divisors[abs(values[id])]) count[m]++;
   for(int m=2;m<=257;m++) {
    if(!count[m]) continue;
    if(!full && out[f*3]>=target && (!prime[m] || out[f*3+1]>=target)
       && (m!=101 || out[f*3+2]>=target)) continue;
    double q=g.xx?(127/m+1)/128.0:1.0/m;
    double score=info(nn,count[m],m,g.xx);
    if(g.paired && values[g.pair]%m==0) score-=log(q);
    for(int a=f;a<3;a++) {
     out[a*3]=max(out[a*3],score);
     if(prime[m]) out[a*3+1]=max(out[a*3+1],score);
     if(m==101) out[a*3+2]=max(out[a*3+2],score);
    }
   }
  }
  return out;
 }
};
uint64_t bounded(mt19937_64& rng,uint64_t b) {
 uint64_t threshold=-b%b, r; do {r=rng();} while(r<threshold); return r%b;
}
template<typename T> void array_json(const T& values) {
 cout<<'['; bool first=true; for(auto v:values) {if(!first) cout<<','; first=false; cout<<v;} cout<<']';
}
int main(int argc,char** argv) {
 try {
  if(argc<3) throw runtime_error("packet and mode required");
  Engine e(argv[1]); cout<<setprecision(17);
  vector<int> identity(e.n); iota(identity.begin(),identity.end(),0);
  if(string(argv[2])=="enumerate") {
   if(e.n>7) throw runtime_error("Enumeration only for tiny controls");
   for(int policy=0;policy<2;policy++) {
    auto p=identity;
    do {
     bool allowed=true; if(policy) for(int x:e.markers) if(p[x]!=x) allowed=false;
     if(!allowed) continue;
     auto out=e.evaluate(p,policy,true);
     for(double v:out) cout<<v<<' '; cout<<'\n';
    } while(next_permutation(p.begin(),p.end()));
   }
   return 0;
  }
  if(string(argv[2])!="run") throw runtime_error("Unknown mode");
  auto start=chrono::steady_clock::now();
  array<array<double,9>,2> observed;
  array<array<int,9>,2> hits{}; array<int,2> completed{};
  for(int policy=0;policy<2;policy++) observed[policy]=e.evaluate(identity,policy,true);
  bool capped=false;
  for(int policy=0;policy<2;policy++) {
   mt19937_64 rng(20261009101ULL+policy);
   vector<int> movable;
   for(int i=0;i<e.n;i++) if(!policy || find(e.markers.begin(),e.markers.end(),i)==e.markers.end()) movable.push_back(i);
   for(int trial=0;trial<20000;trial++) {
    if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>1800) {capped=true; break;}
    auto shuffled=movable;
    for(size_t j=shuffled.size();j>1;j--) swap(shuffled[j-1],shuffled[bounded(rng,j)]);
    auto p=identity; for(size_t j=0;j<movable.size();j++) p[movable[j]]=shuffled[j];
    auto out=e.evaluate(p,policy,false);
    for(int j=0;j<9;j++) if(out[j]+1e-12>=e.target) hits[policy][j]++;
    completed[policy]++;
    if((trial+1)%1000==0) cerr<<"policy "<<policy<<": "<<trial+1<<"/20000\n";
   }
   if(capped) break;
  }
  cout<<"{\"complete\":"<<(capped?"false":"true")<<",\"target_score\":"<<e.target
      <<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()
      <<",\"completed\":"; array_json(completed);
  cout<<",\"observed_maxima\":["; array_json(observed[0]); cout<<','; array_json(observed[1]);
  cout<<"],\"hits\":["; array_json(hits[0]); cout<<','; array_json(hits[1]); cout<<"]}\n";
 } catch(const exception& ex) {cerr<<ex.what()<<'\n'; return 1;}
}
