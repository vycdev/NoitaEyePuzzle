#include <algorithm>
#include <array>
#include <vector>
#include <numeric>
struct UF{int p[1027];UF(){std::iota(p,p+1027,0);}int root(int x){while(p[x]!=x){p[x]=p[p[x]];x=p[x];}return x;}void join(int a,int b){a=root(a);b=root(b);if(a!=b)p[std::max(a,b)]=std::min(a,b);}};
const int Ls[9]={98,102,117,101,136,123,118,119,113};const int Op[9]={24,24,24,5,9,5,20,20,20};
int forked(int i,int j){if(j<3)return 24; if(i>=6)return 20;if(i==4&&j>=6)return 9;if(i>=3)return 5;return 2;}
extern "C" void closure752(const int* es,int ne,const int* ss,int ns,int* out){
 int off[9],q=0;bool opening[1027]={},map[1027]={};for(int i=0;i<9;i++){off[i]=q;for(int t=0;t<Op[i];t++)opening[q+t]=true;q+=Ls[i];}
 UF base;for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int t=0;t<forked(i,j);t++)base.join(off[i]+t,off[j]+t);
 for(int k=0;k<ne;k++){base.join(es[2*k],es[2*k+1]);map[es[2*k]]=map[es[2*k+1]]=true;}
 int bsize[1027]={};bool bopen[1027]={};for(int p=0;p<1027;p++){int r=base.root(p);bsize[r]++;bopen[r]|=opening[p];}
 UF u=base;std::fill(out,out+8,0);for(int k=0;k<ns;k++){int i=ss[3*k],j=ss[3*k+1],t=ss[3*k+2],a=off[i]+t,b=off[j]+t;u.join(a,b);out[2+int(map[a])+int(map[b])]++;}
 int joined[1027]={},sz[1027]={};bool opened[1027]={};for(int p=0;p<1027;p++){int r=u.root(p);sz[r]++;opened[r]|=opening[p];if(bsize[p]>1&&!bopen[p])joined[u.root(p)]++;}
 for(int p=0;p<1027;p++){if(joined[p]>1){out[0]+=joined[p];out[1]+=joined[p]-1;}if(!opened[p])out[5]=std::max(out[5],sz[p]);}
 for(int i=0;i<9;i++)for(int t=0;t<Ls[i];t++)for(int d=1;d<=2;d++)if(t+d<Ls[i]&&u.root(off[i]+t)==u.root(off[i]+t+d))out[6]++;
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)if(u.root(off[i]+forked(i,j))==u.root(off[j]+forked(i,j)))out[7]++;
}
