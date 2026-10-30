#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,5>;
struct Key { P r; array<P,3> u; };
int n,A;
// Radix-N serialization, distinct from step 482's bit-field layout.
uint64_t pack(const Key& k){uint64_t x=0;for(int a=0;a<A;a++)x=x*n+k.r[a];for(int a=0;a<A;a++)for(int i=0;i<n;i++)x=x*n+k.u[a][i];return x;}
Key step(Key k,int a){Key z=k; P inv{};for(int i=0;i<n;i++)inv[k.u[a][i]]=i;for(int b=0;b<A;b++){z.r[b]=k.u[a][k.r[b]];for(int i=0;i<n;i++)z.u[b][i]=k.u[a][k.u[b][inv[i]]];}return z;}
int parity(P p){int v=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)v^=p[i]>p[j];return v;}
int main(int argc,char**argv){if(argc!=4)return 2;n=atoi(argv[1]);A=atoi(argv[2]);if(n<3||n>5||A<2||A>3||A>=n){cerr<<"invalid dimensions\n";return 2;}string prefix=argv[3]; vector<P> perms;P p{};iota(p.begin(),p.begin()+n,0);do{perms.push_back(p);}while(next_permutation(p.begin(),p.begin()+n));vector<Key> keys;Key k{};
 auto readers=[&](auto&& self,int b)->void {if(b<A){for(int x=0;x<n;x++){bool ok=true;for(int j=0;j<b;j++)if(k.r[j]==x)ok=false;if(ok){k.r[b]=x;self(self,b+1);}}return;}vector<P> legal[2];for(auto q:perms){bool ok=true;for(int a=0;a<A;a++){} // checked per input below
 }
 vector<P> options[3][2];for(int a=0;a<A;a++)for(auto q:perms){bool ok=true;for(int b2=0;b2<A;b2++)if(q[k.r[b2]]==k.r[a])ok=false;if(ok)options[a][parity(q)].push_back(q);}
 for(int par=0;par<2;par++){auto rec=[&](auto&& recur,int a)->void{if(a==A){keys.push_back(k);return;}for(auto q:options[a][par]){k.u[a]=q;recur(recur,a+1);}};rec(rec,0);}};readers(readers,0);
 const size_t m=keys.size();unordered_map<uint64_t,uint32_t> ix;ix.reserve(m*1.4);for(uint32_t i=0;i<m;i++)if(!ix.emplace(pack(keys[i]),i).second){cerr<<"duplicate key\n";return 3;}vector<array<uint32_t,3>> next(m);for(uint32_t i=0;i<m;i++)for(int a=0;a<A;a++){auto it=ix.find(pack(step(keys[i],a)));if(it==ix.end()){cerr<<"closure\n";return 4;}next[i][a]=it->second;}ix.clear();ix.rehash(0);
 vector<uint32_t> col(m,0),out(m),order(m);iota(order.begin(),order.end(),0);int rounds=0;uint32_t classes=0;while(true){auto less=[&](uint32_t i,uint32_t j){for(int a=0;a<A;a++){if(keys[i].r[a]!=keys[j].r[a])return keys[i].r[a]<keys[j].r[a];if(col[next[i][a]]!=col[next[j][a]])return col[next[i][a]]<col[next[j][a]];}return false;};sort(order.begin(),order.end(),less);uint32_t c=0;for(size_t t=0;t<m;t++){if(t&&less(order[t-1],order[t]))c++;out[order[t]]=c;}classes=c+1;rounds++;bool stable=true;for(size_t t=0;t<m;t++)if(col[t]!=out[t]){stable=false;break;} // numbering can change; use monotone class count instead
 static uint32_t previous=0;bool done=classes==previous;previous=classes;col.swap(out);if(done)break;if(rounds>100){cerr<<"refinement cap\n";return 5;}}
 ofstream f(prefix+".tsv");for(uint32_t i=0;i<m;i++)f<<pack(keys[i])<<'\t'<<col[i]<<'\n';f.close();cout<<"{\"N\":"<<n<<",\"A\":"<<A<<",\"keys\":"<<m<<",\"maps\":"<<classes<<",\"rounds\":"<<rounds<<"}\n";
}
