#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
struct Key {int a, inv; array<int,30> b,r; array<uint64_t,32> natural{},absorbed{};};
int mod(int x) {x%=83;return x<0?x+83:x;}
int main(int argc,char**argv){
 if(argc!=4)return 2; ifstream in(argv[1],ios::binary);vector<unsigned char>s((istreambuf_iterator<char>(in)),{});ifstream keys(argv[2]);int A,n;keys>>A>>n;vector<Key> kk(n);for(auto &k:kk){keys>>k.a;for(int i=0;i<A;i++)keys>>k.b[i];for(int i=0;i<A;i++)keys>>k.r[i];for(int v=1;v<83;v++)if((v*k.a)%83==1)k.inv=v;}
 unordered_map<string,vector<int>> positions; positions.reserve(s.size());for(int p=10;p+128<(int)s.size();p++)positions[string((char*)&s[p-10],10)].push_back(p);
 uint64_t pairs=0;array<uint64_t,129> hist{};
 for(auto &entry:positions){auto& v=entry.second;for(size_t i=0;i<v.size();i++)for(size_t j=i+1;j<v.size();j++){
 int x=v[i],y=v[j];if(s[x]==s[y])continue; pairs++;int K=1;while(K<128&&s[x+K]!=s[y+K])K++;hist[K]++;
 for(auto &k:kk){int aa=1,ab=0,ba=1,bb=0;int delta=0;bool at_k=false;for(int l=0;l<=32;l++){
 int ca=s[x+l]-1, cb=s[y+l]-1; if(l==K)at_k=(delta==0); if(l){bool hit=mod(aa*k.r[ca]+ab)==mod(ba*k.r[cb]+bb);k.natural[l-1]+=hit; k.absorbed[l-1]+=(l<K?hit:at_k);}
 ab=mod(ab+aa*k.b[ca]);aa=mod(aa*k.a);bb=mod(bb+ba*k.b[cb]);ba=mod(ba*k.a);delta=mod(k.inv*(delta+k.b[cb]-k.b[ca]));
 }}
 }}
 ofstream out(argv[3]);out<<"{\"pairs\":"<<pairs<<",\"histogram\":[";for(int i=0;i<=128;i++)out<<(i?",":"")<<hist[i];out<<"],\"keys\":[";for(int i=0;i<n;i++){out<<(i?",":"")<<"{\"natural\":[";for(int l=0;l<32;l++)out<<(l?",":"")<<kk[i].natural[l];out<<"],\"absorbed\":[";for(int l=0;l<32;l++)out<<(l?",":"")<<kk[i].absorbed[l];out<<"]}";}out<<"]}";
}
