// Independent C++ atlas arithmetic; ISOCOPY letter-memory transitions.
// Parent1216 state routines are retained as unused historical helpers.
#include <CommonCrypto/CommonDigest.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
int mod(int a,int b){int r=a%b;return r<0?r+b:r;}
int rot(int z,int k){k=mod(k,7);return ((z<<k)|(z>>(k?7-k:7)))&127;}
int pc(int x){return __builtin_popcount((unsigned)x);}
int cl(int a){return a==26?2:string("aeiouy").find(char('a'+a))!=string::npos?0:1;}
long long choose(int n,int k){long long r=1;for(int j=1;j<=k;j++)r=r*(n-j+1)/j;return r;}
int nxt(int i,int s,int a){
 int c=cl(a);
 if(i==0||i==8)return c;
 if(i==1||i==5||i==9||i==10||i==14)return 3*c+s/3;
 if(i==2)return c==2?2:c==0?min(4,s+1):max(0,s-1);
 if(i==3)return c==2?0:(s+1)%5;
 if(i==4){vector<array<int,3>> p;array<int,3> q={0,1,2};do{p.push_back(q);}while(next_permutation(q.begin(),q.end()));q[0]=c;int n=1;for(int x:p[s])if(x!=c)q[n++]=x;return find(p.begin(),p.end(),q)-p.begin();}
 if(i==6)return 3*(1-s/3)+mod(s%3+(s/3==0?1:-1)*(c+1),3);
 if(i==7)return (s%9)*3+c;
 if(i==11)return c==2?s:c;
 if(i==12)return (2*s+a)%7;
 if(i==13)return ((s<<1)|(a%2))%8;
 if(i==15)return c==2?3:s?s-1:c==0?2:0;
 return -1;
}
int ctx(int i,int s){
 if(i==1||i==9)return s/3;
 if(i==5)return (2*(s/3==s%3)+(s/3==2))%3;
 if(i==7){int n[3]={0};n[s%3]++;n[s/3%3]++;n[s/9]++;int q=0;for(int j=1;j<3;j++)if(n[j]>n[q])q=j;return q;}
 if(i==10)return mod(s/3-s%3,3);
 if(i==13)return pc(s)%3;
 if(i==14)return min(s/3,s%3);
 return s%3;
}
vector<int> perm(int i,int k,int t){
 vector<int> out(83);iota(out.begin(),out.end(),0);
 if(i==9){vector<int> pool=out;out.clear();int p=(t+3*k)%83,step=2+(t+k)%17;while(!pool.empty()){p=(p+step-1)%pool.size();out.push_back(pool[p]);pool.erase(pool.begin()+p);}return out;}
 if(i==13){for(int r=0;r<32;r++){int a=(13*r+7*t+k)%83,b=(r*r+3*t+11*k)%83;swap(out[a],out[b]);}return out;}
 vector<vector<long long>> sc(83);
 for(int z=0;z<83;z++){
  int x=z%9,y=z/9,u=(5*t+k)%9,v=(2*t+3*k)%10,dx=x-u,dy=y-v;
  if(i==0)sc[z]={max({abs(dx),abs(dy),abs(dx+dy)}),(t%5+1)*dx+(k%5+1)*dy,z};
  if(i==1)sc[z]={(dx*dx+dy*dy+(t+k)*x)%89,dy,x,z};
  if(i==2)sc[z]={min({(3*x+t+k)%13,(2*y+2*t+k)%13,(x+y+3*t)%13}),max(dx,dy),z};
  if(i==3){int a=z,n=0;for(int j=0;j<4;j++){n+=(a%3)*(1+(t+k+j*j)%7);a/=3;}sc[z]={n,rot(z,t+k),z};}
  if(i==4){int n=128;for(int r=0;r<7;r++)n=min(n,rot(z^((k+t)%128),r));sc[z]={n,rot(z,(t/7+k)%7),z};}
  if(i==5)sc[z]={abs((1+t%7)*dx-(1+k%7)*dy),dx*dx+dy*dy,z};
  if(i==6)sc[z]={dx*dy,(dx+dy)*(dx+dy),(x+2*y+t)%11,z};
  if(i==7){auto dist=[](int a,int b){return min(mod(a-b,83),mod(b-a,83));};int a=dist(z,t+k),b=dist(7*z%83,3*t+5*k);sc[z]={a*a+b*b,z};}
  if(i==8){string a="m108-stencil-v1:"+to_string(k)+":"+to_string(t)+":"+to_string(z);unsigned char digest[32];CC_SHA256(a.data(),(CC_LONG)a.size(),digest);for(int j=0;j<32;j++)sc[z].push_back(digest[j]);sc[z].push_back(z);}
  if(i==10){int a=(z+3*t+k)%128,n=0;for(int j=0;j<7;j++){n=2*n+(a&1);a>>=1;}sc[z]={n,z};}
  if(i==11){int n=(x+y+t+k)%19,h=(x+2*y+k)%(n+1);sc[z]={choose(n,h)%97,(z+11*t)%83,z};}
  if(i==12){long long a=(z+t+3*k)%83;sc[z]={(a*a*a%83+t*t)%83,z};}
  if(i==14)sc[z]={((y+t+k)%10)*9+((y+t)%2==0?x:8-x),z};
  if(i==15)sc[z]={abs(dx)+abs(dy),mod(dx-dy+t,11),z};
 }
 sort(out.begin(),out.end(),[&](int a,int b){return sc[a]<sc[b];});return out;
}
int main(){
 int i,k,B,law,kind;if(!(cin>>i>>k>>B>>law>>kind))return 2;array<int,83> sigma;for(int &x:sigma)cin>>x;
 int starts[9]={54,57,60,50,52,54,56,58,60};
 for(int b=0;b<B;b++){
  int n;cin>>n;int s=0,origin=0;
  for(int t=0;t<n;t++){
   int a;cin>>a;if(t==0||t==28||t==36||t==starts[b]){s=0;origin=t;}
   auto p=perm(i,k,t-origin);int q=(law==0?s%3:law==1?mod(s/3+2*(s%3)+(s/3)*(s%3),3):mod(s/3+2*(s%3)+(s%3)*(s%3),3)),slot=i%2==0?3*a+q:a+27*q;
   int z=p[slot%83];if(t>=starts[b]&&kind!=6){int v=b+1;if(kind>=3000){int a=(kind-3000)/100,p=(kind-3000)%100;int off=z<a?0:a,ln=z<a?a:83-a;z=off+mod(z-off+p*v,ln);}else if(kind>=2000)z=mod(z*(b+kind-2000),83);else if(kind>=1000)z=mod(z+(kind-1000)*v,83);else if(kind==0)z=mod(z+v,83);else if(kind==1)z=mod(z+v*v,83);else if(kind==2)z=mod(-z+v,83);else if(kind==5)z=mod(z+v*(v+1)/2,83);else{vector<int> lens=kind==3?vector<int>{41,42}:vector<int>{27,28,28};int off=0;for(int ln:lens){if(z<off+ln){z=off+mod(z-off+v,ln);break;}off+=ln;}}}if(t)cout<<' ';cout<<sigma[z];s=law==0?a:3*(a%3)+s/3;
  }
  cout<<'\n';
 }
}
