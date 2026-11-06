// Necessary exact-legality constraints for the Noita deck puzzle, one worker.
// DEAD is a proof; OPEN is a relaxation, never a recovered puzzle key.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Bits=unsigned __int128;
static int pop(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
static int first(Bits x){uint64_t low=x;return low?__builtin_ctzll(low):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Fact{int b,t,g;};
struct Packet{vector<vector<int>> rows;vector<Fact> facts;int len=0;};
static Packet packet(const int*flat,const int*lens,int B){Packet p;int at=0;for(int b=0;b<B;b++){vector<int>r;for(int t=0;t<lens[b];t++){int g=flat[at++];r.push_back(g);p.facts.push_back({b,t,g});}p.rows.push_back(r);p.len=max(p.len,lens[b]);}return p;}
static Packet load(istream&in){int B;in>>B;Packet p;for(int b=0;b<B;b++){int L;in>>L;vector<int>r(L);for(int t=0;t<L;t++){in>>r[t];p.facts.push_back({b,t,r[t]});}p.rows.push_back(r);p.len=max(p.len,L);}return p;}
struct Model{int n=83,A=27,K=3,m=3,s=0;vector<pair<int,int>>edges;vector<int>bank;bool parity=false;
 void init(){K=edges.size()+1;bank.clear();for(int a=0;a<A;a++)bank.push_back((m*a+s)%n);}
};
struct Cert{int tier=0,g=-1,b1=-1,t1=-1,b2=-1,t2=-1,n1=0,n2=0,rounds=0,sum=0;};
static vector<Bits> unary(const Model&M,int L){int n=M.n;array<Bits,83>f,old;for(int j=0;j<n;j++)f[j]=Bits(1)<<j;vector<Bits>B(L);
 for(int t=0;t<L;t++){Bits b=0;for(int x:M.bank)b|=f[(x+t)%n];B[t]=b;old=f;for(auto [p,q]:M.edges){p=(p+t)%n;q=(q+t)%n;f[p]|=old[q];f[q]|=old[p];}}return B;}
static bool matching(array<Bits,83>&dom,int n,bool prune=true){array<int,83>owner;owner.fill(-1);
 auto aug=[&](auto&&self,int g,array<bool,83>&seen)->bool{Bits b=dom[g];while(b){int s=first(b);b&=b-1;if(seen[s])continue;seen[s]=true;if(owner[s]<0||self(self,owner[s],seen)){owner[s]=g;return true;}}return false;};
 vector<int>order(n);iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return pop(dom[a])<pop(dom[b]);});for(int g:order){array<bool,83>seen{};if(!aug(aug,g,seen))return false;}
 if(!prune)return true;
 array<Bits,83>reach{};for(int g=0;g<n;g++){Bits b=dom[g],r=Bits(1)<<g;while(b){int s=first(b);b&=b-1;r|=Bits(1)<<owner[s];}reach[g]=r;}
 for(int k=0;k<n;k++)for(int g=0;g<n;g++)if(reach[g]&(Bits(1)<<k))reach[g]|=reach[k];
 for(int g=0;g<n;g++){Bits b=dom[g],r=0;while(b){int s=first(b);b&=b-1;if(reach[owner[s]]&(Bits(1)<<g))r|=Bits(1)<<s;}dom[g]=r;}return true;}
static Cert tierA(const Model&M,const Packet&p,array<Bits,83>*names=nullptr){auto B=unary(M,p.len);array<vector<Fact>,83>seen;array<Bits,83>common;common.fill((Bits(1)<<M.n)-1);
 for(auto f:p.facts){Bits d=B[f.t];for(auto old:seen[f.g])if(!(d&B[old.t]))return {1,f.g,old.b,old.t,f.b,f.t,pop(B[old.t]),pop(d)};seen[f.g].push_back(f);common[f.g]&=d;if(!common[f.g])return {2,f.g,f.b,f.t};}
 if(names)*names=common;return {};}
