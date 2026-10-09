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
#include <unordered_map>
#include <unordered_set>
using namespace std;
struct Term { int a,b,c; };
struct Feature { int kind; vector<Term> terms; };
using Mask=array<uint64_t,5>;
void mark(Mask& b,int m) {b[m/64]|=uint64_t(1)<<(m%64);}
bool marked(const Mask& b,int m) {return (b[m/64]>>(m%64))&1;}
struct Group { int level,xx,pair; vector<int> ids; vector<Mask> allowed; Mask paired{}; array<int,258> counts{}; };
struct VecHash {size_t operator()(const vector<int>& v) const {size_t h=0; for(int x:v) h=(h^size_t(x+513))*1099511628211ULL; return h;} };
int residue(int x,int m) {return (x%m+m)%m;}
vector<int> scaled_key(vector<int> v,int m,int tag) {
 int g=m; for(int x:v) g=gcd(g,x);
 m/=g; for(int& x:v) x/=g;
 vector<int> best=v;
 int pivot=-1; for(int j=0;j<(int)v.size();j++) if(gcd(v[j],m)==1) {pivot=j; break;}
 if(pivot>=0) {
  int u=1; while((u*v[pivot])%m!=1) u++;
  for(int& x:best) x=x*u%m;
 } else {
  for(int u=2;u<m;u++) if(gcd(u,m)==1) {
   auto trial=v; for(int& x:trial) x=x*u%m; if(trial<best) best=move(trial);
  }
 }
 best.insert(best.begin(),m); best.insert(best.begin(),tag); return best;
}
vector<int> modular_key(const Feature& f,int n,int m,const vector<bool>& fixed,bool integer_constant) {
 vector<int> moving; for(int i=0;i<n;i++) if(!fixed[i]) moving.push_back(i);
 if(moving.size()<2 || integer_constant) return {};
 if(f.kind==0 || m==2) {
  vector<int> coeff(n,0); int intercept=0;
  if(f.kind<2) {for(auto t:f.terms) coeff[t.a]+=t.c;}
  else {for(auto t:f.terms) {if(t.a>=0) coeff[t.a]+=t.c; coeff[t.b]+=t.c;}}
  for(int i=0;i<n;i++) if(fixed[i]) {intercept+=coeff[i]*i; coeff[i]=0;}
  int common=coeff[moving[0]], total=0;
  for(int i:moving) {coeff[i]-=common; total+=i;}
  intercept=residue(intercept+common*total,m);
  bool nonconstant=false;
  vector<int> v;
  for(int i:moving) {v.push_back(residue(coeff[i],m)); nonconstant|=v.back()!=0;}
  if(!nonconstant) return {};
  v.push_back(intercept); return scaled_key(v,m,0);
 }
 if(f.kind==1) {
  vector<int> c(n,0); int intercept=0;
  for(auto t:f.terms) {if(fixed[t.a]) intercept^=t.a; else c[t.a]^=1;}
  if(c[moving[0]]) for(int i:moving) {c[i]^=1; intercept^=i;}
  vector<int> key{1}; bool nonconstant=false;
  for(int i:moving) {key.push_back(c[i]); nonconstant|=c[i]!=0;}
  if(!nonconstant) return {};
  vector<int> targets; for(int i=0;i<128;i+=m) targets.push_back(i^intercept);
  sort(targets.begin(),targets.end()); key.push_back(2);
  key.insert(key.end(),targets.begin(),targets.end()); return key;
 }
 // Absolute expressions: exact modular edge coefficients plus fixed intercept.
 // No claim of a complete normal form for all nonlinear permutation identities.
 vector<int> coefficients, endpoints; int intercept=0;
 unordered_map<int,int> edge;
 for(auto t:f.terms) {
  int a=t.a<0?n:(fixed[t.a]?n+t.a:t.a), b=fixed[t.b]?n+t.b:t.b;
  if(a>b) swap(a,b);
  if(a>=n && b>=n) intercept+=t.c*abs(a-b);
  else edge[a*(2*n+1)+b]+=t.c;
 }
 vector<pair<int,int>> sorted(edge.begin(),edge.end()); sort(sorted.begin(),sorted.end());
 for(auto [ab,c]:sorted) if(residue(c,m)) {endpoints.push_back(ab); coefficients.push_back(residue(c,m));}
 if(coefficients.empty()) return {};
 coefficients.push_back(residue(intercept,m));
 auto values=scaled_key(coefficients,m,2);
 // Include immutable endpoint locations separately from the scaled coefficients.
 vector<int> key{2,(int)endpoints.size()}; key.insert(key.end(),endpoints.begin(),endpoints.end());
 key.insert(key.end(),values.begin(),values.end()); return key;
}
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
   g.ids=ids; g.allowed.resize(ids.size());
   maxn=max(maxn,(int)ids.size());
   for(int policy=0;policy<2;policy++) groups[policy].push_back(g);
  }
  if(!in) throw runtime_error("Malformed packet");
  for(int policy=0;policy<2;policy++) {
   vector<bool> fixed(n,false); if(policy) for(int x:markers) fixed[x]=true;
   for(int m=2;m<=257;m++) {
    unordered_map<vector<int>,int,VecHash> keys; vector<int> ids(nf,-1);
    for(int i=0;i<nf;i++) {
     auto key=modular_key(features[i],n,m,fixed,constants[policy][i]);
     if(key.empty()) continue;
     auto found=keys.emplace(move(key),(int)keys.size()); ids[i]=found.first->second;
    }
    for(auto& g:groups[policy]) {
     unordered_set<int> seen;
     for(int j=0;j<(int)g.ids.size();j++) {
      int id=ids[g.ids[j]];
      if(id>=0 && seen.insert(id).second) {mark(g.allowed[j],m); g.counts[m]++;}
     }
     if(ids[g.pair]>=0 && !seen.count(ids[g.pair])) mark(g.paired,m);
    }
   }
  }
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
   int f=g.level; if(g.ids.empty()) continue;
   if(!full && out[f*3]>=target && out[f*3+1]>=target && out[f*3+2]>=target) continue;
   array<int,258> count{};
   for(int j=0;j<(int)g.ids.size();j++)
     for(int m:divisors[abs(values[g.ids[j]])]) if(marked(g.allowed[j],m)) count[m]++;
   for(int m=2;m<=257;m++) {
    if(!count[m]) continue;
    int nn=g.counts[m];
    if(!full && out[f*3]>=target && (!prime[m] || out[f*3+1]>=target)
       && (m!=101 || out[f*3+2]>=target)) continue;
    double q=g.xx?(127/m+1)/128.0:1.0/m;
    double score=info(nn,count[m],m,g.xx);
    if(marked(g.paired,m) && values[g.pair]%m==0) score-=log(q);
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
