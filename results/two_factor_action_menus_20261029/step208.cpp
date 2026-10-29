#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using P=array<int,83>; using Pair=pair<int,int>;
int main(){
 int n,a; cin>>n>>a; P base,deck; for(int&i:deck)cin>>i; for(int&i:base)cin>>i;
 vector<int> read(n); for(int&i:read)cin>>i;
 vector<P> act(n); for(auto &p:act)for(int&i:p)cin>>i;
 vector<vector<Pair>> factors(n,vector<Pair>(16)); for(auto &f:factors)for(auto &p:f)cin>>p.first>>p.second;
 vector<vector<int>> pt(9),original(9);for(auto &v:pt){int l;cin>>l;v.resize(l);for(int &x:v)cin>>x;} for(auto &v:original){int l;cin>>l;v.resize(l);for(int &x:v)cin>>x;} if(!cin)return 10;
 auto norm=[](Pair p){if(p.first>p.second)swap(p.first,p.second);return p;};
 auto make=[&](Pair p,Pair q){P u=base;for(int j=0;j<16;j++){auto [x,y]=j==0?p:j==1?q:factors[a][j];swap(u[x],u[y]);}return u;};
 auto checkmake=[&](Pair p,Pair q){P u;for(int k=0;k<83;k++){int v=k;for(int j=15;j>=0;j--){auto [x,y]=j==0?p:j==1?q:factors[a][j];if(v==x)v=y;else if(v==y)v=x;}u[k]=base[v];}return u;};
 auto legal=[&](P u){for(int r:read)if(u[r]==read[a])return false;return true;};
 auto encode=[&](){vector<vector<int>> out(9);for(int i=0;i<9;i++){P d=deck;for(int z:pt[i]){out[i].push_back(d[read[z]]);P next;for(int j=0;j<83;j++)next[j]=d[act[z][j]];d=next;}}return out;};
 auto observe=[&](const vector<vector<int>>&out){string s;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){int t=0,lim=min(pt[i].size(),pt[j].size());while(t<lim&&pt[i][t]==pt[j][t])t++;for(int l=1;l<=32;l++)s+=t+l<lim?(out[i][t+l]==out[j][t+l]?'1':'0'):'-';}return s;};
 auto delta=[&](){string s;array<P,32> inv;for(int z=0;z<n;z++)for(int p=0;p<83;p++)inv[z][act[z][p]]=p;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){P d;for(int k=0;k<83;k++)d[k]=k;int lim=min(pt[i].size(),pt[j].size()),t=0;while(t<lim&&pt[i][t]==pt[j][t])t++;int end=min(lim,t+33);string bits(32,'-');for(int k=0;k<end;k++){int z=pt[i][k],w=pt[j][k];if(k>t)bits[k-t-1]=(d[read[z]]==read[w]?'1':'0');P next;for(int p=0;p<83;p++)next[p]=inv[w][d[act[z][p]]];d=next;}s+=bits;}return s;};
 vector<Pair> pairs;for(int x=0;x<83;x++)for(int y=x+1;y<83;y++)pairs.emplace_back(x,y);
 Pair op=norm(factors[a][0]),oq=norm(factors[a][1]);assert(make(op,oq)==act[a]);assert(encode()==original);string target=observe(original);assert(delta()==target);
 set<P> slice1,slice2;for(auto p:pairs){slice1.insert(make(p,oq));slice2.insert(make(op,p));}
 vector<Pair> seconds{oq};for(int j=0;j<32;j++)seconds.push_back(pairs[j*3403/32]);sort(seconds.begin(),seconds.end());seconds.erase(unique(seconds.begin(),seconds.end()),seconds.end());
 struct Rec{Pair p,q;int mult;};map<P,Rec> candidates;set<P> allactions;long long legalrecipes=0;
 for(auto p:pairs)for(auto q:seconds){P u=make(p,q);if(u!=checkmake(p,q))return 11;allactions.insert(u);if(!legal(u))continue;legalrecipes++;auto [it,ins]=candidates.emplace(u,Rec{p,q,0});it->second.mult++;}
 cerr<<"recipes "<<pairs.size()*seconds.size()<<" unique_actions "<<allactions.size()<<" legal_recipes "<<legalrecipes<<" legal_actions "<<candidates.size()<<" seconds "<<seconds.size()<<"\n";
 cout<<"TARGET "<<target<<'\n';
 for(auto &[u,r]:candidates){act[a]=u;auto c=encode();string ob=observe(c);if(ob!=delta())return 12;cout<<r.p.first<<' '<<r.p.second<<' '<<r.q.first<<' '<<r.q.second<<' '<<r.mult<<' '<<slice1.count(u)<<' '<<slice2.count(u)<<' '<<(c==original)<<' '<<ob<<'\n';}
}