struct Obs{int g;array<int,27>refs;uint32_t letters;int acts;};
struct Gate{int oi,r;array<int,6>src,dst;array<array<int,6>,4>perm;};
struct Node{array<int,83>state;map<int,int>children;int oi=-1;};
struct Domain{const Model&M;vector<Bits>v;vector<Obs>obs;vector<Gate>gates;array<Bits,83>names;int rounds=0;
 Domain(const Model&m,const Packet&p):M(m){int n=M.n;Bits ALL=(Bits(1)<<n)-1;names.fill(ALL);vector<Node>nodes(1);for(int j=0;j<n;j++){nodes[0].state[j]=j;v.push_back(Bits(1)<<j);}vector<int>endpoints;for(auto [a,b]:M.edges){endpoints.push_back(a);endpoints.push_back(b);}sort(endpoints.begin(),endpoints.end());endpoints.erase(unique(endpoints.begin(),endpoints.end()),endpoints.end());
 for(auto row:p.rows){int node=0;for(int t=0;t<(int)row.size();t++){int g=row[t];auto it=nodes[node].children.find(g);if(it!=nodes[node].children.end()){node=it->second;continue;}Obs o;o.g=g;o.letters=(1u<<M.A)-1;o.acts=(1<<M.K)-1;for(int a=0;a<M.A;a++)o.refs[a]=nodes[node].state[M.bank[a]];int oi=obs.size();obs.push_back(o);Node child;for(int j=0;j<n;j++)child.state[j]=nodes[node].state[(j+1)%n];child.oi=oi;Gate gate;gate.oi=oi;gate.r=endpoints.size();
 for(int j=0;j<gate.r;j++)gate.src[j]=nodes[node].state[endpoints[j]];
 for(int c=0;c<M.K;c++)for(int j=0;j<gate.r;j++){int e=endpoints[j];if(c){auto [a,b]=M.edges[c-1];e=e==a?b:e==b?a:e;}gate.perm[c][j]=lower_bound(endpoints.begin(),endpoints.end(),e)-endpoints.begin();}
 for(int j=0;j<gate.r;j++){Bits value=0;for(int c=0;c<M.K;c++)value|=v[gate.src[gate.perm[c][j]]];gate.dst[j]=v.size();v.push_back(value);child.state[(endpoints[j]+n-1)%n]=gate.dst[j];}
 gates.push_back(gate);int ni=nodes.size();nodes[node].children[g]=ni;nodes.push_back(child);node=ni;}}
 }
 Cert solve(){Cert out;bool changed=true;array<uint32_t,4>classes{};for(int a=0;a<M.A;a++)classes[a%2]|=1u<<a;
 auto put=[&](int i,Bits value)->bool{value&=v[i];if(value!=v[i]){v[i]=value;changed=true;}return bool(value);};
 while(changed){changed=false;out.rounds=++rounds;
 for(auto&gate:gates){auto&o=obs[gate.oi];int al=0;for(int c=0;c<M.K;c++){if(!(o.acts&(1<<c)))continue;if(M.parity&&!(o.letters&classes[c]))continue;bool ok=true;for(int j=0;j<gate.r;j++)if(!(v[gate.dst[j]]&v[gate.src[gate.perm[c][j]]])){ok=false;break;}if(ok)al|=1<<c;}if(!al){out.tier=3;return out;}if(al!=o.acts){o.acts=al;changed=true;}if(M.parity){uint32_t keep=0;for(int c=0;c<M.K;c++)if(al&(1<<c))keep|=classes[c];keep&=o.letters;if(keep!=o.letters){o.letters=keep;changed=true;}}
 array<Bits,6>src{},dst{};for(int c=0;c<M.K;c++)if(al&(1<<c))for(int j=0;j<gate.r;j++){int k=gate.perm[c][j];Bits support=v[gate.dst[j]]&v[gate.src[k]];dst[j]|=support;src[k]|=support;}
 for(int j=0;j<gate.r;j++)if(!put(gate.src[j],src[j])||!put(gate.dst[j],dst[j])){out.tier=3;return out;}}
 for(auto&o:obs){uint32_t keep=0,b=o.letters;Bits sites=0;int only=-1;while(b){int a=__builtin_ctz(b);b&=b-1;int r=o.refs[a];Bits support=v[r]&names[o.g];if(support){keep|=1u<<a;sites|=support;if(only==-1)only=r;else if(only!=r)only=-2;}}if(!keep){out.tier=3;return out;}if(keep!=o.letters){o.letters=keep;changed=true;}if(sites!=names[o.g]){names[o.g]=sites;changed=true;}if(only>=0&&!put(only,sites)){out.tier=3;return out;}}
 auto old=names;if(!matching(names,M.n)){out.tier=4;return out;}if(old!=names)changed=true;
 }for(int g=0;g<M.n;g++)out.sum+=pop(names[g]);return out;}
};
static Cert check(const Model&M,const Packet&p,int tier){array<Bits,83>names;Cert c=tierA(M,p,&names);if(c.tier||tier==1)return c;
 // A Hall contradiction over unary origin intersections is already a tier-B proof.
 if(!matching(names,M.n,false)){c.tier=4;return c;}if(tier==3){for(int g=0;g<M.n;g++)c.sum+=pop(names[g]);return c;}
 return Domain(M,p).solve();}
extern "C" int kt1110_check(const int*flat,const int*lens,int B,int n,int A,int m,int s,const int*edges,int E,int parity,int tier,int*out){Model M;M.n=n;M.A=A;M.m=m;M.s=s;M.parity=parity;for(int e=0;e<E;e++)M.edges.push_back({edges[2*e],edges[2*e+1]});M.init();Packet p=packet(flat,lens,B);Cert c=check(M,p,tier);int values[]={c.tier,c.g,c.b1,c.t1,c.b2,c.t2,c.n1,c.n2,c.rounds,c.sum};copy(values,values+10,out);return c.tier;}
static void row(ostream&out,long long id,const Model&M,const Cert&c){out<<id<<','<<M.m<<','<<M.s<<','<<(M.parity?'P':'U');for(int i=0;i<3;i++){if(i<(int)M.edges.size())out<<','<<M.edges[i].first<<','<<M.edges[i].second;else out<<",-1,-1";}out<<','<<c.tier<<','<<c.g<<','<<c.b1<<','<<c.t1<<','<<c.b2<<','<<c.t2<<','<<c.n1<<','<<c.n2<<','<<c.rounds<<','<<c.sum<<'\n';}
int main(int argc,char**argv){if(argc<4){cerr<<"packet members output [tier]\n";return 2;}ifstream pin(argv[1]),min(argv[2]);Packet p=load(pin);ofstream out(argv[3]);out<<"id,m,s,arm,p1,q1,p2,q2,p3,q3,tier,g,b1,t1,b2,t2,n1,n2,rounds,naming_sum\n";int tier=argc>4?stoi(argv[4]):2;long long id;Model M;int E,parity;while(min>>id>>M.m>>M.s>>E>>parity){M.edges.clear();for(int e=0;e<E;e++){int a,b;min>>a>>b;M.edges.push_back({a,b});}M.parity=parity;M.init();row(out,id,M,check(M,p,tier));}return 0;}
