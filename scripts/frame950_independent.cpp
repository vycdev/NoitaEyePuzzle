// Step949: independently authored literal physical location-map decoder.
// Specification sources: physical rules, never production search/decoder code.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <vector>
#include <functional>
using namespace std;
static int lengths[9]={98,102,117,101,136,123,118,119,113};
static int offsets[9]={0,98,200,317,418,554,677,795,914};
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

static int segments950=9,total950=1027;
extern "C" void config950(int n,const int*l){segments950=n;total950=0;for(int b=0;b<n;b++){lengths[b]=l[b];offsets[b]=total950;total950+=l[b];}}
extern "C" int physical950(int A,int rule,const int*input,const int*k,const int*advance,int decrypt,int*out,int*depth){
 int init[83],reader[83],maps[30][83];initial(A,k,init,reader);pairmap(A,rule,k,maps);bool all=true;
 fill(out,out+total950,-1);
 for(int b=0;b<segments950;b++){
  int position[83];for(int f=0;f<83;f++)position[f]=positive(init[f]-advance[b],83);
  int o=offsets[b];depth[b]=0;
  for(int t=0;t<lengths[b];t++){
   int naming=0;for(int s=max(0,t-3);s<t;s++)naming+=(decrypt?out:input)[o+s]+1;
   if(decrypt){int label=reader[position[input[o+t]]];if(label<0){all=false;break;}out[o+t]=positive(label-naming,A);}
   else{int site=83*((input[o+t]+naming)%A)/A,face=0;while(position[face]!=site)face++;out[o+t]=face;}
   int delayed=t<3?-1:(decrypt?out:input)[o+t-3];
   for(int f=0;f<83;f++){int p=positive(position[f]-1,83);position[f]=delayed<0?p:maps[delayed][p];}
   depth[b]++;
  }
 }
 return all;
}
