// Exhaustive short-key puzzle decoder. Emits all physical candidates; no LM fit.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
using Deck=array<int,83>;
uint64_t mix64(uint64_t x){x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
int rev7(int x){int r=0;for(int j=0;j<7;j++){r=r*2+(x&1);x>>=1;}return r;}
Deck naming(int recipe,uint64_t key){
 Deck d; iota(d.begin(),d.end(),0);int a=key%82+1,b=(key/82)%83;
 if(recipe==0){for(int i=0;i<83;i++)d[i]=(a*i+b)%83;}
 else if(recipe==1){stable_sort(d.begin(),d.end(),[&](int x,int y){return make_pair((x*x+a*x+b)%83,x)<make_pair((y*y+a*y+b)%83,y);});}
 else if(recipe==2){int cut=key%83,step=(key/83)%82+1;for(int i=0;i<83;i++)d[i]=(cut+step*(i%4*21+i/4))%83; // Repair the incomplete final residue by exact stable removal.
  array<bool,83>used{};vector<int>v;for(int x:d)if(!used[x]){used[x]=true;v.push_back(x);}for(int x=0;x<83;x++)if(!used[x])v.push_back(x);copy(v.begin(),v.end(),d.begin());}
 else if(recipe==3){uint64_t state=key;for(int i=82;i>0;i--){state+=0x9e3779b97f4a7c15ULL;swap(d[i],d[mix64(state)%(i+1)]);}}
 else if(recipe==4){int u=key&255,v=key>>8;stable_sort(d.begin(),d.end(),[&](int x,int y){return make_tuple((x+u)%7,(x*3+v)%11,(x+u+v)%83,x)<make_tuple((y+u)%7,(y*3+v)%11,(y+u+v)%83,y);});}
 else if(recipe==5){stable_sort(d.begin(),d.end(),[&](int x,int y){auto f=[&](int i){return make_tuple(__builtin_popcount((unsigned)((i*257)^key))%2,rev7(i^(key&127)),i);};return f(x)<f(y);});}
 else if(recipe==6){a=key%83;b=(key/83)%83;stable_sort(d.begin(),d.end(),[&](int x,int y){return make_pair((x*x*x+a*x*x+b*x)%83,x)<make_pair((y*y*y+a*y*y+b*y)%83,y);});}
 else if(recipe==7){array<uint32_t,83>rank{};uint32_t s=(key<<1)|1;for(int i=0;i<83;i++){for(int j=0;j<23;j++)s=(s>>1)|(((s^(s>>5))&1)<<22);rank[i]=s;}stable_sort(d.begin(),d.end(),[&](int x,int y){return make_pair(rank[x],x)<make_pair(rank[y],y);});}
 else if(recipe==8){int u=key%82+1,v=(key/82)%82+1;stable_sort(d.begin(),d.end(),[&](int x,int y){auto f=[&](int i){return make_tuple(((i+1)*u/83-i*u/83),((i+1)*v/83-i*v/83),(i*u+v)%83,i);};return f(x)<f(y);});}
 else if(recipe==9){int x=1,y=1;for(int i=0;i<83;i++){int z=(x+y)%83;x=y;y=z;swap(d[(i+key)%83],d[(z+(key>>(i%16)))%83]);}}
 else if(recipe==10){int u=(key&255)+1,v=(key>>8)+1;stable_sort(d.begin(),d.end(),[&](int x,int y){auto f=[&](int i){return make_tuple((i*u)%257,(i*v)%263,i);};return f(x)<f(y);});}
 else if(recipe==11){for(int j=0;j<7;j++){int cut=1+((key>>(2*j))%82);rotate(d.begin(),d.begin()+cut,d.end());if((key>>j)&1)reverse(d.begin(),d.end());vector<int>v;for(int i=0;i<83;i+=2)v.push_back(d[i]);for(int i=81;i>=1;i-=2)v.push_back(d[i]);copy(v.begin(),v.end(),d.begin());}}
 else { // Tail: exact injective factoradic placements into a fixed shuffled base.
  uint64_t state=0x12390000ULL+(recipe-12);for(int i=82;i>0;i--){state+=0x9e3779b97f4a7c15ULL;swap(d[i],d[mix64(state)%(i+1)]);}
  Deck base=d;vector<int>pool(base.begin(),base.end());int i=0;while(key){int j=key%pool.size();key/=pool.size();d[i++]=pool[j];pool.erase(pool.begin()+j);}for(int x:pool)d[i++]=x;
 }
 return d;
}
struct Actions{vector<pair<int,int>>sw[27];};
Actions actions(int law){
 vector<vector<pair<int,int>>> laws={{{1,28},{2,31},{3,35}},{{1,28},{2,31},{3,35}},{{1,28},{2,31},{3,35}},{{1,17},{3,34},{8,45},{12,50}},{{1,16},{4,25},{9,35},{12,43},{20,51}},{{1,29},{5,39},{10,44},{14,47},{19,52},{22,55}}};int extra[]={0,5,24,0,0,0};Actions aa;
 for(int z=0;z<27;z++){auto &s=aa.sw[z];if(z>=23&&z<=25){s.push_back({82,z});vector<int>o;for(int j=23;j<=25;j++)if(j!=z)o.push_back(j);s.push_back({o[0],o[1]});}
 else{array<bool,83>used{};s.push_back({z,27+z});used[27+z]=true;for(auto [a,b]:laws[law]){int x=27+(z+a)%56,y=27+(z+b)%56;s.push_back({x,y});used[x]=used[y]=true;}vector<int>rem;for(int j=0;j<56;j++){int x=27+(z+j+3)%56;if(!used[x])rem.push_back(x);}for(int j=0;j<extra[law]&&j<(int)rem.size()/2;j++)s.push_back({rem[j],rem[rem.size()-j-1]});}}
 return aa;
}
bool decode(const vector<vector<int>>&ct,const Deck&initial,const Actions&aa,vector<vector<int>>&pt,int &depth){
 depth=0;pt.clear();for(auto &row:ct){Deck h=initial,inv;for(int i=0;i<83;i++)inv[h[i]]=i;vector<int>p;
 for(int c:row){int z=inv[c];if(z>=27)return false;p.push_back(z);depth++;for(auto [x,y]:aa.sw[z]){int a=h[x],b=h[y];swap(h[x],h[y]);inv[a]=y;inv[b]=x;}}pt.push_back(p);}return true;
}
int main(int argc,char**argv){
 if(argc<6)return 2;string mode=argv[1];int recipe=stoi(argv[2]);uint64_t start=stoull(argv[3]),count=stoull(argv[4]);string output=argv[5];auto t=chrono::steady_clock::now();
 if(mode=="table"){ofstream out(output,ios::binary);for(uint64_t k=start;k<start+count;k++){Deck d=naming(recipe,k);for(int v:d){char c=v;out.write(&c,1);}}}
 else{if(argc<8)return 3;int law=stoi(argv[6]);ifstream f(argv[7]);int n;f>>n;vector<vector<int>>ct(n);for(auto&r:ct){int m;f>>m;r.resize(m);for(int &v:r)f>>v;}Actions aa=actions(law);ofstream out(output);uint64_t legal=0;int maxdepth=0;vector<vector<int>>pt;
 for(uint64_t k=start;k<start+count;k++){int depth;Deck d=naming(recipe,k);if(decode(ct,d,aa,pt,depth)){legal++;out<<k;for(auto&r:pt)for(int v:r)out<<' '<<v;out<<'\n';}maxdepth=max(maxdepth,depth);}
 cerr<<"legal "<<legal<<" maxdepth "<<maxdepth<<" ";}
 cerr<<"seconds "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<" keys "<<count<<"\n";
}
