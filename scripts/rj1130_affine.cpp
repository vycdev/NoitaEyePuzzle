// Exact small-key puzzle decoder and bounded prose-join constructor, one thread.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Rows=vector<vector<int>>;
using Acts=vector<vector<int>>;
vector<int> step(const vector<int>& d,const vector<int>& u){vector<int> z(d.size());for(size_t i=0;i<d.size();i++)z[i]=d[u[i]];return z;}
Rows readrows(){int B;cin>>B;Rows x(B);for(auto&r:x){int l;cin>>l;r.resize(l);for(int&v:r)cin>>v;}return x;}
Acts readacts(int n,int A){Acts U(A,vector<int>(n));for(auto&r:U)for(int&x:r)cin>>x;return U;}
void jsonrows(const Rows&x){cout<<'[';for(size_t b=0;b<x.size();b++){if(b)cout<<',';cout<<'[';for(size_t t=0;t<x[b].size();t++){if(t)cout<<',';cout<<x[b][t];}cout<<']';}cout<<']';}
Rows enc(const Acts& U,const Rows&pt,int n,int mul=1,int add=0){Rows out;for(auto&r:pt){vector<int>d(n),cy;for(int i=0;i<n;i++)d[i]=(mul*i+add)%n;for(int a:r){cy.push_back(d[a]);d=step(d,U[a]);}out.push_back(cy);}return out;}
int main(int argc,char**argv){string mode=argv[1];int n,A;cin>>n>>A;
 if(mode=="bridge"){
  auto U=readacts(n,A);auto pt=readrows();int clen;cin>>clen;vector<int>corpus(clen);for(int&x:corpus)cin>>x;
  vector<vector<int>> offsets(2);for(auto&r:offsets){int z;cin>>z;r.resize(z);for(int&x:r)cin>>x;}
  auto ref=enc(U,pt,n)[0];for(int t=29;t<32;t++)pt[1][t]=pt[0][t];for(int t=37;t<49;t++)pt[1][t]=pt[0][t];
  vector<int>used,attempts;bool success=true;
  for(int j=0;j<2;j++){
   int start=j?32:24,end=j?37:29,stop=j?49:32;vector<int>prior(n);iota(prior.begin(),prior.end(),0);
   for(int t=0;t<start;t++)prior=step(prior,U[pt[1][t]]);bool found=false;int tries=0,last=-1;
   for(int off:offsets[j]){tries++;last=off; if(j==0&&(corpus[off]==pt[0][24]||corpus[off]==pt[2][24]))continue;
    auto d=prior;bool ok=true;
    for(int t=start;t<stop;t++){int a=t<end?corpus[off+t-start]:pt[1][t];int g=d[a];bool eq=(t>=end-1);if((g==ref[t])!=eq){ok=false;break;}d=step(d,U[a]);}
    if(ok){for(int t=start;t<end;t++)pt[1][t]=corpus[off+t-start];found=true;break;}
   }
   attempts.push_back(tries);used.push_back(last);if(!found){success=false;break;}
  }
  cout<<"{\"status\":\""<<(success?"PASS":"SOURCE_JOIN_CAP")<<"\",\"offsets\":[";for(size_t i=0;i<used.size();i++){if(i)cout<<',';cout<<used[i];}cout<<"],\"attempts\":[";for(size_t i=0;i<attempts.size();i++){if(i)cout<<',';cout<<attempts[i];}cout<<"],\"plaintext\":";jsonrows(pt);cout<<"}\n";
 }else if(mode=="census"){
  int K;cin>>K;vector<Acts>all;for(int k=0;k<K;k++)all.push_back(readacts(n,A));auto ct=readrows();double cap;cin>>cap;auto start=chrono::steady_clock::now();bool complete=true;int tested=0,keys=0;cout<<"{\"witnesses\":[";
  for(int k=0;k<K;k++)for(int mul=1;mul<n;mul++){if(gcd(mul,n)!=1)continue;for(int add=0;add<n;add++){
   if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>cap){complete=false;goto done;}
   tested++;Rows text;bool ok=true;for(auto&cy:ct){vector<int>d(n),pt;for(int i=0;i<n;i++)d[i]=(mul*i+add)%n;
    for(int g:cy){int a=0;while(a<A&&d[a]!=g)a++;if(a==A){ok=false;break;}pt.push_back(a);d=step(d,all[k][a]);}if(!ok)break;text.push_back(pt);}
   if(ok){if(keys++)cout<<',';cout<<"{\"key\":["<<k<<','<<mul<<','<<add<<"],\"text\":";jsonrows(text);cout<<'}';}
  }}done:cout<<"],\"status\":\""<<(complete?"COMPLETE":"CAPPED")<<"\",\"keys\":"<<keys<<",\"tested\":"<<tested<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
 }else return 2;
}
