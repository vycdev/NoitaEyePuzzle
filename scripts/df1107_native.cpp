// Independent finite deck-puzzle domain checks. No language or source prior.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using Bits=unsigned __int128;
using namespace std;
static Bits ALL=(Bits(1)<<83)-1;
static int sizebits(Bits x){return __builtin_popcountll((uint64_t)x)+__builtin_popcountll((uint64_t)(x>>64));}
static int first(Bits x){uint64_t lo=x;return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(x>>64));}
struct Fact {int b,t,g;};
struct Certificate {int tier=0,g=-1,b1=-1,t1=-1,b2=-1,t2=-1,n1=0,n2=0,rounds=0,sum=0;};
struct Packet {vector<vector<int>> rows;int len=0;vector<Fact> facts;};
static Packet load(istream&in){Packet p;int bodies;in>>bodies;for(int b=0;b<bodies;b++){int n;in>>n;vector<int>v(n);for(int t=0;t<n;t++){in>>v[t];p.facts.push_back({b,t,v[t]});}p.len=max(p.len,n);p.rows.push_back(v);}return p;}
static vector<Bits> unary(int m,int s,int k,int len){array<Bits,83> f;for(int j=0;j<83;j++)f[j]=Bits(1)<<j;vector<Bits>B(len);for(int t=0;t<len;t++){Bits b=0;for(int a=0;a<27;a++)b|=f[(m*a+s+t)%83];B[t]=b;int p=t%83,q=(t+k)%83;f[p]=f[q]=f[p]|f[q];}return B;}
static Certificate tierA(const Packet&p,int m,int s,int k){auto B=unary(m,s,k,p.len);array<vector<Fact>,83>seen;array<Bits,83> common;common.fill(ALL);for(auto f:p.facts){Bits d=B[f.t];for(auto prior:seen[f.g])if(!(d&B[prior.t]))return {1,f.g,prior.b,prior.t,f.b,f.t,sizebits(B[prior.t]),sizebits(d)};seen[f.g].push_back(f);common[f.g]&=d;if(!common[f.g])return {2,f.g,f.b,f.t,-1,-1};}return {};}
struct Obs {int glyph;array<int,27>refs;uint32_t letters=(1u<<27)-1;int acts=3;};
struct Gate {int x,y,u,v,o;};
struct Node {array<int,83>state;map<int,int>children;};
static bool matching(array<Bits,83>&dom){array<int,83>owner,chosen;owner.fill(-1);chosen.fill(-1);
 auto aug=[&](auto&&self,int g,array<bool,83>&seen)->bool{Bits b=dom[g];while(b){int s=first(b);b&=b-1;if(seen[s])continue;seen[s]=true;if(owner[s]<0||self(self,owner[s],seen)){owner[s]=g;chosen[g]=s;return true;}}return false;};
 array<int,83>order; iota(order.begin(),order.end(),0);sort(order.begin(),order.end(),[&](int a,int b){return sizebits(dom[a])<sizebits(dom[b]);});
 for(int g:order){array<bool,83>seen{};if(!aug(aug,g,seen))return false;}
 array<Bits,83>reach;for(int g=0;g<83;g++){Bits b=dom[g],r=Bits(1)<<g;while(b){int s=first(b);b&=b-1;r|=Bits(1)<<owner[s];}reach[g]=r;}
 for(int k=0;k<83;k++)for(int g=0;g<83;g++)if(reach[g]&(Bits(1)<<k))reach[g]|=reach[k];
 for(int g=0;g<83;g++){Bits b=dom[g],r=0;while(b){int s=first(b);b&=b-1;if(reach[owner[s]]&(Bits(1)<<g))r|=Bits(1)<<s;}dom[g]=r;}return true;}
