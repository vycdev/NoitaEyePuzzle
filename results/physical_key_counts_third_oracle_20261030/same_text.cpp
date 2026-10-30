// Post-seal fixed-plaintext diagnostic, derived from the sealed counter.
#include <algorithm>
#include <array>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P=vector<int>;
vector<P> perms(int n){P p(n); iota(p.begin(),p.end(),0); vector<P> v; do v.push_back(p); while(next_permutation(p.begin(),p.end())); return v;}
bool cycle(const P&s){int n=s.size(),x=0; for(int i=0;i<n;i++){x=s[x]; if(x==0)return i==n-1;}return false;}
int main(){int n,a,mode,allr,b,e; if(!(cin>>n>>a>>mode>>allr>>b>>e))return 2; vector<P> c(b); for(auto &v:c){int l;cin>>l;v.resize(l);for(int &x:v)cin>>x;} vector<array<int,5>> edges(e);for(auto &z:edges)for(int &x:z)cin>>x;
 vector<P> target(b);for(int k=0;k<b;k++){target[k].resize(c[k].size());for(int &x:target[k])cin>>x;}
 bool iso=true; for(auto z:edges){if(z[0]<0||z[0]>=b||z[2]<0||z[2]>=b||z[1]<0||z[3]<0||z[4]<0||z[1]+z[4]>(int)c[z[0]].size()||z[3]+z[4]>(int)c[z[2]].size())return 3;for(int i=0;i<z[4];i++)for(int j=0;j<z[4];j++)if((c[z[0]][z[1]+i]==c[z[0]][z[1]+j])!=(c[z[2]][z[3]+i]==c[z[2]][z[3]+j]))iso=false;}
 auto ps=perms(n); vector<P> trans; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){P t(n);iota(t.begin(),t.end(),0);swap(t[i],t[j]);trans.push_back(t);} unsigned long long K=0,C0=0,CE=0; P R(a);iota(R.begin(),R.end(),0); vector<P> rs; if(allr){for(auto p:ps){P r(p.begin(),p.begin()+a);if(find(rs.begin(),rs.end(),r)==rs.end())rs.push_back(r);}}else rs.push_back(R);
 for(auto r:rs){int first=0;while(find(r.begin(),r.end(),first)!=r.end())first++;for(auto s:ps){if(!cycle(s))continue;bool ok=true;for(int x:r)if(find(r.begin(),r.end(),s[x])!=r.end())ok=false;if(!ok)continue; vector<vector<P>> acts(a); for(int x=0;x<a;x++)for(auto t:trans){P u(n);for(int i=0;i<n;i++)u[i]=s[t[i]];bool valid=true;for(int y:r)if(u[y]==r[x])valid=false;if(valid)acts[x].push_back(u);} vector<int> idx(a);bool done=false;while(!done){vector<P> u(a);for(int x=0;x<a;x++)u[x]=acts[x][idx[x]];for(auto d:ps){K++;vector<P> plain(b);bool good=true;for(int k=0;k<b&&good;k++){P deck=d,h;int prev=-1;for(int face:c[k]){if(face<0||face>=n){good=false;break;} P eff=deck;if(mode&&prev>=0){int site=find(eff.begin(),eff.end(),prev)-eff.begin();if(find(r.begin(),r.end(),site)!=r.end())swap(eff[site],eff[first]);}int pos=-1;for(int x=0;x<a;x++)if(eff[r[x]]==face)pos=x;if(pos<0){good=false;break;}int sum=accumulate(h.begin(),h.end(),0);int x=mode?(sum-pos%a+a)%a:pos;plain[k].push_back(x);prev=face;P next(n);for(int i=0;i<n;i++)next[i]=deck[u[x][i]];deck=next;h.push_back(x);if(h.size()>3)h.erase(h.begin());}}if(!good)continue;C0++;for(auto z:edges)for(int i=0;i<z[4];i++)if(plain[z[0]][z[1]+i]!=plain[z[2]][z[3]+i])good=false;if(good && plain==target)CE++;}for(int x=0;x<a;x++){if(++idx[x]<(int)acts[x].size())break;idx[x]=0;if(x==a-1)done=true;}}}}
 unsigned long long factor=1;if(!allr)for(int i=0;i<a;i++)factor*=n-i;cout<<K*factor<<' '<<C0*factor<<' '<<CE*factor<<' '<<(iso?CE*factor:0)<<' '<<iso<<' '<<factor<<'\n';}
