#include <algorithm>
#include <chrono>
#include <cstdint>
#include <numeric>
#include <vector>
using namespace std;
static int md(int x,int n){x%=n;return x<0?x+n:x;}
static int move_site(int m,int d,int r,int k,int n){
 int w,a,b,c,j;
 if(m==0){w=n==27?3:8;a=k/w;b=k%w;if(a==(r+d)%(n/w))b=(b+1+d)%w;return a*w+b;}
 if(m==1){w=n==27?9:8;return k/w*w+md(r+2*d+k/w-k%w,w);}
 if(m==2){int ell=n==27?3*(1+r%9):7*(1+r%8);return k<ell?(k+1+d)%ell:k;}
 if(m==3){j=(k+1+r/3+d)%n;a=(3*r+d)%n;b=(a+1+r%3)%n;return j==a?b:j==b?a:j;}
 if(m==4){
  if(n==27){int x[]={k/9,k/3%3,k%3};a=r%3;x[a]=(x[a]+1+r/3%2)%3;b=(a+1)%3;x[b]=(x[b]+x[a]+d)%3;return 9*x[0]+3*x[1]+x[2];}
  a=k/8;b=k%8;a=(a+b+r+d)%7;b=(b+a+r/3)%8;return 8*a+b;
 }
 if(m==5){vector<int>p(n);iota(p.begin(),p.end(),0);sort(p.begin(),p.end(),[&](int x,int y){int f=(x*x*x+7*x+11*d)%97,g=(y*y*y+7*y+11*d)%97;return f==g?x<y:f<g;});int shift=(r+d)%n;j=n-1-p[(k+shift)%n];a=find(p.begin(),p.end(),j)-p.begin();return md(a-shift,n);}
 if(m==6){w=n==27?3:8;a=k/w;b=(k%w+1+(r+a+d)%(w-1))%w;a=(a+1+(r/3+d)%(n/w-1))%(n/w);return a*w+b;}
 if(m==7){
  if(n==27){a=k/9;b=k/3%3;c=k%3;for(int i=0;i<2;i++){j=(a+b+c+r+d)%3;a=b;b=c;c=j;}return 9*a+3*b+c;}
  a=k/8;b=k%8;a=(a+b+r+d)%7;b=(b+2*a+r/3+d)%8;return a*8+b;
 }
 if(m==8){w=n==27?9:8;int h=n/w,ar=(r%n)/w,ac=r%w,br=(ar+1+d)%h,bc=(ac+1+d)%w;a=k/w;b=k%w;if((a==ar||a==br)&&(b==ac||b==bc)){a=a==ar?br:ar;b=b==ac?bc:ac;}return a*w+b;}
 w=n==27?9:8;int h=n/w,rr=(r+d)%h,cc=(r/3+d)%w;a=k/w;b=k%w;
 if(a==rr)b=(b+1)%w;if(b==cc)a=(a+1)%h;if(a==rr)b=md(b-1,w);if(b==cc)a=md(a-1,h);return a*w+b;
}
static void alphabet(int u,int v,int*order,int*rank){int count=0;order[count++]=u;if(v!=u)order[count++]=v;for(int a=0;a<27;a++)if(a!=u&&a!=v)order[count++]=a;for(int a=0;a<27;a++)rank[order[a]]=a;}
static void initial(int u,int v,int*pos){int order[27],rank[27];alphabet(u,v,order,rank);vector<int>d(83);iota(d.begin(),d.end(),0);sort(d.begin(),d.end(),[&](int a,int b){return rank[a%27]==rank[b%27]?a/27<b/27:rank[a%27]<rank[b%27];});for(int i=0;i<83;i++)pos[d[i]]=i;}
static void inverse_actions(int m,int*inv){
 vector<int>groups[2];for(int s=0;s<83;s++)groups[(s<=78&&s%3==0)?0:1].push_back(s);
 for(int d=0;d<3;d++)for(int r=0;r<27;r++){
  int P[83];for(auto&g:groups)for(int k=0;k<int(g.size());k++)P[g[k]]=g[move_site(m,d,r,k,g.size())];
  for(int s=0;s<83;s++)inv[(d*27+r)*83+P[(s+1)%83]]=s;
 }
}
extern "C" void audit_actions958(int model,int*out){inverse_actions(model,out);}
extern "C" int recount958(const int*ct,int model,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 const int L[]={98,102,117,101,136,123,118,119,113};int off[9]={};for(int b=1;b<9;b++)off[b]=off[b-1]+L[b-1];int IA[3*27*83];inverse_actions(model,IA);
 fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=729*3*83;int found=0;auto start=chrono::steady_clock::now();
 for(int kw=728;kw>=0;kw--){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}
  int base[83];initial(kw/27,kw%27,base);
  for(int d=2;d>=0;d--)for(int q=82;q>=0;q--){
   stats[1]++;int valid=0;
   for(int b=8;b>=0;b--){
    int p[83];for(int y=0;y<83;y++)p[y]=md(base[y]-q,83);int consumed=0;
    for(int t=0;t<L[b];t++){
     int s=p[ct[off[b]+t]];if(s>=81||s%3)break;consumed++;
     const int*I=IA+(27*d+s/3)*83;for(int y=0;y<83;y++)p[y]=I[p[y]];
    }
    depth[b]=max(depth[b],consumed);valid+=consumed==L[b];
   }
   if(valid==9){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[4*found]=kw/27;keys[4*found+1]=kw%27;keys[4*found+2]=d;keys[4*found+3]=q;found++;}
  }
 }
 return found;
}
extern "C" int literal958(const int*ct,int model,const int*key,int*out){
 const int L[]={98,102,117,101,136,123,118,119,113};int IA[3*27*83],base[83],letters[27],rank[27];if(model!=10)inverse_actions(model,IA);initial(key[0],key[1],base);alphabet(key[0],key[1],letters,rank);int off=0;
 for(int b=0;b<9;b++){
  int pos[83];for(int y=0;y<83;y++)pos[y]=md(base[y]-key[3],83);
  if(model==10){int previous=key[3],r=0;for(int t=0;t<L[b];t++,off++){int x=base[ct[off]],diff=md(x-previous,83),distance=0;for(int z=1;z<=27;z++)if(z+z/(2+key[2])==diff)distance=z;if(!distance)return 0;r=(r+distance)%27;out[off]=letters[r];previous=x;}continue;}
  for(int t=0;t<L[b];t++,off++){
   int site=pos[ct[off]];if(site>=81||site%3)return 0;out[off]=letters[site/3];const int*I=IA+(27*key[2]+site/3)*83;for(int y=0;y<83;y++)pos[y]=I[pos[y]];
  }
 }
 return 1;
}
extern "C" void encrypt958(const int*pt,int model,const int*key,int*out){
 const int L[]={98,102,117,101,136,123,118,119,113};int IA[3*27*83],base[83],letters[27],rank[27];if(model!=10)inverse_actions(model,IA);initial(key[0],key[1],base);alphabet(key[0],key[1],letters,rank);int off=0;
 for(int b=0;b<9;b++){
  int pos[83];for(int y=0;y<83;y++)pos[y]=md(base[y]-key[3],83);
  if(model==10){int previous=key[3],r=0;for(int t=0;t<L[b];t++,off++){int nr=rank[pt[off]],distance=md(nr-r,27);if(!distance)distance=27;previous=(previous+distance+distance/(2+key[2]))%83;r=nr;int y=0;while(base[y]!=previous)y++;out[off]=y;}continue;}
  for(int t=0;t<L[b];t++,off++){
   int r=rank[pt[off]],site=3*r,y=0;while(pos[y]!=site)y++;out[off]=y;const int*I=IA+(27*key[2]+r)*83;for(int z=0;z<83;z++)pos[z]=I[pos[z]];
  }
 }
}
extern "C" int recount_wd958(const int*ct,int cap,double seconds,int*keys,uint64_t*stats,int*depth){
 const int L[]={98,102,117,101,136,123,118,119,113};fill(stats,stats+4,0);fill(depth,depth+9,0);stats[0]=729*3*83;auto start=chrono::steady_clock::now();int found=0;
 for(int kw=728;kw>=0;kw--){
  if(chrono::duration<double>(chrono::steady_clock::now()-start).count()>seconds){stats[3]=1;return found;}int P[83];initial(kw/27,kw%27,P);
  for(int d=2;d>=0;d--){int inv[83];fill(inv,inv+83,-1);for(int z=27;z>0;z--)inv[z+z/(2+d)]=z;
   for(int q=82;q>=0;q--){stats[1]++;int off=0,valid=0;
    for(int b=0;b<9;b++){int previous=q,consumed=0;for(int j=0;j<L[b];j++){int x=P[ct[off+j]],diff=md(x-previous,83);if(inv[diff]<0)break;previous=x;consumed++;}depth[b]=max(depth[b],consumed);valid+=consumed==L[b];off+=L[b];}
    if(valid==9){stats[2]++;if(found==cap){stats[3]=2;return found;}keys[4*found]=kw/27;keys[4*found+1]=kw%27;keys[4*found+2]=d;keys[4*found+3]=q;found++;}
   }
  }
 }
 return found;
}
