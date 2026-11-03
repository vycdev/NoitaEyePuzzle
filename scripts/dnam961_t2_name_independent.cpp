// Step949: independently authored literal physical location-map decoder.
// Specification sources: physical rules, never production search/decoder code.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <vector>
#include <functional>
using namespace std;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static const int offsets[9]={0,98,200,317,418,554,677,795,914};
static int positive(int x,int n){x%=n;return x<0?x+n:x;}
static vector<int> ordering(int rule,int n,int a,const int*w){
 vector<int> q(n);iota(q.begin(),q.end(),0);int z=a+w[a%6];
 if(rule==0){sort(q.begin(),q.end(),[&](int i,int j){
  return array<int,3>{gcd(i+1,z+1),(i+w[(a+1)%6])%n,i}<array<int,3>{gcd(j+1,z+1),(j+w[(a+1)%6])%n,j};});}
 if(rule==1){for(int k=0;k<1+z%12;k++){
  vector<int> out;int middle=(n+1)/2;for(int i=0;i<middle;i++){out.push_back(q[i]);if(middle+i<n)out.push_back(q[middle+i]);}q=out;}}
 if(rule==2){for(int k=0;k<3;k++){
  for(int which=0;which<2;which++){int marker=n-2+which;int old=int(find(q.begin(),q.end(),marker)-q.begin());q.erase(q.begin()+old);
   int steps=1+(a+w[k+which*3])%(which?4:3);int dest=(old+steps)%(n-1);q.insert(q.begin()+dest,marker);}
  int x=int(find(q.begin(),q.end(),n-2)-q.begin()),y=int(find(q.begin(),q.end(),n-1)-q.begin());if(x>y)swap(x,y);
  vector<int> out(q.begin()+y+1,q.end());out.insert(out.end(),q.begin()+x,q.begin()+y+1);out.insert(out.end(),q.begin(),q.begin()+x);q=out;}}
 if(rule==3){int size=n+n%2;vector<int> ring(size-1);iota(ring.begin(),ring.end(),1);rotate(ring.begin(),ring.begin()+z%(size-1),ring.end());ring.insert(ring.begin(),0);q.clear();
  for(int i=0;i<size/2;i++){int x=ring[i],y=ring[size-1-i];if(x<n&&y<n){q.push_back(x);q.push_back(y);}}
  for(int i=0;i<n;i++)if(find(q.begin(),q.end(),i)==q.end())q.push_back(i);}
 if(rule==4){auto reversed=[&](int i){int x=i^((z+w[0])%16),v=0;for(int bit=0;bit<4;bit++)v=(v<<1)|((x>>bit)&1);return v;};
  sort(q.begin(),q.end(),[&](int i,int j){return pair<int,int>{reversed(i),i}<pair<int,int>{reversed(j),j};});}
 if(rule==5){q.clear();bool used[14]={};for(int j=0;j<n;j++){int x=(w[(a+1)%6]+j)%n,y=positive(z-x,n);if(x!=y&&!used[x]&&!used[y]){q.push_back(x);q.push_back(y);used[x]=used[y]=true;}}
  for(int i=0;i<n;i++)if(!used[i])q.push_back(i);}
 return q;
}
static void initial(int A,const int*k,int*position,int*reader){
 fill(reader,reader+83,-1);for(int a=0;a<A;a++)reader[83*a/A]=a;
 int col[6]={0,1,2,3,4,5};sort(col,col+6,[&](int i,int j){return pair<int,int>{k[i],i}<pair<int,int>{k[j],j};});
 int at=0;for(int j:col)for(int p=j;p<83;p+=6)position[(k[6]*p+k[7])%83]=at++;
}
static void pairmap(int A,int rule,const int*k,int maps[30][83]){
 vector<int> supports[2];for(int a=0;a<14;a++)supports[0].push_back(83*a/A);
 bool readers[83]={};for(int a=0;a<A;a++)readers[83*a/A]=true;
 for(int p=0;p<83&&supports[1].size()<13;p++)if(!readers[p])supports[1].push_back(p);
 for(int a=0;a<A;a++){iota(maps[a],maps[a]+83,0);
  for(auto &s:supports){auto q=ordering(rule,int(s.size()),a,k);for(int j=0;j<6;j+=2){int x=s[q[j]],y=s[q[j+1]];swap(maps[a][x],maps[a][y]);}}}
}
// Always checks every reset body, even after failures in other bodies.
extern "C" int decode949(int A,int rule,const int*ct,const int*k,int*out,int*depth){
 int init[83],reader[83],maps[30][83];initial(A,k,init,reader);pairmap(A,rule,k,maps);bool all=true;
 fill(out,out+1027,-1);
 for(int b=0;b<9;b++){
  int position[83];copy(init,init+83,position);int o=offsets[b];depth[b]=0;
  for(int t=0;t<lengths[b];t++){
   int label=reader[position[ct[o+t]]];if(label<0){all=false;break;}
   int naming=0;for(int s=max(0,t-3);s<t;s++)naming+=out[o+s]+1;
   int letter=positive(label-naming,A);out[o+t]=letter;depth[b]++;
   for(int face=0;face<83;face++){int advanced=(position[face]+82)%83;position[face]=t<3?advanced:maps[out[o+t-3]][advanced];}
  }
 }
 return all;
}
extern "C" void encrypt949(int A,int rule,const int*plain,const int*k,int*out){
 int init[83],reader[83],maps[30][83];initial(A,k,init,reader);pairmap(A,rule,k,maps);
 for(int b=0;b<9;b++){int position[83];copy(init,init+83,position);int o=offsets[b];
  for(int t=0;t<lengths[b];t++){
   int naming=0;for(int s=max(0,t-3);s<t;s++)naming+=plain[o+s]+1;
   int site=83*((plain[o+t]+naming)%A)/A,face=0;while(position[face]!=site)face++;out[o+t]=face;
   for(int f=0;f<83;f++){int p=(position[f]+82)%83;position[f]=t<3?p:maps[plain[o+t-3]][p];}
  }
 }
}
using hit_t=void(*)(const int*,const int*);
using profile_t=void(*)(int,const int*,const int*);
// Complete explicit finite domain, sorted in keyword-coordinate order by caller.
// No memoization, rank windows, lazy binding, route trie, or cross-body shortcut.
// prefix profile = componentwise longest legal depth among its completions.
extern "C" uint64_t enumerate949(int A,int rule,const int*ct,const int*keys,uint64_t n,hit_t hit,profile_t profile){
 uint64_t legal=0;int plain[1027],depth[9];
 function<array<int,9>(int,uint64_t,uint64_t)>visit=[&](int d,uint64_t begin,uint64_t end){
  array<int,9> longest{};
  if(d==6){for(uint64_t i=begin;i<end;i++){
   const int*k=keys+8*i;bool ok=decode949(A,rule,ct,k,plain,depth);
   for(int b=0;b<9;b++)longest[b]=max(longest[b],depth[b]);
   profile(8,k,depth);if(ok){legal++;hit(k,plain);}
  }}else{
   uint64_t i=begin;while(i<end){uint64_t j=i+1;while(j<end&&keys[8*j+d]==keys[8*i+d])j++;
    auto child=visit(d+1,i,j);for(int b=0;b<9;b++)longest[b]=max(longest[b],child[b]);i=j;}
  }
  if(begin<end)profile(d,keys+8*begin,longest.data());return longest;
 };
 visit(0,0,n);return legal;
}
