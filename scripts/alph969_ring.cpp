// Four M62 ring rules, one worker; independent reverse reconstruction census.
#include <algorithm>
#include <chrono>
#include <numeric>
#include <vector>
using namespace std;
static int md(int x){x%=83;return x<0?x+83:x;}
static void rebuild(int A,int m,int u,int v,int*p,int*inv){
 vector<int>order{u};if(v!=u)order.push_back(v);for(int a=0;a<A;a++)if(a!=u&&a!=v)order.push_back(a);
 vector<int>base;for(int a:order)for(int y=a;y<83;y+=A)base.push_back(y);
 vector<int>route;if(m==0){for(int i=0;i<83;i++)route.push_back(i);}else if(m==1){for(int i=0;i<83;i+=2)route.push_back(i);for(int i=81;i>0;i-=2)route.push_back(i);}else if(m==2){for(int i=0;i<83;i+=3)route.push_back(i);for(int i=82;i>0;i-=3)route.push_back(i);for(int i=2;i<83;i+=3)route.push_back(i);}else for(int i=0;i<83;i++)route.push_back(i*i*i%83);
 for(int i=0;i<83;i++)p[base[route[i]]]=i;fill(inv,inv+83,-1);
 for(int r=0;r<A;r++){int z=m==0?r+1:m==1?3*r+1:m==2?(r+1)*(r+1):(r+1)*(r+1)*(r+1);inv[z%83]=order[r];}
}
extern "C" int census969(const int*ct,int A,int model,const int*pp,const int*ii,int rev,int cap,double seconds,int*keys,int*texts,unsigned long long*stats,unsigned long long*ds){
 int lengths[9]={98,102,117,101,136,123,118,119,113};fill(ds,ds+9*1028,0);fill(stats,stats+4,0);stats[0]=A*A*83;int count=0,pt[1027];auto start=chrono::steady_clock::now();
 for(int ord=0;ord<A*A;ord++){
  int kw=rev?A*A-1-ord:ord,p[83],in[83];if(rev)rebuild(A,model,kw/A,kw%A,p,in);const int*P=rev?p:pp+83*kw,*I=rev?in:ii+83*kw;
  for(int qi=0;qi<83;qi++){
   int q=rev?82-qi:qi;stats[1]++;bool good=true;int off=0;
   for(int b=0;b<9;b++){
    int last=q,t=0;for(;t<lengths[b];t++){int x=P[ct[off+t]],a=I[md(x-last)];if(a<0)break;pt[off+t]=a;last=x;}
    ds[1028*b+t]++;good&=t==lengths[b];off+=lengths[b];
   }
   if(good){stats[2]++;if(count==cap){stats[3]=2;return count;}keys[3*count]=kw/A;keys[3*count+1]=kw%A;keys[3*count+2]=q;copy(pt,pt+1027,texts+count*1027);count++;}
  }
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;break;}
 }
 return count;
}
