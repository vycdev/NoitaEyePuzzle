// Necessary full-message deck-puzzle legality, never chooses a naming or text.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <numeric>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
static int first(Bits b){uint64_t x=b;return x?__builtin_ctzll(x):64+__builtin_ctzll((uint64_t)(b>>64));}
static int pop(Bits b){return __builtin_popcountll((uint64_t)b)+__builtin_popcountll((uint64_t)(b>>64));}
struct Model{int n,A;vector<int>B;array<vector<int>,2>U;};
struct Result{int tier=0,g=-1,b=-1,t=-1,rounds=0,sum=0;};
struct Obs{int g;vector<int>refs;uint32_t letters;int acts=3;};
struct Gate{int oi,y,x0,x1;};
struct Node{vector<int>state;map<int,int>child;};
#include "mc1109_tuple.inc"
static bool matching(vector<Bits>&d){int n=d.size();vector<int>own(n,-1),ord(n);iota(ord.begin(),ord.end(),0);sort(ord.begin(),ord.end(),[&](int a,int b){return pop(d[a])<pop(d[b]);});
 auto add=[&](auto&&self,int g,vector<int>&seen)->bool{Bits b=d[g];while(b){int s=first(b);b&=b-1;if(seen[s])continue;seen[s]=1;if(own[s]<0||self(self,own[s],seen)){own[s]=g;return true;}}return false;};
 for(int g:ord){vector<int>seen(n);if(!add(add,g,seen))return false;}
 vector<Bits>reach(n);for(int g=0;g<n;g++){Bits b=d[g];reach[g]=Bits(1)<<g;while(b){int s=first(b);b&=b-1;reach[g]|=Bits(1)<<own[s];}}
 for(int k=0;k<n;k++)for(int g=0;g<n;g++)if(reach[g]&(Bits(1)<<k))reach[g]|=reach[k];
 for(int g=0;g<n;g++){Bits keep=0,b=d[g];while(b){int s=first(b);b&=b-1;if(reach[own[s]]&(Bits(1)<<g))keep|=Bits(1)<<s;}d[g]=keep;}return true;
}
static Result check(const Model&m,const vector<vector<int>>&packet,int maxTier,const Multi*mc=nullptr,int order=0,long long*count=nullptr){int n=m.n;Bits ALL=(Bits(1)<<n)-1;vector<Bits>path(n),names(n,ALL);for(int s=0;s<n;s++)path[s]=Bits(1)<<s;int T=0;for(auto&r:packet)T=max(T,(int)r.size());vector<Bits>R(T);
 for(int t=0;t<T;t++){for(int s:m.B)R[t]|=path[s];vector<Bits>next(n);for(int s=0;s<n;s++)next[s]=path[m.U[0][s]]|path[m.U[1][s]];path=next;}
 for(int b=0;b<(int)packet.size();b++)for(int t=0;t<(int)packet[b].size();t++){int g=packet[b][t];names[g]&=R[t];if(!names[g])return{1,g,b,t};}
 if(!matching(names))return{2};if(maxTier==1)return{};
 vector<Bits>v(n);for(int s=0;s<n;s++)v[s]=Bits(1)<<s;vector<Node>nodes(1);nodes[0].state.resize(n);iota(nodes[0].state.begin(),nodes[0].state.end(),0);vector<Obs>obs;vector<Gate>gates;
 for(auto&row:packet){int node=0;for(int g:row){auto it=nodes[node].child.find(g);if(it==nodes[node].child.end()){int oi=obs.size();Obs o;o.g=g;o.letters=(1u<<m.A)-1;for(int s:m.B)o.refs.push_back(nodes[node].state[s]);obs.push_back(o);Node z;z.state.resize(n);for(int s=0;s<n;s++){int x=nodes[node].state[m.U[0][s]],y=nodes[node].state[m.U[1][s]];if(x==y)z.state[s]=x;else{int out=v.size();v.push_back(v[x]|v[y]);gates.push_back({oi,out,x,y});z.state[s]=out;}}int nn=nodes.size();nodes[node].child[g]=nn;nodes.push_back(z);node=nn;}else node=it->second;}}
 Result res;uint32_t even=0,odd=0;for(int a=0;a<m.A;a++)(a%2?odd:even)|=1u<<a;bool changed=true;
 auto put=[&](int i,Bits d){d&=v[i];if(d!=v[i]){changed=true;v[i]=d;}return bool(d);};
 while(changed){changed=false;res.rounds++;
 for(auto&o:obs){int acts=(o.letters&even?1:0)|(o.letters&odd?2:0);acts&=o.acts;if(!acts){res.tier=3;return res;}if(acts!=o.acts){o.acts=acts;changed=true;}uint32_t keep=o.letters&((acts&1?even:0)|(acts&2?odd:0));if(keep!=o.letters){o.letters=keep;changed=true;}}
 for(auto q:gates){auto&o=obs[q.oi];int allow=(o.acts&1&&(v[q.y]&v[q.x0])?1:0)|(o.acts&2&&(v[q.y]&v[q.x1])?2:0);if(!allow){res.tier=3;return res;}if(allow!=o.acts){o.acts=allow;changed=true;}Bits both=(allow&1?v[q.x0]:0)|(allow&2?v[q.x1]:0);if(!put(q.y,both)){res.tier=3;return res;}if(allow==1&&!put(q.x0,v[q.y])){res.tier=3;return res;}if(allow==2&&!put(q.x1,v[q.y])){res.tier=3;return res;}}
 for(auto&o:obs){uint32_t bits=o.letters,keep=0;Bits sites=0;int only=-1;while(bits){int a=__builtin_ctz(bits);bits&=bits-1;int ref=o.refs[a];Bits support=v[ref]&names[o.g];if(support){keep|=1u<<a;sites|=support;if(only==-1)only=ref;else if(only!=ref)only=-2;}}if(!keep){res.tier=3;return res;}if(keep!=o.letters){o.letters=keep;changed=true;}if(sites!=names[o.g]){names[o.g]=sites;changed=true;}if(only>=0&&!put(only,sites)){res.tier=3;return res;}}
 if(mc&&order){long long calls=0;if(!tuple_propagate(*mc,packet,names,order,changed,res,calls)){if(count)*count+=calls;return res;}if(count)*count+=calls;}
 auto old=names;if(!matching(names)){res.tier=4;return res;}if(old!=names)changed=true;
 }
 for(auto d:names)res.sum+=pop(d);return res;
}
extern "C" int m90_check(const int*flat,const int*lens,int bodies,int n,int A,const int*bank,const int*actions,int maxTier,int*out){Model m;m.n=n;m.A=A;m.B.assign(bank,bank+A);m.U[0].assign(actions,actions+n);m.U[1].assign(actions+n,actions+2*n);vector<vector<int>>packet;int offset=0;for(int b=0;b<bodies;b++){packet.emplace_back(flat+offset,flat+offset+lens[b]);offset+=lens[b];}auto r=check(m,packet,maxTier);int vals[]={r.tier,r.g,r.b,r.t,r.rounds,r.sum};copy(vals,vals+6,out);return r.tier;}

