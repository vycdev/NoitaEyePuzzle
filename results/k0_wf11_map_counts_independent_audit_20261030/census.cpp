#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using U=uint64_t;
int n,A;
struct Key {array<int,3> r{}; array<array<int,5>,3> p{};};
U pack(const Key& k){U x=0; int shift=0; for(int a=0;a<A;a++){x|=U(k.r[a])<<shift;shift+=3;} for(int a=0;a<A;a++)for(int i=0;i<n;i++){x|=U(k.p[a][i])<<shift;shift+=3;}return x;}
Key unpack(U x){Key k;for(int a=0;a<A;a++){k.r[a]=x&7;x>>=3;}for(int a=0;a<A;a++)for(int i=0;i<n;i++){k.p[a][i]=x&7;x>>=3;}return k;}
int parity(const array<int,5>& p){int v=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)v^=(p[i]>p[j]);return v;}
Key step(const Key& k,int a){Key z=k;array<int,5> inv{};for(int i=0;i<n;i++) inv[k.p[a][i]]=i;for(int b=0;b<A;b++){z.r[b]=k.p[a][k.r[b]];for(int i=0;i<n;i++)z.p[b][i]=k.p[a][k.p[b][inv[i]]];}return z;}
struct Sig {array<uint32_t,3> v{};uint32_t i;bool operator<(const Sig& b)const{return v<b.v;}};
void generate(vector<U>& out,Key& k,int a, vector<array<int,5>>& perms,int par){if(a==A){out.push_back(pack(k));return;}for(auto &p:perms){if(a && parity(p)!=par)continue;bool ok=true;for(int b=0;b<A;b++)if(p[k.r[b]]==k.r[a])ok=false;if(!ok)continue;k.p[a]=p;generate(out,k,a+1,perms,a?par:parity(p));}}
void readers(vector<U>& out,Key& k,int a,vector<array<int,5>>& p){if(a==A){generate(out,k,0,p,0);return;}for(int i=0;i<n;i++){bool ok=true;for(int j=0;j<a;j++)if(k.r[j]==i)ok=false;if(ok){k.r[a]=i;readers(out,k,a+1,p);}}}
int main(int argc,char**argv){if(argc!=4)return 2;n=atoi(argv[1]);A=atoi(argv[2]);string prefix=argv[3];vector<array<int,5>> perms;array<int,5> p{};iota(p.begin(),p.begin()+n,0);do{perms.push_back(p);}while(next_permutation(p.begin(),p.begin()+n));vector<U> keys;Key k;readers(keys,k,0,perms);sort(keys.begin(),keys.end());assert(unique(keys.begin(),keys.end())==keys.end());size_t m=keys.size();vector<array<uint32_t,3>> edges(m);vector<uint32_t> col(m),newcol(m);vector<Sig> s(m);for(size_t i=0;i<m;i++){auto v=unpack(keys[i]);uint32_t c=0;for(int a=0;a<A;a++){c=c*n+v.r[a];auto j=lower_bound(keys.begin(),keys.end(),pack(step(v,a)));if(j==keys.end()||*j!=pack(step(v,a))){cerr<<"closure failure\n";return 3;}edges[i][a]=j-keys.begin();}col[i]=c;}
 ofstream out(prefix+".json");out<<"{\"N\":"<<n<<",\"A\":"<<A<<",\"representatives\":"<<m<<",\"rounds\":[";int round=0;uint32_t count=0;for(;;){for(size_t i=0;i<m;i++){s[i].i=i;for(int a=0;a<A;a++)s[i].v[a]=col[edges[i][a]];}
 // Include the current partition, so no refinement can merge existing blocks.
 vector<uint32_t> order(m);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](uint32_t x,uint32_t y){if(col[x]!=col[y])return col[x]<col[y];return s[x].v<s[y].v;});uint32_t nc=0;U sum=0,xorv=0;for(size_t j=0;j<m;j++){auto i=order[j];if(j&&(col[i]!=col[order[j-1]]||s[i].v!=s[order[j-1]].v))nc++;newcol[i]=nc;sum+=U(i+1)*U(nc+1);xorv^=(U(i+1)*0x9e3779b97f4a7c15ULL)^(U(nc+1)*0xbf58476d1ce4e5b9ULL);}nc++;if(round++)out<<",";out<<"{\"classes\":"<<nc<<",\"weighted_sum64\":\""<<sum<<"\",\"xor64\":\""<<xorv<<"\"}";bool stable=(newcol==col);col.swap(newcol);count=nc; if(stable)break; if(round>100){cerr<<"refinement did not stabilize\n";return 4;}}
 vector<uint32_t> sizes(count);for(auto c:col)sizes[c]++;map<int,int> spectrum;for(auto v:sizes)spectrum[v]++;out<<"],\"maps\":"<<count<<",\"spectrum\":{";bool first=true;for(auto [size,number]:spectrum){if(!first)out<<",";first=false;out<<"\""<<size<<"\":"<<number;}out<<"},\"closed_transitions\":"<<m*A<<"}\n";ofstream bin(prefix+".bin",ios::binary);for(size_t i=0;i<m;i++){bin.write((char*)&keys[i],8);bin.write((char*)&col[i],4);bin.write((char*)edges[i].data(),4*A);}cerr<<n<<" "<<A<<" reps "<<m<<" maps "<<count<<" rounds "<<round<<"\n";}
