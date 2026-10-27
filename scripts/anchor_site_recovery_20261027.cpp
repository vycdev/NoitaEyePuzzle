// Synthetic known-plaintext physical recovery. Capped heuristic failure is UNKNOWN.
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
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
double awake(){
#ifdef _WIN32
 ULONGLONG t; if(!QueryUnbiasedInterruptTime(&t))throw runtime_error("clock");return t/1e7;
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
int mod(int x){x%=83;return x<0?x+83:x;}
struct Body{vector<int> p,c;};
struct Key{vector<int> r,z;};
struct Solver{
 int A,total=0;vector<Body> bodies;mt19937_64 rng;double until;long long evals=0;
 vector<array<int,83>> votes;
 struct Edge{int a,b,d;};vector<Edge> edges;
 void edgeset(){for(auto&b:bodies){int last[83],prev[83];fill(last,last+83,-1);
  for(int t=0;t<(int)b.p.size();t++){int c=b.c[t],a=b.p[t];if(last[c]>=0)edges.push_back({prev[c],a,mod(t-last[c]-1)});last[c]=t;prev[c]=a;}
 }}
 int gaps(const Key&k){int s=0;for(auto&e:edges)s+=mod(k.r[e.b]-k.z[e.a])==e.d;return s;}
 Key coordinates(int trial){
  Key k{vector<int>(A),vector<int>(A)};for(int&a:k.r)a=rng()%83;for(int&a:k.z)a=rng()%83;
  vector<int>degree(A);for(auto&e:edges)degree[e.a]++;
  vector<int>order(A);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return degree[a]>degree[b];});
  int ref=order[trial%min(12,A)];k.z[ref]=0;
  for(int b=0;b<A;b++){int h[83]={};for(auto&e:edges)if(e.a==ref&&e.b==b)h[e.d]++;
   int best=*max_element(h,h+83);vector<int>t;for(int v=0;v<83;v++)if(h[v]==best)t.push_back(v);k.r[b]=t[rng()%t.size()];}
  for(int iter=0;iter<30;iter++){
   bool changed=false;shuffle(order.begin(),order.end(),rng);
   for(int a:order)if(a!=ref){int h[83]={};for(auto&e:edges)if(e.a==a)h[mod(k.r[e.b]-e.d)]++;
    int best=*max_element(h,h+83);vector<int>t;for(int v=0;v<83;v++)if(h[v]==best)t.push_back(v);int v=t[rng()%t.size()];changed|=v!=k.z[a];k.z[a]=v;}
   for(int b:order){int h[83]={};for(auto&e:edges)if(e.b==b)h[mod(k.z[e.a]+e.d)]++;
    int best=*max_element(h,h+83);vector<int>t;for(int v=0;v<83;v++)if(h[v]==best)t.push_back(v);int v=t[rng()%t.size()];changed|=v!=k.r[b];k.r[b]=v;}
   if(!changed)break;
  }return k;
 }
 Key makelegal(Key k){
  vector<int>degree(A),order(A);for(auto&e:edges)degree[e.b]++;iota(order.begin(),order.end(),0);
  sort(order.begin(),order.end(),[&](int a,int b){return degree[a]>degree[b];});
  vector<int>r(A,-1);for(int a:order){int best=-1,bs=-1000000;
   for(int v=0;v<83;v++){bool legal=true;for(int q:r)if(q>=0&&(q==v||q==mod(v+1)||q==mod(v-1)))legal=false;if(!legal)continue;
    int s=0;for(auto&e:edges)if(e.b==a)s+=mod(v-k.z[e.a])==e.d;int tie=-min(mod(v-k.r[a]),mod(k.r[a]-v));s=s*100+tie;
    if(s>bs){bs=s;best=v;}}
   if(best<0)throw runtime_error("bank packing");r[a]=best;
  }k.r=r;getvotes(k);
  for(int a=0;a<A;a++){int best=-1;for(int z=0;z<83;z++)if(legalz(k,a,z)&&(best<0||votes[a][z]>votes[a][best]))best=z;k.z[a]=best;}
  return k;
 }
 Key unknowninitial(){
  edgeset();Key best;int bs=-1;int gapbest=-1;
  for(int t=0;t<1000&&awake()<until;t++){
   Key q=coordinates(t);int gs=gaps(q);gapbest=max(gapbest,gs);q=makelegal(q);int s=score(q);
   if(s>bs){bs=s;best=q;cerr<<"coord best "<<bs<<" gaps "<<gs<<'/'<<edges.size()<<" trial "<<t<<'\n';}
  }return best;
 }
 int score(const Key&k,vector<int>*phi=nullptr){
  ++evals;int cnt[83][83]={},row[83]={},col[83]={},s=0;
  for(auto&b:bodies){int d[83];iota(d,d+83,0);
   for(int t=0;t<(int)b.p.size();t++){
    int a=b.p[t],c=b.c[t],x=mod(k.r[a]-t),q=d[x],v=++cnt[q][c];
    if(v>row[q]){s+=v-row[q];row[q]=v;}if(v>col[c]){s+=v-col[c];col[c]=v;}
    swap(d[x],d[mod(k.z[a]-t-1)]);
   }
  }
  if(phi){phi->assign(83,-1);bool used[83]={};
   for(int c=0;c<83;c++)for(int q=0;q<83;q++)if(cnt[q][c]){
    if((*phi)[c]>=0&&(*phi)[c]!=q)throw runtime_error("nonunique column");
    if(used[q])throw runtime_error("nonunique row");(*phi)[c]=q;used[q]=true;
   }
   for(int c=0;c<83;c++)if((*phi)[c]<0)for(int q=0;q<83;q++)if(!used[q]){(*phi)[c]=q;used[q]=true;break;}
  }return s;
 }
 bool legalz(const Key&k,int a,int z){return z!=mod(k.r[a]+1)&&find(k.r.begin(),k.r.end(),z)==k.r.end();}
 bool legalr(const Key&k,int a,int r){
  for(int b=0;b<A;b++)if(b!=a&&(k.r[b]==r||k.r[b]==mod(r+1)||k.r[b]==mod(r-1)))return false;
  for(int b=0;b<A;b++)if(k.z[b]==r)return false;
  return k.z[a]!=mod(r+1);
 }
 void getvotes(const Key&k){
  votes.assign(A,{});
  for(auto&b:bodies){int last[83],prev[83];fill(last,last+83,-1);
   for(int t=0;t<(int)b.p.size();t++){int c=b.c[t],a=b.p[t];
    if(last[c]>=0){int u=prev[c],z=mod(k.r[a]-(t-last[c]-1));if(legalz(k,u,z))votes[u][z]++;}
    last[c]=t;prev[c]=a;
   }
  }
 }
 Key initial(vector<int>r){Key k{r,vector<int>(A)};getvotes(k);
  for(int a=0;a<A;a++){int best=-1;for(int z=0;z<83;z++)if(legalz(k,a,z)&&(best<0||votes[a][z]>votes[a][best]))best=z;k.z[a]=best;}return k;
 }
 pair<Key,int> solve(Key start,bool unknown){
  Key best=start;int bs=score(best),target=total*2;int restart=0;
  while(bs<target&&awake()<until){
   Key k=best;int s=bs;
   if(restart++){
    if(unknown){
     int changes=1+rng()%4;
     for(int i=0;i<changes;i++){
      int a=rng()%A,r=rng()%83;bool ok=true;
      for(int b=0;b<A;b++)if(b!=a&&(k.r[b]==r||k.r[b]==mod(r+1)||k.r[b]==mod(r-1)))ok=false;
      if(!ok)continue;k.r[a]=r;
      // Moving the bank may invalidate destinations; repair them together.
      getvotes(k);
      for(int b=0;b<A;b++)if(!legalz(k,b,k.z[b])){
       int zbest=-1;for(int z=0;z<83;z++)if(legalz(k,b,z)&&(zbest<0||votes[b][z]>votes[b][zbest]))zbest=z;k.z[b]=zbest;
      }
     }
    }
    int changes=1+rng()%max(1,A/3);
    for(int i=0;i<changes;i++){int a=rng()%A,z=rng()%83;if(legalz(k,a,z))k.z[a]=z;}
    s=score(k);
   }
   bool improved=true;int sweeps=0;
   while(improved&&awake()<until&&s<target){
    improved=false;vector<int> order(A);iota(order.begin(),order.end(),0);shuffle(order.begin(),order.end(),rng);
    for(int a:order){int old=k.z[a],winner=old,ms=s;
     for(int z=0;z<83;z++)if(z!=old&&legalz(k,a,z)){k.z[a]=z;int v=score(k);if(v>ms){winner=z;ms=v;}}
     k.z[a]=winner;if(ms>s){s=ms;improved=true;}
     if(s==target||awake()>=until)break;
    }
    if(unknown&&s<target)for(int a:order){int old=k.r[a],winner=old,ms=s;
     for(int r=0;r<83;r++)if(r!=old&&legalr(k,a,r)){k.r[a]=r;int v=score(k);if(v>ms){winner=r;ms=v;}}
     k.r[a]=winner;if(ms>s){s=ms;improved=true;}
    }
    if(unknown&&s<target)for(int a:order)for(int b=0;b<a;b++){
     swap(k.r[a],k.r[b]);if(legalz(k,a,k.z[a])&&legalz(k,b,k.z[b])){int v=score(k);if(v>s){s=v;improved=true;continue;}}swap(k.r[a],k.r[b]);
    }
    ++sweeps;
   }
   if(s>bs){bs=s;best=k;cerr<<"best "<<bs<<"/"<<target<<" evals "<<evals<<"\n";}
  }
  return {best,bs};
 }
};
template<class T>void arr(ostream&o,const vector<T>&v){o<<'[';for(size_t i=0;i<v.size();i++){if(i)o<<',';o<<v[i];}o<<']';}
int main(int argc,char**argv){try{
 if(argc<5)throw runtime_error("input output seconds seed [unknown]");Wake wake;
 ifstream in(argv[1]);ofstream out(argv[2]);Solver s;s.rng.seed(stoull(argv[4]));int M;in>>s.A>>M;
 vector<int>reads(s.A);for(int&a:reads)in>>a;
 for(int j=0;j<M;j++){int L;in>>L;Body b;b.p.resize(L);b.c.resize(L);for(int&a:b.p)in>>a;for(int&c:b.c)in>>c;s.total+=L;s.bodies.push_back(b);}
 double t=awake();s.until=t+stod(argv[3]);Key k;
 if(argc>5){double end=s.until;s.until=min(end,t+5);k=s.unknowninitial();s.until=end;}else k=s.initial(reads);int initial=s.score(k);
 auto [best,score]=s.solve(k,argc>5);vector<int>phi;if(score==s.total*2)s.score(best,&phi);
 out<<setprecision(12)<<"{\"status\":\""<<(score==s.total*2?"SAT":"UNKNOWN")<<"\",\"initial_score\":"<<initial<<",\"score\":"<<score<<",\"target\":"<<s.total*2<<",\"seconds\":"<<awake()-t<<",\"evaluations\":"<<s.evals<<",\"read\":";arr(out,best.r);out<<",\"dest\":";arr(out,best.z);out<<",\"phi\":";arr(out,phi);out<<"}\n";
 }catch(exception&e){cerr<<e.what()<<'\n';return 1;}}
