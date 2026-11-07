// Hard legal-key puzzle proposals. Exact whole-packet likelihood has zero mass
// on impossible paths. Prefix lengths are diagnostics only, never an objective.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
constexpr int N=83,A=27; const double BAD=-1e100;
struct Key{array<int,A> r;array<int,N> y;};
struct Eval{double ll;int prefix;vector<vector<int>> pt;};
vector<vector<int>> ct,crib;double lm[A][A],pii[A];
int md(int x){x%=83;return x<0?x+83:x;}
Eval eval(const Key&k){
 Eval e{0,0,{}};
 for(int j=0;j<(int)ct.size();j++){
  vector<int> pt;int a=k.y[ct[j][0]];
  if(a>=A || (crib[j][0]>=0&&a!=crib[j][0]))return {BAD,e.prefix,e.pt};
  e.ll+=log(pii[a]);pt.push_back(a);e.prefix++;
  for(int t=1;t<(int)ct[j].size();t++){
   int b=md(k.y[ct[j][t]]-k.y[ct[j][t-1]]-k.r[a]);
   if(b>=A || (crib[j][t]>=0&&b!=crib[j][t])){e.pt.push_back(pt);return {BAD,e.prefix,e.pt};}
   e.ll+=log(lm[a][b]);pt.push_back(b);e.prefix++;a=b;
  }
  e.pt.push_back(pt);
 }
 return e;
}
// Maximum weight one-to-one naming, Hungarian O(N^3).
array<int,N> hungarian(const vector<vector<double>>&w){
 vector<double>u(N+1),v(N+1);vector<int>p(N+1),way(N+1);
 for(int i=1;i<=N;i++){
  p[0]=i;int j0=0;vector<double>mn(N+1,1e100);vector<char>used(N+1);
  do{used[j0]=1;int i0=p[j0],j1=0;double d=1e100;
   for(int j=1;j<=N;j++)if(!used[j]){double cur=-w[i0-1][j-1]-u[i0]-v[j];if(cur<mn[j])mn[j]=cur,way[j]=j0;if(mn[j]<d)d=mn[j],j1=j;}
   for(int j=0;j<=N;j++)if(used[j])u[p[j]]+=d,v[j]-=d;else mn[j]-=d;j0=j1;
  }while(p[j0]);
  do{int j1=way[j0];p[j0]=p[j1];j0=j1;}while(j0);
 }
 array<int,N> y;for(int j=1;j<=N;j++)y[j-1]=p[j]-1;return y;
}
vector<vector<int>> red;vector<int>piv,freev;array<int,N>forced;bool crvalid(const Key&k){
 vector<int>x(k.r.begin(),k.r.end());x.insert(x.end(),k.y.begin(),k.y.end());
 for(auto&row:red){int sum=0;for(int i=0;i<110;i++)sum+=row[i]*x[i];if(md(sum)!=row[110])return false;}return true;
}
Key affine(Key k,mt19937_64&rng){
 if(freev.empty())return k;vector<int>x(k.r.begin(),k.r.end());x.insert(x.end(),k.y.begin(),k.y.end());int f=freev[rng()%freev.size()];x[f]=rng()%83;
 for(int q=0;q<(int)piv.size();q++){long z=red[q][110];for(int f:freev)z-=red[q][f]*x[f];x[piv[q]]=md(z);}
 for(int a=0;a<A;a++)if(x[a]<1||x[a]>56)return k;
 array<int,N>seen{};for(int g=0;g<N;g++)if(seen[x[27+g]]++)return k;
 copy(x.begin(),x.begin()+A,k.r.begin());copy(x.begin()+A,x.end(),k.y.begin());return k;
}
Key block(Key k,const Eval&e,int a,mt19937_64&rng,bool&conditional){
 // Deterministic hard posterior is a point mass only for a valid whole path.
 // At zero whole-packet mass use the supplied crib as a proposal-only point mass.
 auto text=e.pt;conditional=e.ll==BAD;if(conditional){text=crib;}
 Key best=k;double top=BAD;int bestpre=-1;
 for(int r=1;r<=56;r++){
  auto kr=k;kr.r[a]=r;vector<vector<double>>w(N,vector<double>(N));
  for(int g=0;g<N;g++)w[k.y[g]][g]=1e-6;
  for(int j=0;j<(int)text.size();j++){
   int y=0;for(int t=0;t<(int)text[j].size();t++){
    int b=text[j][t];if(b<0||b>=A)break;
    y=t?md(y+kr.r[text[j][t-1]]+b):b;w[y][ct[j][t]]+=1;
   }
  }
  for(int g=0;g<N;g++)if(forced[g]>=0)for(int y=0;y<N;y++)if(y!=forced[g])w[y][g]-=1000000;
  kr.y=hungarian(w);if(!crvalid(kr))continue;
  auto ev=eval(kr);if(ev.ll>top || (r==k.r[a]&&ev.ll==top)){best=kr;top=ev.ll;}
 }
 return best;
}
int main(int argc,char**argv){
 ifstream f(argv[1]);double seconds;uint64_t seed;int engine,ns,rank,nfree,true_start;f>>seconds>>seed>>engine>>ns>>true_start;int nb;f>>nb;
 for(int j=0;j<nb;j++){int n;f>>n;ct.emplace_back(n);crib.emplace_back(n);for(int &g:ct.back())f>>g;for(int &a:crib.back())f>>a;}
 for(double &x:pii)f>>x;for(auto &row:lm)for(double &x:row)f>>x;
 vector<Key>starts(ns);for(auto &k:starts){for(int&x:k.r)f>>x;for(int&x:k.y)f>>x;}
 for(int &x:forced)f>>x;f>>rank>>nfree;red.assign(rank,vector<int>(111));piv.resize(rank);freev.resize(nfree);for(auto&row:red)for(int&x:row)f>>x;for(int&x:piv)f>>x;for(int&x:freev)f>>x;
 mt19937_64 rng(seed);auto begin=chrono::steady_clock::now();double temps[4]={1,4,16,64};vector<Key>chains(4);vector<Eval>evs(4);Key best=starts[0];Eval be=eval(best);uint64_t moves=0,accepted=0,zero=0,positive=0,changed=0,blocks=0,conditional=0,exchanges=0;int maxprefix=be.prefix;
 for(int c=0;c<4;c++){chains[c]=starts[c%ns];evs[c]=eval(chains[c]);if(evs[c].ll>be.ll){best=chains[c];be=evs[c];}}
 while(chrono::duration<double>(chrono::steady_clock::now()-begin).count()<seconds){
  int c=engine==1?0:moves%4;auto k=chains[c];int kind=rng()%100;
  if(engine==1&&kind<35)k=affine(k,rng);
  else if(kind<48){int a=rng()%A;k.r[a]=1+rng()%56;}
  else if(kind<98){int g=rng()%N,h=rng()%N;if(forced[g]<0&&forced[h]<0)swap(k.y[g],k.y[h]);}
  else {bool cond=false;k=block(k,evs[c],rng()%A,rng,cond);blocks++;conditional+=cond;}
  moves++;bool differs=k.r!=chains[c].r||k.y!=chains[c].y;if(differs)changed++;
  Eval e=crvalid(k)?eval(k):Eval{BAD,0,{}};maxprefix=max(maxprefix,e.prefix);if(e.ll==BAD)zero++;else positive++;
  double temperature=engine==1?max(.2,10*(1-chrono::duration<double>(chrono::steady_clock::now()-begin).count()/seconds)):temps[c];
  bool accept=e.ll>=evs[c].ll||(e.ll>BAD&&log((rng()+1.0)/(double(UINT64_MAX)+1))<(e.ll-evs[c].ll)/temperature);
  if(accept){chains[c]=k;evs[c]=e;accepted++;}
  // Earliest maximum wins ties, avoiding a hidden prefix objective.
  if(e.ll>be.ll){best=k;be=e;}
  if(engine==2&&moves%64==0){int a=rng()%3,b=a+1;double d=(1/temps[a]-1/temps[b])*(evs[b].ll-evs[a].ll);if(d>=0||log((rng()+1.0)/(double(UINT64_MAX)+1))<d){swap(chains[a],chains[b]);swap(evs[a],evs[b]);exchanges++;}}
 }
 ofstream o(argv[2]);o.precision(17);o<<"{\"log_likelihood\":"<<(be.ll==BAD?"null":to_string(be.ll))<<",\"zero_mass\":"<<(be.ll==BAD?"true":"false")<<",\"moves\":"<<moves<<",\"changed\":"<<changed<<",\"accepted\":"<<accepted<<",\"zero_mass_evaluations\":"<<zero<<",\"positive_mass_evaluations\":"<<positive<<",\"max_prefix_diagnostic\":"<<maxprefix<<",\"blocks\":"<<blocks<<",\"crib_conditional_blocks\":"<<conditional<<",\"exchanges\":"<<exchanges<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<",\"r\":[";
 for(int a=0;a<A;a++)o<<(a?",":"")<<best.r[a];o<<"],\"y\":[";for(int g=0;g<N;g++)o<<(g?",":"")<<best.y[g];o<<"],\"plaintext\":[";for(int j=0;j<(int)be.pt.size();j++){o<<(j?",":"")<<"[";for(int t=0;t<(int)be.pt[j].size();t++)o<<(t?",":"")<<be.pt[j][t];o<<"]";}o<<"]}\n";
}
