#include <array>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
int mod(int x){x%=83;return x<0?x+83:x;}
struct Key{int a,inv;array<int,30>b,r;unsigned long long collisions=0;array<unsigned long long,32>joined{};};
int main(int argc,char**argv){if(argc!=4)return 2;ifstream f(argv[1],ios::binary);vector<unsigned char>s((istreambuf_iterator<char>(f)),{});ifstream in(argv[2]);int A,n;in>>A>>n;vector<Key> keys(n);for(auto&k:keys){in>>k.a;for(int i=0;i<A;i++)in>>k.b[i];for(int i=0;i<A;i++)in>>k.r[i];for(int i=1;i<83;i++)if(i*k.a%83==1)k.inv=i;}
 unordered_map<string,vector<int>> contexts;for(int p=10;p+128<(int)s.size();p++)contexts[string((char*)&s[p-10],10)].push_back(p);unsigned long long pairs=0;
 for(auto&entry:contexts){auto&v=entry.second;for(size_t i=0;i<v.size();i++)for(size_t j=i+1;j<v.size();j++){int x=v[i],y=v[j];if(s[x]==s[y])continue;pairs++;int K=1;while(K<128&&s[x+K]!=s[y+K])K++;for(auto &k:keys){k.collisions+=k.b[s[x]-1]==k.b[s[y]-1];if(K<=32){int d=0;for(int t=0;t<K;t++)d=mod(k.inv*(d+k.b[s[y+t]-1]-k.b[s[x+t]-1]));k.joined[K-1]+=d==0;}}}}
 ofstream out(argv[3]);out<<"{\"pairs\":"<<pairs<<",\"keys\":[";for(int i=0;i<n;i++){out<<(i?",":"")<<"{\"collision_forks\":"<<keys[i].collisions<<",\"joined_at_K\":[";for(int j=0;j<32;j++)out<<(j?",":"")<<keys[i].joined[j];out<<"]}";}out<<"]}";}
