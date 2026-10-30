#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <functional>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using P=array<int,6>; using Words=vector<vector<int>>;
struct Edge{int b,i,d,j,l;};
struct Key{P d; array<P,3> u;};
int n,a,B,L,lf; Words c;vector<Edge> edges; vector<vector<P>> domains;
P identity(){P x{};iota(x.begin(),x.end(),0);return x;}
bool equalities(const Words&p){for(auto e:edges)for(int t=0;t<e.l;t++)if(p[e.b][e.i+t]!=p[e.d][e.j+t])return false;return true;}
string name(const Words&p){string s;for(auto &w:p){for(int x:w)s+=char('0'+x);s+='/';}return s;}
struct Result{uint64_t c0=0,ce=0,guards=0,visited=0;map<string,uint64_t> c0classes,ceclasses;string witness,witnessclass;};
// Independent inverse implementation uses positions of named cards and inverse action.
bool inverse(const Key&k,Words&out,uint64_t&guards){
 array<P,3> inv{};for(int x=0;x<a;x++)for(int j=0;j<n;j++)inv[x][k.u[x][j]]=j;
 out.assign(B,{});int spare=1; // fixed even readers
 for(int b=0;b<B;b++){P pos{};for(int j=0;j<n;j++)pos[k.d[j]]=j;int prev=-1;
  for(int t=0;t<L;t++){int g=-1;if(lf&&prev>=0){int x=pos[prev];if(x%2==0&&x<2*a){g=x;guards++;}}
   int found=-1;for(int h=0;h<a;h++){int site=2*h;if(site==g)site=spare;if(pos[c[b][t]]==site)found=h;}
   if(found<0)return false;int sum=0;for(int j=max(0,t-3);j<t;j++)sum+=out[b][j];int x=lf?(sum-found+a*4)%a:found;out[b].push_back(x);
   for(int card=0;card<n;card++)pos[card]=inv[x][pos[card]];prev=c[b][t];
  }
 }return true;
}
void serializeKey(const Key&k,string&dest){dest.clear();for(int j=0;j<n;j++)dest+=char('0'+k.d[j]);dest+=':';for(int x=0;x<a;x++){for(int j=0;j<n;j++)dest+=char('0'+k.u[x][j]);dest+='/';}}
Result backward(){Result r;Key k;function<void(int)> go=[&](int z){if(z<a){for(auto u:domains[z]){k.u[z]=u;go(z+1);}return;}P d=identity();do{k.d=d;r.visited++;Words p;uint64_t g=0;if(inverse(k,p,g)){r.c0++;r.guards+=g;r.c0classes[name(p)]++;if(equalities(p)){r.ce++;r.ceclasses[name(p)]++;if(r.witness.empty()){serializeKey(k,r.witness);r.witnessclass=name(p);}}}}while(next_permutation(d.begin(),d.begin()+n));};go(0);return r;}
// Separate forward state: site chart maps current positions to initial face IDs;
// initial face labels are constrained by a global injective map to observed c.
struct Forward{Key k;P bind;Words p;Result r;int factorial(int x){int f=1;for(int j=2;j<=x;j++)f*=j;return f;}
 void walk(int b,int t,P chart,int previous){
  if(b==B){int free=0;for(int j=0;j<n;j++)free+=bind[j]<0;int f=factorial(free);string s=name(p);r.c0+=f;r.c0classes[s]+=f;if(equalities(p)){r.ce+=f;r.ceclasses[s]+=f;}return;}
  if(t==L){walk(b+1,0,identity(),-1);return;}
  P eff=chart;if(lf&&previous>=0){int face=-1;for(int i=0;i<n;i++)if(bind[i]==previous)face=i;int site=-1;for(int i=0;i<n;i++)if(chart[i]==face)site=i;if(site>=0&&site%2==0&&site<2*a)swap(eff[site],eff[1]);}
  int sum=0;for(int j=max(0,t-3);j<t;j++)sum+=p[b][j];int ob=c[b][t];
  for(int x=0;x<a;x++){int h=lf?(sum-x+a*4)%a:x, id=eff[2*h], old=bind[id];if(old>=0&&old!=ob)continue;bool used=false;if(old<0)for(int j=0;j<n;j++)if(bind[j]==ob)used=true;if(used)continue;
   bind[id]=ob;p[b].push_back(x);P next{};for(int j=0;j<n;j++)next[j]=chart[k.u[x][j]];walk(b,t+1,next,ob);p[b].pop_back();bind[id]=old;
  }
 }
 Result run(){bind.fill(-1);p.assign(B,{});function<void(int)> go=[&](int z){if(z<a){for(auto u:domains[z]){k.u[z]=u;go(z+1);}return;}walk(0,0,identity(),-1);};go(0);return r;}
};
void printMap(const map<string,uint64_t>&m){cout<<'{';bool first=true;for(auto &v:m){if(!first)cout<<',';first=false;cout<<'"'<<v.first<<"\":"<<v.second;}cout<<'}';}
void printResult(const Result&r){cout<<"{\"C0\":"<<r.c0<<",\"CE\":"<<r.ce<<",\"guards\":"<<r.guards<<",\"visited\":"<<r.visited<<",\"witness\":\""<<r.witness<<"\",\"witnessclass\":\""<<r.witnessclass<<"\",\"classes0\":";printMap(r.c0classes);cout<<",\"classesE\":";printMap(r.ceclasses);cout<<'}';}
int main(){cin>>n>>a>>lf>>B>>L; c.assign(B,vector<int>(L));for(auto&w:c)for(auto&x:w)cin>>x;int ne;cin>>ne;for(int z=0;z<ne;z++){Edge e;cin>>e.b>>e.i>>e.d>>e.j>>e.l;edges.push_back(e);}domains.resize(a);bool independent=true;for(int x=0;x<a;x++)for(int y=0;y<a;y++)if((2*x+1)%n==2*y)independent=false;
 if(independent)for(int x=0;x<a;x++)for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){P t=identity();swap(t[i],t[j]);P u{};for(int q=0;q<n;q++)u[q]=(t[q]+1)%n;bool legal=true;for(int b=0;b<a;b++)if(u[2*b]==2*x)legal=false;if(legal)domains[x].push_back(u);}
 auto start=chrono::steady_clock::now();Result x=backward();double s1=chrono::duration<double>(chrono::steady_clock::now()-start).count();start=chrono::steady_clock::now();Result y=Forward().run();double s2=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 cout<<"{\"domains\":[";for(int i=0;i<a;i++){if(i)cout<<',';cout<<domains[i].size();}cout<<"],\"backward\":";printResult(x);cout<<",\"forward\":";printResult(y);cout<<",\"seconds\":["<<s1<<','<<s2<<"]}\n";
}
