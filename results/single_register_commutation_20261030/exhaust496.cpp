// Standalone tiny transducer census. No Stage-1 code, theorem predicates or imports.
// Every bank and every transition table in each declared cell is visited.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <vector>
using namespace std;
using Perm=vector<int>;
struct Counts {
 uint64_t banks=0,machines=0,covered=0,aliases=0,guaranteed=0,nonabelian=0;
 uint64_t connected=0,connected_nonabelian=0,merging=0,bounded_disagreements=0;
 map<int,uint64_t> orders,noncommuting;
 vector<int> firstL,firstT,firstSC_L,firstSC_T;
};
int n,m,a; vector<int>L,T; vector<vector<int>>banks,allowed; Counts C;
Perm compose(const Perm&p,const Perm&q){Perm z(m);for(int i=0;i<m;i++)z[i]=p[q[i]];return z;}
bool covered(){
 for(int s=0;s<n;s++){
  int states=1<<s, labels=0,old=-1;
  while(states!=old){old=states;for(int t=0;t<n;t++)if(states>>t&1)for(int x=0;x<a;x++){
   labels|=1<<L[t*a+x];states|=1<<T[t*a+x];}}
  if(labels!=(1<<m)-1)return false;
 }
 return true;
}
bool strong(){int z=1,old=-1;while(z!=old){old=z;for(int s=0;s<n;s++)if(z>>s&1)for(int x=0;x<a;x++)z|=1<<T[s*a+x];}return z==(1<<n)-1;}
// Explore synchronized continuation-pair graph directly, constructing the one
// full output injection forced by ALL branches. The second routine caps depth.
bool related(int s,int t,Perm &p,int depth=-1){
 p.assign(m,-1);vector<int>inv(m,-1),dist(n*n,-1),q{s*n+t};dist[s*n+t]=0;
 for(size_t j=0;j<q.size();j++){
  int u=q[j]/n,v=q[j]%n;
  if(depth>=0&&dist[q[j]]>=depth)continue;
  for(int x=0;x<a;x++){
   int c=L[u*a+x],d=L[v*a+x];
   if((p[c]>=0&&p[c]!=d)||(inv[d]>=0&&inv[d]!=c))return false;
   p[c]=d;inv[d]=c;int z=T[u*a+x]*n+T[v*a+x];
   if(dist[z]<0){dist[z]=dist[q[j]]+1;q.push_back(z);}
  }
 }
 return true;
}
void inspect(){
 C.machines++;if(!covered())return;C.covered++;
 vector<Perm>maps; bool alias=false;
 for(int s=0;s<n;s++)for(int t=0;t<n;t++){
  Perm p,b;bool ok=related(s,t,p),shortok=related(s,t,b,10);
  if(ok!=shortok)C.bounded_disagreements++;
  if(!ok)return;
  if(find(p.begin(),p.end(),-1)!=p.end()){cerr<<"coverage inconsistency\n";exit(3);}
  Perm id(m);iota(id.begin(),id.end(),0);if(s!=t&&p==id)alias=true;
  maps.push_back(p);
 }
 if(alias){C.aliases++;return;}
 C.guaranteed++;
 bool merge=false;for(int x=0;x<a;x++){set<int>image;for(int s=0;s<n;s++)image.insert(T[s*a+x]);if((int)image.size()!=n)merge=true;}
 C.merging+=merge;
 set<Perm>actual(maps.begin(),maps.end()),group;Perm id(m);iota(id.begin(),id.end(),0);group.insert(id);vector<Perm>q{id};
 for(size_t j=0;j<q.size();j++)for(const auto &p:actual){auto z=compose(q[j],p);if(group.insert(z).second)q.push_back(z);}
 int nc=0;vector<Perm>v(actual.begin(),actual.end());for(size_t i=0;i<v.size();i++)for(size_t j=i+1;j<v.size();j++)nc+=compose(v[i],v[j])!=compose(v[j],v[i]);
 C.orders[group.size()]++;C.noncommuting[nc]++;
 bool sc=strong();C.connected+=sc;
 if(nc){C.nonabelian++;C.connected_nonabelian+=sc;
  if(C.firstL.empty()){C.firstL=L;C.firstT=T;}
  if(sc&&C.firstSC_L.empty()){C.firstSC_L=L;C.firstSC_T=T;}
 }
}
void transitions(int i){if(i==n*a){inspect();return;}for(int t:allowed[i]){T[i]=t;transitions(i+1);}}
void rows(int i){
 if(i<n){for(const auto&r:banks){copy(r.begin(),r.end(),L.begin()+i*a);rows(i+1);}return;}
 C.banks++;allowed.assign(n*a,{});
 for(int s=0;s<n;s++)for(int x=0;x<a;x++){
  int c=L[s*a+x];for(int t=0;t<n;t++){bool ok=true;for(int z=0;z<a;z++)if(L[t*a+z]==c)ok=false;if(ok)allowed[s*a+x].push_back(t);}
  if(allowed[s*a+x].empty())return;
 }
 transitions(0);
}
template<class V>void arr(const V&v){cout<<'[';bool first=true;for(auto x:v){if(!first)cout<<',';first=false;cout<<x;}cout<<']';}
void hist(const map<int,uint64_t>&v){cout<<'{';bool first=true;for(auto [k,x]:v){if(!first)cout<<',';first=false;cout<<'"'<<k<<"\":"<<x;}cout<<'}';}
void observable_rows(int x,const vector<Perm>&ders){
 if(x==a){C.banks++;inspect();return;}
 for(const auto&p:ders){bool ok=true;for(int s=0;s<n;s++)for(int z=0;z<x;z++)if(L[s*a+z]==p[s])ok=false;if(!ok)continue;
  for(int s=0;s<n;s++)L[s*a+x]=T[s*a+x]=p[s];observable_rows(x+1,ders);}
}
int main(int argc,char**argv){
 if(argc!=4)return 2;bool obs=string(argv[1])=="observable";
 n=stoi(argv[obs?2:1]);m=obs?n:stoi(argv[2]);a=stoi(argv[3]);if(n>6||m>6||a>3||a>m)return 2;
 L.resize(n*a);T.resize(n*a);vector<int>p(m);iota(p.begin(),p.end(),0);set<vector<int>>unique;
 if(obs){vector<Perm>ders;do{bool ok=true;for(int i=0;i<n;i++)if(p[i]==i)ok=false;if(ok)ders.push_back(p);}while(next_permutation(p.begin(),p.end()));observable_rows(0,ders);}
 else{do{unique.insert(vector<int>(p.begin(),p.begin()+a));}while(next_permutation(p.begin(),p.end()));banks.assign(unique.begin(),unique.end());rows(0);}
 cout<<"{\"states\":"<<n<<",\"outputs\":"<<m<<",\"inputs\":"<<a;
 #define F(k) cout<<",\"" #k "\":"<<C.k
 F(banks);F(machines);F(covered);F(aliases);F(guaranteed);F(nonabelian);F(connected);F(connected_nonabelian);F(merging);F(bounded_disagreements);
 cout<<",\"group_orders\":";hist(C.orders);cout<<",\"actual_noncommuting_pairs\":";hist(C.noncommuting);
 cout<<",\"first_nonabelian_bank\":";arr(C.firstL);cout<<",\"first_nonabelian_transition\":";arr(C.firstT);
 cout<<",\"first_connected_nonabelian_bank\":";arr(C.firstSC_L);cout<<",\"first_connected_nonabelian_transition\":";arr(C.firstSC_T);cout<<"}\n";
}
