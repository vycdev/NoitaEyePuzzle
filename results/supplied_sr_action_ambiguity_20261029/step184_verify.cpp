#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83;
using P=array<int,N>;
int main(int argc,char**argv){bool delta=argc>1; int A,L;cin>>A>>L; P deck,S;for(int &v:deck)cin>>v;for(int &v:S)cin>>v;vector<int> r(A);for(int &v:r)cin>>v;vector<P> u(A);for(auto &p:u)for(int &v:p)cin>>v;vector<array<pair<int,int>,16>> factors(A);for(auto &v:factors)for(auto &q:v)cin>>q.first>>q.second;
 vector<vector<int>> w(9),original(9);for(auto &v:w){int n;cin>>n;v.resize(n);for(int &z:v)cin>>z;}for(auto &v:original){int n;cin>>n;v.resize(n);for(int &z:v)cin>>z;}
 struct Obs{int i,j,t,lag;};vector<Obs> obs;int pairid=0;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++,pairid++){int m=min(w[i].size(),w[j].size()),f=0;while(f<m&&w[i][f]==w[j][f])f++;for(int lag=1;lag<=32&&f+lag<m;lag++)obs.push_back({i,j,f+lag,lag});}
 int first27=0;for(auto o:obs){int idx=0;for(int i=0;i<o.i;i++)idx+=8-i;idx+=o.j-o.i-1;if(idx<27)first27++;}
 string target;for(auto o:obs)target+=char('0'+(original[o.i][o.t]==original[o.j][o.t]));
 cout<<"target "<<first27<<" "<<target<<"\n";
 set<P> seen;int legal=0,duplicates=0;for(int x=0;x<N;x++)for(int y=x+1;y<N;y++){
 P p=S;swap(p[x],p[y]);for(int z=1;z<16;z++)swap(p[factors[L][z].first],p[factors[L][z].second]);bool ok=true;for(int q:r)if(p[q]==r[L])ok=false;if(!ok)continue;legal++;if(!seen.insert(p).second){duplicates++;continue;}u[L]=p;
 vector<vector<int>> out(9);for(int i=0;i<9;i++){P d=deck;for(int a:w[i]){out[i].push_back(d[r[a]]);P next; if(!delta){for(int z=0;z<N;z++)next[z]=d[u[a][z]];}else{P inverse;for(int z=0;z<N;z++)inverse[u[a][z]]=z;for(int z=0;z<N;z++)next[inverse[z]]=d[z];}d=next;}}
 bool C=out==original;string bits;
 if(!delta){for(auto o:obs)bits+=char('0'+(out[o.i][o.t]==out[o.j][o.t]));}
 else { // Delta = D_i^-1 o D_j, independently tracked for each pair.
  for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){
   int m=min(w[i].size(),w[j].size()),f=0;while(f<m&&w[i][f]==w[j][f])f++;
   P d; iota(d.begin(),d.end(),0);vector<P> inv(A);for(int a=0;a<A;a++)for(int z=0;z<N;z++)inv[a][u[a][z]]=z;
   for(int t=0;t<m;t++){if(t>f&&t<=f+32)bits+=char('0'+(d[r[w[j][t]]]==r[w[i][t]]));P nd;for(int z=0;z<N;z++)nd[z]=inv[w[i][t]][d[u[w[j][t]][z]]];d=nd;}
  }
 }
 assert(bits.size()==target.size());bool tr=bits.substr(0,first27)==target.substr(0,first27);bool all=bits==target;
 cout<<x<<" "<<y<<" "<<tr<<" "<<all<<" "<<C<<" "<<(p==u[L] && p==([&](){P z=S;for(auto q:factors[L])swap(z[q.first],z[q.second]);return z;})())<<" "<<bits.substr(first27)<<"\n";
 }
 cerr<<"legal="<<legal<<" unique="<<seen.size()<<" duplicate="<<duplicates<<" obs="<<obs.size()<<" train="<<first27<<"\n";
}
