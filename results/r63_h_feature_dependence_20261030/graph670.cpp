// Owned serial integer graph/floor recount. No producer counter linkage.
#include <array>
#include <vector>
#include <set>
#include <algorithm>
#include <functional>
#include <cstdint>
struct Edge {int a,b,l,r,d,code;std::array<int,83> f;};
extern "C" int recount_graph670(const int* S,const int* lengths,const int* H,const int* maps,int n,long long* out){
 std::array<int,10> base{};for(int i=0;i<9;i++)base[i+1]=base[i]+lengths[i];
 auto ae=[&](int i){const int* h=H+8*i;return (h[0]==6&&h[1]==7&&h[2]==67&&h[4]==70&&h[7]==34)||(h[0]==7&&h[1]==8&&h[2]==33&&h[4]==32&&h[7]==33)||(h[0]==7&&h[1]==8&&h[2]==67&&h[4]==65&&h[7]==33)||(h[0]==1&&h[1]==2&&h[2]==28&&h[4]==33&&h[7]==28)||(h[0]==6&&h[1]==8&&h[2]==67&&h[4]==68&&h[7]==30);};
 long long nc=0,bad=0;int extras=0,maxoff=0,best=0;std::set<int> offsets[9][9];std::vector<Edge> es;std::vector<int> adj[9];
 for(int i=0;i<n;i++){
  const int* h=H+8*i;const int* f=maps+83*i;if(!ae(i))extras++;offsets[h[0]][h[1]].insert(h[6]);
  for(int j=0;j<i;j++){if(ae(i)&&ae(j))continue;const int* g=maps+83*j;for(int x=0;x<83;x++)if(f[x]>=0&&g[x]>=0&&f[g[x]]>=0&&g[f[x]]>=0)nc+=(f[g[x]]!=g[f[x]]);}
  Edge e{h[0],h[1],h[2],h[3],h[6],2*i,{}};std::copy(f,f+83,e.f.begin());adj[e.a].push_back((int)es.size());es.push_back(e);
  Edge r{h[1],h[0],h[4],h[5],-h[6],2*i+1,{}};r.f.fill(-1);for(int x=0;x<83;x++)if(f[x]>=0)r.f[f[x]]=x;adj[r.a].push_back((int)es.size());es.push_back(r);
 }
 for(int i=0;i<9;i++)for(int j=0;j<9;j++)maxoff=std::max(maxoff,(int)offsets[i][j].size());
 for(const Edge& e:es)for(int zi:adj[e.b]){const Edge& z=es[zi];if(!(e.a<e.b&&e.b<z.b))continue;
  for(int qi:adj[z.b]){const Edge& q=es[qi];if(q.b!=e.a||e.d+z.d+q.d!=0)continue;
   int lo=std::max({e.l,z.l-e.d,q.l-e.d-z.d}),hi=std::min({e.r,z.r-e.d,q.r-e.d-z.d});std::array<bool,83> seen{};int distinct=0,fail=0;
   for(int p=lo;p<hi;p++){int x=S[base[e.a]+p];if(seen[x])continue;seen[x]=true;distinct++;int y=e.f[x];if(y<0)return -1;y=z.f[y];if(y<0)return -1;y=q.f[y];if(y<0)return -1;fail+=(y!=x);}
   bad+=6LL*fail;if(!fail)best=std::max(best,distinct);
  }
 }
 int count=0;long long nodes=0;bool capped=false;
 std::function<void(int,int,int,int,int,int,int,int,int)> walk=[&](int root,int at,int used,int delta,int lo,int hi,int first,int last,int depth){
  if(++nodes>20000000){capped=true;return;}
  for(int ix:adj[at]){const Edge& e=es[ix];if(e.code==(last^1))continue;int lower=std::max(lo,e.l-delta),upper=std::min(hi,e.r-delta);if(lower>=upper)continue;
   if(e.b==root){if(depth+1<=8&&delta+e.d==0&&first<(e.code^1))count++;}
   else if(depth+1<8&&e.b>root&&!(used&(1<<e.b)))walk(root,e.b,used|(1<<e.b),delta+e.d,lower,upper,first,e.code,depth+1);
   if(capped||count>=69)return;
  }
 };
 for(int root=0;root<9;root++){for(int ix:adj[root]){const Edge& e=es[ix];if(e.b>root)walk(root,e.b,(1<<root)|(1<<e.b),e.d,e.l,e.r,e.code,e.code,1);if(capped||count>=69)break;}if(capped||count>=69)break;}
 out[0]=n;out[1]=extras;out[2]=maxoff;out[3]=count;out[4]=nc;out[5]=best;out[6]=bad;out[7]=nodes;return capped?1:0;
}
extern "C" int recount_counts670(const int* S,const int* lengths,const int* H,int n,long long* out){
 std::array<int,10> base{};const int opening[9]={24,24,24,5,9,5,20,20,20};for(int i=0;i<9;i++)base[i+1]=base[i]+lengths[i];
 std::vector<bool> b(base[9]),bc(base[9]);for(int i=0;i<9;i++)for(int t=0;t<std::min(opening[i],lengths[i]);t++)b[base[i]+t]=bc[base[i]+t]=true;
 for(int i=0;i<n;i++){const int* h=H+8*i;for(int t=h[2];t<h[3];t++)bc[base[h[0]]+t]=true;for(int t=h[4];t<h[5];t++)bc[base[h[1]]+t]=true;}
 std::fill(out,out+2503,0LL);std::array<long long,6889> pb{},pbc{};
 for(int i=0;i<9;i++)for(int t=0;t<lengths[i];t++){int pos=base[i]+t,x=S[pos];out[i*83+x]++;if(!b[pos])out[747+i*83+x]++;if(!bc[pos])out[1494+i*83+x]++;
  if(t+1<lengths[i]){int pair=83*x+S[pos+1];if(!b[pos]&&!b[pos+1])pb[pair]++;if(!bc[pos]&&!bc[pos+1])pbc[pair]++;}}
 for(int i=0;i<6889;i++){out[2241]+=pb[i];out[2242]+=pb[i]*pb[i];out[2243]+=pbc[i];out[2244]+=pbc[i]*pbc[i];}
 // hits2245,opportunities2309,first2373,risk2437,onsets2501/2502.
 for(int i=0;i<9;i++)for(int j=i+1;j<9;j++){int len=std::min(lengths[i],lengths[j]),d=0;while(d<len&&S[base[i]+d]==S[base[j]+d])d++;if(d==0||d==len)continue;bool alive=true;int first=0;
  for(int k=1;k<=64&&d+k<len;k++){bool hit=S[base[i]+d+k]==S[base[j]+d+k];out[2309+k-1]++;if(alive)out[2437+k-1]++;if(hit){out[2245+k-1]++;if(alive){out[2373+k-1]++;first=k;alive=false;}}}
  if(first&&first<=32){out[2501]++;if(first<=8)out[2502]++;}
 }
 return 0;
}
