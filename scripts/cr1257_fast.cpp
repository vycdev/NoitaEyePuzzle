// Exact necessary copy-chart equality closure for the Noita puzzle census.
// Dense indices only accelerate the independently implemented Python rule.
#include <vector>
#include <numeric>
#include <algorithm>
#include <cstdint>
struct DSU {
 std::vector<int> p,sz;
 explicit DSU(int n):p(n),sz(n,1){std::iota(p.begin(),p.end(),0);}
 int root(int a){while(p[a]!=a){p[a]=p[p[a]];a=p[a];}return a;}
 void join(int a,int b){a=root(a);b=root(b);if(a==b)return;if(sz[a]<sz[b])std::swap(a,b);p[b]=a;sz[a]+=sz[b];}
};
extern "C" int cr1257_survives(const int* ct,const int* ws,int nw,const int* base,int nb,const int* holes,int nh){
 const int L[9]={98,102,117,101,136,123,118,119,113};
 int off[9],state[9],body[1027],clock[1027],n=0,ns=0;
 for(int b=0;b<9;b++){off[b]=n;state[b]=ns;for(int t=0;t<L[b];t++){body[n]=b;clock[n++]=t;}ns+=L[b]+1;}
 std::vector<bool> hole(n,false);for(int h=0;h<nh;h++)hole[holes[h]]=true;
 DSU src(n);
 auto tie=[&](int a,int b){if(!hole[a]&&!hole[b])src.join(a,b);};
 for(int k=0;k<nb;k++)tie(base[2*k],base[2*k+1]);
 for(int h=0;h<nw;h++){const int*w=ws+5*h;for(int k=0;k<w[4];k++)tie(off[w[0]]+w[1]+k,off[w[2]]+w[3]+k);}
 std::vector<std::vector<int>> groups(n);for(int a=0;a<n;a++)groups[src.root(a)].push_back(a);
 std::vector<uint8_t> pairs(n*n,0);std::vector<std::pair<int,int>> starts;
 for(auto&g:groups)for(int k=0;k<(int)g.size();k++)for(int ell=k+1;ell<(int)g.size();ell++)pairs[g[k]*n+g[ell]]=1;
 DSU chart(ns*83);
 for(int b=1;b<9;b++)for(int g=0;g<83;g++)chart.join(state[0]*83+g,state[b]*83+g);
 for(auto&group:groups)for(int k=0;k<(int)group.size();k++)for(int ell=k+1;ell<(int)group.size();ell++){
  int a=group[k],b=group[ell],i=body[a],j=body[b],s=clock[a],t=clock[b];
  if(s>0&&t>0&&pairs[(a-1)*n+b-1])continue;
  int len=1;while(s+len<L[i]&&t+len<L[j]&&pairs[(a+len)*n+b+len])len++;
  bool seen[83*83]={false};std::vector<std::pair<int,int>> arrows;
  for(int q=0;q<len;q++){int x=ct[a+q],y=ct[b+q];if(!seen[x*83+y]){seen[x*83+y]=true;arrows.emplace_back(x,y);}}
  for(int q=0;q<=len;q++)for(auto[x,y]:arrows)chart.join((state[i]+s+q)*83+x,(state[j]+t+q)*83+y);
 }
 std::vector<int> last(ns*83,-1);
 for(int r=0;r<ns;r++)for(int g=0;g<83;g++){
  int k=chart.root(r*83+g);if(last[k]==r)return 0;last[k]=r;
 }
 return 1;
}
// The same public-puzzle right action, used only to accelerate plant editing.
// Accepted packets still receive independent inverse-card physical replay.
extern "C" void cr1257_encode(const int* text,const int* deck,const int* moves,int* out){
 const int L[9]={98,102,117,101,136,123,118,119,113};int at=0;
 for(int b=0;b<9;b++){
  int d[83],next[83];for(int x=0;x<83;x++)d[x]=deck[x];
  for(int t=0;t<L[b];t++,at++){
   int a=text[at];out[at]=d[3*a];
   for(int x=0;x<83;x++)next[x]=d[moves[83*a+x]];
   for(int x=0;x<83;x++)d[x]=next[x];
  }
 }
}