struct Domain {vector<Bits>v;array<Bits,83>names;vector<Obs>obs;vector<Gate>gates;vector<vector<int>>positions;bool parity;
 Domain(const Packet&p,int m,int s,int k,bool armP):parity(armP){names.fill(ALL);vector<Node>nodes(1);for(int j=0;j<83;j++){nodes[0].state[j]=j;v.push_back(Bits(1)<<j);}for(auto row:p.rows){int node=0;vector<int>pos;for(int t=0;t<(int)row.size();t++){int g=row[t],oi;auto it=nodes[node].children.find(g);if(it==nodes[node].children.end()){Obs o;o.glyph=g;for(int a=0;a<27;a++)o.refs[a]=nodes[node].state[(m*a+s+t)%83];oi=obs.size();obs.push_back(o);Node child;child.state=nodes[node].state;int x=child.state[t%83],y=child.state[(t+k)%83],u=v.size();v.push_back(v[x]|v[y]);v.push_back(v[x]|v[y]);child.state[t%83]=u;child.state[(t+k)%83]=u+1;gates.push_back({x,y,u,u+1,oi});int ni=nodes.size();nodes[node].children[g]=ni;nodes.push_back(child);node=ni;}else{node=it->second;oi=node-1;}pos.push_back(oi);}positions.push_back(pos);}}
 Certificate solve(){Certificate c;bool changed=true;uint32_t even=0,odd=0;for(int a=0;a<27;a++)(a%2?odd:even)|=1u<<a;
 auto put=[&](int i,Bits d)->bool{d&=v[i];if(d!=v[i]){changed=true;v[i]=d;}return bool(d);};
 while(changed){changed=false;c.rounds++;
 for(auto g:gates){auto&o=obs[g.o];int acts=o.acts;if(parity)acts&=(o.letters&even?1:0)|(o.letters&odd?2:0);int al=(acts&1&&(v[g.x]&v[g.u])&&(v[g.y]&v[g.v])?1:0)|(acts&2&&(v[g.y]&v[g.u])&&(v[g.x]&v[g.v])?2:0);if(!al){c.tier=3;return c;}if(al!=o.acts){o.acts=al;changed=true;}if(parity){uint32_t keep=o.letters&((al&1?even:0)|(al&2?odd:0));if(keep!=o.letters){o.letters=keep;changed=true;}}
 Bits x=v[g.x],y=v[g.y],u=v[g.u],w=v[g.v];if(!put(g.x,(al&1?u:0)|(al&2?w:0))||!put(g.y,(al&1?w:0)|(al&2?u:0))||!put(g.u,(al&1?x:0)|(al&2?y:0))||!put(g.v,(al&1?y:0)|(al&2?x:0))){c.tier=3;return c;}}
 for(auto&o:obs){uint32_t b=o.letters,keep=0;Bits sites=0;int only=-1;while(b){int a=__builtin_ctz(b);b&=b-1;int r=o.refs[a];Bits d=v[r]&names[o.glyph];if(d){keep|=1u<<a;sites|=d;if(only==-1)only=r;else if(only!=r)only=-2;}}if(!keep){c.tier=3;return c;}if(keep!=o.letters){o.letters=keep;changed=true;}if(sites!=names[o.glyph]){names[o.glyph]=sites;changed=true;}if(only>=0&&!put(only,sites)){c.tier=3;return c;}}
 auto old=names;if(!matching(names)){c.tier=4;return c;}if(old!=names)changed=true;
 }
 for(Bits d:names)c.sum+=sizebits(d);return c;}
 int opening_pairs()const {int count=0;if(positions.empty()||positions[0].size()<2)return 0;int i=positions[0][0],j=positions[0][1];auto&o=obs[i];auto&q=obs[j];int g=o.glyph,h=q.glyph;for(int a=0;a<27;a++)if(o.letters&(1u<<a))for(int b=0;b<27;b++)if(q.letters&(1u<<b)){Bits d1=names[g]&(Bits(1)<<((bank_m*a+bank_s)%83));int site=(bank_m*b+bank_s+1)%83;int cl=a%2;if(parity){if(cl&&site==0)site=bank_k;else if(cl&&site==bank_k)site=0;Bits d2=names[h]&(Bits(1)<<site);if(d1&&d2&&(g==h?bool(d1&d2):first(d1)!=first(d2)))count++;}else count++;}return count;}
 int bank_m=0,bank_s=0,bank_k=0;
};
static void printrow(ostream&out,int id,int m,int s,int k,char arm,const Certificate&c){out<<id<<','<<m<<','<<s<<','<<k<<','<<arm<<','<<c.tier<<','<<c.g<<','<<c.b1<<','<<c.t1<<','<<c.b2<<','<<c.t2<<','<<c.n1<<','<<c.n2<<','<<c.rounds<<','<<c.sum<<'\n';}
extern "C" int df1107_check(const int*flat,const int*lengths,int bodies,int m,int s,int k,int arm,int tier,int*out){Packet p;int offset=0;for(int b=0;b<bodies;b++){vector<int>row;for(int t=0;t<lengths[b];t++){int g=flat[offset++];row.push_back(g);p.facts.push_back({b,t,g});}p.rows.push_back(row);p.len=max(p.len,lengths[b]);}Certificate c=tier==1?tierA(p,m,s,k):Domain(p,m,s,k,arm==0).solve();int vals[]={c.tier,c.g,c.b1,c.t1,c.b2,c.t2,c.n1,c.n2,c.rounds,c.sum};copy(vals,vals+10,out);return c.tier;}
int main(int argc,char**argv){if(argc<4){cerr<<"packet members output [Aonly]\n";return 2;}ifstream pin(argv[1]),min(argv[2]);Packet p=load(pin);ofstream out(argv[3]);out<<"id,m,s,k,arm,tier,g,b1,t1,b2,t2,n1,n2,rounds,naming_sum\n";int id,m,s,k;bool aonly=argc>4;while(min>>id>>m>>s>>k){Certificate a=tierA(p,m,s,k);for(char arm:{'P','U'}){Certificate c=a;if(!c.tier&&!aonly){Domain d(p,m,s,k,arm=='P');c=d.solve();}printrow(out,id,m,s,k,arm,c);}if(id%1000==0)out.flush();}return 0;}