extern "C" void* mc_create(int n,int A,const int*bank,const int*actions,int T,int W){Model m;m.n=n;m.A=A;m.B.assign(bank,bank+A);m.U[0].assign(actions,actions+n);m.U[1].assign(actions+n,actions+2*n);return new Multi(m,T,W);}
extern "C" void mc_destroy(void*p){delete (Multi*)p;}
extern "C" int mc_check(void*p,const int*flat,const int*lens,int bodies,int order,long long*out){auto&mc=*(Multi*)p;vector<vector<int>>packet;int off=0;for(int b=0;b<bodies;b++){packet.emplace_back(flat+off,flat+off+lens[b]);off+=lens[b];}long long count=0;auto r=check(mc.m,packet,2,&mc,order,&count);long long vals[]={r.tier,r.g,r.b,r.t,r.rounds,r.sum,count};copy(vals,vals+7,out);return r.tier;}
extern "C" int mc_info(void*p,int*buf){auto&mc=*(Multi*)p;int i=0;for(auto&c:mc.chains){buf[i++]=c.k;buf[i++]=c.d1;buf[i++]=c.d2;buf[i++]=c.saturation;buf[i++]=c.at->size();}return mc.chains.size();}
extern "C" int mc_has(void*p,int k,int d1,int d2,int t,int x,int y,int z){auto&mc=*(Multi*)p;for(auto&c:mc.chains)if(c.k==k&&c.d1==d1&&c.d2==d2)return mc.get(c,t).has(x,y,z);return -1;}
