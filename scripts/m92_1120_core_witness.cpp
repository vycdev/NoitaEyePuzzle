// Constructive coordinate witnesses for Noita puzzle core deletions.
// Bounded search supplies SAT witnesses only. Absence never proves UNSAT.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 double cap=atof(argv[1]);uint64_t rng=strtoull(argv[2],nullptr,10),maxSteps=argc>3?strtoull(argv[3],nullptr,10):~uint64_t(0);
 auto random=[&](){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return rng;};
 int n,a,B;cin>>n>>a>>B;vector<bool>D(n);for(int i=0;i<a;i++){int d;cin>>d;D[d]=true;}
 vector<vector<int>>inv(B,vector<int>(n));for(auto&r:inv)for(int x=0;x<n;x++){int y;cin>>y;r[y]=x;}
 int F;cin>>F;vector<array<int,4>>fs(F);vector<vector<int>>inc(n+1);bool hasq=false;
 for(int i=0;i<F;i++){for(int&x:fs[i])cin>>x;inc[fs[i][0]].push_back(i);if(fs[i][1]!=fs[i][0])inc[fs[i][1]].push_back(i);hasq|=fs[i][0]==n||fs[i][1]==n;}
 vector<int>pos(n+1);iota(pos.begin(),pos.begin()+n,0);pos[n]=0;int h=0;if(cin>>h){if(h==n+1)for(int&x:pos)cin>>x;}
 auto allowed=[&](int i){auto f=fs[i];int u=f[0]==n?pos[n]:inv[f[2]][pos[f[0]]],v=inv[f[3]][pos[f[1]]];return (bool)D[(v-u+n)%n];};
 auto energy=[&](){int e=0;for(int i=0;i<F;i++)e+=!allowed(i);return e;};
 vector<vector<int>>witness(F);vector<int>best=pos;int E=energy(),bestE=E;bool sat=false;uint64_t steps=0;
 auto remember=[&](){if(E<bestE){bestE=E;best=pos;}if(E==0){sat=true;bestE=0;best=pos;}if(E==1){for(int i=0;i<F;i++)if(!allowed(i)){if(witness[i].empty())witness[i]=pos;break;}}};
 auto start=chrono::steady_clock::now();remember();
 if(n<=8){
  iota(pos.begin(),pos.begin()+n,0);do{for(int q=0;q<(hasq?n:1);q++){pos[n]=q;E=energy();steps++;remember();if(sat)break;}if(sat)break;}while(next_permutation(pos.begin(),pos.begin()+n));
 }else{
  vector<int>marks(F);int epoch=0;double T=3.;
  while(!sat&&steps<maxSteps){
   if((steps&4095)==0&&chrono::duration<double>(chrono::steady_clock::now()-start).count()>=cap)break;
   if(steps&&steps%200000==0){
    if(random()%4){pos=best;for(int k=0;k<10;k++){int u=random()%n,v=random()%n;swap(pos[u],pos[v]);}}
    else{for(int i=n-1;i>0;i--)swap(pos[i],pos[random()%(i+1)]);if(hasq)pos[n]=random()%n;}
    E=energy();remember();
   }
   if((steps&1023)==0)T=3.*pow(.006,double(steps%200000)/200000.);
   int u=random()%(n+(hasq?1:0)),v=random()%n;
   if(E&&random()%5){int k=random()%max(1,F);for(int j=0;j<F;j++){int f=(k+j)%F;if(!allowed(f)){u=fs[f][random()%2];break;}}}
   if(u==v){steps++;continue;}
   vector<int>affected;epoch++;
   for(int k:inc[u])if(marks[k]!=epoch){marks[k]=epoch;affected.push_back(k);}
   if(u!=n)for(int k:inc[v])if(marks[k]!=epoch){marks[k]=epoch;affected.push_back(k);}
   int before=0;for(int k:affected)before+=!allowed(k);int oldq=pos[n];if(u==n)pos[n]=v;else swap(pos[u],pos[v]);
   int after=0;for(int k:affected)after+=!allowed(k);int delta=after-before;
   bool accept=delta<=0||double(random()>>11)*(1./9007199254740992.)<exp(-delta/T);
   if(accept){E+=delta;remember();}else{if(u==n)pos[n]=oldq;else swap(pos[u],pos[v]);}steps++;
  }
 }
 cout<<"{\"status\":\""<<(sat?"SAT":n<=8?"UNSAT":"UNKNOWN")<<"\",\"best_energy\":"<<bestE<<",\"proposals\":"<<steps<<",\"best_assignment\":[";
 for(int i=0;i<n+(hasq?1:0);i++){if(i)cout<<',';cout<<'['<<i<<','<<best[i]<<']';}cout<<"],\"deletion_witnesses\":[";bool first=true;
 for(int k=0;k<F;k++)if(!witness[k].empty()){if(!first)cout<<',';first=false;cout<<"{\"deleted_index\":"<<k<<",\"assignment\":[";for(int i=0;i<n+(hasq?1:0);i++){if(i)cout<<',';cout<<'['<<i<<','<<witness[k][i]<<']';}cout<<"]}";}cout<<"]}\n";
}
