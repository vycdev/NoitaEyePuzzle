#include <algorithm>
#include <numeric>
struct U{int p[1027];U(){std::iota(p,p+1027,0);}int root(int x){while(p[x]!=x){p[x]=p[p[x]];x=p[x];}return x;}void join(int a,int b){a=root(a);b=root(b);if(a!=b)p[std::max(a,b)]=std::min(a,b);}};
const int L[9]={98,102,117,101,136,123,118,119,113};int fk(int i,int j){if(j<3)return 24;if(i>=6)return 20;if(i==4&&j>=6)return 9;if(i>=3)return 5;return 2;}
extern "C" void filter752(const int* es,int ne,const int* ss,int ns,int* status){int off[9],n=0;for(int i=0;i<9;i++){off[i]=n;n+=L[i];}U base;
for(int i=0;i<9;i++)for(int j=i+1;j<9;j++)for(int t=0;t<fk(i,j);t++)base.join(off[i]+t,off[j]+t);for(int k=0;k<ne;k++)base.join(es[2*k],es[2*k+1]);
for(int z=0;z<ns;z++){U u=base;int i=ss[3*z],j=ss[3*z+1],t=ss[3*z+2];u.join(off[i]+t,off[j]+t);int reason=0;
for(int a=0;a<9&&!reason;a++)for(int b=a+1;b<9;b++)if(u.root(off[a]+fk(a,b))==u.root(off[b]+fk(a,b))){reason=1;break;}
for(int a=0;a<9&&!reason;a++)for(int b=a+1;b<9&&!reason;b++){int run=0;for(int x=fk(a,b)+1;x<std::min(L[a],L[b]);x++){run=u.root(off[a]+x)==u.root(off[b]+x)?run+1:0;if(run>=24){reason=2;break;}}}
status[z]=reason;if(!reason)base=u;}}
