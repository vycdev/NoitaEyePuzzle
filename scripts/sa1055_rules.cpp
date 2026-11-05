// Owned copy of independently authored 951/949 ordering specification.
#include <algorithm>
#include <array>
#include <numeric>
#include <vector>
using namespace std;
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
