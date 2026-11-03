// Verbatim930 detector for904/759 certificates; source preserved.
#include <vector>
#include <algorithm>
#include <set>
extern "C" {
static int lengths950[9]={98,102,117,101,136,123,118,119,113};
void discover_config950(const int*l){std::copy(l,l+9,lengths950); }
struct Hit {int i,j,s,t,u,v,d,n,rich,literal,f[83];};
int discover881(const int* flat,Hit* out,int cap){
 int L[9];std::copy(lengths950,lengths950+9,L);int O[9]={0};for(int i=1;i<9;i++)O[i]=O[i-1]+L[i-1];int total=0;int cut[9]={0};for(int j=1;j<9;j++)for(int i=0;i<j;i++){int f=0;while(f<std::min(L[i],L[j])&&flat[O[i]+f]==flat[O[j]+f])f++;cut[j]=std::max(cut[j],f);}
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int d=24-L[i];d<=L[j]-24;d++){
  int lo=std::max(cut[i],cut[j]-d),hi=std::min(L[i],L[j]-d),left=lo;int f[83],g[83],seen[83];std::fill(f,f+83,-1);std::fill(g,g+83,-1);std::fill(seen,seen+83,-1);
  auto emit=[&](int s,int t){
   int n=t-s;if(n<24)return;int F[83],G[83],lit=0,k=0;std::fill(F,F+83,-1);std::fill(G,G+83,-1);
   for(int x=s;x<t;x++){int a=flat[O[i]+x],b=flat[O[j]+x+d];if(F[a]<0)k++;F[a]=b;G[b]=a;lit+=a==b;}
   if(n-k<3||4*lit>n)return;
   Hit h={i,j,s,t,s+d,t+d,d,n,n-k,lit,{0}};std::copy(F,F+83,h.f);
   if(total<cap)out[total]=h;total++;
  };
  for(int x=lo;x<hi;x++){
   int a=flat[O[i]+x],b=flat[O[j]+x+d];int newleft=left;
   if(f[a]>=0&&f[a]!=b)newleft=std::max(newleft,seen[a]+1);
   if(g[b]>=0&&g[b]!=a)newleft=std::max(newleft,seen[g[b]]+1);
   if(newleft>left){emit(left,x);for(int y=left;y<newleft;y++){int aa=flat[O[i]+y];if(seen[aa]==y){g[f[aa]]=-1;f[aa]=-1;seen[aa]=-1;}}left=newleft;}
   f[a]=b;g[b]=a;seen[a]=x;
  }
  emit(left,hi);
 }
 if(total<=cap)std::sort(out,out+total,[](const Hit&a,const Hit&b){return std::vector<int>{a.i,a.j,a.s,a.u,a.t}<std::vector<int>{b.i,b.j,b.s,b.u,b.t};});return total>cap?-total:total;
}
}
